'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const C=require('../design.js');
const pack=require('../previews.js');

test('Cabinet plate names still identify the exact inputs of the offline batch',()=>{
  const jobs=require('../bake.cjs').jobsFor(pack.build);
  const expected=new Map(jobs.map(job=>[JSON.stringify(job.changes),'composer/plates/'+job.id+'.webp']));
  for(const entry of pack.plates)assert.equal(entry.file,expected.get(JSON.stringify(entry.changes)),entry.file);
  assert.deepEqual(pack.defaults,C.create().values);
});

test('a later Cabinet default cannot silently relabel a bundled image',()=>{
  const key='backing.roughness';
  const base=C.create().values[key];
  const next=base===.6 ? .58 : .6;
  // Supply a new default without changing the saved design, its resolver or any image.
  const newer={...C,create:(values,locks)=>C.create({[key]:next,...values},locks)};
  const page={Cabinet:newer,CabinetPlates:pack};
  vm.runInNewContext(fs.readFileSync(require.resolve('../runtime.js'),'utf8'),page);
  const studio=page.Studio;
  let changed=0;
  for(const entry of pack.plates){
    const original=C.create(entry.changes);
    const current=newer.create(entry.changes);
    assert.equal(studio.preview(original),entry.file);
    if(studio.rawIdentity(current)!==studio.rawIdentity(original)){
      changed++;
      assert.notEqual(studio.preview(current),entry.file);
    }
  }
  assert.ok(changed>0);
  assert.equal(studio.preview(C.create({'dial.label':'WORKSHOP'})),studio.preview(C.create()));
});
