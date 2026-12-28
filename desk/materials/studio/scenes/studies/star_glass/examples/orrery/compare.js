(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const items = selector => [...document.querySelectorAll(selector)];
  const {frames,tracking} = window.orbitPhotos;
  const dawn = '0615-off';
  const night = '0000-on';
  const names = {desk:'2×',room:'Room',pair:'6×'};
  const descriptions = {
    held:['Original','Bright trails on a cloudy sky','Look at the gold routes above and below the pair. They join the smaller points with almost the same emphasis as the transit.'],
    vault:['Pierced sky','Curved mask and separate tips','The small lights are set into a dish. Watch them fade at its edges. Two dark stems run back from the illuminated pair.'],
    rete:['Star pointers','An inclined rule over the dish','A second layer appears behind the transit. Follow the short brass pointers and check how close one comes to the left star.'],
    orbit:['Shared carrier','Both seats on one inclined circle','Look behind the left star. The two sides of the brass carrier return to the same small hub. Follow the route into the other seat.'],
    spark:['Cut stars','A cut core inside each glass ball','Find the pale and warm centres, then the five larger markers on the lead. Tiny raised tips sit forward of the points sunk into the blue bowl.'],
    flute:['Fluted stars','A pressed mirror behind each core','Watch how each small source reflects in folds of polished metal. The two sets of creases have different orientations. The seats and the transit stay in the same places.'],
    eclipse:['Shaded pair','One hood and a crossing behind the wire','Watch the upper left edge of the cool star. A curved guard covers part of it. One small light is tucked behind the route beside the middle division.'],
    chart:['Chart pointers','Gold and silver tips over the same sky','Find the seated light behind the route. Follow the short metal hands between the warmer points above and the cooler points below. Compare the same glass with the hands removed.'],
    almanac:['Linked stars','Five folds in blue, six in gold','Look at the blue star under its lip. A warm point peeks around the wire halfway across. Follow the metal links between the smaller lights above and below.']
  };
  const lookup = (model,light,view) => frames[model+'-'+light+'-'+view];
  const peers={chart:'eclipse',almanac:'chart'};
  const models = Object.keys(descriptions).filter(name=>lookup(name,dawn,'desk'));
  const chosen = 'almanac';
  const routes = Object.keys(tracking);
  let anchor = routes.find(key=>key===chosen+'-'+dawn) || routes[0];
  const ui = {model:chosen,base:'held',view:'desk',light:dawn,split:false,side:'centre',
              phoneLight:dawn,phoneView:'desk',focusLight:dawn};
  let fileUrl;
  function locationState() {
    const params = new URLSearchParams(location.hash.slice(1));
    const model=params.get('model');
    if(!models.includes(model))return;
    ui.model=model;
    ui.light=params.get('light')===night ? night : dawn;
    ui.view=Object.hasOwn(names,params.get('view')) ? params.get('view') : 'desk';
    ui.split=params.get('compare')==='1';
    ui.base=ui.split && params.get('base')===peers[ui.model]?peers[ui.model]:'held';
  }
  function save() {
    const fragment = new URLSearchParams({model:ui.model,view:ui.view,light:ui.light});
    if(ui.split)fragment.set('compare','1');
    if(ui.split && ui.base!=='held')fragment.set('base',ui.base);
    history.replaceState(null,'','#'+fragment);
  }
  function select(kind,value) {
    for(const button of items('[data-'+kind+']'))button.setAttribute('aria-pressed',String(button.getAttribute('data-'+kind)===value));
  }
  function setImage(id,image,alt) {
    const node=$(id);
    node.width=image.width;
    node.height=image.height;
    if(node.getAttribute('src')!==image.file)node.src=image.file;
    node.alt=alt;
  }
  function seam() {
    const x=Number($('position').value);
    $('window').style.setProperty('--x',x+'%');
    $('seam').hidden=!ui.split || x===0 || x===100;
    $('names').hidden=!ui.split;
    $('names').firstElementChild.hidden=x<22;
    $('candidate').hidden=x>78;
    $('names').style.justifyContent=x<22?'end':'space-between';
    $('position').setAttribute('aria-valuetext',x+' percent '+descriptions[ui.base][0]+', '+(100-x)+' percent '+descriptions[ui.model][0]);
  }
  function draw(update=true) {
    if(!lookup(ui.model,ui.light,ui.view))ui.light=dawn;
    if(!lookup(ui.model,ui.light,ui.view))ui.view='desk';
    const entry=lookup(ui.model,ui.light,ui.view);
    const direct=peers[ui.model] && lookup(peers[ui.model],ui.light,ui.view);
    if(!direct || ui.base!==peers[ui.model])ui.base='held';
    const held=lookup(ui.base,ui.light,ui.view);
    if(ui.model==='held' || !held)ui.split=false;
    const label=descriptions[ui.model];
    $('question').textContent=label[2];
    select('model',ui.model);
    $('interior').value=ui.model;
    select('view',ui.view);
    select('light',ui.light);
    for(const node of items('[data-view]'))node.disabled=!lookup(ui.model,ui.light,node.dataset.view);
    for(const node of items('[data-light]'))node.disabled=!lookup(ui.model,node.dataset.light,ui.view);
    $('view-block').hidden=items('[data-view]:enabled').length<2;
    $('light-block').hidden=items('[data-light]:enabled').length<2;
    $('split').hidden=ui.model==='held' || !held;
    const main=ui.split && ui.base==='held';
    const alt=ui.split && ui.base===peers[ui.model];
    $('split').setAttribute('aria-pressed',String(main));
    $('split').textContent=main?'End comparison':'Compare original';
    $('against').hidden=!direct;
    $('against').textContent=alt?'End comparison':ui.model==='chart'?'Without pointers':'Earlier stars';
    $('against').setAttribute('aria-pressed',String(alt));
    $('names').firstElementChild.textContent=descriptions[ui.base][0];
    $('position').setAttribute('aria-label','Percentage of '+descriptions[ui.base][0]+' visible');
    $('before').hidden=$('position').hidden=!ui.split;
    $('candidate').textContent=label[0];
    const shot=ui.light===dawn?'06:15 · lamp off':'00:00 · lamp on';
    $('exposure').textContent=names[ui.view]+'  /  '+shot;
    setImage('image',entry,label[0]+', '+shot+', '+names[ui.view]);
    if(ui.split)setImage('original',held,'');
    $('full').href=entry.file;
    $('note').textContent=ui.split?'Drag across the glass or use the arrow keys to move the divider.':'Same room, lens and exposure. '+entry.width+' × '+entry.height+' native pixels.';
    seam();
    if(fileUrl)URL.revokeObjectURL(fileUrl);
    const file=JSON.stringify(entry.defaults['star-glass'],null,2)+'\n';
    fileUrl=URL.createObjectURL(new Blob([file],{type:'application/json'}));
    $('builder').href=ui.model==='held'?'../vitreous/study.py':'study.py';
    $('example').href=fileUrl;
    $('example').download='star-glass-'+ui.model+'.json';
    if(update)save();
  }
  function markup(tag,text) {
    const el=document.createElement(tag);
    el.textContent=text;
    return el;
  }
  const positions={ice:[381,671],amber:[1147,394],edge:[230,668],wire:[804,452]};
  const detail={
    held:'A broad white centre fills each opal. The colour comes from a shading change near the rim.',
    orbit:'A small, round light sits behind a clear surface. The two coloured bodies fade towards the edge.',
    spark:'Light passes through a cut inclusion. A folded metal reflector sits behind the inner stone.',
    flute:'Light from the small centre returns from a thin, fluted mirror. The mirror is pressed more deeply on the cool side.',
    eclipse:'The deeper star has a small metal shade on two brackets. The other bead stays open. Look for tapering reflections within both.',
    chart:'The two sources and the shade remain the same. Look at the smaller points beyond them. Each short metal vane aims at the next chart light.',
    almanac:'The left setting has a dark finish with two narrow bands of gold. The guard cuts into the blue light. Look for the broad reflection below its centre. The nearer, warmer glass stays open.'
  };
  function sample(entry,name) {
    const [x,y]=positions[name];
    const frame=markup('a','');
    frame.href=entry.file;
    frame.className='slice';
    const img=new Image(entry.width,entry.height);
    img.alt=(descriptions[entry.label]?.[0]||'Corrected polish')+' · '+({ice:'left star',amber:'right star',edge:'drilled edge',wire:'the fifteenth division'}[name]);
    img.src=entry.file;
    img.style.transform='translate('+(-x)+'px,'+(-y)+'px)';
    frame.append(img);
    return frame;
  }
  function focusView() {
    const primary=['held',chosen];
    const ready=primary.concat(models.filter(n=>!primary.includes(n)))
      .filter(name=>lookup(name,ui.focusLight,'pair'));
    $('focus').hidden=ready.length<2;
    $('focus-light').hidden=models.filter(name=>lookup(name,night,'pair')).length<2;
    select('focus-light',ui.focusLight);
    $('samples').replaceChildren();
    for(const name of ready){
      const entry=lookup(name,ui.focusLight,'pair');
      const row=markup('article','');
      row.className='pairRow';
      const text=markup('div','');
      text.className='pairCopy';
      const link=markup('a','Full 6× image ↗');
      link.href=entry.file;
      text.append(markup('h3',descriptions[name][0]),markup('p',detail[name]||descriptions[name][2]),link);
      row.append(sample(entry,'ice'),sample(entry,'amber'),text);
      $('samples').append(row);
    }
    const strand=lookup('flute',dawn,'pair'),point=lookup('almanac',dawn,'pair')||lookup('chart',dawn,'pair')||lookup('eclipse',dawn,'pair');
    $('crossing').hidden=!strand || !point || ui.focusLight!==dawn;
    if(strand && point && !$('bare-wire').children.length){
      $('bare-wire').append(sample(strand,'wire'));
      $('wire').append(sample(point,'wire'));
      $('wire-label').textContent=descriptions[point.label][0];
      if(point.label==='almanac' && lookup('chart',dawn,'pair')){
        $('wire-options').hidden=false;
        const choose=name=>{
          const earlier=lookup(name,dawn,'pair');
          $('bare-wire').replaceChildren(sample(earlier,'wire'));
          $('initial-wire-label').textContent=descriptions[name][0];
          $('wiring').textContent=name==='flute'?
            'In the second picture a warm point appears just left of the fifteenth bead, behind the wire. The large bead has a straight bore and a collar at each end.':
            'Both sleeves have the same bore and collars. The first glows throughout the glass. The second glows most strongly beside the wire. Look left of centre for the point behind it.';
          select('wire',name);
        };
        for(const node of items('[data-wire]'))node.onclick=()=>choose(node.dataset.wire);
        choose('flute');
      }
    }
    const route=routes.find(key=>tracking[key].crossing);
    $('follow').hidden=!route;
    if(route)$('follow').onclick=()=>{
      anchor=route;
      ui.side='centre';
      drawOrbit();
      $('target').value='crossing';
      locate();
    };
    const a=lookup('orbit',dawn,'pair'),b=lookup('lapped',dawn,'pair');
    $('mouth').hidden=!a || !b || ui.focusLight!==dawn;
    if(a && b && !$('rough').children.length){
      $('rough').append(sample(a,'edge'));
      $('lapped').append(sample(b,'edge'));
      const level=q=>q.portCheck[0].deficit.toFixed(1);
      const now=b.portCheck[0].deficit,amount=Math.abs(now).toFixed(1);
      const change=now<0?'brighter':'darker';
      $('dark-reading').textContent='The upper mark was '+level(a)+' brightness levels below its surroundings. With the bevel shaded separately, that patch is '+amount+' levels '+change+' than the surrounding blue.';
      const doc=JSON.stringify(b.defaults['star-glass'],null,2)+'\n';
      $('repairfile').href=URL.createObjectURL(new Blob([doc],{type:'application/json'}));
      $('repairfile').download='star-glass-lapped.json';
    }
  }
  for(const node of items('[data-focus-light]'))node.onclick=()=>{ui.focusLight=node.dataset.focusLight;focusView();};
  focusView();
  const targets=[['ice','Left star'],['amber','Right star'],['marker','15th marker'],['lifted','Raised tip'],['crossing','Crossing'],['high','Rear port']];
  const prompts={
    crossing:'Watch the little amber point and the fifteenth marker move past each other. In the centre image, the wire passes in front of the point.',
    marker:'The collar around the lead and the deeper lights move in opposite directions. The wire bows towards the eye at this point.',
    ice:'The lip and fingers stay on the glass. The reflected light can change position inside the ball.',
    amber:'The nearer glass ball travels further across these pictures than its companion. Look for changes in light along its edge.',
    lifted:'This tip stands on a fibre. Compare its travel with that of the small aperture farther back in the sphere.',
    high:'The hole is in the dished sky at the back. Its motion goes the other way from both main lights.'
  };
  function fixed(key) {
    const group=$('triplet');
    const chosen=key || (tracking[anchor].crossing?'crossing':'high');
    const identity=anchor+'-'+chosen;
    if(group.dataset.crop!==identity){
      group.dataset.crop=identity;
      group.replaceChildren();
      const label=targets.find(q=>q[0]===chosen)[1];
      $('fixed-on').textContent=label+' at three angles';
      $('witness-lesson').textContent=prompts[chosen];
      // Fixed pixel window in all three registered views. No per-image
      // alignment, synthetic displacement or added marks inside the crop.
      const [x,y]=tracking[anchor][chosen].front.map(Math.round);
      const w=168,h=112;
      for(const side of ['left','centre','right']){
        const entry=frames[anchor+'-'+side];
        const cap={left:'−8°',centre:'Front',right:'+8°'}[side];
        const btn=markup('button','');
        btn.dataset.pose=side;
        btn.setAttribute('aria-label','Open '+label+' at '+cap);
        const area=markup('span','');
        const pic=new Image(entry.width,entry.height);
        pic.alt='';
        pic.src=entry.file;
        pic.style.width=100*entry.width/w+'%';
        pic.style.left=100*(w/2-x)/w+'%';
        pic.style.top=100*(h/2-y)/h+'%';
        area.append(pic);
        btn.append(area,markup('span',cap));
        btn.onclick=()=>{ui.side=side;drawOrbit();};
        group.append(btn);
      }
    }
    select('pose',ui.side);
  }
  function locate() {
    const key=$('target').value;
    fixed(key);
    const target=$('locator');
    for(const row of items('#drift tr'))row.toggleAttribute('data-active',row.dataset.point===key);
    target.hidden=!key;
    if(!key)return;
    const frame=frames[anchor+'-'+ui.side];
    const sample=tracking[anchor][key];
    const [x,y]=ui.side==='centre'?sample.front:sample[ui.side].px;
    target.style.left=(100*x/frame.width)+'%';
    target.style.top=(100*y/frame.height)+'%';
    target.classList.toggle('main-star',key==='ice'||key==='amber');
  }
  $('target').onchange=locate;
  function drawOrbit() {
    if(!anchor)return;
    select('track',anchor);
    $('move').hidden=false;
    $('show-orbit').hidden=false;
    const one=frames[anchor+'-'+ui.side];
    select('side',ui.side);
    setImage('angle',one,descriptions[one.label][0]+', '+one.angle+' degrees');
    $('orbitlink').href=one.file;
    const when=one.frame===dawn?'at first light':'at midnight';
    $('tracking-label').textContent=descriptions[one.label][0]+' '+when+', '+one.width+' pixels across. Depth runs from the inner wall to the target in the front view. Compare the set depth with the fit from the two photographs. Shift is horizontal from −8° to +8°.';
    $('find-guide').textContent=tracking[anchor].crossing?'Use Locate to follow the Crossing. Step to either side to see a light emerge from behind the transit. The full images are unmarked.':'Choose Rear port under Locate. Step between the two views and compare its movement to the left star. The full images are unmarked.';
    $('drift').replaceChildren();
    const was=$('target').value;
    $('target').replaceChildren(new Option('Off',''));
    for(const [key,name] of targets){
      const row=tracking[anchor][key];
      if(!row)continue;
      $('target').append(new Option(name,key,false,was===key));
      const tr=document.createElement('tr');
      tr.dataset.point=key;
      const sign=x=>(x>0?'+':'')+x.toFixed(1);
      tr.append(markup('td',name),markup('td',row.wallMm.toFixed(1)),markup('td',row.fittedMm.toFixed(1)),markup('td',sign(row.observed)),markup('td',sign(row.predicted)));
      $('drift').append(tr);
    }
    locate();
  }
  for(const key of routes){
    const entry=frames[key+'-centre'];
    const label=descriptions[entry.label][0]+(entry.frame===night?' · Night':'');
    const button=markup('button',label);
    button.dataset.track=key;
    button.onclick=()=>{anchor=key;drawOrbit();};
    $('tracks').append(button);
  }
  $('tracks').hidden=routes.length<2;
  function paper(){
    const entry=lookup('almanac',dawn,'room');
    if(!entry||!entry.record)return;
    $('paper').hidden=$('show-print').hidden=false;
    const windows={glass:[407,232],tape:[503,782]};
    let run='0',index='3';
    const choose=()=>{
      select('trail',run);
      select('sample',index);
      const mark=entry.record[Number(run)][Number(index)-1];
      for(const [role,[x,y]] of Object.entries(windows)){
        const locate=$(role+'-field').querySelector('span');
        locate.hidden=!mark;
        if(!mark)continue;
        const [u,v]=mark[role];
        locate.style.transform='translate(calc(-50% + '+(u-x)+'px),calc(-50% + '+(v-y)+'px))';
      }
      $('measurement').textContent=mark?
        'Point '+index+' has a glass radius of '+mark.radius.toFixed(2)+' mm. Its printed dot has a radius of '+mark.printRadius.toFixed(2)+' mm.':
        'These are unmarked crops of the same photograph at one pixel per source pixel.';
    };
    for(const [role,[x,y]] of Object.entries(windows)){
      const link=$(role+'-field');
      link.href=entry.file;
      const image=link.querySelector('img');
      image.src=entry.file;
      image.style.transform='translate('+(-x)+'px,'+(-y)+'px)';
    }
    $('presslink').href=entry.file;
    for(const button of items('[data-trail]'))button.onclick=()=>{
      run=button.dataset.trail;
      if(index==='0')index='3';
      choose();
    };
    for(let i=0;i<8;i++){
      const button=markup('button',i?String(i):'Off');
      button.dataset.sample=String(i);
      if(i)button.setAttribute('aria-label','Point '+i);
      button.onclick=()=>{index=String(i);choose();};
      $('find-star').append(button);
    }
    choose();
    const jump=()=>{
      if(location.hash==='#paper'){
        $('paper').open=true;
        $('paper').scrollIntoView();
      }
    };
    $('show-print').onclick=()=>{$('paper').open=true;};
    addEventListener('hashchange',jump);
    jump();
  }
  paper();
  function phoneCard(name,light,view) {
    const [label,body,reading]=descriptions[name];
    const entry=lookup(name,light,view);
    const card=document.createElement('figure');
    card.className='shot';
    const file=markup('a',view==='desk'?'Open 2× ↗':'Open room ↗');
    file.href=entry.file;
    const title=document.createElement('figcaption');
    title.append(markup('strong',label),file);
    const image=document.createElement('img');
    image.src=entry.file;
    image.width=390;
    image.height=Math.round(390*entry.height/entry.width);
    image.alt=body+(light===dawn?' at first light':' at midnight');
    card.append(image,title);
    if(view==='desk')card.append(markup('p',reading));
    return card;
  }
  function drawPhone() {
    const pair=['held',chosen];
    for(const kind of ['phone-light','phone-view']){
      const group=$(kind);
      for(const button of group.querySelectorAll('button')){
        const value=button.getAttribute('data-'+kind);
        const light=kind==='phone-light'?value:ui.phoneLight;
        const view=kind==='phone-view'?value:ui.phoneView;
        button.disabled=!pair.every(name=>lookup(name,light,view));
      }
      group.hidden=group.querySelectorAll('button:enabled').length<2;
      select(kind,kind==='phone-light'?ui.phoneLight:ui.phoneView);
    }
    $('proofs').replaceChildren(...pair.map(name=>phoneCard(name,ui.phoneLight,ui.phoneView)));
  }
  for(const button of items('[data-phone-light]'))button.onclick=()=>{ui.phoneLight=button.dataset.phoneLight;drawPhone();};
  for(const button of items('[data-phone-view]'))button.onclick=()=>{ui.phoneView=button.dataset.phoneView;drawPhone();};
  for(const [index,name] of models.entries()){
    const [label,body]=descriptions[name];
    const button=document.createElement('button');
    button.className='model';
    button.dataset.model=name;
    button.append(markup('b',String(index).padStart(2,'0')),markup('strong',label),markup('small',body));
    button.onclick=()=>{ui.model=name;draw();};
    $('models').append(button);
    $('interior').append(new Option(String(index).padStart(2,'0')+'  ·  '+label,name));
    if(name!=='held' && name!==chosen)$('tests').append(phoneCard(name,dawn,'desk'));
  }
  $('interior').onchange=()=>{ui.model=$('interior').value;draw();};
  function step(offset){
    ui.model=models[(models.indexOf(ui.model)+offset+models.length)%models.length];
    draw();
  }
  $('previous').onclick=()=>step(-1);
  $('following').onclick=()=>step(1);
  $('trials').hidden=!$('tests').children.length;
  drawPhone();
  for(const [key,flag] of [['light','data-light'],['view','data-view']]){
    for(const node of items('['+flag+']'))node.onclick=()=>{ui[key]=node.dataset[key];draw();};
  }
  for(const node of items('[data-side]'))node.onclick=()=>{ui.side=node.dataset.side;drawOrbit();};
  function compare(base){
    ui.split=!ui.split || ui.base!==base;
    ui.base=ui.split?base:'held';
    $('position').value=50;
    draw();
    if(ui.split)$('position').focus({preventScroll:true});
  }
  $('split').onclick=()=>compare('held');
  $('against').onclick=()=>compare(peers[ui.model]);
  $('position').oninput=seam;
  addEventListener('hashchange',()=>{locationState();draw(false);});
  function disclosure(){
    const id=location.hash.slice(1);
    if(!['crossing','mouth','trials'].includes(id))return;
    if(id!=='trials' && ui.focusLight!==dawn){
      ui.focusLight=dawn;
      focusView();
    }
    const node=$(id);
    if(node.hidden)return;
    node.open=true;
    node.scrollIntoView();
  }
  locationState();
  draw(false);
  drawOrbit();
  addEventListener('hashchange',disclosure);
  disclosure();
})();
