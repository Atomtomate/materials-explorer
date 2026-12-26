'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const single=require('../scenes/engine.js');
const station=require('../station/engine.js');
const {engine:I,studio:S,gauge}=require('../editor.js');

const rejects=code=>error=>error.issue?.code===code;

test('each published comparison is exactly one explicit edit with a fixed reading, lens, geometry and camera',()=>{
  const {study}=require('../editor.js');
  for(const [name,path] of [['shared-alloy','materials.alloy'],['lamp-alloy','lamp.alloy'],['station-light','environment.id']]){
    const {before,after}=study(name);
    assert.deepEqual(I.diff(before,after).values.map(d=>d.path),[path]);
    assert.deepEqual(before.instances.map(i=>i.transform),after.instances.map(i=>i.transform));
    assert.deepEqual(before.camera,after.camera);
    for(const k of ['gauge.reading','lamp.power','lamp.lens'])assert.equal(before.values[k],after.values[k]);
    assert.deepEqual(I.resolve(before).mechanism,I.resolve(after).mechanism);
  }
  assert.equal(study('__proto__'),null);
});

test('mounting a station carries one gauge and honours locked framing on all three original hosts',()=>{
  const base=single.create({'scene.view':'movement','gauge.reading':71,'gauge.label':'PRESSURE',
    'materials.alloy':'copper','gauge.wear':0.66,'light.azimuthDeg':-37,'scene.tiltDeg':-9},
    ['scene.view','scene.tiltDeg','gauge.label','gauge.reading','gauge.alloy','light.azimuthDeg']);
  const panel=I.mount(base,'station');
  assert.equal(panel.model,station.catalog.model);
  assert.equal(panel.values['scene.yawDeg'],0);
  assert.equal(panel.values['scene.tiltDeg'],-9);
  assert.equal(panel.values['scene.view'],'movement');
  assert.equal(I.resolve(panel).values['lamp.alloy'],'copper');
  assert.deepEqual(I.resolve(panel).mechanism,I.resolve(base).mechanism);
  assert.deepEqual(gauge(panel),station.projectGauge(panel));
  for(const host of ['control','cabinet','cuff']){
    const next=I.mount(panel,host);
    assert.deepEqual(next,I.mount(base,host));
    assert.deepEqual(next.locks,base.locks);
    assert.equal(next.model,single.catalog.model);
    assert.deepEqual(I.mount(next,'station',panel),panel);
  }
  for(const doc of [base,panel]){
    const locked=I.locks(doc,['scene.host']);
    for(const host of ['control','station','cabinet'].filter(h=>h!==doc.values['scene.host']))
      assert.throws(()=>I.mount(locked,host),rejects('LOCKED'));
  }
  const lamp=station.create({'scene.view':'lamp'},['scene.view']);
  assert.throws(()=>I.mount(lamp,'cuff'),rejects('LOCKED'));
  assert.equal(I.mount(I.locks(lamp,[]),'cuff').values['scene.view'],'full');
});

test('returning to the panel restores local edits and protects a previously locked inherited finish',()=>{
  const ruby=require('../station/examples/ruby.json');
  const control=I.mount(ruby,'control');
  const revised=I.patch(control,{'gauge.reading':42,'materials.alloy':'copper'});
  const next=I.mount(revised,'station',ruby);
  assert.deepEqual(next,I.patch(ruby,{'gauge.reading':42,'materials.alloy':'copper'}));
  assert.equal(I.resolve(next).values['lamp.alloy'],'nickel');
  assert.equal(next.values['lamp.lens'],'ruby');
  assert.deepEqual(next.locks,ruby.locks);
  const locked=station.create({},['lamp.alloy','lamp.wear','lamp.roughness']);
  for(const [key,value] of [['materials.alloy','copper'],['materials.wear',0.15],['materials.roughness',0.71]]){
    const changed=I.patch(I.mount(locked,'cabinet'),{[key]:value});
    assert.throws(()=>I.mount(changed,'station',locked),rejects('LOCKED'));
    assert.equal(changed.values[key],value);
  }
});

test('editor handles original and station links, JSON, distinct recipes, matrices and mixed pins',async()=>{
  const initial=I.create();
  const panel=I.mount(initial,'station');
  assert.deepEqual(initial,single.create());
  assert.deepEqual(panel,station.create());
  assert.deepEqual(I.matrix('station'),station.matrix());
  assert.deepEqual(I.matrix(),single.matrix());
  assert.equal(I.matrixId(panel),I.matrixId(initial));
  const pin=I.diff(initial,panel);
  assert.deepEqual(pin.values.filter(d=>d.path.startsWith('lamp.')).map(d=>d.path),
    station.keys.filter(k=>k.startsWith('lamp.')));
  for(const doc of [panel,initial,require('../station/examples/green.json')]){
    assert.deepEqual(I.fromHash(I.link(doc).slice(10)),doc);
    assert.deepEqual(S.readDesign(doc),doc);
    assert.deepEqual(await S.importFile(new Blob([JSON.stringify(doc)]),initial),doc);
    assert.ok(S.launchURL(doc).endsWith('/library/'+I.link(doc)));
    assert.throws(()=>I.fromHash('#spec='+encodeURIComponent(JSON.stringify({...doc,unexpected:true}))),e=>!!e.issue);
  }
  const red=station.catalog.recipes.find(r=>r.id==='ruby');
  assert.deepEqual(S.readDesign(red,panel),station.patch(panel,red.changes));
  assert.throws(()=>S.readDesign(red,initial),rejects('WRONG_MODEL'));
  assert.throws(()=>S.settings({views:['lamp']},initial),rejects('VIEWS'));
  assert.deepEqual(S.settings({views:['lamp']},panel).views,['lamp']);
});

test('locked values reject an entire patch and changing only the source keeps the image reusable',()=>{
  const base=station.create();
  const inherited=I.locks(base,['lamp.alloy']);
  const local=I.patch(base,{'lamp.alloy':'brass'});
  assert.equal(S.identity(inherited),S.identity(local));
  assert.deepEqual(I.diff(base,local).sources.map(d=>d.path),['lamp.alloy']);
  assert.deepEqual(I.diff(base,local).effective,[]);
  assert.throws(()=>I.patch(inherited,{'materials.alloy':'copper','gauge.reading':0}),rejects('LOCKED'));
  assert.equal(I.resolve(inherited).values['gauge.reading'],65);
  const copper=I.patch(base,{'materials.alloy':'copper'});
  assert.deepEqual(I.diff(base,copper).effective.map(d=>d.path).sort(),['gauge.alloy','lamp.alloy','materials.alloy']);
  const separate=I.patch(copper,{'lamp.alloy':'nickel'});
  assert.deepEqual(I.diff(copper,separate).effective.map(d=>d.path),['lamp.alloy']);
  assert.deepEqual(separate.instances[2].bindings.lampLens,base.instances[2].bindings.lampLens);
  assert.deepEqual(separate.camera,base.camera);
  assert.deepEqual(separate.instances.map(i=>i.transform),base.instances.map(i=>i.transform));
  assert.notEqual(S.identity(separate),S.identity(copper));
});
