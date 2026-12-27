'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const bake=require('../bake.cjs');
const {readSamples,evaluate}=require('./lights.cjs');

let original,page,sky;
test.before(async()=>{
  const dir=path.resolve(__dirname,'../../frames');
  await bake.inspect(dir);
  original=readSamples(dir);
  page=original.patches.findIndex(p=>p.name==='Atlas');
  sky=original.patches.findIndex(p=>p.name==='Window');
});
function reject(change,reason){
  const copy=structuredClone(original);
  change(copy.values,copy);
  assert.throws(()=>evaluate(original,copy),reason);
}
test('the 36 verified original WebPs supply a complete paired control',()=>{
  const {clock,examples}=evaluate(original,structuredClone(original));
  assert.equal(clock.length,18);
  assert.deepEqual(examples.map(r=>r.time),['00:00','06:15','12:00']);
  assert(clock.every(r=>r.gain>r.drift));
});
test('a dark lamp at one time, weak midnight lift and a permanently bright page fail',()=>{
  reject(v=>{v['1430-on'][page]=v['1430-off'][page];},/Weak atlas gain at 14:30/);
  reject(v=>{
    const off=v['0000-off'][page];
    v['0000-on'][page]=off+(v['0000-on'][page]-off)*.4;
  },/Midnight lamp lift/);
  reject(v=>{
    const gain=v['0000-on'][page]-v['0000-off'][page];
    v['0000-off'][page]=v['1200-off'][page];
    v['0000-on'][page]=v['0000-off'][page]+gain;
  },/day and night contrast/);
});
test('a changing sky fails even if the whole pair moves together',()=>{
  reject(v=>{v['1945-on'][sky]+=3;},/Lamp changed the window at 19:45/);
  reject(v=>{for(const lamp of ['off','on'])v['0900-'+lamp][sky]+=3;},/Window differs from control at 09:00/);
});
test('a small window change must still be much smaller than the page response',()=>{
  reject(v=>{
    const off=v['0615-off'],on=v['0615-on'],gain=(on[page]-off[page])*.3;
    on[page]=off[page]+gain;
    on[sky]=off[sky]+gain/18;
  },/Lamp changed the window at 06:15/);
});
test('missing states, invalid readings and displaced patches fail',()=>{
  reject(v=>{delete v['0430-off'];},/Missing 0430-off/);
  reject(v=>{v['0730-on'][sky]=NaN;},/Invalid readings at 0730-on/);
  reject((v,copy)=>{copy.patches[page].x++;},/registration differs in patches/);
});
