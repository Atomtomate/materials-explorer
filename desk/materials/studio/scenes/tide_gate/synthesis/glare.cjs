'use strict';
// node glare.cjs /path/to/joint/lenses-1 dawn
// Read three matched exposures. No changes to the host meter or its cache.
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,round,sourceSet}=require('./groups.cjs');
const {load}=require('../bench/mosaic.cjs');
const {held,masks}=require('../bench/angle.cjs');

const sum=v=>v.reduce((a,b)=>a+b,0);
const mean=v=>sum(v)/v.length;
const mid=v=>v.slice().sort((a,b)=>a-b)[Math.floor(v.length/2)];
function fresnel(degrees,n){
  const c=Math.cos(degrees*Math.PI/180);
  const t=Math.sqrt(1-(1-c*c)/(n*n));
  return {s:((c-n*t)/(c+n*t))**2,p:((n*c-t)/(n*c+t))**2};
}
function summary(ids,planes){
  const [neutral,up,right]=planes.map(v=>ids.map(i=>v[i]));
  const total=sum(neutral);
  assert(total>0);
  const errors=neutral.map((v,i)=>(up[i]+right[i])/2-v);
  const diff=up.map((v,i)=>v-right[i]);
  return {n:neutral.length,mean:[neutral,up,right].map(mean),
    signedRecovery:sum(errors)/total,absoluteRecovery:sum(errors.map(Math.abs))/total,
    medianDelta:mid(diff),medianAbsDelta:mid(diff.map(Math.abs)),
    darkerUp:diff.filter(v=>v<0).length,brighterUp:diff.filter(v=>v>0).length};
}
async function inspect(dir,mood){
  const frames=[];
  for(const label of ['neutral','up','right'])frames.push(await load(dir,mood+'-'+label));
  const rec=held(frames);
  const {size,clip,fullSize,seed,samples,parts:{analyser:setup}}=rec;
  assert(setup.cameraOnly);assert.equal(setup.compensationStops,1);
  const planes=frames.map(f=>f.pixels);
  const regions={};
  for(const {key,indices,angles} of masks(rec).rows){
    const coefficients=angles.map(a=>fresnel(a,setup.ior));
    const sorted=indices.slice().sort((i,j)=>planes[0][i]-planes[0][j]);
    const cut=sorted.slice(0,sorted.length-Math.ceil(.01*sorted.length));
    const result=regions[key]={};
    if(!['dock','rod'].includes(key)){
      result.flat={angle:mean(angles),p:mean(coefficients.map(r=>r.p)),s:mean(coefficients.map(r=>r.s))};
    }
    result.all=summary(indices,planes);
    result.excludingBright=summary(cut,planes);
    // Reference-only clipping can preferentially remove positive neutral residuals.
    // Apply the union of each frame's bright tail at common coordinates as a second check.
    const rejected=new Set();
    for(const plane of planes)for(const i of indices.slice().sort((i,j)=>plane[j]-plane[i])
      .slice(0,Math.ceil(indices.length*.01)))rejected.add(i);
    const keep=indices.filter(i=>!rejected.has(i));
    result.sharedCut=summary(keep,planes);
    result.rawMedian=planes.map(plane=>mid(indices.map(i=>plane[i])));
    result.display=frames.map(f=>mean(indices.map(i=>f.display[i])));
  }
  const comparisons={};
  const ratio=(x,y)=>(x-y)/(x+y);
  for(const key of ['band','edge'])for(let i=1;i<=4;i++){
    const a=regions['stone'+i],b=regions[key+i];
    const compare=(x,y,op=ratio)=>x.map((v,k)=>op(v,y[k]));
    comparisons[key+i]={byMean:compare(a.all.mean,b.all.mean),
      byMedian:compare(a.rawMedian,b.rawMedian),bySharedCut:compare(a.sharedCut.mean,b.sharedCut.mean),
      print:compare(a.display,b.display,(x,y)=>x-y)};
  }
  const receipts=Object.fromEntries(frames.map(f=>[f.name,digest(path.join(dir,f.name+'.json'))]));
  const data={mood,setup,size,clip,fullSize,seed,samples,sourceSet:sourceSet(rec.source),receipts,regions,comparisons};
  return JSON.parse(JSON.stringify(data,(_,v)=>typeof v==='number'?round(v):v));
}
if(require.main===module)inspect(process.argv[2],process.argv[3]||'dawn')
  .then(v=>console.log(JSON.stringify(v,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={fresnel,summary,inspect};
