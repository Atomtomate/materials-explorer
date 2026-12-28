'use strict';
// node scenes/tide_gate/synthesis/rebound.cjs PATH_TO_JOINT
// Compare source exclusion, a map and disjoint path selections on one fixed step.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('../bench/layers.cjs');
const sum=p=>p.reduce((s,n)=>s+n,0);
const minus=(a,b)=>a.map((v,k)=>v-b[k]);
function stats(p){
  const q=p.slice().sort((a,b)=>a-b);
  return {mean:sum(q)/q.length,meanAbsolute:sum(q.map(Math.abs))/q.length,
    median:(q[q.length/2-1]+q[q.length/2])/2,min:q[0],max:q.at(-1),
    dark:q.filter(x=>x<0).length,zero:q.filter(x=>!x).length,bright:q.filter(x=>x>0).length};
}
function inspect(joint){
  const frames={},records={};
  let reference;
  for(const [j,names] of [['native','sham','blocked','mapped'],['linear','linearoff'],['bent','cross','rest','rebound']].entries()){
    const folder=path.join(joint,'account-'+(j+1));
    for(const name of names){
      const tag=name+'-1827-80';
      const rec=fs.readFileSync(path.join(folder,tag+'.json')),f=JSON.parse(rec);
      const {sha,device,samples,seed,clip,size,clamp,version,source,tree}=f;
      const fixed={sha,device,samples,seed,clip,size,clamp,version};
      if(!reference)reference=fixed;
      assert.deepEqual(reference,fixed);
      assert.deepEqual([f.case,seed,samples,clip,size,device.backend,tree],
        [name,1827,80,[256,120,320,148],[64,28],'CPU',j!==1]);
      const load=suffix=>{
        const [r,g,b]=planes(folder,tag+suffix,f);
        return Array.from(r,(v,i)=>.2126*v+.7152*g[i]+.0722*b[i]);
      };
      frames[name]={full:load(''),natural:load('-Natural'),sun:load('-Source')};
      records[name]={receipt:digest(rec),source,tree,
        Y:Object.fromEntries(Object.entries(frames[name]).map(([k,p])=>[k,sum(p)/p.length]))};
    }
  }
  for(const list of [['native','sham','blocked','mapped','linear','linearoff'],['bent','cross','rest','rebound']])
    assert.equal(new Set(list.map(k=>records[k].source)).size,1);
  const pairs={};
  for(const [a,b] of [['native','sham'],['native','blocked'],['linear','linearoff'],['blocked','mapped'],['rest','rebound'],['bent','rebound']])
    pairs[a+'-'+b]=Object.fromEntries(['full','natural','sun'].map(k=>[k,stats(minus(frames[b][k],frames[a][k]))]));
  const {bent,cross,rest,rebound}=frames;
  const residual=stats(minus(minus(bent.sun,rest.sun),cross.sun));
  const map=minus(rebound.natural,rest.natural),removed=cross.sun;
  const normalize=p=>{const scale=sum(p);assert(scale>0);return p.map(v=>v/scale)};
  const scaled=minus(normalize(map),normalize(removed));
  const support={map:stats(map),removed:stats(removed),
    unequalShare:sum(scaled.map(Math.abs))/2,
    tileShare:[]};
  // Aggregate both distributions before taking distances to limit individual pixel noise.
  for(const n of [1,2,4,8,16]){
    const tiles=new Map();
    scaled.forEach((v,i)=>{
      const x=i%64,y=Math.floor(i/64),key=Math.floor(x/n)+64*Math.floor(y/n);
      tiles.set(key,(tiles.get(key)||0)+v);
    });
    support.tileShare.push({n,tiles:tiles.size,share:sum([...tiles.values()].map(Math.abs))/2});
  }
  return {fixed:reference,records,pairs,residual,support};
}
if(require.main===module) console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect};
