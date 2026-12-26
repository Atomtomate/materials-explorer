'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const I = require('../scenes/engine.js');
const {catalog,keys} = I;
const {axes,component,hosts,materials,environments} = catalog;
const defaults = I.create();
const pose = doc => I.resolve(doc).mechanism;
const changes = id => catalog.recipes.find(r => r.id === id).changes;
const copy = structuredClone;

function invalid(fn,code,path) {
  assert.throws(fn,error => {
    assert.ok(error instanceof I.InputError, String(error));
    assert.equal(error.issue.code,code,error.message);
    if (path !== undefined) assert.equal(error.issue.path,path);
    assert.ok(error.issue.message);
    return true;
  });
}
function altered(edit,code,path) {
  const spec = copy(defaults);
  edit(spec);
  invalid(()=>I.resolve(spec),code,path);
}

test('published schema, offline definitions and fixtures match the five source files',()=>{
  require('../scenes/compile.js')(true);
  assert.deepEqual(require('../scenes/schema.json'),I.schema);
  assert.equal(I.schema.properties.model.const,'nocturne.scene@1');
  assert.equal(keys.length,25);
  assert.deepEqual(I.schema.properties.values.required,keys);
  assert.deepEqual(I.schema.properties.locks.items.enum,keys);
  assert.equal(catalog.facets.length,13);
  assert.deepEqual(catalog.facets.flatMap(f=>f.paths??[]).sort(),[...keys].sort());
  const dial = require('../../patterns/engine.js');
  const choices = field => field.options.map(o => o.value);
  for (const [k,v] of [['gauge.construction','dial.detail'],['presentation.style','view.style']])
    assert.deepEqual(choices(axes[k]),choices(dial.catalog.axes[v]));
  for (const k of keys) {
    const a = axes[k];
    assert.equal(defaults.values[k],a.default);
    assert.ok(a.affects.length && a.description && a.label);
    assert.ok(catalog.components.some(c=>c.id===a.component));
    assert.ok(catalog.facets.find(f=>f.id===a.facet).paths.includes(k));
  }
  for (const old of [dial,require('../../composer/design.js')]) {
    const spec = old.create();
    invalid(()=>I.canonical(spec),'WRONG_MODEL','/model');
    assert.deepEqual(old.fromHash(old.link(spec).slice(10)),spec);
  }
});

test('each fixture round trips with stable IDs, typed slot versions and a flush transform',()=>{
  const frame = component.attachments.find(f=>f.id==='mount.back');
  for (const host of hosts) {
    const example = require('../scenes/examples/'+host.id+'.json');
    const r = I.resolve(I.parse('\uFEFF'+JSON.stringify(example)));
    const [parent,child] = r.instances;
    assert.deepEqual(r.spec,example);
    assert.deepEqual(I.fromHash(I.link(example).slice(10)),example);
    assert.deepEqual(I.canonical({...example,instances:[child,parent]}),example);
    assert.equal(parent.component,host.component);
    assert.equal(child.component,component.id);
    assert.equal(child.id,'gauge');
    assert.equal(child.parent,parent.id);
    assert.equal(child.frame,frame.id);
    const socket = host.sockets.find(s=>s.id===child.socket);
    assert.equal(socket.frame,child.frame);
    assert.deepEqual(child.transform.translationMm.map((x,i)=>x+frame.originMm[i]),socket.originMm);
    assert.deepEqual(child.transform.rotationDeg,frame.rotationDeg);
    assert.equal(child.transform.scale,1);
    assert.equal(r.values['gauge.reading'],65);
    assert.equal(r.mechanism.pointerClockwiseDeg,40.5);
    assert.deepEqual(r.materials,{alloy:{id:'brass',version:1},leather:{id:'saddle',version:1}});
    assert.deepEqual(r.spec.locks,['materials.alloy','materials.leather','gauge.alloy']);
    assert.equal(r.seed,23);
    assert.deepEqual(r.output,host.id==='control'?{width:96,height:48}:{width:1200,height:600});
    for (const [instance,def] of [[parent,host],[child,component]]) {
      assert.deepEqual(Object.keys(instance.bindings),def.slots.map(slot=>slot.id));
      for (const {id,type} of def.slots) {
        const binding = instance.bindings[id];
        const material = materials.find(m=>m.id===binding.id);
        assert.equal(binding.version,material.version);
        assert.equal(material.type,type);
      }
    }
  }
});

test('malformed graphs, stale assignments, unknown versions and invalid transforms report exact paths',()=>{
  altered(s=>s.instances.push(copy(s.instances[0])),'DUPLICATE_ID','/instances/2/id');
  altered(s=>s.instances.pop(),'MISSING_INSTANCE','/instances');
  altered(s=>s.instances[1].id='other','UNKNOWN_INSTANCE','/instances/1/id');
  altered(s=>s.instances[0].parent='gauge','CYCLE','/instances/1/parent');
  altered(s=>s.instances[0].parent='host','CYCLE','/instances/0/parent');
  altered(s=>s.instances[1].parent='lost','MISSING_PARENT','/instances/1/parent');
  altered(s=>s.instances[1].component='nocturne.gauge@2','UNKNOWN_COMPONENT','/instances/1/component');
  altered(s=>s.instances[1].frame='front','UNKNOWN_FRAME','/instances/1/frame');
  altered(s=>s.instances[1].socket='pivot','UNKNOWN_SOCKET','/instances/1/socket');
  altered(s=>delete s.instances[1].socket,'MISSING_FIELD','/instances/1/socket');
  altered(s=>delete s.instances[1].bindings.cover,'MISSING_FIELD','/instances/1/bindings/cover');
  altered(s=>delete s.instances[1].bindings.cover.version,'MISSING_FIELD','/instances/1/bindings/cover/version');
  altered(s=>s.instances[1].bindings.cover.id='brass','INVALID_BINDING','/instances/1/bindings/cover/id');
  altered(s=>s.instances[1].bindings.housing.version=2,'UNKNOWN_VERSION','/instances/1/bindings/housing/version');
  altered(s=>s.instances[1].overrides['gauge.reading']=10,'INCONSISTENT_SCENE','/instances/1/overrides/gauge.reading');
  altered(s=>s.materials.alloy.version=0,'UNKNOWN_VERSION','/materials/alloy/version');
  altered(s=>s.environment.version=2,'UNKNOWN_VERSION','/environment/version');
  altered(s=>s.environment.reference='canal','INCONSISTENT_SCENE','/environment/reference');
  altered(s=>s.camera.centerMm[0]=1,'INCONSISTENT_SCENE','/camera/centerMm/0');
  altered(s=>s.output.width=960,'INCONSISTENT_SCENE','/output/width');
  altered(s=>s.seed=22,'INCONSISTENT_SCENE','/seed');
  for (const v of [NaN,Infinity,-Infinity,1,'0',null]) {
    altered(s=>s.instances[1].transform.translationMm[2]=v,'INVALID_TRANSFORM','/instances/1/transform/translationMm/2');
    altered(s=>s.instances[0].transform.rotationDeg[1]=v,'INVALID_TRANSFORM','/instances/0/transform/rotationDeg/1');
  }
  altered(s=>s.instances[1].transform.scale=0,'INVALID_TRANSFORM','/instances/1/transform/scale');
});

test('an inherited lock blocks indirect changes. Explicit overrides and unlocks are reversible',()=>{
  const base = I.create({},['gauge.alloy','light.kelvin','materials.leather']);
  const before = JSON.stringify(base);
  for (const [change,path] of [
    [{'gauge.alloy':null},'gauge.alloy'],
    [{'materials.leather':'forest'},'materials.leather'],
    [{'materials.alloy':'copper'},'gauge.alloy'],
    [changes('platform'),'light.kelvin']
  ]) invalid(()=>I.patch(base,{'gauge.reading':85,...change}),'LOCKED','/values/'+path);
  invalid(()=>I.patch(base,{'gauge.reading':85,'gauge.wear':1.001}),'INVALID_VALUE','/values/gauge.wear');
  invalid(()=>I.sweep(base,['materials.alloy']),'LOCKED','/values/gauge.alloy');
  assert.equal(JSON.stringify(base),before);
  assert.ok(Object.isFrozen(base.instances[1].bindings.housing));
  const local = I.patch(I.locks(base,[]),{'gauge.alloy':'brass','light.kelvin':4600});
  assert.deepEqual(I.diff(base,local).effective,[]);
  assert.deepEqual(I.diff(base,local).sources.map(d=>d.path),['gauge.alloy','light.kelvin']);
  const override = I.locks(local,['gauge.alloy','light.kelvin']);
  const next = I.patch(override,{'materials.alloy':'copper',...changes('platform')});
  const r = I.resolve(next);
  assert.equal(r.sources['gauge.alloy'],'gauge.alloy');
  assert.equal(r.values['gauge.alloy'],'brass');
  assert.equal(r.instances[1].bindings.housing.id,'brass');
  assert.equal(r.instances[0].bindings.hardware.id,'copper');
  assert.equal(r.values['light.kelvin'],4600);
  assert.equal(r.environment.values['light.kelvin'],4600);
  const restored = I.resolve(I.patch(I.locks(next,[]),{'gauge.alloy':null,'light.kelvin':null}));
  assert.equal(restored.values['gauge.alloy'],'copper');
  assert.equal(restored.sources['gauge.alloy'],'materials.alloy');
  assert.equal(restored.sources['light.kelvin'],'environments/platform@1/values/light.kelvin');
  assert.equal(restored.values['light.kelvin'],2700);
});

test('every dimension accepts its exact steps. A single-axis sweep only changes that authored field',()=>{
  for (const k of keys) {
    const a = axes[k], variants = I.sweep(defaults,[k]);
    assert.deepEqual(variants.map(s=>s.values[k]),I.samples(defaults,k));
    for (const spec of variants) {
      assert.ok(I.diff(defaults,spec).values.every(d=>d.path===k));
      assert.ok(I.samples(spec,k).includes(spec.values[k]));
      assert.deepEqual(I.fromHash(I.link(spec).slice(10)),spec);
    }
    if (a.step) {
      for (let n=Math.round(a.min*1000); n<=a.max*1000; n+=Math.round(a.step*1000))
        assert.equal(I.create({[k]:n/1000}).values[k],n/1000);
      for (const v of [a.min-.001,a.max+.001,a.min+a.step/2,NaN,Infinity,'0',true,{},[]])
        invalid(()=>I.create({[k]:v}),'INVALID_VALUE','/values/'+k);
    }
    invalid(()=>I.patch(I.locks(defaults,[k]),{[k]:defaults.values[k]}),'LOCKED','/values/'+k);
  }
  assert.equal(I.create({'scene.yawDeg':-0}).values['scene.yawDeg'],0);
  const line = '☀🎵'.repeat(6);
  assert.deepEqual(I.create({'gauge.label':line}).values['gauge.label'],line);
  assert.equal(I.create({'gauge.label':''}).values['gauge.label'],'');
  for (const label of [line+'x','\udfff','name\n','\u2028',12,null])
    invalid(()=>I.create({'gauge.label':label}),'INVALID_VALUE','/values/gauge.label');
});

test('camera, condition, light and host changes leave the shared gauge in place',()=>{
  const worn = I.patch(defaults,{'materials.wear':.83});
  assert.deepEqual(I.diff(defaults,worn).effective.map(d=>d.path),['materials.wear','gauge.wear']);
  assert.deepEqual(worn.instances,defaults.instances);
  const close = I.patch(worn,{'scene.view':'movement','scene.tiltDeg':12});
  assert.deepEqual(close.instances,worn.instances);
  assert.deepEqual(pose(close),pose(worn));
  assert.deepEqual(close.camera.centerMm,[20,0,8]);
  assert.deepEqual(I.patch(close,{'gauge.construction':2}).camera.centerMm,[9,0,8]);
  const locked = I.locks(close,['gauge.alloy','materials.alloy','materials.leather','gauge.reading']);
  for (const host of hosts) {
    const moved = I.patch(locked,{'scene.host':host.id});
    assert.deepEqual(moved.instances[1],locked.instances[1]);
    assert.deepEqual(moved.materials,locked.materials);
    assert.deepEqual(moved.locks,locked.locks);
    assert.deepEqual(moved.camera,locked.camera);
    const framed = I.patch(moved,I.hostChanges(host.id));
    assert.deepEqual(framed.camera,I.create({'scene.host':host.id}).camera);
    assert.deepEqual(framed.instances[1],locked.instances[1]);
  }
  for (const env of environments) {
    const source = catalog.recipes.find(r=>r.id===env.id);
    assert.equal(source.reference,env.reference);
    const next = I.patch(locked,source.changes);
    const r = I.resolve(next);
    assert.deepEqual(r.environment.values,env.values);
    assert.equal(r.environment.version,env.version);
    assert.equal(r.environment.reference,env.reference);
    assert.deepEqual(r.instances,locked.instances);
    assert.deepEqual(r.camera,locked.camera);
    assert.deepEqual(r.materials,locked.materials);
    assert.ok(Object.values(r.values).every(v=>v!==null));
    const affected = new Set(['environment.id',...Object.keys(env.values)]);
    assert.ok(I.diff(locked,next).effective.every(d=>affected.has(d.path)));
  }
  for (let reading=0; reading<=100; reading++) {
    const m = pose(I.patch(defaults,{'gauge.reading':reading}));
    const offset = m.rotationDeg.driver-pose(defaults).rotationDeg.driver;
    const driven = m.rotationDeg.pinion-pose(defaults).rotationDeg.pinion;
    assert.equal(m.pointerClockwiseDeg,-135+reading*270/100);
    assert.ok(Math.abs(offset*30+driven*20)<1e-10);
  }
});

test('5 × 2 × 2 control study is ordered and preserves the assembly across treatment changes',()=>{
  const specs = I.matrix(), ids = specs.map(I.matrixId);
  assert.equal(new Set(ids).size,20);
  assert.deepEqual(specs,I.matrix());
  const {matrix} = catalog;
  const start = I.create(matrix.values,matrix.locks);
  assert.deepEqual(specs,I.sweep(start,[...matrix.axes].reverse()));
  let i = 0;
  for (const level of [1,2,3,4,5]) {
    const first = I.resolve(specs[i]);
    for (const ornament of ['sparse','dense']) {
      const pair = pose(specs[i]);
      for (const style of ['physical','print']) {
        const s = specs[i], r = I.resolve(s);
        assert.equal(ids[i++],[level,ornament,style].join('-'));
        assert.deepEqual(r.mechanism,pair);
        assert.deepEqual(r.mechanism.functional,first.mechanism.functional);
        assert.deepEqual(r.camera,start.camera);
        assert.deepEqual(s.locks,start.locks);
        assert.equal(r.seed,23);
        assert.equal(r.values['gauge.reading'],65);
        assert.equal(r.values['gauge.alloy'],'brass');
        assert.equal(r.values['gauge.wear'],.5);
        assert.equal(r.values['environment.id'],'bench');
        assert.deepEqual(r.environment.values,environments.find(e=>e.id==='bench').values);
        assert.ok(I.diff(start,s).values.every(d=>matrix.axes.includes(d.path)));
      }
    }
    const parts = first.mechanism.functional;
    for (const [part,from] of [['hand',1],['scale.stops',1],['scale.graduations',2],['scale.numbers',3],['plates',4],['movement.driver',5]])
      assert.equal(parts.includes(part),level>=from);
    assert.equal(parts.includes('plates.caps'),level===4);
  }
});

test('named recipes, seven reference transfers and bounded sweeps preserve order and obey locks',()=>{
  assert.equal(I.recipe('  Étude 3! ',{'gauge.reading':3}).id,'étude-3');
  invalid(()=>I.recipe('  ',{}),'INVALID_NAME','/name');
  invalid(()=>I.recipe('Empty',{}),'EMPTY_RECIPE','/changes');
  for (const preset of catalog.recipes) {
    assert.equal(preset.model,defaults.model);
    assert.deepEqual(I.recipe(preset.name,preset.changes).changes,preset.changes);
    const next = I.patch(defaults,preset.changes);
    for (const k of Object.keys(preset.changes))
      invalid(()=>I.patch(I.locks(next,[k]),preset.changes),'LOCKED','/values/'+k);
  }
  const refs = require('../../patterns/references.json');
  const linked = catalog.recipes.filter(r=>r.reference);
  assert.equal(linked.length,7);
  assert.deepEqual(linked.map(r=>r.reference).sort(),refs.map(r=>r.id).sort());
  const source = I.create({
    'gauge.reading':28,'materials.roughness':.395,'scene.host':'cabinet',
    'environment.id':'platform','light.power':2.15,'medium.density':.22
  },['gauge.reading','materials.roughness']);
  const bench = I.resolve(defaults).environment.values;
  for (const {id,reference,changes} of linked) {
    assert.equal(id,reference);
    const spec = I.patch(source,changes);
    assert.deepEqual(spec,I.patch(source,changes));
    assert.deepEqual(spec.locks,source.locks);
    assert.equal(spec.values['gauge.reading'],28);
    assert.deepEqual(I.diff(source,spec).values.map(item=>item.path),
      keys.filter(k=>Object.hasOwn(changes,k)&&changes[k]!==source.values[k]));
    const {environment} = I.resolve(spec);
    if (['parlour','platform'].includes(id)) {
      assert.deepEqual(changes,{'environment.id':id});
      assert.equal(environment.reference,id);
      assert.equal(environment.values['light.power'],2.15);
      assert.equal(environment.values['medium.density'],.22);
    } else {
      assert.equal(environment.id,'bench');
      assert.equal(environment.reference,null);
      for (const key of Object.keys(bench)) {
        assert.ok(Object.hasOwn(changes,key));
        if (['skybridges','canal'].includes(id)) {
          assert.equal(typeof changes[key],'number');
          assert.equal(environment.values[key],changes[key]);
        } else {
          assert.equal(changes[key],null);
          assert.equal(environment.values[key],bench[key]);
        }
      }
    }
  }
  assert.equal(new Set(linked.map(r=>JSON.stringify(I.resolve(I.patch(defaults,r.changes)).values))).size,7);
  const variants = I.sweep(defaults,{'materials.wear':[1,0],'gauge.reading':[65,0]});
  assert.deepEqual(variants.map(s=>[s.values['gauge.reading'],s.values['materials.wear']]),[[65,1],[65,0],[0,1],[0,0]]);
  assert.equal(I.sweep(defaults,{'gauge.reading':Array.from({length:64},(_,i)=>i)}).length,64);
  invalid(()=>I.sweep(defaults,[...catalog.matrix.axes,'scene.host','environment.id']),'SWEEP_LIMIT','/vary');
  invalid(()=>I.sweep(defaults,[]),'EMPTY_SWEEP','/vary');
  invalid(()=>I.sweep(defaults,{'gauge.wear':[]}),'EMPTY_SWEEP','/vary/gauge.wear');
  invalid(()=>I.sweep(defaults,{'gauge.wear':[null,null]}),'DUPLICATE_VALUE','/vary/gauge.wear/1');
  invalid(()=>I.sweep(defaults,{'gauge.wear':[null,.3,.001]}),'INVALID_VALUE','/vary/gauge.wear/2');
  invalid(()=>I.sweep(defaults,['gauge.wear','gauge.wear']),'DUPLICATE_FIELD','/vary/1');
  invalid(()=>I.sweep(defaults,['gauge.missing']),'UNKNOWN_FIELD','/vary/0');
});

test('strict JSON, names, links and individual paths reject malformed and duplicate fields',()=>{
  invalid(()=>I.parse('{"bad":1,}'),'INVALID_JSON','');
  invalid(()=>I.parse('{"values":{"a":1,"\\u0061":2}}'),'DUPLICATE_FIELD','/values/a');
  invalid(()=>I.parse('{"items":[{},{"a/b~":1,"a/b~":2}]}'),'DUPLICATE_FIELD','/items/1/a~1b~0');
  invalid(()=>I.fromHash('#spec=xxx%y'),'INVALID_LINK','');
  invalid(()=>I.fromHash('#other=abc'),'INVALID_LINK','');
  invalid(()=>I.patch(defaults,I.parse('{"__proto__":{}}')),'UNKNOWN_FIELD','/values/__proto__');
  invalid(()=>I.create(null),'EXPECTED_OBJECT','/values');
  invalid(()=>I.locks(defaults,'gauge.alloy'),'EXPECTED_LIST','/locks');
  invalid(()=>I.locks(defaults,['gauge.wear','gauge.wear']),'DUPLICATE_FIELD','/locks/1');
  altered(s=>delete s.values['scene.host'],'MISSING_FIELD','/values/scene.host');
  altered(s=>s.extra=3,'UNKNOWN_FIELD','/extra');
  altered(s=>s.instances[1].source='other.file','UNKNOWN_FIELD','/instances/1/source');
});

test('classic scripts agree with Node, with or without the two legacy models loaded',()=>{
  const run = (context,file) => vm.runInContext(fs.readFileSync(require.resolve(file),'utf8'),context);
  for (const legacy of [false,true]) {
    const ctx = vm.createContext({});
    if (legacy) {
      run(ctx,'../../patterns/engine.js');
      run(ctx,'../../composer/design.js');
    }
    run(ctx,'../scenes/data.js');
    run(ctx,'../scenes/engine.js');
    const result = command => JSON.parse(vm.runInContext('JSON.stringify('+command+')',ctx));
    assert.deepEqual(result('Instrument.catalog'),catalog);
    assert.deepEqual(result('Instrument.schema'),I.schema);
    assert.deepEqual(result('Instrument.matrix().map(Instrument.resolve)'),I.matrix().map(I.resolve));
    if (legacy) {
      assert.deepEqual(result('Nocturne.create()'),require('../../patterns/engine.js').create());
      assert.deepEqual(result('Cabinet.create()'),require('../../composer/design.js').create());
    }
  }
});
