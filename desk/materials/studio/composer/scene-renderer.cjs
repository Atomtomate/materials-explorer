'use strict';
// Renderer for the instrument contract. Cabinet and instrument jobs share the
// same OS lease and content store. This worker includes the lettering in 3D.
const fs=require('node:fs');
const path=require('node:path');
const net=require('node:net');
const {spawn}=require('node:child_process');
const readline=require('node:readline');
const {setTimeout:delay}=require('node:timers/promises');
const sharp=require('sharp');
const {root,work,dir,sha,digest,address,artifact,save,write,json,nonce,source,fail,blenderVersion}=require('./store.cjs');

const commonInputs=[
  'studio.py','cabinet.py','chasing.py','alloy.py','hardware.py',
  'library/components/gauge.json','library/components/gauge.py','library/components/movement.py',
  'library/components/machining.py','library/components/mechanism.py',
  'library/materials/manifest.json','library/materials/stock.py',
  'library/environments/manifest.json','library/environments/rig.py',
  'library/scenes/hosts.json','library/scenes/hosts.py','library/scenes/worker.py',
  '../../../assets/games/wow/fonts/Cinzel.ttf',
  '.work/rub-data.png','.work/leatherwork.png','.work/timber.png','.work/timber-maps.png'
];

function lookup(key,baked){
  const entry=json(address('cache/'+key+'.json'));
  if(entry?.key===key&&typeof entry.sha256==='string'){
    const data=artifact(entry.sha256+'.webp');
    if(data&&(!baked||baked.sha256===entry.sha256))return data;
  }
  if(baked){
    const file=path.join(root,'library',baked.file);
    if(fs.existsSync(file)){
      const buffer=fs.readFileSync(file);
      if(sha(buffer)===baked.sha256)return buffer;
    }
  }
  return null;
}
function record(key,data){
  const output=save(data,'webp');
  write(address('cache/'+key+'.json'),JSON.stringify({key,sha256:output.sha256}));
  return output;
}

// Same pipe as composer/renderer.cjs. A killed process leaves no stale lock file.
async function lease(signal){
  const name='nocturne-'+sha(dir).slice(0,32);
  const channel=process.platform==='win32'?'\\\\.\\pipe\\'+name:
    process.platform==='linux'?'\0'+name:path.join(require('node:os').tmpdir(),name+'.socket');
  for(;;){
    signal.throwIfAborted();
    const gate=net.createServer(sock=>sock.destroy());
    try{
      await new Promise((ok,no)=>gate.once('error',no).listen(channel,ok));
      return ()=>gate.close();
    }catch(error){
      if(error.code!=='EADDRINUSE')throw error;
      await delay(250,null,{signal});
    }
  }
}

const running=new Set();
process.once('exit',()=>{for(const child of running)child.kill()});

function createRenderer({
  I=require('../library/scenes/engine.js'),S=require('../library/runtime.js'),
  pack=require('../library/previews.js'),worker='library/scenes/worker.py',extraInputs=[]
}={}){
  const inputs=[...commonInputs,...extraInputs];
  function build(bundled){
    const files=Object.fromEntries(inputs.map(file=>{
      const fallback=bundled?.files[file];
      return [file,source(file,!!fallback)??fallback];
    }));
    const {webp,vips,sharp:version}=sharp.versions;
    return {engine:'Blender Cycles',bpy:blenderVersion(),device:process.env.CABINET_CUDA?'CUDA':'CPU',threads:8,
      output:{webp,vips,sharp:version,encoding:'webp-94-5-smart-subsample; control-96-lanczos3-lossless-from-900'},files};
  }
  function renderKey(spec,settings,renderer){
    return digest({scene:S.identity(spec),settings,renderer});
  }

  async function cycles(spec,settings,version,signal,notify){
    const id=nonce();
    fs.mkdirSync(dir,{recursive:true});
    fs.mkdirSync(work,{recursive:true});
    const output=address(id+'.png');
    const {values,camera,instances}=I.resolve(spec);
    const {width,samples,seed}=settings;
    const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
    const env={...process.env,PYTHONPATH:[root,path.join(work,'blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
      PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',TEMP:work,TMP:work,
      BLENDER_USER_RESOURCES:path.join(work,'user'),CUDA_CACHE_PATH:path.join(work,'cuda'),OPTIX_CACHE_PATH:path.join(work,'optix')};
    signal.throwIfAborted();
    const child=spawn(python,['-B','-u',worker,version],{cwd:root,env,windowsHide:true});
    const stop=()=>child.kill();
    running.add(child);
    signal.addEventListener('abort',stop,{once:true});
    try{
      let tail='',spawnError;
      child.on('error',e=>{spawnError=e});
      child.stdin.on('error',()=>{});
      child.stderr.setEncoding('utf8').on('data',s=>{tail=(tail+s).slice(-2000)});
      readline.createInterface({input:child.stdout}).on('line',line=>{
        if(!line.startsWith('NOCTURNE '))return;
        try{
          const event=JSON.parse(line.slice(9));
          if(event.id===id)notify(Math.min(event.progress,92),event.stage);
        }catch{/* Ignore unrelated diagnostic lines from Cycles. */}
      });
      const closed=new Promise(resolve=>child.once('close',resolve));
      child.stdin.end(JSON.stringify({id,values,camera,instances,width,samples,seed,output})+'\n');
      const exit=await closed;
      signal.throwIfAborted();
      const mismatch=tail.match(/^BLENDER_VERSION:.*$/m);
      if(mismatch)fail('BLENDER_VERSION',mismatch[0].slice(16).trim());
      if(spawnError||/No module named ['"]bpy/.test(tail))
        fail('BLENDER_UNAVAILABLE','Set NOCTURNE_PYTHON to Python with bpy '+version+'. See composer/RENDERER.md.');
      if(exit!==0||!fs.existsSync(output))
        fail('RENDER_FAILED','Cycles could not render this view. '+(tail.trim().split('\n').pop()||'Check the Blender environment.'));
      notify(94,'Encoding WebP');
      const {data,info}=await sharp(output).webp({quality:94,effort:5,smartSubsample:true}).toBuffer({resolveWithObject:true});
      if(info.width!==width||info.height!==settings.height)fail('FRAME','Unexpected frame size from Cycles.');
      return data;
    }finally{
      signal.removeEventListener('abort',stop);
      running.delete(child);
      fs.rmSync(output,{force:true});
    }
  }

  async function frame(input,options,signal,notify=()=>{}){
    signal.throwIfAborted();
    const spec=I.canonical(input);
    const settings=S.settings({quality:options.quality,width:options.width},spec);
    const {quality,width}=settings;
    // A 96px export is always downsampled from the same 900px view a person can
    // inspect. Reuse its exact image even on installations without local bpy.
    const plate=S.bundled(spec,{quality,width:width===96?900:width});
    const renderer=build(plate&&pack.build);
    const bundled=plate&&digest(renderer)===digest(pack.build)?plate:null;
    const key=renderKey(spec,settings,renderer);
    let data=lookup(key,width===96?null:bundled),cached=true;
    if(!data&&width===96){
      const source=await frame(spec,{quality,width:900},signal,notify);
      if(digest(source.renderer)!==digest(renderer))fail('INPUT_CHANGED','The renderer changed. Retry this view.');
      signal.throwIfAborted();
      cached=source.receipt.cached;
      notify(97,'Reducing to 96 × 48');
      data=await sharp(source.data).resize(96,48,{kernel:'lanczos3'}).webp({lossless:true,effort:5}).toBuffer();
    }
    if(!data){
      notify(2,'Waiting for Cycles');
      const release=await lease(signal);
      try{
        signal.throwIfAborted();
        data=lookup(key,bundled);
        if(!data){
          cached=false;
          notify(3,'Starting Blender');
          data=await cycles(spec,settings,renderer.bpy,signal,notify);
          signal.throwIfAborted();
          if(digest(build())!==digest(renderer))fail('INPUT_CHANGED','The instrument changed during rendering. Retry this view.');
        }
      }finally{release()}
    }
    signal.throwIfAborted();
    const output=record(key,data);
    if(cached)notify(98,'Verified image');
    const receipt={...output,key,renderKey:key,rawSha256:output.sha256,model:spec.model,settings,cached};
    return {receipt,renderer,data,camera:spec.camera};
  }
  return {frame,build,renderKey,inputs};
}
module.exports={...createRenderer(),createRenderer};
