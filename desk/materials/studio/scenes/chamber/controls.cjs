'use strict';
// A bypass of the two hemisphere fields taken from the very same render.
// The incoming beauty, depth/normal guide, glare, brush pass and encoder
// are shared. There is deliberately no second call to Blender.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const native=require('./unpainted.cjs');
const {hash,write,json}=require('./stage.cjs');
const read=f=>fs.readFileSync(f);
const maskId='0615-off';
const name='no-occlusion';
const folder=release=>path.resolve(release,'..',name);
const original=(job,tag)=>job.where+'-'+tag+'.png';
function accept(job,record,clean){
  assert.equal(record.pass.backend,job.plan.backend);
  const c=record.controls={};
  for(const key of ['unshaded','shelter']){
    const file=original(job,key),bytes=clean(read(file));
    fs.writeFileSync(file,bytes);
    c[key+'SHA256']=hash(bytes);
  }
  assert.notEqual(c.unshadedSHA256,record.pngSHA256,'Occlusion bypass is identical');
}
function verifyInput(job,record){
  assert.equal(record.pass.backend,job.plan.backend);
  const c=record.controls;
  for(const key of ['unshaded','shelter'])
    assert.equal(hash(read(original(job,key))),c[key+'SHA256'],'Different '+key+' source in '+job.frame);
  assert.notEqual(c.unshadedSHA256,record.pngSHA256);
}
async function print(job,record,render,encoder){
  const out=original(job,'unshaded-paint');
  await render(original(job,'unshaded'),job.guide,out,record.pass.rig.sky);
  const img=sharp(out),{width,height}=await img.metadata();
  assert.equal(width,job.plan.width);
  assert.equal(height,job.plan.width*9/16);
  const bytes=await img.webp(encoder).toBuffer();
  fs.writeFileSync(job.where+'-unshaded.webp',bytes);
  record.controls.printSHA256=hash(read(out));
  record.controls.webpSHA256=hash(bytes);
}
function verifyOutput(job,record){
  const c=record.controls;
  assert.equal(hash(read(original(job,'unshaded-paint'))),c.printSHA256);
  assert.equal(hash(read(job.where+'-unshaded.webp')),c.webpSHA256);
  assert.notEqual(c.webpSHA256,record.webpSHA256);
}
async function readings(meter,files){
  return (await meter.script(files)).replace('node scenes/cli.cjs pack','the Star Glass light study')
    .replace('StarGlassSamples','StarGlassUnshaded');
}
function manifest(index,mask){
  return {version:'nocturne.room-occlusion@1',scene:index.scene,
    inputs:index.inputs,geometrySHA256:index.fixed.geometrySHA256,guideSHA256:index.guideSHA256,
    width:index.width,height:index.height,device:index.device,backend:index.backend,
    mask:{source:maskId,webpSHA256:hash(mask),channels:'white is open',fields:index.fields},
    frames:Object.fromEntries(Object.entries(index.frames).map(([id,f])=>[id,f.controls]))};
}
async function pack(index,meter,dir,release){
  await native.pack(index,meter,dir,release);
  const saved=folder(release);
  const files=new Map(Object.keys(index.frames).map(id=>{
    const bytes=read(path.join(dir,id+'-unshaded.webp'));
    assert.equal(hash(bytes),index.frames[id].controls.webpSHA256);
    return [id,bytes];
  }));
  const origin=read(path.join(dir,maskId+'-shelter.png'));
  assert.equal(hash(origin),index.frames[maskId].controls.shelterSHA256);
  const mask=await sharp(origin).greyscale().webp({quality:96,effort:5}).toBuffer();
  const script=await readings(meter,files);
  fs.mkdirSync(saved,{recursive:true});
  for(const [id,bytes] of files)fs.writeFileSync(path.join(saved,id+'.webp'),bytes);
  fs.writeFileSync(path.join(saved,'samples.js'),script);
  fs.writeFileSync(path.join(saved,'shelter.webp'),mask);
  write(path.join(saved,'index.json'),manifest(index,mask));
}
async function verify(index,meter,release){
  await native.verify(index,meter,release);
  const saved=folder(release);
  const mask=read(path.join(saved,'shelter.webp'));
  const check=json(path.join(saved,'index.json'));
  assert.deepEqual(check,manifest(index,mask));
  assert.deepEqual(index.fields.map(f=>f.distanceMm),[19,264]);
  assert(index.fields.every(f=>f.weight>0&&f.weight<1));
  const stats=await sharp(mask).greyscale().stats();
  assert(stats.channels[0].min<150&&stats.channels[0].max>=250);
  const files=new Map();
  for(const [id,entry] of Object.entries(index.frames)){
    const bytes=read(path.join(saved,id+'.webp'));
    assert.equal(hash(bytes),entry.controls.webpSHA256,'Stale control '+id);
    assert.notEqual(entry.controls.webpSHA256,entry.webpSHA256);
    files.set(id,bytes);
  }
  assert.equal(new Set([...files.values()].map(hash)).size,36);
  assert.equal((await readings(meter,files)).trimEnd(),
    read(path.join(saved,'samples.js')).toString('utf8').replace(/\r/g,'').trimEnd());
  console.log('Verified 36 corresponding AO bypasses and the open-hemisphere study.');
}
module.exports={accept,verifyInput,print,verifyOutput,pack,verify};
