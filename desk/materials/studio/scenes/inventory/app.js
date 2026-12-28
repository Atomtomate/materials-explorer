(()=>{
  'use strict';
  const R=StarGlassRegister, P=StarGlassPick, M=Observatory;
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  const escape=v=>String(v??'').replace(/[<>"'&]/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const original=StarGlassMap(R,P);
  const reviewed=R.reviews.edition&&window.StarGlassRevisedPick&&StarGlassData.assignments&&
    (!R.reviews.edition.geometrySHA256||R.reviews.edition.geometrySHA256===StarGlassRevisedPick.geometrySHA256)
    ?StarGlassMap(R,StarGlassRevisedPick,StarGlassData.assignments):null;
  const byOriginal=new Map(reviewed?.items.filter(n=>n.originalName).map(n=>[n.originalName,n]));
  const atelier=StarGlassAtelierLayer(window.StarGlassAtelierRoom,R);
  const observatory=StarGlassAtelierLayer(window.StarGlassObservatoryRoom,R,'observatory');
  const currentPrint=observatory||atelier;
  const isPrint=source=>!!source?.edition;
  const label=source=>source.title||(source.revised?'Revised':'Original');
  const layers={original,studies:reviewed,atelier,observatory};
  const hasDrafts=R.rows.some(row=>row.draftDetail!=null);
  let layer=original,edition='original',cut=50;
  const registry=()=>isPrint(layer)?layer:R;
  const lastPart=new Map();
  const fmt=n=>n.toLocaleString('en-US');
  const controls={query:$('#query'),section:$('#section'),filter:$('#filter')};
  const pageSize=36;
  const collator=new Intl.Collator('en',{numeric:true});
  const mask=$('#mask').getContext('2d');
  const image=$('#image'), large=$('#large'), big=$('#large-image');
  const revisedFrame=$('#revised-frame');
  const itemControls=$$('[data-item]');
  const frame=$('#scene'), tooltip=$('#tooltip');
  let active=R.get('star-glass'),part=null,room=M.create(),originalHash='';
  const inspection=window.StarGlassZoom?.(StarGlassData.zoom,R.reviews.studies,
    ()=>({study:active.study,time:room.mood.time}),remember);
  let savedHash;
  const methods=window.StarGlassMethods?.(()=>{
    // A native disclosure can fire toggle after navigation, before hashchange.
    if(location.hash===savedHash)remember();
  });
  let mode='objects',page=0,sort='',descending=false,filtered=[],hover=null,ticket=0,notification;
  let displayedRoom=null;
  const alphabet=new Map(R.reviews.studies.map((s,i)=>[s.id,i]));
  const rank=r=>alphabet.get(r.id)??(50-r.importance);
  const lists=new Map();
  for(const source of Object.values(layers).filter(Boolean)){
    const objects=(source.rows||R.rows).map(row=>({row,name:R.identity(row,source).name,terms:terms(source,row)}))
      .sort((a,b)=>rank(a.row)-rank(b.row));
    const parts=source.items.map(node=>{
      const row=source.owning(node.name);
      return {row,node,name:node.name,terms:terms(source,row,node)};
    });
    lists.set(source,{objects,parts});
  }
  const val=(el,value)=>{el.textContent=value;};
  const text=(s,value)=>val($(s),value);
  const setPressed=(button,on)=>button.setAttribute('aria-pressed',String(!!on));
  const chip=s=>'<span class="tag" data-review="'+escape(s)+'">'+escape(s)+'</span>';
  function identity(node){
    return [node.name,node.type,node.material,node.componentId,node.partId,node.pieceId,node.slotId,
      node.jointId,node.parent,node.originalName,node.collection,node.lightData];
  }
  function terms(source,row,node){
    const names=isPrint(source)?surfaceNames(row,source):source.parts(row);
    const members=node?identity(node):names.flatMap(name=>identity(source.node(name)));
    return [row.id,row.name,row.group,row.role,row.revisedIdentity?.name,row.revisedIdentity?.role,
      row.evidence,isPrint(source)?row.status:'',...members].join(' ').toLowerCase();
  }
  // Several marks that were separate meshes are printed onto a leaf in the
  // revised atlas. Point to their supporting surface without inventing parts.
  function shared(row,source=layer){
    return source.shared(row);
  }
  function surfaceNames(row,source){
    return source.shared(row)?.parts||source.parts(row);
  }
  function announce(s){
    clearTimeout(notification);
    text('#status',s);
    notification=setTimeout(()=>text('#status',''),4200);
  }
  function moodURL(){
    const view=new URLSearchParams(originalHash);
    view.set('time',room.mood.time);
    if(room.mood.lamp!=='auto')view.set('lamp',room.mood.lamp);else view.delete('lamp');
    if(room.locks.length)view.set('lock',room.locks.map(k=>k.slice(5)).join(','));else view.delete('lock');
    return '../index.html#'+view.toString().replaceAll('%3A',':').replaceAll('%2C',',');
  }
  function remember(){
    const hash=new URLSearchParams({item:active.id});
    if(reviewed||currentPrint){
      hash.set('edition',edition);
      if(edition==='split')hash.set('source',layer.revised?'studies':'original');
      if(edition==='split'||cut!==50)hash.set('cut',cut);
    }
    if(part)hash.set('part',part.name);
    if(mode==='parts')hash.set('mode','parts');
    if(originalHash||room.mood.time!=='06:15')hash.set('time',room.mood.time);
    if(originalHash||room.mood.lamp!=='auto')hash.set('lamp',room.mood.lamp);
    if(room.locks.length)hash.set('lock',room.locks.map(k=>k.slice(5)).join(','));
    if(originalHash)hash.set('mood',originalHash);
    for(const [k,c] of Object.entries(controls))if(c.value)hash.set(k,c.value);
    if(sort){hash.set('sort',sort);if(descending)hash.set('desc','1');}
    if(page)hash.set('page',page+1);
    methods?.save(hash);
    inspection?.save(hash);
    history.replaceState(null,'','#'+hash.toString().replaceAll('%3A',':'));
    savedHash=location.hash;
    // A related object can be explored at any review stage. studyPath is
    // reserved for accepted evidence and must not control navigation.
    const study=R.study(active.study||active.anchor);
    const target='/index.html?register='+encodeURIComponent(savedHash.slice(1));
    if(study)$('#study-link').setAttribute('href','../studies/'+study.path+target);
    const trial=$('#method-experiment');
    if(active.study&&study?.experiment)
      trial.setAttribute('href','../studies/'+study.path+'/'+study.experiment.path+target);
    else trial.removeAttribute('href');
    const mood=moodURL();
    for(const a of [$('#mood'),$('#room'),...document.querySelectorAll('#mx-primary [data-mx-to="scenes"]')])a.href=mood;
    for(const a of document.querySelectorAll('#mx-sections [data-mx-to="lighting"]'))
      a.href='../lighting/index.html#'+new URLSearchParams({mood:mood.split('#')[1]});
  }
  function restore(event){
    const args=new URLSearchParams(location.hash.slice(1));
    // A pasted link can change rooms while a different part list is open.
    if($('#detail').open)$('#detail').close();
    if(large.open)large.close();
    hover=null;
    tooltip.hidden=true;
    originalHash=args.get('mood')||'';
    const mood=new URLSearchParams(originalHash);
    const linked=args.get('edition');
    const fromOriginal=originalHash||original.node(args.get('part'));
    // Open the current painting from Mood. Keep explicit links to older prints
    // and to the studio studies on their own maps.
    const incoming=originalHash&&!args.has('edition')&&!args.has('part')&&!args.has('method')&&!args.has('zoom');
    edition=incoming&&currentPrint?currentPrint.edition:
      linked==='observatory'&&observatory?'observatory':linked==='atelier'&&atelier?'atelier':
      !reviewed?'original':['original','studies','split'].includes(linked)?linked:
      fromOriginal?'original':'studies';
    cut=Number(args.get('cut')??50);
    if(!Number.isInteger(cut)||cut<0||cut>100)cut=50;
    layer=edition==='split'?(args.get('source')==='original'?original:reviewed):layers[edition];
    lastPart.clear();
    configureRoom();
    const linkedItem=registry().get(args.get('item'));
    active=linkedItem||registry().get('star-glass');
    part=layer.node(args.get('part'))||null;
    if(part)active=layer.owning(part.name);
    mode=args.get('mode')==='parts'?'parts':'objects';
    let invalid=false;
    try{
      const data=M.create(args.get('time')??mood.get('time')??'06:15',args.get('lamp')??mood.get('lamp')??'auto');
      const lock=args.get('lock')??mood.get('lock');
      if(lock)data.locks=lock.split(',').map(k=>'mood.'+k);
      room=M.parse(data);
    }catch{room=M.create();originalHash='';invalid=true;}
    for(const [k,c] of Object.entries(controls)){
      c.value=args.get(k)||'';
      if(c.selectedIndex===-1||c.selectedOptions?.[0]?.disabled)c.selectedIndex=0;
    }
    const key=args.get('sort');
    sort=$$('[data-sort]').some(btn=>btn.dataset.sort===key)?key:'';
    if(sort==='draftDetail'&&!hasDrafts)sort='verified';
    if(isPrint(layer)&&['verified','draftDetail'].includes(sort))sort='detail';
    descending=args.get('desc')==='1';
    page=Math.max(0,parseInt(args.get('page'),10)-1||0);
    loadRoom();
    const unknown=args.has('item')&&!linkedItem&&!part;
    selection(args.has('method')?(unknown?'':args.get('method')):undefined);
    inspection?.restore(isPrint(layer)?new URLSearchParams():args);
    refresh();
    if(!args.has('method')&&!args.has('zoom')&&!unknown){
      if(args.get('card')==='1')focusCard();
      // Following an item link while the table is scrolled reuses this
      // document. Bring the room back into view just like a fresh visit.
      else if(event?.type==='hashchange'&&args.has('item'))window.scrollTo(0,0);
    }
    if(invalid)announce('Showing first light. The linked settings were invalid.');
  }
  function frameURL(source,key){
    if(isPrint(source))return '../'+source.edition+'/'+key+'.webp';
    return '../'+(source.revised?'edition/':'')+'frames/'+key+'.webp';
  }
  function preload(source,key){
    return new Promise((resolve,reject)=>{
      const img=new Image();
      img.onload=()=>resolve(img);
      img.onerror=()=>reject(source);
      img.src=frameURL(source,key);
    });
  }
  function loadRoom(){
    const here=M.resolve(room), key=here.frame, n=++ticket;
    $('#time').value=room.mood.time;
    $('#lamp').value=room.mood.lamp;
    for(const [selector,field] of [['#time','mood.time'],['#lamp','mood.lamp']]){
      const locked=room.locks.includes(field);
      $(selector).disabled=locked;
      $(selector).title=locked?'Locked in Mood. Return there to unlock.':'';
    }
    $('#lamp option[value=auto]').textContent='Auto · '+(M.entries[here.index].lamp?'On':'Off');
    for(const button of $$('[data-edition]'))setPressed(button,button.dataset.edition===edition);
    image.setAttribute('aria-busy','true');
    $('#expand').disabled=true;
    const camera=layer.edition||'study';
    image.classList.toggle('changing-room',frame.dataset.camera!==camera);
    const sources=isPrint(layer)?[layer]:edition==='original'?[original]:[original,reviewed];
    Promise.all(sources.map(source=>preload(source,key))).then(([base,next])=>{
      if(n!==ticket)return;
      displayedRoom=room;
      frame.src=base.src;
      frame.dataset.camera=camera;
      big.style.setProperty('--native-width',base.naturalWidth+'px');
      image.classList.remove('changing-room');
      if(next)revisedFrame.src=next.src;
      revisedFrame.hidden=!next;
      frame.alt=(isPrint(layer)?label(layer)+' painting':'The original Star Glass observatory')+
        ' at '+room.mood.time+' with the reading lamp '+(here.rig.reading.on?'on.':'off.');
      frame.setAttribute('aria-hidden',String(edition==='studies'));
      revisedFrame.alt='Revised Star Glass observatory at '+room.mood.time+' with the reading lamp '+(here.rig.reading.on?'on.':'off.');
      image.setAttribute('aria-busy','false');
      $('#expand').disabled=false;
      if(!isPrint(layer))methods?.updateFrames(here.frame,room);
      updateCut();
      if(large.open)largeView();
    },missing=>{
      if(n!==ticket)return;
      if(isPrint(missing)||missing.revised){
        switchEdition('original');
        announce('The '+label(missing)+' frame is unavailable. Showing the original for this time.');
        return;
      }
      if(displayedRoom&&M.resolve(displayedRoom).frame!==key){
        room=displayedRoom;
        loadRoom();
      }else if(key!=='0615-off'){
        room=M.create();
        loadRoom();
      }else image.setAttribute('aria-busy','false');
      remember();
      announce('This frame is unavailable. Check the room files.');
    });
  }
  function changeRoom(){
    try{
      room=M.patch(room,{'mood.time':$('#time').value,'mood.lamp':$('#lamp').value});
      text('#status','');
    }catch{
      announce('A Mood lock protects this setting. Unlock it in Mood first.');
    }
    loadRoom();
    remember();
  }
  function updateCut(){
    const split=edition==='split',pct=(split?cut:edition==='studies'?0:100)+'%';
    for(const root of [image,big])root.style.setProperty('--split',pct);
    for(const selector of ['#compare','#large-split','#large-image .rule'])$(selector).hidden=!split;
    for(const input of [$('#divider'),$('#large-divider')]){
      input.value=cut;
      input.setAttribute('aria-valuetext',cut+'% original, '+(100-cut)+'% revised');
    }
    resizeLabels();
    leave();
  }
  function resizeLabels(){
    const captions=$$('#compare span');
    captions[0].hidden=cut*image.clientWidth/100<86;
    captions[1].hidden=(100-cut)*image.clientWidth/100<86;
  }
  function moveDivider(e){
    cut=e.target.valueAsNumber;
    updateCut();
    remember();
  }
  function counterpart(node,source){
    if(!node)return null;
    const paired=source.revised?byOriginal.get(node.name):source.node(node.originalName);
    if(paired&&source.owning(paired.name)===active)return paired;
    const previous=lastPart.get(source);
    if(previous&&source.owning(previous.name)===active)return previous;
    const exact=source.node(node.name);
    if(exact&&source.owning(node.name)===active)return exact;
    // At most a corresponding surface in the same logical item can take over.
    // In particular a sheet carrying many marks is not an individual mark.
    const surface=node.sample&&source.pick(...node.sample);
    if(surface&&source.owning(surface.name)===active)return surface;
    const choices=source.parts(active);
    return choices.length===1?source.node(choices[0]):null;
  }
  function swapLayer(source){
    if(source===layer)return;
    if(part)lastPart.set(layer,part);
    part=part?counterpart(part,source):lastPart.get(source)||null;
    layer=source;
    if(part&&layer.owning(part.name)!==active)part=null;
  }
  function configureRoom(){
    const staged=isPrint(layer);
    const group=controls.section.value;
    controls.section.length=1;
    for(const name of registry().groups)controls.section.add(new Option(name,name,false,name===group));
    for(const key of ['accepted','revise']){
      const option=$('#filter option[value='+key+']');
      option.hidden=option.disabled=staged||(key==='revise'&&!R.rows.some(row=>row.status==='Revise'));
      if(option.disabled&&option.selected)controls.filter.value='';
    }
    if(staged&&['verified','draftDetail'].includes(sort))sort='detail';
    document.body.classList.toggle('atelier',staged);
    $('#atelier-note').hidden=!staged;
    if(staged)text('#atelier-note',label(layer)+' scores are provisional. Painted edges can differ from the surfaces you select.');
    $('#verified-csv').hidden=staged||!reviewed;
    const prefix=staged?layer.folder+'/':'';
    $('.full-csv').href=prefix+'objects.csv';
    $('#parts-csv').href=prefix+'parts.csv';
    text('#parts-csv',staged?label(layer)+' parts · CSV':'Original parts · CSV');
    $('#room-log').href=prefix+'README.md';
    text('#room-log',staged?label(layer)+' notes':'Review log');
    text('#counts',staged?fmt(layer.rows.length)+' entries in '+layer.groups.length+' groups · '+
      fmt(layer.items.length)+' '+label(layer)+' objects · '+layer.rows.filter(r=>r.status==='Absent').length+' absent roles':
      fmt(R.count.rows)+' entries in '+R.count.groups+' groups · '+
      fmt(R.count.parts)+' original Blender objects'+(reviewed?' · '+fmt(reviewed.items.length)+' revised':'')+
      ' · '+R.count.effects+' procedural details');
    text('[data-sort=detail]',staged?'Detail':'Original');
    text('[data-sort=status]',staged?'Status':'Review');
    $('[data-sort=verified]').parentElement.hidden=staged;
    $('[data-sort=draftDetail]').parentElement.hidden=staged||!hasDrafts;
    $('#inventory table').classList.toggle('with-drafts',!staged&&hasDrafts);
    for(const canvas of [mask.canvas,$('#large-mask')]){
      canvas.width=staged?layer.width:P.width;
      canvas.height=staged?layer.height:P.height;
    }
    for(const pin of $$('.pin')){
      const sample=staged&&layer.marker(pin.dataset.item);
      pin.hidden=staged&&!sample;
      if(sample){
        pin.style.setProperty('--stage-x',sample[0]*100+'%');
        pin.style.setProperty('--stage-y',sample[1]*100+'%');
      }
    }
  }
  function switchEdition(next){
    if(edition===next||!(next==='split'?reviewed:layers[next]))return;
    let unmatched;
    if(isPrint(layer)||isPrint(layers[next])){
      // Only a semantic role can cross cameras. A similarly named part may
      // be an entirely different mesh, and samples belong to the old map.
      layer=next==='split'?reviewed:layers[next];
      part=null;
      lastPart.clear();
      const equivalent=registry().get(active.id);
      if(!equivalent)unmatched=active.name;
      active=equivalent||registry().get('star-glass');
      configureRoom();
    }else if(next!=='split')swapLayer(layers[next]);
    edition=next;
    leave();
    loadRoom();
    selection();
    refresh(true);
    if(unmatched)announce(unmatched+' has no counterpart in '+label(layer)+'. Showing '+active.name+'.');
  }
  function updateLargeLabel(){
    const name=part?.name||R.identity(active,layer).name;
    text('#large-label',label(layer)+' · '+room.mood.time+' · '+name);
    const link=$('#full-frame');
    link.href=layer.revised?revisedFrame.src:frame.src;
    link.setAttribute('aria-label','Open '+label(layer).toLowerCase()+' WebP in a new tab');
  }
  function actualSize(on){
    large.classList.toggle('actual',on);
    setPressed($('#actual'),on);
    text('#actual',on?'Fit to window':'Actual size');
    const viewport=$('#large-viewport');
    viewport.tabIndex=on?0:-1;
    const focus=part||surfaceNames(active,layer).map(name=>layer.node(name))
      .sort((a,b)=>b.visible-a.visible)[0];
    const [x,y]=focus?.sample||[.5,.5];
    viewport.scrollLeft=on?x*big.clientWidth-viewport.clientWidth/2:0;
    viewport.scrollTop=on?y*big.clientHeight-viewport.clientHeight/2:0;
  }
  function largeView(){
    $('#large-original').src=frame.src;
    $('#large-original').alt=frame.alt;
    $('#large-original').setAttribute('aria-hidden',String(edition==='studies'));
    $('#large-revised').hidden=revisedFrame.hidden;
    if(!revisedFrame.hidden)$('#large-revised').src=revisedFrame.src;
    updateLargeLabel();
    if(!large.open)large.showModal();
    actualSize(false);
    updateCut();
  }

  const {detailGap,score}=window.SceneLevels;
  function showMask(which,exact=null,source=layer){
    const {width,height}=mask.canvas;
    mask.clearRect(0,0,width,height);
    const zoom=$('#large-mask').getContext('2d');
    if(large.open)zoom.clearRect(0,0,width,height);
    if(!which||image.classList.contains('changing-room')||$('#markers').hidden||(!hover&&which.primary&&!exact))return;
    const ids=exact?[exact]:which.primary?source.assembly(which):surfaceNames(which,source);
    const contexts=large.open?[mask,zoom]:[mask];
    // Clip whole samples by centre to keep the opposite half free of alpha.
    // The CSS edge also prevents interpolation across the divider when scaled.
    const xCut=Math.round(P.width*cut/100);
    for(const ctx of contexts){
      ctx.canvas.style.clipPath=edition==='split'?
        (source.revised?'inset(0 0 0 '+cut+'%)':'inset(0 '+(100-cut)+'% 0 0)'):'none';
      ctx.save();
      if(edition==='split'){
        ctx.beginPath();
        ctx.rect(source.revised?xCut:0,0,source.revised?P.width-xCut:xCut,P.height);
        ctx.clip();
      }
      ctx.fillStyle='rgba(255,215,132,.22)';
      source.segments(ids,(x,y,w)=>ctx.fillRect(x,y,w,1));
      ctx.restore();
    }
  }
  function selection(method){
    const guide=R.study(active.study);
    const {name,role}=R.identity(active,layer);
    const staged=isPrint(layer), absent=active.status==='Absent';
    inspection?.selection();
    const count=surfaceNames(active,layer).length;
    for(const b of itemControls)setPressed(b,(active.study||active.anchor)===b.dataset.item);
    text('#group-label',(reviewed||currentPrint?label(layer)+' · ':'')+(part?name:active.group));
    text('#item-name',part?.name||name);
    text('#method-return','Back to '+(part?.name||name));
    $('#method-experiment').hidden=!guide?.experiment;
    text('#method-experiment',guide?.experiment?.title||'');
    for(const [selector,file] of [['#method-guide','AGENT-GUIDE.md'],['#method-investigation','INVESTIGATION.md']]){
      if(guide)$(selector).href='../studies/'+guide.path+'/'+file;
      else $(selector).removeAttribute('href');
    }
    text('#role',absent?'This role appears only in the study room.':
      part?[role,part.material].filter(Boolean).join(' '):role);
    $('#metrics').hidden=absent;
    if(absent)$('#metrics').replaceChildren();
    else window.SceneLevels.render($('#metrics'),active,staged);
    $('#verdict').innerHTML=chip(active.status)+'<p>'+escape(active.reason)+'</p>';
    const link=$('#study-link');
    const related=guide||R.study(active.anchor);
    link.hidden=!related;
    if(link.hidden)link.removeAttribute('href');
    else link.textContent=(staged?'Related study · ':'')+related.name+(staged?' →':' study →');
    $('#study-room').hidden=!staged||!(active.anchor||absent);
    $('#more').textContent=count?'Inspect parts':absent?'View notes':guide?'Review notes':'How it is made';
    text('#hint',part?(part.visible?part.type.toLowerCase()+' · '+part.name:'No visible front surface in this view.'):
      (absent?'No matching surface in '+label(layer)+'.':shared(active)?.note)||
      (edition==='split'?'Select either side to inspect its parts.':'Select a surface or choose an item in the table.'));
    text('#status','');
    showMask(active,part?.name);
    markRow();
    if(large.open)updateLargeLabel();
    methods?.render(active,method);
  }
  function focusCard(){
    const target=matchMedia('(max-width:620px)').matches?$('#focus'):$('section.study');
    target.scrollIntoView({block:'start'});
    $('#item-name').tabIndex=-1;
    $('#item-name').focus({preventScroll:true});
  }
  function select(row,node=null,bring=false){
    lastPart.clear();
    active=row;
    part=node;
    selection();
    remember();
    if(bring)focusCard();
  }
  function surface(e){
    if(image.getAttribute('aria-busy')==='true')return;
    const rect=(e.currentTarget===big?big:frame).getBoundingClientRect();
    const x=(e.clientX-rect.left)/rect.width;
    const y=(e.clientY-rect.top)/rect.height;
    const source=edition==='split'?(x*100<cut?original:reviewed):layer;
    const node=source.pick(x,y);
    return node?{source,node,row:source.owning(node.name)}:null;
  }
  function leave(){
    hover=null;
    tooltip.hidden=true;
    showMask(active,part?.name);
  }
  function point(e){
    if(e.pointerType==='touch'||e.target.closest('button,input')||e.buttons){if(hover)leave();return;}
    const found=surface(e);
    if(!found){leave();return;}
    const {source,node,row}=found;
    if(hover!==node){
      hover=node;
      showMask(row,mode==='parts'?node.name:null,source);
      val(tooltip,(edition==='split'?label(source)+' · ':'')+(mode==='parts'?node.name:R.identity(row,source).name));
      tooltip.hidden=e.currentTarget===big;
    }
    if(e.currentTarget===big)return;
    const rect=image.getBoundingClientRect();
    const left=Math.max(5,Math.min(e.clientX-rect.left+14,image.clientWidth-tooltip.offsetWidth-5));
    const top=e.clientY-rect.top;
    tooltip.style.left=left+'px';
    tooltip.style.top=(top<58?top+16:top-tooltip.offsetHeight-10)+'px';
  }
  function pick(e){
    if(e.target.closest('button,input'))return;
    const found=surface(e);
    if(!found)return;
    const {source,node,row}=found;
    leave();
    const switched=source!==layer;
    layer=source;
    select(row,mode==='parts'?node:null);
    if(switched)refresh(true);
    if(!part)text('#hint',label(source)+' · '+node.name+' · '+R.identity(row,source).name);
  }

  function matches(entry,q,section,filter){
    const {row,node}=entry;
    if(section&&row.group!==section)return false;
    if(q.some(word=>!entry.terms.includes(word)))return false;
    if(!filter)return true;
    if(filter==='focal')return row.importance===5;
    if(filter==='study')return node?!!(row.study||row.anchor):row.primary;
    if(filter==='accepted')return row.status==='Accepted';
    if(filter==='revise')return row.status==='Revise';
    if(filter==='gap')return detailGap(row)>0;
    const visible=node?!!node.visible:surfaceNames(row,layer).some(p=>layer.node(p).visible);
    return filter==='visible'?visible:!visible;
  }
  function value(entry,key){
    if(key==='name')return entry.name;
    if(key==='quantity')return entry.node?.type||entry.row.quantity;
    return entry.row[key];
  }
  function markRow(){
    for(const tr of $$('#results tr')){
      const chosen=tr.dataset.id===active.id&&(!tr.dataset.part||part?.name===tr.dataset.part);
      tr.classList.toggle('current',chosen);
      setPressed(tr.querySelector('button'),chosen);
    }
  }
  const searchWords=()=>controls.query.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
  function refresh(centre=false){
    const q=searchWords();
    const byPart=mode==='parts';
    filtered=lists.get(layer)[mode].filter(row=>matches(row,q,controls.section.value,controls.filter.value));
    if(sort)filtered.sort((a,b)=>{
      const x=value(a,sort),y=value(b,sort);
      if(x==null||y==null)return Number(x==null)-Number(y==null);
      return (typeof x==='number'?x-y:collator.compare(x,y))*(descending?-1:1);
    });
    $$('[data-mode]').forEach(button=>setPressed(button,button.dataset.mode===mode));
    for(const b of $$('[data-sort]')){
      if(b.dataset.sort===sort)b.parentElement.setAttribute('aria-sort',descending?'descending':'ascending');
      else b.parentElement.removeAttribute('aria-sort');
    }
    text('[data-sort="name"]',byPart?'Blender name':'Object');
    const staged=isPrint(layer);
    text('[data-sort="quantity"]',byPart?'Type':staged?'Objects':reviewed?'Original qty.':'Quantity');
    $('#filter option[value=study]').textContent=staged?(byPart?'Focal assemblies':'Three anchors'):
      byPart?'Study parts':'Three studies';
    const n=filtered.length;
    if(centre){
      const offset=filtered.findIndex(e=>e.row===active&&(!byPart||!part||part.name===e.node.name));
      if(offset!==-1)page=Math.floor(offset/pageSize);
    }
    page=Math.min(page,Math.max(0,Math.ceil(n/pageSize)-1));
    const lo=page*pageSize,hi=Math.min(n,lo+pageSize);
    val($('#range'),n?fmt(lo+1)+'–'+fmt(hi)+' of '+fmt(n):'0 matches');
    const unit=byPart?(staged?label(layer):label(layer).toLowerCase())+(n===1?' part':' parts'):(n===1?'entry':'entries');
    let note=byPart?'Parts inherit their object’s construction levels.':'Construction targets apply to verified detail. Visual reviews use a separate ten-point scale.';
    if(staged)note=byPart?'Scores follow the object.':'Provisional scores out of five. Absent items are unscored.';
    else if(controls.filter.value==='revise'&&n){
      const below=filtered.filter(entry=>detailGap(entry.row)>0).length;
      note=fmt(below)+' below the detail target'+(below<n?' · '+fmt(n-below)+' at target with open review issues':'');
    }else if(controls.filter.value==='gap')note='Verified construction detail is below target. Only approved changes count.';
    text('#filtered',fmt(n)+' '+unit+' · '+note);
    if(edition==='split'&&byPart){
      const sourceButton=document.createElement('button');
      sourceButton.textContent=layer.revised?'Show original parts':'Show revised parts';
      sourceButton.onclick=()=>{
        swapLayer(layer.revised?original:reviewed);
        selection();
        refresh(true);
        $('#filtered button').focus({preventScroll:true});
      };
      $('#filtered').append(' ',sourceButton);
    }
    $('#previous').disabled=page===0;
    $('#next').disabled=hi>=n;
    $('#none').hidden=!!n;
    $('#download').disabled=!n;
    $('#results').innerHTML=filtered.slice(lo,hi).map(({row:r,node,name})=>{
      const sub=node?[R.identity(r,layer).name,node.material,node.pieceId||node.partId||node.jointId||node.componentId,
        node.parent?'Parent '+node.parent:null].filter(Boolean).join(' · '):shared(r)?.note||'';
      const quantity=layer.revised&&r.revisedIdentity?'Original qty. '+r.quantity:r.quantity;
      const visual=node?'':[r.reviewVisual&&(r.status==='Accepted'?'Revised ':'Draft ')+r.reviewVisual.score+'/'+r.reviewVisual.outOf,
        r.userVisual&&'Earlier user rating '+(r.userVisual.approximate?'≈':'')+r.userVisual.score+'/'+r.userVisual.outOf].filter(Boolean).join(' · ');
      return '<tr data-id="'+r.id+'"'+(node?' data-part="'+escape(node.name)+'"':'')+'>'+
        '<td><button type="button">'+escape(name)+'</button>'+(sub?'<small>'+escape(sub)+'</small>':'')+
        (visual?'<small>Visual · '+escape(visual)+'</small>':'')+'</td>'+
        '<td>'+escape(r.group)+'</td><td>'+escape(node?node.type.toLowerCase():quantity)+'</td>'+
        '<td data-label="Importance">'+score(r.importance)+'</td>'+
        '<td data-label="'+(staged?'Detail':'Original')+'">'+score(r.detail)+'</td>'+
        (staged?'<td hidden></td>':'<td data-label="Verified">'+score(r.verified)+'</td>')+
        (!staged&&hasDrafts?'<td data-label="Draft">'+score(r.draftDetail)+'</td>':'')+
        '<td data-label="Target">'+score(r.target)+'</td><td>'+chip(r.status)+'</td></tr>';
    }).join('');
    markRow();
    remember();
  }
  function clear(){
    for(const c of Object.values(controls))c.value='';
    page=0;
    sort='';
    descending=false;
  }
  function showRow(){
    mode=part?'parts':'objects';
    const entry=lists.get(layer)[mode].find(e=>part?e.node.name===part.name:e.row.id===active.id);
    if(entry){
      // A pick may be outside the current results. Retain every compatible constraint.
      if(!matches(entry,searchWords(),'',''))controls.query.value='';
      if(!matches(entry,[],controls.section.value,''))controls.section.value='';
      if(!matches(entry,[],'',controls.filter.value))controls.filter.value='';
    }
    refresh(true);
    const row=$('#results .current');
    if(row){
      row.scrollIntoView({block:'center'});
      row.querySelector('button').focus({preventScroll:true});
    }
  }
  function pageBy(d){
    page+=d;
    refresh();
    $('#inventory').scrollIntoView();
    $('#results button')?.focus({preventScroll:true});
  }
  function download(){
    const csv=isPrint(layer)?layer.csv(mode,filtered):
      mode==='parts'?R.exportParts(filtered.map(r=>r.node),layer):R.exportRows(filtered.map(r=>r.row));
    const link=document.createElement('a');
    link.download='star-glass-'+(isPrint(layer)?layer.edition+'-':mode==='parts'&&layer.revised?'revised-':'')+mode+'.csv';
    link.href=URL.createObjectURL(new Blob(['\ufeff',csv],{type:'text/csv;charset=utf-8'}));
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(()=>URL.revokeObjectURL(link.href),30000);
  }

  function dialog(title,content){
    text('#dialog-title',title);
    $('#body').innerHTML=content;
    const d=$('#detail');
    if(!d.open)d.showModal();
    d.scrollTop=0;
  }
  function scores(){
    const scale=R.reviews;
    if(isPrint(layer)){
      dialog(label(layer)+' scores',
        '<p>All scores in this room are provisional. Importance measures how much the scene depends on an item. Detail describes its current construction. Target is the useful level for this view.</p>'+
        '<h3>Importance</h3><ol>'+scale.importance.map(x=>'<li>'+escape(x)+'</li>').join('')+'</ol>'+
        '<h3>Detail</h3><ol>'+scale.levels.map(x=>'<li>'+escape(x)+'</li>').join('')+'</ol>'+
        '<p>Each native part counts once, under its owner. Shared marks can use another item’s surface. Effects can be procedural. Absent roles have no scores.</p>'+
        '<p>Study identifies parts that came from an object study. Its detailed review and enlarged renders apply to the study room.</p>');
      return;
    }
    const study=R.study(active.study);
    dialog('Reading the scores',
      (study?'<h3>Review goal · '+escape(study.name)+'</h3><p>'+escape(study.criterion)+'</p>':'')+
      '<p><strong>Importance</strong> describes how much the room depends on the item. A background feature can be complete at a low detail level.</p>'+
      '<ol>'+scale.importance.map(x=>'<li>'+escape(x)+'</li>').join('')+'</ol>'+
      '<h3>Detail</h3><ol>'+scale.levels.map(x=>'<li>'+escape(x)+'</li>').join('')+'</ol>'+
      '<p><strong>Original</strong> rates the fixed reference room. <strong>Verified</strong> starts at that level. <strong>Draft</strong> shows a proposed change. Only independent approval of the design, fit, renders and controls can update the verified level.</p>'+
      '<p><strong>Target</strong> is the useful construction level for this room. The Below detail target filter compares it with verified detail. A dash means no rating.</p>'+
      '<h3>Visual quality</h3><p>Visual reviews rate the appearance of a whole object out of ten. The linked rating opens the reviewed image. Earlier user feedback can refer to a different version.</p>'+
      '<p><strong>Needs revision</strong> follows the reviewer’s decision. Even at its construction target an object may need changes to how it looks, fits or works.</p>'+
      '<p>Object quantities describe the original build. Select <strong>Every part</strong> to see the individual objects, lights and camera for the selected room. Repeated fasteners can share a mesh. A sky motif or light effect can share a surface without its own object.</p>'+
      (reviewed?'<p>In Compare, select either side of the divider to switch the part list and its CSV export. Printed details can share a page in the revised volume.</p>':'')+
      '<p>The picker samples the nearest visible geometric surface. It can miss fine or concealed detail. Search the table to find those parts.</p>');
  }
  function details(){
    const s=R.study(active.study);
    const subject=s&&R.get(s.id);
    const {name,role}=R.identity(active,layer);
    const construction=isPrint(layer)?label(layer)+' construction':'Original construction'+(name===active.name?'':' · '+escape(active.name));
    let html='<p>'+escape(role)+'</p><h3>'+construction+'</h3><p>'+escape(active.evidence)+'</p>';
    if(active.source)html+='<p>'+(isPrint(layer)?escape(active.quantity)+' owned':
      'Original quantity '+escape(active.quantity))+' · '+(isPrint(layer)?'':'Original source ')+
      '<code>'+escape(active.source)+'</code></p>';
    if(s){
      const latest=active.status==='Original'?subject:active;
      html+='<h3>Latest assessment'+(latest===active?'':' · '+escape(s.name))+'</h3>'+
        '<p id="latest-assessment">'+escape(latest.reason)+'</p>';
      if(!$('#study-link').hidden)html+='<p><a href="'+escape($('#study-link').getAttribute('href'))+'">Open the '+escape(s.name)+' study →</a></p>';
      const n=s.history.length;
      if(n)html+='<details id="review-history"><summary>Review history <span>· '+n+(n===1?' entry':' entries')+
        '</span></summary><p><strong>'+escape(s.name)+'</strong> · '+escape(s.criterion)+'</p><ol>'+
        s.history.map(h=>'<li><b>'+escape(h.event)+'</b> · '+escape(h.date)+'<br>'+escape(h.note)+
          (h.proof?' <a href="'+escape(h.proof)+'" target="_blank" rel="noopener" aria-label="Inspect this iteration, '+
            escape(h.event)+' (opens in a new tab)">Inspect this iteration ↗</a>':'')+'</li>').join('')+'</ol></details>';
    }
    if(part){
      html+='<h3>'+escape(part.name)+'</h3><p>'+escape([part.type,part.material].filter(Boolean).join(' · '))+'</p>'+
        '<p>'+(part.visible?'Visible in '+fmt(part.visible)+' samples of the '+label(layer).toLowerCase()+' camera map.':'No front surface at this sampling resolution.')+'</p>';
      const ids=[['Collection',part.collection],['Light data',part.lightData],['Study',part.study],
        ['Component',part.componentId],['Part',part.partId],['Piece',part.pieceId],
        ['Joint',part.jointId],['Material slot',part.slotId],['Parent',part.parent],
        ['Original name',part.originalName!==part.name?part.originalName:null]].filter(([,id])=>id);
      if(ids.length)html+='<dl class="part-ids">'+ids.map(([key,id])=>'<dt>'+key+'</dt><dd><code>'+
        escape(id)+'</code></dd>').join('')+'</dl>';
    }
    const members=surfaceNames(active,layer), carrier=shared(active);
    if(members.length){
      html+='<h3>'+label(layer)+(carrier?' shared surface':' parts')+'</h3><p>'+
        (carrier?escape(carrier.note):'Choose an exact Blender name to inspect its visible surface.')+'</p>'+
        members.map(n=>'<button class="chip" data-part="'+escape(n)+'">'+escape(n)+'</button>').join('');
    }else if(active.status!=='Absent'){
      html+='<p>This is a procedural feature with no separate Blender object.</p>';
    }
    if(s){
      const related=R.rows.filter(r=>r.study===s.id&&r!==active);
      html+='<h3>In this assembly</h3>'+related.map(r=>'<button class="chip" data-id="'+r.id+'">'+escape(R.identity(r,layer).name)+'</button>').join('');
    }
    const objects={id:active.id};
    if(isPrint(layer))objects.edition=layer.edition;
    html+='<h3>Agent request</h3><p>Send this to the Studio command interface.</p>'+
      '<code>'+escape(JSON.stringify({method:'catalog',params:{model:M.model,objects}}))+'</code>';
    dialog(name,html);
  }
  let copyTimer;
  async function copy(event){
    const feedback=event.currentTarget.querySelector('span');
    const link=location.href;
    try{
      await navigator.clipboard.writeText(link);
      if(feedback){
        feedback.textContent='Copied';
        clearTimeout(copyTimer);
        copyTimer=setTimeout(()=>{feedback.textContent='Copy link';},2200);
      }
      announce('Link copied.');
    }catch{
      dialog('Copy this link','<input id="url" aria-label="Link to this selection" readonly>');
      $('#url').value=link;
      $('#url').select();
    }
  }

  for(const entry of M.entries)$('#time').add(new Option(entry.time+' · '+entry.name,entry.time));
  if(reviewed||currentPrint){
    $('#edition').hidden=false;
    $('#verified-csv').href='revised-parts.csv';
    $('[data-edition=atelier]').hidden=!atelier;
    $('[data-edition=observatory]').hidden=!observatory;
    $('[data-edition=studies]').hidden=$('[data-edition=split]').hidden=!reviewed;
    $('#study-room').onclick=()=>{
      switchEdition(reviewed?'studies':'original');
      $('#item-name').tabIndex=-1;
      $('#item-name').focus({preventScroll:true});
    };
    for(const button of $$('[data-edition]'))button.onclick=()=>switchEdition(button.dataset.edition);
    $('#divider').oninput=moveDivider;
    $('#large-divider').oninput=moveDivider;
    window.addEventListener('resize',resizeLabels);
  }
  $('#expand').onclick=largeView;
  $('#actual').onclick=()=>actualSize(!large.classList.contains('actual'));
  large.onclose=()=>{actualSize(false);leave();};
  $('#time').onchange=changeRoom;
  $('#lamp').onchange=changeRoom;
  for(const area of [image,big]){
    area.addEventListener('pointermove',point);
    area.addEventListener('pointerleave',leave);
    area.addEventListener('click',pick);
  }
  for(const b of itemControls)b.onclick=()=>{
    leave();
    const previous=layer;
    if(edition==='split'&&image.contains(b)){
      const pin=b.getBoundingClientRect(),box=frame.getBoundingClientRect();
      layer=pin.left+pin.width/2<box.left+box.width*cut/100?original:reviewed;
    }
    select(registry().get(b.dataset.item));
    if(layer!==previous)refresh(true);
  };
  $('#pins').onclick=()=>{
    const markers=$('#markers');
    markers.hidden=!markers.hidden;
    setPressed($('#pins'),!markers.hidden);
    leave();
  };
  $('#method-copy').onclick=$('#copy').onclick=copy;
  $('#method-back').onclick=focusCard;
  $('#scores').onclick=scores;
  $('#download').onclick=download;
  $('#more').onclick=details;
  $('#row-link').onclick=showRow;
  $('#browse').onclick=e=>{
    e.preventDefault();
    $('#inventory').scrollIntoView();
    controls.query.focus({preventScroll:true});
  };
  $('#body').onclick=e=>{
    const button=e.target.closest('button');
    if(!button)return;
    $('#detail').close();
    if(button.dataset.part){
      const node=layer.node(button.dataset.part);
      select(layer.owning(node.name),node);
    }else if(button.dataset.id)select(registry().get(button.dataset.id));
  };
  for(const b of $$('[data-mode]'))b.onclick=()=>{
    mode=b.dataset.mode;
    page=0;
    refresh();
  };
  for(const b of $$('[data-sort]'))b.onclick=()=>{
    const column=b.dataset.sort;
    descending=sort===column?!descending:['importance','detail','verified','draftDetail','target'].includes(column);
    sort=column;
    page=0;
    refresh();
  };
  for(const el of Object.values(controls))el.addEventListener(el===controls.query?'input':'change',()=>{
    page=0;
    refresh();
  });
  $('#reset').onclick=()=>{clear();refresh();};
  $('#previous').onclick=()=>pageBy(-1);
  $('#next').onclick=()=>pageBy(1);
  $('#results').onclick=e=>{
    const row=e.target.closest('tr');
    if(row)select(registry().get(row.dataset.id),layer.node(row.dataset.part),true);
  };
  window.addEventListener('hashchange',restore);
  restore();
})();
