'use strict';
// Meter ungraded Combined samples. The illuminated/card masks below depend only
// on geometry. OIDN and the WebP encoder are for the prints, never the meter.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const folder = process.argv[2];
const digest = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const cases = ['control','cut','film','field','angle-bare','angle-field','edge-dry','edge-wet'];
const mean = a => a.reduce((x,y)=>x+y,0)/a.length;

function load(id) {
  const receipt = JSON.parse(fs.readFileSync(path.join(folder,id+'.json'),'utf8'));
  const {width:w, hashes} = receipt;
  assert.equal(receipt.case, id);
  for (const ext of ['png','exr']) {
    const name = id+'.'+ext;
    assert.equal(hashes[name], digest(path.join(folder,name)));
  }
  const exr = read(path.join(folder,id+'.exr'),w,w);
  const [r,g,b] = ['R','G','B'].map(c=>exr['Linear.'+c]);
  const Y = Float64Array.from(r,(red,i)=>.2126*red+.7152*g[i]+.0722*b[i]);
  assert(Y.every(Number.isFinite));
  return {meta:receipt,Y};
}

// Smooth reference sphere in signal coordinates. Use the same masks for
// all treatments at a view, even when the calibration strip is absent.
function mask(meta) {
  const {width:w,camera:{shift,angle,sensor}} = meta;
  const spin = angle*Math.PI/180;
  const alpha = spin-Math.atan2(.98,3.15);
  const pitch = Math.atan(.012);
  const distance = Math.hypot(.98,3.15);
  const ox = distance*Math.sin(spin), oy = -distance*Math.cos(spin), oz = -.385;
  const tip = .135, X = tip-.046*Math.cos(Math.PI/8), Z = .046*Math.sin(Math.PI/8);
  const all = [[],[]], strip = [[],[]], rim = [];
  for (let j=0; j<w; j++) for (let i=0; i<w; i++) {
    const pixel = j*w+i;
    const u = ((i+.5)/w-.5+shift[0])*sensor/32;
    const v = (.5-(j+.5)/w+shift[1])*sensor/32;
    const h = Math.cos(pitch)-v*Math.sin(pitch);
    const len = Math.hypot(1,u,v);
    const dx = (u*Math.cos(alpha)-h*Math.sin(alpha))/len;
    const dy = (u*Math.sin(alpha)+h*Math.cos(alpha))/len;
    const dz = (Math.sin(pitch)+v*Math.cos(pitch))/len;
    const t = -(ox*dx+oy*dy+oz*dz);
    const b2 = ox*ox+oy*oy+oz*oz-t*t;
    if (b2 > .31**2 && b2 < .38**2) rim.push(pixel);
    // Plane of the bare target. Discard a 4 mm guard band on edges, the
    // resolution bars and the separate dial to tolerate refraction and AA.
    const x = ox-oy*dx/dy, z = oz-oy*dz/dy;
    const r = Math.hypot(x,z);
    if (r>.135 || (Math.abs(x)<.027 && Math.abs(z)<.022)) continue;
    const theta = Math.atan2(z,x);
    const a = Math.abs(theta-Math.round(theta*4/Math.PI)*Math.PI/4);
    const d = (Z*(r*Math.cos(a)-tip)+X*r*Math.sin(a))/Math.hypot(X,Z);
    if (Math.abs(d)<.004) continue;
    const k = d<0 ? 1 : 0;
    all[k].push(pixel);
    // Trace only the hypothetical first specular bounce to define the
    // glare mask. A fixed inset avoids selecting bright pixels by eye.
    const s = t-Math.sqrt(.398**2-b2);
    const px = ox+s*dx, py = oy+s*dy, pz = oz+s*dz;
    const f = 2*(dx*px+dy*py+dz*pz)/.398**2;
    const l = (-3.9-py)/(dy-f*py);
    const wx = px+l*(dx-f*px), wz = pz+l*(dz-f*pz);
    if (l>0 && wx>.60 && wx<1.20 && wz>-.75 && wz<1.35) strip[k].push(pixel);
  }
  return {all,strip,rim};
}

function contrast(Y, sets) {
  assert(sets.every(roi=>roi.length>25));
  const [dark,ice] = sets.map(roi=>mean(roi.map(i=>Y[i])));
  return {dark,ice,contrast:(ice-dark)/(ice+dark),pixels:sets.map(roi=>roi.length)};
}

function delta(a,b,indices) {
  const diffs = indices.map(i=>Math.abs(a[i]-b[i])).sort((x,y)=>x-y);
  return {pixels:indices.length,mae:mean(diffs),median:diffs[Math.floor(.50*diffs.length)],
          p95:diffs[Math.floor(.95*diffs.length)],above01:diffs.filter(d=>d>.1).length/diffs.length};
}

function beads(dry,wet) {
  const {meta:{width:w,camera},Y:a} = dry;
  const b = wet.Y;
  const footprint = [], background = [];
  // Discs are centred halfway up each bead. A neighbouring annulus samples
  // the change outside the beads in the same noisy pair.
  for (let y=0;y<w;y++) for (let x=0;x<w;x++) {
    const d = Math.min(...camera.beads.map(([u,v])=>Math.hypot((x+.5)/w-u,(y+.5)/w-v)));
    if (d<.031) footprint.push(y*w+x);
    if (d>.048 && d<.069) background.push(y*w+x);
  }
  return {beads:delta(a,b,footprint),surround:delta(a,b,background)};
}

async function main() {
  const inspect = process.argv.slice(3);
  const ids = inspect.length ? inspect : cases;
  const frames = Object.fromEntries(ids.map(id=>[id,load(id)]));
  const {width,device,seed,samples,version,hashes} = frames[ids[0]].meta;
  const source = {'module.py':hashes['module.py'],'study.py':hashes['study.py']};
  const ledger = {width,device,seed,samples,version,source,webp:{},readings:{}};
  const views = {};
  for (const [id,{Y,meta}] of Object.entries(frames)) {
    assert.deepEqual([meta.width,meta.device,meta.seed,meta.samples,meta.version],
                     [width,device,seed,samples,version]);
    for (const [key,hash] of Object.entries(source)) {
      assert.equal(meta.hashes[key],hash);
      if (!inspect.length) assert.equal(digest(path.join(__dirname,key)),hash);
    }
    const view = id.split('-').length===1 ? 'front' : id.split('-')[0];
    if (views[view]) assert.deepEqual(meta.camera,views[view].camera);
    else views[view] = {camera:meta.camera,probe:view==='edge'?null:mask(meta)};
    const m = views[view].probe;
    if (m) ledger.readings[id] = {target:contrast(Y,m.all),glare:contrast(Y,m.strip)};
  }
  if (frames['edge-dry'] && frames['edge-wet'])
    ledger.edge = beads(frames['edge-dry'],frames['edge-wet']);
  if (frames.cut && frames.control) {
    ledger.cuts = delta(frames.control.Y,frames.cut.Y,views.front.probe.rim);
    ledger.centreCuts = delta(frames.control.Y,frames.cut.Y,views.front.probe.all.flat());
  }
  if (frames.field && frames.film)
    ledger.centreDew = delta(frames.field.Y,frames.film.Y,views.front.probe.all.flat());
  if (inspect.length) {
    console.log(JSON.stringify(ledger,null,2));
    return;
  }
  // Verify a one-variable change in each pair, in addition to the camera,
  // source, renderer and sampling locks above.
  function pair(a,b,...varied) {
    const trim = shell=>Object.fromEntries(Object.entries(shell)
      .filter(([k])=>k!=='state' && !varied.includes(k)));
    const x = frames[a].meta.shell, y = frames[b].meta.shell;
    assert.deepEqual(trim(x),trim(y));
    for (const k of varied) assert.notEqual(x[k],y[k]);
  }
  pair('control','cut','cuts');
  pair('cut','film','film_nm');
  pair('film','field','drops');
  pair('angle-bare','angle-field','film_nm');
  pair('edge-dry','edge-wet','drops');
  for (const [id,{meta}] of Object.entries(frames)) {
    assert.equal(meta.shell.emitters,0);
    assert.equal(meta.shell.mood,'dawn');
    assert.equal(meta.camera.angle,id.startsWith('angle')?35:0);
  }
  ledger.projections = Object.fromEntries(Object.entries(views)
    .map(([k,v])=>[k,v.camera]));
  const plates = path.join(__dirname,'plates');
  fs.mkdirSync(plates,{recursive:true});
  for (const id of cases) {
    const dst = path.join(plates,id+'.webp');
    await sharp(path.join(folder,id+'.png')).webp({quality:95,effort:5}).toFile(dst);
    ledger.webp[id] = digest(dst);
  }
  const json = JSON.stringify(ledger,(_,v)=>typeof v==='number'?+v.toFixed(7):v,2)+'\n';
  fs.writeFileSync(path.join(__dirname,'measurements.json'),json);
  console.log(json);
}

main().catch(e=>{ console.error(e); process.exitCode=1; });
