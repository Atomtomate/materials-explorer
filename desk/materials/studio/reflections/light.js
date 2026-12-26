'use strict';
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const manifest=window.testRooms.rooms;
const labels={
 alcove:['The alcove','Pump house + fill','The window catches the left rim and the twisted arms. Two warm panels light the nameplate. Compare with Pump house to see the effect on the small lettering.','The pump house turns four degrees farther left. A walnut surface below and a linen panel to the right soften the shadows. Two warm lights cover the plaque at different angles and a cool strip picks out narrow edges.'],
 control:['Original studio','Four area lights','The rim reflects four large lights. Look at the centre of the grip. The grey room between those lights contributes very little detail.','The original cabinet uses a high window, a cool strip, a low warm return and a broad frontal light. A uniform grey world fills the space between the sources.'],
 cards:['Light cards','Studio + panels','The small front light puts a pale patch behind the lettering. The edge of the dark panel appears at the right of the plaque.','A tilted ivory panel, a darker flag and a walnut board sit close to the original case. A small rectangular source shines towards the plate between them. The cards cast shadows and appear in reflections.'],
 workshop:['Workshop','Diffuse daylight','Several windows form a broad reflection over the brass. The plaque is clear. The shadow beneath the handle becomes less distinct.','The empty workshop panorama supplies all the light. The bright floor fills the shadows and the window strip catches in the engraving. The four studio lights are off.'],
 pump:['Pump house','Single window','A single opening breaks into narrow glints on the grip. The area below the pull falls into shadow. Watch the same opening on the glass.','The pump house panorama supplies all the light. Brick walls around a bright opening give the ornament both a dark and a bright side. The four studio lights are off.'],
 sash:['Window seat','Workshop + panels','The frame is brighter at the left. The side panel cuts the light on the right, giving the pull a sharper outline than in the open workshop.','The workshop turns twenty degrees farther left. A narrow post, a dark sideboard and a horizontal walnut surface intercept some of the sky and floor. There are no extra lamps.']
};
const notes={angle:'The fixture stays still as the camera moves left. Look at the right edge of the plaque and the reflection on the dome. The far side of the plate can lose contrast.',handle:'The fluted centre reflects the room in bands. Follow the shadow along the underside of the grip, then select Lifted.',lift:'The grip swings up 52°. Its reflection changes and the shadow shifts over the wood. The fixed star and screws stay in place.'};
const asset=(room,view)=>'views/'+room+'-'+view+'.webp',keys=Object.keys(labels);
const viewport=q('#viewport'),front=q('#frontplate img'),back=q('#backplate img'),split=q('#splitter'),other=q('#against');
let room='alcove',view='case',mode='',x=.5,y=.5,token=0,wait,pressed;
const active=(b,v)=>b.setAttribute('aria-pressed',String(v));
const clamp=v=>Math.max(0,Math.min(v,1));
for(const [id,[name,method]] of Object.entries(labels)){
 const btn=document.createElement('button');
 btn.innerHTML='<img alt="" width="760" height="258" src="'+asset(id,'balls')+'"><span>'+name+'<em>'+method+'</em></span>';
 btn.dataset.room=id;btn.onclick=()=>choose(id);q('#rigs').append(btn);
 for(const select of all('select'))select.add(new Option(name,id));
}
other.value='control';
function move(){
 viewport.style.setProperty('--x',x*100+'%');viewport.style.setProperty('--y',y*100+'%');
 viewport.style.setProperty('--mag',mode==='zoom'?'2.35':'1');
 viewport.style.setProperty('--split',split.value+'%');
 q('#a').hidden=mode!=='split'||split.value*viewport.clientWidth<11900;
 q('#b').hidden=mode!=='split'||(100-split.value)*viewport.clientWidth<11900
}
function showType(){
 const closeup=['handle','lift'].includes(view);
 q('#letters').disabled=closeup;q('#type').hidden=!q('#letters').checked||closeup
}
function load(){
 const request=++token;
 clearTimeout(wait);q('#busy').hidden=true;
 const left=asset(room,view),right=mode==='split'?asset(other.value,view):'';
 wait=setTimeout(()=>q('#busy').hidden=false,260);
 const prepare=src=>{const im=new Image();im.src=src;return im.decode()};
 Promise.all([left,right].filter(Boolean).map(prepare)).then(()=>{
  if(request!==token)return;
  clearTimeout(wait);q('#busy').hidden=true;front.src=left;
  front.alt=labels[room][0]+', '+view+' view of the music cabinet';
  if(right)back.src=right;
  q('#backplate').hidden=!right;
  viewport.dataset.view=view;viewport.dataset.room=room;
  viewport.dataset.mode=mode;showType();move();
 },()=>{if(request===token){clearTimeout(wait);q('#busy').hidden=true;q('#hint').textContent='This render is missing. Keep the views folder beside the study.'}})
}
function update(write=true){
 if(other.value===room)other.value=room==='control'?'alcove':'control';
 for(const opt of other.options)opt.disabled=opt.value===room;
 all('[data-room]').filter(b=>b.tagName==='BUTTON').forEach(b=>active(b,b.dataset.room===room));
 all('#tools [data-view]').forEach(b=>active(b,b.dataset.view===view));
 active(q('#zoom'),mode==='zoom');active(q('#compare'),mode==='split');
 q('.pair').hidden=q('#separator').hidden=mode!=='split';
 q('#a').textContent=labels[room][0];q('#b').textContent=labels[other.value][0];
 q('#name').textContent=labels[room][0];
 q('#hint').textContent=mode==='split'?'Drag the divider to compare with '+labels[other.value][0]+' on the right. Both sides use the same material and camera.':mode==='zoom'?'Move over the image or use the arrow keys to inspect a detail. Click or press Escape to return.':notes[view]||labels[room][2];
 q('#open').href=asset(room,view);
 for(const name of ['#small-room','#check-room'])q(name).value=room;
 q('#mini img').src=asset(room,'module');q('#probe').src=asset(room,'balls');
 q('#setup').textContent=labels[room][0];q('#why').textContent=labels[room][3];
 const card=manifest[room].card;
 q('#meter').textContent='Grey card luminance '+card.Y.toFixed(5)+' in linear scene values, after multiplying the light output by '+card.gain.toFixed(4)+'.';
 const hash='#'+room+'/'+view+(mode==='split'?'/'+other.value:'');
 q('#return').href=hash;
 if(write&&location.hash!==hash)history.replaceState(null,'',hash);
 load()
}
function choose(next){
 if(mode==='split'&&other.value===next)other.value=room;
 room=next;update()
}
function setMode(m){
 mode=mode===m?'':m;
 if(mode==='zoom'){x=.48;y=.78}
 update()
}
other.onchange=()=>update();
q('#small-room').onchange=q('#check-room').onchange=e=>choose(e.target.value);
q('#compare').onclick=()=>setMode('split');
q('#zoom').onclick=()=>setMode('zoom');
q('#letters').onchange=showType;
for(const b of all('#tools [data-view]'))b.onclick=()=>{view=b.dataset.view;update()};
split.oninput=move;
function point(e){
 const r=viewport.getBoundingClientRect();
 x=clamp((e.clientX-r.left)/r.width);y=clamp((e.clientY-r.top)/r.height);
 if(mode==='split')split.value=Math.round(x*100);
 move()
}
viewport.onpointerdown=e=>{
 if(!e.isPrimary||e.button!==0)return;
 pressed={id:e.pointerId,x:e.clientX,y:e.clientY};
 viewport.setPointerCapture(e.pointerId);if(mode)point(e)
};
viewport.onpointermove=e=>{if(pressed?.id===e.pointerId||mode==='zoom'&&e.pointerType==='mouse')point(e)};
viewport.onpointerup=e=>{
 if(pressed?.id!==e.pointerId)return;
 const click=Math.hypot(e.clientX-pressed.x,e.clientY-pressed.y)<6;
 if(click&&mode!=='split')setMode('zoom');
 point(e);pressed=null
};
viewport.onlostpointercapture=()=>pressed=null;
viewport.onkeydown=e=>{
 if(e.key==='Escape'){mode='';update();return}
 if(e.key==='Enter'||e.key===' '){e.preventDefault();setMode('zoom');return}
 if(!e.key.startsWith('Arrow'))return;
 e.preventDefault();
 const dx=Number(e.key==='ArrowRight')-Number(e.key==='ArrowLeft'),dy=Number(e.key==='ArrowDown')-Number(e.key==='ArrowUp');
 if(mode==='split')split.value=Number(split.value)+3*(dx-dy);
 else{if(!mode)setMode('zoom');x=clamp(x+dx*.055);y=clamp(y+dy*.055)}
 move()
};
new ResizeObserver(move).observe(viewport);
const mini=q('#mini');
for(const b of all('[data-width]'))b.onclick=()=>{
 all('[data-width]').forEach(el=>active(el,el===b));
 q('.sample').style.setProperty('--width',b.dataset.width+'px')
};
new ResizeObserver(([entry])=>q('#px').value=Math.round(entry.contentRect.width)+' px').observe(mini);
new ResizeObserver(([entry])=>{
 const w=entry.contentRect.width;
 q('[data-width="560"]').textContent=w<560?'Fit':'560 px';
 const mid=q('[data-width="360"]');mid.hidden=w<370;
 if(mid.hidden&&mid.getAttribute('aria-pressed')==='true')q('[data-width="560"]').click()
}).observe(q('.sample'));
function restore(){
 const [id,v,ref]=location.hash.slice(1).split('/');
 if(keys.includes(id)){
  room=id;view=['case','angle','lift','handle'].includes(v)?v:'case';
  mode=keys.includes(ref)?'split':'';
  if(mode)other.value=ref;
  window.scrollTo({top:0,behavior:'instant'})
 }
 update(false)
}
q('#return').onclick=e=>{e.preventDefault();update();window.scrollTo({top:0,behavior:'instant'})};
window.addEventListener('hashchange',restore);restore()
