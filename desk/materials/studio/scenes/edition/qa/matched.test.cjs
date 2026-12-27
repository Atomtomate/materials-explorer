'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const {check,mean,inspect}=require('./matched.cjs');
const index=require('../../inventory/proofs/matched.json');

test('display differences weight each channel of every pixel equally',()=>{
  assert.equal(mean(Buffer.from([0,5,20,7,9,10]),Buffer.from([0,11,8,7,9,10])),3);
  assert.throws(()=>mean(Buffer.alloc(6),Buffer.alloc(3)),{code:'ERR_ASSERTION'});
});

test('a same-sample claim also requires the same hardware and an identified control',async()=>{
  const device={backend:'CUDA',name:'Fixture',...require('../device.cjs').drivers()};
  await assert.rejects(inspect(index,'matched',{current:{device}}),/device/);
  await assert.rejects(inspect(index,'matched-device',{}),/device/);
  const tagged={...index,device,images:Object.fromEntries(Object.entries(index.images)
    .map(([k,v])=>[k.replace('-matched.','-matched-device.'),v]))};
  await assert.rejects(inspect(tagged,'matched-device',{current:{device:{...device,name:'Wrong'}}}),/Mixed Cycles/);
});

test('three matched 18× masters decode to the registered pixels at the production budget',async()=>{
  const verified=await check();
  assert.equal(verified.settings.samples,28);
  assert.equal(verified.settings.threads,6);
  assert.equal(Object.keys(verified.images).length,3);
});

test('reject a stale worker, changed budget, moved gate or mismatched decoded RGB',async()=>{
  for(const change of [
    i=>{i.workerSHA256='0'.repeat(64)},
    i=>{i.settings.samples=12},
    i=>{i.images['glass-scale-matched.webp'].rect[0]++},
    i=>{i.images['glass-scale-matched.webp'].rgbSHA256='0'.repeat(64)},
    i=>{i.images['glass-scale-matched.webp'].webpSHA256='0'.repeat(64)}
  ]){
    const altered=structuredClone(index);
    change(altered);
    await assert.rejects(check(altered),{code:'ERR_ASSERTION'});
  }
});
