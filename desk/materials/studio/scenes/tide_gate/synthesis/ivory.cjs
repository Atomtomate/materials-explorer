'use strict';
// node scenes/tide_gate/synthesis/ivory.cjs PATH_TO_TIDEGATE_CACHE
// Keep the projected sampling weights separate from native pixel counts.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,round}=require('./groups.cjs');
const {planes,digest:hash}=require('../bench/layers.cjs');
const flatten=([x,y])=>1024*y+x;
const json=f=>JSON.parse(fs.readFileSync(f));
function inspect(root){
  const archive=path.resolve(__dirname,'../signal/globe/sites.json');
  const sites=json(archive);
  assert.deepEqual(sites.parent,[2048,1152]);
  const geometry=path.join(root,'signal/globe-4','geometry','kite.json'),{view}=json(geometry);
  const mask=new Set(view.masks.witness.map(flatten));
  const sets={},rows=[];
  for(const name of ['near','far']){
    const high=sites.targets[name].pixels,site=view.marks[name];
    assert.equal(hash(JSON.stringify(high).replace(/,/g,', ')),site.twiceStamp);
    const weighted=high.map(([x,y])=>flatten([Math.floor(x/2),Math.floor(y/2)]));
    const native=site.ids.map(flatten),unique=[...new Set(weighted)];
    assert([...unique,...native].every(i=>mask.has(i)));
    assert.equal(new Set(native).size,native.length);
    sets[name]={weighted,unique,native};
  }
  const sets2=[require('./diagnostic.json'),require('./inlet-10.json')];
  let reference;
  for(const list of sets2)for(const {run,tag,receipt,starBlue} of list){
    const folder=path.join(root,'joint',run),file=path.join(folder,tag+'.json'),rec=json(file);
    assert.equal(digest(file),receipt);
    assert.equal(rec.fit.glass,'octant');assert.equal(rec.fit.signal,'kite');
    assert.deepEqual(rec.size,[1024,576]);
    if(!reference)reference=rec;
    assert.deepEqual(rec.camera,reference.camera);
    for(const k of ['glass/option.py','glass/shoulder.py','glass/module.py','signal/kite.py','signal/module.py']){
      assert(rec.source[k]);assert.equal(rec.source[k],reference.source[k]);
    }
    const blue=planes(folder,tag+'-Star',rec)[2];
    const record={run,tag,receipt};
    const summarize=ids=>({n:ids.length,blue:ids.reduce((s,i)=>s+blue[i],0)/ids.length});
    for(const kind of ['weighted','unique','native']){
      const near=summarize(sets.near[kind]),far=summarize(sets.far[kind]);
      record[kind]={near,far,ratio:far.blue?near.blue/far.blue:null};
    }
    if(tag!=='day')record.radii=starBlue.near.map((v,i)=>v.meanB/starBlue.far[i].meanB);
    rows.push(record);
  }
  return JSON.parse(JSON.stringify({geometry:digest(geometry),sites:digest(archive),rows},
    (_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect};
