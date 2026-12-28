/* A fitted scene owns its support, camera and light. Its design remains a
 * complete, independently editable instrument or Station document. */
(function(root, build) {
  'use strict';
  if (typeof module === 'object' && module.exports)
    module.exports = build(require('../scenes/engine.js'), require('../station/engine.js'));
  else root.NocturnePlacement = build(root.Instrument, root.Station);
})(globalThis, (I,S) => {
  'use strict';
  const model = 'nocturne.placement@1';
  const own = (o,k) => Object.hasOwn(o,k);
  function freeze(o) {
    if (o && typeof o === 'object' && !Object.isFrozen(o)) {
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  function fail(...args) { throw new I.InputError(...args); }
  const pointer = (base,k) => base+'/'+k.replace(/~/g,'~0').replace(/\//g,'~1');
  function fields(obj,keys,path='',required=false) {
    if (!obj || typeof obj !== 'object' || Array.isArray(obj) ||
        ![null,Object.prototype].includes(Object.getPrototypeOf(obj)))
      fail('EXPECTED_OBJECT',path,'Expected a JSON object.');
    for (const k of Object.keys(obj).sort())
      if (!keys.includes(k)) fail('UNKNOWN_FIELD',pointer(path,k),'Unknown field '+k+'.',keys);
    if (required) for (const k of keys)
      if (!own(obj,k)) fail('MISSING_FIELD',pointer(path,k),'Missing '+k+'.');
  }
  const labels = freeze({
    support:{bench:'Oak bench',rail:'Platform railing'},
    camera:{front:'Front',raised:'Raised',high:'High view',low:'Low view'},
    light:{design:'Design lighting',parlour:'Window daylight',platform:'Warm backlight and steam',
      left:'Light from left',right:'Light from right'}
  });
  const plans = freeze({
    front:{targetMm:[0,0,0],yawDeg:0,elevationDeg:0,distanceMm:500,spanAtTargetMm:286,
      sensorWidthMm:100,focusDistanceMm:495,apertureFStop:.1},
    raised:{targetMm:[0,0,0],yawDeg:-8,elevationDeg:5,distanceMm:500,spanAtTargetMm:238,
      sensorWidthMm:100,focusDistanceMm:495,apertureFStop:.12},
    high:{targetMm:[11.5,-17,0],yawDeg:-12,elevationDeg:63,distanceMm:500,spanAtTargetMm:232,
      sensorWidthMm:100,focusDistanceMm:482,apertureFStop:.12},
    low:{targetMm:[17,-15,0],yawDeg:11,elevationDeg:27,distanceMm:500,spanAtTargetMm:242,
      sensorWidthMm:100,focusDistanceMm:495,apertureFStop:.12}
  });
  const bench = {min:-8,max:8,step:1};
  const station = {host:'station',cameras:['front','raised'],lights:['design','parlour','platform'],
    transform:{translationMm:[0,0,0],rotationDeg:[0,0,0],scale:1}};
  const placements = freeze([
    {...station,support:'bench',lateralMm:bench},
    {...station,support:'rail',lateralMm:{min:0,max:0,step:1}},
    {host:'cuff',support:'bench',cameras:['high','low'],lights:['left','right'],lateralMm:bench,
      transform:{translationMm:[0,-6,0],rotationDeg:[-90,0,0],scale:1}}
  ]);
  const recordKeys = ['model','design','support','camera','light','transform'];
  const controls = ['support','camera','light','lateralMm'];
  function source(design,changes) {
    const engine = design?.model===I.catalog.model ? I : design?.model===S.catalog.model ? S : null;
    if (!engine) fail('WRONG_MODEL','/design/model','Expected an instrument or Station design.',
      [I.catalog.model,S.catalog.model]);
    try {
      return engine.resolve(arguments.length===1 ? design : engine.patch(design,changes));
    } catch (error) {
      if (!error.issue) throw error;
      const {code,path,message,allowed} = error.issue;
      fail(code,'/design'+path,message,allowed);
    }
  }
  function list(design) {
    if (arguments.length===0) return placements;
    const host = source(design).values['scene.host'];
    return freeze(placements.filter(p=>p.host===host));
  }
  function fit(host,support) {
    const choices = placements.filter(p=>p.host===host);
    if (!choices.length) fail('UNSUPPORTED_HOST','/design/values/scene.host',
      'Only Station 3A and the wrist cuff have fitted supports.',['station','cuff']);
    return choices.find(p=>p.support===support) || fail('UNSUPPORTED_PLACEMENT','/support',
      'This support does not fit the selected assembly.',choices.map(p=>p.support));
  }
  function choice(key,value,allowed) {
    if (!allowed.includes(value))
      fail('INVALID_VALUE','/'+key,'Choose a supported '+key+'.',allowed);
    return value;
  }
  function offset(value,range,path='/lateralMm') {
    const {min,max,step} = range;
    if (!Number.isInteger(value) || value<min || value>max || (value-min)%step)
      fail(path==='/lateralMm'?'INVALID_VALUE':'INVALID_TRANSFORM',path,
        min===max ? 'The rail brackets hold the panel at 0 mm.' :
          'Expected a position from '+min+' to '+max+' mm in steps of '+step+' mm.');
    return value===0 ? 0 : value;
  }
  function fixedTransform(transform,pair) {
    fields(transform,Object.keys(pair.transform),'/transform',true);
    for (const k of ['translationMm','rotationDeg']) {
      const actual=transform[k], expected=pair.transform[k];
      const path='/transform/'+k;
      if (!Array.isArray(actual) || actual.length!==3)
        fail('INVALID_TRANSFORM',path,'Expected three coordinates.');
      for (let i=0;i<3;i++) {
        if (k==='translationMm' && i===0) continue;
        if (actual[i]!==expected[i])
          fail('INVALID_TRANSFORM',path+'/'+i,'Keep the assembly seated on this support.',[expected[i]]);
      }
    }
    if (transform.scale!==1) fail('INVALID_TRANSFORM','/transform/scale','Use the physical scale.',[1]);
    return offset(transform.translationMm[0],pair.lateralMm,'/transform/translationMm/0');
  }
  function build(assembly,options,stored=false) {
    const host=assembly.values['scene.host'];
    const pair=fit(host,own(options,'support')?options.support:'bench');
    const x=stored ? fixedTransform(options.transform,pair) :
      offset(own(options,'lateralMm') ? options.lateralMm : 0,pair.lateralMm);
    const [_,y,z]=pair.transform.translationMm;
    return freeze({model,design:assembly.spec,support:pair.support,
      camera:choice('camera',own(options,'camera')?options.camera:pair.cameras[0],pair.cameras),
      light:choice('light',own(options,'light')?options.light:pair.lights[0],pair.lights),
      transform:{...pair.transform,translationMm:[x,y,z]}});
  }
  function create(design,options={}) {
    fields(options,controls);
    return build(source(design),options);
  }
  function unpack(record) {
    fields(record,recordKeys,'',true);
    if (record.model!==model) fail('WRONG_MODEL','/model','Unsupported placement version.',[model]);
    const assembly=source(record.design);
    return {assembly,spec:build(assembly,record,true)};
  }
  function canonical(record) { return unpack(record).spec; }
  function patch(record,changes) {
    const {spec,assembly}=unpack(record);
    const keys=spec.design.model===S.catalog.model ? S.keys : I.keys;
    fields(changes,[...controls,...keys]);
    const options={support:spec.support,camera:spec.camera,light:spec.light,
      lateralMm:spec.transform.translationMm[0]};
    const edits={};
    for (const [k,v] of Object.entries(changes)) {
      if (controls.includes(k)) options[k]=v;
      else edits[k]=v;
    }
    return build(Object.keys(edits).length ? source(spec.design,edits) : assembly,options);
  }
  function parse(text) { return canonical(I.parse(text)); }
  function link(record) {
    return 'index.html#placement='+encodeURIComponent(JSON.stringify(canonical(record)));
  }
  function fromHash(hash) {
    const prefix='#placement=';
    if (typeof hash!=='string' || !hash.startsWith(prefix))
      fail('INVALID_LINK','','Expected a placement link.');
    let raw;
    try {raw=decodeURIComponent(hash.slice(prefix.length));}
    catch {fail('INVALID_LINK','','Malformed placement link.');}
    return parse(raw);
  }

  // The Station example locks 22 design fields, including gauge.reading.
  // Only the environment, light and medium controls remain editable there.
  // The cuff locks just the shared alloy, leather and gauge alloy.
  const sceneLight = key=>key==='environment.id'||key.startsWith('light.')||key.startsWith('medium.');
  function example(host) {
    if (host==='station')
      return S.create({'environment.id':'parlour'},S.keys.filter(k=>!sceneLight(k)));
    if (host==='cuff')
      return I.create({'scene.host':'cuff'},['materials.alloy','materials.leather','gauge.alloy']);
    fail('UNSUPPORTED_HOST','/host','Choose a fitted assembly.',['station','cuff']);
  }
  function lighting(assembly) {
    return {'environment.id':assembly.environment.id,...assembly.environment.values};
  }
  const presets=freeze(Object.fromEntries(['parlour','platform'].map(id=>
    [id,lighting(S.resolve(S.create({'environment.id':id})))])));
  // Mirror trial/bench_light.py for the live view and report checks. Cycles
  // builds the fixed key from that file using just the left/right selection.
  // Match Blender's single-precision energy for the calibrated right light.
  function cuffLight(id) {
    const nominalPowerW=138300, gain=id==='left'?1:.99874495;
    return {id,positionMm:[id==='left'?-84:84,105,-115],targetMm:[0,-6,0],
      sizeMm:[51.5,33.5],shape:'RECTANGLE',kelvin:5100,exposureEV:1.35,
      nominalPowerW,gain,powerW:Math.fround(nominalPowerW*gain),
      powerUnits:'Blender area light energy in W at 1 scene unit per mm.'};
  }
  const masters = {
    cuff:source(example('cuff')),
    station:source(example('station')),
    ruby:source(S.create({'gauge.reading':38,'materials.alloy':'copper','lamp.lens':'ruby','lamp.power':.35}))
  };
  const sourceCamera = ['scene.view','scene.yawDeg','scene.tiltDeg'];
  // Match the study's resolved values and seed. The placement owns its camera.
  // Station lighting is checked separately in image(). The cuff always uses
  // the bench rig, so its saved environment.id, light.* and medium.density
  // survive edits without changing the placed image.
  function matches(assembly,master) {
    return assembly.seed===master.seed && Object.entries(assembly.values).every(([key,v])=>
      sceneLight(key) || sourceCamera.includes(key) || v===master.values[key]);
  }
  function image(spec,assembly,host,setting,lightingValues) {
    if (spec.transform.translationMm[0]!==0) return null;
    if (host==='cuff')
      return matches(assembly,masters.cuff) ? 'bench-study/'+spec.camera+'-'+spec.light+'.png' : null;
    if (spec.camera!=='front') return null;
    const preset=presets[lightingValues['environment.id']];
    if (!preset || !Object.keys(preset).every(k=>preset[k]===lightingValues[k])) return null;
    const id=lightingValues['environment.id']==='parlour'?'window':'platform';
    if (matches(assembly,masters.station))
      return 'scene-trial/native-'+setting+(id===setting?'':'-'+id)+'.png';
    if (id===setting && matches(assembly,masters.ruby)) return 'scene-trial/ruby-'+setting+'.png';
    return null;
  }
  function resolve(record) {
    const {spec,assembly}=unpack(record);
    const host=assembly.values['scene.host'];
    const {support,camera,light,transform}=spec;
    const setting=support==='bench'?'window':'platform';
    const lightingValues=host==='cuff'?null:light==='design'?lighting(assembly):presets[light];
    return freeze({spec,host,support,setting,transform,camera,light,assembly,
      lateralMm:transform.translationMm[0],lightingValues,cameraPlan:plans[camera],
      lightingPlan:host==='cuff'?cuffLight(light):null,
      preview:image(spec,assembly,host,setting,lightingValues)});
  }
  function preview(record) { return resolve(record).preview; }

  // Rebase the two existing schema fragments under their own names so their
  // local JSON pointers still select the right gauge and host definitions.
  function nested(engine,name) {
    const {$schema,...shape}=engine.schema;
    return JSON.parse(JSON.stringify(shape,(k,v)=>{
      if (k==='$ref' && v.startsWith('#/')) return '#/$defs/'+name+v.slice(1);
      // Reuse the explicit Station stops for the shared controls. A number
      // of validators reject the cuff's 0.58 as a multiple of 0.01.
      if (v?.multipleOf && !Number.isInteger(v.multipleOf)) {
        const {multipleOf,...field}=v;
        const stops=S.schema.properties.values.properties[k].enum;
        return {...field,enum:Array.isArray(field.type)?stops:stops.filter(x=>x!==null)};
      }
      return v;
    }));
  }
  const shape=properties=>({type:'object',additionalProperties:false,required:Object.keys(properties),properties});
  const schema=freeze({
    $schema:I.schema.$schema,title:'Fitted instrument placement',
    description:'Use canonical() to verify the design graph, locks and derived fields.',
    ...shape({model:{const:model},design:{type:'object'},support:{enum:Object.keys(labels.support)},
      camera:{enum:Object.keys(labels.camera)},light:{enum:Object.keys(labels.light)},transform:{type:'object'}}),
    $defs:{station:nested(S,'station'),cuff:nested(I,'cuff')},
    oneOf:placements.map(p=>{
      const {min,max,step}=p.lateralMm;
      const [_,y,z]=p.transform.translationMm;
      return {properties:{
        support:{const:p.support},camera:{enum:p.cameras},light:{enum:p.lights},
        design:{$ref:'#/$defs/'+p.host,properties:{values:{properties:{'scene.host':{const:p.host}}}}},
        transform:shape({scale:{const:1},rotationDeg:{const:p.transform.rotationDeg},
          translationMm:{type:'array',minItems:3,maxItems:3,
            prefixItems:[{type:'integer',minimum:min,maximum:max,multipleOf:step},{const:y},{const:z}]}})
      }};
    })
  });
  return freeze({model,labels,list,example,create,patch,validate:canonical,canonical,resolve,
    parse,link,fromHash,preview,schema,InputError:I.InputError});
});
