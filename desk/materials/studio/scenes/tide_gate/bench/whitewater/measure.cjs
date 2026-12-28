'use strict';
// Descriptive statistics for the existing Inlet shots, with no display transform.
const { read } = require('../../../trial/surfaces.cjs');
const path = require('node:path');
const fs = require('node:fs');
const windows = {
  lip: [412,214,482,224],
  fold: [430,251,481,284],
  leftGap: [411,316,441,349],
  foot: [431,325,494,349],
  foam: [430,353,495,364]
};

function sample(shot) {
  const record=JSON.parse(fs.readFileSync(shot+'.json','utf8'));
  const [w,h]=record.size;
  if (record.view!=='inlet' || w/h!==16/9) throw Error('Use an uncropped inlet exposure');
  const planes=read(shot+'.exr',w,h);
  const [r,g,b]=['R','G','B'].map(k=>planes['Linear.'+k]);
  const result={shot:path.basename(path.dirname(shot))+'/'+path.basename(shot),
    mood:record.mood,size:record.size,seed:record.seed,samples:record.samples};
  for (const [region,rect] of Object.entries(windows)) {
    const [left,top,right,bottom]=rect.map(x=>Math.round(x*w/1024));
    let samples=[];
    for (let y=top;y<bottom;y++) for (let x=left;x<right;x++) {
      const i=y*w+x;
      samples.push(.2126*r[i]+.7152*g[i]+.0722*b[i]);
    }
    samples.sort((a,b)=>a-b);
    const quantile=q=>+samples[Math.floor((samples.length-1)*q)].toFixed(4);
    result[region]=[.20,.50,.85].map(quantile);
  }
  result.footFoamRatio=+(result.foot[1]/result.foam[1]).toFixed(3);
  return result;
}

for(const file of process.argv.slice(2)) console.log(JSON.stringify(sample(file)));
