'use strict';
// A single physical crop, three measured passes. Channel means remain scene linear.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
const {stats}=require('./mosaic.cjs');
const luma=[.2126,.7152,.0722];
function run(dir,base,seed,samples,modes){
  const read=(name,where=dir)=>JSON.parse(fs.readFileSync(path.join(where,name+'.json')));
  const root=path.dirname(base),prefix=path.basename(base).replace(/-mapped$/,'');
  const lock=read(prefix+'-mapped.returned',root);
  const control=read(prefix+'-mapped',root);
  assert.equal(lock.input,control.parts.incident.measured);
  const set={};
  let ref;
  for(const name of modes){
    const tag=name+'-'+seed+'-'+samples;
    const r=read(tag);
    assert.equal(r.case,name);
    assert.equal(r.sha,lock.sha);
    if(ref)for(const k of ['version','sha','clip','samples','seed','source','device'])assert.deepEqual(ref[k],r[k]);
    else ref=r;
    const [x0,y0,x1,y1]=r.clip,[w,h]=r.size;
    assert.equal(x1-x0,w);assert.equal(y1-y0,h);
    const data={};
    for(const [key,suf] of [['total',''],['sky','-Natural'],['sun','-Source']]){
      const raw=planes(dir,tag+suf,r);
      data[key]=Array.from({length:w*h},(_,i)=>luma.reduce((s,v,k)=>s+v*raw[k][i],0));
    }
    data.other=data.total.map((v,i)=>v-data.sky[i]-data.sun[i]);
    if(['native','blocked','mapped'].includes(name)){
      const orig=read(prefix+'-'+name,root);
      if(orig.seed===r.seed&&orig.samples===r.samples){
        const full=planes(root,prefix+'-'+name,orig);
        assert.equal(orig.size[0],control.size[0]);
        data.delta=data.total.map((v,i)=>{
          const j=(y0+Math.floor(i/w))*orig.size[0]+x0+i%w;
          return v-luma.reduce((s,c,k)=>s+c*full[k][j],0);
        });
      }
    }
    const result={sha:digest(fs.readFileSync(path.join(dir,tag+'.json'))),clamp:r.clamp,tree:r.tree};
    for(const [k,v] of Object.entries(data))result[k]=stats(v);
    console.log(tag,...['total','sky','sun','other','delta'].map(k=>result[k]?.mean.toFixed(7)||'-'));
    set[name]=result;
  }
  const output={sha:lock.sha,seed:ref.seed,samples:ref.samples,region:ref.clip,device:ref.device,cases:set};
  fs.writeFileSync(path.join(dir,'summary-'+seed+'-'+samples+'.json'),JSON.stringify(output,null,2)+'\n');
  return output;
}
module.exports={run};
if(require.main===module){
  const [dir,base,seed,spp,...modes]=process.argv.slice(2);
  console.log('patch · total · sky · sun · local · vs full frame');
  run(dir,base,seed,spp,modes);
}
