'use strict';
// A separate check on the coordinator's actual full inlet exposures. It is
// independent of the tight windows and of their two saved light groups.
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {read}=require('../../../trial/surfaces.cjs');
const {defaultRoot,mean,json,round,digest,circle}=require('./frames.cjs');
const lock=require('./lock.json');
const folder=process.argv[2]||'D:/Constellate-render-cache/TideGate/joint/model-3';
const dest=process.argv.includes('--archive')?__dirname:process.argv[3]||defaultRoot;

const targets={warm:circle(197.5,254,3),hoop:circle(193.5,141,1.5),outside:circle(355,52.5,4)};
const summary={};
for(const mood of ['day','night','dawn']) {
  const file=path.join(folder,mood+'.json');
  const rec=json(file);
  assert.deepEqual(rec.size,[1024,576]);
  for(const [key,h] of Object.entries(rec.source)) assert.equal(lock['scenes/tide_gate/'+key],h,key);
  for(const [key,h] of Object.entries(lock))
    if(key.startsWith('scenes/tide_gate/')) assert.equal(rec.source[key.slice(17)],h,key);
  const fields={};
  const allPixelZeros=[];
  for(const label of ['Combined',...rec.lightgroups]) {
    const name=mood+(label==='Combined'?'':'-'+label)+'.exr';
    const file=path.join(folder,name);
    assert.equal(digest(file),rec.files[name]);
    const image=read(file,...rec.size);
    const layer={};
    for (const [site,ids] of Object.entries(targets)) {
      layer[site]=['R','G','B'].map(k=>mean(ids.map(([x,y])=>image['Linear.'+k][y*1024+x])));
    }
    if(mood==='day' && !['Combined','Natural'].includes(label)) {
      assert(['R','G','B'].every(k=>image['Linear.'+k].every(v=>v===0)));
      allPixelZeros.push(label);
    }
    fields[label]=layer;
  }
  for(const name in targets) for(let j=0;j<3;j++) {
    const sum=rec.lightgroups.reduce((u,k)=>u+fields[k][name][j],0);
    assert(Math.abs(sum-fields.Combined[name][j])<.0005);
  }
  summary[mood]={receipt:digest(file),size:rec.size,lights:rec.lights,seed:rec.seed,
    samples:rec.samples,natural:rec.natural,device:rec.device,allPixelZeros,fields};
}
const {Pilot,Star,Combined}=summary.night.fields;
console.log('Full night warm patch and upper hoop, red fraction from pilot',
  Pilot.warm[0]/Combined.warm[0],Pilot.hoop[0]/Combined.hoop[0]);
console.log('Star fractions',Star.warm[0]/Combined.warm[0],Star.hoop[0]/Combined.hoop[0]);
fs.writeFileSync(path.join(dest,'provenance.json'),JSON.stringify(summary,round,2)+'\n');
