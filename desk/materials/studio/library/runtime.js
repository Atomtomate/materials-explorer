/* Exact preview lookup and the browser side of the Studio scene protocol. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory(require('./scenes/engine.js'),require('./previews.js'));
  else root.InstrumentStudio=factory(root.Instrument,root.InstrumentPlates);
})(globalThis,function createRuntime(I,pack){
  'use strict';
  const online=typeof location!=='undefined'&&location.protocol==='http:'&&['127.0.0.1','localhost'].includes(location.hostname);
  const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k);
  function check(condition,code,path,message){
    if(!condition)throw Object.assign(new Error(message),{issue:{code,path,message}});
  }
  const widths=Object.freeze([96,720,900,1200,1600,2320]);
  const cameras=I.catalog.axes['scene.view'].options.map(o=>o.value);
  function settings(options={},spec){
    check(options&&typeof options==='object'&&!Array.isArray(options),'OPTIONS','/options','Expected an options object.');
    for(const k of Object.keys(options))check(['width','quality','views'].includes(k),'UNKNOWN_FIELD','/options/'+k,'Unknown render option.');
    const quality=own(options,'quality')?options.quality:'preview';
    check(['preview','final'].includes(quality),'QUALITY','/options/quality','Choose preview or final.');
    const width=own(options,'width')?options.width:(quality==='final'?(spec?.output.width??1200):900);
    check(widths.includes(width),'WIDTH','/options/width','Choose a width in pixels from '+widths.join(', ')+'.');
    const s={quality,width,height:width/2,samples:quality==='final'?24:6,seed:23};
    if(own(options,'views')){
      const views=options.views;
      check(Array.isArray(views)&&views.length>0&&views.every(v=>cameras.includes(v))&&new Set(views).size===views.length,
        'VIEWS','/options/views','Choose one or more distinct camera views.');
      s.views=[...views];
    }
    return s;
  }
  function identity(doc){
    // Locks and the source of inherited values have no visual effect. A bare
    // control has no leather, keeper, backplate or other host finish to paint.
    const {values,camera,seed}=I.resolve(doc),bare=values['scene.host']==='control';
    return JSON.stringify([doc.model,camera,seed,I.keys.filter(k=>!(bare&&k.startsWith('materials.'))).map(k=>[k,values[k]])]);
  }
  const offline=new Map(),session=new Map();
  for(const entry of pack.plates)offline.set(identity(I.create(entry.changes)),entry);
  function key(spec,options){
    const s=settings(options,spec);
    check(!s.views,'VIEWS','/options/views','Request multiple views through export.');
    return s.quality+'/'+s.width+'/'+identity(spec);
  }
  function bundled(spec,options){
    const s=settings(options,spec);
    check(!s.views,'VIEWS','/options/views','Request multiple views through export.');
    if(pack.model!==spec.model||pack.quality!==s.quality||pack.width!==s.width||pack.samples!==s.samples||pack.seed!==s.seed)return null;
    return offline.get(identity(spec))||null;
  }
  function preview(spec,options){
    return session.get(key(spec,options))?.url||bundled(spec,options)?.file||null;
  }
  function launchURL(spec){
    return (online?location.origin:'http://127.0.0.1:47321')+'/desk/materials/studio/library/'+I.link(spec);
  }
  async function rpc(method,params={}){
    check(online,'OFFLINE','','Open Materials Explorer to render a custom view or export a package.');
    let body;
    try{
      const response=await fetch('/api/studio',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({method,params})});
      body=await response.json();
    }catch{throw new Error('The local renderer is unreachable. Open Materials Explorer and retry.')}
    if(body.error)throw Object.assign(new Error(body.error.message),{issue:body.error});
    return body.result;
  }
  async function request(method,spec,options={},onProgress=()=>{},signal){
    const doc=I.canonical(spec);
    const {quality,width,views}=settings(options,doc);
    const chosen=views?{quality,width,views}:{quality,width};
    const cacheKey=method==='render'?key(doc,chosen):null;
    function active(){if(signal?.aborted)throw new DOMException('Canceled','AbortError')}
    active();
    if(cacheKey){
      const saved=session.get(cacheKey);
      if(saved){
        // The service checks the artifact digest even for a HEAD request.
        const response=await fetch(saved.url,{method:'HEAD',cache:'no-store',signal}).catch(()=>null);
        active();
        if(!response?.ok&&response?.status!==404)throw new Error('Could not verify the saved preview. Check the local renderer and retry.');
        if(!response.ok&&session.get(cacheKey)===saved)session.delete(cacheKey);
      }
      const entry=bundled(doc,chosen);
      const ready=session.get(cacheKey)||(entry&&{url:entry.file,sha256:entry.sha256,settings:settings(chosen,doc)});
      if(ready){
        const result={...ready,cached:true,status:'complete',stage:'Ready',progress:100};
        onProgress(result);
        return result;
      }
    }
    let job=await rpc(method,{spec:doc,options:chosen});
    const cancel=()=>{rpc('cancel',{id:job.id}).catch(()=>{})};
    signal?.addEventListener('abort',cancel,{once:true});
    try{
      if(signal?.aborted)cancel();
      for(;;){
        active();
        onProgress(job);
        if(job.status==='complete')break;
        if(job.status==='failed')throw Object.assign(new Error(job.error.message),{issue:job.error});
        if(job.status==='canceled')throw new DOMException('Canceled','AbortError');
        await new Promise(resolve=>setTimeout(resolve,400));
        active();
        job=await rpc('status',{id:job.id});
      }
      active();
      if(cacheKey)session.set(cacheKey,job);
      return job;
    }finally{signal?.removeEventListener('abort',cancel)}
  }
  const render=(spec,opt,progress,signal)=>request('render',spec,opt,progress,signal);
  async function exportPackage(spec,options,onProgress,signal){
    const job=await request('export',spec,options,onProgress,signal);
    const a=document.createElement('a');
    a.href=job.url;a.download='nocturne-'+job.sha256.slice(0,12)+'.zip';
    (document.querySelector('dialog[open]')||document.body).append(a);a.click();a.remove();
    return job;
  }
  function readDesign(data,base){
    if(base===undefined||!data||typeof data!=='object'||!own(data,'changes'))return I.canonical(data);
    check(data.model===I.catalog.model,'WRONG_MODEL','/model','Choose an instrument recipe.');
    const builtIn=I.catalog.recipes.find(r=>r.id===data.id);
    if(builtIn&&data.name===builtIn.name&&Object.keys(data).length===Object.keys(builtIn).length&&
       Object.keys(builtIn).every(k=>own(data,k))&&data.reference===builtIn.reference){
      const {changes}=I.recipe(data.name,data.changes);
      if(Object.keys(changes).length===Object.keys(builtIn.changes).length&&
          Object.keys(changes).every(k=>changes[k]===builtIn.changes[k]))return I.patch(base,changes);
    }
    const fields=['model','id','name','changes'];
    check(Object.keys(data).length===fields.length&&fields.every(k=>own(data,k)),'RECIPE','','Expected a named recipe.');
    const recipe=I.recipe(data.name,data.changes);
    check(data.id===recipe.id,'RECIPE','/id','Recipe identifier does not match the name.');
    return I.patch(base,recipe.changes);
  }
  async function parseFile(file){
    const head=new DataView(await file.slice(0,30).arrayBuffer());
    if(head.byteLength>=30&&head.getUint32(0,true)===0x04034b50){
      // Read only the bounded, stored first member. Never extract paths.
      const size=head.getUint32(18,true),nameLen=head.getUint16(26,true);
      const offset=30+nameLen+head.getUint16(28,true);
      check(head.getUint16(8,true)===0&&size>0&&size<=65536&&offset+size<=file.size&&
        await file.slice(30,30+nameLen).text()==='design.json','PACKAGE','','Choose a Nocturne package with design.json first.');
      const bytes=new Uint8Array(await file.slice(offset,offset+size).arrayBuffer());
      let crc=-1;
      for(const b of bytes){crc^=b;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
      check(((crc^-1)>>>0)===head.getUint32(14,true),'CORRUPT','','The saved specification is damaged.');
      return {data:I.parse(bytes),archive:true};
    }
    check(file.size<=65536,'SIZE','','Choose an instrument JSON file, recipe or package.');
    return {data:I.parse(await file.arrayBuffer()),archive:false};
  }
  async function importFile(file,base){
    const {data,archive}=await parseFile(file);
    return readDesign(data,archive?undefined:base);
  }
  return Object.freeze({online,widths,settings,identity,preview,bundled,launchURL,rpc,render,exportPackage,readDesign,
    parseFile,importFile,forModel:createRuntime});
});
