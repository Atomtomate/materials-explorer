'use strict';
// Inspector for 32-bit scene-linear Combined and reflection passes. It neither
// starts Blender nor changes any evidence. Outputs are full-frame pixel bounds.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const hash = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const json = file => JSON.parse(fs.readFileSync(file,'utf8'));
const source = name => path.join(__dirname,['module.py','cumulus.py','spire.py','tight.py'].includes(name) ? '..' : '.',name);
const luminance = ([r,g,b])=>.2126*r+.7152*g+.0722*b;
const mean = xs=>xs.reduce((a,b)=>a+b,0)/xs.length;
const windows = {
  // 1024 × 576 frozen inlet, top-left origin, half-open pixels.
  baseCore: [799,134,829,166],
  highCore: [864,54,888,82],
  lowerCore: [838,77,854,91],
  rim: [895,33,915,40],
  underside: [861,106,883,114],
  aperture: [883,152,894,163],
  gap: [861,139,877,156],
  upperBlue: [787,27,804,53],
  brass: [751,153,775,170],
  clearRing: [699,26,741,59],
  tree: [500,74,540,95],
  west: [120,86,152,115],
  westernWisp: [281,41,307,58],
  // The coincident entrance to boxes 29/30 projects near x = 886.
  controlSky: [857,12,873,17],
  beforeFace: [878,25,885,34],
  acrossFace: [888,25,898,34],
  seam: [890,38,907,41],
  belowSeam: [890,42,907,46],
  capCore: [882,49,896,58],
  armTip: [778,76,790,91],
  finial: [912,87,927,113],
  row39: [872,39,918,40],
  // Ripple windows sit between the rod, nearest lantern and foamy steps.
  channel: [797,389,874,437],
  glint: [879,431,901,451],
  streak: [862,355,891,389],
  band: [792,366,898,459],
  // 384 × 192 overhead meter, each patch 0.5 m square.
  slot: [177,159,183,165],
  shoulder: [153,153,159,159],
  shadow: [117,153,123,159],
  inner: [69,153,75,159],
  dense: [33,93,39,99],
  water: [241,67,247,73]
};
const tests = {
  depth: ['baseCore','highCore','lowerCore','rim','underside','aperture','gap','upperBlue'],
  harbour: ['baseCore','highCore','lowerCore','rim','underside','aperture','gap','upperBlue','brass','clearRing','tree'],
  ripple: ['channel','glint','streak','band'],
  west: ['west','westernWisp'],
  chord: ['controlSky','beforeFace','acrossFace','seam','belowSeam','capCore'],
  meter: ['slot','shoulder','shadow','inner','dense','water']
};
tests.sketch=tests.harbour;
tests.watch=[...tests.chord,'armTip','finial','row39','highCore','lowerCore','rim','underside'];
tests.harbour.push(...tests.chord,'armTip','finial','row39');

function frame(dir,tag) {
  const file = s=>path.join(dir,tag+s);
  const rec = json(file('.json'));
  assert.equal(tag,rec.tag);
  for (const [k,v] of Object.entries(rec.files)) assert.equal(hash(path.join(dir,k)),v,k);
  const [left,top,right,bottom]=rec.crop;
  const w=right-left, h=bottom-top;
  function rgb(suffix) {
    const raw = read(file(suffix+'.exr'),w,h);
    const p = ['R','G','B'].map(channel=>raw['Linear.'+channel]);
    assert(p.every(v=>v.length===w*h));
    return p;
  }
  const combined = rgb('');
  const passes = {combined};
  if(rec.panel==='ripple') {
    // Restore the colour weight to Cycles' glossy lighting components.
    const color=rgb('-Color'), direct=rgb('-Direct'), indirect=rgb('-Indirect');
    passes.glossy = color.map((plane,k)=>plane.map((v,i)=>v*(direct[k][i]+indirect[k][i])));
  }
  function region(planes,[x0,y0,x1,y1]){
    assert(x0>=left && x1<=right && y0>=top && y1<=bottom);
    const count=(x1-x0)*(y1-y0);
    const rgb=planes.map(plane=>{
      let sum=0;
      for(let y=y0; y<y1;++y) for(let x=x0; x<x1; ++x) sum+=plane[(y-top)*w+x-left];
      return sum/count;
    });
    assert(rgb.every(Number.isFinite));
    return {rgb,Y:luminance(rgb)};
  }
  const readings = {};
  for(const [name,planes] of Object.entries(passes)) {
    readings[name] = Object.fromEntries(tests[rec.panel].map(key=>[key,region(planes,windows[key])]));
  }
  return {rec,readings,passes,w,h,png:file('.png')};
}

function compare(a,b,label) {
  // Signed mean is sensitive to isolated bright ripples. Also compare the
  // median of matched 8 × 8 tile means and the fraction with a positive gain.
  assert.deepEqual(a.rec.crop,b.rec.crop);
  const [l,t]=a.rec.crop;
  const frameStats={};
  for (const pass of Object.keys(a.passes)) {
    const get=(src,i)=>luminance(src.passes[pass].map(v=>v[i]));
    const out={};
    for (const key of tests[a.rec.panel]) {
      const [x0,y0,x1,y1]=windows[key];
      const tiles=[];
      for(let y=y0;y<y1;y+=8) for(let x=x0;x<x1;x+=8) {
        const d=[];
        for(let v=y;v<Math.min(y1,y+8);++v) for(let u=x;u<Math.min(x1,x+8);++u) {
          const i=(v-t)*a.w+u-l;
          d.push(get(b,i)-get(a,i));
        }
        tiles.push(mean(d));
      }
      const Y0=a.readings[pass][key].Y,Y1=b.readings[pass][key].Y;
      tiles.sort((x,y)=>x-y);
      const n=tiles.length;
      out[key]={delta:Y1-Y0,ratio:Y0!==0 ? Y1/Y0 : null,tiles:n,medianTileDelta:
        .5*(tiles[Math.floor(n/2)]+tiles[Math.floor((n-1)/2)]),positiveTiles:tiles.filter(d=>d>0).length};
    }
    frameStats[pass]=out;
  }
  return {label,from:a.rec.tag,to:b.rec.tag,results:frameStats};
}

async function inspect(dir,tags) {
  for (const tag of tags) {
    const f=frame(dir,tag);
    const info=await sharp(f.png).metadata();
    assert.deepEqual([info.width,info.height],[f.w,f.h]);
    console.log(tag,f.rec.renderSeconds+'s',...Object.entries(f.readings).map(([k,row])=>
      k+' '+Object.entries(row).map(([area,v])=>area+' '+v.Y.toFixed(5)).join('  ')));
  }
}

async function display(f){
  const {data,info}=await sharp(f.png).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  assert.equal(info.width,f.w);
  const [l,t]=f.rec.crop;
  const out={};
  for(const key of tests[f.rec.panel]){
    const [x0,y0,x1,y1]=windows[key];
    let sum=0;
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){
      const i=3*((y-t)*f.w+x-l);
      sum+=.2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
    }
    out[key]=sum/((x1-x0)*(y1-y0));
  }
  return out;
}

if (require.main===module) {
  const [dir,...tags]=process.argv.slice(2);
  if (!dir) throw Error('Pass scratch frames folder, optionally followed by case names.');
  inspect(dir,tags.length?tags:fs.readdirSync(dir).filter(p=>p.endsWith('.json')).map(p=>p.slice(0,-5)))
    .catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={hash,json,frame,compare,windows,source,sharp,display};
