'use strict';
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('sharp');
const scratch=path.resolve(__dirname,'../.work');
fs.mkdirSync(scratch,{recursive:true});
const temp=fs.mkdtempSync(path.join(scratch,'nocturne-runtime-'));
process.env.NOCTURNE_CACHE=temp;
const C=require('../design.js');
const S=require('../runtime.js');
const P=require('../previews.js');
const J=require('../jobs.cjs');
const store=require('../store.cjs');

after(()=>{J.shutdown();fs.rmSync(temp,{recursive:true,force:true})});
const expect=code=>err=>err.issue?.code===code;

test('all bundled scenes have unique, unmodified 5:3 plates and match the pinned build',async()=>{
  assert.equal(P.plates.length,76);
  const seen=new Set(),files=new Set();
  for(const entry of P.plates){
    const doc=C.create(entry.changes);
    const identity=S.rawIdentity(doc);
    assert.ok(!seen.has(identity),entry.file);
    assert.ok(!files.has(entry.sha256),entry.file);
    const bytes=fs.readFileSync(path.join(store.root,entry.file));
    assert.equal(store.sha(bytes),entry.sha256,entry.file);
    const {info}=await sharp(bytes).raw().toBuffer({resolveWithObject:true});
    assert.deepEqual([info.width,info.height],[900,540]);
    assert.equal(S.preview(doc),entry.file);
    seen.add(identity);files.add(entry.sha256);
  }
  for(const [name,hash] of Object.entries(P.build.files)){
    assert.equal(store.source(name,true)??hash,hash,name);
  }
});
test('coverage of the default inspector, recipe library, light/alloy grid and example',()=>{
  const base=C.create();
  for(const id of C.keys){
    for(const v of C.samples(base,id))assert.ok(S.preview(C.patch(base,{[id]:v})),id+' '+v);
  }
  for(const r of C.catalog.recipes)assert.ok(S.preview(C.patch(base,r.changes)),r.id);
  for(const s of C.sweep(base,['materials.hardware.alloy','scene.lighting']))assert.ok(S.preview(s));
  assert.ok(S.preview(require('../examples/asymmetric-wear.json')));
});
test('only equal effective geometry, surface and render settings reuse a plate',()=>{
  const spec=C.create();
  const labelled=C.create({'plaque.label':'Étoile','handles.left.alloy':'brass'},['scene.lighting']);
  assert.equal(S.rawIdentity(labelled),S.rawIdentity(spec));
  assert.notDeepEqual(S.labels(labelled),S.labels(spec));
  assert.equal(S.preview(labelled),S.preview(spec));
  const left=C.create({'materials.hardware.alloy':'copper','handles.left.alloy':'brass'});
  const right=C.create({'handles.right.alloy':'copper'});
  assert.equal(S.preview(left),S.bundled(right).file);
  assert.equal(S.preview(C.patch(left,{'handles.right.alloy':'brass'})),S.preview(spec));
  assert.notDeepEqual(C.diff(left,right).values,[]);
  for(const options of [{quality:'final'},{quality:'final',width:900},{width:720}])
    assert.equal(S.preview(spec,options),null);
  assert.equal(S.preview(C.create({'scene.yawDeg':13})),null);
  assert.deepEqual(S.labels(C.create({'scene.view':'left'})),[]);
  assert.deepEqual(S.labels(C.create({'scene.view':'plaque'})).map(l=>l.key),['plaque.label']);
  assert.equal(S.labels(C.create({'scene.view':'dial'}))[0].key,'dial.label');
  assert.equal(S.settings({quality:'final'}).width,2320);
  assert.equal(S.settings().seed,23);
  for(const [opts,code] of [[null,'OPTIONS'],[{width:901},'WIDTH'],[{width:'900'},'WIDTH'],
    [{seed:45},'UNKNOWN_FIELD'],[{quality:'draft'},'QUALITY'],[{views:['left','left']},'VIEWS'],
    [{views:[]},'VIEWS'],[{views:['../bad']},'VIEWS']])
    assert.throws(()=>S.settings(opts),expect(code));
});
test('duplicate subscriptions cancel separately, damaged objects are detected and rebuilt',async()=>{
  const spec=C.create({'plaque.label':'A&B <M>'});
  const first=J.start('render',spec);
  const second=J.start('render',C.locks(spec,['scene.lighting']));
  assert.ok(second.shared);
  assert.notEqual(first.id,second.id);
  assert.equal(J.cancel(first.id).status,'canceled');
  const unrelated=J.start('render',C.create({'scene.yawDeg':11}));
  assert.equal(J.cancel(unrelated.id).status,'canceled');
  const result=await J.wait(second.id);
  assert.equal(result.status,'complete',result.error?.message);
  assert.equal(result.cached,true);
  assert.equal(result.rawSha256,S.bundled(spec).sha256);
  assert.notEqual(result.sha256,result.rawSha256);
  assert.equal(result.uri.startsWith('file:///'),true);
  assert.equal(store.sha(fs.readFileSync(result.file)),result.sha256);
  assert.equal(J.cancel(second.id).status,'complete');
  assert.equal(J.status(first.id).status,'canceled');
  fs.writeFileSync(result.file,'invalid');
  assert.equal(J.status(second.id).error.code,'DAMAGED_OUTPUT');
  assert.equal(store.artifact(path.basename(result.file)),null);
  const recovered=await J.wait(J.start('render',spec).id);
  assert.equal(recovered.sha256,result.sha256);
  assert.equal(recovered.status,'complete');
  assert.equal(store.sha(fs.readFileSync(result.file)),result.sha256);
  assert.throws(()=>J.status('../x'),expect('JOB_ID'));
  assert.throws(()=>J.cancel('f'.repeat(32)),expect('NOT_FOUND'));
  assert.throws(()=>J.start('export',C.locks(spec,['scene.view']),{views:['left']}),expect('LOCKED'));
});
test('JSON import refuses duplicates, unknown models and oversized inputs',async()=>{
  const file=content=>new Blob([content]);
  assert.deepEqual(await S.importFile(file(JSON.stringify(C.create()))),C.create());
  await assert.rejects(S.importFile(file('{"model":"a","model":"b"}')),/duplicate|repeat/i);
  await assert.rejects(S.importFile(file(JSON.stringify({...C.create(),model:'cabinet@2'}))),expect('WRONG_MODEL'));
  await assert.rejects(S.importFile(file('x'.repeat(65537))),expect('SIZE'));
});

test('named recipe import patches the target without overriding its locks or other edits',async()=>{
  const recipe=C.recipe('Copper',{'materials.hardware.alloy':'copper'});
  const base=C.create({'dial.label':'E. Hill','scene.lighting':'lamp'},['scene.lighting']);
  const file=new Blob([JSON.stringify(recipe)]);
  assert.deepEqual(await S.importFile(file,base),C.patch(base,recipe.changes));
  assert.throws(()=>S.readDesign({...recipe,id:'unrelated'},base),expect('RECIPE'));
  assert.throws(()=>S.readDesign({...recipe,extra:1},base),expect('RECIPE'));
  assert.throws(()=>S.readDesign({...recipe,model:'other@2'},base),expect('WRONG_MODEL'));
  await assert.rejects(S.importFile(file,C.locks(base,['handles.left.alloy'])),expect('LOCKED'));
});

test('the browser keys each request by its submitted options even if the caller changes them',async()=>{
  const vm=require('node:vm');
  const scope={Cabinet:C,CabinetPlates:P,location:{protocol:'http:',hostname:'127.0.0.1'},
    fetch:async()=>({json:async()=>({result:{status:'complete',url:'/artifact/preview.webp'}})})};
  vm.runInNewContext(fs.readFileSync(require.resolve('../runtime.js'),'utf8'),scope);
  const browser=scope.Studio;
  await assert.rejects(browser.render(C.create(),{views:['left']}),expect('VIEWS'));
  const opts={width:720};
  const pending=browser.render(C.create(),opts);
  opts.quality='final';
  opts.width=2320;
  await pending;
  assert.equal(browser.preview(C.create(),{width:720}),'/artifact/preview.webp');
  assert.equal(browser.preview(C.create(),opts),null);
});
