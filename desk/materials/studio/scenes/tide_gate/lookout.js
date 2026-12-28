(() => {
  'use strict';
  const study=globalThis.TideGate, guide=globalThis.GateGuide;
  const {stops,watches,circuits,paintings}=guide;
  const {plates,main,studies,pairs}=study;
  const keys=Object.keys(stops), names=circuits.map(item=>item[0]);
  const portable=Boolean(globalThis.GatePlates);
  const $=(key,parent=document)=>parent.querySelector(key);
  const $$=(key,parent=document)=>[...parent.querySelectorAll(key)];
  const el=(name,cls,...contents)=>{
    const n=document.createElement(name);
    if(cls)n.className=cls;
    n.append(...contents);
    return n;
  };
  const icon=id=>{
    const v=document.createElementNS('http://www.w3.org/2000/svg','svg');
    const use=document.createElementNS(v.namespaceURI,'use');
    use.setAttribute('href','#tg-'+id);
    v.setAttribute('aria-hidden','true');
    v.append(use);
    return v;
  };
  const src=key=>portable?GatePlates[key]:plates[key].href;
  const link=(href,text,cls='')=>{
    const a=el('a',cls,text);
    a.href=href;
    return a;
  };
  const photo=(key,alt,quick=false)=>{
    const im=new Image();
    im.alt=alt;
    im.loading=quick?'eager':'lazy';
    im.draggable=false;
    im.dataset.key=key;
    im.src=src(key);
    return im;
  };
  const press=(node,on)=>node.setAttribute('aria-pressed',String(!!on));
  const choose=(group,v)=>$$('button',$(group)).forEach(b=>press(b,b.dataset.choice===v));
  const current=(selector,predicate)=>{for(const a of $$(selector)){
    if(predicate(a))a.setAttribute('aria-current','page');
    else a.removeAttribute('aria-current');
  }};
  const setChoice=(selector,handler)=>$$('button',$(selector)).forEach(b=>b.onclick=()=>handler(b.dataset.choice));
  const oneOf=(value,names,fallback)=>names.includes(value)?value:fallback;
  const replace=params=>history.replaceState(null,'','#'+new URLSearchParams(params));
  const camera=(m,f='model')=>'#view=harbour&mood='+m+(f==='model'?'':'&format='+f);
  const fmt=(n,d=2)=>Number(n).toFixed(d);
  let page,mood='dawn',format='model',enabled=new Set(names),base=true,solo=false,restore=null,showPins=false;
  let active=keys[0],activePair=null,mode='split',artId='dawn-art',options=[];
  let serial=0,expanded=false,objectURL=null;
  const ordinary=()=>base&&enabled.size===names.length;

  function size(frame,key) {
    const {width:w,height:h}=plates[key],ratio=w/h;
    const reel=$('.reel',frame);
    reel.style.setProperty('--shape',w+'/'+h);
    reel.style.setProperty('--ratio',ratio);
    document.body.style.setProperty('--wide-ratio',ratio);
  }
  function cut(frame) {
    const input=$('input',frame);
    $('.reel',frame).style.setProperty('--cut',input.value+'%');
    input.setAttribute('aria-valuetext',input.value+'% left, '+(100-input.value)+'% right');
  }
  function adjust(frame,state,from,to) {
    const split=state==='split';
    frame.dataset.mode=state;
    for(const n of $$('input,.seam,.stamp',frame))n.hidden=!split;
    $('.from',frame).textContent=from;
    $('.to',frame).textContent=to;
    $('.left',frame).hidden=state==='b';
    $('.right',frame).hidden=state==='a';
    $('.left',frame).style.clipPath=split?'':'none';
    cut(frame);
  }
  function retrieve(key,alt) {
    const image=photo(key,alt,true);
    return image.decode().then(()=>image);
  }
  function begin(frame) {
    const ticket=++serial;
    frame.setAttribute('aria-busy','true');
    $('.error',frame).hidden=true;
    return ticket;
  }
  function finish(frame) {
    frame.setAttribute('aria-busy','false');
    frame.dataset.loaded='true';
  }
  const last=token=>token===serial;
  function failed(frame,ticket,e) {
    if(!last(ticket))return;
    const message=$('.error',frame);
    message.textContent='This view could not be opened. '+e.message;
    message.hidden=false;
    frame.setAttribute('aria-busy','false');
  }
  async function display(frame,state,a,b,labels=['A','B'],stamps=['A','B']){
    const token=begin(frame);
    try {
      const [left,right]=await Promise.all([state==='b'?null:retrieve(a,labels[0]),state==='a'?null:retrieve(b,labels[1])]);
      if(!last(token))return;
      $('.left',frame).replaceChildren(...(left?[left]:[]));
      $('.right',frame).replaceChildren(...(right?[right]:[]));
      $('canvas',frame).hidden=true;
      size(frame,state==='a'?a:b);
      adjust(frame,state,...stamps);
      finish(frame);
    }catch(e){failed(frame,token,e);}
  }
  for(const frame of $$('.frame')) {
    const input=$('input',frame);
    input.oninput=()=>cut(frame);
    input.onchange=remember;
  }
  let scatter=0;
  const hasLens=()=>study.light.lens?.includes(mood);
  const lensValue=()=>hasLens()&&format!=='art'?scatter:0;
  function mixed() {
    return !!lensValue()||mood!=='day'&&format!=='art'&&!ordinary()&&
      (enabled.size>0||!main[mood].naturalFrame);
  }
  function reset() {
    enabled=new Set(names);
    base=true;
    solo=false;
    restore=null;
  }
  function remember(){
    if(page==='harbour'){
      const params={view:page,mood};
      if(format!=='model')params.format=format;
      if(!ordinary()&&mood!=='day'){
        params.lights=names.filter(k=>enabled.has(k)).join(',')||'none';
        if(!base)params.base='0';
        if(solo)params.solo='1';
      }
      if(showPins)params.map='1';
      if(lensValue())params.scatter=String(lensValue());
      if(format==='split'){
        params.at=$('#panorama input').value;
        if($('#against-light').value!=='art')params.ref=$('#against-light').value;
      }
      replace(params);
    }
    if(page==='study'){
      const params=activePair?{detail:activePair.tag}:{study:active};
      params.a=$('#left').value;
      params.b=$('#right').value;
      params.mode=mode;
      if(mode==='split')params.at=$('#study-frame input').value;
      if((activePair?.locations||activePair?.zones||activePair?.sites)&&markers!=='off')params.marks=markers;
      if(magnified)params.zoom=magnified;
      replace(params);
    }
    if(page==='art')replace({view:'art',plate:artId});
    if(!portable)window.dispatchEvent(new Event('mx-scene-change'));
  }
  let loading,cache;
  async function layers(){
    if(globalThis.TideLayers)return;
    if(!loading)loading=new Promise((resolve,reject)=>{
      const script=el('script');
      script.onload=resolve;
      script.onerror=()=>reject(Error('Check layers.js in this folder.'));
      script.src='layers.js';
      document.head.append(script);
    });
    await loading;
  }
  async function mixer(key) {
    await layers();
    if(!cache||cache.key!==key)cache={key,promise:TideDesk.decode(globalThis.TideLayers,key)};
    return cache.promise;
  }
  function targetFile(key,file) {
    const a=$('#open-print');
    if(objectURL)URL.revokeObjectURL(objectURL);
    objectURL=file?URL.createObjectURL(file):null;
    a.href=objectURL||src(key);
    a.download='Tide Gate - '+(file?mood+' mix.png':key+'.webp');
    a.replaceChildren(file?'Save mix':'Save image',icon('open'));
    a.hidden=false;
  }
  async function harbour(){
    const frame=$('#panorama'),token=begin(frame);
    const daylight=mood==='day',paper=format==='art',split=format==='split';
    const ref=split?$('#against-light').value:'art';
    $('#compare-light').hidden=!split;
    const normal=daylight||ordinary(),mix=mixed();
    const meta=main[mood],label=watches[mood];
    const mainKey=!normal&&!mix&&!paper?meta.naturalFrame:mood;
    const state=split?'split':paper?'a':'b';
    const currentLights=names.filter(key=>enabled.has(key));
    const natural=!normal&&!enabled.size;
    $('#watch').textContent=label.chapter;
    $('#observe').textContent=label.observe;
    choose('#clock',mood);
    choose('#format',format);
    $('#mix').hidden=paper;
    $('#onpaper').hidden=!paper;
    $('#local-title').textContent=paper?'The original':'Harbour lights';
    $('#count').textContent=paper?'':(daylight?0:enabled.size)+' / '+names.length;
    $('#open-print').hidden=true;
    const disabled=daylight||paper;
    for(const b of $$('.switch')) {
      press(b,!disabled&&enabled.has(b.dataset.lamp));
      b.disabled=disabled;
    }
    for(const b of $$('.reset button,#base input'))b.disabled=disabled;
    $('#base input').checked=daylight||base;
    $('#base input').disabled=disabled||enabled.size===0;
    $('#lens').hidden=paper||!hasLens();
    $('#lens-note').hidden=paper||!hasLens();
    choose('#lens',String(lensValue()));
    press($('#isolate'),solo);
    press($('#natural'),natural&&!disabled);
    press($('#all'),normal&&!disabled);
    press($('#pins'),showPins);
    $('#pins').disabled=paper;
    $('.pins',frame).hidden=!showPins||paper;
    const flag=study.draft?'Working preview. ':'';
    const layers=study.light.stats[mood];
    const scale=layers?.preview?.reduction;
    $('#feedback').hidden=paper;
    $('#feedback').textContent=daylight?'Daylight keeps all eight circuits dark. Choose dawn or night to switch them on.':
      mix?flag+(solo?'Choose one circuit at a time. ':'')+'Light mix · '+(scale===1?'native resolution.':scale+'× reduction.'):
      natural?'Independent Cycles render with all local lights off.':
      flag+'Select Solo to see where one source sends its light.';
    if(lensValue())$('#feedback').textContent=(daylight?'Daylight · all local lights off. ':solo?'One source. ':'')+
      lensValue()+'% of incoming light spreads inside the lens.';
    $('#desk-note').textContent='The switches add measured contributions in linear light before the AgX display transform. Natural light includes the sky and '+(mood==='night'?'the moon.':'the sun.')+
      ' Switch off natural light to see a source and the surfaces it lights in isolation.';
    $('#limits').textContent=daylight?'All eight local passes were checked independently for residual light.':
      study.draft?layers.filtered?
        'This working preview combines denoised light passes. The switch settings share the same camera and exposure as the main print.':
        'This working preview averages unfiltered light passes. Fine reflections can look noisier than in the main print.':
      'The two endpoints use independent full renders. Intermediate combinations use '+(scale===1?'full resolution':'reduced')+', denoised passes. With all eight groups off the estimate differs from a separate render by '+
      fmt(meta.check.frame.mean)+' levels per colour channel on average, on a 0–255 display scale. Expect more variation in narrow reflections.';
    try{
      const [left,right,table]=await Promise.all([
        state==='b'?null:ref==='art'?retrieve(mood+'-art',label.name+' concept painting of the signal, hydrofoil and gate.'):
          retrieve(ref,watches[ref].name+' reference render of the tidal inlet.'),
        state==='a'||mix?null:retrieve(mainKey,label.name+' render of the tidal inlet beneath the ringed planet.'),
        mix?mixer(mood):null
      ]);
      if(!last(token))return;
      const canvas=$('canvas',frame);
      $('.left',frame).replaceChildren(...(left?[left]:[]));
      $('.right',frame).replaceChildren(...(right?[right]:[]));
      canvas.hidden=!mix;
      size(frame,paper?mood+'-art':mood);
      adjust(frame,state,ref==='art'?'Painting':watches[ref].name,'B · '+label.name+(mix?' mix':''));
      if(mix){
        canvas.width=table.width;
        canvas.height=table.height;
        const ctx=canvas.getContext('2d',{alpha:false});
        const data=ctx.createImageData(table.width,table.height);
        table.paint(daylight?[]:currentLights,data.data,daylight||base,lensValue()/100);
        ctx.putImageData(data,0,0);
        canvas.toBlob(file=>{if(last(token)&&file)targetFile(null,file);});
      }else targetFile(paper?mood+'-art':mainKey);
      finish(frame);
    }catch(e){
      if(!last(token))return;
      if(mix){
        scatter=0;reset();remember();await harbour();
        $('#feedback').textContent='The mix needs browser support for decompression. The full renders remain available.';
      }else failed(frame,token,e);
    }
  }
  function relight() {remember();return harbour();}
  // Play the three authored views. Keep a custom circuit mix through the
  // daylight frame, where all local sources are off by construction.
  let playback;
  function pause(){
    clearInterval(playback);
    playback=null;
    const play=$('#play');
    play.title='Play the day';
    play.setAttribute('aria-label',play.title);
    press(play,false);
    $('path',play).setAttribute('d','m8 5 11 7-11 7z');
  }
  function step(direction){
    const times=['dawn','day','night'];
    mood=times[(times.indexOf(mood)+direction+times.length)%times.length];
    relight();
  }
  function play(){
    if(playback){pause();return}
    const button=$('#play');
    button.title='Pause the day';
    button.setAttribute('aria-label',button.title);
    press(button,true);
    $('path',button).setAttribute('d','M7 5h3v14H7zM14 5h3v14h-3z');
    step(1);
    playback=setInterval(()=>step(1),2200);
  }
  function makeControls() {
    $('#earlier').onclick=()=>step(-1);
    $('#later').onclick=()=>step(1);
    $('#play').onclick=play;
    $('#against-light').onchange=relight;
    document.addEventListener('click',event=>{
      if(playback&&!event.target.closest('#play'))pause();
    },true);
    $('#panorama input').addEventListener('input',pause);
    window.addEventListener('pagehide',pause);
    document.addEventListener('visibilitychange',()=>{if(document.hidden)pause()});
    for(const [key,title,desc,symbol,tone,x,y] of circuits){
      const on=el('span','start',icon(symbol),el('span','',el('strong','',title),el('small','',desc)));
      const b=el('button','switch',on,el('span','slide'));
      b.style.setProperty('--tone',tone);
      b.dataset.lamp=key;
      b.title=title+' · '+desc;
      b.onclick=()=>{
        if(solo)enabled=new Set([key]);
        else if(enabled.has(key))enabled.delete(key);
        else enabled.add(key);
        if(!enabled.size)base=true;
        relight();
      };
      const frame=$('#panorama');
      function halo() {
        if(showPins||frame.querySelector('.halo'))return;
        const mark=el('span','halo');
        mark.style.left=x+'%';mark.style.top=y+'%';mark.style.color=tone;
        $('.reel',frame).append(mark);
      }
      const clear=()=>$('.halo',frame)?.remove();
      b.onmouseenter=b.onfocus=halo;
      b.onmouseleave=b.onblur=clear;
      $('#circuits').append(b);
    }
    $('#natural').onclick=()=>{reset();enabled.clear();relight();};
    $('#all').onclick=()=>{reset();relight();};
    $('#isolate').onclick=()=>{
      if(solo){
        const prev=restore;reset();
        if(prev){enabled=prev.set;base=prev.base;}
      }else{
        restore={set:new Set(enabled),base};
        enabled=new Set([enabled.values().next().value||'Star']);solo=true;base=false;
      }
      relight();
    };
    $('#base input').onchange=e=>{base=e.target.checked;relight();};
    setChoice('#lens',value=>{scatter=Number(value);relight();});
    setChoice('#clock',key=>{mood=key;relight();});
    setChoice('#format',key=>{format=key;if(key==='art')showPins=false;relight();});
    $('#pins').onclick=()=>{showPins=!showPins;relight();};
    $('#locate').onclick=()=>{
      showPins=true;if(format==='art')format='model';
      relight();$('#harbour').scrollIntoView({block:'start'});$('#pins').focus({preventScroll:true});
    };
  }
  function branches(root,id,items,focus,icons=false){
    const append=(node,p)=>{
      const button=link('#detail='+p.tag,p.short||p.title);
      if(icons)button.append(icon('forward'));
      node.append(button);
    };
    const plan=guide.sections[id]||[];
    if(!plan.length){
      for(const p of items)append(root,p);
      return;
    }
    const grouped=new Set();
    for(const [name,tags] of plan){
      const chosen=tags.map(t=>items.find(p=>p.tag===t)).filter(Boolean);
      if(!chosen.length)continue;
      const label=el('summary','',name,el('span','',String(chosen.length)));
      const group=el('details','routes',label);
      if(focus&&tags.includes(focus))group.open=true;
      for(const p of chosen){
        append(group,p);grouped.add(p.tag);
      }
      root.append(group);
    }
    for(const p of items)if(!grouped.has(p.tag))append(root,p);
  }
  function directory(){
    for(const id of keys){
      const g=stops[id],target='#study='+id;
      const a=link(target,el('span','',g.number));
      a.append(g.short);
      $('#stops').append(a);
      const b=link(target,g.number);
      b.setAttribute('aria-label',g.short);
      b.title=g.short;
      b.style.left=g.position[0]+'%';b.style.top=g.position[1]+'%';
      $('#panorama .pins').append(b);
      const tile=link(target,photo(id+'/'+g.tile,g.short),'tile');
      tile.append(el('small','',icon(g.symbol),g.number+' · '+g.short),el('strong','',g.question));
      if(id==='fluids')tile.style.setProperty('--subject','50% 61%');
      if(id==='dust')tile.style.setProperty('--subject','50% 62%');
      const section=el('div','branch',tile);
      const extra=pairs.filter(p=>(p.workshop||p.secondary)&&p.study===id);
      if(extra.length){
        const list=el('div','experiments');
        branches(list,id,extra,null,true);
        section.append(list);
      }
      $('#shelves').append(section);
    }
    const mainPairs=pairs.filter(item=>!item.workshop&&!item.secondary);
    for(const item of mainPairs){
      const tile=link('#detail='+item.tag,photo(item.tag+'-1',item.labels[1]),'folio');
      tile.append(el('div','',el('strong','',item.title),el('p','',item.caption),el('span','','Compare',icon('forward'))));
      $('#close-list').append(tile);
    }
    $('.crossings').hidden=!mainPairs.length;
    for(const [i,[key,label]] of paintings.entries()) {
      const button=link('#view=art&plate='+key,photo(key,label));
      button.append(el('span','',el('span','order','0'+(i+1)),el('strong','',label)));
      $('#paint-list').append(button);
    }
  }
  function showArt(){
    const [key,label,text]=paintings.find(p=>p[0]===artId);
    $('#painting-title').textContent=label;
    $('#painting-note').textContent=text;
    const watch=key.split('-')[0];
    const compared=Object.hasOwn(watches,watch);
    const target=$('#compare-art');
    target.hidden=!compared;
    if(compared)target.href=camera(watch,'split');
    current('#paint-list a',a=>a.hash.endsWith('='+key));
    return display($('#painting'),'b',key,key,[text,text]);
  }
  function studyLink(sign){
    return '#study='+keys[(keys.indexOf(active)+sign+keys.length)%keys.length];
  }
  // Survey coordinates are in raw source pixels. The circles locate the
  // measurement centres. Their drawn size is independent of aperture size.
  const reading=$('#sampling'),survey=$('#locations'),legend=$('#readout');
  const markButtons=$$('#sampling button');
  let markers='off';
  let lastSites;
  // Evaluate the measurement aperture in source pixels. The two images
  // and the SVG share one transform. The wipe stays in viewport coordinates.
  const lensButton=$('#enlarge-area'),view=$('#study-frame');
  let magnified='',frameCentre=50;
  function locationBox(key){
    const p=activePair;
    if(!p||!key)return;
    const site=p.sites?.find(t=>t.key===key);
    const tuft=p.locations?.find(t=>String(t.id)===key);
    let list=site?.shapes;
    if(!list&&tuft)list=[{ring:[tuft.x,tuft.y,0,38]}];
    if(!list&&p.locations&&key==='centres')list=p.locations.map(t=>({ring:[t.x,t.y,0,12]}));
    if(!list&&p.locations&&key==='strips'){
      const [[x,y],[u,v]]=study.locker.strip;
      const scale=plates[p.tag+'-0'].width/720;
      list=[{rect:[Math.min(x,u),Math.min(y,v)-132*scale,Math.max(x,u),Math.max(y,v)+16*scale]}];
    }
    if(!list&&p.zones){
      if(key==='treads')list=p.zones.slice(0,4);
      else if(/^step[1-5]$/.test(key))list=[p.zones[+key.slice(4)-1]];
    }
    if(!list?.length||!list[0])return;
    let l=Infinity,r=-Infinity,t=Infinity,b=-Infinity;
    function extend(x,y,u,v){
      l=Math.min(l,x);r=Math.max(r,u);t=Math.min(t,y);b=Math.max(b,v);
    }
    for(const shape of list){
      if(shape.rect)extend(...shape.rect);
      else if(shape.runs)for(const [x,y,n] of shape.runs)extend(x,y,x+n,y+1);
      else if(shape.ring){
        const [x,y,,m]=shape.ring;
        extend(x-m,y-m,x+m,y+m);
      }
    }
    return Number.isFinite(l+r+t+b)?[l,t,r,b]:null;
  }
  function focusPair(key='',adjustCut=true){
    const fallback=activePair?.sites?.[0]?.key||(activePair?.locations?'203':activePair?.zones?'step2':'');
    const focus=locationBox(key);
    const reel=$('.reel',view);
    magnified=focus?key:'';
    lensButton.hidden=!fallback;
    lensButton.title=focus?'Show the full frame':'Magnify the measuring area';
    lensButton.setAttribute('aria-label',lensButton.title);
    press(lensButton,Boolean(focus));
    lensButton.dataset.aim=markers!=='off'?markers:fallback;
    let transform='none';
    reel.classList.toggle('magnified',!!focus);
    const centre=activePair?.locations?.find(t=>String(t.id)===markers);
    if(centre)for(const e of survey.children)e.removeAttribute('transform');
    frameCentre=50;
    const box=focus||locationBox(markers==='off'?fallback:markers);
    if(box){
      const [l,t,r,b]=box,{width:w,height:h}=plates[activePair.tag+'-0'];
      const x=(l+r)/2/w,y=(t+b)/2/h;
      const z=focus?Math.max(1,Math.min(4.5,.80*w/Math.max(1,r-l),.80*h/Math.max(1,b-t))):1;
      const shift=centre=>Math.min(0,Math.max(1-z,.5-z*centre));
      if(focus)transform='translate('+(100*shift(x))+'%, '+(100*shift(y))+'%) scale('+z+')';
      const point=activePair?.locations?.some(t=>String(t.id)===(focus?key:markers));
      frameCentre=Math.round(100*Math.max(.1,Math.min(.9,z*x+shift(x)-(point?(focus ? .10 : .044):0))));
      // The pointers have no physical size. Keep their captions in frame.
      if(centre&&z>1)for(const e of survey.children)e.setAttribute('transform',
        'translate('+centre.x+' '+centre.y+') scale('+(1/Math.pow(z,.8))+') translate('+(-centre.x)+' '+(-centre.y)+')');
    }
    reel.style.setProperty('--inspect',transform);
    if(adjustCut){$('input',view).value=frameCentre;cut(view);}
  }
  lensButton.onclick=()=>{focusPair(magnified?'':lensButton.dataset.aim);remember();};
  function showMark(key){
    measureView(key);
    if(key!=='off')focusPair(magnified?key:'');
    else if(!magnified)focusPair('',false);
    remember();
  }
  function siteButtons(sites){
    if(lastSites===sites)return;
    for(const b of $$('#sampling [data-site]'))b.remove();
    lastSites=sites;
    for(const s of sites||[]){
      const button=el('button','',s.label);
      button.type='button';
      button.dataset.site='';
      button.dataset.mark=s.key;
      button.onclick=()=>showMark(s.key);
      markButtons[0].parentNode.append(button);
    }
  }
  function measureView(name){
    const wet=Boolean(activePair?.zones?.length);
    const sites=activePair?.sites;
    siteButtons(sites);
    const visible=wet||Boolean(activePair?.locations?.length||sites?.length);
    for(const b of markButtons)b.hidden=b.dataset.mark!=='off'&&(Boolean(sites)||b.hasAttribute('data-water')!==wet);
    const markOptions=$$('#sampling button').filter(b=>!b.hidden).map(b=>b.dataset.mark);
    reading.hidden=!visible;
    markers=visible?oneOf(name,markOptions,'off'):'off';
    survey.replaceChildren();
    survey.style.display=markers==='off'?'none':'block';
    legend.textContent='';
    for(const button of $$('#sampling button'))press(button,button.dataset.mark===markers);
    if(markers==='off')return;
    const {width:w,height:h}=plates[activePair.tag+'-0'];
    survey.setAttribute('viewBox','0 0 '+w+' '+h);
    function draw(tag,attrs,cls,text=''){
      const node=document.createElementNS(survey.namespaceURI,tag);
      for(const [k,v] of Object.entries(attrs))node.setAttribute(k,v);
      node.setAttribute('class',cls);
      node.textContent=text;
      survey.append(node);
    }
    function note(title,result){
      legend.append(el('strong','',title),el('span','',result));
    }
    if(sites){
      const site=sites.find(s=>s.key===markers);
      for(const [j,region] of site.shapes.entries()){
        const ink=j%2?'aqua':'honey';
        if(region.runs){
          const d=region.runs.map(([x,y,len])=>'M'+x+' '+y+'h'+len+'v1h-'+len+'z').join('');
          draw('path',{d},ink+' footprint');
        }else if(region.rect){
          const [l,t,r,b]=region.rect;
          draw('path',{d:'M'+l+' '+t+'H'+r+'V'+b+'H'+l+'Z'},ink);
        }else{
          const [cx,cy,a,b]=region.ring;
          if(a>0)draw('circle',{cx,cy,r:a},ink);
          draw('circle',{cx,cy,r:b},ink);
        }
      }
      note(site.name,site.explain);
      return;
    }
    if(wet){
      const index=markers==='treads'?-1:Number(markers.slice(4))-1;
      const n=activePair.zones.length;
      for(const [j,z] of activePair.zones.entries()){
        if(index!==-1&&index!==j)continue;
        const d=z.runs.map(([x,y,len])=>'M'+x+' '+y+'h'+len+'v1h-'+len+'z').join('');
        const ink=j===n-1?'aqua':'honey';
        draw('path',{d},ink+' footprint');
        draw('text',{x:z.x,y:z.y+9,'text-anchor':'middle'},ink,j===n-1?'Sea':'#'+(j+1));
      }
      if(index===-1){
        note('Fixed measuring areas','The four gold patches follow the tops of the steps. The blue patch is a control in open water. For a reading, select a depth.');
      }else{
        const z=activePair.zones[index];
        const repeats=z.depth===null?'A repeat near zero is expected when there is almost no signal.':
          'The changes correlate by '+fmt(z.repeat,3)+' in the print and '+fmt(z.rawRepeat,3)+' in raw light.';
        note(z.label+' · '+z.count.toLocaleString('en-US')+' pixels',
          'Switching focusing on changes brightness by '+fmt(z.pairs[0].codes,2)+' levels on average in the first pair and '+
          fmt(z.pairs[1].codes,2)+' in the repeat. Both use absolute differences. '+repeats);
      }
      return;
    }
    const {disks,strip,meters}=study.locker;
    if(markers==='strips'){
      const [[x,y],[u,v]]=strip,sy=w/720,dy=9*sy;
      for(const [label,offset,colour] of [['Shaft',0,'honey'],['Above',-116*sy,'aqua']]){
        const a=y+offset,b=v+offset;
        const points=[x,a-dy,u,b-dy,u,b+dy,x,a+dy].join(' ');
        draw('polygon',{points},colour);
        draw('text',{x:x+2,y:a-54},colour,label);
      }
      note('Open to closed',fmt(meters.shaft.loss*100,1)+'% less light through the lower strip and '+
        fmt(meters.above.loss*100,1)+'% less above. Each strip covers '+meters.shaft.pixels.toLocaleString('en-US')+' pixels.');
      return;
    }
    if(markers==='centres'){
      for(const p of activePair.locations)draw('circle',{cx:p.x,cy:p.y,r:12},
        Math.min(p.open,p.repeat)>disks.threshold?'honey':'aqua');
      note('Sun at the centre','Gold marks the '+disks.direct.both+' tufts that clear the threshold in both open exposures. Blue marks the smaller tuft that misses it. The rings show locations.');
      return;
    }
    const p=activePair.locations.find(v=>String(v.id)===markers);
    if(!p)return;
    const ink=p.id===203?'honey':'aqua';
    draw('circle',{cx:p.x,cy:p.y,r:23},ink);
    draw('path',{d:'M'+(p.x+16)+' '+(p.y-16)+'l47 -47 h61'},ink);
    draw('text',{x:p.x+67,y:p.y-79},ink,'#'+p.id);
    note(p.area.toFixed(2)+' px² · '+p.samples+'/'+study.locker.survey.dawn.samples+' rays',
      'Open '+fmt(p.open,4)+' · Shut '+fmt(p.closed,4)+' · Repeat '+fmt(p.repeat,4)+
      '. Each reading subtracts the matching frame without tufts. The threshold is '+disks.threshold+'.');
  }
  for(const button of $$('#sampling button'))button.onclick=()=>{
    showMark(button.dataset.mark);
  };
  const seats=['day','dawn','night'];
  const letters=['A','B','C','D'];
  const hourTitle=t=>t[0].toUpperCase()+t.slice(1);
  const stack=t=>pairs.find(p=>p.tag===(t==='day'?'globe':'globe-'+t));
  const picks=new Map(seats.map(h=>[h,new Set()]));
  let seat='day',card='A',shown=false;
  const blindURL=h=>'#view=blind&hour='+h;
  function showKey(){
    $('#key-sheet').hidden=!shown;
    $('#reveal').textContent=shown?'Hide the key':'Show the key';
    $('#reveal').setAttribute('aria-expanded',String(shown));
    $('#vote').disabled=shown;
    $('#ballot-tables').replaceChildren();
    if(!shown)return;
    for(const hour of seats){
      const p=stack(hour),slip=picks.get(hour),first=[...slip][0]||'A';
      const rows=el('div','');
      rows.append(el('h3','',hourTitle(hour)));
      for(const tag of letters){
        const id=p.blind[tag];
        rows.append(el('p',slip.has(tag)?'picked':'',
          el('span','mono',tag),el('span','',p.labels[id]),el('small','',slip.has(tag)?'Pick':'')));
      }
      const second=[...slip][1]||letters.find(k=>k!==first&&p.blind[k]==='1')||letters.find(k=>p.blind[k]==='0');
      rows.append(link('#detail='+p.tag+'&a='+p.blind[first]+'&b='+p.blind[second],'Compare '+first+' and '+second+' ›'));
      $('#ballot-tables').append(rows);
    }
  }
  function reviewPicks(){
    const vote=$('#vote'),marked=picks.get(seat).has(card);
    press(vote,marked);
    vote.textContent=(shown?(marked?'Picked ':'Viewing '):marked?'Remove ':'Pick ')+card;
    $('#ballot-box').replaceChildren(...seats.map(hour=>el('div','',
      el('span','',hourTitle(hour)),el('strong','',[...picks.get(hour)].sort().join(' · ')||'—'))));
    for(const b of $$('#four-crowns button')){
      const letter=b.dataset.letter;
      b.classList.toggle('picked',picks.get(seat).has(letter));
      press(b,card===letter);
    }
    showKey();
  }
  function viewCard(k,save=true){
    card=k;
    choose('#specimen-letters',card);
    if(save)replace({view:'blind',hour:seat,letter:card});
    reviewPicks();
    const p=stack(seat),id=p.blind[card];
    const label=shown?p.labels[id]:'Print '+card;
    return display($('#blind-frame'),'a',p.tag+'-'+id,null,[label,''],[card,'']);
  }
  function sit(h,k='A',save=true){
    seat=h;
    choose('#sittings',h);
    const p=stack(h);
    const panel=$('#four-crowns');
    panel.replaceChildren(...letters.map(id=>{
      const im=photo(p.tag+'-'+p.blind[id],hourTitle(h)+' · '+id,true);
      const b=el('button','',im,el('span','mono',id));
      b.type='button';
      b.dataset.letter=id;
      b.onclick=()=>viewCard(id);
      return b;
    }));
    return viewCard(k,save);
  }
  setChoice('#sittings',h=>sit(h));
  setChoice('#specimen-letters',k=>viewCard(k));
  $('#vote').onclick=()=>{
    if(shown)return;
    const set=picks.get(seat);
    if(set.has(card))set.delete(card);
    else set.add(card);
    reviewPicks();
  };
  $('#reveal').onclick=()=>{
    shown=!shown;
    viewCard(card);
    if(shown)$('#key-sheet').scrollIntoView({block:'nearest'});
  };
  function pairList() {
    return activePair?(activePair.matches||[['Both exposures','0','1']]):stops[active].pairs;
  }
  function readings(a,b){
    const block=$('#pair-reading'),d=activePair?.readings;
    block.hidden=!d;
    if(!d)return;
    $('caption',block).textContent=d.title;
    const cols=[a,b].map((o,i)=>{
      const th=el('th','',String.fromCharCode(65+i)+' · '+o.label);
      th.scope='col';
      return th;
    });
    const what=el('th','','Measurement');
    what.scope='col';
    $('thead',block).replaceChildren(el('tr','',what,...cols));
    $('tbody',block).replaceChildren(...d.rows.map((key,i)=>{
      const label=el('th','',key);
      label.scope='row';
      return el('tr','',label,...[a,b].map(o=>el('td','',String(d.columns[o.value][i]))));
    }));
    $('p',block).textContent=d.note;
  }
  function presentPair(update=false){
    const l=$('#left').value,r=$('#right').value;
    if(update)remember();
    const [a,b]=[l,r].map(id=>options.find(item=>item.value===id));
    readings(a,b);
    choose('#mode',mode);
    for(const button of $$('#presets button'))press(button,button.dataset.a===l&&button.dataset.b===r);
    const frame=$('#study-frame');
    return display(frame,mode,a.key,b.key,[a.label,b.label]);
  }
  function protocol(pairs) {
    const list=$('#method');
    list.replaceChildren();
    for(const [title,body] of pairs)if(body)list.append(el('dt','',title),el('dd','',body));
  }
  function loadStudy(params){
    const topic=stops[active], record=studies[active];
    current('#stops a',a=>a.hash==='#study='+active);
    const strip=$('#stops'),tab=$('[aria-current]',strip);
    strip.scrollLeft=tab.offsetLeft-strip.offsetLeft-30;
    $('#question').textContent=activePair?.title||topic.question;
    $('#series').textContent=activePair?(activePair.series||'Assembled harbour'):'Study '+topic.number+' · '+topic.short;
    $('#previous').href=activePair?'#view=harbour':studyLink(-1);
    $('#next').href=activePair?'#study='+active:studyLink(1);
    $('#previous').title=activePair?'Return to the harbour':'Previous study';
    $('#next').title=activePair?topic.short:'Next study';
    for(const a of [$('#previous'),$('#next')])a.setAttribute('aria-label',a.title);
    options=activePair?activePair.labels.map((label,i)=>({value:String(i),label,key:activePair.tag+'-'+i})):
      record.plates.map(p=>({...p,value:p.key.slice(active.length+1)}));
    const valid=options.map(p=>p.value);
    const presets=pairList().filter(([,a,b])=>valid.includes(a)&&valid.includes(b));
    const start=activePair?['0','1']:topic.start;
    const choice=[oneOf(params.get('a'),valid,start[0]),oneOf(params.get('b'),valid,start[1])];
    for(const [i,node] of [$('#left'),$('#right')].entries()){
      node.replaceChildren(...options.map(p=>new Option(p.label,p.value)));
      node.value=choice[i];
      node.onchange=()=>{mode='split';presentPair(true);};
    }
    $('#presets').replaceChildren(...presets.map(([label,a,b])=>{
      const button=el('button','',label);
      button.dataset.a=a;button.dataset.b=b;
      button.onclick=()=>{
        $('#left').value=a;$('#right').value=b;
        $('#study-frame input').value=frameCentre;
        mode='split';presentPair(true);
      };
      return button;
    }));
    $('#presets').hidden=presets.length<2;
    measureView(params.get('marks'));
    focusPair(markers!=='off'&&params.has('zoom')?markers:params.get('zoom'),false);
    const links=$('#related');
    links.replaceChildren();
    if(active==='glass'&&stack('day')?.blind)links.append(link(blindURL(activePair?.tag==='globe-dawn'?'dawn':activePair?.tag==='globe-night'?'night':'day'),'Try without labels'));
    if(activePair)links.append(link('#study='+active,'Study '+topic.number+' · '+topic.short));
    branches(links,active,pairs.filter(p=>p.study===active&&p!==activePair),activePair?.tag);
    if(!portable){
      links.append(link('synthesis/index.html#'+active,'Field notes'));
      for(const bench of topic.benches)links.append(link('../../concepts/transport/index.html#study='+bench,guide.concepts[bench]));
      $('#record').href=activePair?.notes||active+'/README.md';
    }
    $('#result-heading').textContent=activePair?.workshop?'What changed':activePair?'At the gate':'Study findings';
    if(activePair?.tag==='locker'){
      const {record:ex,meters,disks}=study.locker;
      const percent=x=>fmt(100*x,1)+'%';
      const result=meters?'Across '+meters.shaft.pixels.toLocaleString('en-US')+' pixels, the closed shutter reduces mean brightness in the shaft by '+
        percent(meters.shaft.loss)+'. A strip above it dims by '+percent(meters.above.loss)+'.':
        'With the louvre shut, the shaft recedes and a few small fibres remain visible. Light still enters through the front of the drum.';
      $('#result').textContent=result;
      $('#look').textContent=topic.look;
      protocol([
        ['Change',activePair.caption],
        ['Held',ex.size.join(' × ')+' pixels · '+ex.samples+' samples · '+ex.exposure+' EV · '+ex.device.backend+'. The same harbour, camera, sky and lamp settings.'],
        ['Sun path','At a dawn bearing of 25° a gate pier blocks all sampled rays to the fibres. At 22.5° at least part of the sun reaches 52 fibre centres. Raising the blind blocks them all.'],
        ['Repeated locations',disks?disks.direct.both+' of the '+disks.direct.n+' centres facing the sun cleared the local threshold in both sample sets. The measurement subtracts a matched frame with the individual fibres removed.':''],
        ['Shaded tufts',disks?disks.direct.shut+' of '+disks.direct.n+' register in the single closed subtraction. All '+disks.direct.n+' are brighter in both open comparisons. The +1.75 EV display shows denoised images. The readings use raw linear light.':''],
        ['Limit','The 25° component study has a different environment and aperture path. Compare the shutter within each series. The detection threshold measures a change in signal. Visual contrast also depends on display size.']
      ]);
    }else if(activePair){
      $('#result').textContent=activePair.result||activePair.caption;
      if(activePair.caution)$('#result').prepend(el('strong','notice',activePair.caution));
      $('#look').textContent=activePair.look||topic.look;
      const table=activePair.meters?.map(m=>m.depth===null?'Open water '+fmt(m.meanAbsolute,2):
        fmt(m.depth,2)+' m · '+fmt(m.meanAbsolute,2)).join('  /  ');
      protocol([['Change',activePair.caption],['Held',activePair.held],
        ['Mean absolute change in display levels',table],['Limit',activePair.limit],['Next test',activePair.next]]);
    }else{
      $('#result').textContent=record.result;
      $('#look').textContent=topic.look;
      protocol([['Control',record.control],['Field',record.field],['Held',record.held],['Limit',record.limits],['Next test',record.next]]);
    }
    const refs=activePair?.sources||record.sources;
    $('#refs').replaceChildren(...refs.map(({url,title,use})=>{
      const a=link(url,title);
      a.append(' ',icon('open'));a.target='_blank';a.rel='noopener noreferrer';
      return el('div','',a,el('p','',use));
    }));
    mode=oneOf(params.get('mode'),['a','b','split'],'split');
    $('#study-frame input').value=params.get('at')||frameCentre;
    return presentPair();
  }
  setChoice('#mode',name=>{mode=name;presentPair(true);});
  $('#swap').onclick=()=>{
    const a=$('#left'),b=$('#right');
    [a.value,b.value]=[b.value,a.value];
    presentPair(true);
  };
  function ledger(){
    const days=Object.keys(watches);
    for(const k of days){
      const w=watches[k];
      const a=link(camera(k),photo(k,w.name+' at the gate'));
      a.append(el('span','',w.name+' · '+main[k].natural.source.split(' · ').pop()+' at '+fmt(main[k].natural.elevation,1)+'°'));
      $('#lineup').append(a);
    }
    const head=el('tr','',el('th','','Source'),...days.map(k=>el('th','',watches[k].name)));
    const body=el('tbody','');
    for(const [key,label] of [['Natural','Natural'],...circuits]){
      const row=el('tr','',el('td','',label));
      for(const k of days){
        const y=main[k].passes.stats[key].meanY;
        row.append(el('td','',y===0?'0':y>=.01?fmt(y,4):y.toPrecision(2)));
      }
      body.append(row);
    }
    const unit=main.dawn;
    const info=unit.size.join(' × ')+' · '+unit.samples+' samples per pixel · '+unit.volumeBounces+
      ' volume bounces · seed '+unit.seed+'. Cycles '+unit.version+' on '+unit.device.device+
      '. The viewpoint and exposure stay fixed. All local emitters are disabled by day.';
    $('#audit').append(el('p','',info),el('table','',el('thead','',head),body),
      el('p','','Each entry is the frame mean of one raw pass in scene-linear luminance units. Total light over the frame can be small for a bright point. Inspect the surface it lights before drawing conclusions.'));
    const note=(heading,text)=>$('#caveats').append(el('h3','',heading),el('p','',text));
    if(study.draft)note('Working edition','The harbour is a trial. The decisions above also draw on separate comparisons. Use each comparison to see what changed and which camera and lights were held fixed.');
    note('Geometry and light','The dawn colours in a painting cannot establish the brightness of a real beam. The paintings set the direction for the model. The printed and measured images come from geometry in Cycles.');
    note('Clear-night control','Keep the low sea smoke, the spray and the thin offshore air. The next fog experiment would add a separate bank between the two towers. Compare visibility of each lantern against visibility of its beam.');
    note('Reading the glass','The jewel, coating and fluids are three different tests. Emission, a response to an excitation source and a halo added in the display are different effects.');
    for(const id of keys){
      const topic=stops[id],decision=guide.decisions[id];
      const a=link('#study='+id,el('span','mono','Study '+topic.number));
      a.append(topic.short);
      const what=el('div','ruling',el('h3','',decision.title),el('p','',decision.why));
      const proof=link('#'+decision.proof[0],decision.proof[1],'evidence');
      proof.append(icon('forward'));
      const limit=el('div','restriction',el('p','',decision.limit),proof);
      $('#register').append(el('article','',a,what,limit));
    }
  }
  function enlarge(wide){
    expanded=wide;
    document.body.classList.toggle('expanded',wide);
    for(const b of $$('.expand')){
      b.title=wide?'Restore layout':'Expand image';
      b.setAttribute('aria-label',b.title);
      b.replaceChildren(icon(wide?'close':'expand'));
    }
    window.scrollTo(0,0);
  }
  $$('.expand').forEach(button=>button.onclick=()=>enlarge(!expanded));
  async function route(first=false){
    pause();
    const params=new URLSearchParams(location.hash.slice(1));
    activePair=pairs.find(p=>p.tag===params.get('detail'));
    page=params.has('study')||activePair?'study':oneOf(params.get('view'),['harbour','art','ledger','blind'],'harbour');
    if(page==='blind'&&!seats.every(s=>stack(s)?.blind))page='harbour';
    if(expanded)enlarge(false);
    current('#route a',a=>a.dataset.route===(page==='blind'?'study':page));
    for(const area of $$('main>section'))area.hidden=area.id!==page;
    ++serial;
    let pending;
    if(page==='harbour'){
      reset();
      mood=oneOf(params.get('mood'),Object.keys(watches),'dawn');
      format=oneOf(params.get('format'),['model','art','split'],'model');
      scatter=Number(oneOf(params.get('scatter'),['0','1','4','12'],'0'));
      $('#against-light').value=oneOf(params.get('ref'),['art','dawn','day','night'],'art');
      showPins=params.get('map')==='1'&&format!=='art';
      $('#panorama input').value=params.get('at')||50;
      if(params.has('lights')&&mood!=='day'){
        const requested=params.get('lights').split(',');
        enabled=new Set(names.filter(k=>requested.includes(k)));
        if(!enabled.size&&!requested.includes('none'))reset();
        base=!enabled.size||params.get('base')!=='0';
        solo=params.get('solo')==='1'&&enabled.size===1;
      }
      pending=harbour();
    }else if(page==='blind'){
      pending=sit(oneOf(params.get('hour'),seats,'day'),oneOf(params.get('letter'),letters,'A'),false);
    }else if(page==='study'){
      active=activePair?.study||oneOf(params.get('study'),keys,'dust');
      pending=loadStudy(params);
    }else if(page==='art'){
      artId=oneOf(params.get('plate'),paintings.map(p=>p[0]),'dawn-art');
      pending=showArt();
    }
    const heading=$('#'+page+' h1');
    document.title=heading.textContent+' · The Tide Gate · Materials Explorer';
    if(!portable)window.dispatchEvent(new Event('mx-scene-change'));
    $('main').setAttribute('aria-labelledby',heading.id);
    if(!first){window.scrollTo(0,0);heading.focus({preventScroll:true});}
    await pending;
  }
  window.addEventListener('keydown',e=>{
    if(e.defaultPrevented||e.metaKey||e.ctrlKey||e.altKey||e.isComposing)return;
    if(e.key==='Escape'&&expanded){enlarge(false);return;}
    if(e.target.closest('input,select,textarea,[contenteditable=true],dialog'))return;
    if(page==='blind'){
      const k=e.key.toUpperCase();
      if(letters.includes(k)){e.preventDefault();viewCard(k);}
      return;
    }
    if(page!=='study')return;
    const k=({a:'a',s:'split',b:'b'})[e.key.toLowerCase()];
    if(k){mode=k;presentPair(true);e.preventDefault();}
  });
  $('#blind-link').hidden=!seats.every(h=>stack(h)?.blind);
  directory();
  makeControls();
  ledger();
  window.addEventListener('hashchange',()=>route());
  route(true);
})();
