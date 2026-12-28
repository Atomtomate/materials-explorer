#!/usr/bin/env node
'use strict';
// The same room clock drives both image sets. Bake can run independently.
// Pack joins the observations only after verifying every matching original.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {setTimeout:pause}=require('node:timers/promises');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const samples=require('../trial/sample.cjs');
const devices=require('./device.cjs');
const work=path.resolve(__dirname,'../../.work/star-edition');
const originalDir=path.resolve(__dirname,'../frames');
const destination=path.resolve(__dirname,'frames');
const ids=['star-glass','reading-lamp','atlas'];
const count=M.entries.length*2;
const digest=value=>crypto.createHash('sha256').update(value).digest('hex');
const json=obj=>JSON.stringify(obj,null,2)+'\n';
const stamp=obj=>digest(JSON.stringify(obj));
const hash=x=>assert.match(x||'',/^[a-f0-9]{64}$/,'Expected a SHA-256 digest');
const read=f=>fs.readFileSync(f);
const normal=f=>fs.readFileSync(f,'utf8').replace(/\r\n/g,'\n');
const usage='node scenes/edition/bake.cjs bake [--threads 6] [--limit N] [--fresh]\n'+
  'node scenes/edition/bake.cjs pack [--threads 6]\n'+
  'node scenes/edition/bake.cjs check [--sources]';

function parse([command,...args]){
  if((!command||command==='help'||command==='--help')&&!args.length)return {command:'help'};
  if(!['bake','pack','check'].includes(command))throw Error(usage);
  if(command==='check'&&args.length===1&&args[0]==='--sources')return {command,sources:true};
  const flags=new Set(),options={command,threads:6,limit:count,fresh:false};
  for(let i=0;i<args.length;i++){
    const flag=args[i];
    if(flags.has(flag)||command==='check')throw Error(usage);
    flags.add(flag);
    if(flag==='--threads'&&/^[1-8]$/.test(args[i+1]))options.threads=Number(args[++i]);
    else if(command==='bake'&&flag==='--fresh')options.fresh=true;
    else if(command==='bake'&&flag==='--limit'&&/^[1-9]\d*$/.test(args[i+1])&&+args[i+1]<=count)
      options.limit=Number(args[++i]);
    else throw Error(usage);
  }
  return options;
}

function shared(r){
  const keys=['sourceSHA256','sources','only','profile','width','samples','threads','encoder',
    'renderer','buildHash','libraries','defaults','fixed'];
  if(r.device)keys.push('device');
  return Object.fromEntries(keys.map(k=>[k,r[k]]));
}
function compare(ref,r){
  for(const [key,value] of Object.entries(ref))
    assert.deepEqual(r[key],value,'Mixed '+key+' at '+r.frame+'. Recheck study inputs. Use --fresh after changing the local renderer.');
}
function current(E,doc,threads,source){
  const plan=E.planFor(doc,{threads});
  assert.equal(plan.sourceSHA256,source,'A study changed during the batch. Restart with the same command.');
  return plan;
}
function transient(error){
  if(['EAGAIN','ENOMEM','EBUSY','ETIMEDOUT'].includes(error.code))return true;
  return /^Could not render /.test(error.message)&&
    (!/Traceback|SyntaxError|ImportError|AssertionError|ValueError|No such file/i.test(error.message)||
      /MemoryError|temporarily unavailable|resource busy/i.test(error.message));
}
// A forced exit can bypass the runner's finally block. This PID record is
// local to one Studio workspace. Never infer death from the age of a frame.
function resumeInterrupted(){
  const file=path.join(work,'render.lock');
  function inspect(){
    const s=fs.lstatSync(file,{bigint:true,throwIfNoEntry:false});
    if(!s)return;
    const unclear=()=>Error('Unverified edition lock left in place: '+file);
    if(!s.isFile()||s.nlink!==1n||!s.ino||s.size<1n||s.size>10n)throw unclear();
    const text=fs.readFileSync(file,'latin1'),pid=Number(text);
    if(text.length!==Number(s.size)||!Number.isInteger(pid)||pid<1||pid>0x7fffffff||String(pid)!==text)throw unclear();
    return {pid,dev:s.dev,ino:s.ino,changed:s.ctimeNs,created:s.birthtimeNs};
  }
  const owner=inspect();
  if(!owner)return;
  function confirmExit(){
    try{process.kill(owner.pid,0);}
    catch(e){if(e.code==='ESRCH')return;}
    throw Error('An edition worker may hold '+file+' (process '+owner.pid+').');
  }
  confirmExit();
  // Only one restart may retire this stale lock. A second restart that
  // arrives later must check the file again, even if a PID has been reused.
  const claim=file+'.recover-'+owner.pid;
  fs.mkdirSync(claim);
  try{
    confirmExit();
    assert.deepEqual(inspect(),owner,'The edition lock changed during recovery. Retry the bake.');
    fs.unlinkSync(file);
  }finally{fs.rmdirSync(claim);}
  console.warn('Recovered interrupted edition worker '+owner.pid+'.');
}
async function bake({threads=6,limit=count,fresh=false}={},E=require('./runner.cjs'),wait=pause){
  if(E===require('./runner.cjs'))resumeInterrupted();
  const list=E.all();
  assert.equal(list.length,count);
  const source=E.planFor(list[0],{threads}).sourceSHA256;
  const device=E.select();
  if(device)console.log('Pinned Cycles device',device.backend,device.name);
  let reference;
  for(const [i,doc] of list.slice(0,limit).entries()){
    const {frame}=M.resolve(doc);
    console.log(new Date().toISOString(),(i+1)+'/'+count,frame);
    let r;
    for(let attempt=0;attempt<2;attempt++){
      current(E,doc,threads,source);
      try{
        r=await E.render(doc,{threads,cache:!fresh,device});
        break;
      }catch(error){
        if(attempt||!transient(error))throw error;
        console.warn('Transient worker failure at '+frame+'. Retrying once in five seconds.');
        await wait(5000);
      }
    }
    E.verify(r,current(E,doc,threads,source));
    devices.same(r.device,device);
    reference??=shared(r);
    compare(reference,r);
    console.log('Verified',frame,r.rgbSHA256.slice(0,14),r.fixed.geometrySHA256.slice(0,14));
  }
  return reference;
}

// This key excludes the intentionally different meshes. Unchanged projection,
// landmark centres and image formation are required for an aligned comparison.
function registration(index){
  const {width,height,samples,fixed:f}=index;
  const {eyeMm,lensMm,shiftY,framing,seed,exposureEV,transform,look}=f;
  return stamp({camera:M.room.camera,width,height,samples,eyeMm,lensMm,shiftY,framing,seed,exposureEV,transform,look});
}
function pairWith(index){
  return {indexSHA256:digest(json(index)),sourceSHA256:index.sourceSHA256,
    geometrySHA256:index.fixed.geometrySHA256};
}
// Reconstruct each runner report from the shared manifest and its row.
// This also verifies the defaults and revision hashes without a Python install.
function reportDigest(index,frame,rig){
  const {document,pngSHA256,rgbSHA256,webpSHA256}=index.frames[frame];
  const {only,sources,sourceSHA256,profile,width,samples,threads,encoder,
    renderer,buildHash,libraries,defaults,fixed}=index;
  return stamp({document,room:M.room,frame,rig,only,sources,sourceSHA256,profile,width,samples,threads,
    encoder,...(index.device?{device:index.device}:{}),renderer,buildHash,libraries,defaults,fixed,pngSHA256,rgbSHA256,webpSHA256});
}
function verifyIndex(index,base=null){
  assert.equal(index.version,'nocturne.room-frames@1');
  assert.equal(index.scene,M.room.id);
  assert.deepEqual([index.width,index.height,index.samples],[1664,936,28]);
  assert.match(index.renderer,/^5\.2\./);
  hash(index.sourceSHA256);
  const f=index.fixed;
  hash(f.geometrySHA256);
  assert.equal(f.seed,M.room.seed);
  assert.equal(f.exposureEV,M.room.camera.exposureEV);
  assert.deepEqual(f.eyeMm,M.room.camera.eyeMm);
  assert.deepEqual([f.lensMm,f.shiftY,f.transform,f.look],[37.679424,-.1018242,'AgX','AgX - Medium High Contrast']);
  assert.deepEqual(Object.keys(f.framing).sort(),['atlas','bulb','cup','glass']);
  assert.deepEqual(Object.keys(f.contacts).sort(),
    ['Lamp foot','Left board','Magnifying glass','Right board','Saucer foot','Spun foot']);
  assert(Object.values(f.contacts).every(c=>c.points>0&&c.maxAbsGapMm>=0&&c.maxAbsGapMm<.005));
  assert(f.lampSaucerClearanceMm>0);
  if(!base){
    assert.equal(f.geometrySHA256,'b93df1f1992d716afe93c5d373b144f5a9873226e2f69676cc4bf851b4a4e934');
    assert.deepEqual([f.pieces,f.vertices],[1844,276516]);
  }else{
    assert.equal(index.edition,'studies');
    devices.required(index);
    assert.equal(index.name,M.room.title);
    assert.deepEqual(index.original,pairWith(base),'Original index or sources differ');
    assert.equal(index.registrationSHA256,registration(index),'Study camera or registration differs');
    assert.equal(index.registrationSHA256,registration(base),'Room registration differs from the original');
    assert.notEqual(f.geometrySHA256,base.fixed.geometrySHA256);
    assert.equal(index.renderer,base.renderer);
    assert.equal(index.profile,'final');
    assert(Number.isInteger(index.threads)&&index.threads>0&&index.threads<=8);
    assert(index.buildHash&&index.libraries.numpy&&index.libraries.Pillow);
    assert.deepEqual(index.only,ids);
    assert.deepEqual(Object.keys(index.defaults),ids);
    assert.deepEqual(Object.keys(index.sources.revisions),ids);
    assert.equal(index.sources.original,base.sourceSHA256);
    assert.equal(stamp(index.sources),index.sourceSHA256,'Source fingerprint mismatch');
    assert.deepEqual(index.encoder.options,{quality:93,effort:6,smartSubsample:true});
    for(const id of ids){
      const defaults=index.defaults[id],revision=index.sources.revisions[id];
      assert(defaults&&Object.keys(defaults).length&&Object.values(defaults).every(v=>v===null||typeof v!=='object'));
      hash(revision.files['study.py']);
      assert.equal(stamp(revision.files),revision.sha256,id+' input hashes disagree');
    }
    hash(index.samplesSHA256);
  }
  const frames=index.frames;
  assert.equal(Object.keys(frames).length,count,'Incomplete clock');
  for(const {time} of M.entries){
    const automatic=M.resolve(M.create(time)).frame;
    for(const power of ['off','on']){
      const {frame}=M.resolve(M.create(time,power));
      const data=frames[frame];
      assert(data,'Missing '+frame);
      assert.deepEqual(data.document,M.create(time,frame===automatic?'auto':power),frame+' document');
      const resolved=M.resolve(data.document);
      assert.equal(data.rigSHA256,digest(json(resolved.rig)),frame+' lighting mismatch');
      hash(data.rgbSHA256);
      hash(data.webpSHA256);
      if(base){
        hash(data.pngSHA256);
        hash(data.reportSHA256);
        assert.equal(data.reportSHA256,reportDigest(index,frame,resolved.rig),'Report differs at '+frame);
        assert.equal(data.rigSHA256,base.frames[frame].rigSHA256);
        assert.notEqual(data.webpSHA256,base.frames[frame].webpSHA256,'Unchanged original at '+frame);
      }
    }
  }
  for(const field of ['webpSHA256','rgbSHA256'])
    assert.equal(new Set(Object.values(frames).map(f=>f[field])).size,count,'Repeated '+field);
}

// Reuse the exact sampler of the original set, including patch positions,
// sRGB linearization and decimal precision. Never execute a file being checked.
async function sampleScript(packed,studies){
  const script=await samples.script(packed);
  if(!studies)return script;
  assert(script.includes('globalThis.StarGlassSamples=data'));
  return script.replace('node scenes/cli.cjs pack','node scenes/edition/bake.cjs pack')
    .replace('globalThis.StarGlassSamples=data','globalThis.StarGlassStudySamples=data');
}
async function inspect(dir,base=null){
  const index=JSON.parse(read(path.join(dir,'index.json')));
  verifyIndex(index,base);
  assert.deepEqual(fs.readdirSync(dir).filter(file=>file.endsWith('.webp')).sort(),
    Object.keys(index.frames).map(f=>f+'.webp').sort(),'Expected exactly the registered frames');
  const packed=new Map();
  for(const [name,frame] of Object.entries(index.frames)){
    // verifyIndex already established the exact set of 36 local stems.
    const bytes=read(path.join(dir,name+'.webp'));
    assert.equal(digest(bytes),frame.webpSHA256,'Wrong WebP at '+name);
    const meta=await sharp(bytes).metadata();
    assert.equal(meta.format,'webp');
    assert.deepEqual([meta.width,meta.height],[index.width,index.height]);
    assert(!meta.exif&&!meta.xmp&&!meta.iptc);
    packed.set(name,bytes);
  }
  const bytes=normal(path.join(dir,'samples.js'));
  assert.equal(bytes,await sampleScript(packed,!!base),'Display samples differ from the encoded frames');
  if(base)assert.equal(digest(bytes),index.samplesSHA256,'Sample script digest differs');
  return index;
}
// An internally consistent image set may predate a study edit. Compare each
// recorded input on disk without requiring prepared maps or importing Blender.
function checkStudies(index,home=path.resolve(__dirname,'../studies')){
  for(const id of ids){
    const folder=path.join(home,id.replaceAll('-','_'));
    for(const [name,expected] of Object.entries(index.sources.revisions[id].files)){
      const parts=name.split('/');
      assert(parts.every(part=>/^[\w-][\w.-]*$/.test(part)),'Invalid study input name');
      let file=folder;
      for(const part of parts){
        assert(fs.lstatSync(file,{throwIfNoEntry:false})?.isDirectory(),'Missing study folder for '+id);
        file=path.join(file,part);
      }
      assert(fs.lstatSync(file,{throwIfNoEntry:false})?.isFile(),'Missing study input '+id+'/'+name);
      const data=/\.(py|cjs|js|json)$/.test(name)?normal(file):read(file);
      assert.equal(digest(data),expected,'Changed study input '+id+'/'+name+'. Check the recorded edition before reusing its frames.');
    }
  }
}
async function check({sources=false}={}){
  const baseline=await inspect(originalDir);
  const index=await inspect(destination,baseline);
  checkStudies(index);
  if(sources){
    const plan=require('./runner.cjs').planFor(M.create(),{threads:index.threads});
    assert.equal(plan.sourceSHA256,index.sourceSHA256,'Current renderer, stock or study inputs differ from this edition.');
  }
  return index;
}

async function prepare(base,threads,E=require('./runner.cjs')){
  verifyIndex(base);
  const docs=E.all(),opts={threads};
  assert.equal(docs.length,count);
  const first=E.planFor(docs[0],opts);
  assert.equal(first.sources.original,base.sourceSHA256,'Original frame set is stale');
  const source=first.sourceSHA256;
  const packed=new Map(),frames={};
  let reference;
  for(const doc of docs){
    const plan=current(E,doc,threads,source),prefix=E.stem(doc,opts);
    const r=await E.readCache(prefix,plan,false);
    if(r.device)devices.current(r.device);
    reference??=shared(r);
    compare(reference,r);
    const bytes=read(prefix+'.webp');
    assert.equal(digest(bytes),r.webpSHA256,'Changed display frame at '+r.frame);
    assert.equal(base.frames[r.frame].rigSHA256,digest(json(r.rig)),r.frame+' uses a different rig');
    packed.set(r.frame,bytes);
    frames[r.frame]={document:r.document,rigSHA256:digest(json(r.rig)),pngSHA256:r.pngSHA256,
      rgbSHA256:r.rgbSHA256,webpSHA256:r.webpSHA256,reportSHA256:r.reportSHA256};
  }
  assert.equal(packed.size,count);
  const script=await sampleScript(packed,true);
  const index={version:base.version,edition:'studies',scene:M.room.id,name:M.room.title,...reference,
    height:base.height,original:pairWith(base),registrationSHA256:registration(base),samplesSHA256:digest(script),frames};
  current(E,docs[0],threads,source);
  verifyIndex(index,base);
  return {index,packed,script};
}

async function pack({threads=6}={}){
  const E=require('./runner.cjs');
  const base=await inspect(originalDir);
  const {index,packed,script}=await prepare(base,threads,E);
  fs.mkdirSync(work,{recursive:true});
  const staging=fs.mkdtempSync(path.join(work,'pack-'));
  const next=path.join(staging,'next'),previous=path.join(staging,'previous');
  fs.mkdirSync(next);
  for(const [frame,bytes] of packed)fs.writeFileSync(path.join(next,frame+'.webp'),bytes);
  fs.writeFileSync(path.join(next,'samples.js'),script);
  fs.writeFileSync(path.join(next,'index.json'),json(index));
  await inspect(next,base);
  // Recheck both conditions immediately before swapping the complete directory.
  assert.deepEqual(await inspect(originalDir),base,'Original frames changed during packing');
  current(E,M.create(),threads,index.sourceSHA256);
  const exists=fs.existsSync(destination);
  if(exists){
    const allowed=new Set(fs.readdirSync(next));
    assert(fs.lstatSync(destination).isDirectory()&&
      fs.readdirSync(destination,{withFileTypes:true}).every(item=>item.isFile()&&allowed.has(item.name)),
      'The destination contains unrelated files. No images were replaced.');
    fs.renameSync(destination,previous);
  }
  try{fs.renameSync(next,destination);}
  catch(error){
    if(exists)fs.renameSync(previous,destination);
    throw error;
  }
  if(exists)console.log('Previous edition retained in',previous);
  else fs.rmdirSync(staging);
  return index;
}
async function main(args){
  const options=parse(args);
  if(options.command==='help')return console.log(usage);
  if(options.command==='bake')return bake(options);
  const index=options.command==='pack'?await pack(options):await check(options);
  if(options.sources)console.log('Verified current renderer, prepared stock and study sources.');
  console.log(options.command==='pack'?'Installed':'Verified',Object.keys(index.frames).length,
    'study frames, paired originals and five brightness samples per frame.',index.sourceSHA256);
}
if(require.main===module)main(process.argv.slice(2)).catch(error=>{console.error(error.message);process.exitCode=1;});
module.exports={parse,bake,pack,check,checkStudies,inspect,prepare,verifyIndex,registration,pairWith,sampleScript};
