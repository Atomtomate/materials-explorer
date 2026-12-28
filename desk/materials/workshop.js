'use strict';
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)],lamp=[[.14,.14],[.86,.14],[.5,.5],[.86,.86],[.14,.86]];
const methods={
 plate:['Composed plate','Image + vectors','The veneer catches a strong fixed light. Watch the reflection move over the glass while the wood stays bright on the left.'],
 relief:['Cast relief','34 exposures','The rim lifts off the leather. Swing the light past a screw and watch its shadow move across the case.'],
 engraved:['Engraved brass','Illustration','The swallow points to the chosen star. Look for incised details where the wings meet the ring, and losses in the gold work.'],
 light:['Live shading','Rendered views','The turned rim, glossy varnish and domed glass respond separately. Rendered views appear while WebGL prepares the surfaces.'],
};
const narrow=matchMedia('(max-width:760px)');
let x=.14,y=.14,wear=.6,active='a',mode,zoom='full',raf;
q('#viewers').innerHTML=['a','b'].map(id=>`<figure id="${id}">
<figcaption><label for="method-${id}">${id.toUpperCase()}</label><div class="method"><select id="method-${id}" aria-label="Method ${id.toUpperCase()}">${Object.entries(methods).map(([v,r])=>`<option value="${v}">${r[0]}</option>`).join('')}</select></div><small></small>
<a class="open-plate"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="M4 10V4h6m4 0h6v6m0 4v6h-6m-4 0H4v-6"/></svg></a></figcaption>
<div class="specimen" tabindex="0" role="group" aria-label="Move the light with the arrow keys">
<iframe tabindex="-1" title="Study ${id.toUpperCase()}"></iframe></div>
<p></p></figure>`).join('');
const pin=q('#clean'),range=q('#wear'),clip=v=>Math.min(1,Math.max(0,v));
const pressed=(id,v)=>all('#'+id+' button').forEach(b=>b.setAttribute('aria-pressed',String(b.value===String(v))));
function send(){
 raf=null;
 for(const figure of all('figure')){
  const amount=figure.id==='a'&&pin.checked?0:wear;
  const frame=figure.querySelector('iframe');
  frame.contentWindow.postMessage({type:'light',x,y,wear:amount},'*');
  const state=new URLSearchParams({x:x.toFixed(4),y:y.toFixed(4),wear:amount});
  figure.querySelector('.open-plate').href=frame.getAttribute('src')+'#'+state;
 }
}
function rememberPair(){
 const state=new URLSearchParams({
  a:q('#method-a').value,b:q('#method-b').value,x:x.toFixed(4),y:y.toFixed(4),
  wear:range.value,pin:pin.checked?1:0,zoom,show:mode
 });
 history.replaceState(null,'','#'+state);
}
function illuminate(u=x,v=y,angle=-1){
 x=clip(u);y=clip(v);pressed('angle',angle);
 if(!raf)raf=requestAnimationFrame(send);
}
function age(){
 wear=range.valueAsNumber/100;
 q('#age').value=range.value+'%';
 q('#view button[value=a]').textContent=pin.checked?'A · clean':'A';
 q('#view button[value=b]').textContent=pin.checked?'B · '+range.value+'%':'B';
 details();
 if(!raf)raf=requestAnimationFrame(send);
}
function details(){
 const a=q('#method-a').value,b=q('#method-b').value;
 const match=pin.checked&&a===b&&a==='plate';
 q('#a p').textContent=match?'The first finish. The turned ring catches the light evenly. Look at the intact varnish along the flutes.':methods[a][2];
 q('#b p').textContent=match?'The worn finish. Dents interrupt the glint on the rim. Oxide collects in the screw wells and chips expose the lighter wood.':methods[b][2];
}
function view(m){
 if(m==='both'&&narrow.matches)m='a';if(m!=='both')active=m;mode=m;
 q('#viewers').dataset.mode=m;pressed('view',m);
 all('figure').forEach(f=>{f.inert=m!=='both'&&m!==f.id});
}
function focusPart(to){
 zoom=to;pressed('zoom',to);
 for(const fig of all('figure')){
  const id=fig.querySelector('select').value;
  const [k,u,v]=({full:[1,.5,.5],edge:[2.75,.302,.227],lens:[2,.5,.442],label:[3,.5,.93],wood:[3,.16,.64]})[to];
  const frame=fig.querySelector('iframe');
  frame.style.cssText=`width:${100*k}%;height:${100*k}%;left:${100*Math.max(1-k,Math.min(0,.5-u*k))}%;top:${100*Math.max(1-k,Math.min(0,.5-v*k))}%;`;
 }
}
function method(side,id){
 const fig=q('#'+side),[title,note,detail]=methods[id],frame=fig.querySelector('iframe');
 fig.querySelector('select').value=id;fig.querySelector('p').textContent=detail;fig.querySelector('small').textContent=note;
 frame.title=title+' · '+side.toUpperCase();const url=id+'/index.html';
 const open=fig.querySelector('.open-plate');
 open.title='Open '+title+' on its own';
 open.setAttribute('aria-label',open.title);
 open.href=url;
 if(frame.getAttribute('src')!==url){frame.onload=send;frame.src=url}
 else if(id==='light'&&frame.dataset.mode)fig.querySelector('small').textContent=frame.dataset.mode;
}
window.addEventListener('message',e=>{
 if(e.data?.type!=='light-mode')return;
 for(const f of all('figure iframe'))if(f.contentWindow===e.source&&f.getAttribute('src')==='light/index.html'){
 f.dataset.mode=e.data.mode==='webgl'?'WebGL 2':'Rendered views';
 f.closest('figure').querySelector('small').textContent=f.dataset.mode;
 }
});
function setPair(a,b,lock=false,patina=88){
 pin.checked=lock;range.value=patina;view('both');focusPart('full');method('a',a);method('b',b);age();illuminate(...lamp[0],0);
}
all('figure').forEach(fig=>{
 const s=fig.querySelector('.specimen'),select=fig.querySelector('select');
 select.onchange=()=>{method(fig.id,select.value);details();focusPart(zoom);send();rememberPair()};
 function hit(e){
  const box=s.getBoundingClientRect();illuminate((e.clientX-box.left)/box.width,(e.clientY-box.top)/box.height);
 }
 s.onpointerdown=e=>{if(e.isPrimary){s.setPointerCapture(e.pointerId);hit(e)}};
 s.onpointermove=e=>{if(s.hasPointerCapture(e.pointerId))hit(e)};
 s.onlostpointercapture=rememberPair;
 s.onkeydown=e=>{
  const delta=({ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]})[e.key];if(!delta)return;
  e.preventDefault();illuminate(x+delta[0]*.1,y+delta[1]*.1);rememberPair();
 };
});
all('#view button').forEach(b=>b.onclick=()=>{view(b.value);rememberPair()});
all('#zoom button').forEach(b=>b.onclick=()=>{focusPart(b.value);rememberPair()});
all('#angle button').forEach(b=>b.onclick=()=>{illuminate(...lamp[b.value],b.value);rememberPair()});
q('#reset').onclick=()=>{history.replaceState(null,'',location.pathname);setPair('plate','relief')};
range.oninput=age;
range.onchange=rememberPair;
pin.onchange=()=>{age();rememberPair()};
const tests={age:['plate','plate',true,100],build:['plate','relief'],moving:['light','relief'],craft:['engraved','relief']};
function trial(key,scroll=false){
 if(!Object.hasOwn(tests,key))return;
 setPair(...tests[key]);if(narrow.matches&&key==='age')view('b');
 if(scroll)q('.toolbar').scrollIntoView({block:'start'});
}
all('[data-test]').forEach(b=>b.onclick=()=>{history.replaceState(null,'','#'+b.dataset.test);trial(b.dataset.test,true)});
narrow.addEventListener('change',()=>view(narrow.matches?active:'both'));
function restorePair(initial){
 const route=location.hash.slice(1);
 if(Object.hasOwn(tests,route))return trial(route,!initial);
 const state=new URLSearchParams(route);
 const a=state.get('a'),b=state.get('b');
 if(!Object.hasOwn(methods,a)||!Object.hasOwn(methods,b)){
  if(initial||!route)setPair('plate','relief');
  return;
 }
 const number=(key,defaultValue)=>{
  const value=state.get(key);
  return value&&Number.isFinite(+value)?+value:defaultValue;
 };
 setPair(a,b,state.get('pin')==='1',number('wear',88));
 if(['a','b','both'].includes(state.get('show')))view(state.get('show'));
 if(['full','edge','lens','label','wood'].includes(state.get('zoom')))focusPart(state.get('zoom'));
 const u=number('x',.14),v=number('y',.14);
 const index=lamp.findIndex(([a,b])=>a===u&&b===v);
 illuminate(u,v,index<0?-1:String(index));
}
window.addEventListener('hashchange',()=>restorePair(false));
restorePair(true);
const reveal=q('#reveal'),samples=q('.samples');
reveal.oninput=()=>samples.style.setProperty('--pos',reveal.value+'%');
all('[data-reveal]').forEach(b=>b.onclick=()=>{reveal.value=b.dataset.reveal;reveal.oninput()});
all('.sample').forEach(el=>{
 function move(e){const rect=el.getBoundingClientRect();reveal.value=100*clip((e.clientX-rect.left)/rect.width);reveal.oninput()}
 el.onpointerdown=e=>{el.setPointerCapture(e.pointerId);move(e)};
 el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId))move(e)};
});

