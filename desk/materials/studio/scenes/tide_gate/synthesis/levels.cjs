'use strict';
// node levels.cjs .../fluids/proof
// Strip positions fixed across moods, point labels and graduation marks excluded.
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes,weights,round}=require('./groups.cjs');
const study=require('../fluids/measurements.json');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');

function peak(gray,x,r,dy,start,end) {
  let best=-1,split;
  for(let y=start;y<=end;y++) {
    let a=0,b=0;
    for(let i=x-r;i<=x+r;i++) for(let j=0;j<dy;j++) {
      a+=gray[(y-1-j)*150+i];
      b+=gray[(y+j)*150+i];
    }
    const score=Math.abs(a-b)/(a+b);
    if(score>best) { best=score; split=y; }
  }
  return {split,score:round(best)};
}

function scan(gray,x) {
  const splits=[], guarded=[];
  for(const r of [1,2,3]) for(let h=2;h<=6;h++) {
    splits.push(peak(gray,x,r,h,62,137).split);
    guarded.push(peak(gray,x,r,h,70,137).split);
  }
  return {middle:peak(gray,x,2,4,62,137),includingCaps:peak(gray,x,2,4,32,161),
          guarded:peak(gray,x,2,4,70,137),guardedRange:[Math.min(...guarded),Math.max(...guarded)],
          smallest:Math.min(...splits),largest:Math.max(...splits),variants:splits.length};
}

async function measure(dir) {
  const result={};
  for(const id of ['native','native-day','native-night']) {
    const m=study.frames[id];
    assert.deepEqual(m.size,[150,190]);
    const file=path.resolve(__dirname,'../fluids/plates',id+'.webp');
    assert.equal(digest(file),m.plate);
    const pixels=await sharp(file).removeAlpha().toColourspace('srgb').raw().toBuffer();
    assert.equal(pixels.length,150*190*3);
    const p=planes(path.join(dir,id+'.json'),{files:{[id+'.exr']:m.raw},size:m.size},id);
    const combine=(x,y,z)=>weights[0]*x+weights[1]*y+weights[2]*z;
    const raw=Float64Array.from(p[0],(v,i)=>combine(v,p[1][i],p[2][i]));
    const print=Float64Array.from(raw,(_,i)=>combine(pixels[i*3],pixels[i*3+1],pixels[i*3+2]));
    const row=result[id]={exr:m.raw,webp:m.plate,oil:null,aqua:null};
    for(const [name,x] of [['oil',110],['aqua',67]]) {
      const expected=study.meter[id][name+'Top'].center;
      assert.equal(Math.round(expected[0]),x);
      row[name]={x,projectedY:expected[1],raw:scan(raw,x),displayCodes:scan(print,x)};
    }
  }
  return result;
}
if(require.main===module) measure(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)));
module.exports={peak,scan,measure};
