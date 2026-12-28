'use strict';
// Probe the same primary-view window at a fixed scene-linear threshold per pair.
const fs = require('node:fs');
const {read} = require('../../../trial/surfaces.cjs');

const windows = {
  turn: [412,224,489,251], middle: [430,251,481,284],
  lower: [420,284,500,316], foot: [431,325,494,349], floor: [430,353,495,364]
};
const round = v => +v.toFixed(4);
const median = xs => xs.sort((a,b) => a-b)[Math.floor((xs.length-1)/2)];
function load(stem) {
  const shot = JSON.parse(fs.readFileSync(stem+'.json','utf8'));
  const [w,h] = shot.size;
  if (shot.view!=='inlet' || w!==1024 || h!==576) {
    throw Error('Use a 1024 x 576 inlet exposure');
  }
  const channels = read(stem+'.exr',w,h);
  const [r,g,b] = ['R','G','B'].map(k => channels['Linear.'+k]);
  const Y = (x,y) => {
    const i = y*w+x;
    return .2126*r[i]+.7152*g[i]+.0722*b[i];
  };
  return {stem,shot,Y};
}

function values(y,[x0,y0,x1,y1]) {
  const result = [];
  for (let j=y0;j<y1;j++) for (let i=x0;i<x1;i++) result.push(y(i,j));
  return result;
}

function streak(Y,threshold,endRow) {
  // A connected run can advance by up to two pixels per row. A slight blur
  // across the local width keeps a single hot sample from holding a break open.
  let prior=[], best={rows:0};
  for (let j=214;j<endRow;j++) {
    const row=[];
    for (let i=407;i<500;i++) {
      const l=.25*Y(i-1,j)+.5*Y(i,j)+.25*Y(i+1,j);
      if (l<threshold) continue;
      let start=[i,j];
      for (let x=i-2;x<=i+1;x++) {
        if (prior[x] && prior[x][1]<start[1]) start=prior[x];
      }
      row[i]=start;
      const rows=1+j-start[1];
      if (rows>best.rows) best={rows,start,end:[i,j]};
    }
    prior=row;
  }
  return best;
}

function measure(source,floor) {
  const {stem,shot,Y}=source;
  const result={stem,mood:shot.mood,threshold:round(.8*floor),
                upper:streak(Y,.8*floor,274),run:streak(Y,.8*floor,320)};
  for (const [region,rect] of Object.entries(windows)) {
    const xs=values(Y,rect);
    result[region]={
      median:round(median(xs)),
      bright:round(xs.filter(v => v>=.8*floor).length/xs.length),
      dark:round(xs.filter(v => v<.4*floor).length/xs.length)
    };
  }
  return result;
}

const [base,trial] = process.argv.slice(2);
if (!base) throw Error('Pass the base EXR stem and optionally a matched trial stem');
const before=load(base);
const floor=median(values(before.Y,windows.floor));
const report=[measure(before,floor)];
if (trial) {
  const after=load(trial);
  for (const k of ['mood','camera','exposure','samples','seed','lights']) {
    if (JSON.stringify(before.shot[k])!==JSON.stringify(after.shot[k])) {
      throw Error('Different '+k);
    }
  }
  report.push(measure(after,floor));
}
console.log(JSON.stringify(report));

