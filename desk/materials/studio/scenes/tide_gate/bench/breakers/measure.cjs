'use strict';
// A single scene-linear reference for the model-9, model-10 and trial exposures.
const {read} = require('../../../trial/surfaces.cjs');
const fs = require('node:fs');
const path = require('node:path');
const fix = n => +n.toFixed(4);
const [control,...tests] = process.argv.slice(2);
if (!control || !tests.length) throw Error('Provide two or three matching inlet EXR stems');
const views = {
  lace:[412,214,482,235],fold:[430,251,481,284],
  join:[433,310,492,334],foot:[431,325,494,349],
  bank:[390,318,430,355],floor:[430,353,495,364]
};

function sample(stem) {
  const shot=JSON.parse(fs.readFileSync(stem+'.json','utf8'));
  if (shot.view!=='inlet' || String(shot.size)!=='1024,576') throw Error('Use 1024 x 576 Inlet');
  const planes = read(stem+'.exr',...shot.size);
  const [r,g,b] = ['R','G','B'].map(k=>planes['Linear.'+k]);
  const luminance = (x,y) => {
    const i=y*1024+x;
    return .2126*r[i]+.7152*g[i]+.0722*b[i];
  };
  return {shot,luminance,tag:path.basename(path.dirname(stem))+'/'+path.basename(stem)};
}

function stats(Y,rect,t) {
  const [a,b,c,d]=rect, values=[];
  for(let y=b;y<d;y++) for(let x=a;x<c;x++) values.push(Y(x,y));
  values.sort((a,b)=>a-b);
  return [values[Math.floor((values.length-1)/2)],values.filter(v=>v>=t).length/values.length];
}

function run(Y,t) {
  let prev=[],best=0;
  for(let y=214;y<320;y++) {
    const next=[];
    for(let x=407;x<500;x++) {
      if ((Y(x-1,y)+2*Y(x,y)+Y(x+1,y))*.25<t) continue;
      const n=1+Math.max(prev[x-2]||0,prev[x-1]||0,prev[x]||0,prev[x+1]||0);
      next[x]=n;
      best=Math.max(best,n);
    }
    prev=next;
  }
  return best;
}

const ref=sample(control);
const foam=stats(ref.luminance,views.floor,0)[0];
for(const {shot,luminance:Y,tag} of [ref,...tests.map(sample)]) {
  for(const key of ['mood','camera','exposure','samples','seed','lights']) {
    if(JSON.stringify(shot[key])!==JSON.stringify(ref.shot[key])) throw Error('Different '+key);
  }
  const answer={tag,threshold:fix(.8*foam),rows:[.7,.8,.9].map(k=>run(Y,k*foam))};
  for (const [region,rect] of Object.entries(views)) answer[region]=stats(Y,rect,.8*foam).map(fix);
  console.log(JSON.stringify(answer));
}
