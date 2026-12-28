'use strict';
// node scenes/tide_gate/synthesis/kite.cjs PATH_TO_TIDEGATE_CACHE
// Keep the fitted switch, the common facet masks, and whole-harbour prints separate.
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,json,sharp,luma,quantile,open}=require('../signal/globe/frames.cjs');
const {round}=require('./groups.cjs');
const key=([x,y])=>1024*y+x;
const xy=id=>[id%1024,Math.floor(id/1024)];
const offsets=[-1,1,-1024,1024];
const set=a=>new Set(a.map(key));
const inner=(s,id)=>offsets.every(d=>s.has(id+d));
const q=a=>quantile(a,.5);
const distance=(a,b)=>Math.hypot(...a.map((v,i)=>v-b[i]));
async function paired(root,geometry){
  const fixture={name:'model-4',lock:require('../signal/size/lock.json'),parent:[1024,576],objects:249};
  const tags=['prism','kite'];
  const ids=tags.map(c=>set(geometry[c].masks.stone));
  const mask={};
  for(const name of ['Ice','Deep']){
    const [a,b]=tags.map(c=>set(geometry[c].facets[name]));
    const shared=[...a].filter(i=>b.has(i));
    mask[name]={shared,stone:shared.filter(i=>ids.every(s=>inner(s,i))),
      facet:shared.filter(i=>inner(a,i)&&inner(b,i))};
  }
  assert.deepEqual(geometry.prism.marks,geometry.kite.marks);
  const added=[...ids[1]].filter(i=>!ids[0].has(i));
  const results={};
  for(const tag of tags){
    const files=['on','off'].map(state=>'night-'+tag+'-'+state+'-1');
    const folder=path.join(root,'frames');
    const [on,off]=await Promise.all(files.map(name=>open(folder,name,fixture)));
    for(const k of ['sensor','camera','source','seed','samples','natural','device','version','treatment']){
      assert.deepEqual(on.rec[k],off.rec[k],k);
    }
    const marks={};
    for(const id of ['near','far']){
      const points=geometry.kite.marks[id].ids;
      marks[id]={n:points.length,blue:on.average('combined',points)[2]-off.average('combined',points)[2],
        star:on.average('star',points)[2]};
    }
    const cuts={};
    for(const selection of ['shared','stone','facet']){
      const [a,b]=['Ice','Deep'].map(k=>mask[k][selection]);
      const by=arr=>q(arr.map(i=>luma(on.print(xy(i)))));
      cuts[selection]={n:[a.length,b.length],split:by(a)-by(b)};
    }
    results[tag]={receipts:files.map(name=>digest(path.join(folder,name+'.json'))),
      seed:on.rec.seed,samples:on.rec.samples,marks,cuts};
  }
  return {added:added.length,results};
}
async function harbour(root,view){
  const stone=set(view.masks.stone),edges=[];
  for(const i of stone)for(const d of offsets)if(!stone.has(i+d))edges.push([i,i+d]);
  const distinct=[0,1].map(n=>[...new Set(edges.map(e=>e[n]))]);
  const stats=(a,b)=>{
    const values=edges.map(([i,j])=>distance(a(i),b(j)));
    return {median:q(values),weak:values.filter(v=>v<15).length};
  };
  const photos={},results={};
  for(const model of ['model-7c','model-8','model-9']){
    const folder=path.join(root,model),file=ext=>path.join(folder,'day.'+ext);
    const rec=json(file('json'));
    assert.equal(rec.files['day.png'],digest(file('png')));
    assert.deepEqual(rec.size,[1024,576]);assert.equal(rec.exposure,0);
    const data=await sharp(file('png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
    assert.equal(data.length,1024*576*3);
    const get=i=>[0,1,2].map(c=>data[3*i+c]);
    photos[model]={get,rec};
    results[model]={receipt:digest(file('json')),samples:rec.samples,...stats(get,get)};
  }
  const a=photos['model-7c'],b=photos['model-8'];
  for(const k of ['glass/option.py','glass/shoulder.py','glass/window.py','glass/module.py','inventory/armillary.py',
     'retainers.py','signal/module.py','signal/prism.py','signal/kite.py']){
    assert(a.rec.source[k]);assert.equal(a.rec.source[k],b.rec.source[k]);
  }
  for(const k of ['camera','size','natural','seed','samples','device','exposure','volumeBounces','lights'])
    assert.deepEqual(a.rec[k],b.rec[k],k);
  // Change the selected print neighbour alone. This is arithmetic on samples.
  const mixed={oldCentreNewNeighbour:stats(a.get,b.get),newCentreOldNeighbour:stats(b.get,a.get)};
  const shifts=distinct.map(ix=>({n:ix.length,median:q(ix.map(i=>distance(a.get(i),b.get(i))))}));
  return {crossings:edges.length,shifts,results,mixed};
}
async function inspect(dir){
  const root=path.join(dir,'signal','globe-4'),geometry={},digests={};
  for(const cut of ['prism','kite']){
    const file=path.join(root,'geometry',cut+'.json');
    geometry[cut]=json(file).view;digests[cut]=digest(file);
  }
  const output={digests,pair:await paired(root,geometry),edge:await harbour(path.join(dir,'joint'),geometry.kite)};
  const [ref,wide]=['prism','kite'].map(c=>json(path.join(root,'geometry',c+'.json')).budget);
  const total=(areas,source)=>ref.total.map((_,i)=>Object.entries(areas.faces).reduce((sum,[k,f])=>
    sum+Math.PI*1e-6*f.areaMm2*source.faces[k].radiance*f.rgb[i],0));
  for(const item of [ref,wide])total(item,item).forEach((v,i)=>assert(Math.abs(v-item.total[i])<1e-7));
  const held=total(wide,ref).map((v,i)=>v/ref.total[i]);
  output.power={prism:ref.total,kite:wide.total,oldRadianceRatio:held};
  return JSON.parse(JSON.stringify(output,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect};
