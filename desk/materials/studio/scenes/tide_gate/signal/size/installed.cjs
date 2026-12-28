'use strict';
// A separate consistency check on three later full views. Model-4 is still the trial.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const {digest,json,mean}=require('../globe/frames.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const lock=require('./lock.json');
const scene=resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/joint/model-7c');
const output=process.argv.includes('--archive')?__dirname:resolve(process.argv[3]||
    'D:/Constellate-render-cache/TideGate/signal/globe-4');

// Closed normal-incidence power reflectance of a single *lossless* coating.
// Transmission at the reversed boundary is equal by reciprocity.
function window365(n,t,faces) {
  const sub=1.53627,bulk=.971**.64;
  const a=(1-n)/(1+n),b=(n-sub)/(n+sub);
  const c=Math.cos(4*Math.PI*n*t/365);
  const reflected=(a*a+b*b+2*a*b*c)/(1+a*a*b*b+2*a*b*c);
  const bare=((sub-1)/(sub+1))**2;
  const two=(1-reflected)*(1-(faces===2?reflected:bare));
  return {filmIndex:n,filmNm:t,faces,reflected,forward:two*bulk,
      conditional:[.9655,.9765].map(x=>two*x**.64)};
}

function run() {
  const {held,kite}=json(join(output,'readings.json'));
  const r={name:'model-7c',windows:{},frames:{}};
  for(const mood of ['dawn','day','night']) {
    const file=join(scene,mood+'.json'),rec=json(file);
    const {parts,source}=rec;
    assert.equal(rec.fit.glass,'clear');
    assert.equal(rec.fit.signal,'kite');
    assert.equal(source['signal/kite.py'],digest(join(__dirname,'../kite.py')));
    for(const k of ['glass/module.py','glass/shoulder.py','glass/window.py','inventory/armillary.py',
                    'signal/module.py','signal/prism.py']) assert.equal(source[k],lock['scenes/tide_gate/'+k]);
    for(const k of ['glass/option.py','retainers.py','fitting.py'])
      assert.equal(source[k],digest(join(scene,'code/scenes/tide_gate',k)));
    for(const k of ['camera','exposure','device','version','samples','volumeBounces','clampIndirect'])
      assert.deepEqual(rec[k],held[k],k);
    assert.deepEqual(rec.size,held.sensor.parent);
    assert.equal(rec.seed,1827);
    assert.deepEqual(parts.signal.radianceScale,kite.report.radianceScale);
    assert(!parts.signal.tableHalves);
    const g=parts.glass;
    assert.equal(g.startPolarDeg,55);
    assert.equal(g.innerCapDeg,50);
    assert.equal(g.coatedCapDeg,50);
    assert.equal(g.film_ior,1.23);
    assert(Math.abs(g.film_nm-550/(4*g.film_ior))<1e-8);
    assert.equal(parts.sockets.wireTipMM,373);
    assert.equal(parts.sockets.openings,0);
    assert(Object.values(parts.sockets.checks.intersections).every(n=>n===0));
    for(const row of parts.sockets.checks.centralAxisMM)
      assert.deepEqual(row,[373.05,382,398,399.96,400]);
    const key=mood+'-Star.exr';
    assert.equal(parts.signal.active,mood!=='day');
    assert.equal(parts.signal.rearStrength,mood==='day'?0:10);
    if(mood==='day') {
      assert(!Object.values(rec.lights).some(Boolean));
      r.zero={};
      for (const name of rec.lightgroups.slice(1)) {
        const file='day-'+name+'.exr';
        assert.equal(digest(join(scene,file)),rec.files[file],file);
        const view=read(join(scene,file),...rec.size);
        for(const c of ['R','G','B']) assert(view['Linear.'+c].every(x=>x===0));
        r.zero[name]=rec.files[file];
      }
    }
    assert.equal(digest(join(scene,key)),rec.files[key]);
    assert.equal(digest(join(scene,mood+'.png')),rec.files[mood+'.png']);
    const image=read(join(scene,key),...rec.size);
    const blue={};
    for(const [k,t] of Object.entries(kite.view.marks))
      blue[k]=mean(t.ids.map(([i,j])=>image['Linear.B'][j*1024+i]));
    r.frames[mood]={receipt:digest(file),star:rec.files[key],preview:rec.files[mood+'.png'],
       fit:rec.fit,blue,source:{retainers:source['retainers.py'],option:source['glass/option.py'],
       kite:source['signal/kite.py'],expose:source['expose.py']}};
    r.sockets=parts.sockets;
    r.windows.model7c=window365(g.film_ior,g.film_nm,2);
  }
  r.windows.model4=window365(1.38,550/(4*1.38),1);
  assert(Math.abs(r.windows.model4.forward-.9105453221)<1e-9);
  console.log('Later fitting, no camera or lamp intervention',r.windows,
    r.frames.dawn.blue,r.frames.night.blue);
  fs.writeFileSync(join(output,'installed.json'),JSON.stringify(r,null,2)+'\n');
}
if(require.main===module) run();
module.exports={window365};
