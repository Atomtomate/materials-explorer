'use strict';
const fs=require('node:fs'),path=require('node:path'),os=require('node:os');
const {spawnSync}=require('node:child_process');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const K=require('../engine.js'),index=require('../manifest.json');
const root=path.dirname(__dirname);
const base=K.create(), keys=K.keys;
const bad=(code,fn)=>assert.throws(fn,e=>e.issue?.code===code);
assert.deepEqual(K.catalog,require('../catalog.json'));
assert.deepEqual(K.schema,require('../schema.json'));
assert.deepEqual(base,require('../examples/dial.json'));
assert.equal(K.catalog.facets.length,13);
assert.equal(new Set(K.catalog.facets.map(o=>o.id)).size,13);
assert.equal(index.model,K.catalog.model);
assert.equal(Object.keys(index.plates).length,90);
assert.equal(fs.readdirSync(path.join(root,'plates')).filter(f=>f.endsWith('.webp')).length,90);
assert.deepEqual(require('../references.js'),require('../references.json'));
assert.equal(require('../references.json').length,7);
for(const ref of require('../references.json')){
  for(const file of [ref.file,ref.stationFile]){
    assert.match(file,/^\.\.\/library\/(station\/)?plates\/[\w-]+\.webp$/);
    assert.ok(fs.statSync(path.join(root,file)).size);
  }
  for(const id of ref.facets)assert.ok(K.catalog.facets.some(f=>f.id===id));
}
const specs=K.sweep(base,keys);
assert.deepEqual(specs,K.sweep(base,[...keys].reverse()));
const unique=new Set(),names=new Set();
for(const s of specs){
  const r=K.resolve(s);
  assert.deepEqual(K.fromHash(r.href.slice(10)),s);
  assert.deepEqual(K.parse(JSON.stringify(s)),s);
  assert.equal(r.properties.length,13);
  assert.equal(r.bindings.camera.lensMm,64.8);
  assert.equal(r.bindings.pointerClockwiseDeg,40.5);
  assert.equal(r.properties.filter(f=>f.mode==='input').length,4);
  const rec=index.plates[r.id];
  assert.equal(rec.file,r.plate);
  const bytes=fs.readFileSync(path.join(root,r.plate));
  assert.equal(rec.bytes,bytes.length);
  assert.equal(rec.sha256,createHash('sha256').update(bytes).digest('hex'));
  assert.equal(bytes.toString('ascii',8,12),'WEBP');
  names.add(r.id);unique.add(rec.sha256);
  for(const k of keys){
    const pinned=K.locks(s,[k]);
    assert.equal(K.resolve(pinned).plate,r.plate);
    bad('LOCKED',()=>K.patch(pinned,{[k]:s.values[k]}));
    bad('LOCKED',()=>K.sweep(pinned,[k]));
    for(const alt of K.sweep(s,[k])){
      assert.ok(K.diff(s,alt).values.every(change=>change.path===k));
      assert.deepEqual(K.patch(s,{[k]:alt.values[k]}),alt);
      for(const field of keys)if(k!==field)assert.equal(alt.values[field],s.values[field]);
      const next=K.resolve(alt);
      for(const prop of next.properties)if(prop.path!==k)assert.deepEqual(prop,r.properties.find(x=>x.id===prop.id));
    }
  }
  for(const a of keys)for(const b of keys)if(a!==b){
    assert.deepEqual(K.patch(K.patch(base,{[a]:s.values[a]}),{[b]:s.values[b]}),
                     K.patch(K.patch(base,{[b]:s.values[b]}),{[a]:s.values[a]}));
  }
}
assert.equal(unique.size,90);
assert.equal(names.size,90);
for(const wrong of ['4',1.3,0,6,false,null,{},[]])bad('INVALID_VALUE',()=>K.patch(base,{'dial.detail':wrong}));
bad('INVALID_VALUE',()=>K.patch(base,{'trim.alloy':'any metal'}));
bad('UNKNOWN_FIELD',()=>K.patch(base,{vibe:'vintage'}));
bad('UNKNOWN_FIELD',()=>K.patch(base,K.parse('{"__proto__":{}}')));
bad('MISSING_FIELD',()=>K.canonical({model:base.model,locks:[],values:{}}));
bad('WRONG_MODEL',()=>K.canonical({...base,model:'nocturne.volume@999'}));
bad('UNKNOWN_FIELD',()=>K.canonical({...base,other:0}));
bad('DUPLICATE_FIELD',()=>K.locks(base,['scene.light','scene.light']));
bad('DUPLICATE_FIELD',()=>K.parse('{"model":"a","model":"b"}'));
bad('DUPLICATE_FIELD',()=>K.parse('{"values":{"a":1,"\\u0061":2}}'));
bad('DUPLICATE_FIELD',()=>K.sweep(base,['trim.alloy','trim.alloy']));
bad('EMPTY_SWEEP',()=>K.sweep(base,[]));
bad('INVALID_JSON',()=>K.parse('{"bad":1,}'));
bad('INVALID_LINK',()=>K.fromHash('#spec=xxx%y'));
bad('INVALID_LINK',()=>K.fromHash('#unknown'));
const locked=require('../examples/locked.json');
bad('LOCKED',()=>K.patch(locked,{'scene.light':'window','trim.alloy':'nickel'}));
assert.equal(locked.values['scene.light'],'bench');
assert.equal(K.sweep(locked,['scene.light','dial.detail']).length,15);
function cli(args,input,expected=0){
  const run=spawnSync(process.execPath,[path.join(root,'cli.cjs'),...args],{cwd:root,encoding:'utf8',input});
  assert.equal(run.status,expected,run.stderr);
  assert.equal(expected?run.stdout:run.stderr,'');
  return JSON.parse(expected?run.stderr:run.stdout);
}
for(const command of ['catalog','schema','references'])assert.deepEqual(cli([command]),require('../'+command+'.json'));
assert.deepEqual(cli(['new']),base);
assert.deepEqual(cli(['validate','-'],JSON.stringify(base)),base);
assert.deepEqual(cli(['patch','examples/locked.json','examples/window.json']),K.patch(locked,{'scene.light':'window'}));
assert.deepEqual(cli(['locks','-','[]'],JSON.stringify(locked)),K.locks(locked,[]));
assert.deepEqual(cli(['diff','examples/dial.json','examples/locked.json']),K.diff(base,locked));
assert.equal(cli(['sweep','examples/locked.json','examples/vary.json']).length,15);
assert.deepEqual(cli(['resolve','examples/locked.json']),K.resolve(locked));
assert.deepEqual(K.fromHash(new URL(cli(['link','examples/locked.json']).url).hash),locked);
assert.equal(cli(['patch','examples/locked.json','{"trim.alloy":"brass"}'],null,2).error.code,'LOCKED');
assert.equal(cli(['validate','-'],'{"model":1,"model":2}',2).error.code,'DUPLICATE_FIELD');
const dir=fs.mkdtempSync(path.join(os.tmpdir(),'nocturne-dial-test-'));
try{
  const outputs=['one.webp','two.webp'].map(file=>path.join(dir,file));
  const results=outputs.map(file=>cli(['render','examples/dial.json',file]));
  assert.equal(results[0].sha256,results[1].sha256);
  assert.equal(cli(['render','examples/dial.json',outputs[0]],null,1).error.code,'EEXIST');
  assert.ok(fs.readFileSync(outputs[0]).equals(fs.readFileSync(outputs[1])));
}finally{
  for(const f of ['one.webp','two.webp'])if(fs.existsSync(path.join(dir,f)))fs.unlinkSync(path.join(dir,f));
  fs.rmdirSync(dir);
}
console.log('PASS · 90 distinct verified plates, 13 properties, seven references, every one-axis edit, independent edit order, locks, strict JSON, CLI and repeat export.');
