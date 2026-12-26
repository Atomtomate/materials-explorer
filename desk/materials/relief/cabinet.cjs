'use strict'
const sharp=require('../../../tools/browser.cjs').dependency('sharp'),path=require('path'),graver=require('./graver.cjs');
const PI=Math.PI,TAU=2*PI,{sin,cos,sqrt,abs,min,max,floor,pow}=Math;
const sat=x=>max(0,min(1,x)),lstep=(a,b,t)=>sat((t-a)/(b-a)),smooth=(a,b,x)=>{x=lstep(a,b,x);return x*x*(3-2*x)};
const seed=int=>()=>((int=int*48271%2147483647)/2147483647),random=seed(3911);
const N=1024,noiseGrid=Float32Array.from({length:N*N},()=>random()*2-1);
function noise(X,Y){
 const x=floor(X),y=floor(Y),u=X-x,v=Y-y,s=u*u*(3-2*u),t=v*v*(3-2*v);
 const a=x&1023,b=(x+1)&1023,c=(y&1023)<<10,d=((y+1)&1023)<<10;
 return (noiseGrid[a+c]*(1-s)+noiseGrid[b+c]*s)*(1-t)+(noiseGrid[a+d]*(1-s)+noiseGrid[b+d]*s)*t
}
function arc(d,w){return sqrt(max(0,1-(d/w)**2))}
function bevel(d,b){return d<=0?0:d>=b?1:sqrt(1-(1-d/b)**2)}
const base=path.join(__dirname,'../../art/joinery.webp');
async function blocks(){
 const size=1254;
 const box=async(top,blur)=>{const image=sharp(base).extract({left:0,top,width:size,height:302}).removeAlpha();return (blur?image.blur(blur):image).raw().toBuffer()};
 const [wood,avgWood,leather,avgLeather]=await Promise.all([box(4),box(4,44),box(319),box(319,45)]);
 return{wood,avgWood,leather,avgLeather}
}
function piece(t,pts){
 let x=pts[0],y=pts[1];
 for(let i=2;i<pts.length;i+=2){
 if(t<=pts[i])return y+(pts[i+1]-y)*(t-x)/(pts[i]-x);
 x=pts[i];y=pts[i+1];
 }return y
}
const rim=[177,10,178,14,179,17,180,17.4,181,17.4,182,14,183,17.7,184.6,20.6,186,21.5,187,21.3,188,19,188.7,18.3,189.5,18.3,190,19,205.7,21.3,206.3,24,207.5,24.8,209,24.5,210,23.2,211,25.9,213,28.2,215,29,216.8,28.2,218,25.7,219.5,24.6,221,24.5,226,24.9,230,25.7,231.7,25.9,232.3,23.2,233,22,234.1,24.1,235,24.7,236,23.2,236.75,22.3,237.5,24,243,21.5,244,20.7,245,20.4,246,18.6,247,14,248,11,249,10,250,8];
const mould=[-2,0,0,1,1,2.4,2,4,3.8,4,4.3,3,6,6.6,7.8,7.1,9,5.6,11,6.3,15.2,10.8,16,11,17,8.5,18,11,21,11.3,24,10.8,25,11.1,26,13,28,14.4,30,15,32,14.2,34,11.7,35,10.5,37,10,40,9.5,62,10.5];
const mirror=(s,n)=>{const t=abs(s)%(2*n);return floor(t<n?t:2*n-t)};
const GLASS=1,BRASS=2,LEATHER=3,WOOD=4,INK=5,GEM=6;
module.exports=async function build(S,wear){
 const W=900*S,H=600*S,size=W*H,buf=()=>new Float32Array(size);
 const z=buf(),R=buf(),G=buf(),B=buf(),rough=buf(),m=new Uint8Array(size);
 const [{atlas,applied,etch,damage,distance},{wood,avgWood,leather,avgLeather}]=await Promise.all([graver(W,H),blocks()]);
 const sky=buf();
 let rnd=seed(22);
 function light(a,b,p,wide,amp){
 const band=(wide*3+1)*S;
 for(let j=floor(b*S-band);j<b*S+band;j++)for(let i=floor(a*S-band);i<a*S+band;i++){
 const ds=((i+.5)/S-a)**2+((j+.5)/S-b)**2;
 sky[j*W+i]+=p*Math.exp(-ds/(wide*wide))+amp*Math.exp(-ds/.3)
 }}
 for(let j=0;j<1750;j++){const a=rnd()*TAU,d=sqrt(rnd())*176,k=rnd()**8;light(450+d*cos(a),274+d*sin(a),.02+.18*k,.35+1.4*k,.03+1.1*k)}
 function glow(dx,dy,span,intensity){light(450+dx,274+dy,intensity*.2,span,0);light(450+dx,274+dy,intensity,span*.28,0)}
 glow(55,-69,23,1.05);glow(-100,-61,13,.44);glow(17,94,14,.32);glow(-125,-38,11,.33);
 const screws=[];
 const bolt=(x,y,r,d,a=0)=>screws.push({x,y,r,d,a:cos((screws.length*12.98+a)*4.7),b:sin((screws.length*12.98+a)*4.7)});
 for(let i=0;i<12;i++){const t=TAU*(i+.5)/12;bolt(450+225*sin(t),274-225*cos(t),7.8,25.3)}
 for(let y of [100,458])for(let x of [132,768])bolt(x,y,7.2,5.8);
 for(let y of [28,571])for(let x of [39,861])bolt(x,y,9.7,11.7);
 bolt(348,549,8.2,20);bolt(552,549,8.2,20);
 const AX=900,AY=600,hardware=new Uint8Array(AX*AY);
 screws.forEach((s,i)=>{for(let v=floor(s.y-15);v<s.y+15;v++)for(let u=floor(s.x-15);u<s.x+15;u++)hardware[u+v*AX]=i+1});
 for(let j=0;j<H;j++)for(let i=0;i<W;i++){
 const x=(i+.5)/S,y=(j+.5)/S,I=j*W+i,X=x-450,Y=y-274,r=sqrt(X*X+Y*Y),angle=Math.atan2(Y,X);
 const ag=(angle+PI)/TAU;
 let a=0,b=0,c=0,h=0,type=0,roughness=.4,age=1;
 const cut=etch[I]/255,scratch=damage[I]/255*wear;
 const n=noise(x*.28,y*.28),v=noise(.72*x,.72*y),u=noise(2.6*x,2.6*y),t=noise(x*.09,y*.09),g=noise(x*.033,y*.033);
 if(r<177){
 type=GLASS;h=9.6+20*(1-(r/177)**2);
 const stars=sky[I],neb=noise(.017*x,.026*y)+.55*noise(.05*x,.058*y)+.21*noise(.14*x,.14*y)+.13*n+.07*v,skyLight=pow(sat(.43+neb*.23+cos(.029*(x-y))*.2),3.7),rimGlow=(r/177)**5;
 const txt=atlas[I]/255,line=txt*(txt>.85?1.55:txt<.34?.37:.89);
 const dim=(1-.56*smooth(38,10,abs(Y-32)))*(.92-.7*rimGlow);
 a=(.0011+skyLight*.027+stars*.72+rimGlow*.007)*dim+line*1.25;
 b=(.009+skyLight*.14+stars*1.12+rimGlow*.056)*dim+line*.87;
 c=(.021+skyLight*.26+stars*1.4+rimGlow*.075)*dim+line*.4;
 const outerDust=wear*smooth(126,177,r)*(max(n+.28*g+.3*u-.26,0)**3*.086+scratch*.087);
 a+=outerDust;b+=outerDust;c+=outerDust;
 roughness=.11;
 }else if(r<250){
 type=BRASS;h=piece(r,rim);
 if(r>236.7&&r<243.6){
 const knurl=pow(abs(sin(ag*400*PI+(r-238)*.53)),.62),top=min(1,(r-236.7)*1.5,(243.6-r)*1.5);
 h+=top*(knurl-1)*1.54;age*=.58+.42*knurl
 }
 if(r>189&&r<206){
 type=INK;a=.038+.71*cut;b=.024+.47*cut;c=.011+.17*cut;roughness=.29;
 h-=cut*.53
 }else if(r>218&&r<232.4){h-=cut*.73;age*=1-.92*cut}
 if((r>181&&r<182.5)||(r>188.35&&r<189.2)||(r>209&&r<211)||(r>232&&r<233.8)){age*=.42;h-=.25}
 const streaks=noise(r*3.1,ag*55)*.34+noise(r*1.7,ag*19)*.36+.14*sin(r*6.3);
 h+=streaks*.09;age*=1+streaks*.15
 }else{
 const dx=min(x-82,818-x),dy=min(y-53,505-y),inner=min(dx,dy,(dx+dy-19)*.707);
 if(inner>=0){
 type=LEATHER;
 const idx=3*(mirror(floor(x*1.43+32),1253)+1254*mirror(y*1.31+66,301));
 const deep=leather[idx+1],base=avgLeather[idx+1],gain=(deep-base)/72;
 const tone=pow(max(.12,(.35+deep)/(24+base)),1.18)*1.38;
 a=.012*tone;b=.093*tone;c=.093*tone;
 roughness=.54-.08*gain;
 h=-2.2*(1-bevel(inner,9))+.63*gain+.09*n+.055*v+.035*u+.11*t;
 const worn=sat(.8*g+.43*t+.41*n+.21*u+.14*v+.19*gain+.77*scratch+.55*(1-smooth(5,57,inner))-.43);
 const scuff=wear*worn**1.5;
 a=a*(1-scuff)+.36*scuff;b=b*(1-scuff)+.184*scuff;c=c*(1-scuff)+.066*scuff;
 roughness+=scuff*.29;h-=scuff*.65;
 h-=arc(inner-9,1.7)*.89;
 if(abs(inner-15)<1.9||abs(inner-22)<1.3||abs(inner-26)<.56){
 const thick=abs(inner-15)<1.9?1-sat(abs(inner-15)/1.9):abs(inner-22)<1.3?1-sat(abs(inner-22)/1.3):.6;
 h-=.78*thick;
 if(thick>.45&&n+g*.33>-.77){type=BRASS;age=.27+.08*u}
 }
 const along=dx<dy?y:x;
 if(abs(inner-8.5)<2.2){
 const stitch=arc(inner-8.5,1.09)*arc(along%8-4,3.1);
 if(stitch>.17){const fibre=sin((inner*2+along*5)*3);h+=1.38*stitch+fibre*.07;type=WOOD;a=.35+fibre*.048;b=.205;c=.087;roughness=.66}
 }
 if(applied[I]>18){
 const w=distance[I]/S;
 type=BRASS;age=.63+.12*t;h=1.65+3.26*bevel(w-.24,3.6)+.25*sin(w*1.75)+n*.06;
 }
 }else{
 const along=dx<dy?y:x,across=dx<dy?x:y;
 const span=-inner;
 const idx=3*(mirror(1.38*along+(dx<dy?X>0?116:340:0),1253)+1254*mirror(across*2.35+74,301));
 const red=wood[idx],green=wood[idx+1],blue=wood[idx+2],gain=(red+14)/(avgWood[idx]+14),k=.3+gain*.6;
 a=.118*k*pow((red+11)/(avgWood[idx]+11),.92);b=.038*k*pow((green+17)/(avgWood[idx+1]+17),.82);c=.014*k*pow((blue+22)/(avgWood[idx+2]+22),.78);
 const brush=noise(.05*along,across*1.8);
 h=piece(span,mould)+.106*gain+.046*brush+.027*n+.02*v;
 const gap=abs(dx-dy);
 h-=1.4*arc(gap,1.55);
 a*=.23+.77*smooth(.28,1.3,gap);b*=.23+.77*smooth(.28,1.3,gap);c*=.23+.77*smooth(.28,1.3,gap);
 roughness=.33+.04*n+.037*t+.04*brush;
 const handling=.27*smooth(430,568,y)+.4*(1-smooth(0,28,span))+.25*arc(span-34,6)+.28*arc(span-16,3);
 const worn=wear*sat(.79*g+.49*t+.31*n+.16*u+.15*brush+1.15*scratch-.66+handling);
 a+=.29*worn;b+=.17*worn;c+=.074*worn;h-=worn*.65;
 roughness+=worn*.32;
 if(abs(span-4.1)<1.1||abs(span-19)<1.01||abs(span-21.7)<.52||abs(span-36)<1.66){
 type=BRASS;age=.71;h+=abs(span-36)<2?1.85*arc(span-36,1.63):.7
 }
 }
 }
 const ax=abs(X),ay=abs(y-549),rect=min(131-ax,32-ay,(147-ax-ay)*.707);
 if(rect>0){
 type=BRASS;
 h=10.6+8*bevel(rect,4)+arc(rect-5,1.7)*1.7-arc(rect-9,1.24)*.94;
 h+=.24*noise(.01*x,.81*y)+.038*noise(.05*x,1.54*y);
 age=rect<9?.77:.95;
 if(cut>0){h-=1.58*cut;age*=1-.86*cut;if(cut>.82){type=INK;a=.015;b=.008;c=.004;roughness=.51}}
 }else if(rect>-5){
 h=max(h,10.2+2.7*bevel(rect+5,3));a=.046;b=.021;c=.012;type=WOOD
 }
 const screw=hardware[floor(x)+floor(y)*900];
 if(screw){
 const s=screws[screw-1],px=x-s.x,py=y-s.y,rad=sqrt(px*px+py*py),d=rad/s.r;
 if(d<1.38){
 type=BRASS;age=.5;
 h=s.d+arc(d-1.09,.24)*1.13;
 if(d<1.06){h-=1.2;age=.23}
 if(d<.89){
 const slot=abs(px*s.a+py*s.b),groove=abs(px*s.b-py*s.a);
 const bevel=1-smooth(.61,1.38,slot);
 h=s.d+.45+3.33*sqrt(max(0,1-(d/.89)**2))-2.63*bevel;
 age=.81*(1-.96*bevel)+.07*g;
 if(d<.81&&d>.76)h-=.18
 }
 }}
 if(type===BRASS){
 const cracks=sat((.77-age)*1.5+.55*arc(r-220,3.8)+.56*arc(r-231,3.6)+.35*arc(r-181,5)+.6*arc(r-246,2));
 const oxidation=.63*t+.6*g+.42*n+.2*u+.3*v+.7*cracks;
 const patina=wear*smooth(.28,1.09,oxidation),pits=wear*pow(sat(.16-.89*v-.37*n),5);
 const verdigris=wear*smooth(.75,1.31,oxidation);
 const shine=age*(1-.63*patina-.32*pits+(.24+.78*wear)*(.08*u+.087*v+.114*n+.13*t)+.18*scratch);
 h+=(.026*n+.019*v+.023*u)*(.4+.9*wear)-.28*pits-.36*scratch-.21*verdigris;
 roughness=.175+.035*v+.05*g+.029*t+.31*patina+.14*scratch+.045*wear;
 a=(.87-.46*patina)*shine;b=(.47+.115*patina)*shine;c=(.164+.27*patina)*shine;
 if(verdigris>.03){
 const oxide=.85*verdigris;
 a=a*(1-oxide)+.02*oxide;b=b*(1-oxide)+.195*oxide;c=c*(1-oxide)+.139*oxide;
 }
 }
 if(type===WOOD||type===LEATHER)h-=scratch*.39;
 if(r<250)h+=r>197?7:7*smooth(177,197,r);
 z[I]=h;R[I]=max(.0001,a);G[I]=max(.0001,b);B[I]=max(.0001,c);rough[I]=min(.81,max(.119,roughness));m[I]=type;
 }
 return{W,H,S,size,z,R,G,B,m,rough}
}
