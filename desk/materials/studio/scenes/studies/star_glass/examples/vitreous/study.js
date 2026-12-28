'use strict';
const pair = document.querySelector('#pair');
const panes = [...pair.querySelectorAll('.pane')];
const buttons = [...document.querySelectorAll('[data-mode]')];
const help = document.querySelector('#help');
const baselines=[...document.querySelectorAll('[data-baseline]')];
const original='../../../../inventory/proofs/glass-scale-early.webp';
let baseline='coat';
let view='fit';
const metadata = {
  fit:['dial',1584,1152,64,'Choose Actual pixels and drag either image to pan both.'],
  one:['dial',1584,1152,64,'Drag either view to move both. Choose 18× to see the entire scale.'],
  phone:['phone',390,284,64,'Both images were reduced to 390 px. A narrower screen scales them to fit.'],
  joint:['joint',1110,970,32,'Follow the arc past the carriage to the inner globe.']
};

function show(mode) {
  const [field,w,h,samples,note] = metadata[mode];
  const full = mode === 'one';
  const keep = mode===view && full;
  const scroll = [panes[1].scrollLeft,panes[1].scrollTop];
  view=mode;
  const early=baseline==='early' && mode!=='joint';
  for(const button of baselines) {
    button.disabled=mode==='joint';
    button.setAttribute('aria-pressed',early ? button.dataset.baseline==='early' : button.dataset.baseline==='coat');
  }
  pair.classList.toggle('full',full);
  pair.classList.toggle('phone',mode === 'phone');
  for(const button of buttons) button.setAttribute('aria-pressed',mode===button.dataset.mode);
  for(const [i,pane] of panes.entries()) {
    const source = early && !i ? original : 'plates/'+(i ? 'enamel' : 'coat')+'-'+field+'.webp';
    const img = pane.querySelector('img');
    if(!i) {
      pane.parentElement.querySelector('b').textContent=early?'First dial':'Earlier coat';
      img.alt=early?'The first, almost black flat dial around 40 degrees.':'The earlier blue surface coating around 40 degrees.';
    }
    img.src=source;
    img.width=w;
    img.height=h;
    pane.parentElement.querySelector('a').href=source;
    pane.tabIndex=full?0:-1;
    pane.scrollLeft=keep?scroll[0]:full?755-pane.clientWidth/2:0;
    pane.scrollTop=keep?scroll[1]:full?355-pane.clientHeight/2:0;
  }
  help.textContent=early
    ? 'The first dial is an archive image. Choose Earlier coat for matched sampling.'+
      (mode==='phone'?' The archive view uses browser scaling.':'')
    : note;
  document.querySelector('#size').textContent=w.toLocaleString('en-US')+' × '+h.toLocaleString('en-US')+' each';
  document.querySelector('#light').textContent='06:15 · Lamp off · '+(early?'Separate renders':samples+' samples');
}
for(const button of buttons) button.onclick=()=>show(button.dataset.mode);
for(const button of baselines) button.onclick=()=>{
  baseline=button.dataset.baseline;
  show(view);
};
for(const [i,pane] of panes.entries()) {
  const other=panes[1-i];
  pane.onscroll=()=>{
    if(!pair.classList.contains('full')) return;
    if(Math.abs(pane.scrollLeft-other.scrollLeft)>.5) other.scrollLeft=pane.scrollLeft;
    if(Math.abs(pane.scrollTop-other.scrollTop)>.5) other.scrollTop=pane.scrollTop;
  };
  let drag;
  pane.onpointerdown=e=>{
    if(!pair.classList.contains('full')||e.pointerType==='touch'||e.button!==0) return;
    pane.setPointerCapture(e.pointerId);
    pane.classList.add('drag');
    drag=[e.clientX+pane.scrollLeft,e.clientY+pane.scrollTop];
  };
  pane.onpointermove=e=>{
    if(!drag) return;
    pane.scrollLeft=drag[0]-e.clientX;
    pane.scrollTop=drag[1]-e.clientY;
  };
  pane.onlostpointercapture=()=>{drag=null;pane.classList.remove('drag')};
}

const sectionControl = [...document.querySelectorAll('[data-section]')];
const section = document.querySelector('#reveal>a');
const cutCaption = section.querySelector('img').alt;
for (const button of sectionControl) button.onclick=()=>{
  const image = section.querySelector('img');
  const cut = button.dataset.section === 'section';
  const src = cut?'plates/section.webp':'plates/intact.webp';
  section.href=image.src=src;
  image.alt=cut?cutCaption:'The complete dial at 40 degrees, with the enamel intact.';
  for(const other of sectionControl) other.setAttribute('aria-pressed',other===button);
};

const wipe=document.querySelector('#wipe');
const slider=wipe.querySelector('input');
slider.oninput=()=>{
  wipe.style.setProperty('--edge',slider.value+'%');
  wipe.querySelector('.hairline').hidden=slider.value==='0'||slider.value==='100';
  slider.setAttribute('aria-valuetext',slider.value+'% clear glass');
};

const wide=document.querySelector('#wide');
const wideImg=wide.querySelector('img');
const roomControl=[...document.querySelectorAll('[data-room]')];
const globeCaption=wideImg.alt;
for(const button of roomControl) button.onclick=()=>{
  const whole=button.dataset.room==='whole';
  wide.classList.toggle('whole',whole);
  wideImg.width=whole?1280:1664;
  wideImg.height=whole?1200:936;
  wideImg.alt=whole?globeCaption:'The press, lamp and book together in the observatory at 06:15.';
  wide.href=wideImg.src=whole?'plates/whole.webp':'plates/room.webp';
  document.querySelector('#room-info').textContent=whole?'2× · 40 samples':'1× · 28 samples';
  for(const other of roomControl) other.setAttribute('aria-pressed',other===button);
};

function openComparison(){
  const initial={
    '#first':['early','fit'],
    '#first-phone':['early','phone'],
    '#phone':['coat','phone'],
    '#matched':['coat','fit']
  }[location.hash];
  if(initial){
    baseline=initial[0];
    show(initial[1]);
    window.scrollTo(0,0);
  }
  if(location.hash==='#observatory'){
    document.querySelector('[data-room="room"]').click();
    document.getElementById('room').scrollIntoView();
  }
}
window.addEventListener('hashchange',openComparison);
openComparison();
