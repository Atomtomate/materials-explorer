/* Scene controls are outside the instrument contract. The embedded design can
 * still be opened on its own, including its original camera and locks. */
(() => {
  'use strict';
  const P=NocturnePlacement;
  const byId=id=>document.getElementById(id);
  const icon=id=>'<svg aria-hidden="true"><use href="#'+id+'"/></svg>';
  const escape=value=>String(value).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
  const compact={design:'Design',parlour:'Daylight',platform:'Steam',left:'From left',right:'From right'};
  const titles={cuff:'Wrist cuff',station:'Station 3A'};
  function controls(key,options) {
    return options.map(id=>{
      const name=P.labels[key][id];
      const symbol=key==='support'?icon(id==='bench'?'oak-icon':'rail-icon'):'';
      return '<button type="button" aria-label="'+name+'" title="'+name+'" data-placement="'+key+
        '" data-choice="'+id+'">'+symbol+(compact[id]||name)+'</button>';
    }).join('');
  }
  const action=(id,label,symbol)=>'<button type="button" class="icon" id="placement-'+id+'" title="'+label+'" aria-label="'+label+'">'+icon(symbol)+'</button>';
  function markup(pairs,view) {
    const pair=pairs[0];
    const single=pairs.length===1;
    return [
      '<div class="scene-column">',
      '<div class="bar scene-top"><button class="quiet" id="placement-back">'+icon('arrow')+'Back to instrument</button>',
      '<div class="tools">'+action('undo','Undo placement edit','undo')+action('redo','Redo placement edit','redo')+
      '<button class="quiet" id="placement-reset">'+icon('reset')+'Reset</button></div></div>',
      '<h1 id="placement-title" tabindex="-1">'+titles[view.host]+' <i id="placement-where"></i></h1>',
      '<div id="scene-plate"><div id="placement-picture"></div>',
      '<button type="button" id="placement-expand" title="Enlarge render" aria-label="Enlarge render" hidden>'+icon('expand')+'</button></div>',
      '<div class="bar scene-result"><span id="placement-status" role="status"></span>',
      '<a class="quiet" id="placement-image" target="_blank" rel="noopener" hidden></a></div>',
      '<div class="scene-note" id="placement-note" hidden><span></span><button class="quiet" id="placement-match"></button></div>',
      '<div class="scene-source"><span id="placement-summary"></span><button class="quiet" id="placement-agent">'+icon('copy')+'Agent request</button></div>',
      '</div>',
      '<aside class="scene-controls" aria-labelledby="placement-settings">',
      '<div class="bar"><h2 id="placement-settings">Scene placement</h2><button class="quiet mobile" id="placement-top">Preview '+icon('up')+'</button></div>',
      '<section class="scene-set"><h3 id="placement-support-label">Support</h3>',
      single?'<div class="scene-fixed">'+icon('oak-icon')+P.labels.support[pair.support]+'</div>':
        '<div class="scene-options" role="group" aria-labelledby="placement-support-label">'+controls('support',pairs.map(p=>p.support))+'</div>',
      '<p id="placement-fit"></p></section>',
      '<section class="scene-set" id="placement-position"><div class="bar"><label for="placement-x">Position on bench</label>',
      '<span class="exact"><input id="placement-x" type="number" aria-label="Horizontal position in millimetres" required><span>mm</span></span></div>',
      '<input type="range" id="placement-slider" aria-label="Slide across bench">',
      '<div class="scene-stops"><button data-shift="-1"></button><button data-shift="0">Centre</button><button data-shift="1"></button></div></section>',
      '<section class="scene-set"><h3 id="placement-camera-label">'+icon('camera')+'Scene camera</h3>',
      '<div class="scene-options" role="group" aria-labelledby="placement-camera-label">'+controls('camera',pair.cameras)+'</div><p id="placement-view"></p></section>',
      '<section class="scene-set"><h3 id="placement-light-label">'+icon('light')+'Scene light</h3>',
      '<div class="scene-options" role="group" aria-labelledby="placement-light-label">'+controls('light',pair.lights)+'</div><p id="placement-light"></p></section>',
      '<section class="scene-set scene-output"><div class="scene-render">',
      '<select aria-label="Scene render quality" id="placement-quality"><option value="preview">Preview</option><option value="final">Final</option></select>',
      '<select aria-label="Scene render size" id="placement-size">'+[720,900,1200,1536].map(w=>'<option value="'+w+'" '+(w===900?'selected':'')+'>'+w+' × '+w*2/3+'</option>').join('')+'</select></div>',
      '<button class="primary" id="placement-render"></button>',
      '<div id="placement-progress" hidden><progress max="100" aria-label="Rendering progress"></progress><p role="status"></p></div>',
      '<p id="placement-error" role="alert" hidden></p>',
      '<p id="placement-save">Save JSON keeps the scene and the original instrument together.</p>',
      '</section>',
      '</aside>'
    ].join('');
  }

  function create({dialog,notice,report,back,onChange}) {
    const root=byId('placement'), instrument=byId('instrument');
    const save=document.querySelector('.files [data-action=export]'), share=document.querySelector('.files [data-action=share]');
    const instrumentTabs=document.querySelectorAll('#mx-primary [data-mx-to="instrument"], #mx-sections [data-mx-to="instrument"]');
    const historyBack=[],historyNext=[],rendered=new Map();
    let record=null,pairs,view,lastFit,dragging=false,job,live,match,failedImages=new Set();
    function refreshHeader(active) {
      root.hidden=!active;
      instrument.hidden=active;
      document.querySelector('footer').hidden=active;
      save.setAttribute('aria-label',active?'Save placement JSON':'Export design');
      save.title=active?'Save placement JSON with the original instrument':'Save JSON or export ZIP';
      save.querySelector('span').textContent=active?'Save JSON':'Export';
      share.setAttribute('aria-label',active?'Share placement':'Share design');
      share.title=active?'Copy the placement link or JSON':'Copy a link or JSON';
      for(const tab of instrumentTabs)tab.setAttribute('href',active?Explorer.engine.link(record.design):'index.html');
      document.title=(active?titles[view.host]+' · Scene placement':'Instrument')+' · Materials Explorer';
    }
    function resume(design) {
      return P.create(design,lastFit?.host===design.values['scene.host']?lastFit.options:{});
    }
    function launchURL() {
      const base=Explorer.studio.online?location.origin:'http://127.0.0.1:47321';
      return base+'/desk/materials/studio/library/'+P.link(record);
    }
    function suspend(persisted) {
      cancel();
      if (!persisted) {live?.close();live=null;}
    }
    function hide() {
      lastFit=null;
      if(!record)return;
      suspend(false);
      record=null;
      historyBack.length=historyNext.length=0;
      root.replaceChildren();
      refreshHeader(false);
    }
    function leave() {
      const {host,support,camera,light,lateralMm}=view;
      hide();
      lastFit={host,options:{support,camera,light,lateralMm}};
      back();
    }
    function open(next) {
      const state=P.resolve(next);
      hide();
      record=state.spec;
      view=state;
      dragging=false;
      pairs=P.list(record.design);
      root.innerHTML=markup(pairs,view);
      refreshHeader(true);
      live=PlacementPreview.create(byId('placement-picture'),status);
      refresh();
      window.scrollTo({top:0,behavior:'instant'});
      byId('placement-title').focus({preventScroll:true});
    }
    function change(next,remember=true) {
      const state=P.resolve(next);
      if (JSON.stringify(state.spec)===JSON.stringify(record)) return;
      if (remember) {
        historyBack.push(record);
        if(historyBack.length>100)historyBack.shift();
        historyNext.length=0;
      }
      cancel();
      view=state;
      record=state.spec;
      refresh();
    }
    function reverse(from,to) {
      if (!from.length) return;
      to.push(record);
      change(from.pop(),false);
    }
    function edit(changes,remember) {
      change(P.patch(record,changes),remember);
    }
    function shareRequest() {
      const body=JSON.stringify({method:'resolve',params:{spec:record}},null,2);
      dialog('Agent request','<p>Resolve this placement to inspect its support, camera, light and original design.</p>'+
        '<label>JSON request<textarea id="placement-request" readonly spellcheck="false" rows="10">'+escape(body)+'</textarea></label>'+
        '<div class="actions"><button class="primary" data-action="copy" data-target="placement-request">'+icon('copy')+'Copy request</button></div>');
    }
    function status(kind,width,height) {
      if (!record) return;
      const title={bundle:'Included render',render:'Local render',live:'Live estimate',diagram:'Position diagram',loading:'Preparing preview'}[kind];
      const label=byId('placement-status');
      label.className=kind;
      label.innerHTML='<span class="led"></span>'+title+(width?' <small>'+width+' × '+height+' px</small>':'');
      const approximate=kind==='live'||kind==='diagram';
      byId('placement-note').hidden=!approximate;
      if(approximate) {
        byId('placement-note').querySelector('span').textContent=kind==='live'?
          'Simplified setting. Render the scene for final light and materials.':
          'WebGL preview unavailable. Render the scene to check its lighting.';
      }
    }
    // A reference can be offered only if it preserves every design value.
    // Always spell out which scene settings the shortcut changes.
    function nearest() {
      const pair=pairs.find(p=>p.support===view.support);
      const cameras=new Set([view.camera,...pair.cameras]);
      const lights=new Set([view.light,...pair.lights]);
      for(const camera of cameras)for(const light of lights) {
        const candidate=P.patch(record,{lateralMm:0,camera,light});
        const preview=P.preview(candidate);
        if (!preview||failedImages.has('../../../../output/nocturne/'+preview)) continue;
        const changes=[];
        if(view.lateralMm!==0)changes.push('centred position');
        if(view.camera!==candidate.camera)changes.push(P.labels.camera[candidate.camera].toLowerCase());
        if(view.light!==candidate.light)changes.push(P.labels.light[candidate.light].toLowerCase());
        if(changes.length)return {candidate,label:'View render with '+changes.join(' · ')};
      }
      return null;
    }
    function draw() {
      const local=rendered.get(JSON.stringify(record));
      const src=local?.url||(view.preview?'../../../../output/nocturne/'+view.preview:null);
      const target=byId('placement-picture'),link=byId('placement-image');
      const exact=src&&!failedImages.has(src);
      link.hidden=byId('placement-expand').hidden=!exact;
      const description=titles[view.host]+' · '+P.labels.support[view.support]+' · '+P.labels.camera[view.camera]+' · '+P.labels.light[view.light]+
        ' · gauge at '+view.assembly.values['gauge.reading']+'% · offset '+view.lateralMm+' mm';
      if(exact) {
        live.hide();
        const img=new Image();
        img.alt=description;
        img.onload=()=>{
          if(img.isConnected)status(local&&local.report?.source!=='bundled'?'render':'bundle',img.naturalWidth,img.naturalHeight);
        };
        img.onerror=()=>{
          if(!img.isConnected)return;
          failedImages.add(src);
          draw();
          notice('This image could not be opened. Render a fresh scene to replace it.');
        };
        target.replaceChildren(img);
        status('loading');
        img.src=src;
        link.href=src;
        if(local)link.download='nocturne-'+view.host+'-'+view.support+'.webp';
        else link.removeAttribute('download');
        link.innerHTML=local?icon('export')+'Save image':'Full PNG '+icon('out');
      }else {
        link.removeAttribute('href');
        const button=byId('placement-match');
        match=nearest();
        button.hidden=!match;
        button.textContent=match?.label||'';
        live.show(view,description);
      }
    }
    function refresh() {
      const hash=P.link(record).slice('index.html'.length);
      if(location.hash!==hash)history.replaceState(null,'',hash);
      onChange?.();
      byId('placement-error').hidden=true;
      byId('placement-undo').disabled=!historyBack.length;
      byId('placement-redo').disabled=!historyNext.length;
      const {support,host,camera,cameraPlan,light,lateralMm,assembly}=view;
      const rail=support==='rail',cuff=host==='cuff';
      const range=pairs.find(p=>p.support===support).lateralMm;
      byId('placement-where').textContent=rail?'on the railing':'on oak';
      byId('placement-fit').textContent=rail?'Two brackets fix the panel at the centre of the rail.':
        cuff?'Four strap ends rest on the oak.':lateralMm?'Switching to the railing will centre the panel.':'The panel rests on its lower edge.';
      byId('placement-view').textContent=cameraPlan.elevationDeg+'° elevation · '+cameraPlan.yawDeg+'° yaw · '+
        (camera==='front'?'Face and controls':camera==='raised'?'Mount and depth':camera==='high'?'Dial and scale':'Gap under the leather');
      const lamp=view.lightingValues;
      byId('placement-light').textContent=cuff?view.lightingPlan.kelvin.toLocaleString('en-US')+' K · Calibrated key, fixed fill lights.':
        (light==='design'?Explorer.model(record.design).catalog.environments.find(e=>e.id===lamp['environment.id']).name:P.labels.light[light])+
        ' · '+lamp['light.kelvin'].toLocaleString('en-US')+' K';
      const lockCount=record.design.locks.length, alloy=assembly.values['gauge.alloy'];
      byId('placement-summary').textContent=assembly.values['gauge.reading']+'% reading · '+alloy+' gauge · '+lockCount+(lockCount===1?' lock':' locks');
      for(const b of root.querySelectorAll('[data-placement]')){
        b.setAttribute('aria-pressed',String(view[b.dataset.placement]===b.dataset.choice));
      }
      byId('placement-position').hidden=rail;
      if (!rail) {
        for(const id of ['placement-x','placement-slider']) {
          const field=byId(id);
          for(const k of ['min','max','step'])field[k]=range[k];
          field.value=lateralMm;
          field.style.setProperty('--at',(lateralMm-range.min)/(range.max-range.min)*100+'%');
        }
        root.querySelector('[data-shift="-1"]').textContent='−'+Math.abs(range.min)+' mm';
        root.querySelector('[data-shift="1"]').textContent='+'+range.max+' mm';
      }
      renderControls();
      draw();
    }
    function renderControls() {
      if(!record)return;
      const busy=!!job,online=Rendering.ready;
      byId('placement-progress').hidden=!busy;
      const button=byId('placement-render');
      button.innerHTML=busy?'Cancel render':online?icon('render-icon')+'Render scene':'Enable local rendering';
      button.className=busy||!online?'outline':'primary';
      root.querySelector('.scene-render').hidden=!online&&!busy;
      byId('placement-quality').disabled=byId('placement-size').disabled=busy;
      byId('placement-save').textContent=online?'Save JSON keeps the scene and original design together.':
        'Save the scene as JSON to reopen it in the app and render new views.';
    }
    function cancel() {
      if(!job)return;
      const previous=job;
      job=null;
      if(previous.id)InstrumentStudio.rpc('cancel',{id:previous.id}).catch(()=>{});
      renderControls();
    }
    async function render() {
      if(job){cancel();notice('Render canceled.');return;}
      if(!Rendering.ready){Rendering.show(launchURL);return;}
      const spec=record;
      const options={quality:byId('placement-quality').value,width:Number(byId('placement-size').value)};
      const request=job={};
      const progress=byId('placement-progress'),bar=progress.querySelector('progress'),label=progress.querySelector('p');
      bar.removeAttribute('value');
      label.textContent='Requesting scene…';
      byId('placement-error').hidden=true;
      renderControls();
      try{
        let task=await InstrumentStudio.rpc('render',{spec,options});
        request.id=task.id;
        if(job!==request){
          if(task.id)InstrumentStudio.rpc('cancel',{id:task.id}).catch(()=>{});
          return;
        }
        while(job===request){
          if(task.status==='failed')throw new Error(task.error?.message||'Scene render failed.');
          if(task.status==='canceled'){notice('Render canceled.');return;}
          if(task.status==='complete'){
            if(!task.url)throw new Error('The rendered image is unavailable.');
            rendered.set(JSON.stringify(spec),task);
            failedImages.delete(task.url);
            draw();
            return;
          }
          if(Number.isFinite(task.progress))bar.value=task.progress;
          else bar.removeAttribute('value');
          label.textContent=task.stage||'Rendering…';
          await new Promise(resolve=>setTimeout(resolve,450));
          if(job!==request)return;
          task=await InstrumentStudio.rpc('status',{id:request.id});
        }
      }catch(error){
        if(job===request){
          const alert=byId('placement-error');
          alert.textContent=error.issue?.message||error.message;
          alert.hidden=false;
        }
      }finally{
        if(job===request){job=null;renderControls();}
      }
    }
    root.addEventListener('click',e=>{
      const b=e.target.closest('button');
      if(!b||b.disabled)return;
      try{
        if(b.dataset.placement){
          const key=b.dataset.placement,id=b.dataset.choice;
          if(view[key]===id)return;
          const changes={[key]:id};
          if(key==='support'&&id==='rail')changes.lateralMm=0;
          edit(changes);
        }else if(b.dataset.shift){
          const {min,max}=pairs.find(p=>p.support===view.support).lateralMm;
          edit({lateralMm:b.dataset.shift==='0'?0:b.dataset.shift==='1'?max:min});
        }else switch(b.id){
          case 'placement-back': leave(); break;
          case 'placement-undo': reverse(historyBack,historyNext); break;
          case 'placement-redo': reverse(historyNext,historyBack); break;
          case 'placement-reset': change(P.create(record.design)); break;
          case 'placement-match': if(match)change(match.candidate); break;
          case 'placement-agent': shareRequest(); break;
          case 'placement-render': render(); break;
          case 'placement-top': byId('scene-plate').scrollIntoView({block:'center'}); break;
          case 'placement-expand': {
            const img=byId('placement-picture').querySelector('img');
            if(img)dialog(titles[view.host]+' · '+P.labels.support[view.support],
              '<img class="enlarged" src="'+escape(img.getAttribute('src'))+'" alt="'+escape(img.alt)+'">','wide');
            break;
          }
        }
      }catch(error){report(error);}
    });
    function updateNumber(input) {
      if (!input.validity.valid) {
        input.value=view.lateralMm;
        notice('Choose a whole number between '+input.min+' and '+input.max+' mm.');
      }else edit({lateralMm:input.valueAsNumber});
    }
    root.addEventListener('input',e=>{
      if(e.target.id!=='placement-slider')return;
      edit({lateralMm:e.target.valueAsNumber},!dragging);
      dragging=true;
    });
    root.addEventListener('change',e=>{
      switch(e.target.id){
        case 'placement-slider': dragging=false;break;
        case 'placement-x': updateNumber(e.target);break;
        case 'placement-quality': byId('placement-size').value=e.target.value==='preview'?900:1536;break;
      }
    });
    document.addEventListener('keydown',e=>{
      if(!record||e.isComposing||document.querySelector('dialog[open]'))return;
      if(e.target.id==='placement-x'){
        if(e.key==='Enter'){e.preventDefault();updateNumber(e.target);}
        if(e.key==='Escape'){e.target.value=view.lateralMm;e.target.blur();}
        return;
      }
      if(e.key==='Escape'){e.preventDefault();leave();return;}
      if((e.ctrlKey||e.metaKey)&&['z','y'].includes(e.key.toLowerCase())){
        e.preventDefault();
        if(e.shiftKey||e.key.toLowerCase()==='y')reverse(historyNext,historyBack);
        else reverse(historyBack,historyNext);
      }
    });
    addEventListener('rendererchange',renderControls);
    return {get record(){return record;},get active(){return !!record;},open,hide,resume,suspend,launchURL};
  }
  window.PlacementEditor=Object.freeze({create});
})();
