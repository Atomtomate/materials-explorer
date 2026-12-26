'use strict'
const glass=document.querySelector('canvas'),ctx=glass.getContext('2d',{alpha:true});
const cache=new Map();
let x=.14,y=.14,wear=.6,scheduled=false,revision=0;
const clamp=t=>Math.max(0,Math.min(1,t));
function exposure(id){
 let entry=cache.get(id);
 if(!entry){
  const image=new Image();
  image.decoding='async';image.src='key-'+id+'.webp';
  entry=image.decode().then(()=>image);
  cache.set(id,entry)
 }else{
  cache.delete(id);cache.set(id,entry)
 }
 while(cache.size>12)cache.delete(cache.keys().next().value);
 return entry
}
function schedule(){
 revision++;
 if(!scheduled){scheduled=true;requestAnimationFrame(mix)}
}
async function mix(){
 scheduled=false;
 const turn=revision;
 const dx=x-.5,dy=y-.5,k=(Math.atan2(dy,dx)*8/Math.PI+16)%16,base=Math.floor(k),f=k-base;
 const r=clamp(Math.hypot(dx,dy)*2.12);
 const blend=[];
 for(const [j,w] of [[base,r*(1-f)],[(base+1)%16,r*f],[16,1-r]]){
  for(const [state,t] of [[0,1-wear],[1,wear]]){
   if(w*t>.001)blend.push({frame:exposure(state+'-'+j),weight:w*t})
  }
 }
 const frames=await Promise.all(blend.map(b=>b.frame));
 if(turn!==revision)return;
 // Weighted source-over, without reading pixels. This also works with opaque file origins.
 let total=0;
 for(let i=0;i<frames.length;i++){
  const w=blend[i].weight;total+=w;ctx.globalAlpha=w/total;ctx.drawImage(frames[i],0,0)
 }
 ctx.globalAlpha=1;
}
function shift(a,b,c=wear){
 if(Number.isFinite(a))x=clamp(a);if(Number.isFinite(b))y=clamp(b);
 if(Number.isFinite(c))wear=clamp(c);
 schedule()
}
window.addEventListener('message',e=>{
 const m=e.data;if(m?.type==='light')shift(m.x,m.y,m.wear)
});
function pointer(e){
 if(!e.isPrimary)return;
 const box=glass.getBoundingClientRect();
 shift((e.clientX-box.left)/box.width,(e.clientY-box.top)/box.height)
}
glass.addEventListener('pointermove',pointer);
glass.addEventListener('pointerdown',e=>{glass.setPointerCapture(e.pointerId);pointer(e)});
glass.addEventListener('keydown',e=>{
 const a=({ArrowLeft:[-.075,0],ArrowRight:[.075,0],ArrowDown:[0,.075],ArrowUp:[0,-.075],'+':[0,0,.1],'=':[0,0,.1],'-':[0,0,-.1]})[e.key];
 if(a){e.preventDefault();shift(x+a[0],y+a[1],wear+(a[2]||0))}
});
schedule()
