'use strict';
// node --test composer/qa/scene-trial.test.cjs — offline, no Blender or rendered outputs.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const S=require('../../library/station/engine.js');
const {design,loadMasters,ruby}=require('../scene-trial.cjs');
const locks=S.keys.filter(k=>!/^(environment|light|medium)\./.test(k));
const master=rig=>S.create({'environment.id':rig},locks);
const bytes=spec=>Buffer.from(JSON.stringify(spec,null,2)+'\r\n');

test('offline handoff contains the same locked assembly with two different rigs',async ()=>{
  const bytes=await require('../handoff.cjs').handoff();
  const archive=await require('jszip').loadAsync(bytes,{checkCRC32:true});
  assert.deepEqual(Object.keys(archive.files).sort(),['BRIEF.md','platform.json','platform.webp','window.json','window.webp']);
  const {window,platform}=await loadMasters();
  for(const [name,doc] of Object.entries({window,platform})){
    assert.equal(await archive.file(name+'.json').async('text'),doc.text);
  }
  assert.equal(locks.length,22);
  for(const [doc,rig] of [[window,'parlour'],[platform,'platform']]){
    assert.deepEqual(doc.scene,S.resolve(master(rig)));
    assert.deepEqual(S.parse(doc.text),doc.scene.spec);
    for(const key of locks)assert.throws(()=>S.patch(doc.scene.spec,{[key]:doc.scene.spec.values[key]}),
      e=>e.issue?.code==='LOCKED'&&e.issue.path==='/values/'+key,key);
  }
  assert.deepEqual(S.patch(window.scene.spec,{'environment.id':'platform'}),platform.scene.spec);
});

test('saved front-facing designs preserve original text, locks and permitted edits',()=>{
  const saved=fs.readFileSync(require.resolve('../../library/station/examples/ruby.json'));
  const {scene,text}=design(saved);
  assert.equal(text,saved.toString());
  const edited=S.patch(scene.spec,{'gauge.reading':28,'lamp.power':.42,'light.kelvin':3200});
  const data=bytes(edited),result=design(data);
  assert.equal(result.text,data.toString());
  assert.deepEqual(result.scene,S.resolve(edited));
  assert.deepEqual(result.scene.spec.locks,scene.spec.locks);
  assert.throws(()=>S.patch(result.scene.spec,{'lamp.lens':'green'}),e=>e.issue?.code==='LOCKED');
});

test('malformed, inconsistent and off-axis inputs fail before assembly',()=>{
  assert.throws(()=>design(Buffer.from('{"model":')),e=>e.issue?.code==='INVALID_JSON');
  const spec=S.create();
  assert.throws(()=>design(bytes({...spec,instances:spec.instances.slice(0,2)})),e=>e.issue?.code==='MISSING_INSTANCE');
  assert.throws(()=>design(bytes({...spec,camera:{...spec.camera,yawDeg:12}})),e=>e.issue?.code==='INCONSISTENT_SCENE');
  for(const values of [{'scene.yawDeg':12},{'scene.tiltDeg':-9},{'scene.view':'lamp'}])
    assert.throws(()=>design(bytes(S.create(values))),/full, front-facing Station/);
});

test('ruby changes exactly four authored values on an editable copy of either master',()=>{
  const changes={'gauge.reading':38,'lamp.lens':'ruby','lamp.power':.35,'materials.alloy':'copper'};
  for(const rig of ['parlour','platform']){
    const original=design(bytes(master(rig))),before=structuredClone(original);
    const variant=ruby(original);
    assert.deepEqual(original,before);
    const spec=variant.scene.spec;
    assert.deepEqual(spec.locks,[]);
    const delta=S.diff(before.scene.spec,spec).values;
    assert.deepEqual(Object.fromEntries(delta.map(d=>[d.path,d.after])),changes);
    assert.deepEqual(variant.scene,S.resolve(S.create({...before.scene.spec.values,...changes})));
    assert.deepEqual(design(Buffer.from(variant.text)),variant);
    for(const key of ['gauge.alloy','lamp.alloy'])assert.equal(variant.scene.values[key],'copper');
  }
});

test('mutually exclusive CLI options are rejected before invoking Python or reading a design',()=>{
  for(const [args,message] of [
    [['--check','--draft'],/either --draft or --check/],
    [['--design','absent.json','--cross'],/--design .*cannot be combined/],
    [['window','--publish'],/only the complete final set/]
  ]){
    const run=spawnSync(process.execPath,[require.resolve('../scene-trial.cjs'),...args],{
      env:{...process.env,NOCTURNE_PYTHON:path.join(__dirname,'no-python')},
      encoding:'utf8',windowsHide:true,timeout:30000
    });
    assert.equal(run.status,1,run.error?.message||run.stderr);
    assert.equal(run.stdout,'');
    assert.match(run.stderr,message);
  }
});
