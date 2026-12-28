/* This file is the only definition of the dial contract. No I/O, implicit state or sampling. */
(function (root, factory) {
  'use strict';
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Nocturne = api;
})(globalThis, () => {
  'use strict';
  const model = 'nocturne.volume@1';
  const all = (x) => Object.keys(x);
  const own = (o,k) => Object.prototype.hasOwnProperty.call(o,k);
  function freeze(obj) {
    if (obj && typeof obj === 'object') {
      Object.values(obj).forEach(freeze);
      Object.freeze(obj);
    }
    return obj;
  }
  const axes = freeze({
    'trim.alloy': {
      title:'Trim', label:'Trim alloy', group:'Surface', type:'string', default:'brass',
      target:'Dial › bezel, hand, plates and decorative work',
      description:'Changes the three trim finishes together. Fasteners, enamel and leather stay fixed.',
      options:[
        {value:'brass',label:'Brass',colors:['e3b577','ffdb93','966533','c39960','f3da9f','87603c']},
        {value:'copper',label:'Copper',colors:['f3895d','ffa17c','8c3c25','d66b41','ffae80','8f4129']},
        {value:'nickel',label:'Nickel',colors:['c2d0db','eef5ff','63727e','afbfcb','e6f4ff','718598']}
      ]},
    'scene.light':{
      title:'Light', label:'Lighting rig', group:'Scene', type:'string', default:'bench',
      target:'Scene › lights',
      description:'Changes the light sources across the whole dial. The illustrated view uses matching tints and shadow directions.',
      options:[
        {value:'bench',label:'Workbench',description:'Five area lights with a broad key from the upper left.'},
        {value:'window',label:'Window',description:'Four lights with a cool key from the left.'},
        {value:'lamp',label:'Lamplight',description:'Four lights with an amber key from the right.'}
      ]},
    'dial.detail':{
      title:'Detail',label:'Construction detail', group:'Object', type:'integer', default:5,
      target:'Dial › assembly',
      description:'Each level names a specific set of parts. The volume stays at 65%.',
      options:[
        {value:1,label:'Minimal',parts:'Plain hand, narrow rim and two stops',craft:'Smooth rim and unmarked arc',type:'Volume label'},
        {value:2,label:'Graduated',parts:'Plain hand and 51 scale divisions',craft:'Marked scale',type:'Volume label'},
        {value:3,label:'Instrument',parts:'Ribbed bezel, eight screws and a numbered scale',craft:'Knurled hub and turned rings',type:'Name, volume label and even numerals'},
        {value:4,label:'Engraved',parts:'Jeweled hand and a pair of solid side plates',craft:'Scrolls, guilloche and saddle stitching',type:'Name, volume label and even numerals'},
        {value:5,label:'Openwork',parts:'Jeweled hand, two open plates and six exposed side wheels',craft:'Open metalwork, guilloche and saddle stitching',type:'Name, volume label and even numerals'}
      ]},
    'view.style':{
      title:'Rendering',label:'Rendering style', group:'Presentation', type:'string', default:'physical',
      target:'View › shader',
      description:'Changes shading on the same model. Geometry, trim assignment and camera stay fixed.',
      options:[{value:'physical',label:'Realistic',description:'Lit surfaces, reflections and relief.'},
               {value:'print',label:'Illustrated',description:'Flat color bands based on surface normals.'}]
    }
  });
  const keys=freeze(all(axes));
  const options=k=>axes[k].options.map(x=>x.value);
  const facets=freeze([
    {group:'Scene',id:11,title:'Context',fixed:'Nocturne music cabinet · volume control'},
    {group:'Scene',id:3,title:'Atmosphere',path:'scene.light'},
    {group:'Scene',id:12,title:'Composition',fixed:'Centered dial · 64.8 mm lens · 2∶1 frame'},
    {group:'Object',id:2,title:'Elements',from:'dial.detail',property:'parts'},
    {group:'Object',id:6,title:'Geometry',fixed:'Circular face · 270° sweep · pointer at 40.5° clockwise from vertical'},
    {group:'Object',id:4,title:'Detail',path:'dial.detail'},
    {group:'Surface',id:1,title:'Materials',path:'trim.alloy',suffix:' trim · blue enamel · russet leather'},
    {group:'Surface',id:7,title:'Craftsmanship',from:'dial.detail',property:'craft'},
    {group:'Surface',id:10,title:'Condition',fixed:'Fixed finish recipe · satin, polished and darkened trim'},
    {group:'Presentation',id:5,title:'Rendering',path:'view.style'},
    {group:'Presentation',id:9,title:'Lettering',from:'dial.detail',property:'type',suffix:' · Georgia'},
    {group:'Response',id:8,title:'Mechanics',unsupported:'Static at 65%. No motion simulation.'},
    {group:'Response',id:13,title:'Sound and touch',unsupported:'No sound or haptic output.'}
  ]);
  const rigs={
    bench:{
      tint:[1,1,1], direction:[-.44,.55,.72],
      sources:[
        ['North window',[-3.1,2.1,5],3.7,4.4,425,[1,.91,.8]],
        ['Narrow return',[4.8,1,3.8],.9,5.3,210,[.86,.94,1]],
        ['Skylight',[-.4,4.5,2.4],5.5,.9,175,[1,.85,.66]],
        ['Long work light',[-2.2,-4.8,2.1],4.3,.54,80,[1,.78,.54]],
        ['Card',[1.2,-1.7,6.1],1.1,3.6,70,[1,.94,.87]]
      ]},
    window:{
      tint:[.66,.93,1.26], direction:[-.72,.22,.64],
      sources:[
        ['Window',[-4.3,1.4,3.3],2.6,5.5,530,[.45,.74,1],[-1,0,0]],
        ['Blue rim',[1,5.6,1],5.4,.7,250,[.35,.61,1]],
        ['Return',[3,-1,5],.7,3,155,[.99,.89,.75]],
        ['Transom',[-1,2.3,6.5],4,.72,126,[.49,.77,1]]
      ]},
    lamp:{
      tint:[1.05,.60,.28],direction:[.74,.29,.60],
      sources:[
        ['Oil lamp',[3.5,1.3,2.7],1.65,2.1,285,[1,.39,.115],[1,0,0]],
        ['Strip',[-3.3,-4.6,2.1],4,.65,160,[1,.57,.23]],
        ['Window',[-4,1.2,2],1.5,3.5,78,[.36,.52,.76]],
        ['Reflector',[-.9,2,6],2.5,4,125,[1,.69,.36]]
      ]}
  };
  for(const rig of Object.values(rigs))rig.sources=rig.sources.map(
    ([name,position,width,height,powerW,rgb,target=[0,0,.25]])=>({name,position,width,height,powerW,rgb,target})
  );
  const build={
    camera:{lensMm:64.8,position:[0,-3.35,15.2],target:[0,0,.24]},
    volumePercent:65,pointerClockwiseDeg:40.5,seed:23,samples:{physical:14,print:9},
    colorOrder:['satin','edge','darkened','printSatin','printEdge','printDarkened'],
    trim:{satin:{metallic:.96,roughness:.28},edge:{metallic:.97,roughness:.20},darkened:{metallic:.93,roughness:.37}},
    rigs
  };
  const catalog=freeze({model,axes,facets,build,plate:{width:1120,height:560,format:'webp'},
    count:keys.reduce((total,k)=>total*options(k).length,1)});
  const schema=freeze({
    $schema:'https://json-schema.org/draft/2020-12/schema',title:'Nocturne volume dial',
    type:'object',additionalProperties:false,required:['model','values','locks'],
    properties:{
      model:{const:model},
      values:{type:'object',additionalProperties:false,required:keys,properties:
        Object.fromEntries(keys.map(k=>[k,{type:axes[k].type,enum:options(k),title:axes[k].label,default:axes[k].default}]))},
      locks:{type:'array',uniqueItems:true,items:{type:'string',enum:keys}}
    }
  });
  class InputError extends Error {
    constructor(code,path,message,allowed) {
      super(message);
      this.name='InputError';
      this.issue={code,path,message,...(allowed?{allowed}:{})};
    }
  }
  function fail(...args){throw new InputError(...args)}
  // JSON.parse accepts repeated property names. Reject these before they can hide an edit.
  // Decode bytes before parsing so malformed labels cannot acquire replacement characters.
  function parse(input){
    let raw;
    if(typeof input==='string')raw=input.replace(/^\uFEFF/,'');
    else if(ArrayBuffer.isView(input)||input instanceof ArrayBuffer){
      try{raw=new TextDecoder('utf-8',{fatal:true}).decode(input)}
      catch{fail('ENCODING','','Expected UTF-8 JSON text.')}
    }else fail('INVALID_JSON','','Expected JSON text.');
    let data;
    try {data=JSON.parse(raw)}catch{fail('INVALID_JSON','','Malformed JSON. Check names, commas and quotation marks.')}
    const stack=[];
    for(const m of raw.matchAll(/"(?:[^"\\]|\\.)*"|[{}[\],]/g)){
      const token=m[0],parent=stack.at(-1);
      if(token==='{'||token==='[')stack.push({key:0,names:token==='{'?new Set():null});
      else if(token==='}'||token===']')stack.pop();
      else if(token===','){if(!parent.names)parent.key++;}
      else if(parent?.names&&/^\s*:/.test(raw.slice(m.index+token.length))){
        const key=JSON.parse(token);
        parent.key=key;
        if(parent.names.has(key)){
          const path=stack.map(item=>'/'+String(item.key).replace(/~/g,'~0').replace(/\//g,'~1')).join('');
          fail('DUPLICATE_FIELD',path,'Duplicate JSON key '+key+'.');
        }
        parent.names.add(key);
      }
    }
    return data;
  }
  function record(x,path) {
    if (!x || typeof x!=='object' || Array.isArray(x) ||
        ![Object.prototype,null].includes(Object.getPrototypeOf(x)))
      fail('EXPECTED_OBJECT',path,'Expected a JSON object.');
  }
  function checkNames(x,names,path,complete=false) {
    record(x,path);
    for(const k of all(x).sort())if(!names.includes(k))
      fail('UNKNOWN_FIELD',path+'/'+k,'Unknown field '+k+'.',names);
    if(complete)for(const k of names)if(!own(x,k))
      fail('MISSING_FIELD',path+'/'+k,'Missing '+k+'.');
  }
  function value(k,v){
    if (!options(k).includes(v))
      fail('INVALID_VALUE','/values/'+k,'Invalid '+axes[k].label.toLowerCase()+'.',options(k));
    return v;
  }
  function checkedKeys(list,path){
    if(!Array.isArray(list))fail('EXPECTED_LIST',path,'Expected an array of field names.',keys);
    for (let i=0;i<list.length;i++){
      if(!keys.includes(list[i]))fail('UNKNOWN_FIELD',path+'/'+i,'Unknown field.',keys);
      if(list.indexOf(list[i])!==i)fail('DUPLICATE_FIELD',path+'/'+i,'Field is listed twice.');
    }
    return keys.filter(k=>list.includes(k));
  }
  function canonical(doc) {
    checkNames(doc,['model','values','locks'],'',true);
    if(doc.model!==model)fail('WRONG_MODEL','/model','Unsupported model or version.',[model]);
    checkNames(doc.values,keys,'/values',true);
    const values=Object.fromEntries(keys.map(k=>[k,value(k,doc.values[k])]));
    return freeze({model,values,locks:checkedKeys(doc.locks,'/locks')});
  }
  function create(values={},locks=[]){
    checkNames(values,keys,'/values');
    const exact=Object.fromEntries(keys.map(k=>[k,own(values,k)?values[k]:axes[k].default]));
    return canonical({model,values:exact,locks});
  }
  function guard(doc,k){
    if(doc.locks.includes(k)) fail('LOCKED','/values/'+k,axes[k].label+' is locked.');
  }
  function patch(doc,changes){
    const base=canonical(doc);
    checkNames(changes,keys,'/values');
    for (const k of keys)if(own(changes,k))guard(base,k);
    return canonical({...base,values:{...base.values,...changes}});
  }
  function locks(doc,list) {return canonical({...canonical(doc),locks:list})}
  function link(doc) {return 'index.html#spec='+encodeURIComponent(JSON.stringify(canonical(doc)))}
  function fromHash(hash) {
    if(typeof hash!=='string'||!hash.startsWith('#spec='))fail('INVALID_LINK','','Expected a specification link.');
    let raw;
    try {raw=decodeURIComponent(hash.slice(6))}catch{fail('INVALID_LINK','','Malformed specification link.')}
    return canonical(parse(raw));
  }
  function option(k,v){
    if(!keys.includes(k))fail('UNKNOWN_FIELD','/values','Unknown field.',keys);
    value(k,v);
    return axes[k].options.find(o=>o.value===v);
  }
  function resolve(doc){
    const spec=canonical(doc), v=spec.values;
    const id=[v['view.style'],v['trim.alloy'],v['scene.light'],v['dial.detail']].join('-');
    const properties=facets.map(f=>{
      const path=f.path||f.from;
      const o=path?option(path,v[path]):null;
      const mode=f.path?'input':f.from?'derived':f.fixed?'fixed':'unsupported';
      const text=(f.fixed||f.unsupported||(o[f.property||'label']))+(f.suffix||'');
      return {id:f.id,group:f.group,title:f.title,mode,...(path?{path}:{}),text};
    });
    const rig=build.rigs[v['scene.light']];
    const colors=option('trim.alloy',v['trim.alloy']).colors;
    const physical=v['view.style']==='physical';
    const bindings={
      camera:build.camera,volumePercent:build.volumePercent,pointerClockwiseDeg:build.pointerClockwiseDeg,
      trim:Object.fromEntries(Object.keys(build.trim).map((name,i)=>[name,physical?
        {...build.trim[name],baseHex:colors[i]}:{baseHex:colors[i+3]}])),
      lighting:physical?{sources:rig.sources}:{tint:rig.tint,direction:rig.direction},
      assembly:v['dial.detail'],seed:build.seed,samples:build.samples[v['view.style']]
    };
    return freeze({spec,id,plate:'plates/'+id+'.webp',href:link(spec),bindings,properties});
  }
  function sweep(doc,list){
    const base=canonical(doc), vary=checkedKeys(list,'/vary');
    if(!vary.length)fail('EMPTY_SWEEP','/vary','Name at least one field.',keys);
    for(const k of vary)guard(base,k);
    let result=[base];
    for(const k of vary)result=result.flatMap(item=>options(k).map(v=>patch(item,{[k]:v})));
    return result;
  }
  function diff(a,b){
    a=canonical(a); b=canonical(b);
    const values=keys.filter(k=>a.values[k]!==b.values[k]).map(k=>({path:k,before:a.values[k],after:b.values[k]}));
    const locks=keys.filter(k=>a.locks.includes(k)!==b.locks.includes(k)).map(k=>({path:k,locked:b.locks.includes(k)}));
    return {values,locks};
  }
  return freeze({catalog,schema,keys,option,parse,canonical,create,patch,locks,resolve,sweep,diff,link,fromHash,InputError});
});
