/* One local object register, used directly on file:// as well as over HTTP. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const el = (kind, text, cls) => {
    const n = document.createElement(kind);
    if (text !== undefined) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  };
  function button(text, fn) {
    const b = el('button', text);
    b.type = 'button';
    b.onclick = fn;
    return b;
  }
  function link(text, path) {
    const a = el('a', text);
    a.href = path;
    return a;
  }
  const pressed = (b, on) => b.setAttribute('aria-pressed', String(on));
  const original=window.TideInventory, trial=window.TideJoint;
  const {reviews}=original;
  const {items,studies}=reviews;
  const references = new Map(Object.values(original.sources).flatMap(ref=>ref.items.map(id=>[id,ref])));
  const builds={
    original:{...original,frames:reviews.frames,pick:window.TidePick},
    joint:trial, fitted:window.TideFitted
  };
  const buildTitles={original:'Original',joint:'Joint study',fitted:'Fitted harbour'};
  const lightingNames={original:'Original lighting',joint:'Joint lighting',fitted:'Fitted lighting'};
  let edition='original', objects=original.objects, parts=original.parts, frames=reviews.frames;
  const reference=()=>edition==='original'?(builds.fitted.frames[mood]?'fitted':'joint'):edition;
  const comparison=()=>builds[reference()];
  const notes=()=>reference()+'/README.md';
  let byID = new Map(objects.map(o => [o.ID, o]));
  const source = o => byID.get(o['Shared with']) || o;
  const native = o => parts.filter(p => p.ID === source(o).ID);
  const associations = Object.entries(studies);
  const groupNames = [...new Set(objects.map(o => o.Group))];
  const {width:w, height:h, runs, covers} = window.TidePick;
  function unpack(list) {
    const layer = new Uint16Array(w*h);
    let offset = 0;
    for (let k=0; k<list.length; k+=2) {
      layer.fill(list[k], offset, offset+list[k+1]);
      offset += list[k+1];
    }
    return layer;
  }
  let surface = unpack(runs), front = unpack(covers || []);
  let clear = new Set(front);
  clear.delete(0);
  const canvas = $('mask');
  canvas.width = w;
  canvas.height = h;
  const ctx = canvas.getContext('2d');
  const url = new URLSearchParams(location.hash.slice(1));
  let selection = byID.get(url.get('item')) || byID.get('valve');
  let mood = Object.hasOwn(frames, url.get('mood')) ? url.get('mood') : 'day';
  let plate = 0, markers = true, mode = 'objects', sortKey = '', direction = 1;
  let page = 0, filtered = [], activePart = '';
  const count = 20;
  const region = o => o['Region (x y w h)'].split(' ').map(Number);
  function assembly(next) {
    if(!Object.hasOwn(builds,next))next='original';
    if(next===edition)return;
    edition=next;
    const set=builds[edition];
    objects=set.objects;
    parts=set.parts;
    frames=set.frames;
    byID=new Map(objects.map(o=>[o.ID,o]));
    selection=byID.get(selection.ID);
    if(!parts.some(p=>p['Blender name']===activePart)) activePart='';
    if(!frames[mood])mood=Object.keys(frames)[0];
    const map=set.pick;
    surface=unpack(map.runs);
    front=unpack(map.covers);
    clear=new Set(front);clear.delete(0);
    for(const a of document.querySelectorAll('a[download]')){
      const f=a.getAttribute('href')?.split('/').pop();
      if(['objects.csv','parts.csv'].includes(f))a.href=(edition==='original'?'':edition+'/')+f;
    }
  }

  function permalink(compare=false) {
    const u = new URL(location.href);
    const hash = new URLSearchParams({item:selection.ID, mood});
    if (edition!=='original') hash.set('edition',edition);
    if (compare && items[selection.ID]) {
      hash.set('view','compare');
      hash.set('plate',plate);
    }
    if (activePart) hash.set('part',activePart);
    if (mode==='parts') hash.set('mode',mode);
    for(const id of ['query','section','filter']) if($(id).value) hash.set(id,$(id).value);
    if(sortKey) { hash.set('sort',sortKey); hash.set('order',direction===1?'asc':'desc'); }
    if(page) hash.set('page',page+1);
    if ($('layer').value === 'through') hash.set('through', '1');
    u.hash = hash.toString();
    return u.href;
  }
  function save(view='') {
    const dest=new URL(permalink(!view && !$('proof').hidden && plate>0 || view==='compare'));
    if(view==='table' || view==='source' || view==='measure') dest.hash+='&view='+view;
    try { history.replaceState(null, '', dest.href); }
    catch {} // Custom file viewers may disallow changes to their address.
    window.dispatchEvent(new Event('mx-scene-change'));
  }
  function readHash() {
    const hash = new URLSearchParams(location.hash.slice(1));
    if(!['item','part','edition','filter','section','query','mood','view'].some(k=>hash.has(k)))return;
    assembly(hash.get('edition'));
    const part = parts.find(p => p['Blender name'] === hash.get('part'));
    const o = byID.get(part ? part.ID : hash.get('item'));
    mode=hash.get('mode')==='parts'?'parts':'objects';
    $('filter').querySelector('[value=shared]').disabled=mode==='parts';
    for (const id of ['query','section','filter']) {
      const field=$(id), value=hash.get(id) || '';
      field.value=field.options && ![...field.options].some(x=>x.value===value && !x.disabled) ? '' : value;
    }
    sortKey=cols().includes(hash.get('sort')) ? hash.get('sort') : '';
    direction=hash.get('order')==='desc'?-1:1;
    const p=Number(hash.get('page'));
    page=Number.isSafeInteger(p) && p>0?p-1:0;
    if (Object.hasOwn(frames, hash.get('mood'))) mood = hash.get('mood');
    $('layer').value = hash.has('through') ? 'through' : 'hull';
    const number = Number(hash.get('plate') ?? items[o?.ID]?.plate);
    plate = Number.isSafeInteger(number) && number>0 ? number : 0;
    selection = o || selection;
    activePart = part?.['Blender name'] || '';
    update();
    if (hash.get('view')==='compare' && items[selection.ID]) $('proof').scrollIntoView();
    if (hash.get('view')==='measure' && original.sections[selection.ID]) {
      $('sections').open=true;$('sections').scrollIntoView();
    }
    if (hash.get('view')==='source' && references.has(selection.ID)) $('reference').scrollIntoView();
    if (hash.get('view')==='table') $('inventory').scrollIntoView();
    if (!hash.has('view') && hash.has('item')) window.scrollTo(0,0);
    if (hash.get('view')==='builds' && comparison().frames[mood]) compareBuilds();
    if (hash.get('view')==='crops') lighting(true);
    if (hash.get('view')==='light') lighting(false);
    if (hash.get('view')==='later') laterView();
  }
  const mask = ctx.createImageData(w,h);
  function highlight() {
    const chosen = new Set();
    if (!selection['Shared with']) parts.forEach((p,i) => {
      if (activePart ? p['Blender name']===activePart : p.ID===selection.ID) chosen.add(i+1);
    });
    let pixels = 0;
    mask.data.fill(0);
    const layer = [...chosen].some(k=>clear.has(k)) ? front : surface;
    for (let i=0; i<layer.length; i++) {
      if (!chosen.has(layer[i])) continue;
      const edge = i%w===0 || i%w===w-1 || [i-1,i+1,i-w,i+w].some(k => !chosen.has(layer[k]));
      mask.data.set([255,213,132,edge?215:39], i*4);
      pixels++;
    }
    ctx.putImageData(mask,0,0);
    const [x,y,width,height] = region(selection);
    const rect = $('locate');
    rect.hidden = pixels>12 || selection.ID==='camera';
    if (!rect.hidden) Object.assign(rect.style, {
      left:(x-width/2)*100/896+'%', top:(y-height/2)*100/504+'%',
      width:width*100/896+'%', height:height*100/504+'%'
    });
    const outside = $('layer').value==='hull';
    const instruction = outside ? 'Select a surface, or switch to Through glass and water.' :
      'Select the dial, fluid columns or submerged steps.';
    const cue = outside && layer===front ? ' · Switch layers to look inside.' : '';
    $('hint').textContent = activePart ? activePart+cue : rect.hidden ?
      instruction : 'The outline marks the approximate area of this detail.';
  }
  // Match vault.planet along unobstructed inlet rays. A mist envelope has
  // no hard surface. Its apparent edge depends on each exposure.
  function background(u,v) {
    const dx = (u-.5)*36/32, dy=(.5-v)*36/32*9/16;
    const c=1/Math.hypot(1,.012), t=1/Math.hypot(1,dx,dy);
    const x=dx*t, y=(1-.012*dy)*c*t, z=(.012+dy)*c*t;
    const a=-.084, b=.087, dot=a*x+y+b*z;
    const d=dot*dot+.243**2-a*a-1-b*b;
    const nx=-Math.sin(.49)*Math.cos(.039), ny=-Math.sin(.039), nz=Math.cos(.49)*Math.cos(.039);
    const plane=(nx*a+ny+nz*b)/(x*nx+y*ny+z*nz);
    const radius=Math.hypot(x*plane-a,y*plane-1,z*plane-b);
    if(plane>0 && (d<=0 || plane<dot-Math.sqrt(d)) && radius>.3246 && radius<.4014) return 'rings';
    return d>0 && dot>0 ? 'planet' : 'clouds';
  }
  function objectAt(e) {
    const b = $('image').getBoundingClientRect();
    const u = (e.clientX-b.left)/b.width, v = (e.clientY-b.top)/b.height;
    const index=Math.min(w-1,Math.floor(u*w))+Math.min(h-1,Math.floor(v*h))*w;
    const k = $('layer').value==='hull' && !e.shiftKey && front[index] || surface[index];
    const p = parts[k-1];
    return p ? {id:p.ID, part:p} : {id:background(u,v)};
  }
  $('image').onpointermove = e => {
    const tip = $('tooltip');
    if (e.pointerType==='touch'||e.target.closest('button')) { tip.hidden=true;return; }
    const hit = objectAt(e);
    const b = $('image').getBoundingClientRect();
    tip.textContent = byID.get(hit.id).Object;
    tip.hidden = false;
    tip.style.left = Math.max(5,Math.min(e.clientX-b.left+12,b.width-tip.offsetWidth-6))+'px';
    tip.style.top = Math.max(5,Math.min(e.clientY-b.top+15,b.height-tip.offsetHeight-6))+'px';
  };
  $('image').onpointerleave = () => { $('tooltip').hidden=true; };
  $('image').onclick = e => {
    if (e.target.closest('button')) return;
    const hit = objectAt(e);
    choose(hit.id,hit.part);
  };
  $('pins').onclick=() => {
    markers = !markers;
    $('markers').hidden = !markers;
    pressed($('pins'),markers);
  };
  $('layer').onchange = () => { highlight(); save(); };

  function levels(o){
    return {importance:o.Importance,detail:o['Original detail'],verified:o['Verified detail'],
      draftDetail:o['Draft detail /5'],target:o.Target};
  }
  function choose(id, part) {
    selection = byID.get(id);
    plate = items[id]?.plate || 0;
    activePart = part?.['Blender name'] || '';
    update();
    save();
  }
  function update() {
    const o = selection;
    const info = items[o.ID];
    const frame = frames[mood];
    if ($('scene').getAttribute('src')!==frame.file) $('scene').src = frame.file;
    for(const b of $('moods').children) {
      pressed(b,b.dataset.name===mood);
      b.disabled=!frames[b.dataset.name];
      b.title=b.disabled?'No exposure is installed for this assembly at this hour.':'';
    }
    for(const b of $('editions').children) pressed(b, b.dataset.assembly===edition);
    $('full-split').disabled=!comparison().frames[mood];
    $('full-split').title=comparison().frames[mood]?'Compare Original with '+buildTitles[reference()]:'Choose an hour available in both assemblies.';
    $('counts').textContent=buildTitles[edition]+' · '+objects.length+' entries in '+groupNames.length+' groups · '+parts.length+' named Blender objects';
    for(const b of document.querySelectorAll('[data-study]')) pressed(b,b.dataset.study===info?.study);
    $('stage-note').textContent = frame.note;
    highlight();
    $('group-label').textContent = o.Group;
    $('item-name').textContent = o.Object;
    $('role').textContent = o.Role;
    window.SceneLevels.render($('metrics'),levels(o));
    $('review').textContent = {Study:'Study · review pending',Hold:'At target',Accepted:'Accepted',Open:'Below target',Revise:'Needs revision'}[o.Review];
    $('review').dataset.review = o.Review;
    const visualRatings=['User visual /10','Independent visual /10'].filter(k=>o[k]);
    $('visual-score').hidden=!visualRatings.length;
    $('visual-score').replaceChildren(...visualRatings.map(k=>{
      const t=el('span',k.startsWith('User')?'User visual rating':'Independent visual rating');
      t.append(el('b',o[k]+' / 10'));
      return t;
    }));
    const unchanged=o['Fitted here']==='no' && info;
    $('construction').textContent = edition!=='original' ?
      (o['Joint change'] || (unchanged?'Original here. The separate bench study shows the newer fitting. ':'')+o['Original construction']) :
      (info ? 'Study · '+info.change : o['Original construction']);
    $('check').textContent = o['Next check'];
    $('parts-link').textContent = o['Shared with']?'Shared surface':o['Native objects']+(+o['Native objects']===1?' part':' parts');
    const changed=edition!=='original' && !info && o['Joint change'];
    $('evidence').href = changed ? notes() : info ? 'INVESTIGATION.md#'+info.study : '../'+o.Evidence;
    $('evidence').textContent = changed?buildTitles[edition]+' ↗':info?'Findings ↗':o.Evidence.endsWith('.py')?'Source ↗':'Evidence ↗';
    $('status').textContent = '';
    $('related').replaceChildren();
    const family = objects.filter(x => source(x).ID===source(o).ID);
    if (family.length>1) {
      $('related').append(el('span','On this assembly'));
      for(const row of family) {
        const b = button(row.Object,()=>choose(row.ID));
        pressed(b, row.ID===o.ID);
        $('related').append(b);
      }
    }
    const ref=references.get(o.ID);
    $('proof').hidden=!info;
    $('reference').hidden=!ref;
    $('compare-link').hidden=!(info || ref);
    $('later-link').hidden=!trial.observations[o.ID] || !Object.keys(trial.later).length;
    $('compare-link').textContent=info?'Compare study ↓':'Source view ↓';
    if (info) proof();
    if (ref) sourceView(ref,o);
    display();
  }
  function sourceView(ref,o) {
    $('reference-title').textContent=ref.title;
    $('reference-record').href=ref.notes;
    $('reference-look').textContent=ref.look;
    $('reference-caption').textContent=ref.label+' · Shared reference';
    $('reference-file').href=ref.file;
    const img=$('reference-image');
    img.alt=ref.title+' · '+ref.label;
    if(img.getAttribute('src')!==ref.file)img.src=ref.file;
    const frame=frames[mood];
    $('inlet-caption').textContent=[buildTitles[edition],frame.title,o.Object].join(' · ');
    $('reference-crop').replaceChildren(crop(o,frame.file,o.Object+' · '+frame.title));
    $('reference-limits').textContent=ref.limits;
    const links=$('reference-links');
    links.replaceChildren();
    if(ref.study) {
      const params=new URLSearchParams({study:ref.study,a:ref.pair[0],b:ref.pair[1]});
      links.append(link('Open lighting experiment ↗','../index.html#'+params));
    }
    links.append(link('Full source image ↗',ref.file),button('Compare light',()=>lighting(false)));
    if (comparison().frames[mood]) links.append(button('Compare builds',()=>lighting(true)));
  }
  $('reference-crop').onclick=()=>lighting(false);
  function proof() {
    const study = studies[items[selection.ID].study];
    if (!study.views[plate]) plate = 0;
    const v = study.views[plate];
    $('proof-heading').textContent = v.title||study.title;
    $('lesson').textContent = v.lesson;
    $('choices').hidden = study.views.length<2;
    $('choices').replaceChildren(...study.views.map((entry,i)=>{
      const b = button(entry.label,()=>{plate=i;proof();save('compare');});
      pressed(b,plate===i);
      return b;
    }));
    for (const [id,key] of [['before','control'],['after','field']]) {
      const img = $(id).querySelector('img');
      const label=v.labels?.[key]||(key==='field'?'Refinement':'Original');
      $(id).parentNode.querySelector('figcaption').textContent=label;
      $(id).setAttribute('aria-label','Enlarge '+label.toLowerCase());
      img.alt = (v.title||study.title)+' · '+label;
      img.src = v[key];
    }
    $('settings').textContent = v.settings;
    const time=v.key==='reader-source'||v.key.endsWith('-dawn')?'dawn':'day';
    const hour=builds.fitted.frames[time]?time:Object.keys(builds.fitted.frames)[0];
    $('in-place').href='#'+new URLSearchParams({item:selection.ID,edition:'fitted',mood:hour,plate,view:'crops'});
    $('decision').textContent = v.decision;
    window.showTideSections(selection.ID,items[selection.ID].study,key=>{
      choose(key);
      save('measure');
      $('sections').scrollIntoView({block:'nearest'});
      $('section-buttons').querySelector('[aria-pressed=true]')?.focus({preventScroll:true});
    });
  }
  function enlarge(cut) {
    const pair = typeof cut==='number';
    $('viewer-title').textContent = pair ? $('proof-heading').textContent : 'The Tide Gate · '+frames[mood].title;
    $('left').src = pair ? $('before').querySelector('img').src : $('scene').src;
    $('viewport').classList.remove('wide');
    $('viewport').classList.toggle('pair',pair);
    $('before-label').textContent=$('before').parentNode.querySelector('figcaption').textContent;
    $('after-label').textContent=$('after').parentNode.querySelector('figcaption').textContent;
    $('cut').setAttribute('aria-label','Width of '+$('before-label').textContent.toLowerCase()+' in percent');
    $('right').hidden = $('seam').hidden = $('slide').hidden = !pair;
    if(pair) {
      $('right').src = $('after').querySelector('img').src;
      $('cut').value = cut;
      $('cut').oninput();
    }
    $('viewer').showModal();
    if(pair) $('cut').focus();
  }
  $('cut').oninput = () => { $('viewport').style.setProperty('--pos',$('cut').value+'%'); };
  function compareBuilds() {
    if(!comparison().frames[mood]) return;
    $('viewer-title').textContent=frames[mood].title+' · The whole harbour';
    $('viewport').classList.remove('pair');
    $('viewport').classList.add('wide');
    $('before-label').textContent='Original';
    $('after-label').textContent=buildTitles[reference()];
    $('cut').setAttribute('aria-label','Width of original in percent');
    $('left').src=reviews.frames[mood].file;
    $('right').src=comparison().frames[mood].file;
    $('right').hidden=$('seam').hidden=$('slide').hidden=false;
    $('cut').value=50;
    $('cut').oninput();
    if(!$('viewer').open) $('viewer').showModal();
    $('cut').focus();
  }
  $('full-split').onclick=compareBuilds;
  for(const b of $('editions').children) b.onclick=()=>{
    assembly(b.dataset.assembly);page=0;update();save();
  };
  $('split').onclick = () => enlarge(50);
  $('before').onclick = () => enlarge(100);
  $('after').onclick = () => enlarge(0);
  $('expand').onclick = () => enlarge();
  // Reframe the existing exposures in the browser. The original, full-sized
  // image is the only source. No reconstruction, grade or extra render.
  function windowOn(o) {
    const [x,y,a,b]=region(o);
    const width=Math.min(896,Math.max(189,1.48*a,1.48*b*4/3));
    const height=width>672?504:width*.75;
    return {width,height,left:Math.min(896-width,Math.max(0,x-width/2)),
      top:Math.min(504-height,Math.max(0,y-height/2))};
  }
  function crop(o,file,alt) {
    const rect=windowOn(o);
    const screen=el('span',undefined,'frame-window');
    const img=el('img');
    img.src=file;img.alt=alt;
    screen.style.aspectRatio=rect.width+'/'+rect.height;
    Object.assign(img.style,{width:89600/rect.width+'%', height:50400/rect.height+'%',
      top:-100*rect.top/rect.height+'%',left:-100*rect.left/rect.width+'%'});
    screen.append(img);
    return screen;
  }
  function lighting(pair=false) {
    const o=selection;
    const other=reference(), opponent=builds[other];
    const k=opponent.frames[mood]?mood:Object.keys(opponent.frames)[0];
    const compare=pair && !!opponent.frames[k];
    $('lights-title').textContent=o.Object+' · '+(compare?reviews.frames[k].title:buildTitles[edition]);
    $('lights-intro').textContent=compare ?
      'The camera stays fixed. Several assemblies and the atmosphere change together. Select a crop to inspect that build.' :
      'Same area in three source images. Day has no local lights. The lamps are on at dawn and night. Select an image to return to the inlet at that hour.';
    $('watch').replaceChildren();
    $('watch').classList.toggle('build-pair',compare);
    $('light-versions').textContent='Compare builds · '+reviews.frames[k].title;
    $('light-hours').textContent=lightingNames[edition];
    $('light-later').hidden=!Object.keys(trial.later).length;
    $('later-choice').hidden=true;
    pressed($('light-later'),false);
    pressed($('light-versions'),compare);
    pressed($('light-hours'),!compare);
    function add(build, time, text) {
      const f=builds[build].frames[time];
      const b=button('',()=>{
        $('lights').close();assembly(build);mood=time;update();save();
      });
      b.append(crop(o,f.file,o.Object+' · '+text),el('span',text));
      pressed(b,edition===build && time===mood);
      $('watch').append(b);
    }
    if(compare) {
      add('original',k,'Original');
      add(other,k,buildTitles[other]);
    }else{
      for(const hour of ['dawn','day','night']) if(frames[hour]) add(edition,hour,frames[hour].title);
    }
    const change=opponent.objects.find(entry=>entry.ID===o.ID)['Joint change'];
    $('light-check').textContent=compare ?
      change || (items[o.ID]?'Both inlet views show the original hardware here. Open Compare study for the later fitting.':o['Next check']) :
      o['Next check'];
    const group=native(o).map(p=>p['Light group']).find(v=>v && v!=='Natural');
    const selected=mood==='day'?'night':mood;
    const desk='../index.html#view=harbour&mood=';
    $('light-links').replaceChildren(link('Lighting lab ↗',desk+(compare?k:mood)));
    if(group) $('light-links').append(link('Isolate '+group+' at '+selected+' ↗',
      desk+selected+'&lights='+encodeURIComponent(group)+'&base=0&solo=1'));
    if(compare || edition!=='original') $('light-links').prepend(link(buildTitles[other]+' notes ↗',notes()));
    if(references.has(o.ID)){
      const u=new URL(permalink());
      u.hash+='&view=source';
      const ref=link('Source view ↓',u.href);
      ref.onclick=e=>{e.preventDefault();$('lights').close();$('compare-link').click();};
      $('light-links').append(ref);
    }
    if(!references.has(o.ID) && !o.Evidence.endsWith('.py')) $('light-links').append(link('Source study ↗','../'+o.Evidence));
    if(!$('lights').open) $('lights').showModal();
  }
  function laterView(time=mood){
    if(!Object.keys(trial.later).length)return;
    const k=trial.later[time]?time:Object.keys(trial.later)[0];
    const f=trial.later[k], o=selection;
    // Keep the 258-object experiment separate. It has a different sky and
    // geometry and is never offered as the interactive map for another build.
    $('light-later').hidden=false;
    $('light-hours').textContent=lightingNames[edition];
    $('light-versions').textContent='Compare builds · '+frames[mood].title;
    for(const b of $('light-choice').children)pressed(b,b.id==='light-later');
    $('later-choice').hidden=Object.keys(trial.later).length<2;
    $('later-choice').replaceChildren(...Object.entries(trial.later).map(([time,entry])=>{
      const b=button(entry.title,()=>laterView(time));pressed(b,time===k);return b;
    }));
    $('lights-title').textContent=o.Object+' · '+f.title;
    const newest=builds.fitted.frames[k];
    $('lights-intro').textContent=(newest?
      'Six fittings in the joint study. The landing adds the cleat and fenders. The fitted harbour adds the work lamp and its enclosed mantle. ':
      'The later trial adds the cleat and fenders. The work lamp is original in both. ')+
      'The camera stays fixed. The air, sky and other assemblies also change. Open a crop for the full frame.';
    $('watch').replaceChildren();
    $('watch').classList.toggle('build-pair',!newest);
    const sequence=[['Joint study · '+trial.active.objects+' objects',trial.frames[k]],
                    ['Landing · '+f.objects+' objects',f]];
    if(newest)sequence.push(['Fitted harbour · '+builds.fitted.active.objects+' objects',newest]);
    for(const [label,frame] of sequence){
      const a=link('',frame.file);
      a.append(crop(o,frame.file,o.Object+' · '+label),el('span',label+' ↗'));
      $('watch').append(a);
    }
    const note=newest && builds.fitted.objects.find(x=>x.ID===o.ID)['Joint change'];
    $('light-check').textContent=items[o.ID]?.study==='reader' && note ? note :
      trial.observations[o.ID]||note||o['Next check'];
    $('light-links').replaceChildren(link('Trial notes ↗','joint/README.md#later-trial'),
      link('Geometry checks ↗','joint/landing.json'));
    if(newest)$('light-links').prepend(button('Inspect all eight →',()=>{
      $('lights').close();assembly('fitted');mood=k;page=0;update();save();window.scrollTo(0,0);
    }));
    if(items[o.ID])$('light-links').append(button('Compare study ↓',()=>{
      $('lights').close();$('compare-link').click();
    }));
    if(!$('lights').open)$('lights').showModal();
  }
  $('light-later').onclick=$('later-link').onclick=()=>laterView();
  $('three').onclick=()=>lighting(false);
  $('light-hours').onclick=()=>lighting(false);
  $('light-versions').onclick=()=>lighting(true);
  $('compare-link').onclick = () => {
    const study = !$('proof').hidden;
    save(study?'compare':'source');
    $(study?'proof':'reference').scrollIntoView();
  };
  $('browse').onclick = e => { e.preventDefault(); save('table'); $('inventory').scrollIntoView(); };
  $('scores').onclick = () => $('about').showModal();
  $('copy').onclick = async () => {
    const u = new URL(permalink(window.scrollY>=$('proof').offsetTop-80 && !$('proof').hidden));
    if(!$('reference').hidden && window.scrollY>=$('reference').offsetTop-90)u.hash+='&view=source';
    if(!$('sections').hidden && !$('proof').hidden && $('sections').open &&
       original.sections[selection.ID] && window.scrollY>=$('sections').offsetTop-100){
      const params=new URLSearchParams(u.hash.slice(1));params.set('view','measure');u.hash=params.toString();
    }
    const path=u.href;
    try { await navigator.clipboard.writeText(path); $('status').textContent='Link copied'; }
    catch {
      const input=el('input'); input.value=path; input.readOnly=true;
      $('detail-title').textContent='Link to this selection';
      $('detail-body').replaceChildren(input);
      $('detail').showModal();input.select();
    }
  };
  $('parts-link').onclick = () => {
    const o=selection, root=source(o);
    const body=$('detail-body');
    $('detail-title').textContent=o.Object;
    body.replaceChildren(el('p',o['Joint change'] || o['Original construction']),el('p',o.Quantity+' · '+o.Group));
    if(edition!=='original') body.append(link(buildTitles[edition]+' · ',notes()));
    body.append(link(o.Source,'../'+o.Source.split('#')[0]));
    if (o.Evidence!==o.Source.split('#')[0]) body.append(el('span',' · '),link('Original evidence','../'+o.Evidence));
    if(root!==o) body.append(el('p','Shares a surface with '+root.Object+'.'));
    if(root['Shared with']==='World') body.append(el('p','This feature belongs to the world shader.'));
    const list=el('ul');
    for(const p of native(o)) {
      const li=el('li');
      const b=button(p['Blender name'],()=>{$('detail').close();choose(p.ID,p);});
      const k=parts.indexOf(p)+1, exterior=clear.has(k);
      const n=exterior ? front.reduce((count,val)=>count+(val===k),0) : p['Pick samples'];
      li.append(b,el('small',p.Type+' · '+p['Mesh faces']+' faces · '+n+(exterior?' outer hits':' through hits')),
                el('small',p.Materials || p.Collection));
      list.append(li);
    }
    body.append(list);
    $('detail').showModal();
  };

  const value = (o, k) => o[k] || '';
  const rowOf = row => byID.get(row.ID);
  const gap = o => window.SceneLevels.detailGap(levels(o))>0;
  const filters = {
    focal:o=>+o.Importance===5, priority:o=>+o.Importance>=4 && gap(o),
    gap, study:o=>o.Review==='Study', hold:o=>!gap(o), shared:o=>!!o['Shared with']
  };
  const names = {objects:['Object','Group','Quantity'],parts:['Blender name','Object','Type']};
  const cols = () => [...names[mode],'Importance','Original detail','Verified detail','Draft detail /5','Target','Review'];
  const labels = {'Original detail':'Original','Verified detail':'Verified','Draft detail /5':'Draft','Blender name':'Blender part'};
  function display() {
    const query = $('query').value.trim().toLowerCase().split(/\s+/);
    const group = $('section').value, test = filters[$('filter').value];
    const entries = mode==='parts'?parts:objects;
    filtered = entries.filter(row=>{
      const o=rowOf(row);
      if ((group && o.Group!==group) || (test && !test(o))) return false;
      const fields=mode==='objects' ? [...Object.values(o),...native(o).flatMap(p=>[p['Blender name'],p.Materials])] :
        [o.Object,o.Group,...Object.values(row)];
      const text=fields.join(' ').toLowerCase();
      return query.every(q=>text.includes(q));
    });
    function field(entry,k) { return value(entry,k)||value(rowOf(entry),k); }
    if(sortKey) filtered.sort((a,b)=>{
      const x=field(a,sortKey),y=field(b,sortKey);
      if(!x || !y) return Number(!x)-Number(!y);
      return direction*x.localeCompare(y,'en',{numeric:true});
    });
    const max=Math.max(0,Math.ceil(filtered.length/count)-1);
    page=Math.min(page,max);
    $('columns').replaceChildren(...cols().map(k=>{
      const cell=el('th');
      cell.scope='col';
      const b=button(labels[k]||k,()=>{
        direction=sortKey===k ? -direction : (['Importance','Target','Original detail','Verified detail','Draft detail /5'].includes(k)?-1:1);
        sortKey=k;page=0;display();save('table');
        $('columns').children[cols().indexOf(k)].firstChild.focus({preventScroll:true});
      });
      if(sortKey===k) cell.setAttribute('aria-sort',direction===1?'ascending':'descending');
      cell.append(b);
      return cell;
    }));
    $('filtered').textContent=filtered.length+' of '+entries.length+' '+mode+' · '+
      filtered.filter(row=>filters.priority(rowOf(row))).length+' important entries below target';
    const rendered = filtered.slice(page*count,page*count+count).map(row=>{
      const o=rowOf(row);
      const tr=el('tr');
      tr.classList.toggle('current',row.ID===selection.ID &&
        (mode==='objects'||!activePart||activePart===row['Blender name']));
      tr.onclick=()=>{
        choose(row.ID, mode==='parts'?row:null);
        $('top').scrollIntoView();
        $('item-name').tabIndex=-1;
        $('item-name').focus({preventScroll:true});
      };
      cols().forEach((key,i)=>{
        const cell=el('td');
        if (i>=3 && i<=7) cell.dataset.label=labels[key]||key;
        if(!i) {
          const b=el('button',field(row,key));b.type='button';
          cell.append(b);
          if(mode==='parts') cell.append(el('small',row.Materials.split(' | ')[0]||row.Collection));
          else cell.append(el('small',o['Shared with']?'Shared surface':o['Native objects']+(+o['Native objects']===1?' part':' parts')));
        } else if(key==='Review') {
          const tag=el('span',o.Review,'tag');tag.dataset.review=o.Review;cell.append(tag);
        } else if(i>=3&&i<=7)cell.textContent=window.SceneLevels.score(field(row,key));
        else cell.textContent=field(row,key) || '—';
        tr.append(cell);
      });
      return tr;
    });
    $('rows').replaceChildren(...rendered);
    $('pages').textContent=filtered.length?'Page '+(page+1)+' of '+(max+1):'No matches. Clear filters to see all entries.';
    $('prev').disabled=page===0;
    $('next').disabled=page>=max;
    $('download').disabled=!filtered.length;
    for(const b of document.querySelectorAll('[data-mode]')) pressed(b,b.dataset.mode===mode);
  }
  function reset() {
    $('query').value=$('filter').value=$('section').value=sortKey='';
    page=0;
    display();
  }
  $('row-link').onclick=()=>{
    mode='objects';$('filter').querySelector('[value=shared]').disabled=false;reset();
    page=Math.floor(objects.indexOf(selection)/count);display();save('table');
    const row=$('rows').querySelector('.current');
    row.scrollIntoView({block:'center'});
    row.querySelector('button').focus({preventScroll:true});
  };
  $('reset').onclick=()=>{reset();save('table');};
  $('prev').onclick=()=>{page--;display();save('table');$('inventory').scrollIntoView();};
  $('next').onclick=()=>{page++;display();save('table');$('inventory').scrollIntoView();};
  for(const name of groupNames) $('section').append(new Option(name,name));
  for(const input of ['query','section','filter']) $(input).oninput=()=>{page=0;display();save('table');};
  for(const b of document.querySelectorAll('[data-mode]')) b.onclick=()=>{
    mode=b.dataset.mode;page=0;sortKey='';
    if(mode==='parts' && $('filter').value==='shared') $('filter').value='';
    $('filter').querySelector('[value=shared]').disabled=mode==='parts';display();save('table');
  };
  $('download').onclick=()=>{
    const quote=s=>'"'+String(s).replaceAll('"','""')+'"';
    const rows=mode==='objects'?filtered:filtered.map(row=>({...row, ...Object.fromEntries(
      cols().filter(k=>!(k in row)).map(k=>[k,rowOf(row)[k]]))}));
    const header=Object.keys(rows[0]);
    const csv=[header,...rows.map(row=>header.map(k=>row[k]))].map(row=>row.map(quote).join(',')).join('\r\n');
    const a=link('',URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'})));
    a.download='Tide-Gate-'+mode+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);
  };
  for (const [k,v] of Object.entries(frames)) {
    const b=button(v.title,()=>{mood=k;update();save();});
    b.dataset.name=k;
    $('moods').append(b);
  }
  const shortcuts=document.querySelector('.switcher');
  shortcuts.style.setProperty('--n',associations.length);
  associations.forEach(([key,s],i)=>{
    const chooseStudy=()=>choose(key);
    const number=String(i+1).padStart(2,'0');
    const b=button(s.label,chooseStudy);
    b.prepend(el('span',number));
    b.dataset.study=key;
    shortcuts.append(b);
    const pin=button(number,chooseStudy);
    pin.className='pin';
    pin.dataset.study=key;
    pin.setAttribute('aria-label','Inspect '+s.label);
    pin.style.setProperty('--x',s.pin[0]+'%');
    pin.style.setProperty('--y',s.pin[1]+'%');
    $('markers').append(pin);
  });
  window.addEventListener('hashchange',readHash);
  update();
  readHash();
})();
