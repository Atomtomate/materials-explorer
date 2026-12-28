(() => {
  'use strict';
  const M=window.Observatory;
  const $=s=>document.querySelector(s), $$=s=>[...document.querySelectorAll(s)];
  const entries=M.entries;
  const crop={room:[1,0,0], glass:[1.85,.238,.272], press:[2.04,.216,.735],
    library:[2.18,.56,.399], window:[2.17,.816,.24], atlas:[1.83,.775,.742]};
  const savedPresets=['06:15','12:00','18:30','19:15','20:15','00:00'];
  const dataBySet={
    frames:window.StarGlassSamples,atelier:window.StarGlassAtelier,
    observatory:window.StarGlassObservatory,'no-occlusion':window.StarGlassUnshaded,
    unpainted:window.StarGlassUnpainted
  };
  const live='observatory';
  const matches={frames:'First model',atelier:'Previous room','no-occlusion':'AO off',shelter:'AO map',unpainted:'Blender'};
  const follows=key=>Object.hasOwn(matches,key);
  const plates=['06:15','19:45','00:00'];
  const source=(id,set=live)=>{
    if(set==='shelter'){set='no-occlusion';id='shelter';}
    return window.StarGlassFrames?.[set]?.[id]??set+'/'+id+'.webp';
  };
  let match='';
  const left=()=>match||live;
  const time=$('#time'), select=$('#choose'), reference=$('#ref-choose');
  let design=M.create(), pin=null, view='room', cut=50;
  let playing=false, timer, statusTimeout, ticket=0;
  const effective = doc=>M.resolve(doc).rig.reading.on?'on':'off';
  const title = doc=>doc.mood.time+' · '+effective(doc);
  const position = i=>(i*100/(entries.length-1))+'%';
  function message(text){
    clearTimeout(statusTimeout);
    $('#status').textContent=text;
    statusTimeout=setTimeout(()=>{$('#status').textContent='';},4400);
  }
  function toggle(el,on){
    el.setAttribute('aria-pressed',String(on));
  }
  function icon(el,id,label){
    el.title=label;
    el.setAttribute('aria-label',label);
    el.querySelector('use').setAttribute('href','#i-'+id);
  }

  function buildControls(){
    time.max=String(entries.length-1);
    const pictures=document.createElement('optgroup');
    pictures.label='Concept paintings';
    plates.forEach(t=>pictures.append(new Option('Painting · '+t,'paintings/'+t)));
    reference.append(pictures);
    const versions=document.createElement('optgroup');
    versions.label='Same time and lamp';
    versions.append(new Option('Previous room','atelier'),new Option('First model','frames'),
      new Option('Blender render · before brushwork','unpainted'),
      new Option('Without ambient occlusion','no-occlusion'),new Option('Occlusion map · fixed geometry','shelter'));
    reference.append(versions);
    const frames=document.createElement('optgroup');
    frames.label='Hours in this room';
    reference.append(frames);
    entries.forEach((row,i)=>{
      select.add(new Option(row.time+'  '+row.name,row.time));
      for(const power of ['off','on']){
        frames.append(new Option(row.time+' · Lamp '+power,M.format(M.create(row.time,power))));
      }
      const tick=document.createElement('i');
      tick.style.left=position(i);
      $('.ticks').append(tick);
      if([0,2,4,6,8,10,12,15,17].includes(i)){
        const mark=document.createElement('span');
        mark.textContent=row.time;
        mark.style.left=position(i);
        mark.classList.toggle('minor',![0,4,8,12,17].includes(i));
        $('.times').append(mark);
      }
    });
    for(const t of savedPresets){
      const o=M.resolve(M.create(t));
      const button=document.createElement('button');
      const frame=document.createElement('span');
      frame.className='swatch';
      frame.style.backgroundImage='url("'+source(o.frame)+'")';
      button.dataset.hour=t;
      button.title=o.name+' · '+t;
      button.append(frame,document.createTextNode(o.name));
      $('.presets').append(button);
    }
    const marks=$('#clockmarks');
    for(let i=0;i<17;i++){
      const path=document.createElementNS('http://www.w3.org/2000/svg','path');
      const a=i/16*Math.PI, x=49-Math.cos(a)*43, y=53-Math.sin(a)*43;
      const r=i%4?3:6;
      path.setAttribute('d','M'+x+' '+y+'l'+(-Math.cos(a)*r)+' '+(-Math.sin(a)*r));
      marks.append(path);
    }
  }

  // The fragment is a view, not a second source of design parameters.
  function remember(){
    const hash=new URLSearchParams({time:design.mood.time});
    if(design.mood.lamp!=='auto') hash.set('lamp',design.mood.lamp);
    if(design.locks.length) hash.set('lock',design.locks.map(k=>k.slice(5)).join(','));
    if(view!=='room') hash.set('view',view);
    if(pin){
      hash.set('ref',M.format(pin));
      if(match)hash.set('match',match);
      if(cut!==50) hash.set('cut',String(cut));
    }
    const fragment=hash.toString().replaceAll('%3A',':').replaceAll('%2C',',');
    history.replaceState(null,'','#'+fragment);
    const topics={press:'sun',library:'library',glass:'glass',atlas:'lamp',window:'air'};
    const chapter=['no-occlusion','shelter'].includes(match)?'joins':topics[view]||'sun';
    for(const link of $$('[data-notebook]')){
      link.href='lighting/index.html#'+new URLSearchParams({page:chapter,mood:fragment});
    }
    // Let the object register change the live hour without losing the crop,
    // reference, divider or authored locks when the designer comes back.
    const item={glass:'star-glass',press:'cobalt-press',library:'bookcase',window:'vault-ribs',atlas:'atlas',room:'star-glass'}[view];
    const target=new URLSearchParams({item,mood:fragment});
    for(const key of ['time','lamp','lock'])if(hash.has(key))target.set(key,hash.get(key));
    for(const link of $$('[data-register]'))link.href='inventory/index.html#'+target;
    for(const link of $$('[data-mx-to="lighting"]'))link.href='lighting/index.html#'+new URLSearchParams({mood:fragment});
  }
  function restore(){
    pause();
    const params=new URLSearchParams(location.hash.slice(1));
    try{
      const data=M.create(params.get('time')??'06:15',params.get('lamp')??'auto');
      if(params.has('lock')) data.locks=params.get('lock').split(',').map(k=>'mood.'+k);
      const ref=params.has('ref')?M.read(params.get('ref')):null;
      const amount=Number(params.get('cut')??50);
      const focus=params.get('view')??'room';
      if(!Object.hasOwn(crop,focus)||!Number.isInteger(amount)||amount<0||amount>100)
        throw Error('Invalid comparison.');
      design=M.parse(data);
      pin=ref?M.create(ref.mood.time,ref.mood.lamp):null;
      match=params.get('match')||'';
      if(match==='paintings'&&pin&&plates.includes(pin.mood.time))pin=M.create(pin.mood.time);
      else if(follows(match))pin=M.create(design.mood.time,design.mood.lamp);
      else match='';
      cut=amount;
      view=focus;
    } catch {
      message('This view could not be opened. Showing first light.');
      design=M.create(); pin=null; match=''; view='room'; cut=50;
    }
    draw();
  }
  function change(edits){
    try{
      design=M.patch(design,edits);
      draw();
      return true;
    } catch(e){
      pause();
      message(e.field==='mood.lamp'?
        'The lamp is locked. Choose On or Off before locking to hold it across the whole day.':
        'Time is locked. Unlock the clock to change the hour.');
      time.value=M.resolve(design).index;
      select.value=design.mood.time;
      return false;
    }
  }
  function setTime(hour){
    pause();
    change({'mood.time':hour});
  }
  function step(offset){
    const i=(M.resolve(design).index+entries.length+offset)%entries.length;
    return change({'mood.time':entries[i].time});
  }
  function pause(){
    playing=false;
    clearTimeout(timer);
    toggle($('#play'),false);
    icon($('#play'),'play','Play the day');
  }
  function play(){
    if(playing) return pause();
    playing=true;
    toggle($('#play'),true);
    icon($('#play'),'stop','Pause the day');
    step(1);
  }
  function expand(on){
    document.body.classList.toggle('expanded',on);
    icon($('#wide'),on?'narrow':'wide',on?'Return to the study':'Expand the study');
    toggle($('#wide'),on);
    $('#study').scrollIntoView({block:'start'});
  }
  function setCrop(){
    const [zoom,cx,cy]=crop[view];
    const pan=u=>Math.min(0,Math.max(1-zoom,.5-u*zoom))*100+'%';
    const stage=$('#stage');
    stage.style.setProperty('--zoom',zoom);
    stage.style.setProperty('--pan-x',pan(cx));
    stage.style.setProperty('--pan-y',pan(cy));
    $('#detail').value=view;
    for(const b of $$('[data-view]')) toggle(b,b.dataset.view===view);
  }

  // Decode before replacing the frame. Fast scrubbing can finish out of order.
  async function loadFrame(o,set=live){
    const img=new Image();
    img.alt='The Star Glass at '+o.spec.mood.time+', '+o.name.toLowerCase()+
      '. Reading lamp '+(o.rig.reading.on?'on':'off')+'.';
    img.draggable=false;
    img.dataset.frame=o.frame;
    img.dataset.set=set;
    if(set==='paintings')img.alt='Concept painting of the observatory at '+o.spec.mood.time+'.';
    else if(set==='shelter'){
      img.dataset.frame='shelter';
      img.alt='Occlusion map. Darker areas receive less ambient light.';
    }
    else if(follows(set))img.alt=matches[set]+'. '+img.alt;
    img.src=source(o.frame,set);
    await img.decode();
    return img;
  }
  async function show(current,ref){
    const id=++ticket;
    const stage=$('#stage');
    stage.setAttribute('aria-busy','true');
    $('#still').removeAttribute('href');
    try{
      const [a,b]=await Promise.all([loadFrame(current),ref?loadFrame(ref,left()):null]);
      if(id!==ticket) return;
      $('#current').replaceChildren(a);
      $('#reference').replaceChildren(...(b?[b]:[]));
      $('#unavailable').hidden=true;
      const still=$('#still');
      still.href=a.src;
      // Local pages can have opaque origins. Chromium ignores download for
      // another file: URL, even adjacent to the viewer. Keep the study open.
      if(a.src.startsWith('file:')){
        still.removeAttribute('download');
        still.target='_blank';
        still.rel='noopener';
        $('#still-title').textContent='Open full image';
        $('#still-note').textContent='Save from the new tab · '+a.naturalWidth+' × '+a.naturalHeight+' WebP';
      }else still.download='star-glass-'+current.frame+'.webp';
      if(playing){
        clearTimeout(timer);
        timer=setTimeout(()=>step(1),1550);
      }
    } catch {
      if(id!==ticket) return;
      pause();
      $('#unavailable').textContent='The image for this view is missing. Keep all image folders with the study.';
      $('#unavailable').hidden=false;
    } finally {
      if(id===ticket) stage.setAttribute('aria-busy','false');
    }
  }
  function readout(current){
    const {index,name,rig,spec}=current;
    const {sun,reading}=rig;
    time.value=String(index);
    time.setAttribute('aria-valuetext',spec.mood.time+' · '+name);
    select.value=spec.mood.time;
    $('#digital').textContent=spec.mood.time;
    $('.step').dataset.time=spec.mood.time;
    $('#phase').textContent=name;
    $('#count').textContent=String(index+1).padStart(2,'0')+' / '+entries.length;
    $$('.ticks i').forEach((el,i)=>el.classList.toggle('active',i===index));
    const day=sun.elevation>0;
    const color=sun.kelvin>=5000?'#ffe9c9':sun.kelvin>=3000?'#ffc886':day?'#f59d72':'#adc6ff';
    $('.inspector').style.setProperty('--tint',color);
    $('#sunmark').style.display=day?'':'none';
    $('#moonmark').style.display=day?'none':'';
    const t=Math.max(.06,Math.min(.94,(sun.azimuth-8)/164));
    const x=day?10+78*t:49, y=day?53-150*t*(1-t):32;
    $(day?'#sunmark':'#moonmark').setAttribute('transform','translate('+x+' '+y+')');
    $('#altitude').textContent=day?sun.elevation+'°':'−'+Math.abs(sun.elevation)+'°';
    $('#temperature').textContent=day?sun.kelvin+' K':'None';
    $('#temperature').classList.toggle('no-sun',!day);
    $('#lamp-state').textContent=spec.mood.lamp==='auto'?
      (reading.on?'On until 06:15':'Off until 19:15'):(reading.on?'On at every hour':'Off at every hour');
    for(const el of $$('[data-lamp]')) toggle(el,el.dataset.lamp===spec.mood.lamp);
    for(const el of $$('[data-hour]')) toggle(el,el.dataset.hour===spec.mood.time);
    for(const el of $$('[data-lock]')){
      const field=el.dataset.lock;
      const held=spec.locks.includes('mood.'+field);
      toggle(el,held);
      icon(el,held?'lock':'unlock',(held?'Unlock ':'Lock ')+(field==='time'?'time of day':'reading lamp'));
    }
    const timeLock=spec.locks.includes('mood.time');
    for(const el of $$('[data-hour],#time,#prev,#next,#play,#choose')) el.disabled=timeLock;
    for(const el of $$('[data-lamp]')) el.disabled=spec.locks.includes('mood.lamp');
  }
  function setCut(value){
    cut=Math.round(Math.max(0,Math.min(100,value)));
    $('#split').value=cut;
    $('#split').setAttribute('aria-valuetext',cut+'% reference');
    $('#stage').style.setProperty('--cut',cut+'%');
  }
  function draw(){
    const current=M.resolve(design);
    if(follows(match))pin=M.create(design.mood.time,design.mood.lamp);
    if(!pin)match='';
    toggle($('#art'),match==='paintings');
    for(const button of $$('[data-plate]'))toggle(button,match==='paintings'&&pin?.mood.time===button.dataset.plate);
    $('#model-hour').textContent=title(design);
    for(const button of $$('[data-match]')){
      const set=button.dataset.match;
      toggle(button,set===match);
      if(set==='frames'||set==='atelier'||set==='unpainted'){
        const image=button.querySelector('img');
        if(image.dataset.frame!==current.frame){
          image.dataset.frame=current.frame;
          image.src=source(current.frame,set);
        }
      }
    }
    $('#swap').hidden=!!match;
    $('#art').title=match==='paintings'?'Close the painting':'Compare with a painting in similar light';
    $('#art').setAttribute('aria-label',$('#art').title);
    readout(current);
    setCrop();
    toggle($('#compare'),Boolean(pin));
    for(const el of [$('#reference'),$('#comparebar'),$('#wipe')]) el.hidden=!pin;
    if(pin){
      reference.value=match==='paintings'?'paintings/'+pin.mood.time:
        match||M.format(M.create(pin.mood.time,effective(pin)));
      $('#ref-time').textContent=match==='paintings'?'Art · '+pin.mood.time:
        follows(match)?matches[match]:title(pin);
      $('#live-time').textContent=title(design);
      setCut(cut);
    }
    remember();
    show(current,pin?M.resolve(pin):null);
  }

  function studyOriginal(t,align=false){
    pause();
    const art=M.create(t);
    if(align){
      const edits={'mood.time':t};
      if(!design.locks.includes('mood.lamp'))edits['mood.lamp']='auto';
      // The model still prevents a locked Auto lamp from switching at dusk or dawn.
      try{design=M.patch(design,edits);}
      catch{message('The painting is pinned. Your locked lighting stays in place.');}
    }
    match='paintings';pin=art;cut=50;
    draw();
    if(align)backToImage();
  }
  function backToImage(){
    $('#compare').focus({preventScroll:true});
    $('#study').scrollIntoView({block:'start'});
  }
  function studyVersion(key){
    pause();
    pin=M.create(design.mood.time,design.mood.lamp);
    match=key;cut=key==='shelter'?68:50;
    draw();
  }
  function compare(){
    match='';
    pause();
    if(pin) pin=null;
    else{
      const t=design.mood.time;
      const target=M.resolve(design).rig.sky.day>.32?'00:00':'06:15';
      pin=M.create(target);
      if(t===target) pin=M.create(t,effective(design)==='on'?'off':'on');
      cut=50;
    }
    draw();
  }
  function lesson(key){
    const choices={
      lamp:['00:00','off','00:00','on','atlas'],
      window:['06:15','off','20:15','off','window'],
      glass:['18:30','off','19:15','off','glass']
    };
    pause();
    const [a,la,b,lb,focus]=choices[key];
    try{
      const lamp=design.mood.lamp==='auto'&&effective(M.create(b))===lb?'auto':lb;
      design=M.patch(design,{'mood.time':b,'mood.lamp':lamp});
      match='';
      pin=M.create(a,la);
      // Keep the divider clear of the sunset glint and the pair of stars.
      cut=focus==='glass'?33:50;
      view=focus;
      draw();
      $('#compare').focus({preventScroll:true});
      $('#study').scrollIntoView({block:'start'});
    }catch{message('This comparison would change a locked setting. Unlock it first.');}
  }

  function inspectLight(){
    pause();
    const data=dataBySet[live];
    // The painting is an art reference. Its objects do not occupy identical
    // pixel patches. Keep the light meter on measured renders.
    const picture=match==='paintings'||match==='shelter';
    const preview=picture?null:pin;
    const referenceSet=preview?left():live;
    const referenceData=dataBySet[referenceSet];
    const other=preview||M.create(design.mood.time,effective(design)==='on'?'off':'on');
    const [a,b]=[other,design].map(M.resolve);
    if(!referenceData?.values[a.frame]||!data?.values[b.frame]){
      message('The light readings for this pair are unavailable.');
      return;
    }
    const help={
      paintings:'The painting has different silhouettes. Both readings here come from the rendered room at the current hour, with opposite lamp settings.',
      shelter:'The map shows how much of the surrounding room is visible from each point. Both readings here use the current room with opposite lamp settings.',
      unpainted:'A is the Blender render. B adds the painted finish to that same exposure. Both keep the same ambient occlusion.',
      'no-occlusion':'A omits the ambient occlusion pass. B includes it. Both use the same exposure, including the same shadows and reflections.',
      frames:'A is the first model. B is the new room at the same hour. Some objects occupy different parts of these patches.',
      atelier:'A is the previous room. B is the new room at the same hour. Some objects occupy different parts of these patches.'
    };
    $('#reading-note').textContent=help[match]||(pin?
      'Five fixed patches from the two views. A is the reference and B is the current view.':
      'Same hour, opposite lamp settings. B is your current view.');
    $('#reading-a').textContent='A · '+(preview&&match?matches[match]:title(other));
    $('#reading-b').textContent='B · '+title(design);
    const body=$('#readings tbody');
    body.replaceChildren();
    for(const [i,currentPatch] of data.patches.entries()){
      const tr=body.insertRow(), label=document.createElement('th');
      label.scope='row';
      label.textContent=currentPatch.name;
      tr.append(label);
      for(const [which,{frame}] of [a,b].entries()){
        const measurements=which?data:referenceData;
        const patch=measurements.patches[i];
        // Show the exact pixels behind each value, at the same scale on both sides.
        const cell=tr.insertCell(), tile=document.createElement('span'), swatch=document.createElement('span');
        swatch.className='sample';
        swatch.style.backgroundImage='url("'+source(frame,which?live:referenceSet)+'")';
        swatch.style.backgroundSize=100*measurements.width/patch.w+'% auto';
        swatch.style.backgroundPosition=100*patch.x/(measurements.width-patch.w)+'% '+100*patch.y/(measurements.height-patch.h)+'%';
        tile.append(swatch,document.createTextNode(measurements.values[frame][i].toFixed(1)));
        cell.append(tile);
      }
    }
    $('#see-light').textContent=preview?'Return to comparison':'Compare in room';
    $('#see-light').onclick=()=>{
      $('#readings').close();
      if(!preview){
        match='';
        pin=other; view='room'; cut=50;
        draw();
      }
      $('#compare').focus({preventScroll:true});
      $('#study').scrollIntoView({block:'start'});
    };
    $('#readings').showModal();
  }

  function saveDesign(){
    const blob=new Blob([JSON.stringify(design,null,2)+'\n'],{type:'application/json'});
    const url=URL.createObjectURL(blob);
    const a=document.createElement('a');
    a.download='star-glass-'+M.resolve(design).frame+'.json';
    a.href=url;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(()=>URL.revokeObjectURL(url),20000);
    $('#save-status').textContent='Design ready to reopen with Open.';
  }
  async function importDesign(){
    const input=$('#upload');
    const chosen=input.files?.[0];
    input.value='';
    if(!chosen) return;
    try{
      if(chosen.size>4096) throw Error('The design exceeds 4 KB.');
      const next=M.parse(await chosen.text());
      design=next; pin=null; match=''; view='room'; cut=50;
      draw();
      message('Opened '+design.mood.time+' · '+M.resolve(next).name+'.');
    }catch(e){message('Could not open this room. '+(e instanceof SyntaxError?'Invalid JSON.':e.message));}
  }
  async function copy(agent){
    const request=pin&&!match?{method:'diff',params:{a:pin,b:design}}:{method:'resolve',params:{spec:design}};
    const text=agent?JSON.stringify(request):location.href;
    $('#manual-link').hidden=true;
    try{
      await navigator.clipboard.writeText(text);
      $('#save-status').textContent=agent?'Agent request copied.':'Study address copied.';
    }catch{
      const el=$('#manual-link');
      el.value=text;
      el.hidden=false;
      el.focus(); el.select();
      $('#save-status').textContent=agent?'Copy the selected request.':'Copy the selected address.';
    }
  }
  function bind(){
    for(const el of $$('[data-hour]')) el.onclick=()=>setTime(el.dataset.hour);
    function focusDetail(which){view=which;setCrop();remember();}
    const detail=$('#detail');
    for(const el of $$('[data-view]')){
      detail.add(new Option(el.textContent,el.dataset.view));
      el.onclick=()=>focusDetail(el.dataset.view);
    }
    detail.onchange=()=>focusDetail(detail.value);
    for(const el of $$('[data-study]')) el.onclick=()=>lesson(el.dataset.study);
    for(const el of $$('[data-lamp]')) el.onclick=()=>{pause(); change({'mood.lamp':el.dataset.lamp});};
    for(const el of $$('[data-lock]')) el.onclick=()=>{
      pause();
      const k='mood.'+el.dataset.lock;
      design=M.lock(design,k,!design.locks.includes(k));
      draw();
    };
    time.oninput=()=>setTime(entries[+time.value].time);
    select.onchange=()=>setTime(select.value);
    $('#prev').onclick=()=>{pause();step(-1);};
    $('#next').onclick=()=>{pause();step(1);};
    $('#play').onclick=play;
    $('#compare').onclick=compare;
    $('#art').onclick=()=>{
      if(match==='paintings')return compare();
      const t=design.mood.time;
      // Match the broad lighting phase. A pre-dawn sky is closer in mood to
      // the night painting even when sunrise is only two hours away.
      studyOriginal(t<'05:15'||t>='21:00'?'00:00':t<'17:45'?'06:15':'19:45');
    };
    for(const button of $$('[data-plate]'))button.onclick=()=>studyOriginal(button.dataset.plate,true);
    for(const button of $$('[data-match]'))button.onclick=()=>{
      const key=button.dataset.match;
      if(match===key)compare();else studyVersion(key);
      backToImage();
    };
    reference.onchange=()=>{
      pause();
      const key=reference.value;
      if(follows(key))return studyVersion(key);
      if(key.startsWith('paintings/'))return studyOriginal(key.slice(10));
      match='';pin=M.read(key);draw();
    };
    $('#swap').onclick=()=>{
      pause();
      const from=M.create(design.mood.time,design.mood.lamp);
      try {
        design=M.patch(design,{'mood.time':pin.mood.time,'mood.lamp':pin.mood.lamp});
        pin=from;
        draw();
      }catch{message('Unlock the conflicting setting before swapping views.');}
    };
    const slider=$('#split');
    slider.oninput=()=>{setCut(+slider.value);remember();};
    // Make the entire height of the divider draggable on touch screens.
    const move=e=>{
      const r=$('#stage').getBoundingClientRect();
      setCut(100*(e.clientX-r.left)/r.width);
    };
    slider.onpointerdown=e=>{
      if(!e.isPrimary||e.button!==0) return;
      e.preventDefault();
      slider.focus({preventScroll:true});
      slider.setPointerCapture(e.pointerId);
      move(e);
    };
    slider.onpointermove=e=>{if(slider.hasPointerCapture(e.pointerId)) move(e);};
    slider.onlostpointercapture=remember;
    $('#wide').onclick=()=>expand(!document.body.classList.contains('expanded'));
    $('#method').onclick=()=>{pause();$('#notes').showModal();};
    $('#meter-button').onclick=inspectLight;
    $('#open').onclick=()=>{pause();$('#upload').click();};
    $('#upload').onchange=importDesign;
    $('#save').onclick=()=>{
      pause();
      $('#manual-link').hidden=true;
      $('#save-status').textContent='';
      $('#save-caption').textContent=M.resolve(design).name+' · '+design.mood.time+' · Lamp '+effective(design);
      $('#agent-label').textContent=pin&&!match?'Compare both lighting settings · diff':'Inspect this room and its light sources · resolve';
      $('#save-menu').showModal();
    };
    $('#json').onclick=saveDesign;
    $('#copy').onclick=()=>copy(false);
    $('#agent').onclick=()=>copy(true);
    window.addEventListener('keydown',e=>{
      if(e.key==='Escape'&&!$('dialog[open]')){
        if(document.body.classList.contains('expanded')) expand(false);
        else if(playing) pause();
        else if(pin) compare();
      }
    });
    window.addEventListener('hashchange',restore);
    document.addEventListener('visibilitychange',()=>{if(document.hidden) pause();});
  }

  buildControls();
  bind();
  restore();
})();
