'use strict';
// node groups.cjs .../inlet/dawn.json [.../inlet/day.json .../inlet/night.json]
// Read only the raw EXRs named by a Tide Gate host receipt. No new exposure.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const {read} = require('../../trial/surfaces.cjs');

const digest = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const weights = [.2126,.7152,.0722];
const key = 'RGB'.split('').map(v=>'Linear.'+v);
const round = v => +v.toPrecision(7);
const inlet = [[0,-3.4,1.64],[0,15,1.8608],32];
// Smooth-wall predictions from transfer.py. These are image regions. A
// surface measurement would require a local probe or classified light paths.
const sites = {near:[.173783964,.329881834], far:[.159187998,.329006411],
               upperSky:[.48,.065]};

function probes(blue,w,h) {
  const values = {};
  for (const [site,[u,v]] of Object.entries(sites)) {
    const rx = u*w, ry = v*h;
    values[site] = [.0019,.0026,.0032].map(r=>{
      const radius = r*w;
      let sum=0, n=0;
      for(let y=Math.floor(ry-radius);y<=ry+radius;y++)
        for(let x=Math.floor(rx-radius);x<=rx+radius;x++)
          if ((x+.5-rx)**2+(y+.5-ry)**2<=radius**2) {
            sum+=blue[y*w+x];
            n++;
          }
      return {pixels:n,meanB:n ? round(sum/n) : null};
    });
  }
  return values;
}

function planes(file, rec, name) {
  const f = path.join(path.dirname(file),name+'.exr');
  assert.equal(digest(f),rec.files[name+'.exr'],'Hash mismatch '+name);
  const exr = read(f,...rec.size);
  return key.map(k=>exr[k]);
}

function sourceSet(files) {
  const sorted=Object.entries(files).sort(([a],[b])=>a<b ? -1 : a>b ? 1 : 0);
  return createHash('sha256').update(JSON.stringify(sorted)).digest('hex');
}

function inspect(file) {
  const tag = path.basename(file,'.json');
  const rec = JSON.parse(fs.readFileSync(file,'utf8'));
  const {mood,view,size:[w,h],samples,seed,lightgroups,lights,camera} = rec;
  const overview = view==='inlet' && rec.parts.signal && rec.parts.glass && rec.parts.glass.state==='field';
  if (overview) {
    assert.deepEqual(camera,inlet);
    assert.equal(w*9,h*16);
  }
  const main = {run:path.basename(path.dirname(file)),tag,mood,view,size:[w,h],samples,seed,
    version:rec.version,device:rec.device.backend,azimuth:rec.natural.azimuth,
    parts:Object.keys(rec.parts),sources:Object.keys(rec.source).length,
    sourceSet:sourceSet(rec.source),receipt:digest(file)};
  // A slot name can refer to multiple revisions of the same installed source.
  if(rec.fit){
    main.fit=rec.fit;
    main.fittedSources=Object.fromEntries(Object.entries(rec.source).filter(([f])=>
      Object.keys(rec.fit).some(name=>f.startsWith(name+'/'))));
  }
  if (mood==='day') assert(!Object.values(lights).some(Boolean),'An artificial switch is on by day');
  if (!rec.files) return {...main,status:'assembly only'};
  assert(lightgroups?.includes('Natural') && new Set(lightgroups).size===lightgroups.length,
         'Expected distinct groups including Natural');
  for(const light in lights) assert(lightgroups.includes(light),'Missing group '+light);
  const source=rec.files[tag+'.png'];
  if(source){
    assert.equal(digest(path.join(path.dirname(file),tag+'.png')),source,'Hash mismatch '+tag+'.png');
    main.sourcePNG=source;
  }
  const open = name => planes(file,rec,name);
  const total = open(tag);
  const sum = key.map(()=>new Float64Array(w*h));
  const means = {};
  let patches;
  for(const group of lightgroups) {
    const rgb = open(tag+'-'+group);
    let value = 0, peak = 0;
    for(let c=0;c<3;c++) {
      const row = rgb[c];
      for(let i=0;i<row.length;i++) {
        const sample = row[i];
        sum[c][i]+=sample;
        value+=weights[c]*sample;
        peak=Math.max(peak,Math.abs(sample));
      }
    }
    assert(Number.isFinite(value),'Nonfinite pass');
    if(lights[group]===false || (mood==='day' && group!=='Natural')) {
      assert.equal(peak,0,'Disabled group contributed '+group);
    }
    means[group]=round(value/(w*h));
    if(overview && group==='Star') patches = probes(rgb[2],w,h);
  }
  let signal=0, residual=0, maxError=0;
  for(let c=0;c<3;c++) for(let i=0;i<w*h;i++) {
    const error = Math.abs(sum[c][i]-total[c][i]);
    signal+=Math.abs(total[c][i])*weights[c];
    residual+=error*weights[c];
    maxError=Math.max(maxError,error);
  }
  assert(signal>0 && residual/signal < 1e-5,'Inspect missing/unassigned light or nonfinite pixels');
  return {...main,weightedMeanAbsError:round(residual/(w*h)),relativeError:round(residual/signal),
          peakAbsChannelError:round(maxError),meanY:means,starBlue:patches};
}
if(require.main===module) {
  const files=process.argv.slice(2);
  assert(files.length,'Supply one or more JSON receipt paths from expose.py');
  console.log(JSON.stringify(files.map(inspect),null,2));
}
module.exports={inspect,probes,planes,weights,round,digest,sourceSet};
