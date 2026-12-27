#!/usr/bin/env node
'use strict';
// Pixel-for-pixel crops at the same camera. Do not equate image change to quality.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {subjects}=require('../inspection/schema.cjs');
const width=280,height=190,gap=5;
const digest=data=>crypto.createHash('sha256').update(data).digest('hex');
// Keep the published sampling comparison fixed when the inspection views move.
const cuts=[[289,224],[1320,266],[1294,653]].map(([left,top])=>({left,top,width,height}));

function delta(raw,ref){
  const n=width*height,d=new Uint8Array(n);
  let total=0;
  for(let i=0;i<n;i++){
    const c=i*3;
    const mean=(Math.abs(raw[c]-ref[c])+Math.abs(raw[c+1]-ref[c+1])+Math.abs(raw[c+2]-ref[c+2]))/3;
    d[i]=Math.round(mean);
    total+=mean;
  }
  d.sort();
  return {meanAbsRGB:Number((total/n).toFixed(2)),p95AbsRGB:d[Math.floor(.95*n)]};
}
async function inspect(dir,spatial=false){
  const read=f=>fs.readFileSync(path.join(dir,f));
  const names=spatial?['reference','samples','spatial']:['reference','samples'];
  const images=[],ref=[],results={};
  let baseline;
  for(const [col,name] of names.entries()){
    const data=JSON.parse(read(name+'.json')),png=read(name+'.png');
    assert.equal(digest(png),data.imageSHA256);
    assert.equal(data.case,name);
    baseline??=data;
    for(const key of ['frame','rig','sourceSHA256','fixed','defaults','renderer','build'])
      assert.deepEqual(data[key],baseline[key],key+' changed in '+name);
    const changes=[{}, {samples:112}, {width:3328,height:1872}][col];
    assert.deepEqual(data.changes,changes);
    assert.deepEqual(data.settings,{...baseline.settings,...changes});
    assert.deepEqual([baseline.settings.width,baseline.settings.height,baseline.settings.samples],[1664,936,28]);
    const linear=name==='spatial';
    if(linear){
      const exr=read('spatial/denoised.exr');
      assert.equal(digest(exr),data.linearPasses.denoised);
    }
    const input=linear?read('spatial/half.png'):png, meta=await sharp(input).metadata();
    assert.deepEqual([meta.width,meta.height,meta.channels],[1664,936,3]);
    const result=results[name]={seconds:data.seconds,digest:digest(input),crops:{}};
    for(const [row,rect] of cuts.entries()){
      const cut=await sharp(input).extract(rect).raw().toBuffer();
      images.push({input:cut,raw:{width,height,channels:3},left:col*(width+gap),top:row*(height+gap)});
      if(col===0)ref.push(cut);
      else result.crops[subjects[row]]=delta(cut,ref[row]);
    }
  }
  const bytes=await sharp({create:{width:names.length*(width+gap)-gap,height:cuts.length*(height+gap)-gap,
    channels:3,background:'#191e26'}}).composite(images).removeAlpha().webp({lossless:true,effort:5}).toBuffer();
  const file=path.join(dir,spatial?'comparison.webp':'sampling.webp');
  fs.writeFileSync(file,bytes);
  for(const item of images){
    const {left,top}=item;
    assert(item.input.equals(await sharp(bytes).extract({left,top,width,height}).removeAlpha().raw().toBuffer()));
  }
  return {frame:baseline.frame,source:baseline.sourceSHA256,geometry:baseline.fixed.geometrySHA256,
    columns:names,rows:subjects,cuts,results,sheetSHA256:digest(bytes)};
}
if(require.main===module){
  const [dir,arg,...rest]=process.argv.slice(2);
  if(!dir||(arg&&arg!=='--spatial')||rest.length)throw Error('Use compare.cjs QUALITY_DIRECTORY [--spatial]');
  inspect(dir,!!arg).then(stats=>console.log(JSON.stringify(stats,null,2))).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={inspect,delta};
