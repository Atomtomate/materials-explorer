'use strict';
// A pixel-preserving comparison on a zoomed-in field. Work from linear-pass
// archives plus identified final PNGs to avoid mixing unrelated renders.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash=b=>crypto.createHash('sha256').update(b).digest('hex');
const early=require('../../inventory/proofs/early.json');
const root=path.resolve(__dirname,'../../../.work/observatory-supervision/patches');
const sizes=[12,28,112],width=416,height=384,gap=5;
// Keep to unmarked areas between letters, stars and bevels. These coordinates
// refer to the early 18x proofs only. Slopes follow the two bands in the image.
const areas={
  'star-glass':{blue:[528,370,104,75,0],metal:[560,201,190,17,-.38]},
  'reading-lamp':{blue:[648,631,136,27,.20],metal:[680,433,192,60,0]}
};
const round=x=>Number(x.toFixed(2));
function differences(x,y,mask){
  const values=mask.map(i=>(Math.abs(x[i]-y[i])+Math.abs(x[i+1]-y[i+1])+Math.abs(x[i+2]-y[i+2]))/3).sort((a,b)=>a-b);
  return {mean:round(values.reduce((a,b)=>a+b)/values.length),p95:round(values[Math.floor(.95*values.length)])};
}
function windowPixels([x,y,w,h,dy],origin){
  const mask=[];
  for(let u=0;u<w;u++){
    for(let v=0;v<h;v++){
      const left=x-origin[0]+u,top=y-origin[1]+v+Math.round(dy*u);
      assert(left>=0&&left<width&&top>=0&&top<height);
      mask.push((top*width+left)*3);
    }
  }
  return mask;
}
async function inspect(dir,sourceSHA256=early.sourceSHA256){
  const archived=sourceSHA256===early.sourceSHA256;
  let shared;
  const layers=[],results={},full=Array.from({length:width*height},(_,i)=>i*3);
  const W=width*3+gap*2,H=height*2+gap;
  for(const [row,id] of Object.keys(areas).entries()){
    const output=[],base=path.join(dir,id);
    let common;
    for(const [col,samples] of sizes.entries()){
      const src=path.join(base,String(samples));
      const {seconds,profile:{samples:n,...profile},hashes,...rest}=JSON.parse(fs.readFileSync(path.join(src,'report.json'),'utf8'));
      assert.equal(samples,n);
      assert.equal(rest.subject,id);
      assert.equal(rest.frame,'0615-off');
      assert.deepEqual(rest.patch.slice(2),[width,height]);
      assert.equal(rest.sourceSHA256,sourceSHA256);
      if(archived)assert.equal(rest.geometrySHA256,early.geometrySHA256);
      const frozen=[rest.geometrySHA256,rest.defaults,rest.rig,rest.renderer,rest.threads];
      shared??=frozen;
      assert.deepEqual(frozen,shared);
      common??={...rest,profile};
      assert.deepEqual({...rest,profile},common);
      const data=fs.readFileSync(path.join(src,'image.png'));
      assert.equal(hash(data),hashes['image.png']);
      for(const file of ['denoised.exr','noisy.exr'])assert.equal(hash(fs.readFileSync(path.join(src,file))),hashes[file]);
      const {padding}=rest;
      const image=sharp(data),metadata=await image.metadata();
      assert.deepEqual([metadata.width,metadata.height,metadata.channels],[width+2*padding,height+2*padding,3]);
      const raw=await image.extract({top:padding,left:padding,width,height}).raw().toBuffer();
      output.push(raw);
      layers.push({input:raw,raw:{width,height,channels:3},left:(width+gap)*col,top:(height+gap)*row});
    }
    results[id]={patch:common.patch};
    const compare=mask=>({from12:differences(output[0],output[2],mask),from28:differences(output[1],output[2],mask)});
    results[id].all=compare(full);
    if(!archived)continue;
    const [orig,rec]=Object.entries(early.images).find(([,v])=>v.subject===id&&v.factor===18);
    assert.deepEqual(common.view.rect,rec.rect);
    const [left,top]=common.patch;
    const control=await sharp(path.resolve(__dirname,'../../inventory/proofs',orig)).extract({left,top,width,height}).raw().toBuffer();
    results[id].alignment=differences(control,output[0],full);
    for(const [key,rect] of Object.entries(areas[id]))results[id][key]=compare(windowPixels(rect,[left,top]));
  }
  const bytes=await sharp({create:{width:W,height:H,channels:3,background:'#191d24'}}).composite(layers).removeAlpha().webp({lossless:true,effort:5}).toBuffer();
  for(const layer of layers){
    const raw=await sharp(bytes).removeAlpha().extract({top:layer.top,left:layer.left,width,height}).raw().toBuffer();
    assert.equal(hash(raw),hash(layer.input));
  }
  fs.writeFileSync(path.join(dir,'ray-samples.webp'),bytes);
  fs.writeFileSync(path.join(dir,'metrics.json'),JSON.stringify({sourceSHA256,results,sizes,...(archived?{areas}:{}),sha256:hash(bytes)},null,2)+'\n');
  console.log(JSON.stringify(results,null,2));
}
if(require.main===module){
  const [mode,...extra]=process.argv.slice(2);
  assert(!extra.length&&[undefined,'--early'].includes(mode),'Usage: node scenes/edition/qa/patches.cjs [--early]');
  const source=mode==='--early'?early.sourceSHA256:require('../runner.cjs').planFor(require('../../model.js').create()).sourceSHA256;
  inspect(path.join(root,source.slice(0,12)),source).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={differences,windowPixels,inspect};
