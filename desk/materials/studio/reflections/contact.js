'use strict';
const q=s=>document.querySelector(s),all=s=>[...document.querySelectorAll(s)]
const pressed=(button,on)=>button.setAttribute('aria-pressed',String(on))
const group=(key,value)=>all('[data-'+key+']').forEach(button=>pressed(button,button.dataset[key]===value))
const roomNames={lamp:'Reading lamp',rake:'Side window',alcove:'Earlier version'}
const notes={
 lamp:['Lift the pull and watch the shadow move from the grain above the grip to the upper moulding.','The grain behind the grip catches the lamp again. The moving shadow now crosses the upper trim.'],
 rake:['Follow the shadow to the right of the curved arm. Much of the barrel’s shadow falls into the lower trim.','The shadow moves to the right as the distance between grip and drawer increases.'],
 alcove:['The soft fill lights the wood from several directions. The resting barrel hides much of its own shadow.','Raising the grip uncovers the wood below it. Compare the spread of this shadow with the reading lamp.']
}
const detail={
 plain:['The original base passes into a flat board. Look at the edge under the lowest petal.','The bronze edge disappears into the face of the drawer. The shellac continues to the edge of the metal.'],
 seat:['A stepped shoulder sits down in a matching cut. The lip follows the underside of each lobe. The outer leaves stand free.','The recess follows the stepped outline around the screw. A narrow bevel catches light under the lower edge.'],
 bare:['The round bore receives the pivot post. The shallow scalloped cut supports its foot. The open scrolls leave the board intact.','A small pilot hole sits beneath the screw. The shellac is broken at the line that bears the flange.']
}
let room='lamp',layer='full',up=false,trace=false,zoom=false,x=.5,y=.5,stamp=0,wait
const stage=q('#viewport'),main=q('#proof img')
function showMarks(){
 const index=layer==='bare'?'bare':layer==='open'?(up?'openUp':'openDown'):(up?'up':'down')
 pressed(q('#trace'),trace)
 q('#marks').hidden=q('#measurements').hidden=!trace
 q('#trace-note').hidden=trace
 if(!trace)return
 const pairs=window.drawerPatches?.[room]
 if(!pairs)return
 pairs.forEach((levels,i)=>q(i?'#trim':'#grip').textContent=(100*levels[index]/levels.bare).toFixed(1)+'%')
}
function draw(){
 const on=layer!=='bare'&&up
 const key=room+'-pull'+(room==='alcove'?'':'-set')+(layer==='full'?'':'-'+layer)+(on?'-up':'')
 const file='seats/'+key+'.webp',current=++stamp
 const image=new Image()
 clearTimeout(wait)
 wait=setTimeout(()=>q('#busy').hidden=false,220)
 image.src=file
 image.decode().then(()=>{
  if(current!==stamp)return
  main.src=file
  main.alt=roomNames[room]+', '+(layer==='bare'?'hardware removed':(on?'handle lifted':'handle hanging')+(layer==='open'?' with only its shadow visible':''))
  q('#open').href=file
  q('#busy').hidden=true
  clearTimeout(wait)
  showMarks()
 },()=>{
  if(current!==stamp)return
  clearTimeout(wait)
  q('#busy').hidden=true
  q('#hint').textContent='The render is unavailable. Keep the seats folder with this study.'
 })
 group('room',room)
 group('layer',layer)
 q('#lift').disabled=layer==='bare'
 pressed(q('#lift'),on)
 q('#lift span').textContent=on?'Lower pull':'Lift pull'
 q('#name').textContent=layer==='full'?(on?'Raised 52°':'Brass on walnut'):layer==='open'?'Cast shadow':'Uncovered wood'
 q('#hint').textContent=layer==='full'?notes[room][+on]:layer==='open'?
 'The fittings are invisible to the camera. They still block and reflect light. Switch to Wood only to remove them from the scene.':
 room==='alcove'?'The original face is flat. Choose the reading lamp or side window to see the three recessed seats.':
 'The two posts and central pin locate the pull. No cut follows the swinging arm or the open scrolls.'
}
function pan(){
 stage.dataset.mode=zoom?'zoom':''
 stage.style.setProperty('--mag',zoom?'2.35':'1')
 stage.style.setProperty('--x',100*x+'%')
 stage.style.setProperty('--y',100*y+'%')
 pressed(q('#zoom'),zoom)
}
function changeZoom(){
 zoom=!zoom
 if(!zoom)x=y=.5
 pan()
}
const limit=v=>Math.max(0,Math.min(1,v))
function point(e){
 const r=stage.getBoundingClientRect()
 x=limit((e.clientX-r.left)/r.width)
 y=limit((e.clientY-r.top)/r.height)
}
let moved=false,origin
stage.onpointerdown=e=>{origin=[e.clientX,e.clientY];moved=false;if(zoom)stage.setPointerCapture(e.pointerId)}
stage.onpointermove=e=>{
 if(origin&&Math.hypot(e.clientX-origin[0],e.clientY-origin[1])>5)moved=true
 if(zoom){point(e);pan()}
}
stage.onclick=e=>{if(!moved){point(e);changeZoom()}}
stage.onkeydown=e=>{
 const d={ArrowLeft:[-.08,0],ArrowRight:[.08,0],ArrowUp:[0,-.08],ArrowDown:[0,.08]}[e.key]
 if(d){e.preventDefault();zoom=true;x=limit(x+d[0]);y=limit(y+d[1]);pan()}
 if(e.key===' '||e.key==='Enter'||(zoom&&e.key==='Escape')){e.preventDefault();changeZoom()}
}
q('#zoom').onclick=changeZoom
q('#lift').onclick=()=>{up=!up;draw()}
q('#trace').onclick=()=>{trace=!trace;showMarks()}
all('[data-room]').forEach(button=>button.onclick=()=>{
 room=button.dataset.room
 q('#small-room').value=room
 desk()
 draw()
})
all('[data-layer]').forEach(button=>button.onclick=()=>{layer=button.dataset.layer;draw()})
function fit(key){
 group('fit',key)
 for(const id of ['foot','plate']){
  const a=q('#'+id)
  a.href='seats/lamp-'+id+({plain:'',seat:'-set',bare:'-set-bare'}[key])+'.webp'
  a.firstElementChild.src=a.href
  a.firstElementChild.alt=(id==='foot'?'Pivot foot':'Nameplate')+' · '+({plain:'original mounting',seat:'recessed seat',bare:'fittings removed'}[key])
 }
 q('#pivot-desc').textContent=detail[key][0]
 q('#plate-desc').textContent=detail[key][1]
}
all('[data-fit]').forEach(b=>b.onclick=()=>fit(b.dataset.fit))
function desk(){
 const rig=q('#small-room').value
 const src=rig==='alcove'?'views/alcove-case.webp':'seats/'+rig+'-case-set.webp'
 q('#mini').href=q('#large').href=q('#mini img').src=src
}
q('#small-room').onchange=desk
all('[data-width]').forEach(b=>b.onclick=()=>{
 group('width',b.dataset.width)
 q('.sample').style.setProperty('--width',b.dataset.width+'px')
})
new ResizeObserver(()=>q('#px').textContent=Math.round(q('#mini').getBoundingClientRect().width)+' px').observe(q('#mini'))
draw()
fit('seat')
desk()
