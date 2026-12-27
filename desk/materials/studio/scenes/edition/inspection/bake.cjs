#!/usr/bin/env node
'use strict';
// Usage from Studio. A short bake can be resumed with exactly the same sources.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const S=require('./schema.cjs');
const E=require('../runner.cjs');
const devices=require('../device.cjs');
const studio=path.resolve(__dirname,'../../..');
const work=path.join(studio,'.work/observatory-supervision/zoom');
const destination=path.join(__dirname,'frames');
const usage='node scenes/edition/inspection/bake.cjs bake [--threads 6] [--samples 28] [--limit N] [--fresh]\n'+
  'node scenes/edition/inspection/bake.cjs pack [--threads 6]\n'+
  'node scenes/edition/inspection/bake.cjs check';
const json=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const jobs=S.jobs();

function parse([command,...args]){
  if((!command||command==='help'||command==='--help')&&!args.length)return {command:'help'};
  if(!['bake','pack','check'].includes(command))throw Error(usage);
  const flags=new Set(),opts={command,threads:6,samples:28,limit:jobs.length,fresh:false};
  for(let i=0;i<args.length;i++){
    const flag=args[i],v=args[i+1];
    if(flags.has(flag)||command==='check')throw Error(usage);
    flags.add(flag);
    if(flag==='--threads'&&/^[1-8]$/.test(v)){opts.threads=Number(v);i++;}
    else if(command==='bake'&&flag==='--fresh')opts.fresh=true;
    else if(command==='bake'&&['--limit','--samples'].includes(flag)&&/^[1-9]\d*$/.test(v)&&
      Number(v)<=(flag==='--limit'?jobs.length:4096)){opts[flag.slice(2)]=Number(v);i++;}
    else throw Error(usage);
  }
  return opts;
}
function matches(r,expected){
  for(const [key,value] of Object.entries(expected))assert.deepEqual(r[key],value,'Mismatched '+key);
}
async function capture(task,{threads,samples,device},kind,validate){
  const {subject,factor,frame}=task;
  assert(['zoom','matched-device'].includes(kind));
  assert(jobs.some(j=>j.subject===subject&&j.frame===frame&&j.factor===factor));
  devices.current(device);
  const dir=path.join(path.dirname(work),kind),final=path.join(dir,S.file(task));
  fs.mkdirSync(path.dirname(final),{recursive:true});
  const pending=fs.mkdtempSync(path.join(dir,'pending-')),stem=path.join(pending,S.file(task));
  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',PYTHONHASHSEED:'0',
    PYTHONPATH:[studio,path.join(studio,'.work','blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:dir,TMP:dir,BLENDER_USER_RESOURCES:path.join(dir,'user')};
  try{
    const args=kind==='zoom'?[subject,String(factor),frame,'--threads',String(threads),'--samples',String(samples)]:[subject];
    const run=spawnSync(python,[...devices.flags(env,device),'-m','scenes.edition.inspection.capture',
      kind,path.basename(pending),...args],{cwd:studio,env,windowsHide:true,encoding:'utf8',maxBuffer:8*1024*1024});
    if(run.error)throw run.error;
    if(run.status!==0)throw Error('Inspection failed for '+S.file(task)+'\n'+run.stdout.slice(-600)+'\n'+run.stderr.slice(-2600));
    devices.confirm(run.stdout,device,run.stderr);
    const r=devices.seal(json(stem+'.json'),device);
    validate(r);
    const png=fs.readFileSync(stem+'.png');
    await pixels(png,r,'png');
    fs.writeFileSync(stem+'.json',JSON.stringify(r,null,2)+'\n');
    const files=['.png','.json'];
    devices.protect(final,files,device);
    for(const ext of files)fs.renameSync(stem+ext,final+ext);
    return {r,png};
  }finally{fs.rmSync(pending,{recursive:true,force:true});}
}
async function pixels(bytes,r,format){
  assert.equal(S.hash(bytes),r[format+'SHA256'],'Changed '+format+' file');
  const image=sharp(bytes),meta=await image.metadata();
  assert.deepEqual([meta.format,meta.width,meta.height,meta.channels],[format,r.width,r.height,3]);
  assert(!meta.exif&&!meta.xmp&&!meta.iptc);
  assert.equal(S.hash(await image.raw().toBuffer()),r.rgbSHA256,'Changed RGB values');
}
function validate(task,{threads,samples},guard,r){
  const {sources,sourceSHA256,room,rig}=E.planFor(task.document,{threads});
  matches(r,{...task,...guard,threads,samples,checkOnly:false,sources,room,rig});
  if(r.device)devices.verifyReport(r);
  else devices.required(r);
  assert.equal(guard.sourceSHA256,sourceSHA256,'The room changed during the batch');
  S.registration(task,r.registration,r.fixed);
  S.settings(r.settings,r.fixed,threads,samples);
}
async function load(task,opts,guard){
  const prefix=path.join(work,S.file(task)),r=json(prefix+'.json');
  validate(task,opts,guard,r);
  const png=fs.readFileSync(prefix+'.png');
  await pixels(png,r,'png');
  return {r,png};
}
function stamp({threads,device}){
  return {...S.inputs(),sourceSHA256:E.planFor(jobs[0].document,{threads}).sourceSHA256,
    ...(device?{device:devices.current(device)}:{})};
}
function shared({renderer,buildHash,libraries,defaults,fixed,settings}){
  return {renderer,buildHash,libraries,defaults,fixed,settings};
}
async function bake(opts){
  fs.mkdirSync(work,{recursive:true});
  opts={...opts,device:devices.select()};
  console.log('Pinned Cycles device',opts.device.backend,opts.device.name);
  const first=stamp(opts);
  let reference;
  for(const [i,task] of jobs.slice(0,opts.limit).entries()){
    assert.deepEqual(stamp(opts),first,'The room changed. Resume with the same command.');
    const stem=S.file(task);
    console.log(new Date().toISOString(),(i+1)+'/'+jobs.length,stem);
    let result;
    if(!opts.fresh&&fs.existsSync(path.join(work,stem+'.json'))){
      try{result=await load(task,opts,first);}catch(e){console.warn('Refreshing',stem,e.message.slice(0,100));}
    }
    if(!result){
      result=await capture(task,opts,'zoom',r=>validate(task,opts,first,r));
    }
    const {r}=result;
    reference??=shared(r);
    matches(r,reference);
    console.log('Verified',stem,r.rgbSHA256.slice(0,14),r.registration.maxErrorPx.toFixed(5),'px');
  }
  assert.deepEqual(stamp(opts),first);
}

async function inspect(dir,room){
  const index=S.verify(json(path.join(dir,'index.json')),room);
  const list=fs.readdirSync(dir,{recursive:true,withFileTypes:true});
  assert(list.every(e=>e.isFile()||e.isDirectory()));
  const files=list.map(e=>path.relative(dir,path.join(e.parentPath,e.name)).split(path.sep).join('/')).sort();
  assert.deepEqual(files,['index.json',...S.subjects,...jobs.map(t=>S.file(t)+'.webp')].sort());
  for(const task of jobs){
    const stem=S.file(task);
    await pixels(fs.readFileSync(path.join(dir,stem+'.webp')),index.images[stem],'webp');
  }
  return index;
}
async function pack(opts,room){
  opts={...opts,device:room.device};
  const guard=stamp(opts);
  assert.equal(guard.sourceSHA256,room.sourceSHA256,'Rebuild the room with the same studies first');
  const images={},cameras={},settings={};
  const {renderer,buildHash,libraries,defaults,fixed}=room;
  const census=json(path.resolve(work,'../geometry-live.json'));
  matches(census,{mode:'live',sourceSHA256:guard.sourceSHA256,fixed,settings:defaults});
  const index={version:'nocturne.inspections@1',...guard,geometrySHA256:fixed.geometrySHA256,
    renderer,buildHash,libraries,settings,cameras,images,scale:census.scale};
  const staging=fs.mkdtempSync(path.join(work,'pack-'));
  const next=path.join(staging,'next'),previous=path.join(staging,'previous');
  for(const id of S.subjects)fs.mkdirSync(path.join(next,id),{recursive:true});
  for(const task of jobs){
    const stem=S.file(task),key=task.subject+'/'+task.factor;
    const {r,png}=await load(task,opts,guard),base=room.frames[task.frame];
    matches(r,{renderer,buildHash,libraries,defaults,fixed});
    if(!Object.keys(settings).length)Object.assign(settings,r.settings);
    assert.deepEqual(r.settings,settings);
    cameras[key]??=r.registration;
    assert.deepEqual(r.registration,cameras[key]);
    const webp=await sharp(png).webp({lossless:true,effort:5}).toBuffer();
    const {width,height,pngSHA256,rgbSHA256}=r;
    images[stem]={width,height,rigSHA256:base.rigSHA256,roomSHA256:base.webpSHA256,
      pngSHA256,rgbSHA256,webpSHA256:S.hash(webp)};
    fs.writeFileSync(path.join(next,stem+'.webp'),webp);
  }
  fs.writeFileSync(path.join(next,'index.json'),JSON.stringify(index,null,2)+'\n');
  await inspect(next,room);
  assert.deepEqual(stamp(opts),guard,'An input changed while packing');
  assert.deepEqual(json(path.join(__dirname,'../frames/index.json')),room);
  const exists=fs.existsSync(destination);
  if(exists){
    assert(fs.lstatSync(destination).isDirectory());
    const allowed=new Set(fs.readdirSync(next,{recursive:true}));
    for(const entry of fs.readdirSync(destination,{recursive:true,withFileTypes:true}))
      assert((entry.isFile()||entry.isDirectory())&&allowed.has(path.relative(destination,path.join(entry.parentPath,entry.name))),
        'The inspection folder contains unrelated files');
    fs.renameSync(destination,previous);
  }
  try{fs.renameSync(next,destination);}catch(e){if(exists)fs.renameSync(previous,destination);throw e;}
  if(exists)console.log('Previous inspection retained in',previous);
  else fs.rmdirSync(staging);
  return index;
}
async function main(args){
  const opts=parse(args);
  if(opts.command==='help')return console.log(usage);
  if(opts.command==='bake')return bake(opts);
  const room=await require('../bake.cjs').check();
  const index=opts.command==='pack'?await pack(opts,room):await inspect(destination,room);
  console.log(opts.command==='pack'?'Installed':'Verified',Object.keys(index.images).length,
    'lossless inspections against two room lights.',index.geometrySHA256);
}
if(require.main===module)main(process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
module.exports={parse,pixels,inspect,bake,pack,load,capture};
