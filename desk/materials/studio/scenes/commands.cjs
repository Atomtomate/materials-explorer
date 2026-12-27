'use strict';
// A single opt-in room study for Explorer's existing command transports.
// No render worker, input paths, shared state or scene placement dependencies.
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const M=require('./model.js');
const {model,room,entries}=M;
const keys=['mood.time','mood.lamp'];
const times=entries.map(e=>e.time), lamps=['auto','on','off'];
const methods=['catalog','describe','schema','new','validate','patch','lock','resolve','diff','link','sweep'];
const axes={
  'mood.time':{type:'string',default:'06:15',options:times,description:
    'Local hour of the observatory. Drives sun, sky, reflected light, pilot lights and automatic reading light.'},
  'mood.lamp':{type:'string',default:'auto',options:lamps,description:
    'Auto follows time. On or off holds the reading lamp across the day. A lock protects its setting and effective state.'}
};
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
const available=fs.existsSync(path.join(__dirname,'frames','samples.js'))?require('./frames/samples.js'):null;
// The art-directed prints can be installed without the revised object study.
// A consumer of the original preview continues to get the control readings.
const printed=['index.json','samples.js'].every(name=>fs.existsSync(path.join(__dirname,'atelier',name)))?
  {index:require('./atelier/index.json'),samples:require('./atelier/samples.js')}:null;
function impression(frame,source){
  if(!printed)return null;
  const {index,samples}=printed,record=index.frames[frame];
  const values=samples.values[frame];
  if(!record||!values)return null;
  const {sun,sky,reading}=record.light;
  return {version:index.version,preview:'scenes/atelier/'+frame+'.webp',webpSHA256:record.webpSHA256,
    geometrySHA256:index.fixed.geometrySHA256,
    sun:{...sun},sky:{...sky},reading:{on:reading.on,source,power:reading.power,emission:reading.emission},
    relativeLuminancePercent:Object.fromEntries(samples.patches.map((p,i)=>[p.name,values[i]]))};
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
  const atelier=impression(frame,current.rig.reading.source);
  const values=available?.values[frame];
  const brightness=values&&Object.fromEntries(available.patches.map((p,i)=>[p.name,values[i]]));
  return {...current,preview:'scenes/frames/'+frame+'.webp',
    ...(inventory?.edition?{revised:inventory.edition.resolve(current)}:{}),
    ...(atelier?{atelier}:{}),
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
    frames:[left,right].map(({frame,preview,relativeLuminancePercent,revised,atelier})=>({frame,preview,
      ...(revised?{revised}:{}),
      ...(atelier?{atelier}:{}),
      ...(relativeLuminancePercent?{relativeLuminancePercent}:{})}))};
}
function sweep(spec,input,fail){
  const paths=Array.isArray(input)?input:plain(input)?Object.keys(input):[];
  if(!paths.length||paths.length>keys.length||new Set(paths).size!==paths.length||
     paths.some(k=>!keys.includes(k)))fail('ARGUMENTS','/axes','Choose distinct room controls.',keys);
  let rows=[{}];
  for(const key of paths){
    const choices=Array.isArray(input)?axes[key].options:input[key];
    if(!Array.isArray(choices)||!choices.length||choices.length>axes[key].options.length||
        choices.some(v=>!axes[key].options.includes(v))||new Set(choices).size!==choices.length)
      fail('INVALID_VALUE','/axes/'+key,'Choose distinct values from this study.',axes[key].options);
    rows=rows.flatMap(row=>choices.map(v=>({...row,[key]:v})));
  }
  return rows.map(row=>M.patch(spec,row));
}

function execute(method,p,fail){
  if(!methods.includes(method))
    fail('COMMAND','/method','Choose a room command. Use the supplied frames or the source-only renderer.',methods);
  if(own(p,'design')||own(p,'example')||own(p,'library')||own(p,'concepts'))
    fail('ARGUMENTS','','Inspect other collections separately from a room.');
  if(own(p,'spec')&&own(p,'model'))fail('ARGUMENTS','','Use either a complete room specification or a model.');
  const document=s=>{
    if(!plain(s))fail('EXPECTED_OBJECT','/spec','Expected a complete room design.');
    return M.parse(s);
  };
  try{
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
        const spec=own(p,'values')?M.patch(M.create(),p.values):M.create();
        return own(p,'locks')?M.parse({...spec,locks:p.locks}):spec;
      }
      case 'validate':return document(p.spec);
      case 'resolve':return resolve(document(p.spec));
      case 'patch':return M.patch(own(p,'spec')?document(p.spec):M.create(),p.changes);
      case 'lock':return M.parse({...document(p.spec),locks:p.locks});
      case 'sweep':return sweep(document(p.spec),p.axes,fail);
      case 'link':return {url:url(document(p.spec))};
      case 'diff':
        if(p.b?.model!==model)fail('WRONG_MODEL','/b/model','Use two room designs.',[model]);
        return diff(document(p.a),document(p.b));
    }
  }catch(error){
    if(!error.field)throw error;
    const field=error.field;
    const locked=error.message.endsWith('locked by this study');
    const invalid=error.message.endsWith('unknown field');
    const pointer='/'+field.replace(/^edits\./,method==='new'?'values/':'changes/').replace(/^room\./,'');
    fail(locked?'LOCKED':invalid?'UNKNOWN_FIELD':'INVALID_VALUE',pointer,error.message,axes[field]?.options);
  }
}
module.exports={model,execute,schema,axes,resolve,inventory};
