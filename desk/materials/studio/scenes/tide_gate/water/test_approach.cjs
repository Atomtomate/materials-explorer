'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const folder=path.join(__dirname,'assembly','aligned');
const proof=require('./assembly/aligned/approach.json');
const {held,moved}=require('./assembly/aligned/approach-meter.json');
const control=require('./assembly/smalt/meter.json')['day-smalt'];
const {inspect,dock, shelf}=require('./approach.cjs');
assert.equal(proof.countAll,42431);
assert.equal(proof.admitted,240);
assert.equal(proof.inward,68);
assert.equal(proof.suggestion.wave.areas[3],0);
assert.equal(proof.candidate.wave.strongRun,proof.maximum.strongRun);
assert(proof.held.wave.both>proof.maximum.both);
for(const key of ['candidate','held','suggestion']){
  const r=proof[key];
  for(const [view,cam] of [['dock',dock],['shelf',shelf]]){
    const row=inspect(r.dx,r.dy,cam,1600);
    for(const k of ['common','commonMid','totalArea'])
      assert(Math.abs(row[k]-r[view][k])<.01);
  }
}
assert.deepEqual(held.files,control.files);
assert.equal(held.image,control.image);
assert.equal(moved.image,hash(path.join(folder,'day-approach.webp')));
for(const [name,sha] of Object.entries(moved.source))assert.equal(hash(path.join(__dirname,name)),sha);
for(const r of [moved,held]){
  assert.equal(r.seed,1827);
  assert.equal(r.samples,24);
  assert.deepEqual(r.device,control.device);
  assert.equal(r.display.all.values.length,8);
  assert.equal(r.raw.all.above05,3);
  assert.equal(r.columns,r.prefilter[1]-r.prefilter[0]+1);
}
assert.equal(moved.dx,proof.candidate.dx);
assert.equal(moved.dy,proof.candidate.dy);
assert.deepEqual(moved.placement.staff,[4.145,4.494,-.35]);
assert(moved.placement.minClearanceTestedTips_m>.014);
assert(moved.placement.bedBeyondReturn_m>.007);
assert.equal(moved.placement.objects.length,11);
assert.equal(held.display.all.above05,3);
assert.equal(moved.display.all.above05,1);
assert.deepEqual([held.columns,moved.columns],[187,163]);
console.log("Verified rigid translation, matched camera, source and image IDs and separation measurements.");
