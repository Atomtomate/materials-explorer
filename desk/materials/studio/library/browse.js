/* This view browses the same records as catalog({library: ...}). The return
 * document belongs to the originating editor and is never the base of a new design. */
(() => {
  'use strict';
  const L = DesignLibrary;
  const $ = id => document.getElementById(id);
  const esc = value => String(value).replace(/[&<>"']/g, c =>
    ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'})[c]);
  const icon = id => `<svg aria-hidden="true"><use href="#${id}"/></svg>`;
  const plural = {component:'Components', assembly:'Assemblies', material:'Materials', environment:'Environments', preset:'Presets'};
  const byModel = new Map([[Cabinet.catalog.model, Cabinet], [Instrument.catalog.model, Instrument], [Station.catalog.model, Station]]);
  const runtime = new Map([[Cabinet, Studio], [Instrument, InstrumentStudio], [Station, StationStudio]]);
  const assemblies = L.items.filter(i => i.kind==='assembly');
  const label = (n, text) => n+' '+text+(n===1?'':'s');
  const opt = (key, name, selected) => `<option value="${esc(key)}"${key===selected?' selected':''}>${esc(name)}</option>`;
  const devices = matchMedia('(max-width: 800px)');
  const items = ids => ids.map(id=>L.get(id));
  const hostFor = (item, preferred) => item.selectableHosts.includes(preferred) ? preferred : item.defaultHost;
  const available = (item, host) => items(item.presets).filter(p=>p.hosts.includes(host));
  const query = $('query'), where = $('where'), record = $('record'), matches = $('matches');
  const defaultId = 'nocturne.lamp@1';
  const has = (obj, key) => Object.hasOwn(obj, key);
  let current, host, preset='', kind='', origin, originFocus='', opened=false, toastTimer;
  let results = [];
  where.insertAdjacentHTML('beforeend',Object.entries(L.hostNames).map(([id,name])=>opt(id,name)).join(''));

  function note(message) {
    $('message').textContent=message;
    $('message').hidden=false;
    clearTimeout(toastTimer);
    toastTimer=setTimeout(()=>$('message').hidden=true,4200);
  }
  // Fragment navigation works for file URLs as well as the local Studio server.
  // Public item links intentionally exclude the user's private return document.
  function fragment(includeOrigin=true) {
    const p=new URLSearchParams();
    if ((opened || !includeOrigin) && current) {
      p.set('item',current.id);
      // An omitted host resolves against the assembly filter on restore.
      if (host!==hostFor(current,where.value)) p.set('host',host);
      if (preset) p.set('preset',preset);
    }
    if (kind) p.set('kind',kind);
    if (query.value.trim()) p.set('q',query.value);
    if (where.value) p.set('assembly',where.value);
    if (includeOrigin && origin) {
      p.set('returnSpec',JSON.stringify(origin));
      if (originFocus) p.set('focus',originFocus);
    }
    return '#'+p;
  }
  function address(push=false) {
    const hash=fragment();
    if (hash!==location.hash) history[push?'pushState':'replaceState'](null,'',hash);
  }
  function restoreOrigin(raw, focus) {
    origin=null;
    originFocus='';
    const library=document.querySelector('#mx-primary [data-mx-to="library"]');
    library.href='browse.html';
    $('cabinet').href='../index.html';
    $('instrument').href='index.html';
    $('resume').hidden=true;
    $('resume').removeAttribute('href');
    if (raw===null) return;
    try {
      const value=Instrument.parse(raw);
      const engine=value?.model===NocturnePlacement.model?NocturnePlacement:byModel.get(value?.model);
      origin=engine.canonical(value);
      originFocus=focus || '';
      const state=new URLSearchParams({returnSpec:JSON.stringify(origin),focus:originFocus});
      library.href='browse.html#'+state;
      const params=new URLSearchParams({[engine===Cabinet?'part':'tool']:originFocus});
      const direct=engine===NocturnePlacement?engine.link(origin):L.link(origin);
      $('resume').href=$(engine===Cabinet?'cabinet':'instrument').href=originFocus?direct.replace('#','?'+params+'#'):direct;
      $('resume').hidden=false;
    } catch {
      return 'The return design was invalid. Open its original file in the editor.';
    }
  }

  // The viewing camera used for a detail thumbnail never changes the editable
  // document. Use only a plate matching the exact values, or a labelled swatch.
  const partViews = {'handles.left':'left','handles.right':'right',plaque:'plaque',dial:'dial',ornaments:'ornament'};
  const mediaCache = new Map();
  function media(item, doc, hero=false) {
    const swatch=item.swatch && /^#[\da-f]{6}$/i.test(item.swatch) ? item.swatch : '';
    if (item.thumbnail && (!hero || !doc)) {
      return `<span class="art sample ${esc(item.thumbnailPosition || '')}"><img alt="" loading="lazy" src="${esc(item.thumbnail)}"></span>`;
    }
    if (!doc) {
      return `<span class="art chip${swatch?'':' clear'}"${swatch?' style="--colour:'+swatch+'"':''}><span>${esc(item.region||item.name)}</span></span>`;
    }
    const engine=byModel.get(doc.model), studio=runtime.get(engine);
    const view=item.id==='nocturne.lamp@1'?'lamp':item.id==='nocturne.gauge@1'?'gauge':
      item.kind==='component'?partViews[item.component]:null;
    let photo=doc;
    if (view && !hero) {
      const close=engine.patch(doc,{'scene.view':view});
      if (studio.preview(close)) photo=close;
    }
    const src=studio.preview(photo);
    if (!src) return `<span class="art unavailable">Render this combination in Studio</span>`;
    const cabinet=engine===Cabinet;
    const caption=cabinet?studio.labels(photo).map(t=>`<text x="${1200*t.x}" y="${720*t.y}" font-size="${1200*t.size}" fill="${t.color}" text-anchor="middle" dominant-baseline="central">${esc(t.text)}</text>`).join(''):'';
    const target=hero?'':item.component==='frame'?' wood':item.component==='backing'?' hide':item.role==='settings'?' fittings':'';
    return `<span class="art${cabinet?' vintage':''}${target}">
      <img alt="" ${hero?'':'loading="lazy"'} src="${cabinet?'../':''}${esc(src)}">
      ${caption?`<svg viewBox="0 0 1200 720" aria-hidden="true">${caption}</svg>`:''}</span>`;
  }
  function thumbnail(item) {
    const key=item.id+'/'+where.value;
    if (!mediaCache.has(key)) {
      const target=hostFor(item, where.value);
      const spec=item.editable ? L.design(item.id,{host:target}) : null;
      mediaCache.set(key,media(item,spec));
    }
    return mediaCache.get(key);
  }

  function subtitle(i) {
    if (i.kind==='component') return label(i.controls.length,'control')+' · '+(i.hosts.length===1 ? L.hostNames[i.hosts[0]] : i.hosts.length+' assemblies');
    if (i.kind==='assembly') return label(i.controls.length,'control');
    if (i.kind==='preset') return label(i.controls.length,'field')+' · '+(i.hosts.length===1 ? L.hostNames[i.hosts[0]] : i.hosts.length+' assemblies');
    if (!i.editable || (where.value && !i.selectableHosts.includes(where.value))) return 'Fixed · '+(i.region || 'In use');
    return i.region || (i.hosts.length===1 ? L.hostNames[i.hosts[0]] : i.hosts.length+' assemblies');
  }
  function tile(i) {
    return `<button type="button" class="tile" data-id="${esc(i.id)}" aria-pressed="${i===current}" aria-controls="record">
      ${thumbnail(i)}<strong>${esc(i.name)}</strong><small>${esc(subtitle(i))}</small>
      <span class="selected">${icon('check')}</span></button>`;
  }
  function group(title, rows, more='', limit=Infinity, cls='') {
    if (!rows.length) return '';
    const see=rows.length>limit?`<button class="quiet" data-filter="${more}">See all ${rows.length}${icon('open')}</button>`:'';
    return `<section class="group ${cls}"><div><h2>${title}</h2>${see}</div>
      <div class="tiles">${rows.slice(0,limit).map(tile).join('')}</div></section>`;
  }
  function list() {
    const filters={};
    if (where.value) filters.host=where.value;
    if (query.value.trim()) filters.q=query.value;
    const all=L.search(filters);
    const subset=k=>all.filter(i=>!k || i.kind===k);
    results=subset(kind);
    const count=k=>k?subset(k).length:all.length;
    const active=document.activeElement?.dataset?.filter;
    $('kinds').innerHTML=Object.entries({'':'All',...plural}).map(([k,title])=>
      `<button data-filter="${k}" aria-pressed="${k===kind}">${title}<span>${count(k)}</span></button>`).join('');
    if (active!==undefined) $('kinds').querySelector('[data-filter="'+active+'"]')?.focus({preventScroll:true});
    const rows=k=>results.filter(i=>i.kind===k);
    const limit=kind || filters.q || where.value?Infinity:6;
    const choose=i=>!where.value?i.editable:i.selectableHosts.includes(where.value);
    const parts=rows('component').filter(i=>i.scope==='reusable');
    const material=rows('material');
    const overview=group('Reusable components',parts,'',Infinity,'featured')+
      group('Assemblies',rows('assembly'))+
      group('Original cabinet parts &amp; settings',rows('component').filter(i=>i.scope==='model-bound'))+
      (limit===Infinity ?
        group('Selectable materials',material.filter(choose))+group('Built-in materials',material.filter(i=>!choose(i))) :
        group('Materials',material,'material',limit))+
      group('Environments',rows('environment'))+
      group('Presets',rows('preset'),'preset',limit);
    $('list').innerHTML=overview || `<div class="empty"><h2>No matches</h2><p>Try a part name, a control like “wear” or an item ID.</p>
      <button class="outline" data-clear>Clear filters</button></div>`;
    $('announcements').textContent=label(results.length,'result');
  }

  function editLink(item, doc, fields, control) {
    const link=L.link(doc), patch=item.changesByHost?.[host] ?? item.changes;
    const keys=control?[control.path]:patch?Object.keys(patch):fields.map(c=>c.path);
    const params=new URLSearchParams();
    if (control) params.set('field',control.path);
    if (doc.model===Cabinet.catalog.model) {
      const part=control?.component || item.component || fields.find(c=>keys.includes(c.path))?.component;
      if (part) params.set('part',part);
    } else {
      const any=prefix=>keys.some(k=>k.startsWith(prefix));
      let tool='finish';
      if (control || item.kind!=='assembly') {
        if (any('lamp.')) tool='signal';
        else if ((!control && item.id==='nocturne.gauge@1') || any('gauge.reading') || any('gauge.label')) tool='dial';
        else if (item.kind==='environment' || any('light.') || any('environment.') || any('medium.')) tool='light';
        else if (any('gauge.construction') || any('gauge.ornament') || any('presentation.')) tool='build';
        else if (any('scene.view') || any('scene.yawDeg') || any('scene.tiltDeg')) tool='camera';
      }
      params.set('tool',tool);
    }
    return params.size?link.replace('#','?'+params+'#'):link;
  }
  function setting(field,value) {
    if (value==null) return 'Inherit';
    const choice=field.options?.find(o=>o.value===value);
    return choice?.label ?? (value===''?'Blank':String(value)+(field.unit||''));
  }
  function choices(c) {
    if (c.options) return c.options.map(o=>o.label).join(' · ');
    if (c.maxLength) return 'Up to '+c.maxLength+' characters';
    return c.min!=null?c.min+' – '+c.max+(c.unit||'')+(c.step?' in steps of '+c.step:''):c.type;
  }
  function controls(fields, scene, changed) {
    if (!fields.length) return '';
    const counts=new Map();
    for (const c of fields) counts.set(c.label,1+(counts.get(c.label)||0));
    return `<section class="properties"><h3>${current.kind==='preset'?'Preset fields':'Controls'} <small>${fields.length}</small></h3>${
      fields.map(c=>{
        const key=c.path, value=scene?.values[key] ?? c.effectiveDefault;
        const shared=scene?.spec.values[key]===null;
        const title=counts.get(c.label)>1?key:c.label;
        const base=c.hostDefaults?.[host] || c;
        const inherit=shared && c.inherits;
        return `<details data-control="${esc(key)}" class="property${changed.has(key)?' changed':''}">
          <summary>${icon('down')}${esc(title)}
            <span>${inherit?'<em>Inherited</em>':''}${esc(setting(c,value))}</span></summary>
          <div class="explain"><code>${esc(key)}</code>
            <p>${esc(c.description)}</p><p>${esc(choices(c))}</p>
            <p>Default · ${esc(setting(c,base.effectiveDefault))}${base.default==null?' (inherited)':''}</p>
            ${c.inherits?`<p>Inherits from <code>${esc(c.inherits)}</code></p>`:''}
            ${scene?`<a class="quiet" href="${esc(editLink(current,scene.spec,fields,c))}">Edit this control ${icon('open')}</a>`:''}
          </div></details>`;
      }).join('')
    }</section>`;
  }
  function related(title, targets, collapsed=false) {
    if (!targets.length) return '';
    const links=targets.map(x=>`<button data-related="${esc(x.id)}">${esc(x.name)}${icon('open')}</button>`).join('');
    return collapsed?`<details><summary>${icon('down')}${title}<span>${targets.length}</span></summary><div class="relations">${links}</div></details>`:
      `<div class="related"><h3>${title}</h3><div class="relations">${links}</div></div>`;
  }
  function documentation(item, design) {
    const request={library:{id:item.id,...(design?{design}:{})}};
    const sources=item.provenance || [];
    const links=item.links.filter(l=>!sources.some(s=>s.href===l.href));
    const refs=sources.map(s=>`<li><a href="${esc(s.href)}">${esc(s.title)}</a> · ${esc(s.source || s.id)} · ${esc(s.license)} · ${esc(s.review)}
      <p>${esc(s.use)}</p></li>`).join('');
    const span=item.boundsMm;
    const size=span?span.max.map((v,i)=>Number((v-span.min[i]).toFixed(4))).join(' × ')+' mm':'';
    return `<details><summary>${icon('down')}Definition &amp; sources</summary>
      <code>${esc(item.id)}</code>
      ${size?`<p>Bounds · ${esc(size)}</p>`:''}
      ${item.attachments?.length?`<p>Mounts · ${esc(item.attachments.map(x=>x.id).join(', '))}</p>`:''}
      ${item.placements?.length?`<p>Sockets · ${esc(item.placements.map(x=>x.socket).join(', '))}</p>`:''}
      <p>Models · ${esc(item.models.join(', '))}</p>
      <div class="documents">${links.map(l=>`<a href="${esc(l.href)}">${esc(l.label)} ↗</a>`).join('')}</div>
      ${refs?`<ul>${refs}</ul>`:''}</details>
      <details><summary>${icon('down')}Agent request</summary>
      <p>Send this JSON to <code>catalog</code> to ${design?'create this design':'inspect this material'}.</p>
      <pre id="payload">${esc(JSON.stringify(request,null,2))}</pre>
      <div class="documents"><button class="outline" data-copy="payload">${icon('copy')}Copy JSON</button>
      <a href="AGENTS-API.md">Agent guide ↗</a></div></details>`;
  }

  function detail() {
    record.hidden=!current;
    document.body.classList.toggle('viewing',opened && !!current);
    document.title=(opened && current?current.name+' · ':'')+'Design library · Materials Explorer';
    for (const b of $('list').querySelectorAll('[data-id]')) b.setAttribute('aria-pressed',String(b.dataset.id===current?.id));
    if (!current) { $('detail').replaceChildren(); return; }
    const i=current, cabinetOnly=i.scope==='model-bound';
    const fixed=!i.editable || (where.value && i.hosts.includes(where.value) && !i.selectableHosts.includes(where.value));
    const design=fixed?null:{host,...(preset?{preset}:{})};
    const doc=design?L.design(i.id,design):null;
    const scene=doc && byModel.get(doc.model).resolve(doc);
    const variants=design?available(i,host):[];
    const fields=i.controls.filter(c=>c.hosts.includes(host)).map(c=>
      c.hostOptions?.[host]?{...c,options:c.hostOptions[host]}:c);
    const changed=new Set(Object.keys(preset?L.get(preset).changes:i.changesByHost?.[host] || i.changes || {}));
    const deps=items(i.uses), owners=items(i.usedBy);
    const kindLabel=cabinetOnly?'Original cabinet · '+(i.role==='settings'?'Settings':'Part'):
      i.kind==='component'?'Reusable component':fixed?'Built-in material':i.kind[0].toUpperCase()+i.kind.slice(1);
    const name=`<h2 id="item-title" tabindex="-1">${esc(i.name)}</h2>`;
    const targets=i.targets?items(i.targets):[];
    const mount=assemblies.find(a=>a.hosts.includes(host));
    const useIn=i.kind==='assembly'||!design?'':i.selectableHosts.length>1?
      `<label class="picker"><span>Assembly</span><select id="host">${i.selectableHosts.map(h=>opt(h,L.hostNames[h],host)).join('')}</select>${icon('down')}</label>`:
      `<div class="mount"><span>Assembly</span><button data-related="${esc(mount.id)}">${esc(mount.name)}${icon('open')}</button></div>`;
    const choose=variants.length?`<label class="picker"><span>Preset</span><select id="preset">
      ${opt('','Default',preset)}${variants.map(p=>opt(p.id,p.name,preset)).join('')}</select>${icon('down')}</label>`:'';
    const actions=doc?`<div class="actions">
      <a id="edit" class="primary" href="${esc(editLink(i,doc,fields))}">${origin?'Open new design':'Open in editor'} ${icon('open')}</a>
      <a class="outline" id="download" href="data:application/json;charset=utf-8,${encodeURIComponent(JSON.stringify(doc,null,2)+'\n')}" download="${esc(preset||i.id)}.json" title="Download the editable design">${icon('save')}JSON</a>
      </div>`:`<p class="locked">This material is fixed in ${where.value?esc(L.hostNames[where.value]):'the designs below'}.${i.editable?' Clear the assembly filter to see where you can select it.':''}</p>`;
    const more=deps.filter(x=>x.kind!=='component');
    const included=deps.filter(x=>x.kind==='component');
    const destinations=i.kind==='preset'?targets.filter(x=>x.kind==='component'):owners.filter(x=>x.kind!=='preset');
    $('detail').innerHTML=`<div class="record-head"><div><p class="type">${esc(kindLabel)}</p>${name}</div>
      <button class="icon" data-copy="link" aria-label="Copy item link" title="Copy item link without your return design">${icon('link')}</button></div>
      <div class="photo">${media(i,doc,true)}</div>
      <p class="intro">${esc(i.description)}</p>
      <div class="options">${useIn}${choose}</div>${actions}
      ${related('Components',included)}
      ${i.kind==='component' && i.hosts.length===1?'':related(i.kind==='preset'?'Affects':'Used in',destinations,destinations.length>4)}
      ${controls(fields,scene,changed)}
      ${related('Materials',more.filter(x=>x.kind==='material'),true)}
      ${related('Environments',more.filter(x=>x.kind==='environment'),true)}
      ${related('Used by presets',owners.filter(x=>x.kind==='preset'),true)}
      ${documentation(i,design)}`;
  }

  function chooseItem(item, requestedHost='', requestedPreset='') {
    current=item;
    host=item?hostFor(item,requestedHost || where.value):'';
    preset='';
    if (item && requestedPreset && available(item,host).some(p=>p.id===requestedPreset)) preset=requestedPreset;
    detail();
    record.scrollTop=0;
  }
  function browse() {
    opened=false;
    list();
    const firstId=$('list').querySelector('[data-id]')?.dataset.id;
    const first=results.find(i=>i.id===(query.value.trim() || defaultId)) ||
      results.find(i=>i.id===firstId);
    chooseItem(first);
    matches.scrollTop=0;
    address();
  }
  function restore() {
    const p=new URLSearchParams(location.hash.slice(1));
    $('message').hidden=true;
    const returnWarning=restoreOrigin(p.get('returnSpec'),p.get('focus'));
    query.value=(p.get('q')||'').slice(0,160);
    where.value=has(L.hostNames,p.get('assembly'))?p.get('assembly'):'';
    const id=p.get('item');
    kind=L.kinds.includes(p.get('kind'))?p.get('kind'):'';
    // Reveal entries that only appear in the expanded sections of the overview.
    const item=L.items.find(i=>i.id===id);
    if (!kind && !query.value && !where.value && ['material','preset'].includes(item?.kind)) kind=item.kind;
    list();
    const selected=results.find(x=>x.id===id);
    const itemWarning=id && !selected && 'That item is unavailable with these filters.';
    if (returnWarning || itemWarning) note([returnWarning,itemWarning].filter(Boolean).join(' '));
    if (!selected) {
      browse();
      return;
    }
    opened=true;
    chooseItem(selected,p.get('host'),p.get('preset'));
    const target=[...$('list').querySelectorAll('[data-id]')].find(b=>b.dataset.id===id);
    if (!devices.matches) target?.scrollIntoView({block:'nearest'});
  }
  async function copy(what) {
    const value=what==='link'?location.href.split('#')[0]+fragment(false):$('payload').textContent;
    try {
      await navigator.clipboard.writeText(value);
      note(what==='link'?'Link copied without your return design.':'Agent request copied.');
    } catch {
      const field=document.createElement('textarea');
      field.value=value;
      field.readOnly=true;
      field.setAttribute('aria-label','Copy this text');
      $('detail').prepend(field);
      field.focus();
      field.select();
      field.addEventListener('blur',()=>field.remove(),{once:true});
      note('Press Ctrl+C or ⌘C to copy the selection.');
    }
  }
  function showItem(item, related, keyboard) {
    let choice=where.value;
    if (related) {
      choice=host;
      where.value=query.value=kind='';
      if (item.kind==='preset' || item.kind==='material') kind=item.kind;
      list();
    }
    opened=true;
    chooseItem(item,choice);
    address(true);
    if (devices.matches || related || keyboard) {
      $('item-title').focus({preventScroll:true});
      if (devices.matches) window.scrollTo(0,0);
      else $('list').querySelector('[aria-pressed=true]')?.scrollIntoView({block:'nearest'});
    }
  }
  query.addEventListener('input',browse);
  where.addEventListener('change',browse);
  $('back-to-list').addEventListener('click',()=>{
    opened=false;
    detail();
    address();
    const tile=$('list').querySelector('[aria-pressed=true]');
    (tile || query).focus({preventScroll:true});
    tile?.scrollIntoView({block:'center'});
  });
  document.addEventListener('click',event=>{
    const button=event.target.closest('button');
    if (!button) return;
    const d=button.dataset;
    if (has(d,'filter')) {
      const seeAll=button.closest('#list');
      kind=d.filter;
      browse();
      if (seeAll) {
        $('kinds').querySelector('[aria-pressed=true]').focus({preventScroll:true});
        $('finder').scrollIntoView({block:'nearest'});
      }
    } else if (has(d,'clear')) {
      kind=where.value=query.value='';
      browse();
      query.focus();
    } else if (d.id || d.related) showItem(L.get(d.id||d.related),!!d.related,event.detail===0);
    else if (d.copy) copy(d.copy);
  });
  record.addEventListener('change',event=>{
    const {id,value}=event.target;
    if (id==='host') {
      host=value;
      if (!available(current,host).some(p=>p.id===preset)) preset='';
    } else if (id==='preset') preset=value;
    else return;
    opened=true;
    detail();
    address();
    $(id)?.focus({preventScroll:true});
  });
  window.addEventListener('popstate',restore);
  restore();
})();
