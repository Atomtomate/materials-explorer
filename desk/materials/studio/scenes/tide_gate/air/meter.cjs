'use strict';
// Integer pixel windows on the untouched scene-linear Combined pass.
// Print files only go through colour management, denoising and encoding.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const Y = ([r,g,b]) => .2126*r + .7152*g + .0722*b;
const mean = a => a.reduce((x,y) => x+y, 0) / a.length;
const median = a => {
  a = a.slice().sort((x,y)=>x-y);
  return (a[Math.floor((a.length-1)/2)]+a[Math.floor(a.length/2)])/2;
};
const contrast = (light,dark) => (light-dark)/(light+dark);
const tags = ['clear','control','angle','height','field'];
const night = ['unlit','beam'];

// Full sensor width 2048. The strip starts at (512,360).
function project(x,y,z) {
  const d = y+3.4, h = z-1.64, k = Math.hypot(1,.012);
  const f = (2048*32/36)/(d+.012*h);
  return [512+f*k*x,216+f*(.012*d-h)];
}
function regions() {
  const map = {
    sky:[38,12,16,6],
    hull:[...project(1.8,14.5,.65),28,5],
    port:[...project(-.55,14.5,.65),16,5],
    starboard:[...project(4.15,14.5,.65),16,5],
    wing:[...project(1.03,14.45,1.67),16,6],
    lee:[...project(-.03,14.45,1.67),16,6],
    spring:[...project(-3.9,19,1.2),45,28],
    ribbon:[1116,261,40,16],
    gateShade:[1303,270,18,19],
    beam:[1176,168,22,6],
    adjacent:[1176,130,22,6]
  };
  for (const [id,x,y] of [['first',7.4,12.4],['second',14.5,32.4],['third',22.3,56.6]]) {
    for (const [name,r,z] of [['Blue',.38,.225],['Ivory',.377,.446],['Lamp',.147,1.175]]) {
      const t = 1-r/Math.hypot(x,y+3.4);
      const px = (2048*32/36)/((y+3.4)*t);
      map[id+name] = [...project(x*t,(y+3.4)*t-3.4,z),.49*r*px,
      (name === 'Lamp' ? .102 : .045)*px];
    }
  }
  return map;
}

function meter(dir,id) {
  const meta = JSON.parse(fs.readFileSync(path.join(dir,id+'.json')));
  const [w,h] = meta.size;
  assert.equal(meta.case,id);
  for (const [file,signature] of Object.entries(meta.files))
    assert.equal(hash(path.join(dir,file)), signature);
  const pixels = read(path.join(dir,id+'.exr'),w,h);
  const rgb = ['R','G','B'].map(channel => pixels['Linear.'+channel]);
  const scale = w/1536;
  function window([cx,cy,dx,dy]) {
    const values = [[],[],[]];
    const x0 = Math.ceil((cx-dx)*scale-.5), x1 = Math.ceil((cx+dx)*scale-.5);
    const y0 = Math.ceil((cy-dy)*scale-.5), y1 = Math.ceil((cy+dy)*scale-.5);
    assert(x0>=0 && y0>=0 && x1<=w && y1<=h && x1>x0 && y1>y0);
    // Equal-area grid to the nearest pixel. The smallest buoy patches
    // have fewer than three rows. Keep every sample in the raw mean.
    const nx=Math.min(3,x1-x0), ny=Math.min(3,y1-y0);
    const blocks = Array.from({length:nx*ny},()=>[]);
    for(let y=y0; y<y1; y++) for(let x=x0; x<x1; x++) {
      const sample = rgb.map(plane=>plane[y*w+x]);
      sample.forEach((v,i)=>values[i].push(v));
      const col = Math.floor(nx*(x-x0)/(x1-x0)), row = Math.floor(ny*(y-y0)/(y1-y0));
      blocks[row*nx+col].push(Y(sample));
    }
    const average = values.map(mean);
    assert(average.every(Number.isFinite));
    const local=blocks.map(mean);
    return {box:[x0,y0,x1,y1], pixels:values[0].length, rgb:average, meanY:Y(average),
            grid:[nx,ny], medianY:median(local), minY:Math.min(...local), maxY:Math.max(...local)};
  }
  const probes = Object.fromEntries(Object.entries(regions()).map(([k,roi]) => [k,window(roi)]));
  // Follow-up to the hull reading. Include all seven windows and all six
  // slanted dividers at the same height, clear of their gold trim.
  function row(n, x, y, halfWidth) {
    const z=1.062, ppm=(2048*32/36)/(y+3.4+.012*(z-1.64));
    return Array.from({length:n},(_,i) => {
      const xy=project(x+(i-3)*.245,y,z);
      return window([...xy,Math.max(.51/scale,ppm*halfWidth),ppm*.032]);
    });
  }
  const cabin = {glass:row(7,1.8,14.192,.05), bars:row(6,1.916,14.209,.008)};
  function summarize(metric) {
    const l = key => probes[key][metric];
    const background = mean([l('port'),l('starboard')]);
    const glass = mean(cabin.glass.map(w=>w[metric])), bars = mean(cabin.bars.map(w=>w[metric]));
    return {
      hullY:l('hull'), flanksY:background, hullWeber:1-l('hull')/background,
      glassY:glass, barsY:bars, cabinContrast:contrast(glass,bars),
      wingY:l('wing'), leeY:l('lee'), wingWeber:1-l('wing')/l('lee'),
      ribbonY:l('ribbon'), shadeY:l('gateShade'), springY:l('spring'),
      stripes:['first','second','third'].map(k => contrast(l(k+'Ivory'),l(k+'Blue'))),
      lamps:['first','second','third'].map(k => l(k+'Lamp')),
      beamY:l('beam'), adjacentY:l('adjacent')
    };
  }
  return {meta,probes,cabin,summary:summarize('medianY'),raw:summarize('meanY')};
}

async function main() {
  const [dir,...wanted] = process.argv.slice(2);
  assert(dir,'Usage: node meter.cjs SOURCE [--save] [CASE ...]');
  const save = wanted[0] === '--save';
  if (save) wanted.shift();
  const cases = wanted.length ? wanted : [...tags,...night];
  const frames = {};
  let ref;
  for (const id of cases) {
    const rec = meter(dir,id);
    frames[id] = rec;
    const {meta,summary} = rec;
    ref ??= meta;
    if (save || meta.lights.sky) {
      const expected = night.includes(id) ? [.014,.029,.081] : [.17,.30,.56];
      rec.probes.sky.rgb.forEach((v,i)=>assert(Math.abs(v-expected[i])<.0005,
                                    'Unexpected fill in '+id));
    }
    for (const k of ['version','source','seed','device','size','samples','exposure','volumeBounces','volumeBiased'])
      assert.deepEqual(meta[k],ref[k]);
    for (const [label,record] of [['blocks',summary],['mean',rec.raw]]) {
      console.log(id,label,JSON.stringify(record,(_k,v) => typeof v==='number' ? +v.toFixed(5) : v));
    }
  }
  if (!save) return;
  assert(frames.control && frames.field, 'Save both primary conditions together');
  for (const [file,signature] of Object.entries(ref.source))
    assert.equal(hash(path.join(__dirname,file)),signature,'Scene source has changed');
  const plates = path.join(__dirname,'plates');
  fs.mkdirSync(plates,{recursive:true});
  for (const [id,rec] of Object.entries(frames)) {
    const out = path.join(plates,id+'.webp');
    const info = await sharp(path.join(dir,id+'.png')).webp({quality:95,effort:5}).toFile(out);
    assert.deepEqual([info.width,info.height],ref.size);
    rec.plateHash = hash(out);
  }
  fs.writeFileSync(path.join(__dirname,'measurements.json'),JSON.stringify(frames,(_k,v) =>
    typeof v==='number' ? +v.toFixed(8) : v,2)+'\n');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
