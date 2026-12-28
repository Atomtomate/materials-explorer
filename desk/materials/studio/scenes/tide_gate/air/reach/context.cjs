'use strict';
// A separate reading of T0's supplied receipts. No images are copied.
// node scenes/tide_gate/air/reach/context.cjs D:/.../TideGate/joint [--save]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const lock=require('./lock.json');
const digest=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));

function inspect(joint) {
  const sources={'air/module.py':lock.t1,...lock.host};
  const out={context:{},chamber:{},revisedArc:{}};
  const wind=digest(path.join(__dirname,'../wind.py'));
  for(const name of ['model-3/day','model-3/dawn','model-3/night','model-5/dawn','model-5/night']) {
    const file=path.join(joint,name),r=read(file+'.json');
    const original=name.startsWith('model-3/');
    if(original)assert.deepEqual(r.source,sources);
    else {
      assert.equal(r.source['air/wind.py'],wind);
      assert.notEqual(r.source['port.py'],lock.host['port.py']);
    }
    const png=path.basename(file)+'.png';
    assert.equal(r.files[png],digest(file+'.png'));
    out.context[name]={receipt:digest(file+'.json'),print:r.files[png],size:r.size,seed:r.seed,
      samples:r.samples,device:r.device,azimuth:r.natural.azimuth,elevation:r.natural.elevation,
      t1:original?lock.t1:wind,port:r.source['port.py'],matchesFrozenHost:original};
  }
  const survey=path.join(joint,'hatch-3/survey.json'),s=read(survey);
  for(const [key,value] of Object.entries(sources))assert.equal(s.source[key],value);
  out.chamber={receipt:digest(survey),dawn:s.dawn.centre,prior:s.priorAngle.centre,
    sampleCount:s.dawn.samples,sunlit:s.dawn.sunlit,fullyOpen:s.dawn.full};
  const revised=path.join(joint,'model-5/sun.json'),r=read(revised);
  assert.equal(r.source['air/wind.py'],wind);
  assert.equal(r.source['port.py'],out.context['model-5/dawn'].port);
  out.revisedArc={receipt:digest(revised),sun:r.sun,spot:r.spots.Beam};
  return out;
}

if(require.main===module) {
  const v=inspect(process.argv[2]);
  if(process.argv.includes('--save'))
    fs.writeFileSync(path.join(__dirname,'context.json'),JSON.stringify(v,null,2)+'\n');
  console.log(Object.keys(v.context).join(', '),'verified');
  console.log('Hatch-3 chamber',v.chamber.dawn,'revised eye',v.revisedArc.sun.eye);
}
