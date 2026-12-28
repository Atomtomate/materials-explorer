'use strict';
// A CPU light pass keeps the plate usable in a file:// iframe with GPU acceleration off.
// The fixed plates store pigment, local slope + lustre, and three independent wear masks.
(()=>{
const canvas=document.querySelector('canvas'),ctx=canvas.getContext('2d',{alpha:false});
let lamp=[.16,.13],wear=.6,paint=null,raf=0,settle=0;
const clamp=v=>Math.max(0,Math.min(1,v));
const dot2=(x,y)=>x*x+y*y, lerp=(a,b,k)=>a+(b-a)*k;
function schedule(){
 if(!paint)return;
 if(!raf)raf=requestAnimationFrame(()=>{paint(false);raf=0});
 clearTimeout(settle);
 settle=setTimeout(()=>paint(true),180);
}
addEventListener('resize',schedule);
addEventListener('message',e=>{
 if(e.data?.type!=='light')return;
 const {x,y,wear:aged}=e.data;
 if(Number.isFinite(x)&&Number.isFinite(y))lamp=[clamp(x),clamp(y)];
 if(Number.isFinite(aged))wear=clamp(aged);
 schedule();
});
const follow=e=>{
 const box=canvas.getBoundingClientRect();
 lamp=[clamp((e.clientX-box.left)/box.width),clamp((e.clientY-box.top)/box.height)];
 schedule();
};
canvas.addEventListener('pointermove',follow);canvas.addEventListener('pointerdown',follow);

function pass(images,w){
 const h=w*2/3,k=900/w;
 const temp=document.createElement('canvas');temp.width=w;temp.height=h;
 const t=temp.getContext('2d',{willReadFrequently:true});
 t.imageSmoothingQuality='high';
 const maps=images.map(img=>{t.drawImage(img,0,0,w,h);return t.getImageData(0,0,w,h).data});
 const [base,normal,marks]=maps,dest=t.createImageData(w,h),out=dest.data;
 const nz=new Float32Array(w*h),radius=new Float32Array(w*h);
 for(let y=0,p=0;y<h;y++)for(let x=0;x<w;x++,p++){
   const j=p*4;
   nz[p]=Math.sqrt(Math.max(.04,1-dot2((normal[j]-128)/127,(normal[j+1]-128)/127)));
   radius[p]=Math.sqrt(dot2((x+.5)*k-450,(y+.5)*k-273));
 }
 return ()=>{
  const sx=lamp[0]*2-1,sy=lamp[1]*1.8-.9,ss=Math.sqrt(sx*sx+sy*sy);
  const ax=ss<.0005?-.7:sx/ss,ay=ss<.0005?-.7:sy/ss,slant=clamp(ss*2.7);
  const age=wear*.00392157;
  for(let row=0,p=0;row<h;row++){
   const y=(row+.5)*k-273,fy=(y-27)/600,ly=sy-y*.00122;
   for(let col=0;col<w;col++,p++){
    const i=p<<2,x=(col+.5)*k-450,fx=x/900,r=radius[p];
    const lx=sx-x*.00123,L=1/Math.sqrt(lx*lx+ly*ly+.344);
    const nx=(normal[i]-128)/127,ny=(normal[i+1]-128)/127,z=nz[p];
    const metal=clamp((normal[i+2]-58)*.0065);
    const nl=clamp((nx*lx+ny*ly+.586*z)*L);
    const nHalf=clamp((nl+z)/Math.sqrt(2+1.172*L));
    const n2=nHalf*nHalf,n4=n2*n2,n8=n4*n4,n16=n8*n8;
    const dH=dot2(fx+.5-lamp[0],fy+.5-lamp[1]);
    const across=1/(1+3.1*dH);
    const exposure=(.62+.72*across)*(.80+.2*slant);
    const flake=marks[i]*age,grime=marks[i+1]*age,patina=clamp(marks[i+2]*age*1.17);
    const vignette=.98-.78*(fx*fx+fy*fy);
    let shade=(.34+.95*nl)*exposure*vignette;
    const mask=clamp((r-183)*.98)*clamp((253-r)*.74);
    const shiny=metal*(1-.82*patina);
    const spec=n8*(.055+.145*shiny)+n16*n16*(.82*shiny+.07);
    let highlight=spec*exposure*180*(.38+.62*slant);
    let br=base[i],bg=base[i+1],bb=base[i+2];
    let shadow=1;
    if(r>249&&r<287){
      const offset=11.2*L;
      const dr=Math.sqrt(dot2(x+offset*lx,y+offset*ly));
      shadow*=1-.76*clamp((r-249)*.24)*clamp((265-dr)/15);
    }
    if(y>210&&Math.abs(x)<180){
      const qx=Math.abs(x),qy=Math.abs(y-272);
      const blocker=Math.max(qx+qy*1.1-145,qy-34);
      const plaque=clamp(.65-blocker*.6);
      shadow=lerp(shadow,1,plaque);
      shade=Math.max(shade,plaque*(.78+.1*across));
      const shift=Math.abs(x+lx*L*11),d=Math.abs(y-272+ly*L*11);
      const value=Math.max(shift+d*1.1-145,d-35);
      shadow*=1-.68*clamp((9-value)/11)*clamp((blocker+1)*.52);
    }
    const axis=(x*ax+y*ay)/Math.max(r,1);
    if(mask>0){
      const a2=axis*axis,a4=a2*a2,a8=a4*a4,a16=a8*a8;
      const bounce=(1-a2)*(1-a2),conic=bounce*bounce*bounce;
      const streak=(a16*.97+conic*.37)*slant;
      highlight+=shiny*mask*(streak*(axis>0?123:94)+42*n8);
      shadow*=1-.24*(1-nl);
    }
    const bare=clamp(flake*(metal*.55+.68));
    br=lerp(br,36,patina);bg=lerp(bg,92,patina);bb=lerp(bb,76,patina);
    br=lerp(br,168+metal*81,bare);bg=lerp(bg,102+metal*88,bare);bb=lerp(bb,55+metal*56,bare);
    const oil=(1-.90*grime);
    br*=oil;bg*=oil;bb*=oil;
    highlight+=flake*(31+82*spec);
    let fr=br*shade*(.98+.065*across)+highlight;
    let fg=bg*shade*(.93+.065*across)+highlight*(.83+.08*shiny);
    let fb=bb*shade*(.96-.10*across)+highlight*(.78-.24*shiny);
    if(r<183.4){
      const h=axis*r/183,t=(x*ay-y*ax)/183;
      const fac=clamp((183.4-r)*2);
      const edge=1-clamp((r-159)/25)*(.35+axis*.22);
      const g1=clamp((h-.56)*10)*clamp((1.03-h)*3.9);
      const g2=clamp(1.02-5*t*t),g3=clamp(1-Math.abs(r-177)/3.7);
      const glint=slant*(g1*(13+34*g2*g2)*clamp(1.5-t*t*2)+93*g3*clamp((axis-.82)*5.5));
      const reflect=metal*.76;
      fr=lerp(fr,(lerp(br,fr,.83*reflect)+glint*.81)*edge,fac);
      fg=lerp(fg,(lerp(bg,fg,.80*reflect)+glint*.91)*edge,fac);
      fb=lerp(fb,(lerp(bb,fb,.7*reflect)+glint)*edge,fac);
    }
    out[i]=fr*shadow;out[i+1]=fg*shadow;out[i+2]=fb*shadow;out[i+3]=255;
   }
  }
  if(canvas.width!==w){canvas.width=w;canvas.height=h}
  ctx.putImageData(dest,0,0);
 }
}
Promise.all(prints.map(url=>{let img=new Image();img.src=url;return img.decode().then(()=>img)})).then(images=>{
 // At rest supersample fine incisions. While the lamp moves, skip subpixel micro-grain.
 const quick=pass(images,innerWidth<600?540:810);
 let still,previous=0;
 paint=detail=>{
   if(!detail)return quick();
   const w=Math.min(2250,Math.max(900,Math.ceil(innerWidth*Math.max(devicePixelRatio,1.7)/3)*3));
   if(previous!==w){previous=w;still=pass(images,w)}
   still()
 };
 paint(true);
});
})();
