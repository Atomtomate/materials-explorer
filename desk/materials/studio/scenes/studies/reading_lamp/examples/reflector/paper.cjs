'use strict';
// A three-point test at the atlas. Read saved evidence without Blender.
// --inspect reads new native records only. --publish freezes the six poses.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {selected,poses}=require('./data.js');
const {motion}=require('../../fitting-data.js').lampFittings;
const slot=path.join(__dirname,'evidence','beam.js');
const book=path.join(__dirname,'evidence','measurements.json');
const folder=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/plates');
const [op,chosen=selected]=process.argv.slice(2);
assert([undefined,'--inspect','--publish'].includes(op));
assert(/^[a-z]+$/.test(chosen));
const read=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const fmt=x=>+x.toFixed(7);
const format=a=>a.map(x=>+x.toFixed(5)).join(' ');
const diff=(a,b)=>a.map((x,i)=>fmt(x-b[i]));
const sum=a=>a.reduce((x,y)=>x+y,0);
const points=[[515,731],[697,676],[820,670]];

function measure(plates,pose,label=chosen){
  const n=Object.keys(poses).indexOf(pose);
  assert(motion[n].angle===poses[pose]);
  const key=stage=>[pose,stage,'beam',label].join('-');
  const [lit,dark]=['night','dark'].map(s=>plates[key(s)]);
  const {compare}=require('./pack.cjs');
  compare(plates,key('night'),key('dark'),['power']);
  assert.deepEqual(lit.beam.lens,dark.beam.lens);
  assert.deepEqual(lit.beam.hitMm,dark.beam.hitMm);
  assert.deepEqual(lit.beam.originMm,dark.beam.originMm);
  assert.equal(lit.beam.panelW,515000);
  assert.equal(dark.beam.panelW,0);
  assert.equal(lit.samples,32);
  assert.equal(lit.settings.angleDeg,poses[pose]);
  const uv=lit.beam.lens[1];
  assert.deepEqual(uv.map((v,i)=>Math.round(v*[1440,960][i])),points[n]);
  for(let i=0;i<2;i++)assert(Math.abs(uv[i]-motion[n].path[1][i])<.00001);
  function regions(img,channel){
    return points.map((_,j)=>{
      const s=img.linear[channel]['paper'+(1+j)];
      assert.equal(s[0],29*29);
      assert(s.slice(1).every(Number.isFinite));
      return s[4];
    });
  }
  const channels={};
  for(const name of ['Noisy','Clean','Glow','Lamp','Panel']){
    const on=regions(lit,name),off=regions(dark,name);
    channels[name]={on,off,rise:diff(on,off)};
  }
  const {Clean:C,Panel:P,Lamp:L}=channels;
  assert(C.off[n]>0&&C.on[n]>C.off[n]);
  assert(P.rise.every(x=>x>0));
  const balance=fmt(P.rise[2]/sum(P.rise));
  const factor=fmt(C.on[n]/C.off[n]);
  console.log(label,pose,'page',lit.beam.page,'target',points[n].join(','),'pre-glow on/off x',factor);
  for(const [name,v] of Object.entries(channels))
    console.log('  '+name+' on-off',format(v.rise));
  const gain=factor.toLocaleString('en-US',{minimumFractionDigits:2,maximumFractionDigits:2});
  const text='With the lamp on, the 29 × 29 px patch of paper at the aiming point is '+gain+
             ' times as bright in the linear image. This measures reflected light before the room glow.';
  return {uv,hitMm:lit.beam.hitMm,angle:poses[pose],text,factor,balance,channels};
}

async function main(){
  const raw=!!op;
  const plates=raw?{}:read(book).plates;
  const results={};
  for(const pose of Object.keys(poses)){
    let pair=['night','dark'].map(t=>[pose,t,'beam',chosen].join('-'));
    if(raw){
      if(op==='--inspect'&&pair.some(k=>!fs.existsSync(path.join(folder,k+'.json'))))continue;
      for(const name of pair){
        const {save,address}=require('./pack.cjs');
        const src=address(name);
        assert(fs.existsSync(src.file),'First archive '+name);
        plates[name]=await save(name);
      }
    }
    results[pose]=measure(plates,pose);
  }
  if(op==='--inspect'){
    const missing=Object.keys(poses).filter(p=>!results[p]);
    if(missing.length)console.log('No complete native pair for',missing.join(', '));
    if(!Object.keys(results).length)process.exitCode=2;
    return;
  }
  assert.equal(chosen,selected);
  const {compare,save,address}=require('./pack.cjs');
  for(const stage of ['night','dark']){
    const stem='atlas-'+stage+'-beam-';
    const name=stem+'fitting';
    if(raw){
      assert(fs.existsSync(address(name).file),'Missing earlier control '+name);
      plates[name]=await save(name);
    }
    const current=stem+selected;
    compare(plates,name,current);
    const a=plates[name].beam,b=plates[current].beam;
    assert.equal(a.page,b.page);
    assert.deepEqual(a.originMm,b.originMm);
    assert.deepEqual(a.lens,b.lens);
    assert.deepEqual(a.hitMm,b.hitMm);
  }
  results.fitting=measure(plates,'atlas','fitting');
  const bytes="'use strict';\nglobalThis.lampBeam="+JSON.stringify(results)+";\n";
  if(op==='--publish'&&!fs.existsSync(slot))fs.writeFileSync(slot,bytes,{flag:'wx'});
  assert.equal(fs.readFileSync(slot,'utf8'),bytes);
  console.log('Right-hand share of the panel contribution across three samples',
              format(Object.keys(poses).map(p=>results[p].balance)));
}
module.exports={measure};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
