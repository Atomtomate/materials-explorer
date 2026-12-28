'use strict';
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
const {stats}=require('./mosaic.cjs');

function measure(dir,tag){
  const rec=JSON.parse(fs.readFileSync(path.join(dir,tag+'.json')));
  const [w,h]=rec.size;
  assert.equal(w,384);assert.equal(h,216);
  const c=planes(dir,tag,rec);
  const rows=[];
  let peak=0;
  for(const [j,test] of rec.rows.entries()){
    const results={};
    for(const [name,y0] of [['control',134],['test',26]]){
      const samples=[[],[],[]];
      for(let y=y0;y<y0+56;y++)for(let x=j*96+17;x<j*96+79;x++){
        for(let i=0;i<3;i++)samples[i].push(c[i][y*w+x]);
      }
      const measured=samples.map(stats);
      const error=measured.map(({mean},i)=>mean-test[name][i]);
      results[name]={goal:test[name],measured,error};
      peak=Math.max(peak,...error.map(Math.abs));
      console.log(j+1,name,test[name].map(x=>x.toFixed(5)).join(' '),
        measured.map(v=>v.mean.toFixed(5)).join(' '),error.map(x=>x.toExponential(3)).join(' '));
    }
    rows.push({depth:test.depth,...results});
  }
  const measurement={rows,peak,source:digest(fs.readFileSync(path.join(dir,tag+'.json')))};
  fs.writeFileSync(path.join(dir,tag+'-check.json'),JSON.stringify(measurement,null,2)+'\n');
  if(rec.diffuseBounces===0) {
    assert(peak<.0005,'Check the direct radiance against Beer attenuation');
  } else {
    assert(peak>.0005 && rows[0].control.error.every(k=>Math.abs(k)<.0005),
      'Bounce control must agree on the highest patch and exceed tolerance deeper down');
    assert(rows.at(-1).test.error[2]>.0005,'Expected extra blue from the sides');
  }
  return measurement;
}
if(require.main===module){
  const [dir,...tags]=process.argv.slice(2);
  assert(tags.length);
  for(const tag of tags)measure(dir,tag);
}
module.exports={measure};
