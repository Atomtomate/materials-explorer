'use strict';
// Extra quantities read from the physical view and independent masks.
const {json,hash,frame,windows}=require('./measure.cjs');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const mean=xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
const median=xs=>{
  const a=[...xs].sort((a,b)=>a-b);
  return .5*(a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)]);
};
function edges(mask,at){
  const ground=new Set(mask.sky.map(([x,y])=>x+1024*y));
  const delta=[],relative=[];
  for(const [x,y] of mask.metal){
    const m=at([x,y]);
    for(const [u,v] of [[x-4,y],[x+4,y],[x,y-4],[x,y+4]]){
      if(!ground.has(u+1024*v))continue;
      const s=at([u,v]);
      delta.push(Math.abs(s-m));
      relative.push(Math.abs(s-m)/Math.max(s+m,1e-12));
    }
  }
  assert(delta.length>=mask.metal.length);
  return {count:delta.length,medianAbsolute:median(delta),medianContrast:median(relative)};
}

async function printEdges(f,mask){
  const {data,info}=await require('./measure.cjs').sharp(f.png).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const [l,t]=f.rec.crop;
  assert.equal(info.channels,3);
  return edges(mask,([x,y])=>{
    const i=3*((y-t)*f.w+x-l);
    return .2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
  });
}

function gate(f,mask){
  assert.equal(f.rec.panel,'harbour');
  const [l,t]=f.rec.crop;
  const [r,g,b]=f.passes.combined;
  const at=([x,y])=>{
    assert(x>=l&&y>=t&&x<l+f.w&&y<t+f.h);
    const i=(y-t)*f.w+x-l;
    return .2126*r[i]+.7152*g[i]+.0722*b[i];
  };
  const dark=mask.metal.map(at), ground=mask.sky.map(at);
  const a=median(dark), c=median(ground);
  return {metalMedian:a,groundMedian:c,signedContrast:(c-a)/(c+a),
          metalMean:mean(dark),groundMean:mean(ground),linearEdges:edges(mask,at)};
}

function opacity(dir,variant){
  const summary=json(path.join(dir,'opacity.json'));
  const file=path.join(dir,variant+'.f32');
  assert.equal(hash(file),summary.variants[variant].sha);
  const image=fs.readFileSync(file);
  const a=new Float32Array(image.buffer,image.byteOffset,image.byteLength/4);
  assert.equal(a.length,1024*288);
  // First upward-facing optical edge per column. Thin detached frays do
  // count. A single-column crossing can therefore measure a gap as well.
  const widths=[], peaks=[];
  for(let x=805;x<930;x++){
    let onset=null;
    for(let y=0;y<130;y++){
      const v=a[y*1024+x];
      if(onset==null && v>=.1) onset=y;
      if(v>=.8){
        widths.push(y-onset);
        peaks.push(y);
        break;
      }
    }
  }
  // Match vault.planet geometry to ask how much of the upper limb and
  // projected ring span is clear before any nearer harbour object intervenes.
  const eye=[-.084,1,.087],n=[-Math.sin(.49)*Math.cos(.039),Math.sin(-.039),Math.cos(.49)*Math.cos(.039)];
  const dot=(u,v)=>u[0]*v[0]+u[1]*v[1]+u[2]*v[2];
  const body=[], ring=[];
  for(let y=0;y<144;y++) for(let x=0;x<1024;x++){
    const u=(x+.5-512)*1.125/1024, v=(288-y-.5)*1.125/1024;
    const d=[u*Math.hypot(1,.012),1-.012*v,.012+v];
    const len=Math.hypot(...d);
    for(let k=0;k<3;k++) d[k]/=len;
    const b=dot(d,eye),h=b*b+.243**2-dot(eye,eye);
    const planet=b>0 && h>=0;
    const t=dot(eye,n)/dot(d,n);
    const r=Math.hypot(...d.map((c,i)=>t*c-eye[i]));
    const annulus=t>0 && r>=.3246 && r<=.4014 && (!planet || t<=b-Math.sqrt(h));
    if(annulus) ring.push(a[y*1024+x]);
    else if(planet) body.push(a[y*1024+x]);
  }
  const tally=values=>({pixels:values.length,meanOpacity:mean(values),belowTenth:mean(values.map(c=>Number(c<.1)))});
  return {upperLimb:tally(body),rings:tally(ring),topEdge:{columns:widths.length,widthMedianPx:median(widths),
          firstDenseRow:Math.min(...peaks),rowMedian:median(peaks)}};
}

function transmission(dir,original,tight){
  const image=fs.readFileSync(path.join(dir,'spire.f32'));
  const a=new Float32Array(image.buffer,image.byteOffset,image.byteLength/4);
  const [l,t,r,b]=original.rec.crop;
  assert.deepEqual(tight.rec.crop,original.rec.crop);
  const result={};
  for(const name of ['entire',...Object.keys(original.readings.combined)]){
    const [x0,y0,x1,y1]=name==='entire'?[l,t,r,b]:windows[name];
    const want=[],cube=[],hull=[];
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){
      const i=(y-t)*original.w+x-l;
      want.push(1-a[y*1024+x]);
      cube.push(original.passes.combined[0][i]);
      hull.push(tight.passes.combined[0][i]);
    }
    const error=v=>mean(v.map((k,i)=>Math.abs(k-want[i])));
    result[name]={prediction:mean(want),cube:mean(cube),tight:mean(hull),
                  cubeMAE:error(cube),tightMAE:error(hull)};
  }
  return result;
}

if(require.main===module) {
  const [dir,shape,...tags]=process.argv.slice(2);
  if(!dir||!shape) throw Error('Pass scratch root, shape folder, optional harbour tags.');
  const mask=json(path.join(dir,'rays/visibility.json')).mechanism;
  const variants=json(path.join(dir,shape,'opacity.json')).variants;
  for(const name of Object.keys(variants)) console.log(name,opacity(path.join(dir,shape),name));
  const folder=path.join(dir,'frames');
  const names=tags.length?tags:fs.readdirSync(folder).filter(p=>/^harbour-.*\.json$/.test(p)).map(p=>p.slice(0,-5));
  for(const name of names) console.log(name,gate(frame(folder,name),mask));
}
module.exports={mean,median,gate,opacity,transmission,printEdges};
