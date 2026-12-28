'use strict';
// A colour check at a fixed window pane. The control image and the trials
// share the exact same camera gate. The painting's landmarks differ.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const S=require('../trial/stage.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const x=[.765,.785];
const y=[[.30,.33],[.39,.42],[.45,.48]];
async function read(source,expected,gate=null){
  const bytes=fs.readFileSync(source);
  assert.equal(S.hash(bytes),expected);
  const {data,info}=await sharp(bytes).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
  if(!gate)gate=[info.width,info.height,0,0];
  const [width,height,left,top]=gate;
  return y.map(([a,b])=>{
    const [u0,u1]=x.map(t=>Math.round(t*width)-left);
    const [v0,v1]=[a,b].map(t=>Math.round(t*height)-top);
    assert(u0>=0&&v0>=0&&u0<u1&&v0<v1&&u1<=info.width&&v1<=info.height);
    const rgb=[0,0,0];
    for(let v=v0;v<v1;v++)for(let u=u0;u<u1;u++){
      for(let c=0;c<3;c++)rgb[c]+=data[3*(u+v*info.width)+c];
    }
    const n=(v1-v0)*(u1-u0);
    return {mean:rgb.map(k=>Math.round(k/n)),redBlue:Math.round((rgb[0]-rgb[2])/n)};
  });
}
async function run(label,frame,studies){
  const folder=S.pathFor(label);
  const painting=path.resolve(__dirname,'../paintings');
  const record=S.json(path.join(folder,'final',frame+'.json'));
  const picture=S.json(path.join(painting,'index.json')).pictures[frame];
  const results={};
  if(picture)results.painting=await read(path.join(painting,frame+'.webp'),picture.webpSHA256);
  const base=path.join(folder,'final',frame);
  results.blender=await read(base+'.png',record.pngSHA256);
  results.paint=await read(base+'-paint.png',record.printSHA256);
  for(const study of studies){
    assert(/^[a-z0-9-]+$/.test(study));
    const dir=path.join(folder,'research',study,frame);
    const ledger=S.json(path.join(dir,'images.json'));
    assert.equal(ledger.stageSHA256,record.plan.stageSHA256);
    assert.deepEqual(ledger.params,record.pass.rig.sky);
    for(const [key,{sha256}] of Object.entries(ledger.tests)){
      const src=path.join(dir,key+'.png');
      const info=await sharp(src).metadata();
      const w=ledger.width,h=w*9/16;
      assert([w,Math.round(w*(1-.578125))].includes(info.width));
      const gate=[w,h,w-info.width,0];
      results[study+'-'+key]=await read(src,sha256,gate);
    }
  }
  for(const [key,item] of Object.entries(results))console.log(key,item.map(d=>d.redBlue).join(' / '));
  S.write(path.join(folder,'research',frame+'-sky.json'),{frame,x,y,space:'sRGB, 0 to 255',results});
}
module.exports={read,x,y};
if(require.main===module){
  const [label,frame,...studies]=process.argv.slice(2);
  assert(/^\d{4}-(on|off)$/.test(frame));
  run(label,frame,studies).catch(e=>{console.error(e);process.exitCode=1;});
}
