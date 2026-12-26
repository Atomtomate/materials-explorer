'use strict';
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)];
const scenes={
 day:['Window','Window light','Watch the high left window break into glints along the wings. Turn the cabinet to look behind the brass, or select a detail to magnify it.'],
 evening:['Lamplight','Lamplight','The lamp is now on the right. Follow its reflection in the crystal, then look for the shadow of the rim on the left.'],
 rake:['Raking','Raking light','A narrow light skims the hide. Look above the left moth for broken gold and the ridges between the pressed lines.'],
 flat:['Diffuse','Diffuse light','A broad light faces the case. The metal reflects a larger patch of light, and the shadows under the leaves become faint.'],
 new:['Plain stock','Plain stock','The same geometry with uniform finishes. Compare the pull, leather and wood to see what the surface maps contribute.'],
 oxblood:['Oxblood','Oxblood & steel','Darkened timber, red leather and cooler white metal share the original window. The gilt ridges remain warm.'],
 stamp:['Low relief','Low relief','The moth mounts are pressed from nearly 44 units of depth to 1.5. Compare the shadows at the wing tips and the colour of the stones.'],
 touch:['In use','Brass in use','The centre of the grip wears smooth. The recesses hold dirt. Compare with clean brass under the same window, or select a detail to magnify it.'],
 bare:['Clean','Clean brass','The bare alloy gives a reference for the pull and plaque. Look for the pale strip of window in the twisting arms. The wood, leather and other metals keep their wear.'],
 stored:['Stored','Stored brass','A thicker layer of deposits covers the plaque and the arms of the pull. The ribs still bear traces of earlier handling. Compare with In use.'],
 rub:['Cabinet trial','Cabinet trial','Photographed timber and a darker metal based on worn brass objects. Select Compare to see how this treatment differs from salt brass.'],
 blend:['Salt brass','Salt brass','Rejected trial. Look at the green bars on the plaque and the polished part of the grip. The first three alternative wood studies use this metal.'],
 joiner:['Honey board','Honey board','A scan of a lighter board runs along the drawer. It shares the salt brass and lighting of the previous trial. Look under the grip for a split in the wood.'],
 maple:['Burled maple','Burled maple','Four mirrored leaves on the drawer use a small detail of a Massachusetts highboy from 1700–1720. The surrounding frame uses the amber burl.'],
 burl:['Amber burl','Amber burl','A generated burl pattern supplies the swirls. Another wood sample adds individual pores. Compare the result with the maple photograph.'],
 grown:['Cut walnut','Cut walnut','A procedural comparison. The simulated fibres turn around the branch eyes. Both the wood and brass are drawn from code.']
};
const root=q('#cabinet'),exhibit=q('.exhibit'),device=q('.device'),view=q('#view'),pic=q('#picture'),main=q('#main-image'),second=q('#second'),bar=q('#bar'),left=q('#left'),right=q('#right'),hint=q('#hint'),title=q('#subject'),slider=q('#adjust'),out=q('#reading'),dialog=q('#large');
let scene='touch',tool='',split=35,magnify=2.3,center=[.5,.5],yaw=0,pointer,version=0,waiter,cache=new Map(),modeBeforeTool;
const src=key=>'plates/'+key+'.webp',limit=(n,a,b)=>Math.min(b,Math.max(a,n));
function loadPlate(target,key,angle=0){
 const id=++version;
 clearTimeout(waiter);q('#busy').hidden=true;
 const apply=()=>{
  if(version!==id)return;
  clearTimeout(waiter);q('#busy').hidden=true;
  target.src=src(key);
  pic.dataset.plate=key;
  const rad=angle*Math.PI/180;
  pic.style.setProperty('--shrink',Math.cos(rad));
  pic.querySelector('.artist').style.left=(50-9*Math.sin(rad)/12)+'%';
  pic.querySelector('.plaque').style.left=(50-6.42*Math.sin(rad)/12)+'%';
  if(target===second)second.hidden=false;
 };
 if(target.complete&&target.getAttribute('src')===src(key))return apply();
 waiter=setTimeout(()=>q('#busy').hidden=false,260);
 let im=cache.get(key);
 if(!im){im=new Image();im.src=src(key);cache.set(key,im)}
 // Retain a small set of adjacent views for dragging.
 if(cache.size>7)cache.delete(cache.keys().next().value);
 im.decode().then(apply,()=>{if(version===id){clearTimeout(waiter);q('#busy').hidden=true;hint.textContent='This view could not be loaded. Keep the plates folder beside the studio.'}});
}
Object.entries(scenes).forEach(([key,vals],i)=>{
 const btn=document.createElement('button');btn.dataset.key=key;
 btn.innerHTML='<img width="180" height="132" alt="" src="plates/'+key+'-chip.webp"><span>'+vals[0]+'</span>';
 btn.onclick=()=>choose(key);
 if(i<7)q(i<4?'.lights':'.surfaces').append(btn);
 else if(i<12)q('.alloys').append(btn)
 else q('.timbers').append(btn)
});
const board=q('.alloys [data-key=blend]').cloneNode(true);
board.querySelector('span').textContent='Worn table';board.onclick=()=>choose('blend');
q('.timbers').prepend(board);
function group(id){
 q('.timbers').hidden=id!=='finishes';q('.alloys').hidden=id!=='fittings';q('.lights').hidden=q('.surfaces').hidden=id!=='lighting';
 for(const b of all('.study-tabs button'))b.setAttribute('aria-pressed',String(b.id===id));
 const target={finishes:['boards','Trace the grain'],fittings:['metals','Compare the brass'],lighting:['details','Inspect the relief']}[id];
 q('#follow').href='#'+target[0];q('#follow').textContent=target[1]+' ↓';
}
for(const b of all('.study-tabs button'))b.onclick=()=>group(b.id);
function choose(key,link=true){
 scene=key;
 modeBeforeTool=null;
 if(tool==='turn'||(tool==='compare'&&key==='day'))tool='';
 if(link&&location.hash!=='#'+key)location.hash=key;
 display();
}
function configure(min,max,step,label,val){
 Object.assign(slider,{min,max,step,value:val});slider.setAttribute('aria-label',label);
}
function display(){
 const isCompare=tool==='compare';
 all('[data-key]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.key===scene)));
 all('[data-tool]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.tool===tool)));
 view.dataset.mode=tool||'whole';
 second.hidden=bar.hidden=left.hidden=right.hidden=!isCompare;
 q('.rail').hidden=!tool;
 pic.style.transform='';title.textContent=scenes[scene][1];hint.textContent=scenes[scene][2];
 main.alt='Nocturne cabinet. '+scenes[scene][1]+'. A star dial between two jewelled moths above a drawer with hinged pulls.';
 if(isCompare){
   const base=({rub:'blend',stored:'touch',bare:'touch',touch:'bare'})[scene]||'day';
   main.src=src(base);second.hidden=true;
   right.textContent=base==='day'?'First case':scenes[base][0];
   left.textContent=scenes[scene][0];title.textContent='Split view';
   hint.textContent='Drag the divider. '+scenes[scene][1]+' is on the left. '+right.textContent+' stays on the right.';
   configure(0,100,1,'Left half coverage',split);
   loadPlate(second,scene);
 }else if(tool==='turn'){
   title.textContent='Turn the first case';hint.textContent='Drag horizontally through 13 views of the original finish. Select Turn again to return to your study.';
   configure(-24,24,4,'Camera angle in degrees',yaw);
 }else{
   if(tool==='zoom'){
    hint.textContent='Drag to move the case. Use the slider to magnify, or use the arrow and + / − keys on the image.';
    configure(1.2,4,.1,'Magnification',magnify);
   }
   loadPlate(main,scene);
 }
 adjust();
}
function adjust(){
 if(tool==='compare'){
  view.style.setProperty('--split',split+'%');out.value=split+'%';
  left.hidden=split*view.clientWidth/100<132;right.hidden=(100-split)*view.clientWidth/100<123;
 }else if(tool==='turn'){
  out.value=yaw+'°';loadPlate(main,yaw?'yaw'+yaw:'day',yaw);
 }else if(tool==='zoom'){
  const bound=.5/magnify;
  center=center.map(v=>limit(v,bound,1-bound));
  pic.style.transform='translate('+(50-center[0]*100*magnify)+'%,'+(50-center[1]*100*magnify)+'%) scale('+magnify+')';
  out.value=magnify.toFixed(1)+'×';
 }
 slider.setAttribute('aria-valuetext',out.value);
}
slider.oninput=()=>{
 const v=slider.valueAsNumber;
 if(tool==='compare')split=v;
 if(tool==='turn')yaw=v;
 if(tool==='zoom')magnify=v;
 adjust();
};
function setTool(t){
 if(modeBeforeTool){scene=modeBeforeTool;modeBeforeTool=null}
 tool=t===tool?'':t;
 if(tool==='compare'){
  if(scene==='day'){modeBeforeTool=scene;scene='blend'}
  split=40;
 }
 if(tool==='turn'){modeBeforeTool=scene;scene='day';yaw=-16}
 if(tool==='zoom'){center=[.177,.405];magnify=2.3}
 display();
}
all('[data-tool]').forEach(b=>b.onclick=()=>setTool(b.dataset.tool));
function point(event){
 const rect=view.getBoundingClientRect();
 return [(event.clientX-rect.x)/rect.width,(event.clientY-rect.y)/rect.height];
}
view.addEventListener('pointerdown',e=>{
 if(!e.isPrimary||e.button!==0)return;
 const [x,y]=point(e);
 pointer={x,y,yaw,center,moved:false,id:e.pointerId};
 view.setPointerCapture(e.pointerId);
 view.classList.add('drag');
});
function move(e){
 if(!pointer||e.pointerId!==pointer.id)return;
 const [x,y]=point(e),dx=x-pointer.x,dy=y-pointer.y;
 pointer.moved||=Math.abs(dx)+Math.abs(dy)>.009;
 if(tool==='compare'){split=limit(Math.round(x*100),0,100);slider.value=split}
 if(tool==='zoom'){center=[pointer.center[0]-dx/magnify,pointer.center[1]-dy/magnify]}
 if(tool==='turn'){
  const next=limit(pointer.yaw-4*Math.round(dx*17),-24,24);
  if(next===yaw)return;
  yaw=next;slider.value=yaw;
 }
 adjust();
}
view.onpointermove=move;
view.onpointerup=e=>{
 if(!pointer||pointer.id!==e.pointerId)return;
 move(e);
 if(!pointer.moved){
  if(tool==='zoom')setTool('');
  else if(!tool){setTool('zoom');center=point(e);adjust()}
 }
 pointer=null;view.classList.remove('drag');
};
view.onlostpointercapture=()=>{pointer=null;view.classList.remove('drag')};
view.onkeydown=e=>{
 let dx=Number(e.key==='ArrowRight')-Number(e.key==='ArrowLeft'),dy=Number(e.key==='ArrowDown')-Number(e.key==='ArrowUp');
 let dz=Number(['+','='].includes(e.key))-Number(e.key==='-');
 if(e.key==='Enter'||e.key===' '){e.preventDefault();setTool(tool||'zoom');return}
 if(e.key==='Escape'&&!dialog.open){if(tool)setTool(tool);return}
 if(!dx&&!dy&&!dz)return;
 if(!tool&&!dz)return;
 e.preventDefault();
 if(!tool)setTool('zoom');
 if(tool==='zoom'){magnify=limit(Math.round((magnify+dz*.2)*10)/10,1.2,4);slider.value=magnify;center=[center[0]+dx*.06,center[1]+dy*.06]}
 else if(tool==='compare'){split=limit(split+(dx-dy)*4,0,100);slider.value=split}
 else{yaw=limit(yaw+(dx-dy)*4,-24,24);slider.value=yaw}
 adjust();
};
const enlarge=q('#enlarge');
function expanded(v){
 const text=v?'Close enlarged viewer':'Expand viewer';
 enlarge.setAttribute('aria-label',text);enlarge.title=text;enlarge.querySelector('use').setAttribute('href',v?'#close':'#expand');
}
enlarge.onclick=()=>{
 if(dialog.open)return dialog.close();
 dialog.append(device);expanded(true);dialog.showModal();enlarge.focus();
};
dialog.onclose=()=>{exhibit.prepend(device);expanded(false);enlarge.focus({preventScroll:true})};
dialog.onclick=e=>{if(e.target===dialog)dialog.close()};
const initial=location.hash.slice(1);
function jump(key){
 scene=key;tool='';modeBeforeTool=null;group(q('.alloys [data-key='+key+']')?'fittings':q('.timbers [data-key='+key+']')?'finishes':'lighting');display();
 window.scrollTo({top:0,behavior:'instant'})
}
if(Object.hasOwn(scenes,initial))jump(initial);
window.addEventListener('hashchange',()=>{
 let key=location.hash.slice(1);
 if(Object.hasOwn(scenes,key)&&(key!==scene||scrollY>root.offsetHeight*.6))jump(key);
 if(!key||key==='cabinet')jump('touch')
});
q('#on-case').onclick=()=>jump('blend');
display();
all('[data-pair]').forEach(btn=>{
 let state=0,im=btn.closest('article').querySelector('img');
 btn.setAttribute('aria-pressed','false');
 btn.onclick=()=>{
   state=1-state;
   im.src=src(btn.dataset.pair.split(',')[state]);
   btn.textContent=btn.dataset.label.split('|')[state];
   btn.setAttribute('aria-pressed',String(Boolean(state)));
   im.alt=btn.closest('article').querySelector('h3').textContent+' · '+(btn.dataset.pair.startsWith('moth')?(state?'Compressed':'Raised'):(state?'Lifted':'Hanging'));
 };
});
const link=q('#samplelink');
all('[data-entry]').forEach(b=>b.onclick=()=>{
 all('[data-entry]').forEach(a=>a.setAttribute('aria-pressed',String(a===b)));
 link.querySelector('.artist').textContent=b.textContent;
 link.href=Cabinet.link(Cabinet.create({'dial.label':b.textContent}));
});
all('[data-width]').forEach(b=>b.onclick=()=>{
 all('[data-width]').forEach(a=>a.setAttribute('aria-pressed',String(a===b)));
 q('.sample').style.setProperty('--width',b.dataset.width+'px');
});
new ResizeObserver(entries=>q('#pixels').value=Math.round(entries[0].contentRect.width)+' px').observe(link);
new ResizeObserver(entries=>{
 const available=entries[0].contentRect.width;
 const biggest=q('[data-width="560"]'),middle=q('[data-width="360"]');
 biggest.textContent=available>=560?'560 px':'Fit';
 middle.hidden=available<=380;
 if(middle.hidden&&middle.getAttribute('aria-pressed')==='true')biggest.click()
}).observe(q('.sample'));
let suffix='';
function samples(){
 const amount=q('#mix-amount').valueAsNumber, desc={
 '':'Colour shows the unlit surfaces. The five stops change the material maps before the cabinet is rendered.',
 '-rough':'Lighter areas scatter the reflection more broadly. Darker areas stay polished.',
 '-height':'Pale areas stand higher. The two samples use different depth scales. Fine cuts can be easier to spot in this view.'
 }[suffix];
 for(const [id,key] of [['wood','timber'],['metal','metal']]){
   const el=q('#sample-'+id);el.src=src(key+amount+suffix);el.alt=id+' · '+(suffix.slice(1)||'colour')+' · '+amount*25+'% wear'
 }
 q('#percentage').value=amount*25+'%';q('#mix-amount').setAttribute('aria-valuetext',amount*25+'%');
 q('#method').textContent=desc
}
all('[data-map]').forEach(btn=>btn.onclick=()=>{
 all('[data-map]').forEach(b=>b.setAttribute('aria-pressed',String(b===btn)));
 suffix=btn.dataset.map;samples()
});
q('#mix-amount').oninput=samples;samples();
const brass={
 bare:'The uncoated brass uses a reflectance estimate for a 70% copper, 30% zinc alloy. There is no dirt or pitting on the brass in this control.',
 touch:'Dirt has its own dull surface. It collects in cuts and thins towards the middle of the grip. The metal beneath it keeps the same reflectance as the clean control.',
 stored:'The same deposits cover more of the surface. Look for the changes beside the screws and along the raised borders. The centre of the grip retains traces of polish.',
 rub:'In this earlier trial, the photographs supply colour as well as wear. Compared with In use, less of the room reflects in the plaque.'
};
const boards={
 blend:['wood_table_worn','Poly Haven’s worn table supplies one continuous run of fibres. Follow the small knot near the left pull. The second sample contributes fine scuffs. All three mounted studies use the earlier salt brass.'],
 joiner:['Wood092','The scan runs across the drawer. Follow the splits through the stain. A second map adds small pores. The lower strip uses the same fittings and window as the worn table.'],
 burl:['amber','The swirls in this generated stock survive staining. Dense figure continues almost everywhere. Compare this with the changes of scale in the highboy photograph in the catalog.']
};
function pick(attribute,fn){
 const options=all('[data-'+attribute+']');
 for(const button of options)button.onclick=()=>{
   for(const option of options)option.setAttribute('aria-pressed',String(option===button));
   fn(button.dataset[attribute]);
 };
 fn(options.find(b=>b.getAttribute('aria-pressed')==='true').dataset[attribute]);
}
pick('alloy',key=>{link.querySelector('img').src=src('module-'+key)});
pick('metal',key=>{
 q('.coupon img').src=q('.coupon').href=src('coupon-'+key);
 q('#metal-caption').textContent=brass[key]
});
pick('board',key=>{
 for(const anchor of all('[data-strip]')){
  anchor.querySelector('img').src=anchor.href=src(key+'-'+anchor.dataset.strip);
  anchor.target='_blank';anchor.rel='noopener'
 }
 q('#board-source').href='catalog/index.html#'+boards[key][0];
 q('#board-caption').textContent=boards[key][1]
});

