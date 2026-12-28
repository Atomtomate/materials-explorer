'use strict';
// A separate source-only runner for the room. Never touches the shared render
// queue, the gauge and station documents, or their preview indexes.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {spawnSync} = require('node:child_process');
const sharp = require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const {withoutRunData} = require('../../composer/scene-trial.cjs');
const M = require('../model.js');
const cycles = require('../../composer/cycles.cjs');
const root = path.resolve(__dirname, '../..');
const base = path.join(root,'.work','star-glass');
const preview = path.join(__dirname,'..','frames');
const read = file=>fs.readFileSync(file);
const digest = value=>crypto.createHash('sha256').update(value).digest('hex');
const json = o=>JSON.stringify(o,null,2)+'\n';
const profiles = {draft:{width:960,samples:10}, final:{width:1664,samples:28}};
const version = 'nocturne.room-render@1';
const sources = [
  'scenes/model.js','studio.py','library/materials/manifest.json','library/materials/stock.py',
  'library/environments/rig.py','library/trial/window.py',
  ...['workshop','instrument','reading','room','lighting','sky','build','evidence'].map(name=>'scenes/trial/'+name+'.py'),
  ...['timber','timber-maps','leatherwork','rub-data'].map(name=>'.work/'+name+'.png')
];
function fingerprint(){
  return digest(sources.map(p=>{
    const f=path.join(root,p);
    if(!fs.existsSync(f)) throw Error('Missing '+p+'. Run node composer/prepare.cjs in Studio first.');
    const data=read(f);
    return p+' '+digest(p.endsWith('.png')?data:data.toString('utf8').replace(/\r\n/g,'\n'));
  }).join('\n'));
}

function call(job){
  const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
  const work=path.join(root,'.work');
  const env={...process.env,PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',PYTHONHASHSEED:'0',
    PYTHONPATH:[root,path.join(work,'blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    TEMP:base,TMP:base,BLENDER_USER_RESOURCES:path.join(work,'user')};
  if(!job.check)cycles.environment(env,job.backend);
  const flags=job.check?['-B','-u']:cycles.launch;
  const child=spawnSync(python,[...flags,'-m','scenes.trial.build'],{
    env, cwd:root, input:JSON.stringify(job), encoding:'utf8', windowsHide:true, maxBuffer:4*1024*1024
  });
  if(child.error) throw child.error;
  const line=child.stdout.split(/\r?\n/).find(s=>s.startsWith('OBSERVATORY '));
  if(!line || child.status!==0) throw Error('Blender stopped on '+job.frame+' ('+
    (child.signal||'exit '+child.status)+').\n'+child.stdout.slice(-1600)+'\n'+child.stderr.slice(-1800));
  return {...JSON.parse(line.slice('OBSERVATORY '.length)),
    ...(!job.check?{adapter:cycles.recorded(child.stdout,job.backend).device}:{})};
}

function request(input, profile, sourceSHA256){
  const {spec,room,rig,frame}=M.resolve(input);
  assert(Object.hasOwn(profiles,profile));
  return {version,profile,sourceSHA256,frame,document:spec,room,rig,...profiles[profile]};
}

function sameFrame(a,b){
  const strip=x=>Object.fromEntries(Object.keys(b).filter(k=>k!=='document').map(k=>[k,x[k]]));
  assert.deepEqual(strip(a),strip(b),'Saved light, source, framing or renderer settings differ');
  assert.equal(M.resolve(a.document).frame,b.frame);
}
function guard(report,artifact,plan){
  sameFrame({...report,backend:report.backend||'CPU'},plan);
  assert.deepEqual(report.document,plan.document,'Cached authoring settings differ');
  assert.equal(digest(read(artifact)),report.pngSHA256,'PNG digest differs');
  return report;
}

function verifyReport(report,plan,check) {
  sameFrame(report,plan);
  assert.deepEqual(report.document,plan.document);
  assert.equal(typeof report.renderer,'string','Missing renderer version');
  assert.match(report.fixed?.geometrySHA256||'',/^[a-f0-9]{64}$/,'Missing geometry fingerprint');
  if(!check)for(const key of ['pngSHA256','rgbSHA256']){
    assert.match(report[key]||'',/^[a-f0-9]{64}$/,'Replay requires a render report with '+key);
  }
}

async function render(doc,{draft=false,check=false,blend=false,replay=null,cache=false,backend}={}){
  const profile=draft?'draft':'final';
  const plan=request(doc,profile,fingerprint());
  if(replay)verifyReport(replay,plan,check);
  // All original reports without a device predate GPU rendering of this room.
  if(!check)plan.backend=replay?(replay.backend||'CPU'):(backend||cycles.direct().backend);
  if(!check)assert(cycles.labels.includes(plan.backend),'Unrecognized room device');
  const directory=path.join(base,check?'check':replay?'replay':cache?'bake':'studies',profile);
  fs.mkdirSync(directory,{recursive:true});
  const stem=path.join(directory,plan.frame);
  const output=stem+'.png', info=stem+'.json';
  if(cache && fs.existsSync(info) && fs.existsSync(output)){
    try{return guard(JSON.parse(read(info)),output,plan);}
    catch{console.log('Rebuilding stale or damaged render',plan.frame);}
  }
  const measured=call({...plan,output,check,blend:blend?stem+'.blend':null});
  const report={...plan,...measured};
  assert.equal(measured.fixed.seed,plan.room.seed);
  assert.equal(measured.fixed.exposureEV,plan.room.camera.exposureEV);
  assert.deepEqual(measured.fixed.eyeMm,plan.room.camera.eyeMm);
  assert.equal(fingerprint(),plan.sourceSHA256,'Source changed during rendering. Rebuild this frame.');
  if(replay){
    assert.deepEqual(report.fixed,replay.fixed,'Scene changed on replay');
    assert.equal(report.renderer,replay.renderer,'Renderer version changed on replay');
  }
  if(!check) {
    const png=withoutRunData(read(output));
    const {info:size,data}=await sharp(png).removeAlpha().raw().toBuffer({resolveWithObject:true});
    assert.equal(size.width,plan.width);
    assert.equal(size.height,plan.width*9/16);
    fs.writeFileSync(output,png);
    report.pngSHA256=digest(png);
    report.rgbSHA256=digest(data);
    if(blend) report.blendSHA256=digest(read(stem+'.blend'));
    if(replay?.rgbSHA256) {
      report.pixelMatch=report.rgbSHA256===replay.rgbSHA256;
      if(!report.pixelMatch) console.warn('Replay has different pixels. Check renderer, device and stock.');
    }
  }
  fs.writeFileSync(info,json(report));
  return cache?report:{...report,reportFile:path.relative(root,info).split(path.sep).join('/')};
}

function all(){
  const initial=['06:15','00:00','19:45','12:00','17:45','05:45','09:00','20:15'];
  const times=[...new Set([...initial,...M.entries.map(e=>e.time)])];
  const normal=times.map(time=>M.create(time));
  const other=normal.map(doc=>M.create(doc.mood.time,M.resolve(doc).rig.reading.on?'off':'on'));
  // Start with the two anchors and the controlled night pair.
  return [normal[0],normal[1],other[1],...normal.slice(2),other[0],...other.slice(2)];
}
async function bake(limit){
  const start=Date.now();
  const list=all();
  const first=path.join(base,'bake','final','0615-off.json');
  const backend=fs.existsSync(first)?(JSON.parse(read(first)).backend||'CPU'):cycles.direct().backend;
  assert(cycles.allowed(backend),'The saved batch uses '+backend+'. Choose that backend to continue.');
  console.log('Batch device',backend);
  let reference;
  for(const [index,doc] of list.entries()){
    if(limit && index>=limit) break;
    const frame=M.resolve(doc).frame;
    console.log(new Date().toISOString(),index+1+'/'+list.length,frame);
    const report=await render(doc,{cache:true,backend});
    if(!reference) reference=report;
    assert.deepEqual(report.fixed,reference.fixed);
    assert.equal(report.sourceSHA256,reference.sourceSHA256);
    assert.equal(report.renderer,reference.renderer);
    assert.equal(report.backend||'CPU',backend);
    console.log('Verified',frame,report.rgbSHA256.slice(0,14),Math.round((Date.now()-start)/1000)+'s');
  }
}

async function pack(){
  const dir=path.join(base,'bake','final');
  const source=fingerprint();
  let index;
  const packed=new Map();
  for(const spec of all()){
    const plan=request(spec,'final',source);
    const stem=path.join(dir,plan.frame);
    const report=guard(JSON.parse(read(stem+'.json')),stem+'.png',plan);
    const rgb=await sharp(stem+'.png').removeAlpha().raw().toBuffer();
    assert.equal(digest(rgb),report.rgbSHA256);
    index??={version:'nocturne.room-frames@1',scene:M.room.id,sourceSHA256:source,
      renderer:report.renderer,backend:report.backend||'CPU',width:plan.width,height:plan.width*9/16,samples:plan.samples,
      fixed:report.fixed,frames:{}};
    assert.deepEqual(report.fixed,index.fixed);
    assert.equal(report.renderer,index.renderer);
    assert.equal(report.backend||'CPU',index.backend,'Cannot combine CPU and GPU frames');
    const encoded=await sharp(stem+'.png').webp({quality:93,effort:6,smartSubsample:true}).toBuffer();
    packed.set(plan.frame,encoded);
    index.frames[plan.frame]={document:report.document,rigSHA256:digest(json(plan.rig)),
      rgbSHA256:report.rgbSHA256,webpSHA256:digest(encoded)};
  }
  assert.equal(packed.size,M.entries.length*2);
  assert.equal(new Set(Object.values(index.frames).map(f=>f.webpSHA256)).size,packed.size);
  const samples=await require('./sample.cjs').script(packed);
  assert.equal(fingerprint(),source);
  fs.mkdirSync(preview,{recursive:true});
  for(const [id,bytes] of packed) fs.writeFileSync(path.join(preview,id+'.webp'),bytes);
  fs.writeFileSync(path.join(preview,'samples.js'),samples);
  fs.writeFileSync(path.join(preview,'index.json'),json(index));
  console.log('Installed',packed.size,'frames.');
}
module.exports={render,bake,pack,all,fingerprint};
