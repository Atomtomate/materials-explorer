'use strict';
// node pattern.cjs .../tidal-2 day-ripple day-focus day-repeat-ripple day-repeat
// Reuse the host's fixed Snell masks. Never call its asset exporter.
const assert=require('node:assert/strict');
const path=require('node:path');
const {load,masks}=require('../bench/mosaic.cjs');
const {round,digest}=require('./groups.cjs');

function effects(series) {
  const [a,b,c,d]=series;
  const delta=a.map((v,i)=>b[i]-v),repeat=c.map((v,i)=>d[i]-v);
  const mean=v=>v.reduce((x,y)=>x+y,0)/v.length;
  const mid=v=>v.map(Math.abs).sort((a,b)=>a-b)[Math.round((v.length-1)/2)];
  const one=mean(delta),two=mean(repeat);
  let num=0,xx=0,yy=0,both=0,same=0;
  for(let i=0;i<delta.length;i++){
    const x=delta[i]-one,y=repeat[i]-two;
    num+=x*y;xx+=x*x;yy+=y*y;
    if(delta[i]&&repeat[i]){
      both++;
      if(Math.sign(delta[i])===Math.sign(repeat[i]))same++;
    }
  }
  return {medianAbs:[round(mid(delta)),round(mid(repeat))],
    medianDisagreement:round(mid(delta.map((v,i)=>v-repeat[i]))),
    correlation:xx*yy?round(num/Math.sqrt(xx*yy)):null,
    changedBoth:both,sameDirection:same};
}
function common(record) {
  const {seed,files,wallIncludingQueue,parts:{focusing,...rest},...params}=record;
  const {mode,image,measure,...map}=focusing;
  return {params,rest,map};
}
async function inspect(dir,tags){
  assert.equal(tags.length,4,'Two pairs required');
  const shots=[];
  for(const tag of tags)shots.push(await load(dir,tag));
  const reference=shots[0].rec;
  const {size,mood,camera,samples}=reference;
  const seeds=shots.map(s=>s.rec.seed);
  assert(seeds[0]===seeds[1] && seeds[2]===seeds[3] && seeds[0]!==seeds[2]);
  for(const [i,s] of shots.entries()){
    assert.deepEqual(common(s.rec),common(reference),s.name);
    assert.equal(s.rec.parts.focusing.mode,i%2?'focus':'ripple');
    if(i>1)assert.deepEqual(s.rec.parts.focusing.image,shots[i-2].rec.parts.focusing.image);
  }
  const {rows}=masks(reference);
  const bands=rows.map(({name,depth,indices})=>{
    const report={name,depth,count:indices.length};
    for(const k of ['pixels','display'])report[k]=effects(shots.map(s=>indices.map(i=>s[k][i])));
    return report;
  });
  const receipts=tags.map(t=>digest(path.join(dir,t+'.json')));
  return {run:path.basename(dir),mood,camera,size,samples,tags,seeds,receipts,bands};
}
if(require.main===module)inspect(process.argv[2],process.argv.slice(3))
  .then(report=>console.log(JSON.stringify(report,null,2)))
  .catch(error=>{console.error(error);process.exitCode=1;});
module.exports={effects,inspect};
