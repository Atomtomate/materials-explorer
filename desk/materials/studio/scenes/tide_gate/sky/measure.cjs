'use strict';
// node scenes/tide_gate/sky/measure.cjs <sky series> <water-level series> <context>
// Read unfiltered Combined from the Studio bench's 32-bit EXRs. Only the
// display plates go through the CPU denoiser, AgX and lossless WebP encoding.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const source = Object.fromEntries(['module.py','study.py'].map(k => [k,hash(path.join(__dirname,k))]));
const Y = ([r,g,b]) => .2126*r + .7152*g + .0722*b;
const bank = ['single','open','closed','unshadowed','clear'];
const meters = ['meter-open','meter-closed'];

// Normalised bounds in the upper half of the 16:9 gate, from top left.
const windows = {
  planet: [.29,.12,.43,.54],
  core: [.78,.465,.81,.575],
  lip: [.857,.714,.891,.766],
  opening: [.904,.51,.924,.56]
};
// A fixed 4 × 4 m patch per reading. Plan view, +Y at the top.
const witnesses = {
  glint: [4.8097388022,6.9145181471],
  firstBuoy: [7.4,12.4],
  west: [-40,20],
  east: [47,28]
};

function frame(dir, tag) {
  const file = suffix => path.join(dir,tag+suffix);
  const rec = JSON.parse(fs.readFileSync(file('.json'),'utf8'));
  assert.equal(tag,rec.tag);
  assert.deepEqual(rec.source,source,'Render from the same source revision');
  assert.equal(rec.biased,false);
  for (const ext of ['.exr','.png']) assert.equal(hash(file(ext)),rec.files[tag+ext]);
  const [w,h] = rec.size;
  const exr = read(file('.exr'),w,h);
  const planes = ['R','G','B'].map(channel => exr['Linear.'+channel]);
  const meter = tag.startsWith('meter-');
  const c = rec.component;
  assert.equal(Boolean(c.closure), tag==='closed' || tag==='meter-closed');
  assert.equal(c.volumes,tag==='clear' ? 0 : 23);
  assert.equal(c.emitters,0);
  assert.deepEqual(rec.component.world,meter ? [0,0,0] : [.17,.3,.56]);
  assert.equal(rec.component.sunShadows,tag!=='unshadowed');
  assert.equal(rec.volumeBounces,['open','closed','clear'].includes(tag) ? 4 : 0);

  function measure(bounds) {
    const [x0,y0,x1,y1] = bounds.map((t,i) => Math.round(t*(i%2 ? h : w)));
    assert(x0>=0 && y0>=0 && x1<=w && y1<=h && x1>x0 && y1>y0);
    const rgb = planes.map(plane => {
      let sum = 0;
      for (let y=y0; y<y1; ++y) {
        for (let x=x0; x<x1; ++x) sum += plane[y*w+x];
      }
      return sum/((x1-x0)*(y1-y0));
    });
    assert(rgb.every(Number.isFinite));
    return {box:[x0,y0,x1,y1],rgb,Y:Y(rgb)};
  }

  const readings = {};
  if (meter) {
    assert.equal(w,4*h);
    for (const [name,[x,y]] of Object.entries(witnesses)) {
      readings[name] = measure([.5+(x-2)/192,.5+(18-y)/48,.5+(x+2)/192,.5+(22-y)/48]);
    }
  } else {
    assert.equal(h*32,w*9);
    for (const [name,bounds] of Object.entries(windows)) readings[name] = measure(bounds);
    rec.component.world.forEach((v,i)=>assert(Math.abs(readings.planet.rgb[i]-v) < 1e-4));
  }
  return {rec,readings,png:file('.png')};
}

function matched(frames) {
  const {rec:first} = frames[0];
  for (const {rec} of frames) {
    for (const key of ['device','version','size','samples','seed','source']) {
      assert.deepEqual(rec[key],first[key],key);
    }
    const c = rec.component;
    if (c.state==='field') {
      for (const key of ['volumes','g','phase','peakPerMetre']) assert.equal(c[key],first.component[key]);
    }
  }
}

async function main() {
  const [skyDir, meterDir, contextDir] = process.argv.slice(2);
  if (!skyDir) throw Error('Pass the sky series directory and optionally the meter series');
  const get = (dir,tags) => tags.filter(t=>fs.existsSync(path.join(dir,t+'.json'))).map(t=>frame(dir,t));
  const sky = get(skyDir,bank);
  const plane = meterDir ? get(meterDir,meters) : [];
  const all = [...sky,...plane];
  const frames = {};
  for (const {rec,readings} of all) {
    const {tag,component,volumeBounces,startDelay,renderSeconds,files} = rec;
    const volumes = component.volumes + Number(Boolean(component.closure));
    frames[tag] = {component,volumes,volumeBounces,startDelay,renderSeconds,files,readings};
    console.log(tag, renderSeconds+'s', Object.entries(readings)
      .map(([k,v])=>k+' '+v.Y.toFixed(5)).join('  '));
  }
  if (sky.length < bank.length || plane.length < meters.length) {
    console.log('Inspection only. Complete both sets before publishing measurements.');
    return;
  }
  matched(sky);
  matched(plane);
  const {device,version,seed,samples,size} = sky[0].rec;
  assert.deepEqual(plane[0].rec.device,device);
  assert.deepEqual(frames.closed.component.closure,frames['meter-closed'].component.closure);
  assert.deepEqual(frames.open.component,frames.single.component);
  const l = (tag,area) => frames[tag].readings[area].Y;
  assert(l('open','core')>l('single','core'));
  assert(l('unshadowed','core')>l('open','core'));
  assert(l('open','lip')>l('open','core'));
  assert(Math.abs(l('open','opening')-l('clear','opening')) < 1e-4);
  assert(l('closed','opening')>l('open','opening'));
  assert(l('meter-open','glint')>l('meter-closed','glint'));
  const clearReferenceY = 4.8*Math.sin(8.2*Math.PI/180)*Y([1,.68,.385])/Math.PI;
  assert(Math.abs(l('meter-open','glint')/clearReferenceY-1)<.05);
  const prints = {};
  fs.mkdirSync(path.join(__dirname,'plates'),{recursive:true});
  let context;
  if (contextDir) {
    const meta = path.join(contextDir,'context.json');
    context = JSON.parse(fs.readFileSync(meta,'utf8'));
    assert.deepEqual(context.size,size);
    assert.equal(context.source['module.py'],source['module.py']);
    assert.equal(context.source['context.py'],hash(path.join(__dirname,'context.py')));
    for (const [file, digest] of Object.entries(context.files)) {
      assert.equal(hash(path.join(contextDir,file)),digest);
    }
    all.push({rec:{tag:'context',size},png:path.join(contextDir,'context.png')});
  }
  for (const {rec,png} of all) {
    const file = 'plates/'+rec.tag+'.webp';
    const dest = path.join(__dirname,file);
    const result = await sharp(png).webp({lossless:true}).toFile(dest);
    assert.deepEqual([result.width,result.height],rec.size);
    prints[file] = hash(dest);
  }
  const ledger = {
    device,version,source,seed,samples,size,volumeBiased:false,
    crop:'Upper half of the common 16:9 gate. Bounds are pixels from top left, end excluded.',
    meter:{size:plane[0].rec.size,samples:plane[0].rec.samples,seed:plane[0].rec.seed,clearReferenceY,
           extentXY:[[-96,96],[-4,44]],targetXY:witnesses,patchWidthMetres:4},
    timing:'Seconds from render_pre after queue acquisition to render_post. startDelay is separate.',
    measure:'Raw Combined RGB before denoising and display, Y = 0.2126 R + 0.7152 G + 0.0722 B.',
    frames,prints,context
  };
  fs.writeFileSync(path.join(__dirname,'measurements.json'),JSON.stringify(ledger,null,2)+'\n');
}

main().catch(e=>{console.error(e);process.exitCode=1;});
