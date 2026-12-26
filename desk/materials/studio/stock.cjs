// Manufacture packed shader inputs. All dimensions in drawing units unless marked.
const {dependency}=require('../../../tools/browser.cjs'),sharp=dependency('sharp');
const {sin,cos,hypot,min,max,floor,pow,PI}=Math;
let seed=24122026;
function rand(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296}
const unit=x=>min(1,max(0,x)),clamp=x=>Math.round(min(255,max(0,x))), lerp=(a,b,t)=>a+(b-a)*t;
const R=Float32Array.from({length:512*512},()=>rand()*2-1);
function noise(x,y){
 let X=floor(x),Y=floor(y);x-=X;y-=Y;x=x*x*(3-2*x);y=y*y*(3-2*y)
 let a=X&511,b=(X+1)&511,c=(Y&511)*512,d=((Y+1)&511)*512;
 return lerp(lerp(R[c+a],R[c+b],x),lerp(R[d+a],R[d+b],x),y)
}
const fb=(x,y)=>noise(x,y)*.61+noise(x*2.9,y*2.9)*.35+noise(x*7.7,y*7.7)*.23+noise(x*17,y*17)*.14
const svg=(w,h,paths)=>Buffer.from('<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'" viewBox="0 0 '+w+' '+h+'"><rect width="100%" height="100%"/>'+paths+'</svg>')
const stock=(name,w,h,crop)=>{let buf=sharp('../../art/'+name+'.webp');if(crop)buf=buf.extract(crop);return buf.resize(w,h,{fit:'fill'}).removeAlpha().raw().toBuffer()}
const out=(pixels,w,h,name)=>sharp(pixels,{raw:{width:w,height:h,channels:3}}).png().toFile('.work/'+name+'.png')
const scalar=async(img,r=0)=>{let s=sharp(img).greyscale();if(r)s=s.blur(r);return s.raw().toBuffer()}
function scars(w,h,n,scale=1){
 let lines='';
 for(let i=0;i<n;i++){
 let x=w*rand(),y=h*rand(),l=scale*(5+pow(rand(),4)*188),a=i%6===0?rand()*PI:rand()*.65-.48,b=rand()*3-.6,r=scale*(.29+pow(rand(),6)*1.8);
 for(let j=0;j<1+floor(4*rand()**3);j++){
 let dx=cos(a)*l,dy=sin(a)*l;
 lines+='<path d="M'+x+' '+y+' q'+dx*.52+' '+(dy*.5+b)+' '+dx+' '+dy+'" opacity="'+(.25+rand()*.75)+'" stroke-width="'+r+'"/>'
 x+=rand()*14;y+=rand()*6;a+=rand()*.08-.04;l=l*(.3+rand()*.8)
 }}
 return scalar(svg(w,h,'<g fill="none" stroke="white">'+lines+'</g>'))
}
async function metal(){
 const w=1792,h=1152;
 const img=await stock('grip',w,h,{left:214,top:378,width:1110,height:246})
 const sc=await scars(w,h,3950,1.3),p=Buffer.alloc(w*h*3)
 for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){
 let x=k/3,y=j/3,hair=sc[i]/255
 let stain=fb(x/26,y/22), bl=fb(x/6,y/5), pit=fb(x*1.41,y*1.41),grit=noise(x*4,y*4),brush=noise(x*.143,y*3.4)
 let level=(img[3*i]+img[3*i+1])/450-.73
 let d=unit(.36+stain*.47+bl*.38+pit*.27+grit*.13+brush*.091-hair*.68-level*.49)
 let verd=unit((d+.14*noise(x/4,y/7)-.746)*4.3)
 p[3*i]=clamp(255*d)
 p[3*i+1]=clamp(255*verd)
 p[3*i+2]=clamp(140+bl*27+pit*19+grit*11+brush*8+level*38-verd*88-hair*140)
 }
 await out(p,w,h,'oxide')
}
/* Additional procedural maps built from the project's three stock samples. */
function cuts(w,h,n) {
 const pixels=new Float32Array(w*h)
 for(let i=0;i<n;i++){
 let x=w*rand(),y=h*rand(),l=7+pow(rand(),8)*480,a=i%6===0?rand()*PI:rand()*.78-.58,b=rand()*6-2,r=.47+pow(rand(),7)*3.2;
 for(let j=0;j<1+floor(3*rand()**3);j++){
 let dx=cos(a)*l,dy=sin(a)*l;
 let strength=.24+rand()*.74;
 for(let q=0;q<l;q++){
   let t=q/l,u=x+dx*t,v=y+dy*t+b*t*(1-t)*4;
   let rad=r*(.06+sin(PI*t)**.44)*(.83+rand()*.35)
   for(let yy=floor(v-rad);yy<=v+rad+1;yy++)for(let xx=floor(u-rad);xx<=u+rad+1;xx++){
    if(xx<0||xx>=w||yy<0||yy>=h)continue
    let index=xx+yy*w
    pixels[index]=max(pixels[index],strength*unit(rad-hypot(u-xx,v-yy)+.46))
   }
 }
 x+=rand()*14;y+=rand()*6;a+=rand()*.08-.04;l=l*(.3+rand()*.8)
 }}
 return pixels
}
async function walnut(){
 const w=3600,h=2160
 const wood=await stock('walnut',1536,1536)
 const drawer=await stock('oak',1536,1024)
 const scars=cuts(w,h,2100)
 const c=Buffer.alloc(w*h*3),p=Buffer.alloc(w*h*3)
 for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){
 let x=k/3,y=720-j/3, edge=min(x,1200-x), s=edge<77;
 if(s===false&&y>224&&y<643)continue
 let d=y<168&&y>34&&edge>51
 let u=d?floor(119+edge*1.52):s?floor(1475-y*1.9):floor(x*1.22)
 let v=d?floor(994-y*1.32):s?floor((x<600?442:238)+edge*2):floor(y>600?(720-y)*2+520:1190-y)
 // Match the veneer, then break the match where the original stock carries a long knife scar.
 if(d&&x>600){
   v=floor(647-y*1.28)
   u=floor(1014-edge*1.5)
 }
 let src=d?drawer:wood, idx=3*(v*1536+u),r=src[idx],g=src[idx+1],b=src[idx+2]
 let val=.6*g+.4*r
 let hit=d?min(Math.abs(edge-52),Math.abs(y-30),Math.abs(y-173)):s?min(...[7,22,44,58,66].map(v=>Math.abs(v-edge))):min(Math.abs(713-y),Math.abs(660-y),Math.abs(200-y))
 let grain=s?noise(x*1.1,y*.12):noise(x*.11,y*1.3)
 let pat=fb(x/26,y/22),pit=fb(x/3,y/3),hair=scars[i],micro=noise(x*3,y*3)
 let rub=d?max(0,1-hypot((edge-235)/128,(y-63)/42)):0
 let chips=unit((pit*.38+pat*.38+micro*.21+max(0,1-hit/5)+rub*.68-.82)*3.2)
 let worn=unit(chips+hair)
 let f=1.03+grain*.071+pat*.11+pit*.09+micro*.044+rub*.22
 if(d&&x>600)f*=.94
 if(d&&x<=600)f*=.93
 if(d&&x<=600&&r>186&&g>138)f*=.68
 if(d&&Math.abs(x-600)<.72)f*=.42
 c[i*3]=clamp(lerp((r*1.31-16)*f,212+pit*32,worn))
 c[i*3+1]=clamp(lerp((g*1.33-7+r*.058)*f,138+pit*34,worn))
 c[i*3+2]=clamp(lerp((b*1.32+4+r*.04)*f,71+pit*25,worn))
 p[i*3]=clamp(155+grain*17+pit*20+micro*10+(val-78)*.42-94*worn)
 p[i*3+1]=clamp(84+grain*5+pat*53+pit*24+micro*16+worn*88-rub*20)
 p[i*3+2]=clamp(170+pat*52-worn*180-pit*44)
 }
 await out(c,w,h,'wood');await out(p,w,h,'woodwork')
}
function foil(w,h){
 let d='<g transform="scale(3)" fill="none" stroke="white" stroke-width="1.16">'
 for (const [x,v,wt,r] of [[11,10,1.3,9],[14.5,13.5,.66,9],[26,25,1.14,22],[27.8,27,.56,22]])d+='<rect x="'+x+'" y="'+v+'" width="'+(1080-2*x)+'" height="'+(458-2*v)+'" rx="'+r+'" stroke-width="'+wt+'"/>'
 for(let [x,y,a,count] of [[40,20,0,50],[1040,438,180,50],[20,409,-90,18],[1060,49,90,18]]){
  d+='<g transform="translate('+x+' '+y+') rotate('+a+')">'
  for(let i=0;i<count;i++)d+='<g transform="translate('+i*20+' 0)"><path d="M0 0 Q5 -6 10 0 Q15 6 20 0 M0 0 Q5 6 10 0 Q15 -6 20 0" stroke-width=".92"/><circle cx="5" r=".75"/><circle cx="15" r=".75"/><path d="M10 -4 V4"/></g>'
  d+='</g>'
 }
 for(const sx of [1,-1])for(const sy of [1,-1]){
   d+='<g transform="translate('+(sx==1?0:1080)+' '+(sy==1?0:458)+') scale('+sx+' '+sy+')">'
   for(let a=0;a<2;a++)d+='<path transform="'+(a?'matrix(0 1 1 0 0 0)':'')+'" d="M33 33 C48 50 55 31 69 34 C90 39 74 53 69 46 Q66 39 73 42 M42 39 Q39 31 56 33 Q42 37 42 39 M75 35 Q92 41 125 35 M75 35 Q114 35 154 30" />'
   for(let [x,y,r] of [[21,20,7],[49,49,10],[73,74,3],[21,30,1.25],[30,21,1.25]])d+='<path fill="white" stroke="none" transform="translate('+x+' '+y+') scale('+r+')" d="M0 -1 Q.06 -.06 1 0 Q.06 .06 0 1 Q-.06 .06 -1 0 Q-.06 -.06 0 -1"/>'
   // crescent corners meeting the mount of the central glass
   d+='<path d="M242 29 C370 27 370 44 304 87 C262 115 301 135 310 109 Q311 94 300 102 Q297 107 303 107 M324 37 Q364 47 313 71 M302 83 Q277 97 288 121 M301 129 Q323 118 318 99 M310 93 Q309 81 334 69 M329 56 Q348 49 328 45 M283 89 L287 93 M319 138 Q312 146 313 164 M318 129 Q331 95 330 79" />'
   for(let [x,y] of [[304,53],[279,82],[291,132],[315,56]])d+='<path d="M'+x+' '+(y-5)+' l1.4 4 4 1 -4 1 -1.4 4 -1.4 -4 -4 -1 4 -1Z"/>'
   d+='</g>'
 }
 return svg(w,h,d+'</g>')
}
async function leather(){
 const w=3240,h=1374;
 const imprint=foil(w,h),gild=await scalar(imprint),depression=await scalar(imprint,2.1)
 const img=await stock('hide',w,h,{left:103,top:111,width:1344,height:724})
 const sc=cuts(w,h,1030),p=Buffer.alloc(w*h*3),c=Buffer.alloc(w*h*3)
 for(let j=0,i=0;j<h;j++)for(let k=0;k<w;k++,i++){
 let x=k/3,y=j/3,hair=sc[i],r=img[3*i],g=img[3*i+1],b=img[3*i+2]
 let stain=fb(x/45,y/48),bl=fb(x/6,y/5),pit=fb(x*1.58,y*1.41),grit=noise(x*4,y*4)
 let level=(r+g*1.8+b)*.26
 let scar=unit((r-g)*.037+hair+max(0,(bl+stain+pit*.5-1.08)*.33))
 let f=1.08+stain*.13+bl*.14+pit*.19+grit*.08
 let groove=depression[i]/255
 let metal=gild[i]/255*unit((.32+bl*.44+pit*.51+grit*.38-hair*.8)*3.6)
 let edge=min(x,y,1080-x,458-y)
 let crease=unit((1-Math.abs(edge-6)/1.8)*1.24)
 f*=1-groove*.84-crease*.55
 c[3*i]=clamp(lerp((r*.81+3)*f,165+pit*36,scar))
 c[3*i+1]=clamp(lerp((g*1.32-5)*f,91+pit*36,scar))
 c[3*i+2]=clamp(lerp((b*1.54-3)*f,53+pit*30,scar))
 p[3*i]=clamp(137+bl*17+pit*24+grit*11+(level-41)*.84-groove*147-hair*120-crease*109)
 p[3*i+1]=clamp(135+stain*17+bl*26+pit*17+grit*18+scar*39-metal*66)
 p[3*i+2]=clamp(metal*255)
 }
 await out(p,w,h,'leatherwork');await out(c,w,h,'leather')
}

async function main(){if(process.argv[2]!=='skip')await metal(); seed=2709;await walnut();await leather()}
main().catch(e=>{console.error(e);process.exit(1)})


