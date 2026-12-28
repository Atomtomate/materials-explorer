'use strict';
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
function check(dir,tag){
  const read=file=>fs.readFileSync(path.join(dir,file));
  const file=read(tag+'.json'),rec=JSON.parse(file);
  const [w,h]=rec.size;
  assert.equal(w,384);assert.equal(h,288);
  for(const [name,sum] of Object.entries(rec.files))assert.equal(digest(read(name)),sum);
  const [raw,day,pilot]=['','-Natural','-Pilot'].map(s=>planes(dir,tag+s,rec));
  const observed=[];
  let peak=0,local=0,deviation=0;
  for(let i=0;i<4;i++){
    const block=rec.expected[i];
    for(let j=0;j<3;j++){
      const sum=[0,0,0];
      let n=0;
      for(let y=j*96+18;y<j*96+78;y++)for(let x=i*96+18;x<i*96+78;x++){
        n++;
        const p=y*w+x;
        for(let c=0;c<3;c++){
          const v=raw[c][p];
          sum[c]+=v;
          local=Math.max(local,Math.abs(pilot[c][p]));
          deviation=Math.max(deviation,Math.abs(day[c][p]-v));
        }
      }
      const rgb=sum.map(v=>v/n),delta=rgb.map((v,k)=>v-block.rgb[j][k]);
      peak=Math.max(peak,...delta.map(Math.abs));
      observed.push({name:block.name,band:j,n,rgb,delta});
    }
  }
  console.log(tag,rec.device.backend,'worst RGB mean',peak,'Natural residual',deviation,'Pilot',local);
  fs.writeFileSync(path.join(dir,tag+'-meter.json'),JSON.stringify({
    source:digest(file),peak,local,deviation,observed},null,2)+'\n');
  assert.equal(local,0);
  assert(deviation<2e-6&&peak<.0005,'Check the native sun, exclusion, transfer and doubled source');
}
if(require.main===module){
  const [dir,...tags]=process.argv.slice(2);
  assert(tags.length);
  for(const tag of tags)check(dir,tag);
}
module.exports={check};
