'use strict';
// node scenes/edition/qa/lights.cjs checks the delivered images without Blender.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const bake=require('../bake.cjs');
const M=require('../../model.js');

// Only parse the payload after bake has recomputed it from the encoded WebPs.
function readSamples(dir){
  const script=fs.readFileSync(path.join(dir,'samples.js'),'utf8');
  const match=script.match(/\}\)\((\{[\s\S]*\})\);\s*$/);
  assert(match,'Missing sample payload in '+dir);
  return JSON.parse(match[1]);
}
function pairs({patches,values}){
  const names=patches.map(p=>p.name);
  const window=names.indexOf('Window'),atlas=names.indexOf('Atlas');
  assert(window>=0&&atlas>=0,'Missing control patch');
  function read(time,lamp){
    const {frame}=M.resolve(M.create(time,lamp));
    const row=values[frame];
    assert(Array.isArray(row),'Missing '+frame);
    assert(row.length===names.length&&row.every(v=>Number.isFinite(v)&&v>=0&&v<=100),'Invalid readings at '+frame);
    return {sky:row[window],page:row[atlas]};
  }
  const clock=M.entries.map(({time})=>{
    const off=read(time,'off'),on=read(time,'on');
    return {time,off,on,gain:on.page-off.page,drift:Math.abs(on.sky-off.sky)};
  });
  assert.equal(Object.keys(values).length,clock.length*2,'Unexpected frame keys');
  return clock;
}
function evaluate(original,revised){
  for(const key of ['width','height','patches'])
    assert.deepEqual(revised[key],original[key],'Sample registration differs in '+key);
  const base=pairs(original),clock=pairs(revised);
  const sky=base.flatMap(r=>[r.off.sky,r.on.sky]);
  const span=Math.max(...sky)-Math.min(...sky);
  assert(span>0,'Missing daylight range in the control window');
  for(const [i,row] of clock.entries()){
    const ref=base[i],time=row.time;
    // Allow the revised paper to change reflectance. Even the weakest response
    // should retain a quarter of the original lift at the same time of day.
    assert(row.gain>=ref.gain/4&&row.gain>0,'Weak atlas gain at '+time);
    // Compare the sky both within a pair and to the registered control. A
    // common shift of both exposures cannot disappear in the subtraction.
    assert(row.drift<span/100&&row.drift<row.gain/20,'Lamp changed the window at '+time);
    for(const power of ['off','on'])
      assert(Math.abs(row[power].sky-ref[power].sky)<span/50,'Window differs from control at '+time+' '+power);
  }
  const at=t=>clock.find(r=>r.time===t);
  const midnight=at('00:00'),dawn=at('06:15'),day=at('12:00');
  const referenceNight=base.find(r=>r.time===midnight.time);
  assert(midnight.gain>=referenceNight.gain/2&&midnight.gain>Math.max(dawn.gain,day.gain),
    'Midnight lamp lift should be substantial and stronger than in daylight');
  assert(midnight.off.page<Math.min(dawn.off.page,day.off.page),'Unlit atlas lost its day and night contrast');
  for(const power of ['off','on']){
    const windowAt=t=>at(t)[power].sky;
    assert(windowAt('00:00')<windowAt('05:45')&&windowAt('05:45')<windowAt('06:15')&&
      windowAt('06:15')>windowAt('12:00')&&windowAt('12:00')>windowAt('19:15')&&windowAt('19:15')>windowAt('22:30'),
      'Unexpected dawn, noon or night window with lamp '+power);
  }
  return {clock,examples:[midnight,dawn,day]};
}
function report({clock,examples}){
  const minimum=Math.min(...clock.map(r=>r.gain)),maximum=Math.max(...clock.map(r=>r.drift));
  console.log(clock.length+' lamp pairs passed. Minimum atlas gain '+minimum.toFixed(3)+
    ', largest window change '+maximum.toFixed(3)+' on the 0–100 display luminance scale.');
  console.table(examples.map(({time,off,on,gain,drift})=>({
    time,'Atlas off':off.page,'Atlas on':on.page,'Atlas gain':+gain.toFixed(4),'Window |Δ|':+drift.toFixed(4)
  })));
}
async function run(){
  await bake.check();
  report(evaluate(readSamples(path.resolve(__dirname,'../../frames')),readSamples(path.resolve(__dirname,'../frames'))));
}
if(require.main===module)run().catch(e=>{console.error(e.message);process.exitCode=1;});
module.exports={readSamples,evaluate,report};
