'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const cycles=require('../cycles.cjs');
const R=require('../scene-renderer.cjs');
const I=require('../../library/scenes/engine.js');
const pack=require('../../library/previews.js');
const fs=require('node:fs'),path=require('node:path');
const studio=path.resolve(__dirname,'../..');

test('Cycles device selection and receipts accept only a concrete compatible backend',()=>{
  assert.equal(cycles.preference(' auto '),'AUTO');
  assert.equal(cycles.preference('metal'),'METAL');
  assert.throws(()=>cycles.preference('none'));
  for(const name of cycles.labels){
    assert(cycles.allowed(name,'AUTO'));
    assert.equal(cycles.allowed(name,'GPU'),name!=='CPU');
    assert(cycles.allowed(name,name));
  }
  assert(!cycles.allowed('AUTO','AUTO'));
  const line='CYCLES_DEVICE {"backend":"CUDA","device":"Example"}';
  const progress=[];
  const event=cycles.watch('CUDA',(n,message)=>progress.push({n,message}));
  assert(!event.accept('rendered'));
  assert.throws(()=>event.finish());
  assert(event.accept(line));
  assert(event.accept('CYCLES_SLOT Waiting for another Explorer render'));
  assert.match(progress.at(-1).message,/Waiting.*Example/);
  assert(event.accept('CYCLES_SLOT Acquired after 27.1 s'));
  assert.match(progress.at(-1).message,/Rendering.*CUDA/);
  assert.equal(event.finish().device,'Example');
  event.accept('CYCLES_DEVICE {"backend":"CPU","device":"CPU"}');
  event.accept(line);
  assert.throws(()=>event.finish());
  assert.throws(()=>cycles.recorded(line,'CPU'));
  assert.deepEqual(cycles.environment({CABINET_CUDA:'1'},'CPU'),{NOCTURNE_DEVICE:'CPU'});
});

test('one image per backend and no Blender probe for a complete set of published views',async()=>{
  const controller=new AbortController();
  const old=process.env.NOCTURNE_DEVICE, python=process.env.NOCTURNE_PYTHON;
  try{
    process.env.NOCTURNE_DEVICE='AUTO';
    process.env.NOCTURNE_PYTHON=path.join(studio,'no-such-interpreter');
    const spec=I.create(),settings={width:900,quality:'preview'};
    const backend=await R.backendFor([spec],settings,controller.signal);
    assert.equal(backend,pack.build.device);
    const keys=cycles.labels.map(name=>R.renderKey(spec,settings,R.build(pack.build,name)));
    assert.equal(new Set(keys).size,keys.length);
    assert.deepEqual(R.build(pack.build),pack.build);
    controller.abort();
    await assert.rejects(cycles.resolve({mode:'CPU',signal:controller.signal}),{name:'AbortError'});
  }finally{
    if(old===undefined)delete process.env.NOCTURNE_DEVICE;else process.env.NOCTURNE_DEVICE=old;
    if(python===undefined)delete process.env.NOCTURNE_PYTHON;else process.env.NOCTURNE_PYTHON=python;
  }
});

test('a resumed Star Glass day keeps the first backend without Blender',t=>{
  if(!fs.existsSync(path.join(studio,'scenes/trial/prints.cjs')))return t.skip('Source study only');
  const P=require('../../scenes/trial/prints.cjs');
  const work=path.join(studio,'.work');
  fs.mkdirSync(work,{recursive:true});
  const dir=fs.mkdtempSync(path.join(work,'cycles-choice-'));
  const record=path.join(dir,'0615-off.json');
  try{
    fs.writeFileSync(record,JSON.stringify({plan:{backend:'OPTIX'}}));
    const auto=P.config(['bake','night','--device','AUTO']);
    assert.equal(P.forBatch(auto,dir).backend,'OPTIX');
    assert.throws(()=>P.forBatch({...auto,backend:'CUDA'},dir));
    assert.throws(()=>P.forBatch({...auto,backend:'CPU'},dir));
    assert.equal(P.forBatch({...auto,cmd:'pack'},dir).backend,'OPTIX');
  }finally{
    fs.unlinkSync(record);
    fs.rmdirSync(dir);
  }
});
