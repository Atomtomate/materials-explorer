/* Inspection is temporary. Only changes to the reading and construction travel
   back to the editor. The assembly and motion clip share their joint solver. */
(() => {
  'use strict';
  const I=window.Explorer.engine, P=window.GaugePreview, GLB=window.GaugeGLB;
  const $=id=>document.getElementById(id);
  const all=q=>[...document.querySelectorAll(q)];
  const clamp=(n,lo,hi)=>Math.max(lo,Math.min(hi,n));
  const canvas=$('canvas'),box=$('viewport');
  const levels=I.catalog.axes['gauge.construction'].options;
  const reading='gauge.reading',construction='gauge.construction';
  const locked=key=>spec.locks.includes(key);
  const degrees=value=>(Math.abs(value)<.05?'0':(value>0?'+':'−')+Number(Math.abs(value).toFixed(1)))+'°';
  let initial,spec,renderer,shown,view,mode,chosen,yaw,tilt,zoom,explode;
  let frame=0,drag=null,sweep=null,wantClip=true,lastParts='';
  const poseTable={angle:[-17,-19],front:[0,0],gears:[0,-8],back:[180,-12]};

  function error(e){
    $('error').textContent=e?.issue?.message||e?.message||'';
    $('error').hidden=!e;
  }
  function load(){
    let incoming;
    shown=drag=null;
    canvas.classList.remove('dragging');
    delete canvas.dataset.ready;
    try{
      incoming=location.hash?I.fromHash(location.hash):I.create();
    }catch(e){
      initial=spec=null;
      stopSweep();
      error(new Error('The design link is invalid. '+e.message+' Open the instrument editor to choose a design.'));
      document.querySelector('.workbench').hidden=true;
      $('export').disabled=true;
      $('saved').textContent='';
      $('compare').href='../comparison.html';
      all('.back').forEach(el=>el.href='../index.html');
      return;
    }
    // Keep the entry design through reload without adding it to shared URLs.
    initial=incoming;
    const saved=history.state;
    if(saved?.mechanismHash===location.hash){
      try{initial=I.canonical(saved.initial)}
      catch{/* A stale history record must not invalidate a good link. */}
    }
    document.querySelector('.workbench').hidden=false;
    reset(incoming);
  }
  function reset(next=initial){
    if(!next)return;
    stopSweep();
    error(null);
    spec=next;
    explode=0;
    chosen=null;
    wantClip=true;
    $('number').value=spec.values[reading];
    $('explode').value=0;
    $('distance').textContent='0%';
    selectView('angle');
    sync();
  }
  function currentLevel(){return spec.values[construction]}
  function selectView(key){
    view=key;
    [yaw,tilt]=poseTable[key];
    zoom=1;
    setMode(key==='back'||key==='gears'||locked(reading)?'orbit':'turn');
  }
  function setMode(name){
    mode=name;
    canvas.classList.toggle('orbit',mode==='orbit');
    for(const button of all('[data-mode]'))button.setAttribute('aria-pressed',mode===button.dataset.mode);
    for(const button of all('[data-view]'))button.setAttribute('aria-pressed',view===button.dataset.view);
    $('gesture').textContent=mode==='orbit'?'Drag to rotate. Use + or − to zoom.':'Drag around the dial. Use the arrow keys to fine-tune.';
    request();
  }
  function activeTools(){
    const fixed=locked(reading);
    $('lock').hidden=!fixed;
    $('animation').disabled=fixed;
    $('animation').checked=!fixed&&wantClip;
    $('sweep').disabled=fixed||!renderer;
    $('gear-train').hidden=currentLevel()!==5;
    $('reading').disabled=$('number').disabled=fixed;
    for(const el of all('[data-reading], [data-mode="turn"]'))el.disabled=fixed;
    for(const el of all('[data-level]')){
      el.setAttribute('aria-pressed',Number(el.dataset.level)===currentLevel());
      el.disabled=locked(construction);
    }
    all('[data-view="gears"]')[0].disabled=currentLevel()!==5;
    canvas.setAttribute('aria-disabled',String(fixed));
    $('export').disabled=!GLB;
  }
  function sync(){
    if(currentLevel()!==5&&view==='gears')selectView('angle');
    const link=I.link(spec);
    const mechanismHash=link.slice(link.indexOf('#'));
    if(location.hash!==mechanismHash)history.replaceState({mechanismHash,initial},'',mechanismHash);
    for(const a of all('.back'))a.href='../'+link;
    $('compare').href='../comparison.html#'+new URLSearchParams({
      host:spec.values['scene.host'],case:I.matrixId(spec),returnSpec:JSON.stringify(spec)
    });
    $('saved').textContent='';
    const level=levels.find(l=>l.value===currentLevel());
    const strong=document.createElement('strong');
    strong.textContent=level.label+'. ';
    $('level-copy').replaceChildren(strong,locked(construction)?'Construction locked in the editor.':level.parts);
    activeTools();
    request();
  }
  function change(key,n){
    if(!spec||locked(key)||!Number.isFinite(n))return;
    stopSweep();
    try{
      if(spec.values[key]!==n){
        spec=I.patch(spec,{[key]:n});
        if(key===construction){chosen=null;zoom=1}
      }
      error(null);
      sync();
    }catch(e){error(e)}
  }
  function read(n){change(reading,clamp(Math.round(n),0,100))}
  function updateReading(s){
    const value=s.values[reading],m=s.mechanism,angle=m.pointerClockwiseDeg;
    $('reading').value=value;
    if(document.activeElement!==$('number'))$('number').value=value;
    canvas.setAttribute('aria-valuenow',value);
    const description=angle===0?'Upright':Number(Math.abs(angle).toFixed(1))+'° '+(angle>0?'right':'left');
    $('angle').textContent=description+' of centre';
    if(!angle)$('angle').textContent='Upright at centre';
    canvas.setAttribute('aria-valuetext',value+'%, '+description);
    $('status').textContent=sweep?'Sweep · '+value+'%':locked(reading)?value+'% · Locked':value+'% · '+description;
    if(s.values[construction]===5){
      $('driver').textContent=degrees(m.rotationDeg.driver);
      $('pinion').textContent=degrees(m.rotationDeg.pinion);
    }
  }
  function listParts(s){
    const ids=s.parts.map(p=>p.id).join('|');
    if(lastParts!==ids){
      lastParts=ids;
      $('parts').replaceChildren(...s.parts.map(p=>{
        const el=document.createElement('button');
        el.dataset.id=p.id;
        el.textContent=p.name;
        el.onclick=()=>{chosen=chosen===p.id?null:p.id;request()};
        return el;
      }));
    }
    const selected=s.parts.find(part=>part.id===chosen);
    for(const el of $('parts').children)el.setAttribute('aria-pressed',el.dataset.id===chosen);
    $('clear').disabled=!selected;
    $('selection').hidden=!selected;
    $('selection').textContent=selected?.name||'';
    if(selected){
      const stocks=[...new Set(selected.pieces.map(p=>s.materials[p.slot].name))];
      $('legend').textContent=[selected.name,...stocks,selected.jointId?degrees(selected.rotationDeg)+' about its pivot':'Fixed'].join(' · ');
    }else $('legend').textContent=s.parts.length+' parts. Choose a part to highlight it and see its materials.';
  }
  function describe(s){
    $('mode').textContent=explode>0?'Exploded view':view==='gears'?'Gear train':view==='back'?'Rear mount':s.values['presentation.style']==='print'?'Print study':'Assembled';
    $('finish').textContent=s.materials.housing.name+' · '+s.values['gauge.ornament']+' ornament · '+s.parts.length+' parts';
    $('missing-label').hidden=!s.values['gauge.label'].trim()||s.labelPresent;
    const px=box.clientWidth*10/s.spanMm;
    document.querySelector('.scale i').style.width=px+'px';
    document.querySelector('.scale').hidden=px>box.clientWidth*.3;
  }
  function inspect(options){
    const aspect=(box.clientWidth||1)/(box.clientHeight||1),wheels=view==='gears';
    const width=currentLevel()>=4?82:50;
    // The angled view opens further as the stack is separated. A face or
    // rear view stays a true elevation when the user explicitly selects it.
    const span=wheels?Math.max(28,25*aspect):Math.max(width,49*aspect)+explode*Math.max(18,30*aspect);
    return P.state(Explorer.gauge(options),{
      yawDeg:yaw-(view==='angle'?28*explode:0),tiltDeg:tilt-(view==='angle'?12*explode:0),
      aspect,spanMm:span/zoom,centerMm:wheels?[26.5,0,6]:[0,0,6+explode*5],explode,selected:chosen
    });
  }
  function offline(){
    const src=Explorer.studio.preview(spec);
    const img=document.querySelector('#fallback img');
    if(src){img.src='../'+src;img.hidden=false}
    else{img.hidden=true;img.removeAttribute('src')}
  }
  function useRenderer(next){
    renderer=next;
    const unavailable=!renderer;
    box.classList.toggle('offline',unavailable);
    $('fallback').hidden=!unavailable;
    for(const section of all('.assembly,.camera,.touch,.spacing,#explode,#explode + .bar'))section.hidden=unavailable;
    if(spec){
      activeTools();
      request();
    }
  }
  function initRenderer(){
    try{useRenderer(window.MechanismView.create(canvas))}
    catch(e){console.warn(e.message);useRenderer(null)}
  }
  function request(){
    if(!frame&&spec)frame=requestAnimationFrame(draw);
  }
  function draw(now){
    frame=0;
    if(!spec||document.querySelector('.workbench').hidden)return;
    let current=spec;
    if(sweep){
      const t=Math.max(0,(now-sweep.start)/1000);
      if(t>=GLB.duration)stopSweep();
      else{
        const n=Math.round(GLB.readingAtTime(spec.values[reading],t));
        current=I.patch(spec,{[reading]:n});
        request();
      }
    }
    const s=inspect(current);
    updateReading(s);
    describe(s);
    if(!renderer){offline();return}
    const dpr=Math.min(devicePixelRatio||1,2,2000/Math.max(1,box.clientWidth));
    const w=Math.max(1,Math.round(box.clientWidth*dpr)),h=Math.max(1,Math.round(box.clientHeight*dpr));
    if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
    try{
      renderer.draw(P.drawState(s));
      shown=s;
      listParts(s);
      canvas.dataset.ready='true';
    }catch(e){
      stopSweep();
      console.warn(e.message);
      renderer.dispose();
      useRenderer(null);
    }
  }
  function stopSweep(){
    if(!sweep)return;
    sweep=null;
    $('sweep').querySelector('span').textContent='Sweep once';
    $('sweep').querySelector('path').setAttribute('d','m7 4 13 8-13 8Z');
    request();
  }
  function runSweep(){
    if(sweep){stopSweep();return}
    if(locked(reading)||!renderer)return;
    sweep={start:performance.now()};
    $('sweep').querySelector('span').textContent='Stop sweep';
    $('sweep').querySelector('path').setAttribute('d','M5 5h14v14H5Z');
    request();
  }
  function separate(percent){
    explode=Number(percent)/100;
    $('explode').value=percent;
    $('distance').textContent=percent+'%';
    if(explode&&(view==='front'||view==='gears'))selectView('angle');
    request();
  }
  function zoomBy(factor){
    zoom=clamp(zoom*factor,.48,4.5);
    request();
  }
  function point(e){
    if(!drag||drag.id!==e.pointerId||!shown)return;
    if(drag.orbit){
      yaw=drag.yaw-(e.clientX-drag.x)*.5;
      tilt=clamp(drag.tilt+(e.clientY-drag.y)*.45,-74,74);
      if(view!=='custom'){
        if(view==='gears')zoom=1.6;
        view='custom';
        setMode(mode);
      }
      request();
    }else{
      const r=canvas.getBoundingClientRect();
      const n=P.readingAt((e.clientX-r.left)/r.width,(e.clientY-r.top)/r.height,shown);
      if(n!==null&&(sweep||n!==spec.values[reading]))read(n);
    }
  }
  canvas.addEventListener('pointerdown',e=>{
    if(!shown||drag||e.button!==0)return;
    canvas.setPointerCapture(e.pointerId);
    canvas.focus({preventScroll:true});
    const orbit=e.shiftKey||mode==='orbit'||locked(reading);
    drag={id:e.pointerId,x:e.clientX,y:e.clientY,orbit,
      yaw:yaw-(view==='angle'?28*explode:0),tilt:tilt-(view==='angle'?12*explode:0)};
    if(orbit)canvas.classList.add('dragging');
    else point(e);
  });
  canvas.addEventListener('pointermove',point);
  canvas.addEventListener('lostpointercapture',()=>{drag=null;canvas.classList.remove('dragging')});
  canvas.addEventListener('keydown',e=>{
    if(e.ctrlKey||e.altKey||e.metaKey)return;
    const n=shown?.values[reading]??spec.values[reading];
    const keys={ArrowUp:n+1,ArrowRight:n+1,ArrowLeft:n-1,ArrowDown:n-1,PageUp:n+10,PageDown:n-10,Home:0,End:100};
    if(Object.hasOwn(keys,e.key))read(keys[e.key]);
    else if(e.key===' ')runSweep();
    else if(['+','='].includes(e.key))zoomBy(1.2);
    else if(e.key==='-')zoomBy(1/1.2);
    else return;
    e.preventDefault();
  });
  function save(){
    if(!spec)return;
    stopSweep();
    try{
      const animated=$('animation').checked&&!locked(reading);
      const data=GLB.encode(Explorer.gauge(spec),{animation:animated});
      const url=URL.createObjectURL(new Blob([data],{type:'model/gltf-binary'}));
      const a=document.createElement('a');
      a.href=url;
      a.download='nocturne-gauge.glb';
      a.click();
      setTimeout(()=>URL.revokeObjectURL(url),60000);
      $('saved').textContent=(animated?'Animated':'Static')+' GLB · '+(data.length/1e6).toFixed(2)+' MB';
      error(null);
    }catch(e){error(e)}
  }
  for(const l of levels){
    const button=document.createElement('button');
    button.dataset.level=l.value;
    button.textContent=l.value;
    button.title=l.label;
    button.setAttribute('aria-label',l.value+' · '+l.label);
    button.onclick=()=>change(construction,l.value);
    $('levels').appendChild(button);
  }
  for(const el of all('[data-view]'))el.onclick=()=>selectView(el.dataset.view);
  for(const el of all('[data-mode]'))el.onclick=()=>{
    if(el.dataset.mode==='turn'&&['gears','back'].includes(view))selectView('front');
    setMode(el.dataset.mode);
  };
  for(const el of all('[data-reading]'))el.onclick=()=>read(Number(el.dataset.reading));
  for(const el of all('[data-explode]'))el.onclick=()=>separate(el.dataset.explode);
  $('reading').oninput=e=>read(e.target.valueAsNumber);
  $('number').onfocus=e=>{stopSweep();e.target.value=spec.values[reading];e.target.select()};
  $('number').onchange=e=>{
    const field=e.target;
    if(!spec)return;
    if(!field.validity.valid||!Number.isInteger(field.valueAsNumber)){
      field.value=spec.values[reading];
      error(new Error('Enter '+field.min+' to '+field.max+' in steps of '+field.step+'.'));
      return;
    }
    change(reading,field.valueAsNumber);
  };
  $('number').onkeydown=e=>{if(e.key==='Enter'||e.key==='Escape'){if(e.key==='Escape')e.target.value=spec.values[reading];e.target.blur()}};
  $('explode').oninput=e=>separate(e.target.value);
  $('fit').onclick=()=>{zoom=1;if(view==='gears')selectView('angle');request()};
  $('smaller').onclick=()=>zoomBy(1/1.22);
  $('larger').onclick=()=>zoomBy(1.22);
  $('clear').onclick=()=>{chosen=null;request()};
  $('sweep').onclick=runSweep;
  $('reset').onclick=()=>reset();
  $('animation').onchange=e=>{wantClip=e.target.checked;$('saved').textContent=''};
  $('export').onclick=save;
  canvas.addEventListener('webglcontextlost',e=>{
    e.preventDefault();
    stopSweep();
    delete canvas.dataset.ready;
    renderer?.dispose();
    useRenderer(null);
  });
  canvas.addEventListener('webglcontextrestored',initRenderer);
  new ResizeObserver(request).observe(box);
  window.addEventListener('hashchange',load);
  initRenderer();
  load();
})();
