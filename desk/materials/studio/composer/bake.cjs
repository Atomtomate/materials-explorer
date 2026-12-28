// Prepare repeatable render batches or assemble the offline preview pack.
'use strict';
const fs=require('node:fs'),path=require('node:path'),sharp=require('sharp');
const {sha,digest,build,write,json,root}=require('./store.cjs');
const C=require('./design.js');
const work=path.join(root,'.work/composer-seed');
const variants=new Map();
function add(changes){
  const {values,camera}=C.resolve(C.create(changes));
  const signature=JSON.stringify(Object.entries(values).filter(([k])=>!k.endsWith('.label')).sort(([a],[b])=>a<b?-1:1));
  if(!variants.has(signature))variants.set(signature,{changes,values,camera});
}
add({});
const field=(k,values)=>values.forEach(v=>add({[k]:v}));
field('scene.lighting',['window','lamp','rake','flat']);
field('materials.hardware.alloy',['brass','copper','nickel']);
field('frame.wood',['table','plain']);
field('backing.hide',['forest','oxblood']);
for(const k of ['materials.hardware.wear','handles.left.wear','handles.right.wear','plaque.wear'])field(k,[0,1]);
for(const k of ['handles.left.angleDeg','handles.right.angleDeg'])field(k,[35,80]);
for(const k of ['scene.view','ornaments.alloy','ornaments.enamel','ornaments.jewel','ornaments.relief','dial.alloy','plaque.alloy'])field(k,C.catalog.axes[k].options.map(x=>x.value));
for(const a of ['copper','nickel'])for(const l of ['lamp','flat','rake'])add({'materials.hardware.alloy':a,'scene.lighting':l});
for(const k of C.keys){
  const a=C.catalog.axes[k];
  if(a.options)field(k,a.options.map(x=>x.value));
  if(a.type==='number'||a.type==='integer')field(k,[a.min,a.max]);
}
add({'materials.hardware.alloy':'brass','handles.left.wear':.75,'handles.right.wear':.15,'handles.left.angleDeg':35,'scene.lighting':'window'});
add({'handles.left.angleDeg':35,'handles.right.angleDeg':35});
add({'handles.left.angleDeg':35,'handles.right.angleDeg':35,'scene.lighting':'lamp'});
for(const alloy of ['brass','copper','nickel']){
  for(const wear of [0,.75,1])add({'materials.hardware.alloy':alloy,'handles.left.wear':wear});
  add({'materials.hardware.alloy':alloy,'handles.left.wear':.75,'handles.right.wear':.15});
  add({'materials.hardware.alloy':alloy,'handles.left.wear':.75,'handles.right.wear':.15,'handles.left.angleDeg':35});
}
if(C.samples)for(const k of C.keys)field(k,C.samples(C.create(),k));
for(const r of C.catalog.recipes||[])add(r.changes);

// Filenames of published WebPs identify designs. A local render is valid only
// for the exact build, settings and camera under which it was requested.
const manifest=path.join(work,'inputs.json');
const settings={quality:'preview',width:900,height:540,samples:5,seed:23};
function jobsFor(renderer,options=settings){
  const buildKey=digest(renderer);
  return Array.from(variants,([scene,variant])=>{
    const id=sha(scene).slice(0,20);
    const key=digest({model:C.catalog.model,buildKey,settings:options,camera:variant.camera,scene});
    const {width,samples,seed}=options;
    return {...variant,id,key,width,samples,seed,backend:renderer.device};
  });
}
function frame(job,generation){
  // Generation zero is the first reviewed batch. Subsequent requests also put
  // the input key in the path so an older running worker cannot fill a new slot.
  const suffix=generation?'-'+job.key.slice(0,20)+'-'+generation:'';
  return path.join(work,job.id+suffix+'.png');
}
function matches(job,old){
  return old?.id===job.id&&old.key===job.key&&(old.backend||'CPU')===job.backend&&Number.isSafeInteger(old.generation)&&old.generation>=0
    &&old.width===job.width&&old.samples===job.samples&&old.seed===job.seed
    &&JSON.stringify(old.camera)===JSON.stringify(job.camera)
    &&old.output===frame(job,old.generation);
}
function readPng(record){
  const stat=fs.lstatSync(record.output,{throwIfNoEntry:false});
  if(!stat)return null;
  if(!stat.isFile())throw Error('Expected a regular file for '+record.id);
  const bytes=fs.readFileSync(record.output),hash=sha(bytes);
  if(record.pngSha256&&hash!==record.pngSha256)
    throw Error('Changed PNG '+record.id+'. Run plan again.');
  return {bytes,hash};
}
async function decode(bytes){
  const image=sharp(bytes,{failOn:'warning',limitInputPixels:settings.width*settings.height});
  const meta=await image.metadata();
  if(meta.format!=='png'||meta.width!==settings.width||meta.height!==settings.height)
    throw Error('Unexpected image format or dimensions');
  return image;
}
function saveRecords(records){
  write(manifest,JSON.stringify(records,null,2));
}
async function plan(target='requests.jsonl',backend){
  if(!/^[a-zA-Z0-9_-]+\.jsonl$/.test(target))throw Error('Choose a local .jsonl filename.');
  const previous=json(manifest);
  const known=new Map((Array.isArray(previous)?previous:[]).map(r=>[r.id,r]));
  const records=[],pending=[];
  backend??=require('./cycles.cjs').direct().backend;
  console.log('Planning Cycles renders on',backend);
  for(const job of jobsFor(build(null,backend))){
    const old=known.get(job.id);
    if(matches(job,old)){
      try{
        const png=readPng(old);
        if(png){
          // An interrupted batch may have finished frames without checksums.
          if(!old.pngSha256)await (await decode(png.bytes)).raw().toBuffer();
          records.push({...job,generation:old.generation,output:old.output,pngSha256:png.hash});
          continue;
        }
      }catch(e){console.warn('Rebaking '+job.id+'. '+e.message)}
    }
    // Never let an earlier PNG satisfy an outstanding render by its presence.
    let generation=1;
    while(fs.lstatSync(frame(job,generation),{throwIfNoEntry:false}))generation++;
    const output=frame(job,generation);
    records.push({...job,generation,output});
    const {changes,key,...request}=job;
    pending.push(JSON.stringify({...request,output})+'\n');
  }
  saveRecords(records);
  write(path.join(work,target),pending.join(''));
  console.log(records.length+' total, '+pending.length+' to render in '+target);
}
async function pack(partial=false){
  const records=json(manifest);
  const backend=records?.[0]?.backend||'CPU';
  if(!require('./cycles.cjs').labels.includes(backend))throw Error('Unknown device in render plan.');
  const renderer=build(null,backend),jobs=jobsFor(renderer);
  if(!Array.isArray(records)||records.length!==jobs.length||
     jobs.some((job,i)=>!matches(job,records[i])))
    throw Error('Missing or outdated render plan. Run node composer/bake.cjs plan again.');
  const originalPlan=digest(records),plates=[],encoded=[];
  for(const [i,job] of jobs.entries()){
    const record=records[i],png=readPng(record);
    if(!png){
      if(partial)continue;
      throw Error('Missing frame '+job.id+'. Render the outstanding requests before packing.');
    }
    const image=await decode(png.bytes);
    const bytes=await image.webp({quality:92,effort:5,smartSubsample:true}).toBuffer();
    const file='composer/plates/'+job.id+'.webp',sha256=sha(bytes);
    record.pngSha256=png.hash;
    plates.push({changes:job.changes,file,sha256});
    encoded.push({file:path.join(root,file),bytes,sha256});
  }
  if(digest(build(null,backend))!==digest(renderer)||digest(json(manifest))!==originalPlan)
    throw Error('Renderer or plan changed during encoding. Run plan again.');
  // Validate and encode the entire batch before changing any published files.
  for(const {file,bytes,sha256} of encoded){
    if(!fs.existsSync(file)||sha(fs.readFileSync(file))!==sha256)write(file,bytes);
  }
  const {quality,width,samples,seed}=settings;
  const result={model:C.catalog.model,quality,width,samples,seed,build:renderer,defaults:C.create().values,plates};
  const source="// Generated by bake.cjs.\n(function(p){if(typeof module==='object'&&module.exports)module.exports=p;else globalThis.CabinetPlates=p;})("+JSON.stringify(result,null,1)+");\n";
  const script=path.join(__dirname,'previews.js');
  if(!fs.existsSync(script)||fs.readFileSync(script,'utf8')!==source)write(script,source);
  saveRecords(records);
  console.log(plates.length+' bundled previews.');
}
async function main([command,arg,...other]){
  if(!other.length&&command==='plan')return plan(arg);
  if(!other.length&&command==='pack'&&(!arg||arg==='--partial'))return pack(!!arg);
  throw Error('Use node bake.cjs plan [requests.jsonl] | pack [--partial]');
}
module.exports={jobsFor,plan,pack};
if(require.main===module)main(process.argv.slice(2)).catch(e=>{console.error(e.message);process.exitCode=1;});
