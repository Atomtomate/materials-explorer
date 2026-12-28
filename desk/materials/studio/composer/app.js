// The same immutable document drives the tree, editor, comparisons and renderer.
(() => {
  'use strict';
  if(location.hash && !location.hash.startsWith('#spec=')) return;
  const C=window.Cabinet, S=window.Studio;
  const {axes,components,facets,recipes,model}=C.catalog;
  const $=(selector,root=document)=>root.querySelector(selector);
  const $$=(selector,root=document)=>[...root.querySelectorAll(selector)];
  const esc=v=>String(v).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
  const icon=id=>`<svg aria-hidden="true"><use href="#${id}"/></svg>`;
  const button=(action,id,title,extra='')=>`<button class="icon" data-action="${action}" aria-label="${esc(title)}" title="${esc(title)}" ${extra}>${icon(id)}</button>`;
  const option=(value,label,current)=>`<option value="${esc(value)}"${current===value?' selected':''}>${esc(label)}</option>`;
  const component=id=>components.find(c=>c.id===id);
  const fields=id=>C.keys.filter(k=>axes[k].component===id);
  const property=k=>`${component(axes[k].component).label} · ${axes[k].label}`;
  const format=(k,v)=>v===null?'Shared':axes[k].options?.find(o=>o.value===v)?.label??(v===''?'Blank':v+(axes[k].unit||''));
  const count=(n,label)=>`${n} ${label}${n!==1?'s':''}`;
  const defaults=C.create();
  const panel=$('#panel'), content=$('#panel-content'), large=$('#large');
  let toastId=0;
  function notify(message,alert=false) {
    const toast=$('#toast');
    (panel.open?panel:large.open?large:document.body).append(toast);
    toast.textContent=message;
    toast.classList.toggle('warning',alert);
    toast.hidden=false;
    clearTimeout(toastId);
    toastId=setTimeout(()=>toast.hidden=true,alert?7500:3600);
  }
  function report(e) {
    const issue=e.issue;
    const field=issue?.path?.split('/').pop();
    const prefix=C.keys.includes(field)?property(field)+' · ':'';
    notify(prefix+(issue?.message||e.message),true);
  }
  function show(title,html,mode='') {
    $('#panel-title').textContent=title;
    panel.className=mode;
    content.innerHTML=html;
    if(!panel.open)panel.showModal();
    content.scrollTop=0;
  }

  // The URL carries the complete session document. Reusable patches are local.
  let spec=defaults;
  if(location.hash){
    try {spec=C.fromHash(location.hash)} catch(e){report(e)}
  }
  const params=new URLSearchParams(location.search);
  const initialPart=component(params.get('part'));
  let resolved=C.resolve(spec), selected=initialPart?.id||'scene', axis=fields(selected)[0], second='';
  if(fields(selected).includes(params.get('field')))axis=params.get('field');
  const records=[{spec,title:spec===defaults?'Original cabinet':'Opened link'}];
  let cursor=0,pinned=null;
  const folded=new Set();
  const storageKey=model+'.recipes';
  let saved=[];
  function readSaved() {
    try {
      const rows=C.parse(localStorage.getItem(storageKey)??'[]');
      if(Array.isArray(rows))return rows;
    } catch { /* Never replace an unreadable list with an empty one. */ }
    throw new Error('Could not read the saved recipes in this browser.');
  }
  function savedRecipe(row) {
    if(row?.model!==model)return null;
    try {return C.recipe(row.name,row.changes)}
    catch {return null} // Leave unfamiliar records intact on disk.
  }
  function refreshSaved() {
    try {
      const local=readSaved().filter(row=>row?.model===model);
      saved=local.map(savedRecipe).filter(Boolean);
      if(saved.length!==local.length)notify('Some saved recipes could not be opened. Their data is still in this browser.',true);
    }
    catch(e){report(e)}
    renderRecipes();
    if(panel.open&&$('#results.recipes'))results();
  }
  function writeSaved(recipe,remove=false) {
    // Serialize the entire read/check/write, not just setItem. A fresh read
    // also handles stale tabs in browsers without the Web Locks API.
    function write() {
      const rows=readSaved();
      const index=rows.findIndex(row=>savedRecipe(row)?.id===recipe.id);
      if(remove) {
        if(index<0||JSON.stringify(savedRecipe(rows[index]))!==JSON.stringify(recipe)){
          refreshSaved();
          throw new Error('This recipe changed in another tab. Check the updated list.');
        }
        rows.splice(index,1);
      } else {
        if(index>=0||recipes.some(r=>r.id===recipe.id))throw new Error('That name is already in use. Choose another name.');
        rows.unshift(recipe);
      }
      localStorage.setItem(storageKey,JSON.stringify(rows));
      refreshSaved();
    }
    return navigator.locks?navigator.locks.request(storageKey,write):write();
  }
  addEventListener('storage',e=>{if(e.key===storageKey||e.key===null)refreshSaved()});
  addEventListener('pageshow',e=>{if(e.persisted)refreshSaved()});
  const link=()=>new URL(C.link(spec),location.href).href;
  function remember() {
    try {history.replaceState(null,'',link())} catch { /* Copy link also works with read-only URLs. */ }
  }
  window.addEventListener('hashchange',()=>{
    if(!location.hash||location.hash.startsWith('#spec=')){
      try {commit(location.hash?C.fromHash(location.hash):defaults,'Opened link')}catch(e){report(e)}
    }
  });
  const locked=k=>spec.locks.includes(k);
  const blockedBy=k=>spec.locks.find(p=>p!==k&&resolved.sources[p]===k);
  const disabled=k=>locked(k)||!!blockedBy(k);
  const changed=k=>spec.values[k]!==axes[k].default;
  function checkout(i) {
    if(i<0||i>=records.length)return;
    const next=records[i].spec, rerender=S.rawIdentity(next)!==S.rawIdentity(spec);
    cursor=i;
    spec=next;
    resolved=C.resolve(spec);
    if(rerender) {
      if(activeJob?.kind!=='package')cancel();
      quality={};
    }
    remember();
    draw();
  }
  function commit(next,title) {
    if(JSON.stringify(spec)===JSON.stringify(next))return false;
    records.splice(cursor+1,Infinity,{spec:next,title});
    checkout(cursor+1);
    return true;
  }
  function update(changes,title) {
    try {return commit(C.patch(spec,changes),title)}
    catch(e){report(e);renderInspector();return false}
  }
  function select(id,key) {
    selected=id;
    axis=key||fields(id).find(k=>!disabled(k))||fields(id)[0];
    second='';
    for(let c=component(id);c;c=component(c.parent))folded.delete(c.id);
    renderTree();
    renderInspector();
    renderVariants();
  }
  function chooseAxis(key) {
    if(key===axis)return;
    axis=key;
    if(second===axis)second='';
    for(const row of $$('.field'))row.classList.toggle('active',row.dataset.field===axis);
    for(const b of $$('[data-action="axis"]'))b.setAttribute('aria-pressed',String(b.dataset.key===axis));
    renderVariants();
  }
  function edit(key,value) {
    const desc=property(key)+' → '+format(key,value);
    return update({[key]:value},desc);
  }
  function toggleLock(k) {
    const next=locked(k)?spec.locks.filter(v=>v!==k):[...spec.locks,k];
    commit(C.locks(spec,next),(locked(k)?'Unlocked ':'Locked ')+property(k));
  }
  function reset() {
    const list=fields(selected).filter(k=>!disabled(k)&&changed(k));
    update(Object.fromEntries(list.map(k=>[k,axes[k].default])),'Reset '+component(selected).label);
  }

  // A blur may commit a number while the next button is already pressed. Keep
  // controls in place so the click is delivered and keyboard focus survives.
  function refresh(target,html) {
    const template=document.createElement('template');
    template.innerHTML=html;
    function sync(parent,fresh) {
      for(const [index,node] of fresh.childNodes.entries()){
        const old=parent.childNodes[index];
        if(!old){parent.append(node.cloneNode(true));continue}
        if(old.nodeName!==node.nodeName){old.replaceWith(node.cloneNode(true));continue}
        if(node.nodeType!==Node.ELEMENT_NODE){if(old.nodeValue!==node.nodeValue)old.nodeValue=node.nodeValue;continue}
        for(const name of old.getAttributeNames())if(!node.hasAttribute(name))old.removeAttribute(name);
        for(const name of node.getAttributeNames())if(node.getAttribute(name)!==old.getAttribute(name))old.setAttribute(name,node.getAttribute(name));
        sync(old,node);
        if((old.matches('input,select'))&&old.value!==node.value)old.value=node.value;
      }
      while(parent.childNodes.length>fresh.childNodes.length)parent.lastChild.remove();
    }
    sync(target,template.content);
  }
  function renderTree() {
    const branch=parent=>components.filter(c=>c.parent===parent).map(c=>{
      const id=c.id, kids=components.some(v=>v.parent===id), keys=fields(id);
      const marked=keys.some(changed),isLocked=keys.some(locked);
      return `<li>
        <div class="node ${id===selected?'selected':''}">
          ${kids?`<button data-action="fold" data-id="${id}" class="fold" aria-expanded="${!folded.has(id)}" aria-label="${folded.has(id)?'Expand':'Collapse'} ${c.label}">${icon('chevron')}</button>`:'<span class="space"></span>'}
          <button data-action="select" data-id="${id}" aria-pressed="${id===selected}" title="${c.description}">
            <span class="piece" data-piece="${id}"></span>${c.label}
            ${isLocked?icon('lock'):marked?'<i aria-label="Edited"></i>':''}
          </button>
        </div>
        ${kids&&!folded.has(id)?`<ul>${branch(id)}</ul>`:''}
      </li>`;
    }).join('');
    refresh($('#tree'),`<ul>${branch(null)}</ul>`);
    $('#components').innerHTML=components.map(c=>option(c.id,c.label,selected)).join('');
  }
  function renderRecipes() {
    const choices=[...saved,...['copper-lamplight','nickel-and-cobalt','handles-raised'].map(id=>recipes.find(r=>r.id===id)).filter(Boolean)].slice(0,3);
    $('#recipes').innerHTML=choices.map(r=>`<button data-action="recipe" data-id="${esc(r.id)}" title="Apply ${esc(r.name)}">${icon(saved.includes(r)?'save':'layers')}<span>${esc(r.name)}</span></button>`).join('');
  }
  function control(k) {
    const a=axes[k],value=spec.values[k],effective=resolved.values[k];
    const attr=`data-key="${k}" aria-label="${a.label}"${disabled(k)?' disabled':''}`;
    if(a.options){
      const inherited=a.inherits?option('',`Shared · ${format(k,resolved.values[a.inherits])}`,value??''):'';
      const pigment=/\.(alloy|hide|wood|enamel|jewel)$/.test(k);
      return `<div ${pigment?`class="swatch" data-swatch="${effective}"`:''}>
        <select ${attr}>${inherited}${a.options.map(o=>option(o.value,o.label,value)).join('')}</select>
      </div>`;
    }
    if(a.type==='string')return `<input type="text" ${attr} value="${esc(value)}" placeholder="No lettering" autocomplete="off" spellcheck="false">`;
    const limits=`min="${a.min}" max="${a.max}" step="${a.step}"`;
    return `<div class="number">
      <input type="range" ${limits} data-slider="${k}" value="${effective}" aria-label="${a.label} slider" ${disabled(k)?'disabled':''}>
      <div class="entry"><input type="number" ${attr} ${limits} value="${effective}" inputmode="decimal">${a.unit||''}</div>
    </div>`;
  }
  function renderField(k) {
    const a=axes[k],block=blockedBy(k),inherited=spec.values[k]===null;
    const shared=a.inherits?`<button class="inherit" data-key="${k}" data-action="inherit"
      aria-pressed="${inherited}" title="${inherited?'Override shared value':'Use shared value'}" ${disabled(k)?'disabled':''}>${icon('link')}${inherited?'Shared':'Override'}</button>`:'';
    return `<div class="field ${axis===k?'active':''}" data-field="${k}">
      <div class="field-head">
        <button data-action="axis" data-key="${k}" aria-pressed="${axis===k}" title="Compare ${a.label.toLowerCase()} variants">${a.label}</button>
        ${shared}
        ${button('lock',locked(k)?'lock':'open',(locked(k)?'Unlock ':'Lock ')+a.label,`data-key="${k}" aria-pressed="${locked(k)}"`)}
      </div>
      ${control(k)}
      ${block?`<button class="note text-button" data-action="jump" data-key="${block}">Locked by ${component(axes[block].component).label} ${icon('arrow')}</button>`:''}
    </div>`;
  }
  function focusView() {
    const crop={
      'handles.left':'left','handles.right':'right',dial:'dial',
      plaque:'plaque',ornaments:'ornament','materials.hardware':'left'
    }[selected];
    const current=spec.values['scene.view'];
    const target=crop&&current!==crop?crop:'cabinet';
    if(target===current||disabled('scene.view'))return '';
    const name=target==='cabinet'?'Full cabinet':target==='left'&&selected==='materials.hardware'?'Left handle close-up':'Close-up';
    return `<button class="text-button" data-action="focus" data-id="${target}">${icon('circle')}${name}</button>`;
  }
  function renderInspector() {
    $('a[data-browse]').href='library/browse.html#'+new URLSearchParams({returnSpec:JSON.stringify(spec),focus:selected});
    const keys=fields(selected);
    $('[data-action="reset"]').disabled=!keys.some(k=>!disabled(k)&&changed(k));
    refresh($('#inspector-body'),`
      <div class="intro">
        <h3>${component(selected).label}</h3>
        <p>${component(selected).description}</p>
        ${focusView()}
      </div>
      ${keys.map(renderField).join('')}
      <div class="inspector-foot">
        ${keys.some(k=>axes[k].inherits)?'<button class="text-button" data-action="select" data-id="materials.hardware">Edit shared hardware '+icon('arrow')+'</button>':''}
        <button data-action="spec" class="text-button">${icon('code')} Inspect JSON</button>
      </div>`);
  }

  function surfaces() {
    const rows=components.map(({id,label})=>{
      const keys=fields(id).filter(k=>axes[k].group==='Surface');
      if(!keys.length)return '';
      const settings=keys.map(k=>{
        const shared=spec.values[k]===null, value=format(k,resolved.values[k]);
        const state=[shared?'Shared':'',disabled(k)?'Locked':''].filter(Boolean).join(' · ');
        return `<button data-action="jump" data-key="${k}" aria-label="${esc([property(k),value,state].filter(Boolean).join(' · '))}">
          <span>${axes[k].label}</span>
          <strong>${esc(value)}${shared?icon('link'):''}${disabled(k)?icon('lock'):''}</strong>
        </button>`;
      }).join('');
      return `<li>
        <h3><span class="piece" data-piece="${id}"></span>${label}</h3>
        <div class="surface-settings">${settings}</div>
      </li>`;
    }).join('');
    show('Edit surfaces',`
      <p>Choose a setting to edit it in the Inspector. Linked settings ${icon('link')} follow Shared hardware.</p>
      <ul class="surface-list">${rows}</ul>`,'surfaces');
  }

  // Project part targets and live labels through the same orthographic camera as the renderer.
  function targets() {
    const {center:[cx,cy,cz],size:[w,h],slope:[tan]}=resolved.camera;
    const cos=1/Math.hypot(1,tan),sin=tan*cos;
    function area(id,z,shape) {
      return `<g data-action="select" data-id="${id}" transform="translate(${w/2-cx*cos-(z-cz)*sin} ${h/2+cy}) scale(${cos} -1)">
        <title>${component(id).label}</title>${shape}</g>`;
    }
    const rect=(x,y,w,h,r=0)=>`<rect x="${x}" y="${y}" width="${w}" height="${h}" rx="${r}"/>`;
    const handle=(side,x)=>{
      const id='handles.'+side,angle=resolved.values[id+'.angleDeg']*Math.PI/180;
      return area(id,28+Math.sin(angle)*63,rect(x-152,30+78*(1-Math.cos(angle)),304,140-61*(1-Math.cos(angle)),30));
    };
    return `<svg viewBox="0 0 ${w} ${h}">
      ${area('frame',0,rect(0,0,1200,720))}
      ${area('backing',2,rect(59,206,1082,451))}
      ${area('ornaments',25,rect(87,235,255,398,50)+rect(858,235,255,398,50))}
      ${area('dial',17,'<circle cx="600" cy="432" r="247"/>')}
      ${area('plaque',7,rect(409,56,382,96,24))}
      ${handle('left',233.5)}${handle('right',966.5)}
    </svg>`;
  }
  function photograph(doc,url,alt='') {
    const labels=S.labels(doc).map(t=>`<text class="${t.key.split('.')[0]}" x="${1200*t.x}" y="${720*t.y}"
      font-size="${1200*t.size}" fill="${t.color}" data-limit="${1200*t.width}"
      text-anchor="middle" dominant-baseline="central" xml:space="preserve">${esc(t.text)}</text>`).join('');
    return `<img draggable="false" alt="${esc(alt)}" src="${esc(url)}" width="900" height="540">
      ${labels?`<svg viewBox="0 0 1200 720" aria-hidden="true">${labels}</svg>`:''}`;
  }
  let frame=0;
  function fitLabels() {
    cancelAnimationFrame(frame);
    frame=requestAnimationFrame(()=>{
      for(const text of $$('text[data-limit]')){
        if(text.getComputedTextLength()>+text.dataset.limit) {
          text.setAttribute('lengthAdjust','spacingAndGlyphs');
          text.setAttribute('textLength',text.dataset.limit);
        }
      }
    });
  }

  // A session URL may outlive its file. Keep the runtime entry so an explicit
  // retry can verify it before deciding whether another render is needed.
  const failedImages=new Set();
  function available(doc,options) {
    const url=S.preview(doc,options);
    return failedImages.has(url)?null:url;
  }
  function showDifference() {
    const button=$('#pin-button'), difference=$('#difference');
    button.setAttribute('aria-pressed',String(!!pinned));
    $('span',button).textContent=pinned?'Unpin':'Pin to compare';
    button.title=pinned?'Unpin cabinet':'Pin to compare';
    const baseline=pinned&&available(pinned),ready=baseline&&available(spec,quality);
    $('#comparison').hidden=!ready||JSON.stringify(pinned.values)===JSON.stringify(spec.values);
    difference.hidden=!pinned;
    if(!pinned)return;
    const delta=C.diff(pinned,spec);
    const changes=delta.values.length+delta.locks.length;
    const label=changes?count(changes,'change'):'Pinned · Edit a property to compare';
    difference.innerHTML=`<button class="text-button" data-action="diff">${icon('pin')}${label}</button>
      ${!baseline&&Rendering.ready?'<button class="text-button" data-action="render-pin">Render pinned</button>':''}
      ${changes?'<button class="text-button" data-action="restore">Restore pinned</button>':''}`;
    if(ready)$('#baseline').innerHTML=photograph(pinned,baseline,'Pinned design');
  }

  // At most one explicit job is active. Only the current view gets an automatic render.
  let quality={},activeJob=null,renderTimer;
  function cancel() {
    clearTimeout(renderTimer);
    activeJob?.abort.abort();
    activeJob=null;
    $('#progress').hidden=true;
  }
  function status(text,ok=false,action='') {
    if($('#status').textContent!==text)$('#status').textContent=text;
    $('.service').classList.toggle('ready',ok);
    $('#render').textContent=action;
    $('#render').hidden=!action;
  }
  function renderCanvas(auto=false) {
    clearTimeout(renderTimer);
    const url=S.preview(spec,quality),failed=failedImages.has(url);
    const final=quality.quality==='final',name=final?'Final':'Preview';
    refresh($('#targets'),url&&!failed?targets():'');
    const main=$('#current');
    if(url&&!failed) {
      main.innerHTML=photograph(spec,url,'Music cabinet in '+format('scene.lighting',resolved.values['scene.lighting']).toLowerCase());
      const image=$('img',main),bundled=!!S.bundled(spec,quality);
      function ready() {
        if(activeJob||!main.contains(image))return;
        const description=final?'Final render':bundled?'Included preview':'Rendered preview';
        status(`${description} · ${S.settings(quality).width} px`,true,Rendering.ready?(final?'Export final':'Render final'):'Render locally');
      }
      if(bundled)ready();
      else {
        if(!activeJob)status('Loading '+name.toLowerCase()+'…');
        image.onload=ready;
        image.onerror=()=>{
          if(!main.contains(image))return;
          failedImages.add(url);
          renderCanvas();
          renderVariants();
          notify('The preview file could not be loaded. Retry to check the saved image.',true);
        };
      }
    } else {
      main.innerHTML=`<div class="missing">
          ${icon('mark')}
          <h2>${failed?name+' unavailable':Rendering.ready?name+' pending':'Custom design'}</h2>
          <p>${Rendering.ready?'The renderer will use your exact settings.':'Enable local rendering to see this combination.'}</p>
          <button data-action="${Rendering.ready?'render':'service'}" class="outlined">${Rendering.ready?'Render '+name.toLowerCase():'Enable local rendering'}</button>
        </div>`;
      if(!activeJob)status(Rendering.ready?name+' needed':'Offline · No matching preview');
      if(auto&&Rendering.ready&&!activeJob&&!failed&&!final)renderTimer=setTimeout(()=>start('preview'),480);
    }
    showDifference();
    fitLabels();
  }
  function progress(job,info) {
    if(activeJob!==job)return;
    const total=job.total||1,done=job.done||0;
    const pct=Math.min(100,Math.max(0,Math.round((done*100+(info.progress||0))/total)));
    const task=total>1?`Variant ${done+1} of ${total} · `:'';
    const elapsed=Math.floor((performance.now()-job.start)/1000);
    const time=[Math.floor(elapsed/60),elapsed%60].map(n=>String(n).padStart(2,'0')).join(':');
    status(`${task}${info.stage||'Queued'} · ${pct}%`);
    $('#progress').hidden=false;
    $('#elapsed').textContent=time;
    $('#progress progress').value=pct;
    if(!available(spec,quality)){
      if(!$('#current .working'))$('#current').innerHTML=`<div class="missing working">${icon('mark')}<h2></h2>
        <p></p><button class="outlined" data-action="cancel">Cancel render</button></div>`;
      $('#current .working h2').textContent=info.stage||'Queued';
      $('#current .working p').textContent=pct+'%';
    }
  }
  async function start(kind,options={}) {
    if(!Rendering.ready){
      const included=S.online&&kind==='package'&&(options.views||[spec.values['scene.view']]).every(view=>
        S.bundled(view===spec.values['scene.view']?spec:C.patch(spec,{'scene.view':view}),
          {width:options.width,quality:options.quality}));
      if(!included)return service();
    }
    if(activeJob){notify('Finish or cancel the current render first.');return}
    clearTimeout(renderTimer);
    const job=activeJob={kind,start:performance.now(),abort:new AbortController()};
    const args=[info=>progress(job,info),job.abort.signal];
    try {
      if(kind==='variants'){
        const missing=new Map();
        for(const doc of choices)if(!available(doc))missing.set(S.rawIdentity(doc),doc);
        job.total=missing.size;
        job.done=0;
        for(const doc of missing.values()){
          progress(job,{stage:'Queued'});
          const result=await S.render(doc,{},...args);
          if(job!==activeJob)return;
          failedImages.delete(result.url);
          job.done++;
          renderVariants();
        }
      } else {
        progress(job,{stage:'Queued'});
        if(kind==='package') {
          await S.exportPackage(spec,options,...args);
          notify('Package ready for download.');
        } else {
          const opts=kind==='final'?{quality:'final'}:{};
          const result=await S.render(kind==='pinned'?pinned:spec,opts,...args);
          if(job!==activeJob)return;
          failedImages.delete(result.url);
          if(kind!=='pinned')quality=opts;
        }
      }
    } catch(e) {
      if(e.name!=='AbortError'&&activeJob===job)report(e);
    } finally {
      if(activeJob===job) {
        activeJob=null;
        $('#progress').hidden=true;
        renderCanvas(kind==='package');
        renderVariants();
      }
    }
  }

  // Preserve catalog order inside each dimension, even when the editor uses a
  // different horizontal axis. Every card carries an actual canonical document.
  let choices=[];
  // Registered crops make small finish differences legible without another render.
  // Show the entire cabinet when the two properties refer to different parts.
  function variantPhoto(doc,url) {
    const main=axis==='scene.lighting'&&second?second:axis;
    const id=axes[main].component,other=axes[second]?.component;
    const full=photograph(doc,url);
    if(doc.values['scene.view']!=='cabinet'||second==='scene.view'||(other&&other!==id&&other!=='scene'))return full;
    const regions={
      dial:[600,432,1.42],ornaments:[218,432,1.91],plaque:[600,103,2.95],
      'handles.left':[233.5,108,3.2],'handles.right':[966.5,108,3.2]
    };
    const shared=id==='materials.hardware';
    const side=shared&&['handles.left','handles.right'].find(side=>doc.values[main.replace(id,side)]===null);
    const region=regions[side||id];
    if(!region)return full;
    const [x,y,z]=region;
    const angle=doc.values['scene.yawDeg']*Math.PI/180;
    const tx=.5+((x-600)*Math.cos(angle)-14*Math.sin(angle))/1200;
    const ty=1-y/720;
    const offset=n=>Math.min(0,Math.max(1-z,.5-n*z))*100;
    return `<span class="crop" style="transform:translate(${offset(tx)}%,${offset(ty)}%) scale(${z})">${full}</span>`;
  }
  function renderVariants() {
    const blocked=disabled(axis);
    if(second&&(disabled(second)||second===axis))second='';
    const secondary=$('#second');
    secondary.disabled=blocked;
    secondary.innerHTML=option('','None',second)+components.map(c=>{
      const list=fields(c.id).filter(k=>k!==axis&&!disabled(k));
      return list.length?`<optgroup label="${c.label}">${list.map(k=>option(k,property(k),second)).join('')}</optgroup>`:'';
    }).join('');
    $('#axis-title').innerHTML=`${axes[axis].label} <em>variants</em>`;
    const area=$('#choices'),info=$('#variant-info');
    choices=[];
    if(blocked) {
      const key=blockedBy(axis)||axis;
      area.innerHTML=`<button class="outlined" data-action="lock" data-key="${key}">${icon('lock')}Unlock ${property(key)} to compare</button>`;
      info.innerHTML='';
      return;
    }
    const cols=C.samples(spec,axis),rows=second?C.samples(spec,second):[undefined];
    choices=C.sweep(spec,second?[axis,second]:[axis]);
    const grid=rows.map(row=>{
      const cards=cols.map(value=>{
        const i=choices.findIndex(d=>d.values[axis]===value&&(!second||d.values[second]===row));
        const doc=choices[i],url=available(doc);
        const current=spec.values[axis]===value&&(!second||spec.values[second]===row);
        const name=format(axis,value);
        const caption=second?`${name} · ${format(second,row)}`:name;
        return `<button class="variant" data-action="variant" data-index="${i}" aria-pressed="${current}"
            aria-label="${esc(caption)}" title="${esc(caption)}${url?'':' · Needs a render'}">
          <span class="thumb">${url?variantPhoto(doc,url):`<span class="absent">${icon('layers')}<span>Render needed</span></span>`}</span>
          <span class="variant-label">${esc(name)}${current?icon('check'):''}</span>
        </button>`;
      }).join('');
      return `${second?`<div class="group-label">${property(second)} <b>${esc(format(second,row))}</b></div>`:''}
        <div class="strip" style="--n:${cols.length}">${cards}</div>`;
    }).join('');
    area.innerHTML=grid;
    const missing=new Set(choices.filter(d=>!available(d)).map(S.rawIdentity)).size;
    info.innerHTML=`<p>${esc(axes[axis].description.replace('Use null to inherit from shared hardware.','Choose Shared to follow both handles.'))}</p>`
      +(missing?`<button data-action="${Rendering.ready?'render-variants':'service'}" class="text-button">${Rendering.ready?'Render '+count(missing,'preview'):'Render locally'} ${icon('arrow')}</button>`:'');
    fitLabels();
  }
  function draw() {
    $('[data-action="undo"]').disabled=!cursor;
    $('[data-action="redo"]').disabled=cursor===records.length-1;
    const active=document.activeElement;
    const root=['#tree','#inspector','#choices'].find(selector=>active?.closest(selector));
    const key=root&&active.dataset;
    const selector=root&&active.tagName+['key','slider','action','id','index'].map(k=>key[k]?`[data-${k}="${CSS.escape(key[k])}"]`:'').join('');
    renderTree();
    renderInspector();
    renderVariants();
    renderCanvas(true);
    if(root&&!active.isConnected)$(selector,$(root))?.focus({preventScroll:true});
  }

  // Sources and visual notes are read-only. Only validated named patches can alter a design.
  const sections={recipes:'Recipes',materials:'Materials',references:'Studies',model:'Model'};
  let shelf='recipes';
  function library(section='recipes') {
    shelf=section;
    const tabs=Object.entries(sections).map(([id,label])=>
      `<button data-action="section" data-id="${id}" aria-pressed="${shelf===id}">${label}</button>`).join('');
    const hints={
      recipes:'Choose a recipe to apply only the properties it lists. Thumbnails show the recipe on the original cabinet.',
      materials:'Browse the source maps, usage rights and comparison notes in the material catalog.',
      references:'Open a cuff render at full size or compare its recipe in the instrument editor. Your cabinet stays unchanged.',
      model:`${model} · ${C.keys.length} properties · ${count(facets.length,'facet')}`
    };
    show('Cabinet tools',`<div class="tabs">${tabs}</div>
      <div class="search">
        <label>${icon('find-icon')}<input type="search" id="search" aria-label="Search ${sections[shelf]}" placeholder="Search ${sections[shelf].toLowerCase()}"></label>
        ${shelf==='recipes'?`<button data-action="save" class="outlined">${icon('plus')}Save recipe</button>`:''}
      </div>
      <p class="hint">${hints[shelf]}</p>
      <div id="results" class="${shelf}"></div>`,'library');
    results();
    if(matchMedia('(pointer:fine)').matches)$('#search').focus();
  }
  function summary(r) {
    return Object.entries(r.changes).map(([k,v])=>`${property(k)} → ${format(k,v)}`).join('\n');
  }
  function results() {
    const words=$('#search').value.toLowerCase().trim().split(/\s+/);
    const match=(...v)=>words.every(w=>v.join(' ').toLowerCase().includes(w));
    const items=$('#results');
    let cards=[];
    if(shelf==='materials'){
      cards=window.catalog.filter(m=>match(m.id,m.title,m.note,m.kind,m.source,m.license,m.technique,m.review.status)).map(m=>
        `<article><a href="catalog/index.html#${esc(m.id)}" target="_blank" rel="noopener" title="${esc(m.note)}">
          <img loading="lazy" src="catalog/thumbs/${esc(m.id)}.webp" alt="">
          <strong>${esc(m.title)} ${icon('out')}</strong>
          <small>${esc(m.kind)} · ${esc(m.review.status)}</small></a>
          ${C.catalog.assetChanges?.[m.id]?`<button class="text-button" data-action="material" data-id="${esc(m.id)}">Apply material ${icon('arrow')}</button>`:'<small>Reference only</small>'}</article>`);
    } else if(shelf==='references'){
      const names=r=>r.facets.map(id=>facets.find(f=>f.id===id)?.title).join(' · ');
      cards=window.referenceShelf.filter(r=>match(r.id,r.title,r.caption,names(r))).map(r=>
        `<article><a href="patterns/${esc(r.file)}" target="_blank" rel="noopener">
          <img src="patterns/${esc(r.file)}" loading="lazy" alt="${esc(r.caption)}">
          <strong>${esc(r.title)} ${icon('out')}</strong>
          <small>${esc(names(r))}</small><p>${esc(r.caption)}</p></a>
          <a class="text-button" href="library/references.html?reference=${encodeURIComponent(r.id)}" target="_blank" rel="noopener">Compare recipe ${icon('out')}</a></article>`);
    } else if(shelf==='recipes') {
      cards=[...saved,...recipes].filter(r=>match(r.name,r.id,summary(r),Object.keys(r.changes))).map(r=>{
        const doc=C.create(r.changes),url=available(doc),local=saved.includes(r);
        const description=summary(r);
        return `<article>
          <button data-action="recipe" data-id="${esc(r.id)}" title="${esc('Apply '+r.name+'\n'+description)}">
            <span class="thumb">${url?photograph(doc,url):icon('save')}</span>
            <strong>${esc(r.name)}</strong>
            <small>${local?'Saved':'Built in'} · ${count(Object.keys(r.changes).length,'field')}</small>
          </button>
          <div class="row"><details><summary>Fields</summary><p>${esc(description)}</p></details>
            ${button('download-recipe','export','Save '+r.name+' as recipe JSON',`data-id="${esc(r.id)}"`)}
            ${local?button('remove','trash','Delete '+r.name,`data-id="${esc(r.id)}"`):''}
          </div></article>`;
      });
    } else {
      cards=facets.filter(f=>match(f.group,f.title,f.fixed,f.unsupported,...(f.paths||[]).map(k=>property(k)+' '+k))).map(f=>
        `<article>
          <small>${f.group}</small><h3>${f.title}</h3>
          ${f.paths?f.paths.map(k=>`<button class="text-button" data-action="jump" data-key="${k}" title="${esc(axes[k].description)}">${property(k)} ${icon('arrow')}</button>`).join(''):`<p>${esc(f.fixed||f.unsupported)}</p>`}
        </article>`);
    }
    items.innerHTML=cards.join('')||'<p>No matches. Try a different term.</p>';
    fitLabels();
  }
  function applyRecipe(id) {
    const r=[...saved,...recipes].find(r=>r.id===id);
    const next=C.patch(spec,r.changes);
    panel.close();
    if(commit(next,r.name)) {
      const first=Object.keys(r.changes)[0];
      select(axes[first].component,first);
      notify('Applied '+r.name+'.');
    } else notify('These properties already match '+r.name+'.');
  }
  function saveDialog() {
    show('Save recipe',`<form id="save-form">
      <label>Name <input required name="name" placeholder="Recipe name" autocomplete="off"></label>
      <label>Include <select name="scope">
        <option value="changes" ${C.keys.some(changed)?'':'disabled'}>Edited properties</option>
        <option value="selected">${component(selected).label} properties</option>
        <option value="all">All properties</option>
      </select></label>
      <div id="recipe-fields"></div>
      <p>These values will be saved in this browser. Locks remain part of the design.</p>
      <div class="actions"><button type="submit" class="accent">${icon('save')}Save recipe</button></div>
    </form>`);
    recipeFields();
    $('#save-form [name=name]').focus();
  }
  function recipeFields() {
    const scope=$('#save-form [name=scope]').value;
    const keys=scope==='changes'?C.keys.filter(changed):scope==='selected'?fields(selected):C.keys;
    $('#recipe-fields').innerHTML=keys.map(k=>`<label class="row"><input checked type="checkbox" name="key" value="${k}">${property(k)}<span>${esc(format(k,spec.values[k]))}</span></label>`).join('');
  }
  async function saveRecipe(form) {
    const data=new FormData(form);
    const changes=Object.fromEntries(data.getAll('key').map(k=>[k,spec.values[k]]));
    const r=C.recipe(data.get('name'),changes);
    await writeSaved(r);
    if(form.isConnected)panel.close();
    notify('Saved '+r.name+'.');
  }

  function historyPanel() {
    const list=records.map((r,i)=>`<button data-action="checkout" data-index="${i}" aria-pressed="${cursor===i}">
      <span>${String(i+1).padStart(2,'0')}</span>${esc(r.title)}${i===cursor?icon('check'):''}</button>`);
    show('Edit history',`<p>Jump to a version from this session. A new edit replaces later versions.</p>
      <div class="timeline">${list.reverse().join('')}</div>`);
  }
  function diffPanel() {
    const changes=C.diff(pinned,spec);
    const rows=list=>list.map(x=>`<div class="change-line">
      <strong>${property(x.path)}</strong><span>${esc(format(x.path,x.before))}</span>${icon('arrow')}<span>${esc(format(x.path,x.after))}</span>
    </div>`).join('');
    const inherited=changes.effective.filter(x=>!changes.values.some(y=>y.path===x.path));
    show('Pinned comparison',`<p>Changes from the pinned cabinet to the current design.</p>
      ${rows(changes.values)}
      ${inherited.length?'<h3>Inherited changes</h3>'+rows(inherited):''}
      ${changes.locks.map(x=>`<div class="change-line">${property(x.path)} ${x.locked?'Locked':'Unlocked'}</div>`).join('')}
      <div class="actions"><button class="outlined" data-action="restore">Restore pinned</button></div>`);
  }

  function openStudio() {
    return '<button class="outlined" data-action="service">Enable local rendering</button>';
  }
  function service() {
    panel.close();
    Rendering.show(()=>S.launchURL(spec));
  }
  function downloadJSON(data=spec,name='design.json') {
    const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)+'\n'],{type:'application/json'}));
    const a=document.createElement('a');
    a.href=url;
    a.download=name;
    content.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),2000);
  }
  async function copy(value) {
    try {await navigator.clipboard.writeText(value);notify('Copied.')}
    catch {
      const field=document.createElement('textarea');
      field.value=value;
      content.append(field);
      field.select();
      if(document.execCommand('copy')){field.remove();notify('Copied.')}
      else notify('Select the text and copy it manually.');
    }
  }
  function specPanel(importing=false) {
    show(importing?'Import design':'Design JSON',`
      ${importing?`<label class="file-label">Open design.json, recipe.json or a Nocturne ZIP <input type="file" id="file" accept=".json,.zip"></label>`:''}
      <p>${model} · Applying a complete document replaces the current values and locks. A recipe changes only the listed properties and respects locks.</p>
      <textarea aria-label="Design JSON" spellcheck="false" id="json" rows="14" placeholder="Paste a design or recipe JSON">${importing?'':esc(JSON.stringify(spec,null,2))}</textarea>
      <div class="actions">
        <button class="text-button" data-action="copy-json">${icon('copy')}Copy</button>
        <button class="outlined" data-action="download">${icon('export')}Save current</button>
        <button class="accent" data-action="apply">Apply JSON</button>
      </div>`,'code');
  }
  function imported(doc) {
    commit(C.canonical(doc),'Imported design');
    panel.close();
    notify('Design loaded.');
  }
  function exportPanel() {
    const view=spec.values['scene.view'];
    const views=axes['scene.view'].options.map(v=>`<label><input type="checkbox" name="view" value="${v.value}" ${v.value===view?'checked':locked('scene.view')?'disabled':''}>${v.label}</label>`).join('');
    show('Export design',`<p>Save the complete cabinet, including inherited values and locks. A link opens in the same studio installation.</p>
      <div class="actions">
        <button data-action="copy-link" class="outlined">${icon('link')}Copy link</button>
        <button data-action="spec" class="outlined">${icon('code')}JSON</button>
        <button data-action="download" class="accent">${icon('export')}Save JSON</button>
      </div>
      <h3>Render package</h3>
      ${S.online?`<form id="export-form">
        <div class="pair">
          <label>Quality<select name="quality"><option value="final">Final</option><option value="preview">Preview</option></select></label>
          <label>Image width<select name="width">${[720,900,1120,1600,2320].map(w=>option(w,w+' px',2320)).join('')}</select></label>
        </div>
        <fieldset><legend>Views${locked('scene.view')?' · Locked to current view':''}</legend>${views}</fieldset>
        <div class="actions"><button type="submit" class="accent">${icon('export')}Export ZIP</button></div>
      </form>`:openStudio()}`);
  }
  function expand() {
    large.append($('#theatre'));
    large.showModal();
    fitLabels();
  }
  large.addEventListener('close',()=>$('#canvas .comparisons').before($('#theatre')));
  panel.addEventListener('click',event=>{if(event.target===panel)panel.close()});
  large.addEventListener('click',event=>{if(event.target===large)large.close()});

  document.addEventListener('click',async event=>{
    const target=event.target.closest('[data-action]');
    if(!target||target.disabled)return;
    const {action,id,key,index}=target.dataset;
    try {
      switch(action){
        case 'close':panel.close();break;
        case 'shrink':large.close();break;
        case 'expand':expand();break;
        case 'select':
          select(id);
          if(large.open)large.close();
          break;
        case 'fold':
          if(folded.has(id))folded.delete(id);else folded.add(id);
          renderTree();
          break;
        case 'axis':chooseAxis(key);break;
        case 'focus':edit('scene.view',id);break;
        case 'surfaces':surfaces();break;
        case 'jump':{
          select(axes[key].component,key);
          panel.close();
          const row=$('#inspector .field.active');
          const input=$('select:enabled,input:enabled',row)||$('[data-action="axis"]',row);
          input.focus({preventScroll:true});
          row.scrollIntoView({block:'nearest'});
          break;
        }
        case 'lock':toggleLock(key);break;
        case 'inherit':edit(key,spec.values[key]===null?resolved.values[key]:null);break;
        case 'reset':reset();break;
        case 'undo':checkout(cursor-1);break;
        case 'redo':checkout(cursor+1);break;
        case 'history':historyPanel();break;
        case 'checkout':checkout(+index);panel.close();break;
        case 'variant':{
          const next=choices[+index];
          const title=[axis,second].filter(Boolean).map(k=>property(k)+' → '+format(k,next.values[k])).join(' / ');
          commit(next,title);
          break;
        }
        case 'pin':
          pinned=pinned?null:spec;
          showDifference();
          fitLabels();
          break;
        case 'diff':diffPanel();break;
        case 'restore':
          commit(pinned,'Restored pinned cabinet');
          panel.close();
          break;
        case 'service':service();break;
        case 'render-pin':start('pinned');break;
        case 'render-variants':start('variants');break;
        case 'render':
          panel.close();
          if(!Rendering.ready)service();
          else if(!available(spec,quality)){
            $('#toast').hidden=true;
            start(quality.quality==='final'?'final':'preview');
          }
          else if(quality.quality==='final')exportPanel();
          else start('final');
          break;
        case 'cancel':cancel();renderCanvas();renderVariants();notify('Render canceled.');break;
        case 'library':library('materials');break;
        case 'model':case 'references':case 'recipes':library(action);break;
        case 'section':library(id);break;
        case 'material':{
          const changes=C.catalog.assetChanges[id],first=Object.keys(changes)[0];
          const next=C.patch(spec,changes);
          const title=window.catalog.find(m=>m.id===id).title;
          panel.close();
          commit(next,title);
          select(axes[first].component,first);
          notify('Applied '+title+'.');
          break;
        }
        case 'recipe':applyRecipe(id);break;
        case 'download-recipe':downloadJSON([...saved,...recipes].find(r=>r.id===id),'recipe.json');break;
        case 'save':saveDialog();break;
        case 'remove':{
          const recipe=saved.find(r=>r.id===id);
          if(recipe&&confirm('Delete this saved recipe from this browser?'))await writeSaved(recipe,true);
          break;
        }
        case 'spec':specPanel();break;
        case 'apply':imported(S.readDesign(C.parse($('#json').value),spec));break;
        case 'copy-json':copy($('#json').value);break;
        case 'copy-link':copy(link());break;
        case 'download':downloadJSON();break;
        case 'import':specPanel(true);break;
        case 'export':exportPanel();break;
      }
    } catch(e){report(e)}
  });
  document.addEventListener('focusin',event=>{
    const row=event.target.closest('.field');
    if(row&&!event.target.matches('button'))chooseAxis(row.dataset.field);
  });
  document.addEventListener('input',event=>{
    const el=event.target;
    if(el.id==='search')results();
    if(el.dataset.slider)$(`input[data-key="${el.dataset.slider}"]`).value=el.value;
    if(el.type==='number'&&el.validity.valid&&el.value!=='')$(`[data-slider="${el.dataset.key}"]`).value=el.value;
    if(el.id==='split')$('#comparison').style.setProperty('--split',el.value+'%');
  });
  document.addEventListener('change',async event=>{
    const el=event.target,key=el.dataset.key||el.dataset.slider;
    try {
      if(key){
        let value=el.value;
        if(el.type==='number'||el.type==='range')value=el.valueAsNumber;
        else if(axes[key].inherits&&!value)value=null;
        edit(key,value);
      } else if(el.id==='components')select(el.value);
      else if(el.id==='second'){second=el.value;renderVariants()}
      else if(el.id==='file'&&el.files.length)imported(await S.importFile(el.files[0],spec));
      else if(el.name==='scope')recipeFields();
      else if(el.name==='quality')$('#export-form [name=width]').value=el.value==='final'?'2320':'900';
    } catch(e){if(el.type==='file')el.value='';report(e)}
  });
  document.addEventListener('submit',event=>{
    event.preventDefault();
    try {
      if(event.target.id==='save-form')saveRecipe(event.target).catch(report);
      if(event.target.id==='export-form'){
        const data=new FormData(event.target);
        const options={quality:data.get('quality'),width:Number(data.get('width')),views:data.getAll('view')};
        S.settings(options);
        panel.close();
        start('package',options);
      }
    } catch(e){report(e)}
  });
  document.addEventListener('keydown',event=>{
    if(event.target.matches('input,textarea,select')){
      if(event.key==='Enter'&&event.target.closest('.field'))event.target.blur();
      if(!event.target.matches('input[data-slider]'))return;
    }
    if(panel.open)return;
    const key=event.key.toLowerCase();
    if((event.ctrlKey||event.metaKey)&&(key==='z'||key==='y')){
      event.preventDefault();
      checkout(cursor+(event.shiftKey||key==='y'?1:-1));
    }
  });
  addEventListener('rendererchange',()=>{if(!activeJob){renderCanvas(Rendering.ready);renderVariants()}});
  refreshSaved();
  draw();
  if(params.get('field')===axis)$('.field.active')?.scrollIntoView({block:'center'});
  if(new URLSearchParams(location.search).get('panel')==='surfaces')surfaces();
  document.fonts.ready.then(fitLabels);

})();
