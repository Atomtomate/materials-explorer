/* Nocturne instrument explorer. The scene engine owns all design values.
 * UI-only state (comparison, render settings, active tool) stays out of the model. */
(() => {
  'use strict';
  const {engine:I, studio:S} = Explorer;
  const {axes, component, environments} = I.catalog;
  const byId = id => document.getElementById(id);
  const esc = value => String(value).replace(/[&<>"']/g, c =>
    ({'&':'&amp;', '<':'&lt;', '>':'&gt;', '"':'&quot;', "'":'&#39;'})[c]);
  const icon = name => `<svg aria-hidden="true"><use href="#${name}"/></svg>`;
  const label = (key, value) => axes[key].options?.find(o => o.value === value)?.label ??
    (value === null ? 'Inherit' : value === '' ? 'Empty' : String(value) + (axes[key].unit || ''));
  const selected = yes => `aria-pressed="${Boolean(yes)}"`;
  const disabled = yes => yes ? 'disabled' : '';
  const position = (k,v) => 100 * (v-axes[k].min)/(axes[k].max-axes[k].min);
  const inputId = key => 'edit-' + key;
  const pick = (key, value) => value === 'null' ? null :
    axes[key].type === 'string' ? value : Number(value);
  const groups = {
    finish: {name:'Finish', title:'Finishes', icon:'finish', keys:I.keys.filter(k=>k.startsWith('materials.')||k.startsWith('gauge.')&&axes[k].inherits?.startsWith('materials.'))},
    light: {name:'Light', title:'Light & air', icon:'light', keys:I.keys.filter(k=>axes[k].inherits==='environment.id')},
    build: {name:'Detail', title:'Construction', icon:'layers', keys:['gauge.construction','gauge.ornament','presentation.style']},
    dial: {name:'Dial', title:'Mechanism', icon:'dial', keys:['gauge.reading','gauge.label']},
    signal: {name:'Signal', title:'Signal lamp', icon:'signal-icon', keys:I.keys.filter(k=>k.startsWith('lamp.'))},
    camera: {name:'Camera', title:'Camera', icon:'camera', keys:['scene.view','scene.yawDeg','scene.tiltDeg']}
  };
  const defaults = {quality:'preview',width:900};
  const params = new URLSearchParams(location.search);
  const study = Explorer.study(params.get('study'));
  const initial = () => study?.after || (params.get('host')==='station'?I.create({'scene.host':'station'}):I.create());
  const requestedTool = params.get('tool');
  let spec = initial(), resolved = I.resolve(spec),
    tool = study?.tool || (Object.hasOwn(groups, requestedTool) ? requestedTool : 'finish'), previousPanel = null;
  let pinned = study ? {doc:study.before,options:defaults}:null;
  const station = () => Explorer.station(spec);
  const tabsForHost = () => Object.keys(groups).filter(id=>id!=='signal'||station());
  const viewsForHost = () => Explorer.model(spec).catalog.axes['scene.view'].options;
  const requestedField=params.get('field');
  let job = null, timer = null, toastTimer, lastFocus, overrides = ['gauge.alloy','gauge.wear','gauge.roughness'].includes(requestedField);
  const past = [], future = [], custom = new Map(), failed = new Set();
  const locked = k => spec.locks.includes(k);
  const value = k => resolved.values[k];
  const options = doc => custom.get(S.identity(doc)) || defaults;
  const modal = byId('panel');
  let switchingFields=false, redrawPending=false;
  const P=NocturnePlacement;
  const placement=PlacementEditor.create({dialog,notice,report,onChange:browseLink,back:()=>{
    address();
    paint();
    schedule();
    byId('place').focus({preventScroll:true});
    byId('stage').scrollIntoView({block:'nearest'});
  }});

  function notice(message) {
    const target = byId(modal.open ? 'panel-alert' : 'toast');
    target.textContent = message;
    target.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(()=>target.hidden = true, 4800);
  }
  function report(e) {
    let message=e.issue?.message || e.message || String(e);
    if (e.issue?.code==='LOCKED') {
      for (const k of I.keys) message=message.replaceAll(k,axes[k].label);
    }
    notice(message);
  }
  const matrixLink=()=> 'comparison.html#' + new URLSearchParams({
    host:value('scene.host'),case:I.matrixId(spec),returnSpec:JSON.stringify(spec)
  });
  function address() {
    const source = I.link(spec).slice('index.html'.length);
    const hash = placement.active ? P.link(placement.record).slice('index.html'.length) : source;
    if (location.hash !== hash) history.replaceState(null, '', hash);
    // A click on Library can commit a field on blur before the inspector redraws.
    browseLink();
    document.querySelectorAll('[data-shelf]').forEach(a=>a.href='references.html'+source);
    for (const link of document.querySelectorAll('[data-mechanism], #mx-sections [data-mx-to="mechanism"]'))
      link.href='mechanism/'+I.link(spec);
    for (const link of document.querySelectorAll('[data-matrix], #mx-sections [data-mx-to="compare"]'))
      link.href=matrixLink();
  }
  function commit(next, remember=true) {
    const wasDragging=!!draftScene;
    draftScene=null;
    const same = JSON.stringify(spec) === JSON.stringify(next);
    if (same) {if(wasDragging)showStage();return}
    byId('toast').hidden=true;
    if (remember) {
      past.push(spec);
      if (past.length > 100) past.shift();
      future.length = 0;
    }
    const changed = S.identity(next) !== S.identity(spec);
    if (job && (changed || job.kind === 'export')) cancel(false);
    if(station()&&!Explorer.station(next))previousPanel=spec;
    spec = next;
    resolved = I.resolve(spec);
    address();
    paint();
    if (changed) schedule();
  }
  function edit(changes) {
    try { commit(I.patch(spec, changes)); }
    catch (e) { draftScene=null; paint(); report(e); }
  }
  function go(from, to) {
    if (!from.length) return;
    to.push(spec);
    commit(from.pop(), false);
  }
  function entry() {
    if (location.hash) return location.hash.startsWith('#placement=') ? P.fromHash(location.hash) : I.fromHash(location.hash);
    if (!params.has('place')) return initial();
    const {place,...choices}=Object.fromEntries(['place','support','camera','light','lateralMm']
      .filter(key=>params.has(key)).map(key=>{
        const values=params.getAll(key);
        if(values.length!==1)throw new Error('Use a single value for '+key+'.');
        return [key,values[0]];
      }));
    if ('lateralMm' in choices) {
      if (!/^-?\d+$/.test(choices.lateralMm)) throw new Error('Position must be a whole number in millimetres.');
      choices.lateralMm=Number(choices.lateralMm);
    }
    return P.create(P.example(place),choices);
  }
  function place(record) {
    // Keep an ordinary, independently editable design behind the scene.
    cancel(false);
    flushFields();
    commit(record.design);
    clearTimeout(timer);
    live.current.hide();
    live.baseline.hide();
    placement.open(record);
    address();
  }
  function restoreHash() {
    try {
      const next=entry();
      if (next.model===P.model) place(next);
      else {placement.hide(); commit(next); paint(); schedule();}
      previousPanel=null;
    } catch (e) { report(e); }
    address();
  }
  function switchHost(host) {
    commit(I.mount(spec,host,previousPanel));
  }
  function reset() {
    const basis = I.create(I.hostChanges(value('scene.host')));
    // A locked inherited finish also protects the shared field it follows.
    const sources = new Set(spec.locks.map(k=>resolved.sources[k]));
    const changes = groups[tool].keys.filter(k=>!locked(k) && !sources.has(k) && spec.values[k] !== basis.values[k]);
    if (changes.length) edit(Object.fromEntries(changes.map(k=>[k,basis.values[k]])));
    else notice('Unlocked settings already match the defaults.');
  }
  function lock(k) {
    const text = (locked(k) ? 'Unlock ' : 'Lock ') + axes[k].label.toLowerCase();
    return `<button type="button" class="icon lock" data-action="lock" data-key="${k}" id="lock-${k}"
      ${selected(locked(k))} aria-label="${text}" title="${text}">${icon(locked(k)?'lock':'unlock')}</button>`;
  }
  function option(k,v,content,cls='',active=spec.values[k]===v) {
    return `<button type="button" class="${cls}" data-action="choice" data-key="${k}" data-value="${esc(v)}"
      id="choice-${k}-${esc(v)}" ${selected(active)} ${disabled(locked(k))}>${content}</button>`;
  }
  function inherit(k) {
    const from = axes[k].inherits;
    if (!from) return '';
    const name = from === 'environment.id' ? label(from, value(from)) : 'Shared';
    const linked = spec.values[k] === null;
    const hint = linked ? 'Using '+name : 'Inherit from '+name;
    return `<button class="inherit" type="button" id="inherit-${k}" data-action="inherit"
      data-key="${k}" ${selected(linked)} title="${hint}" aria-label="${hint} · ${axes[k].label}"
      ${disabled(locked(k))}>${icon('link')}${linked?name:'Inherit'}</button>`;
  }
  function fieldTop(k,text,extra='') {
    return `<div class="field-top"><span id="label-${k}" title="${esc(axes[k].description)}">${text || axes[k].label}</span>
      ${inherit(k)}${extra}${lock(k)}</div>`;
  }
  function choices(k, title, mode='') {
    const own = axes[k];
    const items = own.options.map(o=>{
      let content = esc(o.label);
      if (mode.split(' ').includes('swatches')) {
        content = `<i class="swatch ${o.value}"></i>${content}${value(k)===o.value?icon('check'):''}`;
      }
      if (mode === 'levels') {
        content = `<span class="digit">${o.value}</span><span>${content}<small>${esc(o.parts)}</small></span>`;
      }
      return option(k,o.value,content,'',value(k)===o.value);
    }).join('');
    return `<div class="field"><div>${fieldTop(k,title)}</div><div class="choices ${mode}" role="group"
      aria-labelledby="label-${k}">${items}</div></div>`;
  }
  function number(k, title, stops) {
    const a=axes[k], current=value(k), attrs = `data-key="${k}" min="${a.min}" max="${a.max}"
      step="${a.step}" value="${current}" ${disabled(locked(k))}`;
    const exact = `<label class="exact"><input id="${inputId(k)}" type="number" ${attrs}
      aria-label="${a.label}" required>${a.unit?`<span>${a.unit}</span>`:''}</label>`;
    const samples = stops || I.samples(spec,k).filter(v=>v!==null && (v!==current||v===a.default||v===a.min||v===a.max));
    const marks = samples.map(s => {
      const [n,t] = Array.isArray(s)?s:[s,label(k,s)];
      return `<button type="button" data-action="sample" data-key="${k}" data-value="${n}"
        id="sample-${k}-${n}" title="${a.label} · ${label(k,n)}" ${disabled(locked(k))}>${t}</button>`;
    });
    return `<div class="field numeric">${fieldTop(k,title,exact)}
      <input id="range-${k}" type="range" ${attrs} aria-label="Adjust ${a.label.toLowerCase()}"
        style="--at:${position(k,current)}%" class="${k==='light.kelvin'?'temperature':''}">
      <div class="samples">${marks.join('')}</div></div>`;
  }
  function finishes() {
    const overridesCount = groups.finish.keys.filter(k=>axes[k].inherits && spec.values[k]!==null).length;
    return choices('materials.alloy','Shared alloy','swatches') +
      (station()?`<div class="bindings" aria-label="Housing alloys">`+
        binding('gauge','Gauge','dial')+binding('lamp','Lamp','signal-icon')+'</div>':'') +
      number('materials.wear','Wear',[[0,'Clean'],[0.5,'Handled'],[1,'Stored']]) +
      number('materials.roughness','Metal roughness',[[0.05,'Polished'],[0.225,'0.225'],[0.95,'Matte']]) +
      '<div class="rule"></div>' + choices('materials.leather','Leather','swatches') +
      number('materials.leatherRoughness',null,[[0.1,'Smooth'],[0.58,'0.58'],[0.95,'Rough']]) +
      (value('scene.host')==='control'?'<p class="hint">Leather remains assigned for the cuff and cabinet.</p>':'') +
      `<details id="overrides" ${overrides?'open':''}><summary>${icon('chevron')}Gauge overrides
        <span>${overridesCount || 'Shared'}</span></summary>
        <p class="hint">Set a separate finish on the gauge. Choose Inherit to follow the host again.</p>
        ${choices('gauge.alloy') + number('gauge.wear') + number('gauge.roughness')}</details>`;
  }

  function binding(part,name,symbol) {
    const key=part+'.alloy', linked=spec.values[key]===null;
    return `<button type="button" class="binding" data-action="housing" data-part="${part}" title="Adjust ${name.toLowerCase()} finish">
      ${icon(symbol)}<span>${name}<small>${label(key,value(key))} · ${linked?'Shared':'Local'}</small></span>
      ${icon(locked(key)?'lock':'arrow')}</button>`;
  }
  function signal() {
    const zoom=value('scene.view')!=='lamp';
    return choices('lamp.lens','Lens colour','swatches lenses') +
      number('lamp.power','Lamp power',[[0,'Off'],[0.25,'¼'],[0.5,'½'],[0.75,'¾'],[1,'Full']]) +
      `<button class="callout" data-action="choice" data-key="scene.view" data-value="${zoom?'lamp':'full'}"
        ${disabled(locked('scene.view'))}>${zoom?'Inspect lens':'View full panel'}${icon('arrow')}</button>
       <div class="rule"></div><h3>Housing</h3>
       <p class="hint">Shared settings follow Finish. Choose a value here to change only the lamp housing.</p>` +
      choices('lamp.alloy','Alloy') +
      number('lamp.wear','Wear',[[0,'Clean'],[0.5,'Handled'],[1,'Stored']]) +
      number('lamp.roughness','Roughness',[[0.05,'Polished'],[0.225,'0.225'],[0.95,'Matte']]) +
      `<button class="callout" data-action="inspect" data-tool="finish">Shared finishes${icon('arrow')}</button>`;
  }

  function dialAngle(k,v) {
    return k === 'gauge.reading' ? (v-50)*2.7 : 90-v;
  }
  function wheel(k) {
    const gauge=k==='gauge.reading', v=value(k), a=axes[k];
    const count=gauge?30:36;
    const marks=Array.from({length:count+Number(gauge)},(_,i)=>{
      const angle = gauge ? i*9-135 : i*10;
      return `<path transform="rotate(${angle})" d="M0 -58v${i%3===0?10:4}" />`;
    }).join('');
    return `<svg class="wheel" id="wheel-${k}" data-wheel="${k}" role="slider" aria-label="${a.label} dial"
        aria-valuemin="${a.min}" aria-valuemax="${a.max}" aria-valuenow="${v}" aria-disabled="${locked(k)}"
        tabindex="${locked(k)?-1:0}" viewBox="-80 -80 160 160">
      <circle r="63" class="rim"/><g class="ticks">${marks}</g>
      ${gauge?'<text class="dial-value" y="46">'+v+'%</text>':'<text y="-68">90°</text><text x="71" y="3">0°</text><text y="76">−90°</text>'}
      <g class="needle" transform="rotate(${dialAngle(k,v)})">
        <path d="M0-51 3 2 0 12 -3 2Z"/>${gauge?'':'<circle cy="-56" r="6"/>'}
      </g>
      <circle r="5" class="pivot"/>
    </svg>`;
  }
  function lighting() {
    const env = label('environment.id',value('environment.id'));
    return `<div class="diagram">${wheel('light.azimuthDeg')}
      <div><h3>${env}</h3><p>Move the key light around the scene. Right is 0° and up is 90°.</p>
      <button class="quiet" data-action="lighting">Choose lighting ${icon('arrow')}</button></div></div>` +
      number('light.azimuthDeg',null,[[-180,'−180°'],[-90,'−90°'],[0,'0°'],[90,'90°'],[180,'180°']]) +
      number('light.elevationDeg',null,[[-80,'Behind'],[0,'Grazing'],[90,'Front']]) +
      number('light.power') + number('light.sizeMm') + number('light.kelvin') +
      number('light.fill') + number('medium.density','Steam density') +
      '<p class="hint">Each setting follows the selected environment until you change it. Reset restores inherited lighting.</p>';
  }
  function build() {
    return choices('gauge.construction',station()?'Gauge parts':'Parts','levels') +
      choices('gauge.ornament',station()?'Gauge ornament':null) + choices('presentation.style') +
      `<a class="callout" href="${esc(matrixLink())}">Compare all 20 variations${icon('arrow')}</a>`;
  }
  function mechanism() {
    const k='gauge.label', m=resolved.mechanism, r=m.rotationDeg;
    const [driver,pinion] = component.joints.filter(j=>j.teeth);
    return `<div class="diagram">${wheel('gauge.reading')}<div><h3>${m.pointerClockwiseDeg.toFixed(1)}°</h3>
      <p>Clockwise from noon. Drag the hand or enter a reading below.</p></div></div>` +
      number('gauge.reading',null,[0,25,50,65,75,100]) +
      `<div class="field">${fieldTop(k)}<input type="text" data-key="${k}" id="${inputId(k)}" value="${esc(value(k))}"
      aria-labelledby="label-${k}" ${disabled(locked(k))}><small>Up to 12 characters. Clear to remove.</small></div>
      <div class="rule"></div><h3>Linked wheels</h3>
      <dl><dt>Driver · ${driver.teeth} teeth</dt><dd>${r.driver.toFixed(2)}°</dd>
      <dt>Pinion · ${pinion.teeth} teeth</dt><dd>${r.pinion.toFixed(2)}°</dd></dl>
      <p class="hint">The pinion turns in the opposite direction, 1½ turns per driver revolution.</p>
      <a class="callout" href="${esc('mechanism/'+I.link(spec))}">Live mechanism${icon('arrow')}</a>
      ${value('gauge.construction')===5 ?
        '<button class="callout" data-action="choice" data-key="scene.view" data-value="movement" '+disabled(locked('scene.view'))+'>View movement'+icon('arrow')+'</button>' :
        '<button class="callout" data-action="inspect" data-tool="build">Show construction levels'+icon('arrow')+'</button>'}`;
  }
  function camera() {
    const c=resolved.camera, output=resolved.output;
    return number('scene.yawDeg') + number('scene.tiltDeg') +
      `<div class="choices"><button data-action="front">Front elevation</button>
       <button data-action="reset">Host camera</button></div>
       <div class="rule"></div><h3>${label('scene.view',c.view)}</h3>
       <dl><dt>Horizontal span</dt><dd>${c.spanMm} mm</dd><dt>Centre</dt><dd>${c.centerMm.join(', ')} mm</dd>
       <dt>Roll</dt><dd>${c.rollDeg}°</dd><dt>Target size</dt><dd>${output.width} × ${output.height} px</dd></dl>
       <p class="hint">Changing the view or camera leaves the lights fixed to the stage.${station()&&c.view==='full'?
         ' Strong combinations of yaw and tilt can crop the corners. Choose Front elevation to see the full panel.':''}</p>`;
  }
  function browseLink() {
    document.querySelector('[data-browse]').href='browse.html#'+new URLSearchParams({
      returnSpec:JSON.stringify(placement.record||spec),focus:tool
    });
  }
  function inspector() {
    // A programmatic or fast edit can redraw the inspector before the browser
    // delivers the queued toggle event. Read the actual disclosure first.
    overrides=byId('overrides')?.open ?? overrides;
    if(!station()&&tool==='signal')tool='finish';
    browseLink();
    byId('tabs').classList.toggle('has-signal',station());
    byId('tabs').innerHTML = tabsForHost().map(id=>[id,groups[id]]).map(([id,t])=>
      `<button type="button" id="tab-${id}" role="tab" aria-selected="${id===tool}" tabindex="${id===tool?0:-1}"
       data-action="inspect" data-tool="${id}" aria-controls="fields">${icon(t.icon)}${t.name}</button>`).join('');
    const fields = byId('fields');
    fields.setAttribute('aria-labelledby','tab-'+tool);
    fields.innerHTML = `<div class="bar field-title"><h2>${groups[tool].title}</h2>
      <div class="tools"><button class="quiet mobile" data-action="top">Preview ${icon('up')}</button>
      <button class="quiet" data-action="reset" title="Reset unlocked settings in this section">${icon('reset')}Reset</button></div>
      </div>` + ({finish:finishes, light:lighting, build, dial:mechanism, signal, camera})[tool]();
  }
  function inspect(key, focus=false) {
    byId('toast').hidden=true;
    tool=key;
    inspector();
    if (focus) byId('tab-'+tool).focus({preventScroll:true});
    const tabs=byId('tabs');
    const box=tabs.getBoundingClientRect();
    if (box.top<0 || box.bottom>innerHeight || matchMedia('(max-width: 860px)').matches) {
      tabs.parentElement.scrollIntoView({block:'start'});
    }
  }

  function selectors() {
    byId('place').hidden=!P.list(spec).length;
    const hostIcons = {control:'dial',cuff:'cuff-icon',cabinet:'cabinet-icon',station:'panel-icon'};
    byId('hosts').innerHTML = Object.keys(hostIcons).map(h=>
      option('scene.host',h,icon(hostIcons[h])+label('scene.host',h))).join('') + lock('scene.host');
    const frames={full:'Full',gauge:'Gauge',movement:'Movement',lamp:'Lamp'};
    byId('views').innerHTML = `<div class="segment">${viewsForHost().map(({value:v})=>
      option('scene.view',v,frames[v])).join('')}</div>${lock('scene.view')}`;
    document.querySelector('[data-mechanism] span').textContent=station()?'Inspect gauge in 3D':'Inspect in 3D';
    // Hold the mounting, camera and materials fixed across the lighting samples.
    const host = station() ? 'station' : 'cuff';
    const sample = id => S.preview(I.create({'scene.host':host,'environment.id':id}));
    const captions = {bench:'Warm task light',parlour:'Cool window',platform:'Backlit steam'};
    byId('environment-lock').innerHTML=lock('environment.id');
    byId('environments').innerHTML=environments.map(({id})=>
      option('environment.id',id,`<img src="${sample(id)}" alt="">
        <span>${label('environment.id',id)}<small>${captions[id]}</small></span>${icon('check')}`)).join('');
  }
  function available(doc, opts=options(doc)) {
    const src=S.preview(doc, opts);
    return src && !failed.has(src) ? src : null;
  }
  function imageDescription(doc) {
    const v=I.resolve(doc).values;
    return [label('scene.host',v['scene.host']), label('scene.view',v['scene.view']),
      label('gauge.alloy',v['gauge.alloy']), v['gauge.reading']+'%', label('environment.id',v['environment.id']),
      label('presentation.style',v['presentation.style']),
      ...(Explorer.station(doc)?[label('lamp.lens',v['lamp.lens'])+' lens',Math.round(100*v['lamp.power'])+'% power']:[])].join(' · ');
  }

  let draftScene=null;
  const live={
    current: InstrumentLive.create(byId('current'),stageStatus),
    baseline: InstrumentLive.create(byId('baseline'),stageStatus)
  };
  function plate(id, doc, opts, useLive) {
    const node=byId(id), active=id==='current';
    const src=active&&draftScene ? null : available(doc,opts);
    const message = !active ? 'No saved preview' : job?.kind === 'render' ? 'Rendering this view…' :
      Rendering.ready ? 'Custom view' : 'No included preview for this view';
    const hitArea=doc.values['scene.view']==='lamp'?'lamp-only':
      doc.values['scene.host']==='control'||doc.values['scene.view']!=='full'
      ?'gauge-only':doc.values['scene.host'];
    // Keep the canvas and clickable surface in place across drag updates.
    const layout=JSON.stringify([src,!!pinned,hitArea,src?null:message]);
    if (node.dataset.layout!==layout) {
      const fallback=src ? `<img src="${esc(src)}" alt="${esc(imageDescription(doc))}">` :
        `<div class="blank">${icon('render-icon')}<strong>${message}</strong></div>`;
      const targets=active?`<div class="targets ${hitArea}">
        ${hitArea.endsWith('-only')?'':'<button data-action="inspect" data-tool="finish" aria-label="Edit host finishes"><span>Finishes</span></button>'}
        ${hitArea==='lamp-only'?'':'<button data-action="inspect" data-tool="dial" aria-label="Edit instrument mechanism"><span>Mechanism</span></button>'}
        ${hitArea==='station'||hitArea==='lamp-only'?'<button data-action="inspect" data-tool="signal" aria-label="Edit signal lamp"><span>Signal</span></button>':''}</div>`:'';
      node.innerHTML=`<div class="plate">${fallback}${targets}<span class="live-mark">Live 3D</span></div>${pinned?`<span class="tag">${active?'Current':'Pinned'}</span>`:''}`;
      node.dataset.layout=layout;
      if (src) node.querySelector('img').onerror=()=>{
        failed.add(src);
        showStage();
        notice('The preview file could not be loaded. Render a fresh image in Studio.');
      };
    }
    if (useLive) live[id].show(node.firstElementChild,doc,imageDescription(doc));
    else live[id].hide();
  }
  function difference() {
    const panel=byId('difference');
    panel.hidden=!pinned;
    if (!pinned) { panel.replaceChildren(); return; }
    const diff=I.diff(pinned.doc,draftScene||spec);
    const keys=new Set([...diff.values,...diff.locks,...diff.effective,...diff.sources].map(d=>d.path));
    const direct=new Set([...diff.values,...diff.locks].map(d=>d.path));
    const inherited=keys.size-direct.size;
    const summary=direct.size+(direct.size===1?' edit':' edits')+(inherited?' · '+inherited+' inherited':'');
    const before=I.resolve(pinned.doc), after=draftScene?I.resolve(draftScene):resolved;
    const describe=(r,k)=>{
      if(!Object.hasOwn(r.values,k))return '—';
      const v=esc(label(k,r.values[k]));
      const origin=axes[k].inherits;
      const source=origin && r.spec.values[k]===null ?
        ' · '+(origin==='environment.id'?label(origin,r.values[origin]):'Shared') : '';
      return v+source+(r.spec.locks.includes(k)?' · locked':'');
    };
    panel.innerHTML=`<div class="bar"><strong>${keys.size?summary:'Pin saved · edit to compare'}</strong>
      <button class="quiet" data-action="restore" ${disabled(!keys.size)}>${icon('reset')}Restore pinned</button></div>
      <div class="diff-rows">${[...keys].map(k=>`<div><span>${axes[k].label}</span>
        <span>${describe(before,k)}</span>${icon('arrow')}<span>${describe(after,k)}</span></div>`).join('')}</div>`;
  }
  function stageStatus() {
    const opts=options(spec), src=available(spec,opts);
    const mode=byId('current').dataset.live;
    const rendering=job?.kind==='render';
    const ready=mode==='ready';
    const blank=byId('current').querySelector('.blank');
    if(blank){
      const action=blank.querySelector('button');
      if(mode==='unavailable'&&!job){
        if(!action){
          const button=document.createElement('button');
          button.className='outline';
          button.dataset.action=Rendering.ready?'preview':'service';
          button.textContent=Rendering.ready?'Render preview':'Use local renderer';
          blank.append(button);
        }
      }else action?.remove();
    }
    const name=ready?'Live estimate':src?
      (S.bundled(spec,opts)?'Included preview':opts.quality==='final'?'Final render':'Rendered preview'):
      mode==='loading'?'Preparing 3D':rendering?'Rendering':'Render needed';
    const status=byId('status');
    status.classList.toggle('empty', ready||!src);
    const hint=ready?(rendering?'Rendering…':'Render for final shading'):src?opts.width+' × '+opts.width/2:'';
    const formatted=`<span class="led"></span>${name}${hint?`<small>${hint}</small>`:''}`;
    if(status.innerHTML!==formatted)status.innerHTML=formatted;
    status.title=ready?'Fast 3D preview. Use Render to judge the final materials and lighting.':'Preview and local renderer information';
    const expand=document.querySelector('[data-action="expand"]');
    expand.disabled=!src||!!draftScene;
    expand.title=src?'Enlarge rendered image':'Render to enlarge and save an image';
    const proof=byId('proof');
    proof.hidden=value('scene.host')!=='control' || value('scene.view')!=='full' || !src || !!draftScene || ready;
    if(proof.hidden)proof.replaceChildren();
    else if(proof.querySelector('img')?.getAttribute('src')!==src)
      proof.innerHTML=`<img src="${esc(src)}" width="96" height="48" alt="Control at its intended size">
        <span>Control size<small>96 × 48 px</small></span>`;
  }
  function showStage() {
    if (placement.active) return;
    // When either side lacks an exact image, show both through the same
    // renderer. Each keeps its own fallback and the exact image when available.
    const useLive=!!draftScene||!available(spec)||!!(pinned&&!available(pinned.doc,pinned.options));
    byId('stage').classList.toggle('paired', !!pinned);
    byId('baseline').hidden=!pinned;
    if (pinned) plate('baseline', pinned.doc, pinned.options, useLive);
    else if(byId('baseline').firstElementChild){
      live.baseline.hide();
      byId('baseline').replaceChildren();
      delete byId('baseline').dataset.layout;
    }
    plate('current',draftScene||spec,options(spec),useLive);
    stageStatus();
    if(draftScene){if(pinned)difference();return}
    byId('pin').setAttribute('aria-pressed',!!pinned);
    byId('pin').title=pinned?'End comparison':'Pin this design to compare changes';
    byId('pin').querySelector('span').textContent=pinned?'Unpin':'Pin to compare';
    difference();
  }
  function paint() {
    // A numeric change can fire between pointerdown and click. Keep the
    // destination control mounted until focus has landed and the click ran.
    if (switchingFields) { redrawPending=true; return; }
    redrawPending=false;
    const focus=document.activeElement?.id;
    document.querySelector('[data-action="undo"]').disabled=!past.length;
    document.querySelector('[data-action="redo"]').disabled=!future.length;
    selectors();
    inspector();
    showStage();
    if (focus && !modal.open) byId(focus)?.focus({preventScroll:true});
  }
  function schedule() {
    clearTimeout(timer);
    if (placement.active || !Rendering.ready || available(spec)) return;
    timer=setTimeout(()=>{if (!job && !available(spec)) start('render',defaults,true);},430);
  }

  function cancel(announce=true) {
    clearTimeout(timer);
    if (!job) return;
    job.controller.abort();
    clearInterval(job.interval);
    job = null;
    byId('progress').hidden=true;
    if (announce) notice('Canceled.');
    showStage();
  }
  async function start(kind,opts,automatic=false) {
    if(!Rendering.ready&&!included(opts))return service();
    cancel(false);
    close();
    const snapshot=spec, identity=S.identity(snapshot), startTime=Date.now();
    const state=job={kind,controller:new AbortController()};
    const panel=byId('progress'), bar=panel.querySelector('progress');
    const tick=()=>{
      const seconds=Math.floor((Date.now()-startTime)/1000);
      byId('elapsed').textContent=[Math.floor(seconds/60),seconds%60].map(n=>String(n).padStart(2,'0')).join(':');
    };
    const update=record=>{
      if (job!==state) return;
      byId('job-label').textContent=record.stage || record.status;
      if (Number.isFinite(record.progress)) bar.value=record.progress;
      else bar.removeAttribute('value');
    };
    update({stage:'Requesting '+(kind==='render'?'image':'package')});
    tick();
    state.interval=setInterval(tick,1000);
    panel.hidden=false;
    showStage();
    if (!automatic && panel.getBoundingClientRect().bottom>innerHeight) panel.scrollIntoView({block:'center'});
    try {
      const result=await (kind==='render'?S.render:S.exportPackage)(snapshot,opts,update,state.controller.signal);
      if (job!==state) return;
      if (kind==='render') {
        custom.set(identity,opts);
        failed.delete(result.url);
        if (!automatic) notice('Image ready. Enlarge to save it.');
      } else notice('Package ready.');
    } catch (e) {
      if (job===state && e.name!=='AbortError') report(e);
    } finally {
      clearInterval(state.interval);
      if (job===state) {
        job=null;
        panel.hidden=true;
        showStage();
      }
    }
  }

  function dialog(title,content,mode='') {
    if (!modal.open) lastFocus=document.activeElement;
    modal.className=mode;
    byId('panel-title').textContent=title;
    byId('panel-body').innerHTML=content;
    byId('panel-alert').hidden=true;
    if (!modal.open) modal.showModal();
    modal.scrollTop=0;
  }
  function close() {
    if (modal.open) modal.close();
  }
  modal.addEventListener('close',()=>{
    byId('panel-body').replaceChildren();
    lastFocus?.focus({preventScroll:true});
  });
  const docText=()=>JSON.stringify(placement.record||spec,null,2);
  const designUrl=()=>new URL(placement.active?P.link(placement.record):I.link(spec),location.href).href;
  const localHelp=()=>'<button type="button" data-action="service">Enable local rendering</button>';
  function service(){close();Rendering.show(()=>placement.active?placement.launchURL():S.launchURL(spec))}
  function openDesign() {
    dialog('Open design',`<label class="upload">Choose a design, scene placement, recipe or Studio package
      <input type="file" id="file" accept=".json,.zip,application/json,application/zip"></label>
      <form id="open-form"><label>Or paste JSON<textarea id="json" rows="7" required spellcheck="false"
        placeholder="Paste an instrument design, scene placement or recipe…"></textarea></label>
        <div class="actions"><button class="primary" type="submit">Open JSON</button></div></form>`);
  }
  function share() {
    const name=placement.active?'placement':'design';
    dialog('Share '+name,`<label>Link to this ${name}<input id="share-url" type="text" readonly value="${esc(designUrl())}"></label>
      <div class="actions"><button class="primary" data-action="copy" data-target="share-url">${icon('link')}Copy link</button></div>
      <p>Links open in the same Studio workspace. Save the JSON to take this ${name} to another computer.</p>
      <label>${placement.active?'Placement':'Design'} JSON<textarea id="design-json" readonly spellcheck="false" rows="7">${esc(docText())}</textarea></label>
      <div class="actions"><button class="outline" data-action="copy" data-target="design-json">${icon('copy')}Copy JSON</button>
      <button class="outline" data-action="download">${icon('export')}Save JSON</button></div>`);
  }
  function download() {
    const link=document.createElement('a');
    link.href=URL.createObjectURL(new Blob([docText()+'\n'],{type:'application/json'}));
    link.download='nocturne-'+value('scene.host')+(placement.active?'-'+placement.record.support+'-placement':'')+'.json';
    (modal.open?modal:document.body).append(link);
    link.click(); link.remove();
    setTimeout(()=>URL.revokeObjectURL(link.href),3000);
  }
  async function copy(id) {
    const target=byId(id);
    target.focus();target.select();
    const message=id==='share-url'?'Link copied.':'JSON copied.';
    try { await navigator.clipboard.writeText(target.value); notice(message); }
    catch {
      if (document.execCommand?.('copy')) notice(message);
      else notice('Press Ctrl+C or Command+C to copy the selected text.');
    }
  }
  function expand() {
    const src=available(spec);
    if (!src) return;
    dialog(label('scene.host',value('scene.host')),`<img class="enlarged" src="${esc(src)}"
      alt="${esc(imageDescription(spec))}"><div class="actions"><span>${esc(imageDescription(spec))}</span>
      <a class="outline" download="nocturne-${value('scene.host')}.webp" href="${esc(src)}">${icon('export')}Save image</a></div>`,'wide');
  }
  function renderForm(kind) {
    const zip=kind==='export', opts=options(spec);
    const sizes=S.widths.map(n=>`<option value="${n}" ${opts.width===n?'selected':''}>${n} × ${n/2} px</option>`).join('');
    const views=viewsForHost().map(o=>{
      const active=o.value===value('scene.view');
      return `<label><input type="checkbox" name="view" value="${o.value}"
        ${active?'checked':''} ${disabled(locked('scene.view')&&!active)}>${o.label}</label>`;
    }).join('');
    dialog(zip?'Export design':'Render image',
      (zip?`<div class="export-json"><p>Save an editable design with its exact values and locks.</p>
       <button class="outline" data-action="download">${icon('export')}Save JSON</button></div><h3>Image package</h3>`:'')+
      `<form id="render-form" data-kind="${kind}">
        <div class="selectors">
          <label>Resolution<select name="width">${sizes}</select></label>
          <label>Quality<select name="quality"><option value="preview">Preview · 6 samples</option>
            <option value="final" ${opts.quality==='final'?'selected':''}>Final · 24 samples</option></select></label>
        </div>
        ${zip?`<fieldset><legend>Views</legend>${views}</fieldset>`:''}
        <p id="render-help"></p>
        <div class="actions"><button class="primary" type="submit">${icon(zip?'export':'render-icon')}${zip?'Export ZIP':'Render'}</button></div>
      </form>${Rendering.ready?'':localHelp()}`);
    renderHint();
  }
  function renderOptions(form) {
    const data=new FormData(form);
    const opts={quality:data.get('quality'),width:Number(data.get('width'))};
    if (form.dataset.kind==='export') opts.views=data.getAll('view');
    return opts;
  }
  function included(opts){
    if(!opts.views)return available(spec,opts);
    return S.online&&opts.views.every(view=>
      S.bundled(view===value('scene.view')?spec:I.patch(spec,{'scene.view':view}),
        {width:opts.width,quality:opts.quality}));
  }
  function renderHint() {
    const form=byId('render-form'), opts=renderOptions(form);
    const ready=included(opts);
    const empty=opts.views && !opts.views.length;
    const message=empty?'Choose at least one view.':ready?'This exact image is already available.':
      Rendering.ready ? opts.views?'The package includes the design, selected views and render settings.':'The new image will appear in the preview.' :
      'This output needs the local renderer.';
    byId('render-help').textContent=message;
    form.querySelector('button').disabled=empty||(!ready&&!Rendering.ready);
  }
  function load(data, archive=false) {
    // Validate before dismissing the dialog or changing either editor.
    const next=data?.model===P.model?P.validate(data):S.readDesign(data,archive?undefined:spec);
    close();
    if(next.model===P.model) place(next);
    else {placement.hide(); commit(next); address(); paint(); schedule();}
    previousPanel=null;
    notice(next.model===P.model?'Placement opened.':'Design opened.');
  }
  document.addEventListener('submit',e=>{
    e.preventDefault();
    try {
      if (e.target.id==='open-form') load(I.parse(byId('json').value));
      if (e.target.id==='render-form') {
        const opts=renderOptions(e.target);
        S.settings(opts,spec);
        start(e.target.dataset.kind,opts);
      }
    } catch (error) { report(error); }
  });

  function discardDraft(){
    if(!draftScene)return;
    draftScene=null;
    showStage();
  }
  function draft(key,next,preview=false) {
    const exact=byId(inputId(key)), range=byId('range-'+key), dial=byId('wheel-'+key);
    if (!exact || !range) return;
    exact.value=next;
    range.value=next;
    range.style.setProperty('--at',position(key,next)+'%');
    if (dial) {
      dial.setAttribute('aria-valuenow', next);
      if (key==='gauge.reading') dial.querySelector('.dial-value').textContent=next+'%';
      dial.querySelector('.needle').setAttribute('transform','rotate('+dialAngle(key,next)+')');
    }
    if(!preview)return;
    // Validate before displaying. A drag remains one undo step and starts no
    // background jobs until the committed change event.
    if(next===value(key)){discardDraft();return}
    try {draftScene=I.patch(spec,{[key]:next})}
    catch {discardDraft();return}
    showStage();
  }
  function finishInput(input) {
    const k=input.dataset.key;
    if (!k || input.disabled) return;
    const next=input.type==='text'?input.value:input.valueAsNumber;
    // The box shows the resolved value even when the authored value is null.
    if (next===value(k)) {discardDraft();return}
    if (input.type==='number' && !input.validity.valid) {
      const a=axes[k];
      notice('Enter '+a.min+' to '+a.max+' in steps of '+a.step+'.');
      draft(k,value(k));
      return;
    }
    edit({[k]:next});
  }
  document.addEventListener('change',async e=>{
    const input=e.target;
    try {
      if (input.closest('#render-form')) {
        if (input.name==='quality') input.form.elements.width.value=S.settings({quality:input.value},spec).width;
        renderHint();
      }
      else if (input.id==='file' && input.files[0]) {
        const {data,archive}=await InstrumentStudio.parseFile(input.files[0]);
        if (input.isConnected && modal.open) load(data,archive);
      } else if (input.matches('input[data-key]')) finishInput(input);
    } catch (error) { if (input.type==='file') input.value=''; report(error); }
  });
  document.addEventListener('input',e=>{
    if (e.target.matches('input[type=range][data-key]')) draft(e.target.dataset.key,e.target.valueAsNumber,true);
  });
  function wheelPoint(e, wheel) {
    const box=wheel.getBoundingClientRect(), k=wheel.dataset.wheel;
    const dx=e.clientX-box.left-box.width/2, dy=e.clientY-box.top-box.height/2;
    let degree=Math.atan2(dx,-dy)*180/Math.PI;
    let next;
    if (k==='gauge.reading') next=Math.max(0,Math.min(100,Math.round((degree+135)/2.7)));
    else {
      next=Math.round(90-degree);
      if (next>180) next-=360;
    }
    draft(k,next,true);
    return next;
  }
  function flushFields() {
    switchingFields=false;
    if (redrawPending) paint();
  }
  document.addEventListener('pointerdown',e=>{
    const active=document.activeElement;
    if (active!==e.target && active?.matches('#fields input:not([type=range])')) switchingFields=true;
    const wheel=e.target.closest('[data-wheel]');
    if (!wheel || locked(wheel.dataset.wheel) || !e.isPrimary || e.button!==0) return;
    wheel.setPointerCapture(e.pointerId);
    wheelPoint(e,wheel);
  });
  document.addEventListener('pointermove',e=>{
    const wheel=e.target.closest('[data-wheel]');
    if (wheel?.hasPointerCapture(e.pointerId)) wheelPoint(e,wheel);
  });
  document.addEventListener('pointerup',e=>{
    if (switchingFields) setTimeout(flushFields,0);
    const wheel=e.target.closest('[data-wheel]');
    if (!wheel?.hasPointerCapture(e.pointerId)) return;
    wheel.releasePointerCapture(e.pointerId);
    edit({[wheel.dataset.wheel]:wheelPoint(e,wheel)});
  });
  document.addEventListener('pointercancel',e=>{
    if (switchingFields) flushFields();
    discardDraft();
    const wheel=e.target.closest('[data-wheel]');
    if (wheel) draft(wheel.dataset.wheel,value(wheel.dataset.wheel));
  });
  window.addEventListener('blur',()=>{discardDraft();flushFields()});
  document.addEventListener('keydown',e=>{
    if (placement.active || modal.open || e.isComposing) return;
    const target=e.target;
    if (target.matches('input[data-key]')) {
      if (e.key==='Tab') { switchingFields=true; setTimeout(flushFields,0); }
      if (e.key==='Enter') { e.preventDefault(); finishInput(target); }
      if (e.key==='Escape') {
        discardDraft();
        target.value=value(target.dataset.key);
        target.blur();
      }
      if (target.type!=='range') return;
    }
    if ((e.ctrlKey||e.metaKey) && ['z','y'].includes(e.key.toLowerCase())) {
      e.preventDefault();
      if (e.shiftKey||e.key.toLowerCase()==='y') go(future,past); else go(past,future);
      return;
    }
    const arrows={ArrowRight:1,ArrowLeft:-1,ArrowUp:1,ArrowDown:-1};
    const delta=arrows[e.key], bound=['Home','End'].includes(e.key);
    if (!delta && !bound) return;
    if (target.matches('[role=tab]')) {
      e.preventDefault();
      const names=tabsForHost();
      const n=bound?(e.key==='Home'?0:names.length-1):
        (names.indexOf(tool)+delta+names.length)%names.length;
      inspect(names[n],true);
    }
    const k=target.dataset.wheel;
    if (k && !locked(k)) {
      e.preventDefault();
      const a=axes[k], next=bound ? (e.key==='Home'?a.min:a.max):value(k)+delta*(e.shiftKey?10:1);
      edit({[k]:Math.min(a.max,Math.max(a.min,next))});
    }
  });
  document.addEventListener('click',e=>{
    const button=e.target.closest('button[data-action]');
    if (!button || button.disabled) return;
    const {action,key:k,value:v,tool:t,target}=button.dataset;
    try {
      switch(action) {
        case 'choice': case 'sample':
          if (k==='scene.host') { if (v!==value(k)) switchHost(v); }
          else edit({[k]:pick(k,v)});
          break;
        case 'inspect': inspect(t,true); break;
        case 'housing':
          if(button.dataset.part==='lamp')inspect('signal',true);
          else {
            const details=byId('overrides');
            details.open=true;
            details.querySelector('summary').focus({preventScroll:true});
            details.scrollIntoView({block:'center'});
          }
          break;
        case 'inherit': edit({[k]:null}); break;
        case 'lock': commit(I.locks(spec,locked(k)?spec.locks.filter(n=>n!==k):[...spec.locks,k])); break;
        case 'front': edit({'scene.yawDeg':0,'scene.tiltDeg':0}); break;
        case 'reset': reset(); break;
        case 'undo': go(past,future); break;
        case 'redo': go(future,past); break;
        case 'pin':
          pinned=pinned?null:{doc:spec,options:options(spec)};
          if(!pinned&&params.has('study')){
            const url=new URL(location.href);
            url.searchParams.delete('study');
            history.replaceState(null,'',url);
          }
          showStage();
          break;
        case 'restore': if (pinned) commit(pinned.doc); break;
        case 'top': byId('stage').scrollIntoView({block:'center'}); break;
        case 'lighting': byId('environments').scrollIntoView({block:'center'}); break;
        case 'expand': expand(); break;
        case 'cancel': cancel(); break;
        case 'preview': start('render',defaults); break;
        case 'service': service(); break;
        case 'open': openDesign(); break;
        case 'place': place(placement.resume(spec)); break;
        case 'close': close(); break;
        case 'download': download(); break;
        case 'copy': copy(target); break;
        case 'share': share(); break;
        case 'render': case 'export':
          if (placement.active) download(); else renderForm(action);
          break;
      }
    } catch (error) { report(error); }
  });
  byId('connection').textContent=Rendering.label();
  addEventListener('rendererchange',()=>{if(!job){stageStatus();schedule()}});
  addEventListener('hashchange',restoreHash);
  addEventListener('pagehide',e=>{
    cancel(false);
    placement.suspend(e.persisted);
    if(!e.persisted){live.current.close();live.baseline.close()}
  });
  let placed;
  if (location.hash || params.has('place')) {
    try {
      const next=entry();
      if (next.model===P.model) placed=next;
      spec=placed?.design||next;
      resolved=I.resolve(spec);
    }
    catch (error) { report(error); }
  }
  if (placed) placement.open(placed);
  address();
  paint();
  if(!placed&&Explorer.model(spec).keys.includes(requestedField)){
    const anchor={'scene.host':'hosts','scene.view':'views','environment.id':'environments'}[requestedField];
    const target=anchor?byId(anchor):byId('label-'+requestedField)?.closest('.field');
    target?.scrollIntoView({block:'center'});
  }
  schedule();
})();
