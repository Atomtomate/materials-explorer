'use strict';
const fs=require('node:fs');
const path=require('node:path');
const net=require('node:net');
const {spawn}=require('node:child_process');
const readline=require('node:readline');
const {setTimeout:delay}=require('node:timers/promises');
const sharp=require('sharp');
const C=require('./design.js');
const Studio=require('./runtime.js');
const pack=require('./previews.js');
const {sha,digest,nonce,root,work,dir,address,write,json,artifact,save,fail,build}=require('./store.cjs');

const python=process.env.NOCTURNE_PYTHON||(process.platform==='win32'?'python':'python3');
const options={quality:92,effort:5,smartSubsample:true};
const running=new Set();
process.once('exit',()=>{for(const child of running)child.kill()});

// The OS releases this lease when the owner dies. The CLI, stdio and HTTP servers
// share a cache and a single Cycles slot, even if launched in different processes.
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
    }catch(e){
      if(e.code!=='EADDRINUSE')throw e;
      await delay(250,null,{signal});
    }
  }
}

async function cycles(resolved,settings,version,signal,notify){
  const id=nonce();
  fs.mkdirSync(dir,{recursive:true});
  const output=address(id+'.png');
  const {width,samples,seed}=settings;
  const {values,camera}=resolved;
  const env={...process.env,PYTHONPATH:[root,path.join(work,'blender'),process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',TEMP:work,TMP:work,
    BLENDER_USER_RESOURCES:path.join(work,'user'),CUDA_CACHE_PATH:path.join(work,'cuda'),OPTIX_CACHE_PATH:path.join(work,'optix')};
  try{
    signal.throwIfAborted();
    const child=spawn(python,['-B','-u','composer/worker.py',version],{cwd:root,env,windowsHide:true});
    running.add(child);
    const stop=()=>child.kill();
    signal.addEventListener('abort',stop,{once:true});
    let tail='',spawnError;
    child.on('error',e=>{spawnError=e});
    child.stdin.on('error',()=>{}); // Early exit is reported by close with stderr.
    child.stderr.setEncoding('utf8').on('data',s=>{tail=(tail+s).slice(-1800)});
    readline.createInterface({input:child.stdout}).on('line',line=>{
      if(!line.startsWith('NOCTURNE '))return;
      try{
        const event=JSON.parse(line.slice(9));
        if(event.id===id)notify(Math.min(event.progress,92),event.stage);
      }catch{/* Ignore unrelated Blender output. */}
    });
    const closed=new Promise(resolve=>child.once('close',resolve));
    child.stdin.end(JSON.stringify({id,values,camera,width,samples,seed,output})+'\n');
    const exit=await closed;
    running.delete(child);
    signal.removeEventListener('abort',stop);
    signal.throwIfAborted();
    const mismatch=tail.match(/^BLENDER_VERSION:.*$/m);
    if(mismatch)fail('BLENDER_VERSION',mismatch[0].slice(16).trim());
    if(spawnError||/No module named ['"]bpy/.test(tail))
      fail('BLENDER_UNAVAILABLE','Set NOCTURNE_PYTHON to Python with bpy '+version+'. See composer/RENDERER.md.');
    if(exit!==0||!fs.existsSync(output))
      fail('RENDER_FAILED','Cycles could not render this view. '+(tail.trim().split('\n').pop()||'Check the Blender environment.'));
    notify(94,'Encoding WebP');
    const {data,info}=await sharp(output).webp(options).toBuffer({resolveWithObject:true});
    if(info.width!==width||info.height!==settings.height)fail('FRAME','Unexpected frame size from Cycles.');
    return data;
  }finally{fs.rmSync(output,{force:true})}
}

function lookup(key,baked){
  const info=json(address('cache/'+key+'.json'));
  if(info?.key===key&&typeof info.sha256==='string'){
    const data=artifact(info.sha256+'.webp');
    if(data)return data;
  }
  if(baked){
    const file=path.resolve(root,baked.file);
    if(fs.existsSync(file)){
      const buffer=fs.readFileSync(file);
      if(sha(buffer)===baked.sha256)return buffer;
    }
  }
  return null;
}
function renderKey(spec,settings,renderer){
  return digest({model:spec.model,renderer,settings,camera:C.resolve(spec).camera,scene:Studio.rawIdentity(spec)});
}
async function raw(spec,settings,signal,notify){
  const resolved=C.resolve(spec);
  const plate=Studio.bundled(spec,{quality:settings.quality,width:settings.width});
  const renderer=build(plate&&pack.build);
  const bundled=plate&&digest(renderer)===digest(pack.build)?plate:null;
  const key=renderKey(spec,settings,renderer);
  let data=lookup(key,bundled),cached=true;
  if(!data){
    notify(2,'Waiting for Cycles');
    const release=await lease(signal);
    try{
      signal.throwIfAborted();
      data=lookup(key,bundled);
      if(!data){
        cached=false;
        notify(3,'Starting Blender');
        data=await cycles(resolved,settings,renderer.bpy,signal,notify);
        signal.throwIfAborted();
        if(digest(build())!==digest(renderer))fail('INPUT_CHANGED','Renderer inputs changed during this job. Retry the render.');
        const {sha256}=save(data,'webp');
        write(address('cache/'+key+'.json'),JSON.stringify({key,sha256}));
      }
    }finally{release()}
  }
  if(cached)notify(94,'Verified preview');
  signal.throwIfAborted();
  const raw=save(data,'webp');
  return {key,raw,data,cached,renderer,camera:resolved.camera};
}

const letter=(...args)=>require('./lettering.cjs').letter(...args);
function labelKey(frame,labels,version=require('./lettering.cjs').signature){
  return digest({frame,labels,signature:version});
}
async function frame(spec,settings,signal,notify){
  const base=await raw(spec,settings,signal,notify);
  const labels=Studio.labels(spec);
  notify(96,'Setting lettering');
  signal.throwIfAborted();
  const data=await letter(base.data,labels,settings);
  const output=save(data,'webp');
  const key=labelKey(base.key,labels);
  const receipt={...output,model:spec.model,key,renderKey:base.key,settings,
    cached:base.cached,rawSha256:base.raw.sha256,labelledUrl:output.url,url:base.raw.url};
  return {receipt,renderer:base.renderer,camera:base.camera,labels,data};
}
module.exports={frame,letter,renderKey,labelKey};
