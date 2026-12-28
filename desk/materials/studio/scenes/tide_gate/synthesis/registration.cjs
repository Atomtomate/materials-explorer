'use strict';
// A sensitivity test on printed T6 crops. It never writes a picture or renders.
// From Studio use node scenes/tide_gate/synthesis/registration.cjs PATH_TO_ARC1
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {digest}=require('./groups.cjs');
const ids=[7,9,10,13,15,16];
const linear=s=>s<=.04045?s/12.92:((s+.055)/1.055)**2.4;
const lightness=y=>116*(y>(6/29)**3?Math.cbrt(y):y*841/108+4/29)-16;

// Integrals at fractional box edges are exact for piecewise constant pixels.
function integrator(w,h,rgb,weights) {
  const pitch=w+1, values=new Float64Array(pitch*(h+1));
  for(let y=0;y<h;y++) {
    let line=0;
    for(let x=0;x<w;x++){
      const index=3*(y*w+x);
      for(let k=0;k<3;k++) line+=rgb[index+k]*weights[k];
      values[(y+1)*pitch+x+1]=line+values[y*pitch+x+1];
    }
  }
  const at=(x,y)=>{
    assert(x>=0&&y>=0&&x<=w&&y<=h);
    const i=Math.min(Math.floor(x),w-1),j=Math.min(Math.floor(y),h-1);
    const a=x-i,b=y-j,t=j*pitch+i;
    return (1-b)*((1-a)*values[t]+a*values[t+1])+b*((1-a)*values[t+pitch]+a*values[t+pitch+1]);
  };
  return (x,y,s)=>(at(x+s,y+s)-at(x+s,y)-at(x,y+s)+at(x,y))/(s*s);
}

function sweep(record,rgb,gate,steps) {
  const [w,h]=record.size;
  const Y=integrator(w,h,rgb,[.2126,.7152,.0722]);
  const L=integrator(w,h,rgb,[.2126729,.7151522,.072175]);
  const [left,bottom]=record.origin,top=record.gate[1]-bottom-h;
  const s=record.gate[0]/gate;
  function count(dx,dy) {
    // One shared grid for every stroke and its two flanking samples.
    let pass=0,both=0;
    for(const id of ids) {
      const points=record.roi[id].map(([x,y])=>[
        (Math.floor((x+left)/s-dx)+dx)*s-left,
        (Math.floor((y+top)/s-dy)+dy)*s-top
      ]);
      const [below,ink,above]=points.map(([x,y])=>Y(x,y,s));
      const paper=(below+above)/2;
      if(paper-ink<.25*(paper+ink)) continue;
      const [a,b,c]=points.map(([x,y])=>L(x,y,s));
      if(lightness((a+c)/2)-lightness(b)>=10) pass++;
      // A stricter reading requires the two sides to clear both thresholds separately.
      if([below,above].every(v=>v-ink>=.25*(v+ink)) &&
        [a,c].every(v=>lightness(v)-lightness(b)>=10)) both++;
    }
    return [pass,both];
  }
  const histogram=Array(7).fill(0),eachSide=Array(7).fill(0);
  for(let j=0;j<steps;j++) for(let i=0;i<steps;i++) {
    const [pass,both]=count((i+.5)/steps,(j+.5)/steps);
    assert(both<=pass);
    histogram[pass]++;
    eachSide[both]++;
  }
  const avg=histogram.reduce((a,n,k)=>a+k*n,0)/(steps*steps);
  return {aligned:count(0,0)[0],histogram,eachSide,mean:+avg.toFixed(5)};
}
async function inspect(dir,tags) {
  const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
  const results={}, controls={};
  for(const tag of tags) {
    const file=ext=>path.join(dir,tag+'.'+ext);
    const record=JSON.parse(fs.readFileSync(file('json'),'utf8'));
    assert.equal(digest(file('png')),record.png);
    assert.equal(tag,record.tag);
    const label=tag.replace(/-(arc|stock)$/,'');
    if(!controls[label]) controls[label]=record;
    for(const k of ['eye','rotation','roi','size','gate','origin','seed','samples','sky','hostSources']) {
      assert.deepEqual(record[k],controls[label][k],tag+' '+k);
    }
    const {data,info}=await sharp(file('png')).removeAlpha().raw().toBuffer({resolveWithObject:true});
    assert.deepEqual([info.width,info.height,info.channels],[...record.size,3]);
    const rgb=Float64Array.from(data,v=>linear(v/255));
    const result={png:record.png,receipt:digest(file('json'))};
    for(const gate of [1024,1600]){
      const fine=sweep(record,rgb,gate,80);
      const coarse=sweep(record,rgb,gate,40);
      result[gate]={...fine,coarseMean:coarse.mean};
    }
    results[tag]=result;
  }
  return {grid:80,coarseGrid:40,ids,results};
}
if(require.main===module) {
  const [dir,...tags]=process.argv.slice(2);
  if(!dir)throw Error('Supply the original gauge folder, followed by any paired case names');
  const defaults=['left','front','right'].flatMap(p=>['stock','arc'].map(t=>'night-'+p+'-'+t));
  inspect(dir,tags.length?tags:defaults).then(r=>console.log(JSON.stringify(r,null,2)))
    .catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={integrator,sweep,inspect};
