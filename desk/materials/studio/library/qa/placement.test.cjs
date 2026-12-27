'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const I=require('../scenes/engine.js');
const S=require('../station/engine.js');
const P=require('../placement/engine.js');
const bench=require('../trial/bench.json');
const study=path.resolve(__dirname,'../../../../../output/nocturne');
const shot=filename=>JSON.parse(fs.readFileSync(path.join(study,filename+'.json'),'utf8'));
const cuff=require('../scenes/examples/cuff.json');
const station=shot('scene-trial/window');
const invalid=(fn,code,where)=>assert.throws(fn,error=>{
  assert(error instanceof P.InputError,String(error));
  assert.equal(error.issue.code,code,error.message);
  assert.equal(error.issue.path,where,error.message);
  return true;
});
const compact=x=>JSON.stringify(x);

test('the three fitted supports expose exact choices for each host',()=>{
  const pairs=P.list();
  assert.deepEqual(pairs.map(p=>[p.host,p.support]),[
    ['station','bench'],['station','rail'],['cuff','bench']
  ]);
  assert.deepEqual(P.list(station),pairs.slice(0,2));
  assert.deepEqual(P.list(cuff),pairs.slice(2));
  assert.deepEqual(P.example('cuff'),cuff);
  assert.deepEqual(P.example('station'),station);
  assert.equal(P.example('station').locks.length,22);
  for(const p of pairs) {
    assert(Object.isFrozen(p.transform.translationMm));
    assert(P.labels.support[p.support]);
    for(const camera of p.cameras)assert(P.labels.camera[camera]);
    for(const light of p.lights)assert(P.labels.light[light]);
    const design=P.example(p.host);
    const record=P.create(design,{support:p.support});
    assert.deepEqual(record,{model:'nocturne.placement@1',design,support:p.support,
      camera:p.cameras[0],light:p.lights[0],transform:p.transform});
    assert.deepEqual(p.lateralMm,p.support==='rail'?{min:0,max:0,step:1}:{min:-8,max:8,step:1});
  }
  for(const host of ['cabinet','control']){
    const design=I.create({'scene.host':host});
    assert.deepEqual(P.list(design),[]);
    invalid(()=>P.create(design),'UNSUPPORTED_HOST','/design/values/scene.host');
  }
  invalid(()=>P.create({model:'other@1'}),'WRONG_MODEL','/design/model');
  invalid(()=>P.example('constructor'),'UNSUPPORTED_HOST','/host');
  invalid(()=>P.create(cuff,{support:'rail'}),'UNSUPPORTED_PLACEMENT','/support');
  invalid(()=>P.create(station,{support:'platform'}),'UNSUPPORTED_PLACEMENT','/support');
  invalid(()=>P.create(station,{camera:'low'}),'INVALID_VALUE','/camera');
  invalid(()=>P.create(cuff,{light:'design'}),'INVALID_VALUE','/light');
});

test('fitted transforms are absolute and deterministic for every accepted combination',()=>{
  let count=0;
  for(const p of P.list()) {
    const design=P.example(p.host);
    const {min,max,step}=p.lateralMm;
    for(const camera of p.cameras)for(const light of p.lights)for(let x=min;x<=max;x+=step) {
      const record=P.create(design,{support:p.support,camera,light,lateralMm:x});
      const a=P.resolve(record);
      assert.equal(a.lateralMm,x);
      assert.deepEqual(a.transform.translationMm,[x,...p.transform.translationMm.slice(1)]);
      assert.deepEqual(a.transform.rotationDeg,p.transform.rotationDeg);
      assert.equal(a.transform.scale,1);
      assert.equal(a.setting,p.support==='bench'?'window':'platform');
      assert.deepEqual(a.assembly.spec,design);
      assert.deepEqual(a.assembly.camera,design.camera);
      assert.equal(a.assembly.seed,design.seed);
      assert.equal(a.camera,camera);
      assert.equal(a.light,light);
      assert.equal(a.preview,P.preview(record));
      assert.deepEqual(P.parse(compact(record)),record);
      assert.deepEqual(P.fromHash(P.link(record).slice('index.html'.length)),record);
      if (x!==0 || camera==='raised') assert.equal(a.preview,null);
      count++;
    }
  }
  assert.equal(count,176);
  const x=P.create(station,{lateralMm:2});
  assert.equal(P.patch(x,{lateralMm:3}).transform.translationMm[0],3);
  invalid(()=>P.patch(x,{support:'rail'}),'INVALID_VALUE','/lateralMm');
  assert.deepEqual(P.patch(x,{support:'rail',lateralMm:0}),P.create(station,{support:'rail'}));
  for (const bad of [8.001,-9,9,'8',1.5,NaN,null,Infinity,false])
    invalid(()=>P.create(cuff,{lateralMm:bad}),'INVALID_VALUE','/lateralMm');
});

test('camera, fixed light calibration and preview files agree with the archived studies',()=>{
  const seen=new Set();
  for(const camera of ['high','low']) for(const light of ['left','right']) {
    const id='bench-study/'+camera+'-'+light;
    const r=shot(id);
    const v=P.resolve(P.create(cuff,{camera,light}));
    assert.deepEqual(v.cameraPlan,bench.views[camera]);
    for(const [k,value] of Object.entries(v.cameraPlan)) assert.deepEqual(value,r.contextCamera[k],k);
    assert.deepEqual(v.transform,r.placement);
    assert.deepEqual(v.transform,bench.placement);
    assert.deepEqual(v.spec.design,r.document);
    assert.equal(v.lightingValues,null);
    for(const [k,value] of Object.entries(v.lightingPlan)) assert.deepEqual(value,r.lighting[k],k);
    assert.equal(v.preview,id+'.png');
    seen.add(v.preview);
  }
  const stationReports=shot('scene-trial/native').reports;
  for(const [name,report] of Object.entries(stationReports)) {
    const support=report.setting==='window'?'bench':'rail';
    const id=report.environment==='parlour'?'window':'platform';
    const master=shot('scene-trial/'+(name.startsWith('ruby-')?'ruby-':'')+id);
    const a=P.resolve(P.create(master,{support}));
    assert.equal(a.preview,'scene-trial/'+name+'.png');
    assert.equal(a.lightingPlan,null);
    assert.equal(a.lightingValues['environment.id'],report.environment);
    assert.equal(a.lightingValues['light.power'],report.lightingPower);
    assert.deepEqual(a.cameraPlan.targetMm,report.contextCamera.targetMm);
    assert.equal(a.cameraPlan.spanAtTargetMm,report.contextCamera.spanAtMountMm);
    assert.equal(a.cameraPlan.focusDistanceMm,report.contextCamera.focusDistanceMm);
    assert.equal(a.assembly.seed,report.seed);
    assert.equal(a.assembly.values['gauge.reading'],report.reading);
    assert.equal(a.assembly.values['lamp.lens'],report.lens);
    assert.equal(a.assembly.values['lamp.power'],report.lampPower);
    assert.equal(P.preview(P.patch(a.spec,{light:report.environment})),a.preview);
    seen.add(a.preview);
  }
  assert.equal(seen.size,10);
  for(const file of seen) assert(fs.statSync(path.join(study,file)).isFile());
});

test('edits retain locks and the source camera, with no substitution of stale renders',()=>{
  const r=P.create(station);
  const before=compact(station);
  const changed=P.patch(r,{light:'platform',camera:'raised',support:'rail'});
  assert.deepEqual(changed.design,station);
  assert.equal(P.resolve(changed).lightingValues['environment.id'],'platform');
  assert.equal(P.resolve(changed).assembly.values['environment.id'],'parlour');
  const custom=P.patch(r,{'light.power':1.4});
  assert.equal(P.resolve(custom).lightingValues['light.power'],1.4);
  assert.equal(P.preview(custom),null);
  const independent=P.patch(custom,{light:'parlour'});
  assert.equal(P.resolve(independent).lightingValues['light.power'],1.15);
  assert.equal(independent.design.values['light.power'],1.4);
  assert.equal(P.preview(independent),P.preview(r));
  invalid(()=>P.patch(r,{support:'rail','gauge.reading':38}),'LOCKED','/design/values/gauge.reading');
  invalid(()=>P.patch(P.create(cuff),{light:'right','materials.alloy':'copper'}),
    'LOCKED','/design/values/materials.alloy');
  const inherit=I.create({'scene.host':'cuff'},['gauge.alloy']);
  invalid(()=>P.patch(P.create(inherit),{'materials.alloy':'copper'}),'LOCKED','/design/values/gauge.alloy');
  assert.equal(compact(station),before);
  assert.deepEqual(r,P.create(station));
  const other=P.create(S.create({'scene.view':'lamp','scene.yawDeg':10}),{light:'parlour'});
  assert.equal(P.preview(other),P.preview(r));
  assert.equal(P.resolve(other).assembly.camera.view,'lamp');
  assert.equal(P.resolve(other).assembly.camera.yawDeg,10);
  for(const edit of [{'lamp.lens':'ruby'},{'lamp.power':.35},{'lamp.alloy':'nickel'},
    {'materials.wear':.2},{'gauge.ornament':'sparse'},{'gauge.reading':38}])
    assert.equal(P.preview(P.patch(other,edit)),null);
  assert.equal(P.preview(P.create(S.create())),null);
  const next=P.patch(P.create(cuff),{light:'right',camera:'low','gauge.reading':47});
  assert.equal(next.design.values['gauge.reading'],47);
  assert.equal(next.camera,'low');
  assert.deepEqual(next.design.locks,cuff.locks);
  assert.equal(P.preview(next),null);
  invalid(()=>P.patch(P.create(cuff),{'scene.host':'control'}),'UNSUPPORTED_HOST','/design/values/scene.host');
});

test('strict import rejects forged transforms, nested fields and duplicate JSON keys',()=>{
  const r=P.create(cuff);
  const tamper=(edit,code,where)=>{
    const bad=structuredClone(r);
    edit(bad);
    invalid(()=>P.validate(bad),code,where);
    invalid(()=>P.parse(compact(bad)),code,where);
    invalid(()=>P.fromHash('#placement='+encodeURIComponent(compact(bad))),code,where);
  };
  tamper(d=>d.model='nocturne.placement@2','WRONG_MODEL','/model');
  tamper(d=>d.support='rail','UNSUPPORTED_PLACEMENT','/support');
  tamper(d=>delete d.light,'MISSING_FIELD','/light');
  tamper(d=>d.preview='file:other.png','UNKNOWN_FIELD','/preview');
  tamper(d=>d.transform.path='../../file','UNKNOWN_FIELD','/transform/path');
  tamper(d=>d.transform.rotationDeg=[0,0,0],'INVALID_TRANSFORM','/transform/rotationDeg/0');
  tamper(d=>d.transform.translationMm=[0,-6],'INVALID_TRANSFORM','/transform/translationMm');
  tamper(d=>d.transform.translationMm[0]=9,'INVALID_TRANSFORM','/transform/translationMm/0');
  tamper(d=>d.transform.translationMm[1]=0,'INVALID_TRANSFORM','/transform/translationMm/1');
  tamper(d=>d.transform.translationMm[2]=1,'INVALID_TRANSFORM','/transform/translationMm/2');
  tamper(d=>d.transform.scale=0,'INVALID_TRANSFORM','/transform/scale');
  tamper(d=>d.design.seed=0,'INCONSISTENT_SCENE','/design/seed');
  tamper(d=>d.design.instances[1].socket='unsupported','UNKNOWN_SOCKET','/design/instances/1/socket');
  invalid(()=>P.create(cuff,{transform:r.transform}),'UNKNOWN_FIELD','/transform');
  invalid(()=>P.patch(r,{changes:{}}),'UNKNOWN_FIELD','/changes');
  invalid(()=>P.patch(r,{'lamp.lens':'amber'}),'UNKNOWN_FIELD','/lamp.lens');
  invalid(()=>P.patch(r,{design:station}),'UNKNOWN_FIELD','/design');
  invalid(()=>P.parse('{"support":"bench","su\\u0070port":"rail"}'),'DUPLICATE_FIELD','/support');
  invalid(()=>P.parse('{"design":{"seed":23,"seed":24}}'),'DUPLICATE_FIELD','/design/seed');
  invalid(()=>P.fromHash('#placement=%2s'),'INVALID_LINK','');
  invalid(()=>P.fromHash(I.link(cuff).slice('index.html'.length)),'INVALID_LINK','');
  invalid(()=>P.parse('{'),'INVALID_JSON','');
  assert.deepEqual(P.parse('\uFEFF'+compact(r)),r);
  assert(Object.isFrozen(P.resolve(r).lightingPlan.positionMm));
});

test('the placement schema and all pointers are self-contained in the classic offline build',()=>{
  const ctx=vm.createContext({});
  for(const folder of ['scenes','station','placement']) {
    const names=folder==='placement'?['engine']:['data','engine'];
    for(const name of names) {
      const filename=path.resolve(__dirname,'..',folder,name+'.js');
      vm.runInContext(fs.readFileSync(filename,'utf8'),ctx,{filename});
    }
  }
  const snapshot=p=>p.list().map(pair=>{
    const d=p.example(pair.host);
    const r=p.create(d,{support:pair.support});
    const l=p.link(r);
    return {pair,l,v:p.resolve(p.fromHash(l.slice('index.html'.length)))};
  });
  const result=vm.runInContext('('+snapshot+')(NocturnePlacement)',ctx);
  assert.deepEqual(JSON.parse(compact(result)),snapshot(P));
  assert.equal(compact(ctx.NocturnePlacement.schema),compact(P.schema));
  const walk=x=>{
    if(!x||typeof x!=='object')return;
    if(x.$ref){
      assert(x.$ref.startsWith('#/$defs/'));
      assert(x.$ref.split('/').slice(1).reduce((o,k)=>o[k],P.schema));
    }
    Object.values(x).forEach(walk);
  };
  walk(P.schema);
  assert.equal(P.schema.properties.model.const,P.model);
  assert.deepEqual(P.schema.required,Object.keys(P.create(cuff)));
  const values=P.schema.$defs.cuff.properties.values.properties;
  assert(values['materials.leatherRoughness'].enum.includes(.58));
  assert(values['gauge.roughness'].enum.includes(null));
  const overrides=P.schema.$defs.cuff.$defs.gauge.properties.overrides.properties;
  assert(!overrides['gauge.roughness'].enum.includes(null));
  for(const [key,field] of Object.entries(values)) {
    const axis=I.catalog.axes[key];
    if(!axis.step || Number.isInteger(axis.step))continue;
    const expected=axis.inherits?[null]:[];
    for(let i=Math.round(axis.min*1000);i<=Math.round(axis.max*1000);i+=Math.round(axis.step*1000))
      expected.push(i/1000);
    assert.deepEqual(field.enum,expected,key);
  }
});
