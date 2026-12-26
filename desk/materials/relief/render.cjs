/* CPU renderer for a fixed orthographic camera.
   Node 22+ with sharp. Run "node render.cjs" in this folder to bake the full viewer.
   "node render.cjs preview" writes a 900 × 600 proof in ../../.work/relief. */
'use strict';
const fs=require('fs'),path=require('path'),sharp=require('../../../tools/browser.cjs').dependency('sharp');
const build=require('./cabinet.cjs');
const {PI,max,min,abs,sqrt,floor,sin,cos,pow,round}=Math,TAU=PI*2;
const sat=x=>max(0,min(1,x)),sm=(a,b,x)=>{x=sat((x-a)/(b-a));return x*x*(3-2*x)};
const GLASS=1,BRASS=2,LEATHER=3,WOOD=4,INK=5;
const t0=Date.now(),info=msg=>console.log(((Date.now()-t0)/1000).toFixed(2)+'s '+msg);
const preview=process.argv.includes('preview'),S=preview&&!process.argv.includes('final-size')?1:2,L=16;
const work=path.join(__dirname,'../../.work/relief/');
const out=preview?work:__dirname;
fs.mkdirSync(work,{recursive:true});
const angle=n=>TAU*n/L;
async function illuminate(wear){
 const {W,H,z,m,R,G,B,rough,size}=await build(S,wear);
 info('geometry');
 const arr=()=>new Float32Array(size);
 const nx=arr(),ny=arr(),nz=arr(),er=arr(),eg=arr(),eb=arr();
 const shadow=Array.from({length:L},()=>new Uint8Array(size));
 const ao=arr();
 // Direct visibility from each source direction. A set of horizons around every point
 // also estimates the share of the environment hidden by the neighbouring relief.
 for(let k=0;k<L;k++){
 const dx=cos(angle(k)),dy=sin(angle(k)),steps=[];
 for(let d=1;d<72*S;d+=d<5?1:d<16?2:d<32?3:floor(d/8)){
 const u=round(dx*d),v=round(dy*d);steps.push({u,v,offset:u+v*W,inv:S/sqrt(u*u+v*v)})
 }
 const field=shadow[k];
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 const i=x+y*W,s=z[i];let horizon=0;
 if(m[i]===GLASS&&s>26){field[i]=255;continue}
 if(x<72*S||x>W-72*S||y<72*S||y>H-72*S){
 for(let q=0;q<steps.length;q++){
 const a=steps[q]; if(x+a.u<0||x+a.u>=W||y+a.v<0||y+a.v>=H)break;
 horizon=max(horizon,(z[i+a.offset]-s)*a.inv)
 }
 }else for(let q=0;q<steps.length;q++){
 const a=steps[q];horizon=max(horizon,(z[i+a.offset]-s)*a.inv)
 }
 ao[i]+=horizon/sqrt(horizon*horizon+1)/L;
 field[i]=round(255*sm(.79,.34,horizon))
 }}
 info('visibility');
 const grey=Buffer.alloc(size),depth=Buffer.alloc(size);
 const normalSpan=S===1?1:1;
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 const i=y*W+x,j=m[i],metal=j===BRASS||j===INK,glass=j===GLASS,h=z[i];
 const gradient=j===WOOD?.41:j===LEATHER?.63:1;
 const a=(x===0||x===W-1?0:z[i-normalSpan]-z[i+normalSpan])*.5*S*gradient;
 const b=(y===0||y===H-1?0:z[i-normalSpan*W]-z[i+normalSpan*W])*.5*S*gradient;
 const c=1/sqrt(1+a*a+b*b),u=nx[i]=a*c,v=ny[i]=b*c;nz[i]=c;
 const dark=max(.08,1-1.31*ao[i])**1.7;
 grey[i]=255*dark;depth[i]=sat((h+3)/37)*255;
 const rx=2*u*c,ry=2*v*c,rz=2*c*c-1;
 const roughness=rough[i],spread=roughness*roughness;
 const fr=(1-c)**5,spec=j===INK?.42:metal?1:.04;
 let environmentR=0,environmentG=0,environmentB=0;
 // Stationary room reflection: dark bench, two thin softboxes, a cold window
 // interrupted by a sash and the warm horizon of the opposite wall.
 const theta=ry*.87-rx*.32+.31*(y/H-.5)-.08*(x/W-.5),phi=rx*.87+ry*.32+.46*(x/W-.5)+.19*(y/H-.5);
 const broad=spread*.83+.015;
 const band=sm(broad,-broad,abs(theta-.43)-.12);
 const ceiling=sm(.28,-.45,ry);
 const warm=sm(broad,-broad,abs(theta+.28)-.055)*(.28+sm(-.65,.3,phi));
 const panel=sm(broad,-broad,abs(phi-.42)-.115)*sm(broad,-broad,abs(theta+.32)-.37);
 const strip=sm(broad,-broad,abs(theta+.69)-.09)*sm(-.35,.2,rz);
 const wall=.026+.06*ceiling+.013*sin(17*phi-4*theta)+.041*(1-rz);
 environmentR=wall+warm*.32+band*.54+strip*.79+panel*.68;
 environmentG=wall*.98+warm*.26+band*.51+strip*.75+panel*.66;
 environmentB=wall*1.02+warm*.20+band*.66+strip*.77+panel*.98;
 if(glass){
 environmentR=.09*panel+.087*warm+.055*strip;
 environmentG=.12*panel+.11*warm+.064*strip;
 environmentB=.15*panel+.146*warm+.073*strip;
 }
 // One reflected visibility ray for the rim, the shaped brass and the varnish.
 // A masked portion of the reflected room receives the colour of the hit surface.
 if(!glass&&(metal||rz<.75)){
 for(let d=1.6;d<60*S;d+=max(1.7,d*.18)){
 const px=round(x+rx*d),py=round(y+ry*d);
 if(px<0||px>=W||py<0||py>=H)break;
 const q=px+py*W;
 if(z[q]>h+d*rz/S+.31){
 const mix=metal?.75:.45;
 environmentR=environmentR*(1-mix)+mix*(.042+R[q]*.51);
 environmentG=environmentG*(1-mix)+mix*(.035+G[q]*.44);
 environmentB=environmentB*(1-mix)+mix*(.019+B[q]*.34);
 break
 }
 }}
 const F=j===GLASS?.038:spec;
 const sr=(1-fr)*(metal?R[i]*F:F)+fr,sg=(1-fr)*(metal?G[i]*F:F)+fr,sb=(1-fr)*(metal?B[i]*F:F)+fr;
 const returned=metal?.022:glass?.74:.13;
 const red=glass?R[i]*(.62+.38*dark):R[i]*returned*dark;
 const green=glass?G[i]*(.62+.38*dark):G[i]*returned*dark;
 const blue=glass?B[i]*(.62+.38*dark):B[i]*returned*dark;
 er[i]=red+environmentR*sr*(.3+.7*dark);
 eg[i]=green+environmentG*sg*(.3+.7*dark);
 eb[i]=blue+environmentB*sb*(.3+.7*dark);
 }
 info('normals + one reflected ray');
 if(preview)for(let [n,b] of Object.entries({occlusion:grey,depth}))await sharp(b,{raw:{width:W,height:H,channels:1}}).png().toFile(path.join(work,n+'.png'));
 const display=new Uint8Array(32768);
 for(let i=0;i<display.length;i++){
 const x=i/2048,v=(x*(2.51*x+.03))/(x*(2.43*x+.59)+.14);
 display[i]=round(255*pow(sat(v),1/2.2))
 }
 const frame=Buffer.alloc(3*size),angstart=10;
 for(let rotation=0;rotation<=(preview?0:L);rotation++){
 const k=rotation===L?L:(rotation+angstart)%L,center=k===L;
 const dx=center?0:cos(angle(k)),dy=center?0:sin(angle(k));
 const dz=center?1:.56,ll=1/sqrt(dx*dx+dy*dy+dz*dz);
 const lx=dx*ll,ly=dy*ll,lz=dz*ll;
 const den=1/sqrt(2+2*lz),hx=lx*den,hy=ly*den,hz=(lz+1)*den;
 const prev=shadow[(k+L-1)%L],field=shadow[k%L],next=shadow[(k+1)%L];
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){
 const i=y*W+x,j=m[i],N=rough[i],u=nx[i],v=ny[i],w=nz[i];
 const X=(x+.5)/S-450,Y=(y+.5)/S-274,glass=j===GLASS,metal=j===BRASS||j===INK;
 const visible=center?1:(.78*field[i]+.11*(prev[i]+next[i]))/255;
 const shade=visible*(1-.59*ao[i]);
 const distance=((X-dx*361)**2+(Y-dy*261)**2)/162000;
 const flux=(center?.47:1.91)*(.124+.97/(.67+distance)**1.37);
 const nl=sat(lx*u+ly*v+lz*w),nh=sat(hx*u+hy*v+hz*w);
 // GGX lobe widened for the angular extent of the key.
 const alpha=sqrt(N**4+(metal?.012:.03)),alpha2=alpha*alpha;
 const D=alpha2/(PI*(1+(alpha2-1)*nh*nh)**2);
 const smith=.5/max(.01,w*sqrt(nl*nl*(1-alpha2)+alpha2)+nl*sqrt(w*w*(1-alpha2)+alpha2));
 const F=(1-hz)**5,brdf=D*smith;
 const kd=metal?(j===INK?.79:.104):glass?0:1;
 const gain=flux*nl*shade;
 const color=kd*gain,high=brdf*gain*(metal?2.45:.84);
 let r=er[i]+R[i]*color,g=eg[i]+G[i]*color*.84,b=eb[i]+B[i]*color*.68;
 if(metal){
 r+=(R[i]+(1-R[i])*F)*high;
 g+=(G[i]+(1-G[i])*F)*high*.83;
 b+=(B[i]+(1-B[i])*F)*high*.62;
 const projection=(X*dx+Y*dy)*.00285;
 const side=sm(-.33,.84,projection);
 const litEdge=sm(195,210,sqrt(X*X+Y*Y))*sm(252,240,sqrt(X*X+Y*Y));
 const glint=(.025+.32*side+.26*side**5)*shade*litEdge*sm(.31,.9,w);
 const plate=Y>243&&Y<310&&abs(X)<131?.23+.1*sin(.024*X+.27):0;
 r+=R[i]*(glint+plate);g+=G[i]*(glint*.93+plate*.91);b+=B[i]*(glint*.74+plate*.76);
 }else if(!glass){
 const dielectric=(.05+.95*F)*high;
 r+=dielectric;g+=dielectric*.92;b+=dielectric*.74;
 }
 if(glass){
 // Two reflected rectangular panes mapped across the convex crystal, plus a
 // low amber reflection from the selected direction and its grazing glint.
 const qx=dx*X+dy*Y,qy=-dy*X+dx*Y,radial=(X*X+Y*Y)/31329;
 const q=qx+qy*qy*.00069;
 const pane=sm(125,149,q)*sm(179,170,q)*sm(123,97,abs(qy))*(.25+.75*sm(2,8,abs(qy+15)))*(.4+.6*sm(0,5,abs(q-158)));
 const reflection=pane*.11+.028*sm(85,170,q)*sm(165,43,abs(qy))+.24*sm(.94,1,radial)*sm(-17,163,q);
 const gleam=.14*sm(15,0,abs(q-154))*sm(83,0,abs(qy-36));
 r+=reflection*.66+gleam;g+=reflection*.79+gleam*.92;b+=reflection*.98+gleam*.77;
 }
 const lens=1.06-.18*((X/450)**2+(Y/326)**2);
 const p=i*3;
 frame[p]=display[min(32767,max(0,round(r*lens*2048)))];
 frame[p+1]=display[min(32767,max(0,round(g*lens*2048)))];
 frame[p+2]=display[min(32767,max(0,round(b*lens*2048)))];
 }
 const image=sharp(frame,{raw:{width:W,height:H,channels:3}});
 if(preview)await image.resize(900,600).png().toFile(path.join(out,'aged-'+wear+'.png'));
 else {
 await image.clone().resize(1350,900,{kernel:'lanczos3'}).webp({quality:88,effort:4,smartSubsample:true}).toFile(path.join(out,'key-'+wear+'-'+k+'.webp'));
 if(k===10)await image.clone().resize(900,600).png().toFile(path.join(work,'reduced-'+wear+'.png'));
 }
 info('rendered '+k)
 }
}
async function run(){
 for(const wear of (preview?[1]:[0,1])) await illuminate(wear);
}
run().catch(error=>{console.error(error);process.exitCode=1})
