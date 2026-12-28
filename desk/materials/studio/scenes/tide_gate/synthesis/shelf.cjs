'use strict';
// Compute the three-row shelf statistic again by solving for the air angle.
// node shelf.cjs PATH_TO_WATER_ASSEMBLY [shelf-base shelf-both ...]
// node shelf.cjs --review PATH_TO_WATER_CACHE  (baseline, historical error, corrected trial)
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,weights,round,planes}=require('./groups.cjs');

const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0), unit=v=>v.map(t=>t/Math.hypot(...v));
const minus=(a,b)=>a.map((v,i)=>v-b[i]);
function inspect(dir,tag){
 const f=path.join(dir,tag+'.json'), r=require(f);
 assert.equal(r.view,'shelf');
 const [w,h]=r.size, [eye,to,lens]=r.camera;
 assert.deepEqual(r.clip,[0,0,w,h]);
 const [a,b,c]=unit(minus(to,eye)),vxy=Math.hypot(a,b);
 const R=[b/vxy,-a/vxy,0],U=[-a*c/vxy,-b*c/vxy,vxy];
 const p=planes(f,r,tag);
 let readout=[];
 for(let [q,d] of r.variant.stairs||[[3.23,.14],[4.27,.35],[5.25,.61],[6.1,.93]]){
   const grab=(distance,rise)=>{
    const rows=[];
    for(let i=0;i<81;i++) {
      const x=2.7+i*.0125, y=q+(r.variant.skew??.34)*(x-.9)-distance;
      const X=x-eye[0],Y=y-eye[1],L=Math.hypot(X,Y);
      let lo=0,hi=Math.atan(L/eye[2]);
      for(let j=0;j<52;j++){
        const angle=(lo+hi)/2, underwater=Math.asin(Math.sin(angle)/1.333);
        if(eye[2]*Math.tan(angle)+(d-rise)*Math.tan(underwater)<L)lo=angle;else hi=angle;
      }
      const ray=[Math.sin(lo)*X/L,Math.sin(lo)*Y/L,-Math.cos(lo)], scale=w*lens/(36*dot(ray,[a,b,c]));
      const u=Math.floor(w/2+scale*dot(ray,R)),v=Math.floor(h/2-scale*dot(ray,U));
      assert(u>=0 && u<w && v>=1 && v<h-1);
      for(let t=v-1;t<=v+1;t++) rows.push({u,v:t,Y:weights.reduce((z,k,i)=>z+k*p[i][t*w+u],0)});
    }
    const ids=rows.map(({u,v})=>w*v+u),ordered=rows.map(r=>r.Y).sort((a,b)=>a-b);
    const peak=rows.find(k=>k.Y===ordered.at(-1)),sum=ordered.reduce((x,y)=>x+y);
    const upper=new Set([...new Set(rows.slice().sort((a,b)=>b.Y-a.Y).map(k=>w*k.v+k.u))].slice(0,5));
    const rest=rows.filter(k=>!upper.has(w*k.v+k.u));
    return {mean:sum/rows.length,unique:new Set(ids).size,median:ordered[121],peak,
      topFiveShare:1-rest.reduce((z,k)=>z+k.Y,0)/sum,topFiveSamples:rows.length-rest.length};
   };
   const s=grab(.52,0),bnd=grab(.123,.008);
   let contrasts={};
   for(let field of ['mean','median']) contrasts[field]=round((s[field]-bnd[field])/(s[field]+bnd[field]));

   readout.push({depth:d,stone:s,tile:bnd,contrasts});
 }
 return {tag,receipt:digest(f),raw:r.files[tag+'.exr'],size:r.size,camera:r.camera,seed:r.seed,samples:r.samples,bands:readout};
}
if(require.main===module) {
  const [dir,...tags]=process.argv.slice(2);
  assert(dir,'Supply the directory containing the shelf exposures');
  const results=dir==='--review'?
    [['assembly','shelf-base'],['assembly','shelf-both'],['aligned','shelf-both']]
      .map(([run,tag])=>({run,...inspect(path.resolve(tags[0],run),tag)})):
    (tags.length?tags:['shelf-base','shelf-both']).map(tag=>inspect(path.resolve(dir),tag));
  for (const r of results) for (const k of ['camera','size','seed','samples']) assert.deepEqual(r[k],results[0][k]);
  console.log(JSON.stringify(results,(_,v)=>typeof v==='number'?round(v):v,2));
}
module.exports={inspect};
