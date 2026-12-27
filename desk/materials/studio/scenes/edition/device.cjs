'use strict';
// A device identifies a render, independently of the geometry and Mood document.
// Reading old proofs or checking a published set must never probe the host.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {isDeepStrictEqual}=require('node:util');
const cycles=require('../../composer/cycles.cjs');
const root=path.resolve(__dirname,'../..');
const sha=data=>crypto.createHash('sha256').update(data).digest('hex');
const source=file=>sha(fs.readFileSync(path.join(root,file),'utf8').replace(/\r\n/g,'\n'));
const historic=new Set([
  'ca624685192acb63dd62dee7e5e9204600c53c7b6d75f5f09808a878dc2b7684',
  '153bc31afc274a29e0832fa6827aed409aedf13d8bb088f64960ac473e87a9c5'
]);

function drivers(){
  const files=['composer/cycles.cjs','scenes/edition/device.cjs','scenes/edition/inspection/capture.py'];
  return {helperSHA256:source('cycles_device.py'),launcherSHA256:sha(JSON.stringify(files.map(source)))};
}
function validate(device){
  const {backend,name,helperSHA256,launcherSHA256}=device??{};
  assert(cycles.labels.includes(backend)&&typeof name==='string'&&name.trim(),'Invalid Cycles device');
  assert.equal(backend==='CPU',name==='CPU','Inconsistent Cycles device');
  for(const key of [helperSHA256,launcherSHA256])assert.match(key||'',/^[a-f0-9]{64}$/);
  assert.deepEqual(device,{backend,name,helperSHA256,launcherSHA256});
  return device;
}
function same(a,b){
  if(a===undefined&&b===undefined)return; // Two historical CPU receipts.
  validate(a);
  validate(b);
  assert.deepEqual(a,b,'Mixed Cycles devices or drivers');
}
function required(record){
  if(record.device===undefined)
    assert(historic.has(record.sources?.runner),'Missing device evidence for this runner');
  else validate(record.device);
}
function current(device){
  const {backend,name}=validate(device);
  same(device,{backend,name,...drivers()});
  return device;
}
function select(){
  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const driver=drivers();
  const {backend,device:name}=cycles.direct(undefined,{cwd:root,python});
  return current({backend,name,...driver});
}
function flags(env,device){
  if(device===undefined)return ['-B','-u']; // Geometry-only check.
  cycles.environment(env,current(device).backend);
  return cycles.launch;
}
function confirm(output,device,stderr=''){
  // Blender may log Python handler failures and still finish the render.
  for(const log of [output,stderr]){
    const traces=log.split('Traceback (most recent call last):').slice(1);
    if(traces.some(trace=>/File ["'][^"\r\n]*\bcycles_device\.py["'], line \d+, in (?:_begin|_end|render_slot|before_render)\b/.test(trace)))
      throw Error('Cycles device or render-slot handler failed. Image not cached.');
  }
  const waiting=output.lastIndexOf('CYCLES_SLOT Waiting ');
  assert(waiting<0||output.lastIndexOf('CYCLES_SLOT Acquired ')>waiting,'Missing GPU queue acquisition');
  const events=output.split(/\r?\n/).filter(s=>s.startsWith(cycles.prefix));
  assert.equal(events.length,1,'Expected one Cycles render-init event');
  const actual=cycles.recorded(events[0],current(device).backend);
  assert.equal(actual.device,device.name,'Cycles used a different graphics card');
}
function seal(body,device){
  const r={...body,device:current(device)};
  return {...r,reportSHA256:sha(JSON.stringify(r))};
}
function verifyReport(record){
  const {reportSHA256,...body}=record;
  assert.equal(sha(JSON.stringify(body)),reportSHA256,'Edition report digest differs');
  required(body);
}
function payload(record){
  required(record);
  if(!record.device)return record;
  verifyReport(record);
  const {device,reportSHA256,...body}=record;
  return body;
}

// Preserve existing CPU or other-device evidence before switching the normal
// scratch paths. A failed worker never reaches this step. The JSON commits last.
function protect(prefix,extensions,device){
  if(!device||!fs.existsSync(prefix+'.json'))return;
  const old=fs.readFileSync(prefix+'.json');
  let previous;
  try{previous=JSON.parse(old).device;}catch{} // Retain damaged receipts too.
  if(isDeepStrictEqual(previous,device))return;
  const dir=path.join(path.dirname(prefix),'history');
  const backup=path.join(dir,path.basename(prefix)+'-'+sha(old).slice(0,20));
  fs.mkdirSync(dir,{recursive:true});
  for(const ext of extensions){
    const from=prefix+ext,to=backup+ext;
    if(!fs.existsSync(from))continue;
    if(fs.existsSync(to))assert(fs.readFileSync(from).equals(fs.readFileSync(to)),'Changed prior evidence '+to);
    else fs.copyFileSync(from,to,fs.constants.COPYFILE_EXCL);
  }
}
module.exports={drivers,validate,same,required,current,select,flags,confirm,seal,verifyReport,payload,protect};
