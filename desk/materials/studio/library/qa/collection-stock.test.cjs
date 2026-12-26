'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const cabinet=require('../../composer/design.js');
const instrument=require('../scenes/engine.js');
const station=require('../station/engine.js');
const collect=require('../collection-stock.js');
const rows=collect({cabinet,instrument,station});
const get=id=>rows.find(r=>r.id===id);
const original='cabinet-editor';
const engines={[original]:cabinet,cuff:instrument,control:instrument,cabinet:instrument,station};
const base=host=>engines[host].create(host===original?{}:{'scene.host':host});
const local=href=>path.resolve(__dirname,'..',href.split(/[?#]/)[0]);

test('offline scripts and CommonJS return the same plain JSON data',()=>{
  const shell=vm.createContext({});
  for(const name of ['../patterns/engine.js','../composer/design.js','scenes/data.js','scenes/engine.js',
                     'station/data.js','station/engine.js','collection-stock.js']){
    vm.runInContext(fs.readFileSync(local(name),'utf8'),shell,{filename:name});
  }
  const offline=vm.runInContext(
    'JSON.stringify(CollectionStock({cabinet:Cabinet,instrument:Instrument,station:Station}))',shell);
  assert.deepEqual(JSON.parse(offline),rows);
  assert.deepEqual(collect({cabinet,instrument,station}),rows);
});

test('one entry per stock, keeping cabinet jewels and lighting distinct from signal filters and rigs',()=>{
  const materials=rows.filter(r=>r.kind==='material');
  const rigs=rows.filter(r=>r.kind==='environment');
  assert.equal(new Set(rows.map(r=>r.id)).size,rows.length);
  assert.equal(materials.length,30);
  assert.equal(materials.filter(r=>r.selectable).length,17);
  assert.equal(rigs.length,7);
  for(const group of ['materials','environments']){
    for(const entry of instrument.catalog[group])
      assert.deepEqual(station.catalog[group].find(r=>r.id===entry.id),entry);
    for(const entry of station.catalog[group]){
      const row=get(group.slice(0,-1)+'.'+entry.id);
      assert.equal(row.version,entry.version);
      assert.equal(row.name,entry.name);
      if(entry.linearRGB){
        assert.deepEqual(row.linearRGB,entry.linearRGB);
        assert.match(row.swatch,/^#[a-f0-9]{6}$/);
      }
    }
  }
  assert.deepEqual(get('material.wood').selectableHosts,[original]);
  assert.deepEqual(get('material.wood').changes,{'frame.wood':'table'});
  assert.deepEqual(get('material.saddle').hosts,['cuff','cabinet','station']);
  for(const id of ['amber','ruby']){
    assert.deepEqual(get('material.'+id).changes,{'lamp.lens':id});
    assert.deepEqual(get('material.cabinet.'+id).changes,{'ornaments.jewel':id});
  }
  assert.equal(get('material.jewel').selectable,false);
  assert.equal(get('material.lampCore').selectable,false);
  assert.equal(get('material.petrol').selectable,false);
});

test('every stock option has one destination and every physical slot has a matching binding',()=>{
  for(const [host,e] of Object.entries(engines)){
    const scene=e.resolve(base(host));
    const bindings=rows.flatMap(r=>r.bindings.filter(b=>b.host===host).map(b=>({...b,row:r})));
    const paths=e===cabinet?
      e.keys.filter(p=>/\.(alloy|hide|wood|enamel|jewel|lighting)$/.test(p)):
      e.keys.filter(p=>/\.(alloy|leather|lens)$/.test(p)||p==='environment.id');
    for(const key of paths){
      for(const {value} of e.catalog.axes[key].options){
        const hits=bindings.filter(b=>b.path===key&&b.value===value);
        const count=host==='control'&&key==='materials.leather'?0:1;
        assert.equal(new Set(hits.map(b=>b.row.id)).size,count,[host,key,value].join(' '));
      }
    }
    for(const instance of scene.instances??[]){
      for(const [slot,ref] of Object.entries(instance.bindings)){
        const matches=bindings.filter(b=>b.slot===slot&&b.component===instance.component&&b.row.stockId===ref.id);
        assert.ok(matches.length,[host,instance.component,slot].join(' '));
      }
    }
  }
});

test('all supported assignments resolve on the declared host, component and slot',()=>{
  for(const r of rows){
    assert.ok(r.name&&r.description&&r.region&&r.bindings.length);
    assert.deepEqual(r.changes,r.changesByHost[r.hosts[0]]);
    assert.deepEqual(r.models,[...new Set(r.hosts.map(h=>engines[h].catalog.model))]);
    assert.deepEqual(new Set(r.usedBy),new Set(r.bindings.map(b=>b.component)));
    assert.deepEqual(new Set(r.selectableHosts),new Set(r.bindings.filter(b=>b.path).map(b=>b.host)));
    assert.equal(r.selectable,r.selectableHosts.length>0);
    for(const {host,component,slot,path:key,value,inherits,whenInherited} of r.bindings){
      const e=engines[host],primary=whenInherited??key;
      assert.ok(r.hosts.includes(host));
      const scene=e.resolve(key?e.patch(base(host),{[key]:value}):base(host));
      if(key){
        assert.ok(r.controls.some(c=>c.path===key&&c.hosts.includes(host)),[r.id,host,key].join(' '));
        assert.equal(scene.values[primary],value);
        if(whenInherited)assert.equal(scene.sources[whenInherited],key);
        if(inherits)assert.equal(e.catalog.axes[key].inherits,inherits);
      }else assert.equal(value,null);
      if(e===cabinet){
        assert.equal(component,r.kind==='environment'?e.catalog.model:
          'component.cabinet.'+e.catalog.axes[primary].component);
      }else if(r.kind==='environment'){
        assert.equal(component,scene.instances[0].component);
        assert.equal(scene.values['environment.id'],r.stockId);
        for(const [k,v] of Object.entries(r.settings)){
          assert.equal(scene.values[k],v);
          assert.equal(scene.sources[k],'environments/'+r.stockId+'@'+r.version+'/values/'+k);
        }
      }else{
        const part=scene.instances.find(i=>i.component===component);
        assert.deepEqual(part.bindings[slot],{id:r.stockId,version:r.version});
      }
    }
  }
});

test('shared assignments preserve local exceptions and respect direct and inherited locks',()=>{
  const alloy=get('material.copper');
  for(const [host,local,peer] of [['station','lamp.alloy','gauge.alloy'],
                                [original,'handles.right.alloy','handles.left.alloy']]){
    const e=engines[host],changes=alloy.changesByHost[host];
    const doc=e.patch(base(host),{[local]:'nickel'});
    const fresh=e.resolve(e.patch(e.locks(doc,[local]),changes));
    assert.equal(fresh.values[local],'nickel');
    assert.equal(fresh.values[peer],'copper');
    for(const key of [peer,Object.keys(changes)[0]]){
      assert.throws(()=>e.patch(e.locks(doc,[key]),changes),err=>err.issue.code==='LOCKED');
    }
  }
  for(const host of get('environment.platform').hosts){
    const e=engines[host],initial=e.patch(base(host),{'light.azimuthDeg':-85});
    const result=e.resolve(e.patch(initial,get('environment.platform').changes));
    assert.equal(result.values['light.azimuthDeg'],-85);
    assert.deepEqual(result.spec.instances,initial.instances);
  }
});

test('provenance retains licence and review terms without listing source studies as finishes',()=>{
  const manifest=require('../../catalog/manifest.json');
  const references=require('../../patterns/references.json');
  assert.equal(manifest.length,42);
  const linked=new Set();
  for(const r of rows){
    if(r.thumbnail)assert.ok(fs.existsSync(local(r.thumbnail)),r.thumbnail);
    for(const {href} of r.links)assert.ok(fs.existsSync(local(href)),href);
    for(const entry of r.provenance){
      const record=manifest.find(s=>s.id===entry.id);
      assert.ok(record,entry.id);
      for(const field of ['title','source','license'])assert.equal(entry[field],record[field],record.id);
      assert.equal(entry.review,record.review.status);
      assert.ok(entry.use);
      assert.equal(entry.href,'../catalog/index.html#'+record.id);
      assert.ok(r.links.some(l=>l.href===entry.href));
      assert.equal(get('material.'+entry.id),undefined);
      linked.add(record.id);
    }
    if(r.reference){
      const ref=references.find(s=>s.id===r.reference);
      assert.ok(fs.existsSync(local('../patterns/'+ref.file)));
      assert.ok(r.links.some(l=>l.href==='references.html?reference='+ref.id));
    }
  }
  assert.equal(linked.size,16);
  const board=manifest.find(s=>s.id==='plain');
  assert.deepEqual(get('material.cabinet.plain').provenance.map(s=>s.id),[board.id,...board.inputs]);
  for(const source of get('material.ground').provenance)assert.deepEqual(source.hosts,['cuff']);
});

test('the design library applies only supported host patches and resolves control defaults per editor',()=>{
  const library=require('../collection.js');
  for(const row of rows){
    const item=library.get(row.id);
    for(const component of row.usedBy)assert.ok(library.get(component).uses.includes(row.id));
    for(const host of row.hosts){
      const e=engines[host],initial=base(host);
      if(!row.selectableHosts.includes(host)){
        assert.deepEqual(row.changesByHost[host],{});
        assert.throws(()=>library.design(row.id,{host}),err=>
          err.issue.code===(row.selectable?'INVALID_VALUE':'NOT_EDITABLE'));
        continue;
      }
      const result=library.design(row.id,{host});
      assert.deepEqual(result,e.patch(initial,row.changesByHost[host]));
      const before=e.resolve(initial),after=e.resolve(result);
      for(const field of item.controls.filter(c=>c.hosts.includes(host))){
        const key=field.path,defaults=field.hostDefaults?.[host]??field;
        assert.equal(defaults.default,initial.values[key]);
        assert.equal(defaults.effectiveDefault,before.values[key]);
        assert.equal(defaults.defaultSource,before.sources[key]);
        assert.equal(defaults.selectedValue,result.values[key]);
        assert.equal(defaults.selectedEffective,after.values[key]);
        assert.equal(defaults.selectedSource,after.sources[key]);
      }
    }
  }
});
