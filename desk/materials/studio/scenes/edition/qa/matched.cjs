#!/usr/bin/env node
'use strict';
// Pack only archived 18× dawn replays. The public check needs no Blender or private sources.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const S=require('../inspection/schema.cjs');
const {capture,load,pixels}=require('../inspection/bake.cjs');
const devices=require('../device.cjs');
const {planFor}=require('../runner.cjs');
const proofs=path.resolve(__dirname,'../../inventory/proofs');
const published=path.resolve(__dirname,'../inspection/frames');
const scratch=path.resolve(__dirname,'../../../.work/observatory-supervision');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const archive=json(path.join(proofs,'early.json'));
const stems={'star-glass':'glass-scale','reading-lamp':'lamp-hem',atlas:'atlas-tips'};
const jobs=S.jobs().filter(t=>t.frame==='0615-off'&&t.factor===18);
const budget={threads:6,samples:28};
const names=(task,tag='matched')=>[stems[task.subject]+'-early.webp',stems[task.subject]+'-'+tag+'.webp'];

function same(actual,expected){
  for(const [k,v] of Object.entries(expected))assert.deepEqual(actual[k],v,'Mismatched '+k);
}
function header(){
  const {images,settings,...rest}=archive;
  same(rest,{frame:'0615-off',workerSHA256:S.inputs().workerSHA256});
  same(settings,{samples:12,threads:4});
  return {...rest,settings:{...settings,...budget}};
}
function native(task,r,old,live){
  devices.same(r.device,live.device);
  r=devices.payload(r);
  live=devices.payload(live);
  const {geometrySHA256,...expected}=header();
  const {sourceSHA256,targetsSHA256}=expected;
  same(r,{...task,...expected,...budget,checkOnly:false});
  same(old,{samples:12,threads:4,settings:archive.settings,rgbSHA256:archive.images[names(task)[0]].rgbSHA256});
  assert.equal(r.sourceSHA256,S.hash(JSON.stringify(r.sources)));
  assert.equal(r.fixed.geometrySHA256,geometrySHA256);
  S.registration(task,r.registration,r.fixed);
  S.settings(r.settings,r.fixed,budget.threads,budget.samples);
  const {pngSHA256,rgbSHA256,fixed,sources}=r;
  assert.deepEqual(r,{...old,...budget,settings:{...old.settings,...budget},pngSHA256,rgbSHA256});
  // The newer room has different objects and source files. Its lighting, gate,
  // full projection probes, renderer and every other setting must be identical.
  const {pieces,vertices}=fixed;
  assert.deepEqual(fixed,{...live.fixed,pieces,vertices,geometrySHA256});
  assert.deepEqual(r,{...live,defaults:r.defaults,sources,sourceSHA256,targetsSHA256,fixed,pngSHA256,rgbSHA256});
  assert.notEqual(rgbSHA256,live.rgbSHA256);
}
function mean(a,b){
  assert(a.length>0&&a.length===b.length);
  let total=0;
  for(let i=0;i<a.length;i++)total+=Math.abs(a[i]-b[i]);
  return total/a.length;
}
async function compare(task,label,left,right){
  const [a,b]=await Promise.all([left,right].map(image=>sharp(image).raw().toBuffer()));
  console.log(task.subject,label,'mean absolute channel difference on a 0–255 scale',mean(a,b).toFixed(3));
}

async function inspect(index,tag,{pending,current,report=false}={}){
  const {images,...rest}=index;
  const device=tag==='matched-device'?devices.validate(index.device):undefined;
  assert.deepEqual(rest,{...header(),...(device?{device}:{})});
  assert.deepEqual(Object.keys(images).sort(),jobs.map(t=>names(t,tag)[1]).sort());
  if(current){
    devices.same(device,current.device);
    same(current,{settings:index.settings,renderer:index.renderer,buildHash:index.buildHash});
  }
  for(const task of jobs){
    const [early,name]=names(task,tag),before=archive.images[early],after=images[name];
    const {subject,factor,rect,width,height}=task;
    same(before,{subject,factor,rect,width,height});
    assert(before.maxErrorPx>=0&&before.maxErrorPx<.1);
    const {webpSHA256,rgbSHA256}=after;
    assert.deepEqual(after,{...before,webpSHA256,rgbSHA256});
    assert.notEqual(rgbSHA256,before.rgbSHA256);
    const original=fs.readFileSync(path.join(proofs,early));
    await pixels(original,before,'webp');
    const bytes=pending?pending.get(name):fs.readFileSync(path.join(proofs,name));
    assert.equal(bytes.toString('ascii',12,16),'VP8L','Expected lossless WebP');
    await pixels(bytes,after,'webp');
    if(report&&!device)await compare(task,'historical CPU 12 vs 28',original,bytes);
    if(current){
      const key=S.file(task),image=current.images[key];
      assert.equal(current.cameras[subject+'/18'].maxErrorPx,after.maxErrorPx);
      assert.notEqual(rgbSHA256,image.rgbSHA256);
      const latest=fs.readFileSync(path.join(published,key+'.webp'));
      await pixels(latest,image,'webp');
      if(report)await compare(task,(device?.backend??'CPU')+' earlier vs revised at 28',bytes,latest);
    }
  }
  return index;
}
async function check(cpu=json(path.join(proofs,'matched.json')),{report=false}={}){
  const file=path.join(published,'index.json');
  const current=fs.existsSync(file)?S.verify(json(file),json(path.resolve(__dirname,'../frames/index.json'))):null;
  if(report)console.log('Production source',current?.sourceSHA256??'(awaiting installation)');
  await inspect(cpu,'matched',{current:current?.device?null:current,report});
  const tagged=path.join(proofs,'matched-device.json');
  if(current?.device||fs.existsSync(tagged))
    return inspect(json(tagged),'matched-device',{current:current?.device?current:null,report});
  return cpu;
}
async function reference(task,guard,device){
  if(device)return load(task,budget,{...guard,device});
  // The printed CPU measurements are tied to the exact pre-device build.
  const sourceSHA256='46e4f0e192ba2f23960ccccf6bfc266e9199e6a4ced71bb81422d60fdbdfa178';
  const base=path.join(scratch,'matched-early',sourceSHA256.slice(0,12),S.file(task));
  const r=json(base+'.json'),png=fs.readFileSync(base+'.png');
  same(r,{...task,sourceSHA256,...budget});
  assert.equal(S.hash(JSON.stringify(r.sources)),sourceSHA256);
  await pixels(png,r,'png');
  return {r,png};
}

async function run(command){
  const bake=command==='bake-device',tag=command==='pack'?'matched':'matched-device';
  const work=path.join(scratch,tag==='matched'?'matched-early':tag);
  const device=bake?devices.select():tag==='matched-device'?
    devices.current(json(path.join(work,S.file(jobs[0])+'.json')).device):undefined;
  const guard={...S.inputs(),sourceSHA256:planFor(jobs[0].document,budget).sourceSHA256};
  const pending=new Map(),index={...header(),...(device?{device}:{}),images:{}};
  if(device)console.log('Production source',guard.sourceSHA256,device.backend,device.name);
  for(const task of jobs){
    const [early,name]=names(task,tag),stem=S.file(task);
    const old=json(path.join(scratch,'snapshot-2/zoom',stem+'.json'));
    const live=await reference(task,guard,device);
    devices.same(device,live.r.device);
    const validate=r=>native(task,r,old,live.r);
    const cache=async()=>{
      const r=json(path.join(work,stem+'.json'));
      validate(r);
      const png=fs.readFileSync(path.join(work,stem+'.png'));
      await pixels(png,r,'png');
      return {r,png};
    };
    if(bake){
      let result;
      try{result=await cache();}catch{
        result=await capture(task,{...budget,device},tag,validate);
      }
      console.log('Verified',stem,result.r.rgbSHA256);
      continue;
    }
    const {r,png}=await cache();
    const webp=await sharp(png).webp({lossless:true,effort:5}).toBuffer();
    if(!device)await compare(task,'historical CPU 12 vs 28',fs.readFileSync(path.join(proofs,early)),webp);
    await compare(task,(device?.backend??'CPU')+' earlier vs revised at 28',webp,live.png);
    pending.set(name,webp);
    index.images[name]={...archive.images[early],webpSHA256:S.hash(webp),rgbSHA256:r.rgbSHA256};
  }
  if(bake)return;
  // Validate the entire set in memory first. Never replace any existing proof.
  await inspect(index,tag,{pending});
  pending.set(tag+'.json',Buffer.from(JSON.stringify(index,null,2)+'\n'));
  for(const [name,bytes] of pending){
    const file=path.join(proofs,name);
    if(!fs.existsSync(file))continue;
    if(name===tag+'.json')assert.deepEqual(json(file),index);
    else assert(fs.readFileSync(file).equals(bytes),'Different existing proof '+name);
  }
  for(const [name,bytes] of pending){
    const file=path.join(proofs,name);
    if(!fs.existsSync(file))fs.writeFileSync(file,bytes,{flag:'wx'});
  }
  return inspect(json(path.join(proofs,tag+'.json')),tag);
}

if(require.main===module){
  const command=process.argv[2];
  if(process.argv.length!==3||!['pack','check','bake-device','pack-device'].includes(command))
    throw Error('node scenes/edition/qa/matched.cjs bake-device|pack-device|pack|check');
  (command==='check'?check(undefined,{report:true}):run(command)).then(index=>{
    if(index)for(const [name,r] of Object.entries(index.images))console.log(name,r.rgbSHA256);
  }).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={check,native,mean,inspect};
