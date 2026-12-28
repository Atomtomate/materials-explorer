'use strict';
// A single command surface for HTTP, CLI and local agent calls. Only job methods
// load the renderer. The design engine and metadata queries remain usable offline.
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const C=require('./design.js');
// Cabinet-only portable copies do not include the scene library. Resolve it
// lazily so old commands, previews and exports continue to work in isolation.
const sceneModel='nocturne.scene@1',stationModel='nocturne.station@1';
const installed=(file,folder='library')=>require('node:fs').existsSync(path.join(__dirname,'..',folder,file));
const loaders=new Map([[C.catalog.model,()=>C]]);
if(installed('scenes/engine.js')){
  loaders.set(sceneModel,()=>require('../library/scenes/engine.js'));
  if(installed('station/engine.js'))loaders.set(stationModel,()=>require('../library/station/engine.js'));
}
const models=Object.freeze([...loaders.keys()]);
// Placements contain an existing design. Keep the list of authoring models
// stable and load placement support only in a checkout that includes it.
const placementModel=loaders.has(stationModel)&&installed('placement/engine.js')?
  'nocturne.placement@1':null;
const hasLibrary=loaders.has(stationModel)&&installed('collection.js')&&installed('collection-stock.js');
// The room study can be omitted from smaller standalone editors.
const room=installed('commands.cjs','scenes')?require('../scenes/commands.cjs'):null;
// Keep reduced portable editors usable when the optional collections are absent.
const concepts=hasLibrary && ['agent.cjs','library.js','matcher.js','plan.cjs','comparisons.js'].every(file=>
  installed(file,'concepts')) ? require('../concepts/agent.cjs') : null;
function engine(model){
  if(placementModel && model===placementModel)return require('../library/placement/engine.js');
  if(!loaders.has(model))fail('WRONG_MODEL','/model','Unsupported model or version.',models);
  return loaders.get(model)();
}
const assets=require('../catalog/manifest.json');
const references=require('../patterns/references.json');
const own=(o,k)=>Object.hasOwn(o,k);
const plain=o=>o&&typeof o==='object'&&!Array.isArray(o)&&[Object.prototype,null].includes(Object.getPrototypeOf(o));
let queue;
function jobs() {return queue??=require('./jobs.cjs');}
function shutdown() {return queue?.shutdown();}

function fail(code,path,message,allowed) {
  throw new C.InputError(code,path,message,allowed);
}
function issue(error) {
  const err=error?.issue||error||{};
  return {code:err.code||'INTERNAL',path:err.path||'',message:err.message||'Unexpected error.',
    ...(err.allowed?{allowed:err.allowed}:{})};
}

// Engines validate standalone documents. Add the enclosing request path only
// at the call that consumes the parameter, preserving its original diagnosis.
const pointer=(base,key)=>base+'/'+key.replaceAll('~','~0').replaceAll('/','~1');
function parameter(prefix,read,relative=issue=>issue.path) {
  try{return read()}
  catch(error){
    if(!error?.issue)throw error;
    const {code,message,allowed}=error.issue;
    fail(code,prefix+relative(error.issue),message,allowed);
  }
}
function compare(p,e) {
  const document=side=>parameter('/'+side,()=>e.canonical(p[side]),({code,path})=>{
    // Cabinet reports unknown object keys literally. The scene engines
    // already escape these keys and array errors already identify an index.
    if(e===C&&code==='UNKNOWN_FIELD'){
      if(own(p[side],path.slice(1)))return pointer('',path.slice(1));
      if(path.startsWith('/values/'))return pointer('/values',path.slice(8));
    }
    return path;
  });
  const a=document('a');
  if(plain(p.b)&&own(p.b,'model')&&p.b.model!==a.model)
    fail('WRONG_MODEL','/b/model','Compare two specifications of the same model.',[a.model]);
  return e.diff(a,document('b'));
}
function sweep(p,e) {
  // Validate the design separately so a malformed document with a member
  // literally named "vary" cannot be mistaken for an error in the axes.
  const spec=e.canonical(p.spec);
  return parameter('',()=>e.sweep(spec,p.axes),({code,path})=>{
    if(path==='/vary')return '/axes';
    if(!path.startsWith('/vary/'))return path; // Locks still name a design value.
    if(e===C&&code==='UNKNOWN_FIELD'&&plain(p.axes))return pointer('/axes',path.slice(6));
    return '/axes'+path.slice(5);
  });
}

function assetInfo(engine,asset) {
  const {id,title,source,name,type,version}=asset;
  const changes=engine.catalog.assetChanges[id];
  const info=engine===C?{id,title,source,status:asset.review.status}:{id,title:name,version,type};
  return {...info,selectable:!!changes,
    paths:Object.keys(changes||{}),...(changes?{changes}:{})};
}
function assetList(engine) {
  return engine===C?assets:engine.catalog.materials;
}
function select(items,id,field) {
  return items.find(item=>item.id===id)||
    fail('UNKNOWN_ID','/'+field,'Unknown '+field+' identifier.',items.map(item=>item.id));
}
function editorURL(spec,e) {
  const editor=e===C?'index.html':'library/index.html';
  return new URL(e.link(spec),pathToFileURL(path.resolve(__dirname,'..',editor))).href;
}
function catalog(p,e) {
  if(own(p,'concepts')){
    if(own(p,'model')||own(p,'library'))
      fail('ARGUMENTS','/concepts','Use concepts alone. Supply concepts.host or concepts.spec for design controls.');
    return concepts.query(p.concepts,engine);
  }
  if(!own(p,'library'))return {...e.catalog,assets:assetList(e).map(asset=>assetInfo(e,asset))};
  if(own(p,'model'))fail('ARGUMENTS','/model','Use library.model to filter a Design library search.');
  const query=p.library;
  if(!plain(query))fail('EXPECTED_OBJECT','/library','Expected a JSON object.');
  const library=require('../library/collection.js');
  if(!own(query,'id')) {
    if(own(query,'design'))fail('MISSING_FIELD','/library/id','Choose an item id to create a design.');
    const matches=parameter('/library',()=>library.search(query));
    // A material can be built into one assembly and selectable in another.
    const scope=Object.keys(library.hostNames).filter(host=>
      (!query.host||host===query.host)&&(!query.model||library.base(host).model===query.model));
    const items=matches.map(({id,kind,name,hosts,selectableHosts})=>({
      id,kind,name,hosts,selectableHosts,editable:selectableHosts.some(host=>scope.includes(host))
    }));
    return {kinds:library.kinds,hosts:library.hostNames,models,count:items.length,items};
  }
  for(const key of Object.keys(query).sort()) {
    if(key!=='id'&&key!=='design')
      fail('UNKNOWN_FIELD',pointer('/library',key),
        'Use only id and optional design for an item.',['id','design']);
  }
  if(!own(query,'design'))return library.get(query.id,'/library/id');
  if(!plain(query.design))fail('EXPECTED_OBJECT','/library/design','Expected a JSON object.');
  const spec=parameter('/library',()=>library.design(query.id,query.design),({code,path,allowed})=>{
    if(path==='/id'&&code!=='UNKNOWN_FIELD')return path;
    if(path==='/values'&&code==='EXPECTED_OBJECT')return '/design/changes';
    if(!path.startsWith('/values/'))return '/design'+path;
    if(code==='UNKNOWN_FIELD'){
      // The collection can apply edits using either key spelling convention.
      const key=Object.keys(query.design.changes).sort().find(k=>!allowed.includes(k));
      return pointer('/design/changes',key);
    }
    return '/design/changes'+path.slice(7);
  });
  const host=spec.model===C.catalog.model?'cabinet-editor':spec.values['scene.host'];
  const selected=engine(spec.model);
  const diff=selected.diff(library.base(host),spec);
  const changes=Object.fromEntries(diff.values.map(({path,after})=>[path,after]));
  return {id:query.id,host,spec,changes,diff,url:editorURL(spec,selected)};
}
function describe(p,engine) {
  const {model,axes,components,recipes,assetChanges,sweepLimit}=engine.catalog;
  const selectors=['path','component','asset'].filter(k=>own(p,k));
  if(selectors.length>1) fail('ARGUMENTS','','Select a single path, component or asset.');
  if(own(p,'path')) {
    if(!engine.keys.includes(p.path)) fail('UNKNOWN_FIELD','/path','Unknown field.',engine.keys);
    return {path:p.path,...axes[p.path],samples:engine.samples(engine.create(),p.path)};
  }
  if(own(p,'component')) {
    const component=select(components,p.component,'component');
    const fields=Object.entries(axes).filter(([,a])=>a.component===component.id);
    const details=engine===C?{}:{
      gauge:{definition:engine.catalog.component},
      lamp:{definition:engine.catalog.lamp},
      scene:{hosts:engine.catalog.hosts,views:engine.catalog.views},
      environment:{environments:engine.catalog.environments}
    }[p.component];
    return {...component,...details,axes:Object.fromEntries(fields)};
  }
  if(own(p,'asset')) {
    const asset=select(assetList(engine),p.asset,'asset');
    const stationAsset=model===stationModel&&require('../library/station/materials.json').some(m=>m.id===asset.id);
    const base=engine===C?'catalog/':stationAsset?'library/station/':'library/materials/';
    return {...structuredClone(asset),...assetInfo(engine,asset),base};
  }
  const details=engine===C?{}:{
    hosts:engine.catalog.hosts.map(h=>h.id),environments:engine.catalog.environments.map(r=>r.id),
    matrix:engine.catalog.matrix
  };
  return {model,models,...(placementModel?{placementModel}:{}),components:components.map(c=>c.id),paths:engine.keys,
    recipes:recipes.map(r=>r.id),selectableAssets:Object.keys(assetChanges),
    sweepLimit,methods:Object.keys(methods),...details,...(room?{roomModel:room.model}:{}),
    ...(concepts?{concepts:{...structuredClone(concepts.index),
      use:'Start visual design tasks with catalog({concepts:{task:brief}}). Inspect one id or combine ids.'}}:{})};
}
function recipe(p,engine) {
  let item;
  if(own(p,'id')) {
    if(own(p,'name')||own(p,'changes')) fail('ARGUMENTS','','Choose an id or supply name and changes.');
    item=select(engine.catalog.recipes,p.id,'id');
  } else {
    if(!own(p,'name')||!own(p,'changes')) fail('ARGUMENTS','','Provide a recipe id or both name and changes.');
    item=engine.recipe(p.name,p.changes);
  }
  return own(p,'spec')?engine.patch(p.spec,item.changes):item;
}
function define(signature,description,run) {
  const params=Object.fromEntries(signature.split(' ').map(k=>[k.replace(/\?$/,''),!k.endsWith('?')]));
  return {params,description,run};
}
const methods={
  new:define('model? values? locks?'+(placementModel?' design? example?':''),
    'Create a cabinet, instrument scene or signal panel from optional field values and locks. The cabinet is the default.'+
    (placementModel?' For nocturne.placement@1 pass a design or example (station or cuff) and placement values.':''),
    (p,e)=>e.create(p.values,p.locks)),
  catalog:define('model?'+(hasLibrary?' library?':'')+(concepts?' concepts?':'')+(placementModel?' design?':'')+
    (room?.inventory?' objects?':''),
    (concepts?'Start visual design, critique and rendering tasks here. Pass concepts:{task:"desired visual effects"} to discover and combine techniques for materials, texture maps, lighting, reflections, scenes and readability, even when none are named. Use concepts:{} for the index, concepts:{id} to inspect or concepts:{ids:[...]} to combine a selection. ':'')+
    'List axes, components, facets, recipes, cameras and reviewed material assets.'+
    (room?' Use model '+room.model+' for the Star Glass observatory, time and reading lamp.':'')+
    (room?.inventory?' Add objects:{} to browse the room, objects:{q} to search or objects:{id} to inspect evidence and parts.':'')+
    (placementModel?' For nocturne.placement@1 list fitted supports, cameras, lighting and offsets, optionally filtered by design.':'')+
    (hasLibrary?' Omit model and pass library:{} to search all designs by q, kind, host, model, tag, uses or usedBy. Pass library:{id} to inspect or library:{id,design:{host?,preset?,changes?}} for a new spec, changes, diff and editor URL.':''),catalog),
  describe:define('model? path? component? asset?','Discover fields and IDs or inspect one field, component or asset with provenance.',
    describe),
  schema:define('model?','Return the JSON Schema for a complete specification of the selected model.',(p,e)=>e.schema),
  references:define('model?','List seven rendered recipe studies with facet tags. Plate paths are relative to the studio.',
    (p,e)=>references.map(({stationFile,...ref})=>({...ref,facets:[...ref.facets],
      file:path.posix.join('patterns',e.catalog.model===stationModel?stationFile:ref.file),
      ...(e===C?{}:{recipes:e.catalog.recipes.filter(r=>r.reference===ref.id).map(r=>r.id)})}))),
  validate:define('spec','Validate and return a canonical complete specification.',(p,e)=>e.canonical(p.spec)),
  resolve:define('spec','Resolve inheritance and return effective values, sources and camera.',(p,e)=>e.resolve(p.spec)),
  patch:define('spec? model? changes','Apply field changes atomically to either a spec or the defaults for a model.',(p,e)=>{
    if(own(p,'spec')===own(p,'model')) fail('ARGUMENTS','','Supply exactly one of spec or model.');
    return e.patch(own(p,'spec')?p.spec:e.create(),p.changes);
  }),
  lock:define('spec locks','Replace locked field names. Pass an empty array to unlock all fields.',(p,e)=>e.locks(p.spec,p.locks)),
  sweep:define('spec axes','Enumerate up to 64 variants from field names or an object of explicit value arrays.',
    sweep),
  diff:define('a b','Compare authored values, locks and effective values of two specifications.',compare),
  recipe:define('model? id? name? changes? spec?','Look up a recipe by id or define one with name and changes. Supply spec to apply it.',
    recipe),
  link:define('spec','Create a local editor link with the full specification and locks.',
    (p,e)=>({url:editorURL(p.spec,e)})),
  render:define('spec options?','Start one WebP render. Poll status with its job id.',
    p=>jobs().start('render',p.spec,p.options)),
  export:define('spec options?','Start a reproducible ZIP export. Poll status with its job id.',
    p=>jobs().start('export',p.spec,p.options)),
  status:define('id','Read progress, output file or error for a local job.',p=>jobs().status(p.id)),
  cancel:define('id','Cancel a local render or export by job id.',p=>jobs().cancel(p.id))
};

function execute(method,params={}) {
  if(typeof method!=='string'||!own(methods,method))
    fail('COMMAND','/method','Unknown command.',Object.keys(methods));
  if(!plain(params))
    fail('EXPECTED_OBJECT','/params','Expected a JSON object.');
  const {params:fields,run}=methods[method];
  for(const name of Object.keys(params).sort()) {
    if(!own(fields,name)) fail('UNKNOWN_FIELD',pointer('',name),'Unknown parameter '+name+'.',Object.keys(fields));
    if(params[name]===undefined) fail('INVALID_VALUE',pointer('',name),'Expected a JSON value.');
  }
  for(const [name,required] of Object.entries(fields)) {
    if(required&&!own(params,name)) fail('MISSING_FIELD','/'+name,'Missing '+name+'.');
  }
  const explicit=own(params,'model');
  const document=method==='diff'?params.a:params.spec;
  const selected=explicit?params.model:document?.model??C.catalog.model;
  if(room&&selected===room.model)return room.execute(method,params,fail);
  if(own(params,'objects'))fail('ARGUMENTS','/objects','Use the room model to inspect objects.',[room.model]);
  const chosen=method==='diff'?parameter('/a',()=>engine(selected)):engine(selected);
  if(placementModel&&selected===placementModel)
    return require('./placement-operations.cjs')(method,params,chosen,{engine,fail,run});
  for(const name of ['design','example'])if(own(params,name))
    fail('ARGUMENTS','/'+name,'This parameter requires the placement model.');
  if(explicit&&method==='recipe'&&own(params,'spec')&&document?.model!==selected)
    fail('WRONG_MODEL','/spec/model','The recipe and specification must use the same model.',[selected]);
  return run(params,chosen);
}
module.exports={execute,issue,methods,models,placementModel,engine,shutdown,concepts,room};
