'use strict';
// A placement has its own 3:2 camera and rendering profile. The original
// instrument still renders through its own worker, at its own aspect ratio.
const fs=require('node:fs');
const path=require('node:path');
const {isDeepStrictEqual:same}=require('node:util');
const {spawn}=require('node:child_process');
const readline=require('node:readline');
const sharp=require('sharp');
const P=require('../library/placement/engine.js');
const {lease,environment}=require('./worker.cjs');
const cycles=require('./cycles.cjs');
const {root,dir,release,runtime,blenderVersion,sha,digest,source,nonce,address,save,artifact,write,json,fail}=require('./store.cjs');

const widths=[720,900,1200,1536];
const webpOptions=Object.freeze({quality:94,effort:5,smartSubsample:true});
const resizeOptions=Object.freeze({fit:'fill',withoutEnlargement:true,kernel:sharp.kernel.lanczos3});
function encoder(resize){
  const {webp,vips,sharp:version}=sharp.versions;
  return {webp,vips,sharp:version,options:webpOptions,resize:resize?resizeOptions:null};
}
const studies=path.resolve(root,'../../../output/nocturne');
const active=new Set();
process.once('exit',()=>{for(const child of active)child.kill();});

function settings(options={},spec){
  if(!options||typeof options!=='object'||Array.isArray(options)||
      ![null,Object.prototype].includes(Object.getPrototypeOf(options)))
    fail('OPTIONS','Expected a placement options object.','/options');
  for(const key of Object.keys(options))if(!['quality','width'].includes(key))
    fail('UNKNOWN_FIELD','Choose only width and quality for a placement.','/options/'+key);
  const quality=Object.hasOwn(options,'quality')?options.quality:'preview';
  if(!['preview','final'].includes(quality))fail('QUALITY','Choose preview or final.','/options/quality');
  const final=quality==='final';
  const width=Object.hasOwn(options,'width')?options.width:(final?1536:900);
  if(!widths.includes(width))fail('WIDTH','Choose a placement width of '+widths.join(', ')+' px.','/options/width');
  const station=spec.design.model==='nocturne.station@1';
  return {quality,width,height:width*2/3,samples:final?(station?48:40):6,seed:spec.design.seed};
}

// The queue passes settings() output. Standalone callers can pass {width,quality}.
function profile(options,spec){
  if(options&&Object.hasOwn(options,'samples')){
    const checked=settings({width:options.width,quality:options.quality},spec);
    if(same(options,checked))return checked;
  }
  return settings(options,spec);
}

function build(device='CPU'){
  if(release&&!runtime().base)fail('BLENDER_UNAVAILABLE','Enable local rendering to use a custom placement.');
  const files=[...require('./station.cjs').R.inputs,
    'library/components/host_qa.py','library/components/test_gauge.py','library/station/test_station.py',
    ...['render','window','railway','bench','bench_light','check_cuff','placement'].map(name=>'library/trial/'+name+'.py'),
    'composer/placement-renderer.cjs','cycles_device.py'];
  return {engine:'Blender Cycles',bpy:blenderVersion(),device,threads:8,
    encoder:encoder(false),files:Object.fromEntries(files.map(file=>[file,source(file)]))};
}

function report(r,measured,source){
  const {host,support,setting,transform,camera,light,assembly,cameraPlan}=r;
  const {contacts,contextCamera,lighting}=measured;
  const matches=(a,b)=>Object.entries(b).every(([key,v])=>same(a[key],v));
  if(!same(assembly.seed,measured.seed)||measured.reading!==assembly.values['gauge.reading']||
    !matches(contextCamera,cameraPlan)||!matches(lighting,r.lightingValues||r.lightingPlan)||
    contacts.length!==(host==='station'&&support==='bench'?2:4)||
    contacts.some(c=>!(c.seatDistanceMm<=.005&&(c.panelDistanceMm??c.strapDistanceMm)<=.005)))
    fail('PLACEMENT_MISMATCH','The fitted scene differs from its selected camera, light or contacts.');
  return {...measured,source,host,support,setting,transform,camera,light,assemblyCamera:assembly.camera};
}

function bundled(r,options){
  if(options.quality!=='preview'||!r.preview)return null;
  // Only the engine supplies a relative name, never a caller or a saved record.
  const source=path.join(studies,r.preview);
  const station=r.host==='station';
  const id=path.basename(source,'.png');
  const evidence=station?json(path.join(studies,'scene-trial/native.json'))?.reports?.[id]:
    json(path.join(studies,'bench-study',id+'.json'));
  if(!evidence||!fs.existsSync(source))return null;
  const png=fs.readFileSync(source);
  const {imageSHA256,width,height,samples,seed,reading}=evidence;
  if(sha(png)!==imageSHA256||width<options.width||height*3!==width*2)
    fail('DAMAGED_OUTPUT','The placement preview failed its integrity check.');
  const base={seed,reading,samples,width:options.width,height:options.height,
    sourceFrame:{file:r.preview,imageSHA256,width,height,samples},contacts:evidence.contacts};
  let measured;
  if(station){
    const c=evidence.contextCamera;
    if(evidence.setting!==r.setting||evidence.environment!==r.lightingValues['environment.id']||
       evidence.lightingPower!==r.lightingValues['light.power']||!same(c.originMm,[0,0,500]))
      fail('PLACEMENT_MISMATCH','The station study uses a different placement.');
    measured={...base,assembly:evidence.panel,supports:evidence.supports,mountsMm:evidence.mountsMm,
      contextCamera:{...r.cameraPlan,...c,spanAtTargetMm:c.spanAtMountMm},lighting:r.lightingValues,
      renderer:{engine:'CYCLES',device:evidence.backend||'CPU',blender:evidence.blender}};
  }else{
    if(!same(evidence.placement,r.transform)||evidence.view!==r.camera||evidence.light!==r.light)
      fail('PLACEMENT_MISMATCH','The cuff study uses a different placement.');
    measured={...base,assembly:evidence.assembly,supports:[evidence.support.name],
      mountsMm:{gauge:evidence.assembly.mountMm},renderer:evidence.renderer,
      contextCamera:evidence.contextCamera,lighting:evidence.lighting};
  }
  if(!cycles.allowed(measured.renderer.device))return null;
  return {png,report:report(r,measured,'bundled')};
}

async function encode(input,{width,height},resize=false){
  const image=sharp(input);
  if(resize)image.resize(width,height,resizeOptions);
  const result=await image.webp(webpOptions).toBuffer({resolveWithObject:true});
  if(result.info.width!==width||result.info.height!==height)
    fail('FRAME','Unexpected placement frame size.');
  return result.data;
}

// Share the Studio's active runtime, user cache and Cycles lease. The placement
// worker emits its contact report even for a geometry-only check.
async function native(r,options,checkOnly,signal,notify,backend){
  signal.throwIfAborted();
  const installation=runtime(),version=blenderVersion();
  const {assembly:a,cameraPlan,support,transform,lightingValues,light}=r;
  const output=address(nonce()+'.png');
  const input={values:a.values,instances:a.instances,assemblyCamera:a.camera,cameraPlan,
    support,transform,lightingValues,light,...options,output,checkOnly};
  const env=environment(installation);
  env.PYTHONOPTIMIZE='0';
  fs.mkdirSync(dir,{recursive:true});
  const device=checkOnly?null:cycles.watch(backend,notify);
  if(!checkOnly)cycles.environment(env,backend);
  const child=spawn(installation.python,['-B','-u','-m','library.trial.placement',version],
    {cwd:installation.cwd,env,windowsHide:true});
  active.add(child);
  const stop=()=>child.kill();
  signal.addEventListener('abort',stop,{once:true});
  try{
    let tail='',spawnError,result;
    child.on('error',err=>{spawnError=err;});
    child.stdin.on('error',()=>{});
    child.stderr.setEncoding('utf8').on('data',s=>{tail=(tail+s).slice(-1800);});
    const lines=readline.createInterface({input:child.stdout});
    lines.on('line',line=>{
      if(device?.accept(line))return;
      if(line.startsWith('PLACEMENT '))result=line.slice(10);
      if(line.startsWith('NOCTURNE ')){
        let event;
        try{event=JSON.parse(line.slice(9));}catch{return;}
        if(Number.isFinite(event?.progress)&&typeof event.stage==='string')notify(event.progress,event.stage);
      }
    });
    const closing=new Promise(resolve=>child.once('close',resolve));
    child.stdin.end(JSON.stringify(input));
    const exit=await closing;
    signal.throwIfAborted();
    if(spawnError||/No module named ['"]bpy/.test(tail))
      fail('BLENDER_UNAVAILABLE','Enable local rendering or check your Blender installation.');
    if(tail.includes('BLENDER_VERSION:'))fail('BLENDER_VERSION','This placement requires Blender '+version+'.');
    if(exit!==0||!result)
      fail('RENDER_FAILED','Could not build the placement. '+(tail.trim().split('\n').pop()||'Check the renderer.'));
    const measured=JSON.parse(result);
    for(const k of ['width','height','samples','seed'])if(measured[k]!==options[k])
      fail('FRAME','Unexpected placement '+k+'.');
    if(!checkOnly){
      const selection=device.finish();
      if(measured.renderer.device!==selection.backend||measured.renderer.adapter!==selection.device)
        fail('RENDER_FAILED','The placement device did not match the Cycles record.');
    }
    const proof=report(r,measured,'native');
    if(checkOnly)return proof;
    notify(94,'Encoding WebP');
    return {report:proof,data:await encode(output,options)};
  }finally{
    signal.removeEventListener('abort',stop);
    active.delete(child);
    fs.rmSync(output,{force:true});
  }
}

async function check(spec,options={},signal=new AbortController().signal,notify=()=>{}){
  signal.throwIfAborted();
  const r=P.resolve(spec),s=profile(options,r.spec);
  const releaseSlot=await lease(signal);
  try{
    build();
    return await native(r,s,true,signal,notify);
  }finally{releaseSlot();}
}

function lookup(key){
  const entry=json(address('cache/'+key+'.json'));
  if(!entry||entry.key!==key||!entry.report||digest(entry.report)!==entry.reportDigest)return null;
  const data=artifact(entry.sha256+'.webp');
  return data?{data,report:entry.report}:null;
}

async function frame(spec,options={},signal=new AbortController().signal,notify=()=>{}){
  signal.throwIfAborted();
  const r=P.resolve(spec),s=profile(options,r.spec);
  const plate=bundled(r,s);
  const renderer=plate?{...plate.report.renderer,encoder:encoder(true)}:build((await cycles.resolve({signal})).backend);
  // Hash resolved inputs too. A changed light or camera preset can affect
  // pixels without changing a saved document's short names.
  const key=digest([r.spec,r.cameraPlan,r.lightingValues,r.lightingPlan,
    r.assembly.values,r.assembly.instances,s,renderer,plate?.report.sourceFrame]);
  let cached=true;
  let result;
  if(plate){
    notify(80,'Verifying the study image');
    result={data:await encode(plate.png,s,true),report:plate.report};
  }else{
    result=lookup(key);
    if(!result){
      notify(2,'Waiting for Cycles');
      const releaseSlot=await lease(signal);
      try{
        signal.throwIfAborted();
        result=lookup(key);
        if(!result){
          cached=false;
          notify(3,'Starting Blender');
          result=await native(r,s,false,signal,notify,renderer.device);
          signal.throwIfAborted();
          if(!same(build(renderer.device),renderer))fail('INPUT_CHANGED','The renderer changed. Retry this scene.');
        }
      }finally{releaseSlot();}
    }
  }
  signal.throwIfAborted();
  const output=save(result.data,'webp');
  if(!cached)write(address('cache/'+key+'.json'),JSON.stringify({
    key,sha256:output.sha256,report:result.report,reportDigest:digest(result.report)
  }));
  const receipt={...output,key,renderKey:key,rawSha256:output.sha256,model:P.model,
    settings:s,cached,device:renderer.device,report:result.report};
  return {receipt,renderer,data:result.data,camera:result.report.contextCamera};
}
module.exports={frame,check,settings,build};
