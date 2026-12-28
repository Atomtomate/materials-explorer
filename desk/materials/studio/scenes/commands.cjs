'use strict';
// A single opt-in room study for Explorer's existing command transports.
// No render worker, input paths, shared state or scene placement dependencies.
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const M=require('./model.js');
const {model,room,entries}=M;
const times=entries.map(e=>e.time), lamps=['auto','on','off'];
const methods=['catalog','describe','schema','new','validate','patch','lock','resolve','diff','link','sweep'];
const axes={
  'mood.time':{type:'string',default:'06:15',options:times,description:
    'Local hour of the observatory. Drives sun, sky, reflected light, pilot lights and automatic reading light.'},
  'mood.lamp':{type:'string',default:'auto',options:lamps,description:
    'Auto follows time. On or off holds the reading lamp across the day. A lock protects its setting and effective state.'}
};
const keys=Object.keys(axes);
const schema={
  type:'object',additionalProperties:false,required:['model','scene','mood','locks'],
  properties:{
    model:{const:model},scene:{const:room.id},
    mood:{type:'object',additionalProperties:false,required:['time','lamp'],
      properties:{time:{enum:times},lamp:{enum:lamps}}},
    locks:{type:'array',items:{enum:keys},uniqueItems:true,maxItems:2}
  }
};
const own=(o,k)=>Object.hasOwn(o,k);
const plain=o=>o&&typeof o==='object'&&[null,Object.prototype].includes(Object.getPrototypeOf(o));
const pointer=(base,key)=>base+'/'+key.replace(/~/g,'~0').replace(/\//g,'~1');
const available=fs.existsSync(path.join(__dirname,'frames','samples.js'))?require('./frames/samples.js'):null;
// The art-directed prints can be installed without the revised object study.
// A consumer of the original preview continues to get the control readings.
function installation(name){
  if(!['index.json','samples.js'].every(f=>fs.existsSync(path.join(__dirname,name,f))))return null;
  let index,samples;
  try{
    index=require('./'+name+'/index.json');
    samples=require('./'+name+'/samples.js');
  }catch(error){
    // A truncated optional publication must not prevent the original room
    // or other print sets from loading. Surface unrelated runtime failures.
    if(error instanceof SyntaxError)return null;
    throw error;
  }
  if(index?.scene!==room.id||!plain(index.frames)||!plain(samples?.values)||!Array.isArray(samples.patches)||
     index.width!==samples.width||index.height!==samples.height)return null;
  return {name,index,samples};
}
const printed=installation('atelier'),chamber=installation('observatory'),control=installation('no-occlusion');
const native=installation('unpainted');
function measurement(set,frame){
  const values=set.samples.values[frame];
  const sample=set.index.frames[frame];
  if(!Array.isArray(values)||values.length!==set.samples.patches.length||!sample?.webpSHA256)return null;
  return {preview:'scenes/'+set.name+'/'+frame+'.webp',webpSHA256:sample.webpSHA256,
    relativeLuminancePercent:Object.fromEntries(set.samples.patches.map((p,i)=>[p.name,values[i]]))};
}
function impression(set,frame,source){
  if(!set)return null;
  const {index}=set,record=index.frames[frame];
  const measured=measurement(set,frame);
  if(!measured||!record.light?.reading||!index.fixed?.geometrySHA256)return null;
  const {sun,sky,reading}=record.light;
  return {version:index.version,...measured,geometrySHA256:index.fixed.geometrySHA256,
    sun:{...sun},sky:{...sky},reading:{on:reading.on,source,power:reading.power,emission:reading.emission}};
}
function observatoryAt(current){
  const {frame,rig}=current;
  const record=impression(chamber,frame,rig.reading.source);
  if(!record)return null;
  const {index}=chamber;
  record.backend=index.backend;
  record.size=[index.width,index.height];
  if(native&&native.index.inputs===index.inputs&&
     index.frames[frame].rgbSourceSHA256===native.index.frames[frame]?.rgbSourceSHA256){
    record.unpainted=measurement(native,frame);
  }
  if(control&&control.index.inputs===index.inputs&&control.index.mask?.webpSHA256&&Array.isArray(index.fields)&&
     index.frames[frame].controls?.webpSHA256&&index.frames[frame].controls.webpSHA256===control.index.frames[frame]?.webpSHA256){
    record.ambientOcclusion={
      fields:index.fields.map(f=>({...f})),
      without:measurement(control,frame),
      map:{preview:'scenes/no-occlusion/shelter.webp',webpSHA256:control.index.mask.webpSHA256}
    };
  }
  return record;
}
// A portable copy of the original room can omit the entire object register.
const inventory=['query.cjs','register.js','objects.json','reviews.json'].every(file=>
  fs.existsSync(path.join(__dirname,'inventory',file)))?require('./inventory/query.cjs'):null;

function url(spec,ref){
  const u=pathToFileURL(path.join(__dirname,'index.html'));
  const {time,lamp}=spec.mood;
  const hash=new URLSearchParams({time});
  if(lamp!=='auto')hash.set('lamp',lamp);
  if(spec.locks.length)hash.set('lock',spec.locks.map(k=>k.slice(5)).join(','));
  if(ref)hash.set('ref',M.format(M.create(ref.mood.time,ref.mood.lamp)));
  u.hash=hash.toString().replaceAll('%3A',':').replaceAll('%2C',',');
  return u.href;
}
function resolve(spec){
  const current=M.resolve(spec);
  const {frame}=current;
  const atelier=impression(printed,frame,current.rig.reading.source);
  const observatory=observatoryAt(current);
  const values=available?.values[frame];
  const brightness=values&&Object.fromEntries(available.patches.map((p,i)=>[p.name,values[i]]));
  return {...current,preview:'scenes/frames/'+frame+'.webp',
    ...(inventory?.edition?{revised:inventory.edition.resolve(current)}:{}),
    ...(atelier?{atelier}:{}),
    ...(observatory?{observatory}:{}),
    ...(brightness?{relativeLuminancePercent:brightness}:{})};
}
function diff(a,b){
  const left=resolve(a),right=resolve(b);
  const changes=(before,after)=>Object.keys(before).filter(k=>before[k]!==after[k])
    .map(path=>({path,before:before[path],after:after[path]}));
  const authored=s=>Object.fromEntries(keys.map(k=>[k,s.spec.mood[k.slice(5)]]));
  const lights=({rig})=>({'sun.elevation':rig.sun.elevation,'sun.azimuth':rig.sun.azimuth,
    'sun.kelvin':rig.sun.kelvin,'sun.energy':rig.sun.energy,'sky.day':rig.sky.day,
    'sky.after':rig.sky.after,'sky.haze':rig.sky.haze,'reading.on':rig.reading.on,
    'reading.source':rig.reading.source});
  return {values:changes(authored(left),authored(right)),lights:changes(lights(left),lights(right)),
    locks:{before:left.spec.locks,after:right.spec.locks},url:url(right.spec,left.spec),
    frames:[left,right].map(({frame,preview,relativeLuminancePercent,revised,atelier,observatory})=>({frame,preview,
      ...(revised?{revised}:{}),
      ...(atelier?{atelier}:{}),
      ...(observatory?{observatory}:{}),
      ...(relativeLuminancePercent?{relativeLuminancePercent}:{})}))};
}
function sweep(spec,input,fail){
  const paths=Array.isArray(input)?input:plain(input)?Object.keys(input):[];
  if(!paths.length||paths.length>keys.length||new Set(paths).size!==paths.length||
     Array.from(paths).some(k=>!keys.includes(k)))fail('ARGUMENTS','/axes','Choose distinct room controls.',keys);
  let rows=[{}];
  // The catalog orders the axes. Each explicit list keeps the caller's order.
  for(const key of keys){
    if(!paths.includes(key))continue;
    const choices=Array.isArray(input)?axes[key].options:input[key];
    if(!Array.isArray(choices)||!choices.length||choices.length>axes[key].options.length||
        Array.from(choices).some(v=>!axes[key].options.includes(v))||new Set(choices).size!==choices.length)
      fail('INVALID_VALUE','/axes/'+key,'Choose distinct values from this study.',axes[key].options);
    rows=rows.flatMap(row=>choices.map(v=>({...row,[key]:v})));
  }
  return checked(()=>rows.map(row=>M.patch(spec,row)),fail);
}

// The room model reports field IDs. Document errors and locks point into the
// saved design. In an edit the entire dotted ID is one JSON member name.
function checked(run,fail,{prefix='',edits}={}){
  try{return run();}
  catch(error){
    const {field,message}=error;
    if(!field)throw error;
    const code=message.endsWith('locked by this study')?'LOCKED':
      message.endsWith('unknown field')?'UNKNOWN_FIELD':
      message.endsWith('missing field')?'MISSING_FIELD':
      message.endsWith('expected a record')?'EXPECTED_OBJECT':'INVALID_VALUE';
    if(field==='edits')fail(code,'/'+edits,'Expected a JSON object for '+edits+'.');
    if(field.startsWith('edits.')){
      const key=field.slice(6);
      fail(code,pointer('/'+edits,key),'Unknown room control '+key+'.',keys);
    }
    if(edits&&code==='INVALID_VALUE'&&keys.includes(field))
      fail(code,pointer('/'+edits,field),message,axes[field].options);
    const path=field.startsWith('room.')?pointer(prefix,field.slice(5)):
      field.startsWith('mood.')?pointer(prefix+'/mood',field.slice(5)):pointer(prefix,field);
    fail(code,path,message,axes[field]?.options);
  }
}

function execute(method,p,fail){
  if(!methods.includes(method))
    fail('COMMAND','/method','Choose a room command. Use the supplied frames or the source-only renderer.',methods);
  if(own(p,'design')||own(p,'example')||own(p,'library')||own(p,'concepts'))
    fail('ARGUMENTS','','Inspect other collections separately from a room.');
  if(own(p,'spec')&&own(p,'model'))fail('ARGUMENTS','','Use either a complete room specification or a model.');
  const document=(s,prefix='')=>{
    if(!plain(s))fail('EXPECTED_OBJECT',prefix||'/spec','Expected a complete room design.');
    return checked(()=>M.parse(s),fail,{prefix});
  };
  const edit=(s,edits)=>checked(()=>M.patch(s,p[edits]),fail,{edits});
  switch(method){
    case 'catalog':
      if(own(p,'objects')){
        if(!inventory)fail('UNKNOWN_FIELD','/objects','This copy has no room object register.');
        return inventory.query(p.objects,fail);
      }
      return {model,scene:room,topic:'Mood',axes,methods,
        ...(inventory?{objects:inventory.index()}:{}),
        times:entries.map(({time,name,lamp})=>({time,name,automaticLamp:lamp})),
        examples:[M.create(),M.create('00:00')],url:url(M.create())};
    case 'describe':
      if(own(p,'component')||own(p,'asset'))fail('ARGUMENTS','','Choose one Mood field.',keys);
      if(own(p,'path')){
        if(!keys.includes(p.path))fail('UNKNOWN_FIELD','/path','Unknown room field.',keys);
        return {path:p.path,...axes[p.path]};
      }
      return {model,scene:room.id,topic:'Mood',methods,paths:keys};
    case 'schema':return schema;
    case 'new':{
      const spec=own(p,'values')?edit(M.create(),'values'):M.create();
      return own(p,'locks')?document({...spec,locks:p.locks}):spec;
    }
    case 'validate':return document(p.spec);
    case 'resolve':return resolve(document(p.spec));
    case 'patch':return edit(own(p,'spec')?document(p.spec):M.create(),'changes');
    case 'lock':return document({...document(p.spec),locks:p.locks});
    case 'sweep':return sweep(document(p.spec),p.axes,fail);
    case 'link':return {url:url(document(p.spec))};
    case 'diff':
      if(p.b?.model!==model)fail('WRONG_MODEL','/b/model','Use two room designs.',[model]);
      return diff(document(p.a,'/a'),document(p.b,'/b'));
  }
}
module.exports={model,execute,schema,axes,resolve,inventory};
