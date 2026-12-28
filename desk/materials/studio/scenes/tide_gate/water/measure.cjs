'use strict';
// Consume the untouched Combined pass. PNG/WebP is for inspection only.
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const hash = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const mean = a => a.reduce((x,y)=>x+y,0)/a.length;
const sumRGB = ([r,g,b])=>.2126*r+.7152*g+.0722*b;
const round = (_, v) => typeof v==='number' ? Number(v.toPrecision(7)) : v;
const range = n => Array.from({length:n},(_,i)=>i);
const root = path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water/final');
const save = process.argv.includes('--save');
const archive = path.join(__dirname,'plates');
const plate = id => path.join(archive,id+'.webp');

async function frame(id) {
  const f = ext=>path.join(root,id+'.'+ext);
  const rec=JSON.parse(fs.readFileSync(f('json'),'utf8'));
  for(const [name,sha] of Object.entries(rec.files))
    assert.equal(hash(path.join(root,name)),sha,'Raw file changed '+name);
  const {width:w,height:h}=await sharp(f('png')).metadata();
  const data=read(f('exr'),w,h);
  const rgb=['R','G','B'].map(k=>data['Linear.'+k]);
  const luma = Float32Array.from(rgb[0],(r,i)=>sumRGB([r,rgb[1][i],rgb[2][i]]));
  assert(luma.every(Number.isFinite));
  function rect(x,y,dx,dy) {
    const x0=Math.floor((x-dx)*w), x1=Math.ceil((x+dx)*w);
    const y0=Math.floor((y-dy)*h), y1=Math.ceil((y+dy)*h);
    assert(x0>=0&&x1<=w&&y0>=0&&y1<=h&&y1>y0&&x1>x0);
    return rgb.map(plane=>{
      let acc=0;
      for(let j=y0;j<y1;j++) for(let i=x0;i<x1;i++) acc+=plane[j*w+i];
      return acc/((x1-x0)*(y1-y0));
    });
  }
  if(save) {
    fs.mkdirSync(archive,{recursive:true});
    await sharp(f('png')).webp({quality:96,effort:5,smartSubsample:true}).toFile(plate(id));
  }
  return {id,rec,w,h,luma,rect};
}

function paths({rect,rec}) {
  const {rows_m_inv:rows,columns_m:columns}=rec.parameters;
  const readings=rows.map((row,j)=>columns.map((d,i)=>{
    const x=(i+.5)/4, y=(j+.5)/4;
    const white = rect(x,y,.04,.05), guard=rect(x+.115,y,.004,.05);
    return white.map((v,k)=>v-guard[k]);
  }));
  let maxError=0;
  const table=readings.map((row,j)=>row.map((raw,i)=>{
    const measured=raw.map((v,k)=>v/readings[0][i][k]);
    const direct=rows[j].map(a=>Math.exp(-a*columns[i]));
    maxError=Math.max(maxError,...direct.map((v,k)=>Math.abs(v-measured[k])));
    return {measured,direct};
  }));
  return {columns_m:columns,rows_m_inv:rows,reference:readings[0],table,maxError};
}

function focus({w,h,luma,rec}){
  const traces=[1/6,1/2,5/6].map(v=>range(w).map(x=>{
    const a=Math.round((v-.09)*h), b=Math.round((v+.09)*h);
    return mean(range(b-a).map(i=>luma[(a+i)*w+x]));
  }));
  const c=traces.map(row=>{
    const lo=Math.min(...row), hi=Math.max(...row);
    return {mean:mean(row),lo,hi,contrast:(hi-lo)/(hi+lo)};
  });
  const bound=Math.round(w/8);
  const errors=range(2*bound+1).map(i=>{
    const dx=i-bound;
    const residual=mean(range(w-2*bound).map(k=>(traces[1][bound+k]-traces[2][bound+k+dx])**2));
    return {dx,residual};
  });
  errors.sort((a,b)=>a.residual-b.residual);
  const p=rec.parameters;
  return {parameters:p,columns:c,expected_px:w*p.shift_m/p.width_m,observed_px:errors[0].dx,
          observed_m:errors[0].dx*p.width_m/w,residual:errors[0].residual};
}

function harbour({id,rect,rec,w,h,luma}) {
  const p=rec.parameters;
  if(id==='spring'||id==='quiet'){
    const [u,v]=p.plumeUV;
    const cloud=rect((u-.285)/.2,(v-.56)/.16+.032,.125,.027);
    const outside=rect(.41,.78,.125,.027);
    return {cloud,cloudY:sumRGB(cloud),outside,outsideY:sumRGB(outside)};
  }
  const channel=rect(.25,.23,.134,.078);
  const near=rect(.512,.832,.076,.047);
  const result={channel,channelY:sumRGB(channel),near,nearY:sumRGB(near)};
  const glints=[];
  for(let i=0;i<w*h;i++)
    if((i%w)>.68*w && luma[i]>1)
      glints.push([i%w,Math.floor(i/w)]);
  if(glints.length) {
    const xs=glints.map(p=>p[0]),ys=glints.map(p=>p[1]);
    result.bright={n:xs.length,spanX:Math.max(...xs)-Math.min(...xs)+1,spanY:Math.max(...ys)-Math.min(...ys)+1};
  }
  if(!p.moving){
    const sample=({uv:[u,v]})=>rect((u-.5)/.5,(v-.6)/.4,2/w,.66/h);
    // Hold the same non-star tesserae across all four steps. Reproject flat water
    // as in optics.sight. Keep the samples left of the direct reflection.
    const tileIndices=range(17).map(i=>i+2).filter(i=>i%4!==1);
    result.tesserae=tileIndices;
    result.probes=p.treadProbes.map(({depth_m,slab,edge,idealDirect},j)=>{
      function project(i,offset,d) {
        const x=.9+(i+.5)*4.1/32, dy=[3.23,4.27,5.25,6.1][j]+.34*(x-.9)-offset+3.4;
        const r=Math.hypot(x,dy),n=p.ior,h=1.64;
        let lo=0, hi=r;
        for(let i=0;i<50;i++) {
          const t=(lo+hi)*.5;
          if(t+d*t/Math.sqrt(n*n*h*h+(n*n-1)*t*t)>r) hi=t;
          else lo=t;
        }
        const f=dy*lo/r-.012*h;
        return [.5+x*lo/r*Math.hypot(1,.012)/(1.125*f),.5+(h+.012*dy*lo/r)/(1.125*9/16*f)];
      }
      assert(Math.abs(project(12,.165,depth_m-.008)[1]-edge.uv[1])<1e-8);
      const stripY=(offset,d)=>mean(tileIndices.map(i=>sumRGB(sample({uv:project(i,offset,d)}))));
      const stoneY=stripY(.39,depth_m),rimY=stripY(.165,depth_m-.008);
      const stone=sample(slab), rim=sample(edge);
      const a=sumRGB(stone), b=sumRGB(rim);
      return {depth_m,stone,rim,contrast:(a-b)/(a+b),idealDirect,
              strip:{stoneY,rimY,contrast:(stoneY-rimY)/(stoneY+rimY)},
              idealLength_m:slab.down_m+slab.return_m,returnFresnel:slab.fresnel};
    });
  }
  return result;
}

async function main(){
  const ids=process.argv.slice(3).filter(k=>k!=='--save');
  if(!ids.length) ids.push('control','pure','mouth','loss','still','field','drift','quiet','spring','paths','focus','tilt');
  const results={}, prints={}, sources={};
  let device=null;
  for(const id of ids){
    const f=await frame(id);
    device??=f.rec.device;
    assert.deepEqual(f.rec.device,device);
    const {w,h,rec}=f;
    if(save) {
      for(const [name,sha] of Object.entries(rec.source)) {
        if(sources[name] && sources[name]!==sha) throw Error('Mismatched sources '+name);
        sources[name]=sha;
      }
    }
    const value=(id==='paths'? paths : ['focus','tilt'].includes(id)?focus:harbour)(f);
    results[id]={size:[w,h],seed:rec.seed,samples:rec.samples,bounces:rec.volumeBounces,
      version:rec.version,raw:rec.files[id+'.exr'],...value};
    if(save) results[id].webp=hash(plate(id));
    prints[id]=f;
    console.log(id,JSON.stringify(value,round));
  }
  for(const [a,b] of [['control','pure'],['pure','mouth'],['loss','still'],
                     ['still','field'],['field','drift'],['quiet','spring']]){
    if(!(a in prints && b in prints)) continue;
    const x=prints[a],y=prints[b];
    for(const k of ['size','seed','samples','bounces','version'])
      assert.deepEqual(results[a][k],results[b][k]);
    const q=[];
    const plume=a==='quiet';
    for(let i=0;i<x.luma.length;i++){
      const u=(i%x.w)/x.w,v=Math.floor(i/x.w)/x.h;
      if(plume ? u>.18&&u<.79&&v>.44&&v<.6 : u>.28&&u<.68&&v>.536&&v<.92)
        q.push(Math.abs(x.luma[i]-y.luma[i]));
    }
    q.sort((l,r)=>l-r);
    const diff={median:q[Math.floor(q.length*.5)],p90:q[Math.floor(q.length*.9)]};
    results[b].comparedWith={a,...diff};
    console.log(a,b,JSON.stringify(diff,round));
  }
  if(save) fs.writeFileSync(path.join(__dirname,'measurements.json'),
      JSON.stringify({device,sources,results},round,2)+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
