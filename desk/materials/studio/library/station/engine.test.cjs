'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const S=require('./engine.js');
const I=require('../scenes/engine.js');
const Studio=require('./runtime.js');
const baseline=S.create();
const fixtures=['station','ruby','green'].map(name=>require('./examples/'+name+'.json'));
const lampKeys=S.keys.filter(k=>k.startsWith('lamp.'));
const issue=(fn,code,where)=>assert.throws(fn,error=>
  error instanceof S.InputError&&error.issue.code===code&&error.issue.path===where);
const changed=(spec,edit)=>{
  const copy=structuredClone(spec);
  edit(copy);
  return copy;
};

test('the offline engine, schema and three fixtures use the same definitions',()=>{
  require('./compile.js')(true);
  assert.deepEqual(require('./schema.json'),S.schema);
  assert.equal(S.catalog.model,'nocturne.station@1');
  assert.equal(S.keys.length,30);
  assert.deepEqual(S.schema.properties.values.required,S.keys);
  assert.deepEqual(S.schema.properties.locks.items.enum,S.keys);
  assert.equal(S.catalog.component,I.catalog.component);
  assert.equal(S.catalog.lamp.id,'nocturne.lamp@1');
  assert.deepEqual(S.catalog.facets.flatMap(f=>f.paths??[]).sort(),[...S.keys].sort());
  assert.deepEqual(S.catalog.recipes.filter(r=>r.reference).map(r=>r.reference).sort(),
    require('../../patterns/references.json').map(ref=>ref.id).sort());
  assert.deepEqual(fixtures[0],baseline);
  const scope=vm.createContext({});
  for(const name of ['../scenes/data.js','../scenes/engine.js','data.js','engine.js'])
    vm.runInContext(fs.readFileSync(path.resolve(__dirname,name),'utf8'),scope,{filename:name});
  const browser=expression=>JSON.parse(vm.runInContext('JSON.stringify('+expression+')',scope));
  assert.deepEqual(browser('Instrument.create()'),I.create());
  assert.deepEqual(browser('Station.schema'),S.schema);
  assert.deepEqual(browser('Station.catalog'),S.catalog);
  assert.deepEqual(browser('Station.matrix().map(Station.resolve)'),S.matrix().map(S.resolve));
  for(const spec of fixtures){
    const link=S.link(spec);
    assert.ok(link.startsWith('index.html#spec='));
    scope.hash=link.slice(10);
    assert.deepEqual(browser('Station.resolve(Station.fromHash(hash))'),S.resolve(spec));
    assert.deepEqual(Studio.readDesign(S.parse(JSON.stringify(spec))),spec);
  }
  for(const recipe of S.catalog.recipes){
    assert.equal(recipe.model,S.catalog.model);
    assert.deepEqual(Studio.readDesign(structuredClone(recipe),baseline),S.patch(baseline,recipe.changes));
  }
  const custom=S.recipe('Copper & signal',{'lamp.lens':'ruby','materials.alloy':'copper','lamp.power':.12});
  assert.equal(custom.id,'copper-signal');
  assert.deepEqual(Studio.readDesign(custom,baseline),S.patch(baseline,custom.changes));
});

test('both mounts and all four cameras preserve the original gauge and the selected lens',()=>{
  const {instances,camera}=baseline;
  assert.deepEqual(instances.map(o=>o.id),['host','gauge','lamp']);
  assert.deepEqual(instances.map(o=>o.socket),[null,'instrument','signal']);
  assert.deepEqual(instances.map(o=>o.transform.translationMm),[[0,0,0],[-24,3,0],[39,3,0]]);
  assert.deepEqual(instances[1].bindings,I.create().instances[1].bindings);
  assert.deepEqual(instances[2].overrides,{'lamp.lens':'amber','lamp.power':.75});
  assert.deepEqual(camera,{view:'full',yawDeg:0,tiltDeg:0,projection:'orthographic',centerMm:[0,0,0],spanMm:170,rollDeg:0});
  assert.deepEqual(baseline.output,{width:1200,height:600});
  const frames={full:[[0,0,0],170],gauge:[[-24,3,6],88],movement:[[-4,3,8],40],lamp:[[39,3,9],84]};
  for(const fixture of fixtures){
    for(const [view,[center,span]] of Object.entries(frames)){
      const spec=S.patch(fixture,{'scene.view':view,'scene.yawDeg':19,'scene.tiltDeg':-9});
      assert.deepEqual(spec.camera,{...camera,view,yawDeg:19,tiltDeg:-9,centerMm:center,spanMm:span});
      assert.deepEqual(spec.instances,fixture.instances);
      assert.deepEqual(spec.locks,fixture.locks);
      assert.deepEqual(S.fromHash(S.link(spec).slice(10)),spec);
      assert.deepEqual(S.resolve(spec).mechanism,I.resolve(S.projectGauge(spec)).mechanism);
    }
    const partial=S.patch(fixture,{'scene.view':'movement','gauge.construction':3});
    assert.deepEqual(partial.camera.centerMm,[-15,3,8]);
  }
});

test('shared leather controls describe face wear and the saddles on the panel',()=>{
  for(const engine of [I,S]){
    const wear=engine.catalog.axes['materials.wear'];
    const leather=engine.catalog.axes['materials.leather'];
    assert.match(wear.description,/leather faces/i);
    assert.ok(wear.affects.includes('leather face wear'));
    assert.ok(!wear.affects.includes('leather edge wear'));
    assert.match(leather.description,/wrist strap/i);
    assert.match(leather.description,/cabinet backing/i);
    assert.match(leather.description,/Station saddles/i);
    for(const key of ['materials.wear','materials.leather'])
      assert.equal(engine.schema.properties.values.properties[key].description,engine.catalog.axes[key].description);
  }
  const dyed=S.patch(baseline,{'materials.leather':'oxblood'});
  assert.equal(dyed.instances[0].bindings.leather.id,'oxblood');
  assert.deepEqual(dyed.instances.slice(1),baseline.instances.slice(1));
});

test('both components inherit the stock unless their local finish is explicit',()=>{
  const all=S.patch(baseline,{'materials.alloy':'copper','materials.wear':.7,'materials.roughness':.335});
  const effective=S.resolve(all);
  const [host,gauge,lamp]=all.instances;
  for(const metal of [host.bindings.hardware,gauge.bindings.housing,lamp.bindings.lampHousing])
    assert.deepEqual(metal,{id:'copper',version:1});
  for(const part of ['gauge','lamp'])for(const field of ['alloy','wear','roughness']){
    const k=part+'.'+field,origin='materials.'+field;
    assert.equal(effective.sources[k],origin);
    assert.equal(effective.values[k],all.values[origin]);
    assert.equal(all.values[k],null);
  }
  const local=S.patch(all,{'lamp.alloy':'nickel','lamp.wear':0,'lamp.roughness':.05,
    'lamp.lens':'green','lamp.power':0,'gauge.wear':.34});
  const locked=S.locks(local,lampKeys);
  const next=S.patch(locked,{'materials.alloy':'brass','materials.wear':.65,
    'materials.roughness':.815,'environment.id':'platform','scene.view':'lamp'});
  assert.equal(next.instances[0].bindings.hardware.id,'brass');
  assert.equal(next.instances[1].bindings.housing.id,'brass');
  assert.deepEqual(next.instances[2],local.instances[2]);
  assert.equal(next.instances[2].bindings.lampHousing.id,'nickel');
  assert.equal(next.instances[2].bindings.lampLens.id,'green');
  assert.equal(S.resolve(next).values['lamp.power'],0);
  assert.equal(S.resolve(next).values['gauge.wear'],.34);
  assert.equal(S.resolve(next).values['gauge.roughness'],.815);
  assert.ok(!S.diff(locked,next).effective.some(c=>c.path.startsWith('lamp.')));
  assert.deepEqual(S.diff(all,S.patch(all,{'lamp.alloy':'copper'})).sources,
    [{path:'lamp.alloy',before:'materials.alloy',after:'lamp.alloy'}]);
  assert.deepEqual(S.diff(all,S.patch(all,{'lamp.alloy':'copper'})).effective,[]);
  for(const key of lampKeys)
    issue(()=>S.patch(locked,{[key]:locked.values[key]}),'LOCKED','/values/'+key);
  for(const target of ['lamp','gauge'])for(const [field,value] of [['alloy','nickel'],['wear',0],['roughness',.15]]){
    const key=target+'.'+field;
    const guarded=S.locks(all,[key]);
    const original=JSON.stringify(guarded);
    issue(()=>S.patch(guarded,{'lamp.power':.05,['materials.'+field]:value}),'LOCKED','/values/'+key);
    assert.equal(JSON.stringify(guarded),original);
  }
  const lockedLight=S.locks(all,['light.kelvin']);
  issue(()=>S.patch(lockedLight,{'environment.id':'parlour'}),'LOCKED','/values/light.kelvin');
});

test('host changes keep every common control and lock, with a separate read-only inspector projection',()=>{
  for(const name of ['control','cuff','cabinet']){
    const legacy=require('../scenes/examples/'+name+'.json');
    const custom=I.patch(legacy,{'gauge.wear':.31,'gauge.reading':12,'scene.view':'movement',
      'light.kelvin':3400,'environment.id':'platform','gauge.label':'PLATFORM 3'});
    const station=S.fromInstrument(custom);
    assert.deepEqual(station.values,{...baseline.values,...custom.values,'scene.host':'station'});
    assert.deepEqual(station.locks,custom.locks);
    assert.deepEqual(S.toInstrument(station,name),custom);
    assert.deepEqual(S.resolve(station).environment,I.resolve(custom).environment);
    issue(()=>S.fromInstrument(I.locks(custom,['scene.host'])),'LOCKED','/values/scene.host');
  }
  const lamp=S.create({'scene.view':'lamp','lamp.lens':'ruby','lamp.power':.38},
    ['scene.host','scene.view','lamp.power','gauge.reading']);
  issue(()=>S.toInstrument(lamp),'LOCKED','/values/scene.host');
  issue(()=>S.toInstrument(S.locks(lamp,['scene.view'])),'LOCKED','/values/scene.view');
  const gauge=S.projectGauge(lamp);
  assert.deepEqual(gauge.locks,['scene.host','scene.view','gauge.reading']);
  assert.equal(gauge.values['scene.view'],'full');
  assert.equal(gauge.values['scene.host'],'cuff');
  assert.equal(gauge.model,I.catalog.model);
  assert.ok(lampKeys.every(k=>!Object.hasOwn(gauge.values,k)));
  assert.equal(lamp.values['lamp.lens'],'ruby');
  assert.equal(lamp.values['lamp.power'],.38);
  assert.equal(lamp.values['scene.view'],'lamp');
  issue(()=>S.canonical(gauge),'WRONG_MODEL','/model');
  issue(()=>I.canonical(lamp),'WRONG_MODEL','/model');
});

test('tampered sockets, versions, transforms, bindings and exports are rejected before use',()=>{
  const bad=(fn,code,where)=>issue(()=>S.canonical(changed(baseline,fn)),code,where);
  const lamp=(fn,code,where)=>bad(s=>fn(s.instances[2]),code,'/instances/2/'+where);
  lamp(o=>o.socket='instrument','UNKNOWN_SOCKET','socket');
  lamp(o=>o.frame='oops','UNKNOWN_FRAME','frame');
  lamp(o=>o.parent='lamp','CYCLE','parent');
  lamp(o=>o.parent='unknown','MISSING_PARENT','parent');
  lamp(o=>o.component='nocturne.lamp@2','UNKNOWN_COMPONENT','component');
  lamp(o=>o.transform.translationMm[0]=38,'INVALID_TRANSFORM','transform/translationMm/0');
  lamp(o=>o.bindings.lampHousing.version=2,'UNKNOWN_VERSION','bindings/lampHousing/version');
  lamp(o=>o.bindings.lampLens.id='ruby','INVALID_BINDING','bindings/lampLens/id');
  lamp(o=>o.overrides['lamp.power']=1,'INCONSISTENT_SCENE','overrides/lamp.power');
  lamp(o=>o.overrides['lamp.alloy']=null,'UNKNOWN_FIELD','overrides/lamp.alloy');
  bad(s=>s.instances.pop(),'MISSING_INSTANCE','/instances');
  bad(s=>s.instances[1].id='lamp','DUPLICATE_ID','/instances/2/id');
  bad(s=>s.camera.centerMm[0]=-24,'INCONSISTENT_SCENE','/camera/centerMm/0');
  bad(s=>s.seed=7,'INCONSISTENT_SCENE','/seed');
  bad(s=>delete s.values['lamp.power'],'MISSING_FIELD','/values/lamp.power');
  bad(s=>s.values['lamp.unknown']=true,'UNKNOWN_FIELD','/values/lamp.unknown');
  bad(s=>s.locks=['lamp.lens','lamp.lens'],'DUPLICATE_FIELD','/locks/1');
  assert.deepEqual(S.canonical(changed(baseline,s=>s.instances.reverse())),baseline);
  issue(()=>S.parse('{"lamp.lens":1,"lamp.\\u006cens":2}'),'DUPLICATE_FIELD','/lamp.lens');
  issue(()=>S.fromHash('#spec=%'),'INVALID_LINK','');
  issue(()=>S.recipe('Lamp',{'lamp.power':.321}),'INVALID_VALUE','/changes/lamp.power');
  const invalid={'lamp.power':[-.1,1.01,.001,.980000001,NaN,null,'0.5'],
    'lamp.lens':['yellow','',null],'lamp.roughness':[0,.052,.96],'lamp.alloy':['steel'],
    'lamp.wear':[-.01,.332],'scene.host':['control'],'scene.view':['signal']};
  for(const [key,values] of Object.entries(invalid))for(const value of values)
    issue(()=>S.patch(baseline,{[key]:value}),'INVALID_VALUE','/values/'+key);
});

test('sweeps preserve order, respect locks and use the exact finite schema stops',()=>{
  assert.equal(S.matrix().length,20);
  assert.deepEqual(S.matrix().map(S.matrixId),I.matrix().map(I.matrixId));
  for(const k of S.keys){
    assert.equal(S.catalog.axes[k].default,baseline.values[k]);
    const field=S.schema.properties.values.properties[k];
    if(field.enum&&S.catalog.axes[k].step)
      for(const value of field.enum)assert.equal(S.create({[k]:value}).values[k],value);
    for(const value of S.samples(baseline,k))
      assert.equal(S.patch(baseline,{[k]:value}).values[k],value);
  }
  const sweep=S.sweep(baseline,{'lamp.power':[0,.75,1],'lamp.lens':['ruby','green']});
  assert.deepEqual(sweep.map(s=>[s.values['lamp.lens'],s.values['lamp.power']]),
    [['ruby',0],['ruby',.75],['ruby',1],['green',0],['green',.75],['green',1]]);
  assert.deepEqual(S.sweep(baseline,['lamp.power','lamp.lens']),S.sweep(baseline,['lamp.lens','lamp.power']));
  issue(()=>S.sweep(S.locks(baseline,['lamp.alloy']),{'materials.alloy':['brass','nickel']}),
    'LOCKED','/values/lamp.alloy');
  issue(()=>S.sweep(baseline,{'lamp.power':[0,0]}),'DUPLICATE_VALUE','/vary/lamp.power/1');
  issue(()=>S.sweep(baseline,['lamp.lens','lamp.power','lamp.alloy','lamp.wear']),'SWEEP_LIMIT','/vary');
});
