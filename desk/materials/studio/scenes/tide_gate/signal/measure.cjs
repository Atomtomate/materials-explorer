'use strict';
// Run from Studio. Defaults to a read-only check on raw control/field frames.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const root = path.resolve(process.argv[2] || 'D:/Constellate-render-cache/TideGate/signal');
const source = name => path.join(root, name);
const local = name => path.join(__dirname, name);
const sha = filename => createHash('sha256').update(fs.readFileSync(filename)).digest('hex');
const Y = ([r,g,b]) => r*.2126 + g*.7152 + b*.0722;
const diff = (a,b) => a.map((v,i)=>v-b[i]);
const mean = xs => xs.reduce((sum,v)=>sum+v,0)/xs.length;
const round = (_,v) => typeof v === 'number' ? +v.toFixed(8) : v;

function frame(id) {
  const m = JSON.parse(fs.readFileSync(source(id+'.json')));
  assert.equal(id,m.case);
  for (const [file, hash] of Object.entries(m.files)) assert.equal(sha(source(file)),hash,file);
  const w = m.width;
  const exr = read(source(id+'.exr'),w,w);
  const rgb = ['R','G','B'].map(k => exr['Linear.'+k]);
  assert(rgb.every(p=>p.length===w*w));
  return {m,rgb,w};
}

function mask(w, {pixel:[x,y],radius:r}) {
  const ids = [];
  assert(Math.min(x,y,w-x,w-y)>r+1);
  for (let j=Math.floor(y-r);j<=Math.ceil(y+r);++j) {
    for (let i=Math.floor(x-r);i<=Math.ceil(x+r);++i) {
      if ((i+.5-x)**2+(j+.5-y)**2 <= r*r) ids.push(j*w+i);
    }
  }
  assert(ids.length>30);
  return ids;
}

function readSites({m,rgb,w}) {
  const out = {};
  for (const [key,mark] of Object.entries(m.params.sites)) {
    const ids = mask(w,mark);
    out[key] = rgb.map(p=>mean(ids.map(i=>p[i])));
    assert(out[key].every(Number.isFinite));
  }
  return out;
}

// Kuge et al., JCGT 11(1), eq. 1. Signed projected solid angle divided by pi.
// mm cancel. The planar uniformly luminous rear is only one part of the gem.
function geometric(x, z, h=116) {
  const v = Array.from({length:16},(_,i) => {
    const r = [135,40,100,40][i%4];
    return [r*Math.cos(i*Math.PI/8)-x,r*Math.sin(i*Math.PI/8)-z];
  });
  let sum = 0;
  for (let i=0;i<16;++i) {
    const [u,w] = v[i], [a,b] = v[(i+1)%16];
    const c=u*b-w*a, k=Math.hypot(c,h*(w-b),h*(a-u));
    sum += Math.atan2(k,u*a+w*b+h*h)*c/k;
  }
  return Math.abs(sum)/(2*Math.PI);
}

function pair(cold, hot) {
  for (const k of ['module','study','samples','width','seed','device','version']) {
    assert.deepEqual(cold.m[k],hot.m[k],k);
  }
  for (const k of ['sky','key','mood','lens','shift','sites','centre']) {
    assert.deepEqual(cold.m.params[k],hot.m.params[k],k);
  }
  assert(!cold.m.params.active && hot.m.params.active);
  const off = readSites(cold), on = readSites(hot), rows = {};
  for (const key of Object.keys(off)) {
    const d = diff(on[key],off[key]);
    const ids = mask(hot.w,hot.m.params.sites[key]);
    rows[key] = {pixels:ids.length,off:off[key],on:on[key],delta:d,deltaY:Y(d)};
    if (['sky','gap'].includes(key)) {
      assert(diff(on[key],hot.m.params.sky).every(x=>Math.abs(x)<.0001),'Sky shader mismatch');
    }
    if (['near','far'].includes(key)) {
      const increments = ids.map(i=>hot.rgb[2][i]-cold.rgb[2][i]).sort((a,b)=>a-b);
      rows[key].bluePixelP10P50P90 = [.1,.5,.9].map(q=>increments[Math.floor(q*increments.length)]);
      rows[key].bluePixelsIncreased = increments.filter(x=>x>0).length;
      const [x,,z] = hot.m.params.sites[key].mm;
      const F = geometric(x,z);
      rows[key].centreF = F;
      rows[key].idealRear = [.89*.045,.746*.476,.488].map(k=>k*10*F);
    }
  }
  assert(Math.abs(rows.sky.delta[2])<1e-5 && Math.abs(rows.gap.delta[2])<1e-5);
  assert(rows.near.delta[2]>rows.far.delta[2] && rows.far.delta[2]>.01);
  return {seed:cold.m.seed,rows,blueRatio:rows.near.delta[2]/rows.far.delta[2]};
}

function rearSweep() {
  // Independent midpoint integral of h^2/(pi r^4) over the fan triangles.
  function integrate(x,h) {
    const n=96;
    let total=0;
    for (let k=0;k<16;k++) {
      const start = k*Math.PI/8, end = (k+1)*Math.PI/8;
      const r=[135,40,100,40][k%4], s=[40,100,40,135][k%4];
      const area=r*s*Math.sin(Math.PI/8);
      for (let i=0;i<n;++i) {
        const u=(i+.5)/n;
        for (let j=0;j<n;++j) {
          const v=(j+.5)/n;
          const a=u*(1-v)*r, b=u*v*s;
          const dx=a*Math.cos(start)+b*Math.cos(end)-x;
          const z=a*Math.sin(start)+b*Math.sin(end);
          total+=area*u*h*h/(Math.PI*(dx*dx+z*z+h*h)**2);
        }
      }
    }
    return total/n/n;
  }
  const sweep = [];
  for (const h of [25,58,116,150,180]) {
    const point = {gapMm:h};
    for (const x of [-174,-224]) {
      const exact=geometric(x,0,h), check=integrate(x,h);
      assert(Math.abs(exact-check)<.00001);
      point[x===-174?'near':'far'] = {F:exact,integral:check,idealBlue:exact*.488*10};
    }
    sweep.push(point);
  }
  return sweep;
}

async function halos({m,w,rgb}) {
  const sky = m.params.sky;
  const bg = [];
  for (let i=0;i<w*w;i++) {
    if (rgb.every((p,k)=>Math.abs(p[i]-sky[k])<.0001)) bg.push(i);
  }
  assert(bg.length>w*w*.2);
  const code = async name => {
    const buf = await sharp(source(name+'.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
    assert.equal(buf.length,w*w*3);
    return i=>Y([buf[3*i],buf[3*i+1],buf[3*i+2]]);
  };
  const clean = await code('field');
  const results = [];
  for (const [name,gain] of [['field',0],['bloom-fine',.19],['bloom-wide',.94]]) {
    const bloom = await code(name);
    const brightened = bg.filter(i=>bloom(i)-clean(i)>=5).length;
    const marks = {};
    for (const key of ['near','far','gap']) {
      marks[key] = mean(mask(w,m.params.sites[key]).map(bloom));
    }
    results.push({name,gain,skyPixelsAboveFiveCodes:brightened,meanCodes:marks});
  }
  assert(results[2].skyPixelsAboveFiveCodes>results[1].skyPixelsAboveFiveCodes);
  return {input:m.files['field.exr'],threshold:1.65,size:.56,skyPixels:bg.length,results};
}

async function measure() {
  const cold = frame('control'), hot = frame('field');
  const m = hot.m;
  const run = {version:m.version, device:m.device, width:m.width, samples:m.samples,
    source:{module:m.module,study:m.study}, sites:m.params.sites,
    dawn:pair(cold,hot), rearSweep:rearSweep(), bloom:await halos(hot)};
  const frames = [cold,hot];
  if (fs.existsSync(source('control2.json')) && fs.existsSync(source('field2.json'))) {
    const c = frame('control2'), h = frame('field2');
    assert.notEqual(c.m.seed,m.seed);
    run.repeat = pair(c,h);
    frames.push(c,h);
  }
  const clock = {};
  for (const tag of ['day','night','profile','rest','pump','cut','five','minute']) {
    if (!fs.existsSync(source(tag+'.json'))) continue;
    const f = frame(tag);
    if (tag==='day') assert(!f.m.params.active);
    if (tag==='night') assert(f.m.params.active);
    if (f.m.params.response) clock[tag]=f.m.params.response;
    frames.push(f);
  }
  if (clock.pump) run.clock = clock;
  run.frames = {};
  for (const f of frames) {
    assert.deepEqual(f.m.device,m.device);
    assert.equal(f.w,m.width);
    assert.equal(f.m.module,m.module);
    assert.equal(f.m.study,m.study);
    const {state,mood,active,rearStrength,sky,key,lens,shift} = f.m.params;
    run.frames[f.m.case] = {state,mood,active,rearStrength,sky,key,lens,shift,
      seed:f.m.seed,samples:f.m.samples,raw:f.m.files[f.m.case+'.exr']};
  }
  const archive = process.argv.includes('--archive');
  if (archive) {
    assert.equal(m.module,sha(local('module.py')));
    assert.equal(m.study,sha(local('study.py')));
    fs.mkdirSync(local('plates'),{recursive:true});
    run.prints = {};
    for (const id of [...Object.keys(run.frames),'bloom-fine','bloom-wide']) {
      const file = 'plates/'+id+'.webp';
      await sharp(source(id+'.png')).removeAlpha().webp({lossless:true}).toFile(local(file));
      run.prints[file]=sha(local(file));
    }
  }
  if (fs.existsSync(source('array.json'))) {
    await require('./clock_measure.cjs')({source,local,sha,run,archive});
  }
  if (archive) fs.writeFileSync(local('measurements.json'),JSON.stringify(run,round,2)+'\n');
  console.log(JSON.stringify(run, round, 2));
}
module.exports = {frame,readSites,halos};
if (require.main===module) measure().catch(e=>{ console.error(e); process.exitCode=1; });
