// The two-up workshop controls embedded plates itself. When one plate is
// opened directly, keep its proportions, lighting and wear across methods.
(() => {
  'use strict';
  if(!document.documentElement.hasAttribute('data-mx-preview'))return;
  const viewer=document.createElement('div'),frame=document.createElement('div');
  const medium=document.querySelector('#machine,canvas');
  const tools=document.createElement('div');
  viewer.id='mx-preview';
  frame.id='mx-medium';
  tools.id='mx-plate-tools';
  tools.innerHTML='<p id="mx-hint">Drag or use the arrow keys to move the light.</p>'+
    '<label>Wear <input id="mx-wear" type="range" min="0" max="100"><output for="mx-wear"></output></label>';
  document.getElementById('mx-context').after(viewer);
  viewer.append(frame,tools);
  frame.append(medium,...document.querySelectorAll('body > img'));
  medium.tabIndex=0;
  medium.setAttribute('aria-describedby','mx-hint');
  const age=tools.querySelector('input'),reading=tools.querySelector('output');
  const methods=document.querySelectorAll('#mx-sections a:not(.mx-parent)');
  const clip=value=>Math.max(0,Math.min(1,value));
  let x,y;
  function apply(){
    const wear=age.valueAsNumber/100;
    reading.value=age.value+'%';
    window.postMessage({type:'light',x,y,wear},'*');
  }
  function remember(save=true){
    const state=new URLSearchParams({x:x.toFixed(4),y:y.toFixed(4),wear:age.valueAsNumber/100});
    for(const a of methods)a.hash=state.toString();
    if(save)history.replaceState(null,'','#'+state);
  }
  function restore(){
    const state=new URLSearchParams(location.hash.slice(1));
    const read=(key,fallback)=>state.get(key)&&Number.isFinite(+state.get(key))?clip(+state.get(key)):fallback;
    x=read('x',.14);
    y=read('y',.14);
    age.value=Math.round(100*read('wear',.6));
    apply();
    remember(false);
  }
  // Only an intentional drag should change the lamp while reaching for
  // the top bar. The plate scripts also support hovering when used alone.
  function move(event){
    event.stopPropagation();
    if(!frame.hasPointerCapture(event.pointerId))return;
    const box=frame.getBoundingClientRect();
    x=clip((event.clientX-box.left)/box.width);
    y=clip((event.clientY-box.top)/box.height);
    apply();
  }
  frame.addEventListener('pointerdown',event=>{
    if(!event.isPrimary||event.button!==0)return;
    frame.setPointerCapture(event.pointerId);
    move(event);
  },true);
  frame.addEventListener('pointermove',move,true);
  frame.addEventListener('lostpointercapture',()=>remember());
  frame.addEventListener('keydown',event=>{
    if(event.ctrlKey||event.metaKey||event.altKey)return;
    const delta={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1],
      '+':[0,0,10],'=':[0,0,10],'-':[0,0,-10]}[event.key];
    if(!delta)return;
    event.preventDefault();
    event.stopPropagation();
    x=clip(x+delta[0]*.1);
    y=clip(y+delta[1]*.1);
    if(delta[2])age.value=age.valueAsNumber+delta[2];
    apply();
    remember();
  },true);
  age.oninput=apply;
  age.onchange=()=>remember();
  window.addEventListener('hashchange',restore);
  restore();
})();
