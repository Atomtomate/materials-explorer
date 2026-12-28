'use strict';
// A position-independent check that the inferred sky is not mixed with the sun.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
const {stats}=require('./mosaic.cjs');
const y=[.2126,.7152,.0722];
const Y=rgb=>rgb.reduce((s,x,k)=>s+y[k]*x,0);
function inspect(dir,seed,samples,modes){
  const review={};
  let reference;
  for(const name of modes){
    const tag=name+'-'+seed+'-'+samples;
    const file=fs.readFileSync(path.join(dir,tag+'.json')),rec=JSON.parse(file);
    assert.deepEqual(rec.size,[128,64]);
    if(reference)for(const k of ['version','sha','size','device','seed','samples','sky'])assert.deepEqual(rec[k],reference[k]);
    else reference=rec;
    const deck=[];
    for(const start of [8,72]){
      const ids=[];
      for(let j=8;j<56;j++)for(let i=start;i<start+48;i++)ids.push(j*128+i);
      deck.push(ids);
    }
    const result={sha:digest(file),skyY:Y(rec.sky),sunY:Y(rec.sun),tree:rec.tree,clamp:rec.clamp};
    const values={};
    const taps=[['sky','-Natural'],['sun','-Source'],['total','']];
    if(rec.objects)taps.push(['spare','-Spare']);
    if(rec.skyKind==='port')result.skyY=null;
    for(const [k,suffix] of taps){
      const rgb=planes(dir,tag+suffix,rec);
      values[k]=Float64Array.from(rgb[0],(x,i)=>Y([x,rgb[1][i],rgb[2][i]]));
      result[k]=deck.map(ids=>stats(ids.map(i=>values[k][i])));
    }
    const residual=values.total.map((v,i)=>Math.abs(v-values.sky[i]-values.sun[i]-(values.spare?.[i]||0)));
    result.maxError=Math.max(...residual);
    console.log(tag,...['sky','sun'].flatMap(k=>[result[k+'Y'],...result[k].map(t=>t.mean)].map(x=>x===null?'varied':x.toFixed(5))),result.maxError.toPrecision(3));
    assert(result.maxError<.0005);
    review[name]=result;
  }
  fs.writeFileSync(path.join(dir,'check-'+seed+'-'+samples+'.json'),JSON.stringify({
    procedural:reference.sha,seed:reference.seed,device:reference.device,samples:reference.samples,review
  },null,2)+'\n');
  return review;
}
module.exports={inspect};
if(require.main===module){
  const [dir,seed,samples,...modes]=process.argv.slice(2);
  console.log('        Sky expected, native, control   /   Sun expected, native, control  /   residual');
  inspect(dir,seed,samples,modes);
}
