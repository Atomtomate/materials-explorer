'use strict';
// Pair each finished print with its unpainted Cycles exposure. Both sides
// include the same ray fields, colour transform, denoising and lens bloom.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const {hash,write,json}=require('./stage.cjs');
const source=(index,id)=>index.frames[id].rgbSourceSHA256;
const folder=release=>path.resolve(release,'..','unpainted');
const encoder={quality:95,effort:5,smartSubsample:true};
const read=f=>fs.readFileSync(f);
async function script(meter,files){
  return (await meter.script(files)).replace('node scenes/cli.cjs pack','the Star Glass light study')
    .replace('StarGlassSamples','StarGlassUnpainted');
}
function manifest(index,files){
  return {
    version:'nocturne.room-exposure@1',scene:index.scene,
    inputs:index.inputs,geometrySHA256:index.fixed.geometrySHA256,
    width:index.width,height:index.height,device:index.device,backend:index.backend,
    frames:Object.fromEntries([...files].map(([id,buffer])=>[id,{
      rgbSourceSHA256:source(index,id),webpSHA256:hash(buffer)
    }]))
  };
}
async function pack(index,meter,dir,release){
  const target=folder(release);
  const files=new Map();
  for(const id of Object.keys(index.frames)){
    const bytes=read(path.join(dir,id+'.png'));
    assert.equal(hash(bytes),source(index,id),'Wrong light for '+id);
    files.set(id,await sharp(bytes).webp(encoder).toBuffer());
  }
  const text=await script(meter,files);
  fs.mkdirSync(target,{recursive:true});
  for(const [id,b] of files)fs.writeFileSync(path.join(target,id+'.webp'),b);
  fs.writeFileSync(path.join(target,'samples.js'),text);
  write(path.join(target,'index.json'),manifest(index,files));
}
async function verify(index,meter,release){
  const target=folder(release);
  const files=new Map(Object.keys(index.frames).map(id=>[id,read(path.join(target,id+'.webp'))]));
  const list=json(path.join(target,'index.json'));
  assert.deepEqual(list,manifest(index,files));
  assert.equal(new Set([...files.values()].map(hash)).size,36);
  for(const [id,item] of Object.entries(list.frames)){
    assert.notEqual(item.webpSHA256,index.frames[id].webpSHA256);
    assert.notEqual(item.webpSHA256,index.frames[id].controls.webpSHA256);
  }
  assert.equal((await script(meter,files)).trimEnd(),
    read(path.join(target,'samples.js')).toString('utf8').replace(/\r/g,'').trimEnd());
  console.log('Verified 36 corresponding Blender exposures and their light readings.');
}
module.exports={pack,verify};
