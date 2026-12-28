/* Projection, cache identities and the browser client. No stateful dependency on the editor. */
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory(require('./design.js'),require('./previews.js'));
  else root.Studio=factory(root.Cabinet,root.CabinetPlates);
})(globalThis,(C,pack)=>{
  'use strict';
  const online=typeof location!=='undefined'&&location.protocol==='http:'&&['127.0.0.1','localhost'].includes(location.hostname);
  const own=(a,k)=>Object.prototype.hasOwnProperty.call(a,k);
  function check(condition,code,path,message){
    if(!condition){
      const err=new Error(message);err.issue={code,path,message};throw err;
    }
  }
  function settings(options={}){
    check(options&&typeof options==='object'&&!Array.isArray(options),'OPTIONS','/options','Expected a render options object.');
    for(const key of Object.keys(options))check(['quality','width','views'].includes(key),'UNKNOWN_FIELD','/options/'+key,'Unknown render option '+key+'.');
    const quality=own(options,'quality')?options.quality:'preview';
    check(['preview','final'].includes(quality),'QUALITY','/options/quality','Choose preview or final.');
    const width=own(options,'width')?options.width:(quality==='final'?2320:900);
    check([720,900,1120,1600,2320].includes(width),'WIDTH','/options/width','Choose a width of 720, 900, 1120, 1600 or 2320.');
    const values={quality,width,height:width*3/5,samples:quality==='final'?21:5,seed:23};
    if(own(options,'views')){
      const legal=C.catalog.axes['scene.view'].options.map(x=>x.value);
      check(Array.isArray(options.views)&&options.views.length&&options.views.every(v=>legal.includes(v))&&
        new Set(options.views).size===options.views.length,'VIEWS','/options/views','Choose one or more distinct camera views.');
      values.views=[...options.views];
    }
    return values;
  }
  function rawIdentity(spec){
    const {values}=C.resolve(spec);
    // Both handles already carry their effective finishes. Unused shared defaults
    // and overlaid lettering cannot change any pixels in the underlying render.
    return JSON.stringify(Object.keys(values).sort()
      .filter(k=>!k.endsWith('.label')&&!k.startsWith('materials.hardware.')).map(k=>[k,values[k]]));
  }
  function cacheKey(spec,options){
    const {quality,width,views}=settings(options);
    check(!views,'VIEWS','/options/views','Use export to request multiple views.');
    return quality+'-'+width+':'+rawIdentity(spec);
  }
  const offline=new Map(),session=new Map();
  // A plate's changes are relative to the defaults used to render that batch.
  // If the pack predates those defaults, a new preview is safer than a false match.
  if(pack.defaults)for(const entry of pack.plates){
    const saved=C.create(Object.assign(Object.create(null),pack.defaults,entry.changes));
    offline.set(rawIdentity(saved),entry);
  }
  function bundled(spec,options){
    const s=settings(options);
    check(!s.views,'VIEWS','/options/views','Use export to request multiple views.');
    if(pack.model!==spec.model||pack.width!==s.width||s.quality!==pack.quality||
       pack.seed!==s.seed||pack.samples!==s.samples)return null;
    return offline.get(rawIdentity(spec))||null;
  }
  function preview(spec,options){
    return session.get(cacheKey(spec,options))||bundled(spec,options)?.file||null;
  }
  function labels(spec){
    const {values,camera:{center:[cx,cy,cz],size:[w,h]}}=C.resolve(spec);
    const yaw=values['scene.yawDeg']*Math.PI/180, cos=Math.cos(yaw),sin=Math.sin(yaw);
    return [
      ['dial.label',346,9,204,38,'#fff3d4'],
      ['plaque.label',103,6.42,202,37,'#211308']
    ].map(([key,y,z,max,pt,color])=>{
      const text=key==='plaque.label'?values[key].toUpperCase():values[key];
      const size=Math.min(pt,max/Math.max(1,[...text].reduce((n,c)=>n+(/[MW@%]/.test(c)?.92:/[ilI. ]/.test(c)?.33:/[A-Z0-9]/.test(c)?.74:c.charCodeAt(0)>255?1:.54),0)));
      return {key,text,x:.5+((600-cx)*cos-(z-cz)*sin)/w,y:.5-(y-cy)/h,width:max*cos/w,size:size/w,color};
    }).filter(t=>t.text&&t.x+t.width/2>0&&t.x-t.width/2<1&&t.y>0&&t.y<1);
  }
  function launchURL(spec){
    const prefix=online?location.origin:'http://127.0.0.1:47321';
    return prefix+'/desk/materials/studio/'+C.link(spec);
  }
  async function rpc(method,params={}){
    check(online,'OFFLINE','','Open Materials Explorer to render or export a new view.');
    let body;
    try{
      const response=await fetch('/api/studio',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({method,params})});
      body=await response.json();
    }catch{throw new Error('Could not reach the local renderer. Open Materials Explorer and retry.')}
    if(body.error){
      const e=new Error(body.error.message);e.issue=body.error;throw e;
    }
    return body.result;
  }
  async function request(method,spec,options={},onProgress=()=>{},signal){
    const doc=C.canonical(spec);
    const {quality,width,views}=settings(options);
    const snapshot=views?{quality,width,views}:{quality,width};
    const key=method==='render'?cacheKey(doc,snapshot):null;
    function aborted(){if(signal?.aborted)throw new DOMException('Canceled','AbortError')}
    aborted();
    if(method==='render'){
      const saved=session.get(key);
      if(saved){
        // The service checks the artifact digest even for a HEAD request.
        const response=await fetch(saved,{method:'HEAD',cache:'no-store',signal}).catch(()=>null);
        aborted();
        if(!response?.ok&&response?.status!==404)throw new Error('Could not verify the saved preview. Check the local renderer and retry.');
        if(!response.ok&&session.get(key)===saved)session.delete(key);
      }
      const ready=preview(doc,snapshot);
      if(ready){
        const result={url:ready,cached:true,status:'complete',stage:'Ready',progress:100};
        onProgress(result);return result;
      }
    }
    let job=await rpc(method,{spec:doc,options:snapshot});
    const cancel=()=>{rpc('cancel',{id:job.id}).catch(()=>{})};
    signal?.addEventListener('abort',cancel,{once:true});
    try{
      if(signal?.aborted)cancel();
      for(;;){
        aborted();
        onProgress(job);
        if(job.status==='complete')break;
        if(job.status==='failed')throw Object.assign(new Error(job.error.message),{issue:job.error});
        if(job.status==='canceled')throw new DOMException('Canceled','AbortError');
        await new Promise(resolve=>setTimeout(resolve,450));
        aborted();
        job=await rpc('status',{id:job.id});
      }
      if(method==='render')session.set(key,job.url);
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
    if(base===undefined||!data||typeof data!=='object'||!own(data,'changes'))return C.canonical(data);
    check(data.model===C.catalog.model,'WRONG_MODEL','/model','Choose a recipe for '+C.catalog.model+'.');
    const fields=['model','id','name','changes'];
    check(Object.keys(data).length===fields.length&&fields.every(k=>own(data,k)),'RECIPE','','Expected a named recipe with model, id, name and changes.');
    const recipe=C.recipe(data.name,data.changes);
    check(data.id===recipe.id,'RECIPE','/id','The recipe identifier does not match its name.');
    return C.patch(base,recipe.changes);
  }
  async function importFile(file,base){
    const head=new DataView(await file.slice(0,30).arrayBuffer());
    if(head.byteLength>=30&&head.getUint32(0,true)===0x04034b50){
      // Our ZIP starts with a stored (uncompressed) design.json. Never extract any files.
      const size=head.getUint32(18,true),nameLen=head.getUint16(26,true);
      const offset=30+nameLen+head.getUint16(28,true);
      check(head.getUint16(8,true)===0&&size>0&&size<=65536&&offset+size<=file.size&&
        await file.slice(30,30+nameLen).text()==='design.json','PACKAGE','','Select a Nocturne package with design.json first.');
      const bytes=new Uint8Array(await file.slice(offset,offset+size).arrayBuffer());
      let crc=-1;
      for(const b of bytes){crc^=b;for(let i=0;i<8;i++)crc=(crc>>>1)^((crc&1)?0xedb88320:0)}
      check(((crc^-1)>>>0)===head.getUint32(14,true),'CORRUPT','','The saved specification is damaged.');
      return C.canonical(C.parse(bytes));
    }
    check(file.size<=65536,'SIZE','','Choose a cabinet or recipe JSON file, or a Nocturne ZIP.');
    return readDesign(C.parse(await file.arrayBuffer()),base);
  }
  return Object.freeze({online,settings,labels,rawIdentity,preview,bundled,launchURL,render,exportPackage,readDesign,importFile,rpc});
});
