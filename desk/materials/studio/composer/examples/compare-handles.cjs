#!/usr/bin/env node
'use strict';
// Run with node examples/compare-handles.cjs. All three jobs use bundled previews.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {execute,issue}=require('../operations.cjs');
const {wait}=require('../jobs.cjs');
const {bundled}=require('../runtime.js');
const {root,sha,build,digest}=require('../store.cjs');
const pack=require('../previews.js');

async function run() {
  const blank=execute('new');
  const copper=execute('patch',{spec:blank,changes:{'materials.hardware.alloy':'copper'}});
  const locked=execute('lock',{spec:copper,locks:['scene.lighting']});
  const worn=execute('patch',{spec:locked,changes:{'handles.left.wear':.75}});

  const diff=execute('diff',{a:blank,b:worn});
  assert.deepEqual(diff.values.map(x=>x.path),['materials.hardware.alloy','handles.left.wear']);
  assert.deepEqual(diff.locks,[{path:'scene.lighting',locked:true}]);
  assert.deepEqual(diff.effective.map(x=>x.path),[
    'materials.hardware.alloy','handles.left.alloy','handles.left.wear','handles.right.alloy'
  ]);
  const {values}=execute('resolve',{spec:worn});
  assert.equal(values['handles.left.alloy'],'copper');
  assert.equal(values['handles.right.alloy'],'copper');
  assert.equal(values['handles.left.wear'],.75);
  assert.equal(values['handles.right.wear'],.5);

  const variants=execute('sweep',{spec:worn,axes:{'handles.left.wear':[null,.75]}});
  assert.deepEqual(variants,[locked,worn]);
  // Fail before requesting any work if this installation lacks the preview data.
  assert.equal(digest(build(pack.build)),digest(pack.build),'This preview pack belongs to a different build.');
  for(const spec of variants) {
    const plate=bundled(spec);
    assert.ok(plate,'Expected a bundled preview.');
    assert.equal(sha(fs.readFileSync(path.join(root,plate.file))),plate.sha256);
  }
  async function request(method,spec) {
    const result=await wait(execute(method,{spec}).id);
    assert.equal(result.status,'complete',result.error?.message);
    assert.ok(result.cached);
    return {uri:result.uri,sha256:result.sha256};
  }
  const comparison=await Promise.all(variants.map(spec=>request('render',spec)));
  return {diff,comparison,archive:await request('export',worn),editor:execute('link',{spec:worn}).url};
}
run().then(result=>console.log(JSON.stringify(result,null,2))).catch(error=>{
  console.error(JSON.stringify({error:issue(error)}));
  process.exitCode=1;
});
