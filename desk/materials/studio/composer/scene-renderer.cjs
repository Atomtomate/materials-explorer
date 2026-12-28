'use strict';
// Renderer for the instrument contract. Cabinet and instrument jobs share the
// same OS lease and content store. This worker includes the lettering in 3D.
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('sharp');
const {release,root,sha,digest,address,artifact,save,write,json,source,fail,blenderVersion}=require('./store.cjs');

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
  const entry=key&&json(address('cache/'+key+'.json'));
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
  const file=address('cache/'+key+'.json'),entry=json(file);
  if(entry?.key!==key||entry.sha256!==output.sha256)
    write(file,JSON.stringify({key,sha256:output.sha256}));
  return output;
}

const {render,lease}=require('./worker.cjs');
const cycles=require('./cycles.cjs');
function createRenderer({
  I=require('../library/scenes/engine.js'),S=require('../library/runtime.js'),
  pack=require('../library/previews.js'),worker='library/scenes/worker.py',extraInputs=[]
}={}){
  const inputs=[...commonInputs,...extraInputs];
  function build(bundled,device=bundled?.device||'CPU'){
    const files=Object.fromEntries(inputs.map(file=>{
      const fallback=bundled?.files[file];
      return [file,source(file,!!fallback)??fallback];
    }));
    const {webp,vips,sharp:version}=sharp.versions;
    return {engine:'Blender Cycles',bpy:blenderVersion(),device,threads:8,
      output:{webp,vips,sharp:version,encoding:'webp-94-5-smart-subsample; control-96-lanczos3-lossless-from-900'},files};
  }
  function renderKey(spec,settings,renderer){
    return digest({scene:S.identity(spec),settings,renderer});
  }

  async function backendFor(specs,settings,signal){
    signal.throwIfAborted();
    const {quality,width}=settings;
    if(cycles.allowed(pack.build.device)&&specs.every(spec=>{
      const plate=S.bundled(spec,{quality,width:width===96?900:width});
      return plate&&lookup('',plate);
    })&&digest(build(pack.build))===digest(pack.build))return pack.build.device;
    // Validate local stock before asking for a renderer in a portable checkout.
    build();
    return (await cycles.resolve({signal})).backend;
  }

  async function frame(input,options,signal,notify=()=>{},backend){
    signal.throwIfAborted();
    const spec=I.canonical(input);
    const settings=S.settings({quality:options.quality,width:options.width},spec);
    const {quality,width}=settings;
    // A 96px export is always downsampled from the same 900px view a person can
    // inspect. Reuse its exact image even on installations without local bpy.
    const plate=S.bundled(spec,{quality,width:width===96?900:width});
    const renderer=build(plate&&pack.build,backend??await backendFor([spec],settings,signal));
    const bundled=plate&&digest(renderer)===digest(pack.build)?plate:null;
    const key=renderKey(spec,settings,renderer);
    let data=lookup(key,width===96?null:bundled),cached=true;
    if(!data&&width===96){
      const source=await frame(spec,{quality,width:900},signal,notify,renderer.device);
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
          const {values,camera,instances}=I.resolve(spec);
          data=await render(worker,{values,camera,instances,...settings,backend:renderer.device},signal,notify,undefined,renderer.bpy);
          signal.throwIfAborted();
          if(digest(build(null,renderer.device))!==digest(renderer))fail('INPUT_CHANGED','The instrument changed during rendering. Retry this view.');
        }
      }finally{release()}
    }
    signal.throwIfAborted();
    const output=record(key,data);
    if(cached)notify(98,'Verified image');
    const receipt={...output,key,renderKey:key,rawSha256:output.sha256,model:spec.model,settings,cached,device:renderer.device};
    return {receipt,renderer,data,camera:spec.camera};
  }
  return {frame,build,renderKey,inputs,backendFor};
}
module.exports={...createRenderer(),createRenderer};
