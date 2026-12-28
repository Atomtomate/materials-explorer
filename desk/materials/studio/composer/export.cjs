'use strict';
const JSZip=require('jszip');
const C=require('./design.js');
const Studio=require('./runtime.js');
const {digest,fail,save,sha,source}=require('./store.cjs');

const json=value=>JSON.stringify(value,null,2)+'\n';
const stamp=new Date('2000-01-01T00:00:00Z');

function provenance(values) {
  const materials=require('../catalog/manifest.json');
  const font='../../../assets/fonts/eb-garamond-latin-wght-normal.woff2';
  const selected=['service','skin',values['frame.wood']];
  const used=new Set();
  function include(id) {
    if(used.has(id)) return;
    used.add(id);
    const item=materials.find(a=>a.id===id);
    for(const input of item.inputs||[]) include(input);
  }
  selected.forEach(include);
  return {
    catalog:{file:'composer/catalog.json',sha256:source('composer/catalog.json')},
    schema:{file:'composer/schema.json',sha256:source('composer/schema.json')},
    font:{file:font,sha256:source(font)},
    code:Object.fromEntries(['design.js','runtime.js','renderer.cjs','worker.py','lettering.cjs','export.cjs','pnpm-lock.yaml'].map(file=>{
      const name='composer/'+file;
      return [name,source(name)];
    })),
    materials:{
      file:'catalog/manifest.json',sha256:source('catalog/manifest.json'),guide:'catalog/README.md',selected,
      records:materials.filter(a=>used.has(a.id)).map(({id,title,source,license,licenseURL,url,inputs})=>
        ({id,title,source,license,licenseURL,url,inputs}))
    }
  };
}

function readme(settings,legacy=false) {
  const {quality,width,views}=settings;
  const options=JSON.stringify({quality,width,views});
  return [
    '# Nocturne cabinet','',
    'Open this ZIP in the Materials Explorer to recover the original design and locks. The views folder contains the labelled WebP images. The recipe contains all material fields, including null for a handle that inherits its finish.','',
    '## Reproduce the package','',
    'Extract design.json and place it in the studio composer directory. Use the same renderer, source files, material maps and fonts. From that directory run','',
    '~~~powershell',
    legacy?"node cli.cjs export design.json '"+options+"' --out repeat.zip":
      "'"+options+"' | node cli.cjs export design.json - --out repeat.zip",
    '~~~','',
    'The manifest records the effective values, cameras, label placements and SHA-256 digests. Each view changes only scene.view. The raw digest covers the image before lettering. The image digest covers the WebP included here.','',
    'Lettering uses the bundled Latin EB Garamond font. Non-Latin glyphs use system fallback fonts and can vary across computers. See ../../../assets/fonts/eb-garamond.LICENSE.txt for the bundled font license.','',
    'Source paths in the manifest are relative to the studio directory. Material record URLs are relative to catalog/ unless they are external. Consult catalog/manifest.json and catalog/README.md for source, license and review details.',''
  ].join('\n');
}

async function bundle(input,settings,signal,notify=()=>{}) {
  signal.throwIfAborted();
  const {spec,values,sources}=C.resolve(input);
  // Only named camera views can become archive entries. Validate every view
  // (including lock effects) before asking the renderer for the first frame.
  const current=values['scene.view'];
  const normalized=Studio.settings({quality:settings.quality,width:settings.width,
    views:settings.views===undefined?[current]:settings.views});
  const {views:names,...frameSettings}=normalized;
  const specs=names.map(view=>view===current?spec:C.patch(spec,{'scene.view':view}));
  const changes=Object.fromEntries(C.keys.filter(k=>C.catalog.axes[k].group==='Surface')
    .map(k=>[k,spec.values[k]]));
  const zip=new JSZip();
  function add(file,data) {
    zip.file(file,data,{date:stamp,createFolders:false,compression:'STORE'});
    return {file,sha256:sha(data)};
  }
  // Browser import reads only the stored first member and verifies its local CRC.
  const design=add('design.json',json(spec));
  const recipe=add('recipe.json',json(C.recipe('Cabinet materials',changes)));
  const views=[];
  let renderer,cached=true;
  const R=require('./renderer.cjs');
  const backend=await R.backendFor(specs,frameSettings,signal);
  for(const [index,view] of names.entries()) {
    signal.throwIfAborted();
    const update=(progress,stage)=>notify(Math.round(95*(index+progress/100)/names.length),
      (index+1)+'/'+names.length+' '+view+' · '+stage);
    const frame=await R.frame(specs[index],frameSettings,signal,update,backend);
    signal.throwIfAborted();
    if(renderer&&digest(renderer)!==digest(frame.renderer))
      fail('INPUT_CHANGED','Renderer inputs changed between views. Retry the export.');
    renderer=frame.renderer;
    const {key,renderKey,rawSha256}=frame.receipt;
    cached=cached&&frame.receipt.cached;
    const entry=add('views/'+view+'.webp',frame.data);
    views.push({view,...entry,key,renderKey,rawSha256,camera:frame.camera,labels:frame.labels});
  }
  notify(97,'Writing manifest');
  const manifest={format:'nocturne.package@1',model:spec.model,design,recipe,values,sources,
    settings:normalized,renderer,views,provenance:provenance(values)};
  add('manifest.json',json(manifest));
  add('README.md',readme(normalized));
  signal.throwIfAborted();
  const data=await zip.generateAsync({type:'nodebuffer',platform:'DOS',streamFiles:false});
  notify(99,'Saving package');
  signal.throwIfAborted();
  return {...save(data,'zip'),model:spec.model,key:digest(manifest),settings:normalized,cached,
    views:views.map(({view,file,sha256,rawSha256})=>({view,file,sha256,rawSha256}))};
}
module.exports={bundle,readme};
