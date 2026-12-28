#!/usr/bin/env node
'use strict';
// Read the stored ZIP entries emitted by export.cjs (cabinet) and
// scene-export.cjs (instrument and Station). No entry becomes a filesystem
// path and no archive data is decompressed on disk.
const fs=require('node:fs');
const {isDeepStrictEqual:same}=require('node:util');
const {crc32}=require('node:zlib');
const sharp=require('sharp');
const C=require('./design.js');
const Studio=require('./runtime.js');
const pack=require('./previews.js');
const {address,digest,fail,sha,source,build}=require('./store.cjs');

const MiB=1024*1024;
const cameraNames=[...new Set([...Object.keys(C.catalog.views),'full','gauge','movement','lamp'])];
const limits=new Map([
  ['design.json',65536],['recipe.json',65536],['manifest.json',256*1024],['README.md',16384],
  ...cameraNames.map(name=>['views/'+name+'.webp',16*MiB])
]);
function check(ok,path,code='MANIFEST') {
  if(!ok) fail(code,'Package check failed at '+path+'.',path);
}
function shape(obj,names,path) {
  check(obj&&typeof obj==='object'&&!Array.isArray(obj)&&same(Object.keys(obj).sort(),[...names].sort()),path);
}
function read(file,max=100*MiB) {
  const fd=fs.openSync(file,'r');
  try {
    const stat=fs.fstatSync(fd);
    check(stat.isFile()&&stat.size>=22&&stat.size<=max,'archive size','SIZE');
    const data=Buffer.alloc(stat.size);
    for(let i=0;i<data.length;) {
      const n=fs.readSync(fd,data,i,data.length-i);
      check(n,'archive length','ZIP');
      i+=n;
    }
    return data;
  } finally {fs.closeSync(fd);}
}

function records(data) {
  const u16=i=>data.readUInt16LE(i),u32=i=>data.readUInt32LE(i);
  const end=data.length-22,central=u32(end+16),count=u16(end+10);
  check(u32(end)===0x06054b50&&u32(end+4)===0&&u16(end+8)===count&&u16(end+20)===0&&
    count>=5&&count<=limits.size&&central+u32(end+12)===end,'central directory','ZIP');
  const files=new Map();
  let local=0,pos=central;
  for(let i=0;i<count;i++) {
    // All headers are contiguous. Flags, method, extras, comments and disks are zero.
    check(pos+46<=end&&u32(pos)===0x02014b50&&u32(pos+8)===0&&u32(pos+30)===0&&
      u16(pos+34)===0&&u32(pos+38)===0&&u32(pos+42)===local,'central record '+i,'ZIP');
    const size=u32(pos+20),n=u16(pos+28);
    check(n<=64&&pos+46+n<=end&&size===u32(pos+24),'stored entry '+i,'ZIP');
    const name=data.toString('latin1',pos+46,pos+46+n);
    check(limits.has(name)&&!files.has(name)&&size>0&&size<=limits.get(name),'entry '+i,'ENTRY');
    const start=local+30+n;
    check(start+size<=central&&u32(local)===0x04034b50&&
      data.subarray(local+4,local+30).equals(data.subarray(pos+6,pos+32))&&
      data.toString('latin1',local+30,start)===name,name,'ZIP');
    const payload=data.subarray(start,start+size);
    check(crc32(payload)===u32(pos+16),name,'CRC');
    files.set(name,payload);
    pos+=46+n;
    local=start+size;
  }
  check(pos===end&&local===central,'entry boundaries','ZIP');
  for(const name of ['design.json','recipe.json','manifest.json','README.md']) check(files.has(name),name,'ENTRY');
  return files;
}

function json(data,file) {
  let text;
  try {text=new TextDecoder('utf-8',{fatal:true}).decode(data);}
  catch {fail('ENCODING','A package entry is not UTF-8 text.',file);}
  return C.parse(text);
}
function checkReadme(files,settings,readme,local,exporter) {
  // Older v1 writers used an inline JSON argument, sometimes without views.
  // Accept that exact template only when the recorded writer differs.
  const text=files.get('README.md');
  const earlier=local.changed.includes(exporter)||local.missing.includes(exporter);
  check((settings.views&&text.equals(Buffer.from(readme(settings))))||
    (earlier&&text.equals(Buffer.from(readme(settings,true)))),'README.md');
}
function hash(value,path) {
  check(typeof value==='string'&&/^[0-9a-f]{64}$/.test(value),path,'DIGEST');
}
async function inspectImage(data,entry,settings) {
  check(entry.sha256===sha(data),entry.file,'DIGEST');
  check(data.length>=12&&data.toString('latin1',0,4)==='RIFF'&&data.readUInt32LE(4)===data.length-8&&
    data.toString('latin1',8,12)==='WEBP',entry.file,'IMAGE');
  try {
    const image=sharp(data,{limitInputPixels:settings.width*settings.height,failOn:'warning'});
    const info=await image.metadata();
    check(info.format==='webp'&&info.width===settings.width&&info.height===settings.height&&
      (info.pages??1)===1,entry.file,'IMAGE');
    // Decode the pixels too. A valid header alone does not establish a readable frame.
    await image.raw().toBuffer();
  } catch {
    fail('IMAGE','Unreadable WebP or unexpected dimensions.',entry.file);
  }
}

// Cabinet provenance compares project-owned paths. Changed inputs can
// disable the projection and key checks, which are listed in local.skipped.
function provenance({provenance:p,renderer,values}) {
  const local={changed:[],missing:[],skipped:[]};
  function compare(file,expected) {
    hash(expected,file);
    const actual=source(file,true);
    if(!actual) local.missing.push(file);
    else if(actual!==expected) local.changed.push(file);
    return actual===expected;
  }
  shape(p,['catalog','schema','font','code','materials'],'provenance');
  const files={
    catalog:'composer/catalog.json',schema:'composer/schema.json',
    font:'../../../assets/fonts/eb-garamond-latin-wght-normal.woff2',materials:'catalog/manifest.json'
  };
  const exact={};
  for(const [key,file] of Object.entries(files)) {
    check(p[key]?.file===file,'provenance/'+key);
    exact[key]=compare(file,p[key].sha256);
  }
  const modules=['design.js','runtime.js','renderer.cjs','lettering.cjs','export.cjs','pnpm-lock.yaml'];
  // Early v1 exports predate the separate worker.
  if(p.code&&Object.hasOwn(p.code,'composer/worker.py')) modules.push('worker.py');
  else local.skipped.push('worker.py provenance');
  shape(p.code,modules.map(name=>'composer/'+name),'provenance/code');
  for(const name of modules) exact[name]=compare('composer/'+name,p.code['composer/'+name]);

  const {materials:m}=p;
  check(m.guide==='catalog/README.md'&&same(m.selected,['service','skin',values['frame.wood']])&&
    Array.isArray(m.records)&&m.records.length<=128,'provenance/materials');
  const index=new Map(m.records.map(r=>[r.id,r]));
  const required=new Set(m.selected);
  for(const id of required) {
    const record=index.get(id);
    check(typeof id==='string'&&record?.source&&record.license&&record.title&&
      Array.isArray(record.inputs??[]),'provenance/materials/records');
    for(const input of record.inputs||[]) required.add(input);
  }
  check(required.size===m.records.length,'provenance/materials/records');
  if(exact.materials) {
    const expected=require('../catalog/manifest.json').filter(a=>required.has(a.id))
      .map(({id,title,source,license,licenseURL,url,inputs})=>({id,title,source,license,licenseURL,url,inputs}));
    check(same(JSON.parse(JSON.stringify(expected)),m.records),'provenance/materials/records');
  } else local.skipped.push('material record comparison');

  const current=build(pack.build,renderer.device);
  shape(renderer,Object.keys(current),'renderer');
  shape(renderer.files,Object.keys(current.files),'renderer/files');
  for(const file of Object.keys(current.files)) compare(file,renderer.files[file]);
  shape(renderer.output,Object.keys(current.output),'renderer/output');
  check(renderer.engine==='Blender Cycles'&&require('./cycles.cjs').labels.includes(renderer.device)&&
    Number.isInteger(renderer.threads)&&renderer.threads>0&&typeof renderer.bpy==='string'&&
    Object.values(renderer.output).every(v=>typeof v==='string'&&v.length>0),'renderer');
  for(const k of ['engine','device','threads','bpy','output']) {
    if(!same(renderer[k],current[k])) local.changed.push('renderer/'+k);
  }
  const projection=exact['design.js']&&exact['runtime.js'];
  const keys=projection&&exact['renderer.cjs'];
  if(!projection) local.skipped.push('projected labels and cameras');
  if(!keys) local.skipped.push('render and label keys');
  const signature=digest([p.font.sha256,p.code['composer/lettering.cjs'],p.code['composer/pnpm-lock.yaml']]);
  return {local,projection,keys,signature};
}

function cachedRaw(entry) {
  // Only inspect a cache record reached by the independently verified render key.
  // Missing or stale local cache data cannot invalidate the contents of the ZIP.
  try {
    const ref=address('cache/'+entry.renderKey+'.json');
    if(!fs.lstatSync(ref).isFile()) return false;
    const info=json(read(ref,4096));
    if(info.key!==entry.renderKey||info.sha256!==entry.rawSha256) return false;
    const image=address('artifacts/'+info.sha256+'.webp');
    return fs.lstatSync(image).isFile()&&sha(read(image,16*MiB))===info.sha256;
  } catch {return false;}
}
function cameraAndLabels(entry) {
  function vector(v,n) {
    return Array.isArray(v)&&v.length===n&&v.every(Number.isFinite);
  }
  const {camera,labels}=entry;
  check(vector(camera?.center,3)&&vector(camera.size,2)&&vector(camera.slope,2),entry.file+'/camera');
  check(Array.isArray(labels)&&labels.length<=2&&labels.every(l=>
    ['dial.label','plaque.label'].includes(l.key)&&typeof l.text==='string'&&
    [l.x,l.y,l.width,l.size].every(Number.isFinite)&&typeof l.color==='string'),entry.file+'/labels');
}

async function verify(file) {
  const data=read(file),files=records(data);
  const design=json(files.get('design.json'),'design.json'),recipe=json(files.get('recipe.json'),'recipe.json');
  const archive={data,files,design,parse:json,check,shape,inspectImage,checkReadme};
  // Both scene verifiers report source drift in local, but still require
  // current code to reproduce the design and recipe bytes, render keys and
  // manifest. The README must match a supported template (see checkReadme).
  if(design?.model==='nocturne.station@1'){
    return require('./station.cjs').E.verify(archive);
  }
  if(design?.model==='nocturne.scene@1'){
    return require('./scene-export.cjs').verify(archive);
  }
  const {spec,values,sources}=C.resolve(design);
  check(same(design,spec),'design.json');
  const changes=Object.fromEntries(C.keys.filter(k=>C.catalog.axes[k].group==='Surface')
    .map(k=>[k,spec.values[k]]));
  check(same(recipe,C.recipe('Cabinet materials',changes)),'recipe.json');
  const m=json(files.get('manifest.json'),'manifest.json');
  shape(m,['format','model','design','recipe','values','sources','settings','renderer','views','provenance'],'manifest');
  check(m.format==='nocturne.package@1'&&m.model===spec.model,'model');
  for(const name of ['design','recipe']) {
    const file=name+'.json';
    check(same(m[name],{file,sha256:sha(files.get(file))}),file,'DIGEST');
  }
  check(same(m.values,values)&&same(m.sources,sources),'resolved values');
  const {quality,width,views}=m.settings||{};
  const settings=Studio.settings({quality,width,...(views===undefined?{}:{views})});
  check(same(settings,m.settings),'settings');
  const current=values['scene.view'];
  const {views:names=[current],...frameSettings}=settings;
  check(Array.isArray(m.views)&&m.views.length===names.length,'view count');
  check(same([...files.keys()],['design.json','recipe.json',...names.map(n=>'views/'+n+'.webp'),
    'manifest.json','README.md']),'entry order','ENTRY');

  const {local,projection,keys,signature}=provenance(m);
  checkReadme(files,settings,require('./export.cjs').readme,local,'composer/export.cjs');
  const rawVerified=[];
  for(const [i,name] of names.entries()) {
    const entry=m.views[i],file='views/'+name+'.webp';
    shape(entry,['view','file','sha256','key','renderKey','rawSha256','camera','labels'],file);
    check(entry.view===name&&entry.file===file,file);
    for(const k of ['renderKey','key','rawSha256']) hash(entry[k],file+'/'+k);
    const input=name===current?spec:C.patch(spec,{'scene.view':name});
    cameraAndLabels(entry);
    if(projection) {
      check(same(entry.camera,C.resolve(input).camera),file+'/camera');
      check(same(entry.labels,Studio.labels(input)),file+'/labels');
    }
    if(keys) {
      const {renderKey,labelKey}=require('./renderer.cjs');
      check(entry.renderKey===renderKey(input,frameSettings,m.renderer),file+'/renderKey');
      check(entry.key===labelKey(entry.renderKey,entry.labels,signature),file+'/key');
    }
    await inspectImage(files.get(file),entry,settings);
    // Raw frames are not archived. For unlettered views the WebP is the raw
    // frame. Otherwise compare with a matching published preview or local cache.
    const plate=keys&&same(m.renderer,pack.build)&&Studio.bundled(input,{quality,width});
    if(!entry.labels.length||plate) {
      check(entry.rawSha256===(!entry.labels.length?entry.sha256:plate.sha256),file+'/rawSha256');
      rawVerified.push(name);
    } else if(keys&&cachedRaw(entry)) rawVerified.push(name);
  }
  return {ok:true,model:spec.model,sha256:sha(data),key:digest(m),settings,views:names,rawVerified,local};
}
module.exports={verify};

if(require.main===module) {
  const run=async()=>{
    if(process.argv.length!==3) fail('ARGUMENTS','Use node verify.cjs FILE.zip.');
    return verify(process.argv[2]);
  };
  run().then(result=>console.log(JSON.stringify(result))).catch(error=>{
    const {issue}=require('./operations.cjs');
    console.error(JSON.stringify({ok:false,error:issue(error)}));
    process.exitCode=error.issue?2:1;
  });
}
