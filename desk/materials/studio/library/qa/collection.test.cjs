'use strict';
// node --test library/qa/collection.test.cjs
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const crypto=require('node:crypto');
const C=require('../../composer/design.js');
const I=require('../scenes/engine.js');
const S=require('../station/engine.js');
const L=require('../collection.js');
const engines=[C,I,S];
const byModel=new Map(engines.map(e=>[e.catalog.model,e]));
const ids=items=>items.map(item=>item.id);
const gauge=I.catalog.component.id,lamp=S.catalog.lamp.id;
const cabinet=C.catalog.model;
const hash=value=>crypto.createHash('sha256').update(JSON.stringify(value)).digest('hex');
const issue=(fn,code,where)=>assert.throws(fn,error=>
  error instanceof L.InputError&&error.issue.code===code&&error.issue.path===where);
const own=(o,k)=>Object.hasOwn(o,k);

test('one frozen JSON inventory indexes every definition with local links and reciprocal relationships',()=>{
  const counts=Object.fromEntries(L.kinds.map(kind=>[kind,L.search({kind}).length]));
  assert.deepEqual(counts,{component:10,assembly:5,preset:54,material:30,environment:7});
  assert.equal(new Set(ids(L.items)).size,L.items.length);
  assert.deepEqual(L.models,engines.map(e=>e.catalog.model));
  assert.deepEqual(L.items,JSON.parse(JSON.stringify(L.items)));
  function immutable(o){
    if(!o||typeof o!=='object')return;
    assert.ok(Object.isFrozen(o));
    for(const v of Object.values(o))immutable(v);
  }
  immutable(L);
  assert.ok(Object.isFrozen(L.search()));
  const local=href=>{
    const location=path.resolve(__dirname,'..',href.split(/[?#]/)[0]);
    assert.ok(fs.statSync(location).isFile(),href);
  };
  local(L.legacy.href);
  for(const item of L.items){
    assert.equal(L.get(item.id),item);
    assert.ok(item.name.length&&item.description.length&&item.hosts.length&&item.models.length);
    assert.equal(item.editable,item.selectableHosts.length>0);
    assert.ok(item.hosts.includes(item.defaultHost));
    assert.deepEqual(item.models,[...new Set(item.hosts.map(h=>L.base(h).model))]);
    for(const field of ['uses','usedBy','presets','hosts','models','tags','selectableHosts'])
      assert.equal(new Set(item[field]).size,item[field].length,item.id+' / '+field);
    for(const id of item.uses)assert.ok(L.get(id).usedBy.includes(item.id));
    for(const id of item.usedBy)assert.ok(L.get(id).uses.includes(item.id));
    for(const id of item.presets)assert.ok(L.get(id).targets.includes(item.id));
    for(const id of item.targets||[])assert.ok(L.get(id).presets.includes(item.id));
    for(const {label,href} of item.links){
      assert.ok(label);
      local(href);
    }
    if(item.thumbnail)local(item.thumbnail);
  }
});

test('one gauge fits four assemblies, one lamp fits the panel, and the original cabinet stays distinct',()=>{
  const shared=L.get(gauge),signal=L.get(lamp);
  assert.equal(shared.scope,'reusable');
  assert.equal(signal.scope,'reusable');
  assert.deepEqual(shared.hosts,['cuff','control','cabinet','station']);
  assert.deepEqual(shared.usedBy,[...I.catalog.hosts,...S.catalog.hosts].map(h=>h.component));
  assert.deepEqual(signal.usedBy,[S.catalog.model]);
  assert.deepEqual(signal.hosts,['station']);
  assert.equal(shared.controls.length,7);
  assert.equal(signal.controls.length,5);
  for(const def of [I.catalog.component,S.catalog.lamp])
    for(const key of ['slots','attachments','boundsMm','bodyRadiusMm','parts','units'])
      assert.deepEqual(L.get(def.id)[key],def[key]);
  for(const def of [...I.catalog.hosts,...S.catalog.hosts]){
    const assembly=L.get(def.component),doc=L.design(assembly.id);
    assert.deepEqual(assembly.sockets,def.sockets);
    assert.deepEqual(assembly.slots,def.slots);
    assert.deepEqual(assembly.placements,doc.instances.slice(1).map(({id,component,socket,frame,transform})=>
      ({id,component,socket,frame,transform})));
    for(const part of assembly.placements)assert.ok(assembly.uses.includes(part.component));
  }
  const station=L.get(S.catalog.model);
  assert.deepEqual(station.placements.map(p=>p.transform.translationMm),[[-24,3,0],[39,3,0]]);
  assert.ok(!L.get(cabinet).uses.includes(gauge));
  for(const part of C.catalog.components.filter(c=>c.id!=='scene')){
    const item=L.get('component.cabinet.'+part.id);
    assert.equal(item.scope,'model-bound');
    assert.deepEqual(item.hosts,['cabinet-editor']);
    assert.ok(L.get(cabinet).uses.includes(item.id));
    assert.deepEqual(item.controls.map(c=>c.path),C.keys.filter(k=>C.catalog.axes[k].component===part.id));
    assert.deepEqual(L.design(item.id),C.create());
  }
  assert.ok(L.link(L.design(cabinet)).startsWith('../index.html#spec='));
  assert.ok(L.link(L.design(gauge,{host:'cabinet'})).startsWith('index.html#spec='));
});

test('controls expose precise domains, host defaults, inheritance and active preset values',()=>{
  const defaults=new Map();
  for(const h of Object.keys(L.hostNames)){
    const spec=L.base(h);
    defaults.set(h,byModel.get(spec.model).resolve(spec));
  }
  for(const item of L.items){
    const paths=item.controls.map(a=>a.path);
    assert.equal(new Set(paths).size,paths.length,item.id);
    const selected=new Map();
    for(const axis of item.controls){
      for(const h of axis.hosts){
        const d=defaults.get(h),e=byModel.get(d.spec.model);
        const original=e.catalog.axes[axis.path],actual=axis.hostDefaults?.[h]||axis;
        assert.ok(item.hosts.includes(h));
        assert.equal(axis.type,original.type);
        assert.equal(axis.label,original.label);
        for(const k of ['min','max','step','unit','inherits','maxLength'])
          assert.equal(axis[k],original[k]);
        const options=axis.path==='scene.host'?original.options.filter(o=>o.value===h):original.options;
        assert.deepEqual(axis.hostOptions?.[h]??axis.options,options,[item.id,axis.path,h].join(' '));
        if(h===(axis.defaultHost??item.defaultHost))assert.deepEqual(axis.options,options);
        assert.equal(actual.default,d.spec.values[axis.path]);
        assert.equal(actual.effectiveDefault,d.values[axis.path]);
        assert.equal(actual.defaultSource,d.sources[axis.path]);
        if(own(item,'changes')&&item.selectableHosts.includes(h)){
          if(!selected.has(h))selected.set(h,e.resolve(L.design(item.id,{host:h})));
          const current=selected.get(h);
          assert.equal(actual.selectedValue,current.spec.values[axis.path]);
          assert.equal(actual.selectedEffective,current.values[axis.path]);
          assert.equal(actual.selectedSource,current.sources[axis.path]);
        }
      }
    }
  }
  const alloy=L.get(lamp).controls.find(c=>c.path==='lamp.alloy');
  assert.deepEqual([alloy.default,alloy.effectiveDefault,alloy.defaultSource],[null,'brass','materials.alloy']);
  const rig=L.get('environment.platform').controls.find(c=>c.path==='light.kelvin');
  assert.equal(rig.selectedSource,'environments/platform@1/values/light.kelvin');
  assert.equal(rig.selectedEffective,I.resolve(I.create({'environment.id':'platform'})).values['light.kelvin']);
});

test('every advertised choice is accepted for its host, including station-only framing',()=>{
  for(const item of L.items){
    for(const field of item.controls){
      for(const host of field.hosts){
        const choices=field.hostOptions?.[host]??field.options;
        for(const {value} of choices??[]){
          const changes={[field.path]:value};
          const design=L.design(item.id,{host,changes});
          assert.equal(design.values[field.path],value,[item.id,host,field.path,value].join(' '));
        }
      }
    }
  }
  for(const id of ['preset.front','preset.angle','preset.gauge','preset.movement','preset.lenses']){
    const item=L.get(id),framing=item.controls.find(c=>c.path==='scene.view');
    assert.equal(item.defaultHost,'cuff');
    assert.deepEqual(framing.options,I.catalog.axes['scene.view'].options);
    assert.deepEqual(framing.hostOptions,{station:S.catalog.axes['scene.view'].options});
    const changes={'scene.view':'lamp'};
    issue(()=>L.design(id,{changes}),'INVALID_VALUE','/values/scene.view');
    assert.equal(L.design(id,{host:'station',changes}).values['scene.view'],'lamp');
  }
});

test('all model recipes are present once per engine and retain host-specific differences',()=>{
  const presets=L.search({kind:'preset'});
  for(const e of engines){
    const records=presets.filter(item=>item.models.includes(e.catalog.model));
    assert.equal(records.length,e.catalog.recipes.length);
    for(const recipe of e.catalog.recipes){
      const matches=records.filter(row=>row.recipeId===recipe.id);
      assert.equal(matches.length,1,recipe.id);
      const entry=matches[0];
      assert.deepEqual(entry.changes,recipe.changes);
      assert.equal(entry.name,recipe.name);
      assert.equal(entry.reference,recipe.reference);
      if(recipe.changes['scene.host'])assert.deepEqual(entry.hosts,[recipe.changes['scene.host']]);
    }
  }
  assert.deepEqual(L.get('preset.watches').hosts,['cuff']);
  assert.deepEqual(L.get('preset.station.watches').hosts,['station']);
  assert.equal(L.design('preset.watches').values['scene.host'],'cuff');
  assert.equal(L.design('preset.station.watches').values['scene.host'],'station');
  assert.deepEqual(L.get('preset.open').models,[I.catalog.model,S.catalog.model]);
  assert.ok(L.get(gauge).presets.includes('preset.open'));
  assert.ok(L.get(lamp).presets.includes('preset.ruby'));
  assert.ok(L.get('preset.ruby').uses.includes('material.ruby'));
  assert.deepEqual(L.design('preset.ruby'),L.design(lamp,{preset:'preset.ruby'}));
});

test('each selectable item and compatible host/preset combination makes a new, replayable editor design',()=>{
  const before=hash(L.items);
  let generated=0,combined=0;
  function verify(spec,expected){
    const e=byModel.get(spec.model);
    assert.deepEqual(spec,expected);
    assert.deepEqual(e.canonical(spec),expected);
    const link=L.link(spec);
    assert.deepEqual(e.fromHash(link.slice(link.indexOf('#'))),expected);
  }
  for(const item of L.items){
    if(!item.editable){
      issue(()=>L.design(item.id),'NOT_EDITABLE','/id');
      continue;
    }
    const a=L.design(item.id),b=L.design(item.id);
    assert.notEqual(a,b);
    assert.deepEqual(a,b);
    assert.deepEqual(a,L.design(item.id,{host:item.defaultHost}));
    for(const host of item.selectableHosts){
      const initial=L.base(host),e=byModel.get(initial.model);
      const defaults=e.patch(initial,item.changesByHost?.[host]??item.changes??{});
      verify(L.design(item.id,{host}),defaults);
      generated++;
      for(const preset of item.presets){
        const recipe=L.get(preset);
        if(!recipe.hosts.includes(host))continue;
        verify(L.design(item.id,{host,preset}),e.patch(defaults,recipe.changes));
        combined++;
      }
    }
  }
  assert.equal(generated,200);
  assert.ok(combined>=300);
  const changes={'lamp.power':.35,'gauge.reading':28};
  const trial=L.design(lamp,{preset:'preset.ruby',changes});
  assert.equal(trial.instances[2].bindings.lampHousing.id,'nickel');
  assert.equal(trial.instances[2].bindings.lampLens.id,'ruby');
  assert.equal(trial.values['lamp.power'],.35);
  assert.equal(trial.values['gauge.reading'],28);
  assert.equal(L.design('preset.ruby').values['lamp.power'],.9);
  assert.equal(L.design(lamp).values['lamp.lens'],'amber');
  assert.equal(hash(L.items),before);
});

test('literal filters intersect and invalid or incompatible selections fail without fallback',()=>{
  assert.deepEqual(L.search(),L.items);
  assert.deepEqual(ids(L.search({q:'  SIGHAL   LAMP  '})),[]);
  assert.deepEqual(ids(L.search({kind:'component',q:'Signal LAMP',host:'station'})),[lamp]);
  assert.deepEqual(ids(L.search({kind:'assembly',uses:gauge})),L.get(gauge).usedBy);
  assert.deepEqual(ids(L.search({kind:'component',model:S.catalog.model,tag:'reusable'})),[gauge,lamp]);
  assert.deepEqual(ids(L.search({kind:'component',model:I.catalog.model})),[gauge]);
  assert.deepEqual(ids(L.search({kind:'assembly',host:'cabinet-editor'})),[C.catalog.model]);
  for(const host of Object.keys(L.hostNames)){
    const single=L.search({host});
    assert.ok(single.length);
    for(const model of L.models)assert.deepEqual(ids(L.search({host,model})),L.base(host).model===model?ids(single):[]);
  }
  assert.ok(L.search({kind:'material',usedBy:lamp}).some(item=>item.id==='material.ruby'));
  assert.equal(L.design(gauge,{preset:'preset.green'}).model,S.catalog.model);
  issue(()=>L.search({host:'signal'}),'INVALID_VALUE','/host');
  issue(()=>L.search({q:22}),'INVALID_VALUE','/q');
  issue(()=>L.search({missing:true}),'UNKNOWN_FIELD','/missing');
  issue(()=>L.search({kind:'recipe'}),'INVALID_VALUE','/kind');
  issue(()=>L.search({uses:'unknown'}),'UNKNOWN_ID','/uses');
  issue(()=>L.get('lamp'),'UNKNOWN_ID','/id');
  issue(()=>L.design(lamp,{host:'cuff'}),'INVALID_VALUE','/host');
  issue(()=>L.design(lamp,{preset:'ruby'}),'UNKNOWN_ID','/preset');
  issue(()=>L.design(lamp,{preset:'preset.handles-open'}),'INCOMPATIBLE_PRESET','/preset');
  issue(()=>L.design(gauge,{host:'control',preset:'preset.green'}),'INCOMPATIBLE_PRESET','/preset');
  issue(()=>L.design(gauge,{changes:{'scene.host':'cabinet'}}),'INVALID_VALUE','/values/scene.host');
  issue(()=>L.design(lamp,{changes:{'lamp.power':.751}}),'INVALID_VALUE','/values/lamp.power');
  issue(()=>L.design(cabinet,{changes:{'scene.yawDeg':99}}),'INVALID_VALUE','/values/scene.yawDeg');
  issue(()=>L.design(gauge,{wrong:true}),'UNKNOWN_FIELD','/wrong');
  issue(()=>L.design(gauge,{changes:null}),'EXPECTED_OBJECT','/values');
  issue(()=>L.design('material.wood',{host:'station'}),'INVALID_VALUE','/host');
  issue(()=>L.link({model:'other'}),'WRONG_MODEL','/model');
});

test('classic scripts run without a renderer or network and agree byte for byte with Node',()=>{
  const context=vm.createContext({});
  for(const name of ['../patterns/engine.js','../composer/design.js','scenes/data.js','scenes/engine.js',
    'station/data.js','station/engine.js','collection-stock.js','collection.js']){
    const source=fs.readFileSync(path.resolve(__dirname,'..',name),'utf8');
    vm.runInContext(source,context,{filename:name});
  }
  const offline=source=>JSON.parse(vm.runInContext('JSON.stringify('+source+')',context));
  assert.equal(hash(offline('DesignLibrary.items')),hash(L.items));
  const links=offline('DesignLibrary.items.filter(i=>i.editable).map(i=>DesignLibrary.link(DesignLibrary.design(i.id)))');
  assert.equal(hash(links),hash(L.items.filter(i=>i.editable).map(i=>L.link(L.design(i.id)))));
  assert.deepEqual(offline('DesignLibrary.design("nocturne.lamp@1",{preset:"preset.ruby"})'),L.design('preset.ruby'));
});
