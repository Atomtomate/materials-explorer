/* A draft is a view of the same validated document. It never writes to the
 * render cache, the comparison history, the export path or the URL. Load only
 * the host being inspected. Bundled pictures require no 3D dependencies. */
(() => {
  'use strict';
  const loads=new Map();
  function load(name){
    if (!loads.has(name)) loads.set(name,new Promise((resolve,reject)=>{
      const script=document.createElement('script');
      script.src=(name.startsWith('station/')?'':'mechanism/')+name+'.js';
      script.onload=resolve;
      script.onerror=()=>reject(new Error('Missing local preview file '+name));
      document.head.appendChild(script);
    }));
    return loads.get(name);
  }
  async function prepare(host){
    if (!['cuff','control','cabinet','station'].includes(host)) throw new RangeError('Unknown preview host');
    await Promise.all([load('mesh'),load('view')]);
    if(host==='station'){
      await Promise.all([load('preview'),load('station/panel-mesh'),load('station/lamp-mesh')]);
      return load('station/live-scene');
    }
    await Promise.all([load('preview'),load('host-mesh-'+host)]);
    await load('host-view');
  }
  function viewer(host){
    return host==='station'?window.StationView:window.InstrumentHosts?.[host]&&window.HostView;
  }

  function create(container, notify){
    const canvas=document.createElement('canvas');
    canvas.setAttribute('role','img');
    let renderer,requested,nowLoading,observer,frame=0,lastKey;
    let unavailable=false;
    const failed=new Set();
    function status(name){
      if(container.dataset.live===name)return;
      if(name)container.dataset.live=name;
      else delete container.dataset.live;
      notify();
    }
    function hide(){
      requested=null;
      lastKey=null;
      cancelAnimationFrame(frame);
      frame=0;
      canvas.remove();
      observer?.disconnect();
      status('');
    }
    function close(){
      hide();
      renderer?.dispose();
      renderer=null;
    }
    function fail(e){
      console.warn('Live preview unavailable.',e.message);
      if(requested)failed.add(requested.host);
      status('unavailable');
      canvas.remove();
      observer?.disconnect();
      lastKey=null;
    }
    function request(){
      if(requested&&!frame)frame=requestAnimationFrame(draw);
    }
    function draw(){
      frame=0;
      const item=requested;
      if(!item||!item.plate.isConnected)return;
      if(unavailable||failed.has(item.host)){status('unavailable');return}
      // The first ResizeObserver notification may arrive before the scripts.
      if(!viewer(item.host))return;
      if(!renderer){
        try{
          renderer=MechanismView.create(canvas);
        }catch(e){unavailable=true;fail(e);return}
      }
      try{
        const w=Math.min(1600,Math.max(2,Math.round(item.plate.clientWidth*Math.min(devicePixelRatio||1,2)/2)*2));
        if(lastKey===item.key&&canvas.width===w&&canvas.parentNode===item.plate)return;
        if(canvas.width!==w||canvas.height!==w/2){canvas.width=w;canvas.height=w/2}
        const scene=viewer(item.host).state(item.doc);
        renderer.draw(scene);
        if(canvas.parentNode!==item.plate)item.plate.prepend(canvas);
        const captionMissing=scene.values['gauge.label'].trim()&&!scene.labelPresent;
        canvas.setAttribute('aria-label','Live approximation · '+item.description+(captionMissing?' · Caption unavailable':''));
        item.plate.querySelector('.live-mark').textContent=captionMissing?'Live 3D · caption omitted':'Live 3D';
        lastKey=item.key;
        status('ready');
      }catch(e){fail(e)}
    }
    function show(plate,doc,description){
      const host=doc.values['scene.host'];
      requested={plate,doc,host,description,key:Explorer.studio.identity(doc)};
      if(unavailable||failed.has(host)){status('unavailable');return}
      if(canvas.parentNode!==plate)status('loading');
      observer??=new ResizeObserver(request);
      observer.observe(container);
      if(viewer(host)){request();return}
      if(nowLoading===host)return;
      nowLoading=host;
      prepare(host).then(()=>{
        if(requested?.host!==host)return;
        if(!viewer(host))fail(new Error('Invalid local preview data'));
        else request();
      },e=>{
        if(requested?.host===host)fail(e);
      }).finally(()=>{if(nowLoading===host)nowLoading=null});
    }
    canvas.addEventListener('webglcontextlost',event=>{
      event.preventDefault();
      renderer?.dispose();
      renderer=null;
      unavailable=true;
      lastKey=null;
      if(requested)status('unavailable');
    });
    canvas.addEventListener('webglcontextrestored',()=>{
      unavailable=false;
      request();
    });
    return {show,hide,close};
  }
  window.InstrumentLive=Object.freeze({create,prepare});
})();
