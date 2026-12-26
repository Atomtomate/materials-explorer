/* Additive scene model. Both script and Node builds use the original
 * Instrument engine for common inputs, graph bindings, rigs and mechanism. */
(function(root,factory){
  'use strict';
  if(typeof module==='object'&&module.exports)
    module.exports=factory(require('../scenes/engine.js'),require('./source.js'));
  else root.Station=factory(root.Instrument,root.StationData);
})(globalThis,(I,data)=>{
  'use strict';
  const base=I.catalog,{host,lamp,dimensions}=data;
  const {model}=dimensions,{InputError,parse}=I;
  const own=(o,k)=>Object.hasOwn(o,k);
  const objectOf=(keys,value)=>Object.fromEntries(keys.map(k=>[k,value(k)]));
  const select=(o,keys)=>objectOf(keys,k=>o[k]);
  const pointer=(path,key)=>path+'/'+key.replace(/~/g,'~0').replace(/\//g,'~1');
  function fail(...args){throw new InputError(...args);}
  function freeze(o){
    if(o&&typeof o==='object'&&!Object.isFrozen(o)){
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  function fields(obj,allowed,path,complete=false){
    if(!obj||typeof obj!=='object'||Array.isArray(obj)||![null,Object.prototype].includes(Object.getPrototypeOf(obj)))
      fail('EXPECTED_OBJECT',path,'Expected a JSON object.');
    for(const k of Object.keys(obj).sort())
      if(!allowed.includes(k))fail('UNKNOWN_FIELD',pointer(path,k),'Unknown field '+k+'.',allowed);
    if(complete)for(const k of allowed)
      if(!own(obj,k))fail('MISSING_FIELD',pointer(path,k),'Missing '+k+'.');
  }
  function list(value,path){
    if(!Array.isArray(value))fail('EXPECTED_LIST',path,'Expected an array.');
  }
  function index(items,path){
    list(items,path);
    const table=new Map();
    for(const [i,item] of items.entries()){
      const p=path+'/'+i+'/id';
      if(typeof item?.id!=='string'||!item.id)fail('MISSING_ID',p,'Expected a stable identifier.');
      if(table.has(item.id))fail('DUPLICATE_ID',p,'Duplicate identifier '+item.id+'.');
      table.set(item.id,item);
    }
    return table;
  }
  function same(actual,expected,path,code='INCONSISTENT_SCENE'){
    if(Array.isArray(expected)){
      list(actual,path);
      if(actual.length!==expected.length)fail(code,path,'Expected '+expected.length+' entries.');
      expected.forEach((v,i)=>same(actual[i],v,path+'/'+i,code));
    }else if(expected&&typeof expected==='object'){
      fields(actual,Object.keys(expected),path,true);
      for(const [k,v] of Object.entries(expected))
        same(actual[k],v,pointer(path,k),k==='version'?'UNKNOWN_VERSION':code);
    }else if(actual!==expected)fail(code,path,'Expected '+JSON.stringify(expected)+' for this scene.',[expected]);
  }
  function paths(names,path){
    list(names,path);
    for(const [i,k] of names.entries()){
      if(!keys.includes(k))fail('UNKNOWN_FIELD',path+'/'+i,'Unknown field.',keys);
      if(names.indexOf(k)!==i)fail('DUPLICATE_FIELD',path+'/'+i,'Field is listed twice.');
    }
    return keys.filter(k=>names.includes(k));
  }

  const lampKeys=Object.keys(dimensions.axes);
  const keys=[...I.keys,...lampKeys];
  const axes={...base.axes};
  axes['scene.host']={...axes['scene.host'],default:host.id,options:[{value:host.id,label:host.name}],
    description:'Mount the gauge and the signal lamp on the same station panel.'};
  axes['scene.view']={...axes['scene.view'],description:'Frame the whole panel, gauge, movement or signal.',
    options:[...axes['scene.view'].options,{value:'lamp',label:'Lamp'}]};
  for(const [k,v] of Object.entries(host.defaults))
    axes[k]={...axes[k],default:v,description:k==='scene.yawDeg'?
      'Turn around the selected focus.':'Raise or lower the camera around the selected focus.'};
  for(const [k,{like,...extra}] of Object.entries(dimensions.axes))
    axes[k]={...(like?axes[like]:{}),...extra,component:'lamp'};
  for(const k of ['alloy','wear','roughness']){
    const key='materials.'+k;
    axes[key]={...axes[key],affects:[...axes[key].affects,'inherited lamp '+k]};
  }
  const options=a=>[...(a.inherits?[null]:[]),...a.options.map(o=>o.value)];
  function checked(k,v,path='/values/'+k){
    const a=axes[k];
    if(a.inherits&&v===null)return null;
    if(a.options){
      const allowed=options(a);
      if(!allowed.includes(v))fail('INVALID_VALUE',path,'Invalid '+a.label.toLowerCase()+'.',allowed);
    }else if(a.type==='string'){
      // Reuse the exact one-line Unicode caption rule from the gauge model.
      try{return I.recipe('Caption',{[k]:v}).changes[k];}
      catch(e){if(!e.issue)throw e;fail(e.issue.code,path,e.issue.message,e.issue.allowed);}
    }else if(!Number.isFinite(v)||v<a.min||v>a.max||Math.round(v*1000)/1000!==v||
        (Math.round(v*1000)-Math.round(a.min*1000))%Math.round(a.step*1000)!==0)
      fail('INVALID_VALUE',path,'Expected '+a.min+' to '+a.max+' in steps of '+a.step+'.');
    return v===0?0:v;
  }

  const materials=[...base.materials,...data.materials];
  const stock=index(materials,'/materials');
  const slotKeys={hardware:'materials.alloy',leather:'materials.leather',
    lampHousing:'lamp.alloy',lampLens:'lamp.lens'};
  function material(slot,id){
    const item=stock.get(id),path='/bindings/'+slot.id;
    if(!item)fail('UNKNOWN_MATERIAL',path,'Unknown material.',[...stock.keys()]);
    if(item.type!==slot.type)fail('WRONG_MATERIAL',path,'Expected a '+slot.type+' material.');
    return {id,version:item.version};
  }
  function bindings(def,values){
    return Object.fromEntries(def.slots.map(slot=>[slot.id,
      material(slot,own(slotKeys,slot.id)?values[slotKeys[slot.id]]:slot.id)]));
  }
  const sockets=index(host.sockets,'/host/sockets');
  function socket(id,def){
    const s=sockets.get(id),p='/host/sockets/'+id;
    if(!s)fail('UNKNOWN_SOCKET',p,'Missing socket.');
    same(s.frame,'mount.back',p+'/frame','UNKNOWN_FRAME');
    const frame=index(def.attachments,'/attachments').get(s.frame);
    if(!frame)fail('UNKNOWN_FRAME',p+'/frame','Missing rear attachment.');
    same(frame.originMm,[0,0,0],p+'/originMm','INVALID_TRANSFORM');
    same(frame.rotationDeg,[0,0,0],p+'/rotationDeg','INVALID_TRANSFORM');
    same(s.rotationDeg,[0,0,0],p+'/rotationDeg','INVALID_TRANSFORM');
    if(!Array.isArray(s.originMm)||s.originMm.length!==3||!s.originMm.every(Number.isFinite))
      fail('INVALID_TRANSFORM',p+'/originMm','Expected three millimetre positions.');
    return {socket:id,frame:s.frame,transform:{translationMm:s.originMm,rotationDeg:s.rotationDeg,scale:1}};
  }
  const instrument=socket('instrument',base.component),signal=socket('signal',lamp);
  const shifted=point=>point.map((x,i)=>x+instrument.transform.translationMm[i]);
  const views={
    gauge:{...base.views.gauge,centerMm:shifted(base.views.gauge.centerMm)},
    movement:{...base.views.movement,centerMm:shifted(base.views.movement.centerMm),
      withoutPlatesMm:shifted(base.views.movement.withoutPlatesMm)},
    lamp:host.views.lamp
  };
  function camera(values){
    const view=values['scene.view'],frame=view==='full'?host.full:views[view];
    const centerMm=frame.withoutPlatesMm&&values['gauge.construction']<4?frame.withoutPlatesMm:frame.centerMm;
    return {view,yawDeg:values['scene.yawDeg'],tiltDeg:values['scene.tiltDeg'],projection:'orthographic',
      centerMm,spanMm:frame.spanMm,rollDeg:frame.rollDeg};
  }

  // Only fully frozen, locally constructed specs enter this cache. External
  // objects always pass through the complete graph and mirror checks below.
  const resolved=new WeakMap();
  function projection(values,locks,target='cuff'){
    return I.create({...select(values,I.keys),'scene.host':target,
      'scene.view':values['scene.view']==='lamp'?'full':values['scene.view']},
      locks.filter(k=>I.keys.includes(k)));
  }
  function create(input={},locks=[]){
    fields(input,keys,'/values');
    const authored=objectOf(keys,k=>checked(k,own(input,k)?input[k]:axes[k].default));
    const ordered=paths(locks,'/locks');
    const common=I.resolve(projection(authored,ordered));
    const values={...common.values,'scene.host':host.id,'scene.view':authored['scene.view']};
    const sources={...common.sources};
    for(const k of lampKeys){
      const inherited=authored[k]===null;
      sources[k]=inherited?axes[k].inherits:k;
      values[k]=inherited?values[sources[k]]:authored[k];
    }
    const instances=[
      {...common.instances[0],component:host.component,bindings:bindings(host,values)},
      {...common.instances[1],...instrument},
      {id:'lamp',parent:'host',component:lamp.id,...signal,bindings:bindings(lamp,values),
        overrides:select(authored,lampKeys.filter(k=>authored[k]!==null))}
    ];
    const spec=freeze({model,values:authored,locks:ordered,instances,materials:common.materials,
      environment:common.spec.environment,camera:camera(values),output:host.output,seed:common.seed});
    resolved.set(spec,freeze({...common,spec,values,sources,instances,camera:spec.camera,output:spec.output}));
    return spec;
  }
  const rootFields=Object.keys(I.schema.properties);
  function checkGraph(items,expected){
    const table=index(items,'/instances');
    const at=id=>'/instances/'+items.indexOf(table.get(id));
    const codes={component:'UNKNOWN_COMPONENT',socket:'UNKNOWN_SOCKET',frame:'UNKNOWN_FRAME',
      transform:'INVALID_TRANSFORM',bindings:'INVALID_BINDING',parent:'INVALID_PARENT'};
    for(const id of table.keys())
      if(!expected.some(item=>item.id===id))fail('UNKNOWN_INSTANCE',at(id)+'/id','Unknown instance.');
    for(const id of table.keys()){
      const visited=new Set();
      let current=id;
      while(current!==null){
        const {parent}=table.get(current);
        visited.add(current);
        if(visited.has(parent))fail('CYCLE',at(current)+'/parent','Circular instance parent.');
        if(parent!==null&&!table.has(parent))
          fail('MISSING_PARENT',at(current)+'/parent','Unknown parent.',[...table.keys()]);
        current=parent;
      }
    }
    for(const item of expected){
      const actual=table.get(item.id);
      if(!actual)fail('MISSING_INSTANCE','/instances','Missing '+item.id+' instance.');
      const path=at(item.id);
      fields(actual,Object.keys(item),path,true);
      for(const [k,v] of Object.entries(item))same(actual[k],v,path+'/'+k,codes[k]);
    }
  }
  function canonical(doc){
    if(resolved.has(doc))return doc;
    fields(doc,rootFields,'');
    if(doc.model!==model)fail('WRONG_MODEL','/model','Unsupported model or version.',[model]);
    fields(doc,rootFields,'',true);
    fields(doc.values,keys,'/values',true);
    list(doc.locks,'/locks');
    const spec=create(doc.values,doc.locks);
    checkGraph(doc.instances,spec.instances);
    for(const k of ['materials','environment','camera','output','seed'])same(doc[k],spec[k],'/'+k);
    return spec;
  }
  function resolve(doc){return resolved.get(canonical(doc));}
  function guard(spec,key){
    if(spec.locks.includes(key))fail('LOCKED','/values/'+key,axes[key].label+' is locked.');
  }
  function patch(doc,changes){
    const before=resolve(doc);
    fields(changes,keys,'/values');
    for(const k of keys)if(own(changes,k))guard(before.spec,k);
    const next=create({...before.spec.values,...changes},before.spec.locks);
    const after=resolve(next);
    for(const k of before.spec.locks)if(before.values[k]!==after.values[k])
      fail('LOCKED','/values/'+k,k+' is locked and inherits from '+before.sources[k]+'.');
    return next;
  }
  function locks(doc,names){
    const spec=canonical(doc);
    return create(spec.values,paths(names,'/locks'));
  }
  function fromInstrument(doc){
    const spec=I.canonical(doc);
    guard(spec,'scene.host');
    return create({...spec.values,'scene.host':host.id},spec.locks);
  }
  function projectGauge(doc){
    const spec=canonical(doc);
    return projection(spec.values,spec.locks);
  }
  function toInstrument(doc,target='cuff'){
    const spec=canonical(doc);
    guard(spec,'scene.host');
    if(spec.values['scene.view']==='lamp')guard(spec,'scene.view');
    return projection(spec.values,spec.locks,target);
  }
  function hostChanges(id){
    checked('scene.host',id);
    return freeze({'scene.host':id,'scene.view':'full',...host.defaults});
  }
  function diff(a,b){
    const left=resolve(a),right=resolve(b);
    const delta=(x,y)=>keys.filter(k=>x[k]!==y[k]).map(path=>({path,before:x[path],after:y[path]}));
    return freeze({values:delta(left.spec.values,right.spec.values),
      locks:keys.filter(k=>left.spec.locks.includes(k)!==right.spec.locks.includes(k))
        .map(path=>({path,locked:right.spec.locks.includes(path)})),
      effective:delta(left.values,right.values),sources:delta(left.sources,right.sources)});
  }
  function link(doc){return 'index.html#spec='+encodeURIComponent(JSON.stringify(canonical(doc)));}
  function fromHash(hash){
    if(typeof hash!=='string'||!hash.startsWith('#spec='))fail('INVALID_LINK','','Expected a specification link.');
    let raw;
    try{raw=decodeURIComponent(hash.slice(6));}
    catch{fail('INVALID_LINK','','Malformed specification link.');}
    return canonical(parse(raw));
  }
  function samples(doc,k){
    const spec=canonical(doc);
    if(!keys.includes(k))fail('UNKNOWN_FIELD','/vary','Unknown field.',keys);
    const a=axes[k];
    if(a.options)return freeze(options(a));
    if(!lampKeys.includes(k)&&!own(host.defaults,k))return I.samples(projectGauge(spec),k);
    const stops=[a.min,a.max,spec.values[k]];
    if(a.inherits)stops.push(axes[a.inherits].default,spec.values[a.inherits]);
    else stops.push(a.default);
    const sorted=[...new Set(stops.filter(v=>v!==null))].sort((a,b)=>a-b);
    return freeze(a.inherits?[null,...sorted]:sorted);
  }
  function sweep(doc,vary){
    const baseSpec=canonical(doc),sampled=Array.isArray(vary);
    if(!sampled)fields(vary,keys,'/vary');
    const names=sampled?paths(vary,'/vary'):keys.filter(k=>own(vary,k));
    if(!names.length)fail('EMPTY_SWEEP','/vary','Choose at least one field.',keys);
    let patches=[{}];
    for(const k of names){
      guard(baseSpec,k);
      const path='/vary/'+k,values=sampled?samples(baseSpec,k):vary[k];
      list(values,path);
      if(!values.length)fail('EMPTY_SWEEP',path,'Choose at least one value.');
      if(patches.length*values.length>base.sweepLimit)
        fail('SWEEP_LIMIT','/vary','Choose at most '+base.sweepLimit+' combinations.');
      const seen=new Set();
      for(const [i,v] of values.entries()){
        checked(k,v,path+'/'+i);
        if(seen.has(v))fail('DUPLICATE_VALUE',path+'/'+i,'Value is listed twice.');
        seen.add(v);
      }
      patches=patches.flatMap(change=>values.map(v=>({...change,[k]:v})));
    }
    return freeze(patches.map(change=>patch(baseSpec,change)));
  }

  function recipe(name,changes){
    if(typeof name!=='string'||!/^[^\u0000-\u001f\u007f-\u009f\u2028\u2029\ud800-\udfff]{1,64}$/u.test(name))
      fail('INVALID_NAME','/name','Use a name of 1 to 64 characters.');
    name=name.trim();
    const id=name.normalize('NFC').toLowerCase().replace(/[^\p{Letter}\p{Number}]+/gu,'-').replace(/^-|-$/g,'');
    if(!id)fail('INVALID_NAME','/name','Include a letter or number in the name.');
    fields(changes,keys,'/changes');
    const names=keys.filter(k=>own(changes,k));
    if(!names.length)fail('EMPTY_RECIPE','/changes','Specify at least one change.',keys);
    return freeze({model,id,name,changes:objectOf(names,k=>checked(k,changes[k],'/changes/'+k))});
  }

  same(model,'nocturne.station@1','/model');
  same(host.id,'station','/host/id');
  same(host.component,model,'/host/component');
  same(host.version,1,'/host/version','UNKNOWN_VERSION');
  same(lamp.id,'nocturne.lamp@1','/lamp/id');
  same(lamp.units,base.component.units,'/lamp/units');
  const lampSlots=index(lamp.slots,'/lamp/slots');
  const frames=index(lamp.attachments,'/lamp/attachments');
  for(const p of index(lamp.parts,'/lamp/parts').values()){
    if(p.attachment&&!frames.has(p.attachment))fail('UNKNOWN_FRAME','/lamp/parts/'+p.id,'Unknown attachment.');
    for(const slot of p.slots)
      if(!lampSlots.has(slot))fail('INVALID_BINDING','/lamp/parts/'+p.id,'Unknown lamp slot.');
  }
  index(host.slots,'/host/slots');
  for(const m of stock.values())same(m.version,1,'/materials/'+m.id+'/version','UNKNOWN_VERSION');

  const matrixSpec={...base.matrix,values:{...base.matrix.values,'scene.host':host.id},
    locks:[...base.matrix.locks,...lampKeys]};
  function matrix(){return sweep(create(matrixSpec.values,matrixSpec.locks),matrixSpec.axes);}
  function matrixId(doc){
    const spec=canonical(doc);
    return matrixSpec.axes.map(k=>spec.values[k]).join('-');
  }
  // Keep the seven reference studies. For watches the reusable cues are the
  // finish, camera and engraving. The panel remains at its original sockets.
  const inherited=base.recipes.filter(r=>!own(r.changes,'scene.host')||r.reference)
    .map(r=>{
      if(!own(r.changes,'scene.host'))return r;
      const changes={...r.changes};
      delete changes['scene.host'];
      return {...r,name:'Worn nickel gauge on oxblood',changes};
    });
  const recipes=[...inherited,...dimensions.recipes].map(({id,name,changes,reference})=>
    ({...recipe(name,changes),id,...(reference===undefined?{}:{reference})}));
  index(recipes,'/recipes');
  const facets=base.facets.map(f=>{
    const added=lampKeys.filter(k=>axes[k].facet===f.id);
    return added.length?{...f,paths:[...(f.paths||[]),...added]}:f;
  });
  const assetChanges={...base.assetChanges,...objectOf(axes['lamp.lens'].options.map(o=>o.value),
    id=>({'lamp.lens':id}))};
  const catalog=freeze({...base,model,axes,matrix:matrixSpec,hosts:[host],views,materials,lamp,
    components:[...base.components,dimensions.component],facets,recipes,assetChanges});

  // Structural schema accepts arbitrary instance order. canonical() then
  // compares all derived values against the authored settings and versions.
  const shape=(properties,required=Object.keys(properties))=>
    ({type:'object',additionalProperties:false,required,properties});
  const commonSchema=I.schema.properties;
  function fieldSchema(k,override=false){
    const a=axes[k];
    if(k==='gauge.label')return commonSchema.values.properties[k];
    const type=a.inherits&&!override?[a.type,'null']:a.type;
    const field={type,title:a.label,description:a.description};
    if(!override||!a.inherits)field.default=a.default;
    if(a.options)return {...field,enum:override?a.options.map(o=>o.value):options(a)};
    field.minimum=a.min;
    field.maximum=a.max;
    if(Number.isInteger(a.step))return {...field,multipleOf:a.step};
    // Floating point multipleOf rejects values such as 0.58 in some validators.
    // The station uses bounded stops, so list their exact decimal spellings.
    const min=Math.round(a.min*1000),max=Math.round(a.max*1000),step=Math.round(a.step*1000);
    field.enum=a.inherits&&!override?[null]:[];
    for(let n=min;n<=max;n+=step)field.enum.push(n/1000);
    return field;
  }
  function bindingSchema(slot){
    const key=slotKeys[slot.id];
    const ids=key?axes[key].options.map(o=>o.value):[slot.id];
    return {enum:ids.map(id=>material(slot,id))};
  }
  const defaults=create();
  function instanceSchema(def,index,local=[]){
    const instance=defaults.instances[index];
    const fixed=['id','parent','component','socket','frame','transform'];
    const bindings=index===1?I.schema.$defs.gauge.properties.bindings:
      shape(Object.fromEntries(def.slots.map(slot=>[slot.id,bindingSchema(slot)])));
    return shape({...objectOf(fixed,k=>({const:instance[k]})),bindings,
      overrides:shape(objectOf(local,k=>fieldSchema(k,true)),local.filter(k=>!axes[k].inherits))});
  }
  const instanceRefs=['host','gauge','lamp'].map(id=>({$ref:'#/$defs/'+id}));
  const framesList=[host.full,...Object.values(views)];
  const cameraSchema=shape({...commonSchema.camera.properties,
    view:fieldSchema('scene.view'),yawDeg:fieldSchema('scene.yawDeg'),tiltDeg:fieldSchema('scene.tiltDeg'),
    centerMm:{enum:[...framesList.map(f=>f.centerMm),views.movement.withoutPlatesMm]},
    spanMm:{enum:[...new Set(framesList.map(f=>f.spanMm))]},
    rollDeg:{enum:[...new Set(framesList.map(f=>f.rollDeg))]}});
  const schema=freeze({
    $schema:I.schema.$schema,title:'Nocturne signal panel',
    description:'Use canonical() to verify the mounted components, camera and effective bindings.',
    ...shape({...commonSchema,model:{const:model},values:shape(objectOf(keys,k=>fieldSchema(k))),
      locks:{type:'array',uniqueItems:true,items:{type:'string',enum:keys}},
      instances:{type:'array',minItems:3,maxItems:3,items:{oneOf:instanceRefs},
        allOf:instanceRefs.map(contains=>({contains,minContains:1,maxContains:1}))},
      camera:cameraSchema,output:{const:host.output}}),
    $defs:{host:instanceSchema(host,0),gauge:instanceSchema(base.component,1,keys.filter(k=>axes[k].component==='gauge')),
      lamp:instanceSchema(lamp,2,lampKeys)}
  });
  return freeze({catalog,schema,keys,parse,create,canonical,resolve,patch,locks,samples,sweep,diff,
    recipe,link,fromHash,hostChanges,matrix,matrixId,InputError,fromInstrument,toInstrument,projectGauge});
});
