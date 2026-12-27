'use strict';
const fs=require('node:fs');
const path=require('node:path');
const C=require('./design.js');
const Studio=require('./runtime.js');
const pack=require('./previews.js');
const {sha,digest,root,address,write,json,artifact,save,fail,build}=require('./store.cjs');

const {render,lease}=require('./worker.cjs');
const cycles=require('./cycles.cjs');
function lookup(key,baked){
  const info=key&&json(address('cache/'+key+'.json'));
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
async function backendFor(specs,settings,signal){
  signal.throwIfAborted();
  // Prefer an existing, verified set. Mixed exports use one backend for all views.
  const {quality,width}=settings;
  if(cycles.allowed(pack.build.device)&&specs.every(spec=>{
    const plate=Studio.bundled(spec,{quality,width});
    return plate&&lookup('',plate);
  })&&digest(build(pack.build))===digest(pack.build))return pack.build.device;
  // Validate local stock before asking for a renderer in a portable checkout.
  build();
  return (await cycles.resolve({signal})).backend;
}
async function raw(spec,settings,signal,notify,backend){
  const resolved=C.resolve(spec);
  const plate=Studio.bundled(spec,{quality:settings.quality,width:settings.width});
  const renderer=build(plate&&pack.build,backend??await backendFor([spec],settings,signal));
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
        const {values,camera}=resolved;
        data=await render('composer/worker.py',{values,camera,...settings,backend:renderer.device},signal,notify,undefined,renderer.bpy);
        signal.throwIfAborted();
        if(digest(build(null,renderer.device))!==digest(renderer))fail('INPUT_CHANGED','Renderer inputs changed during this job. Retry the render.');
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
async function frame(spec,settings,signal,notify,backend){
  const base=await raw(spec,settings,signal,notify,backend);
  const labels=Studio.labels(spec);
  notify(96,'Setting lettering');
  signal.throwIfAborted();
  const data=await letter(base.data,labels,settings);
  const output=save(data,'webp');
  const key=labelKey(base.key,labels);
  const receipt={...output,model:spec.model,key,renderKey:base.key,settings,device:base.renderer.device,
    cached:base.cached,rawSha256:base.raw.sha256,labelledUrl:output.url,url:base.raw.url};
  return {receipt,renderer:base.renderer,camera:base.camera,labels,data};
}
module.exports={frame,letter,renderKey,labelKey,backendFor};
