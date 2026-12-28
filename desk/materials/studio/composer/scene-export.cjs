'use strict';
// Stable, stored ZIP entries keep offline import bounded to the first JSON member.
const JSZip=require('jszip');
const path=require('node:path');
const {isDeepStrictEqual:same}=require('node:util');
const {digest,fail,save,sha,source}=require('./store.cjs');

const stamp=new Date('2000-01-01T00:00:00Z');
const json=value=>JSON.stringify(value,null,2)+'\n';
const commonCode=['library/dimensions/catalog.json','library/scenes/schema.json','library/scenes/engine.js',
  'library/scenes/source.js','library/runtime.js','composer/scene-renderer.cjs',
  'composer/scene-export.cjs','composer/pnpm-lock.yaml','patterns/references.json'];

function createExporter({
  I=require('../library/scenes/engine.js'),S=require('../library/runtime.js'),R=require('./scene-renderer.cjs'),
  extraCode=[],label='instrument',filename='instrument',recipeName='Instrument finishes',
  format='nocturne.instrument-package@1',describeAssembly=()=>({})
}={}){
  const code=[...commonCode,...extraCode];
  function provenance(resolved,hashes){
    const {instances,materials,environment}=resolved;
    const ids=new Set(Object.values(materials).map(x=>x.id));
    for(const instance of instances)for(const item of Object.values(instance.bindings))ids.add(item.id);
    for(const id of ids){
      const material=I.catalog.materials.find(m=>m.id===id);
      if(material.recipe)ids.add(material.recipe);
      if(material.bench?.host===resolved.values['scene.host'])ids.add(material.bench.recipe);
    }
    const lamp=I.catalog.environments.find(r=>r.id===environment.id);
    const {stationFile,file,...study}=require('../patterns/references.json').find(r=>r.id===lamp.reference)||{};
    const example=I.catalog.model==='nocturne.station@1'?stationFile:file;
    return {code:hashes,units:I.catalog.units,
      materials:I.catalog.materials.filter(m=>ids.has(m.id)),lamp,
      reference:example?{...study,file:path.posix.join('patterns',example)}:null};
  }
  function content(resolved){
    const {spec}=resolved;
    const changes=Object.fromEntries(I.keys.filter(k=>I.catalog.axes[k].group==='Surface').map(k=>[k,spec.values[k]]));
    return {'design.json':json(spec),'recipe.json':json(I.recipe(recipeName,changes))};
  }
  function readme(settings,legacy=false){
    const {quality,width,views}=settings;
    const options=JSON.stringify({quality,width,...(views?{views}:{})});
    return [
      '# Nocturne '+label,'',
      'Open the instrument editor in desk/materials/studio/library and import this ZIP or design.json. The design records authored values, locks, instances, bindings, camera and environment. The separate recipe applies only the finishes and respects existing locks.','',
      'Run these commands from desk/materials/studio/composer with a copy of design.json and this archive named '+filename+'.zip.','',
      '~~~powershell',
      'node verify.cjs '+filename+'.zip',
      'node cli.cjs resolve design.json',
      legacy?"node cli.cjs export design.json '"+options+"' --out repeat.zip":
        "'"+options+"' | node cli.cjs export design.json - --out repeat.zip",
      '~~~','',
      'The manifest records resolved values, sources, the pose, the complete light recipe and surface inputs. Every view is a separate 2:1 WebP. Lettering is part of the 3D geometry. The 96 × 48 output is a lossless reduction of a 900 × 450 frame.','',
      'Paths in provenance are relative to the Studio directory. Recipe comparison renders and material maps stay in the local library. The source hashes identify the renderer and its inputs. A new render on other hardware or with other dependencies can give different pixels.',''
    ].join('\n');
  }
  function plan(input,options){
    const resolved=I.resolve(input);
    const {spec}=resolved;
    const settings=S.settings({quality:options?.quality,width:options?.width,
      ...(options?.views===undefined?{}:{views:options.views})},spec);
    const current=spec.values['scene.view'];
    const {views:names=[current],...frameSettings}=settings;
    const specs=names.map(view=>view===current?spec:I.patch(spec,{'scene.view':view}));
    return {resolved,settings,frameSettings,names,specs};
  }
  function manifest({resolved,settings},views,renderer,hashes){
    const {environment,values,sources,mechanism,spec}=resolved;
    const inputs=content(resolved);
    const describe=file=>({file,sha256:sha(inputs[file])});
    return {format,model:spec.model,
      design:describe('design.json'),recipe:describe('recipe.json'),values,sources,mechanism,environment,
      ...describeAssembly(resolved),
      settings,renderer,views,provenance:provenance(resolved,hashes)};
  }
  async function bundle(input,options,signal,notify=()=>{}){
    signal.throwIfAborted();
    const work=plan(input,options);
    const {resolved,settings,frameSettings,names,specs}=work;
    // New packages always name their views. Verification keeps the original
    // settings of early v1 packages that omitted the current view.
    settings.views=names;
    const hashes=Object.fromEntries(code.map(file=>[file,source(file)]));
    const zip=new JSZip();
    const add=(name,data)=>zip.file(name,data,{date:stamp,createFolders:false,compression:'STORE'});
    for(const [name,data] of Object.entries(content(resolved)))add(name,data);
    let renderer,cached=true;
    const views=[];
    const backend=await R.backendFor(specs,frameSettings,signal);
    for(const [i,view] of names.entries()){
      const progress=(p,stage)=>notify(95*(i+p/100)/names.length,(i+1)+'/'+names.length+' '+view+' · '+stage);
      const frame=await R.frame(specs[i],frameSettings,signal,progress,backend);
      signal.throwIfAborted();
      if(renderer&&!same(frame.renderer,renderer))fail('INPUT_CHANGED','The renderer changed between views. Retry the export.');
      renderer=frame.renderer;
      const {sha256,renderKey}=frame.receipt;
      cached=cached&&frame.receipt.cached;
      const file='views/'+view+'.webp';
      add(file,frame.data);
      views.push({view,file,sha256,renderKey,camera:frame.camera});
    }
    if(code.some(file=>source(file)!==hashes[file]))fail('INPUT_CHANGED','The instrument definition changed. Retry the export.');
    notify(97,'Recording the design');
    const doc=manifest(work,views,renderer,hashes);
    add('manifest.json',json(doc));
    add('README.md',readme(settings));
    const data=await zip.generateAsync({type:'nodebuffer',platform:'DOS',streamFiles:false});
    signal.throwIfAborted();
    return {...save(data,'zip'),model:resolved.spec.model,key:digest(doc),settings,cached,views};
  }

  // verify.cjs validates ZIP structure, lengths and CRCs first. Locally inspected
  // paths here come exclusively from the known project inputs above.
  async function verify({data,files,design,parse,check,shape,inspectImage,checkReadme}){
    const doc=parse(files.get('manifest.json'),'manifest.json');
    const work=plan(design,doc?.settings);
    const {resolved,settings,frameSettings,specs,names}=work;
    const {spec}=resolved;
    const inputs=content(resolved);
    check(same([...files.keys()],['design.json','recipe.json',...names.map(n=>'views/'+n+'.webp'),
      'manifest.json','README.md']),'entry order','ENTRY');
    for(const [name,text] of Object.entries(inputs))check(files.get(name).equals(Buffer.from(text)),name,'DIGEST');
    check(Array.isArray(doc.views)&&doc.views.length===names.length,'view count');
    const {renderer,provenance:p}=doc;
    const local={changed:[],missing:[],skipped:[]};
    function compare(files,known,section){
      shape(files,known,section);
      for(const file of known){
        const recorded=files[file];
        check(typeof recorded==='string'&&/^[a-f0-9]{64}$/.test(recorded),file,'DIGEST');
        const current=source(file,true);
        if(!current)local.missing.push(file);
        else if(current!==recorded)local.changed.push(file);
      }
    }
    compare(p?.code,code,'provenance/code');
    checkReadme(files,settings,readme,local,'composer/scene-export.cjs');
    compare(renderer?.files,R.inputs,'renderer/files');
    const current=R.build(renderer);
    shape(renderer,Object.keys(current),'renderer');
    shape(renderer.output,Object.keys(current.output),'renderer/output');
    check(renderer.engine==='Blender Cycles'&&typeof renderer.bpy==='string'&&/^\d+\.\d+\.\d+$/.test(renderer.bpy)&&
      require('./cycles.cjs').labels.includes(renderer.device)&&renderer.threads===8&&
      Object.values(renderer.output).every(v=>typeof v==='string'&&v.length>0),'renderer');
    for(const k of ['engine','bpy','device','threads','output'])if(!same(renderer[k],current[k]))local.changed.push('renderer/'+k);
    // Rebuild the key in canonical order, independent of JSON object key order.
    const ordered={...current,...renderer,output:{...current.output,...renderer.output},
      files:Object.fromEntries(R.inputs.map(k=>[k,renderer.files[k]]))};
    const views=[];
    for(const [i,view] of names.entries()){
      const file='views/'+view+'.webp';
      const entry=doc.views[i];
      check(entry?.file===file&&entry?.view===view,file);
      const renderKey=R.renderKey(specs[i],frameSettings,ordered);
      check(entry.renderKey===renderKey,file+'/renderKey');
      await inspectImage(files.get(file),entry,settings);
      views.push({view,file,sha256:sha(files.get(file)),renderKey,camera:specs[i].camera});
    }
    check(same(doc,manifest(work,views,renderer,p.code)),'manifest');
    return {ok:true,model:spec.model,sha256:sha(data),key:digest(doc),settings,views:names,rawVerified:names,local};
  }
  return {bundle,verify};
}
module.exports={...createExporter(),createExporter};
