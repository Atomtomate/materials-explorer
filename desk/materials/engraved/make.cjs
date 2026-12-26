// Rebuild with Node and sharp in this directory. The working drawing is 900 by 600 units.
// Pigment and relief are registered to the same paths. All outlines, alphabets and ornaments are original.
const sharp=require('../../../tools/browser.cjs').dependency('sharp'),fs=require('fs');
const out=__dirname+'/',scratch=out+'../../.work/engraved/';
const S=2.5,W=900*S,H=600*S,T=W*H, cx=450,cy=273;
const {sin,cos,sqrt,abs,min,max,round,floor,atan2,PI,exp}=Math,TAU=PI*2;
const mix=(a,b,t)=>a+(b-a)*t,cl=x=>max(0,min(1,x)),sat=x=>max(0,min(255,round(x)));
let seed=475235;
const rng=()=>{seed=(seed*16807)%2147483647;return seed/2147483647};
const noise=new Float32Array(65536);
for(let i=0;i<noise.length;i++)noise[i]=rng()-.5;
function n(x,y){
 let a=floor(x),b=floor(y);
 const u=x-a,v=y-b,dx=u*u*(3-2*u),dy=v*v*(3-2*v);
 const i=a&255,j=(a+1)&255,k=(b&255)<<8,l=((b+1)&255)<<8;
 return mix(mix(noise[k+i],noise[k+j],dx),mix(noise[l+i],noise[l+j],dx),dy);
}
function profile(q,points){
 for(let i=1;i<points.length;i++){
   let [r,b]=points[i],[p,a]=points[i-1];
   if(q<r)return mix(a,b,cl((q-p)/(r-p)))
 }
 return points.at(-1)[1];
}
const bezel=[[0,12],[182.5,12],[183,12],[184,18],[185,20],[186,19.5],[187,15.5],[188,16.3],[190,22.2],[192,23.2],[194,22.3],[195,19.2],[196,23.4],[197,24],[198,23.3],[199,19.8],[207.5,19.8],[208.4,22.2],[209.6,22.9],[210.6,22],[211.2,20.3],[224,20.3],[224.8,22.6],[225.6,22.7],[227,21.8],[227.9,17.4],[229,21.2],[230,21.6],[231,20.7],[232,18],[238,17.7],[239.3,18.3],[241,18.9],[242.6,18.5],[244,15],[245,12],[246,8],[247,4],[248,3],[249.5,7],[251,7.3],[252.5,5],[253,0]];
const edge=[[-28,1],[-26,1],[-25,3],[-24,4],[-23,3],[-22,1],[-19,1],[-18,6],[-16,9],[-14,10],[-12,9.7],[-8,4],[-7,3],[-5,4],[-4,6],[-3,6.1],[-2,5.6],[-1,-3],[0,-4],[2,-5],[6,-3],[12,-2],[24,-1]];
function boundary(y){
 const p=(y-267)/274;
 return 105+p*p*94+14*cos(p*6.28)-11*cos(p*3.2)+10*cos(p*10.4);
}
let colors=Buffer.alloc(T*3),heights=new Float32Array(T),spec=Buffer.alloc(T),sub=Buffer.alloc(T);
function ground(){
 for(let py=0,j=0;py<H;py++)for(let px=0;px<W;px++,j++){
   const x=(px+.5)/S,y=(py+.5)/S,X=x-cx,Y=y-cy,d=sqrt(X*X+Y*Y),u=min(x,900-x),edgeDist=u-boundary(y);
   const fuzz=rng()-.5;
   let r,g,b,h,m;
   if(d<183){
     const distortion=n(x*.04,y*.04)+n(x*.15,y*.15)*.3;
     const band=(y+0.56*x-483)/46+distortion*.82;
     const neb=(n(x*.02,y*.02)*.78+.54+.28*distortion+fuzz*.19)*exp(-band*band*.5);
     const z=cl(1-(d/193)**3)*(.42+n(x*.023,y*.03)*.22),wash=n(x*.08,y*.1)*.52+fuzz;
     const half=.68+.32*cl((184-d)/10),v=half*(.8+.28*cl((184-d)/23));
     r=(9+z*6+13*neb+wash*4)*v;g=(15+z*30+52*neb+wash*5)*v;b=(29+z*63+51*neb+wash*6)*v;
     h=12+8.9*(1-d*d/(183*183));m=3;
   }else if(d<253){
     let a=atan2(Y,X);
     const pat=n(x*.16,y*.14)+n(x*.47,y*.32)*.41+.38*n(x*.044,y*.052);
     const lines=n(d*3.7,2.1)*.115+sin(d*8)*.026;
     const tarnish=cl((pat-.25)*2.0);
     const ridge=(d>231&&d<238)?(.5+.5*cos(a*390+(d-231)*.56)):0;
     const gold=1+lines+pat*.24+fuzz*.19+sin(a*16)*.034;
     const dark=(d>198.8&&d<208.3)||(d>244.4&&d<248.5)||d<184.1;
     const shade=(d<186.7||d>248||abs(d-227.7)<1||abs(d-187)<.74||abs(d-195)<.7||abs(d-211)<.7)?.65:1;
     const k=gold*shade*(.84+.16*cl((d-183)*.14))*(1-ridge*.16);
     r=dark?28+pat*37+fuzz*9:203*k*(1-tarnish*.65);
     g=dark?34+pat*20+fuzz*15:142*k*(1-tarnish*.33);
     b=dark?31+pat*20+fuzz*13:68*k+tarnish*16;
     h=profile(d,bezel)+lines*.12+pat*.22+fuzz*.04+ridge*.77;
     m=dark?42:Math.max(108,210-tarnish*72);
   }else if(edgeDist<0){
     // Book-matched burl, with bends shared by all frequencies of the growth rings.
     const t=u*.018+n(u*.016,y*.009)*.64;
     const flow=y+n(t*.55,y*.011)*22+n(t*2.7,y*.025)*3.1;
     const broad=sin(flow*.042+t*1.6)+n(t,flow*.032);
     const flake=n(t*.8,flow*.11)+n(t*1.75,flow*.31)*.62;
     const w=flow+13*broad+flake*2.9;
     const grain=sin(w*.49+t*.86)*.29+sin(w*.87+t*.76)*.23+n(u*.19,w*.66)*.54;
     const fine=n(u*.17,w*1.9)+fuzz*.77;
     const shade=cl(.45+.22*broad+.34*flake+.33*grain+.25*fine);
     const bands=cl(.52+.3*n(t,y*.018)+.12*sin(w*.05))+.43;
     const k=(.38+shade*.98)*bands;
     r=106*k;g=47*k;b=26*k;
     h=profile(edgeDist,edge)+.14*grain+.09*fine;m=39+62*shade;
     if(edgeDist>-26.7&&edgeDist<-23.7||edgeDist>-6.7&&edgeDist<-1.5){
        r=178*k+23;g=118*k+12;b=56*k+12;m=185;
     }else if(edgeDist>-22&&edgeDist<-18||edgeDist>-9&&edgeDist<-7){r*=.42;g*=.39;b*=.38}
     sub[j]=1;
   }else{
     // Irregular cell edges model the depressed valleys between pebbles.
     const sx=x*.39+n(x*.05,y*.08),sy=y*.53+n(x*.08,y*.05)+x*.19;
     let d1=9,d2=9;
     for(let jj=floor(sy)-1;jj<=floor(sy)+1;jj++)for(let ii=floor(sx)-1;ii<=floor(sx)+1;ii++){
       const index=(ii+jj*2801)&65535;
       const dx=sx-ii-.5-noise[index]*.9,dy=sy-jj-.5-noise[(index+1407)&65535]*.9;
       const distance=dx*dx+dy*dy;
       if(distance<d1){d2=d1;d1=distance}else if(distance<d2)d2=distance;
     }
     const pebble=cl((sqrt(d2)-sqrt(d1))*2.45);
     const wear=n(x*.019,y*.02)*.36+n(x*.08,y*.09)*.15+n(x*.31,y*.32)*.07;
     const strength=(.61+.56*pebble+fuzz*.16+wear)*(.4+.6*cl(edgeDist*.06))*(.46+.54*cl((d-250)/12));
     r=16*strength+fuzz*5;g=79*strength;b=63*strength;
     h=profile(edgeDist,edge)+pebble*.32+.045*fuzz+.38*wear;m=20+60*pebble;
   }
   heights[j]=h;spec[j]=m;
   colors[j*3]=sat(r);colors[j*3+1]=sat(g);colors[j*3+2]=sat(b);
 }
}
const f=v=>round(v*100)/100;
const rep=(count,cb)=>Array.from({length:count},(_,i)=>cb(i)).join('');
const pt=(x,y)=>`${f(x)} ${f(y)}`;
const xy=(a,r)=>pt(sin(a)*r,-cos(a)*r);
const defs=[],paint=[],depth=[];
function both(s){paint.push(s);depth.push(s)}
function group(tr,cb,other=''){both(`<g transform="${tr}" ${other}>`);cb();both('</g>')}
function at(x,y,r,scale,cb){group(`translate(${x} ${y}) rotate(${r}) scale(${scale})`,cb)}
const mat=(d,m)=>`rgb(${sat(128+19*d)},${sat(m)},255)`;
function path(d,fill,h=0,metal=30,stroke=null,w=1){
 const p=`<path d="${d}" fill-rule="evenodd"`;
 paint.push(`${p} fill="${fill}"${stroke?` stroke="${stroke}" stroke-width="${w}"`:''}/>`);
 if(h!==null)depth.push(`${p} fill="${mat(h,metal)}"${stroke?` stroke="${mat(h-.12,metal*.63)}" stroke-width="${w}"`:''}/>`);
}
function line(d,c,w=1,h=null,m=50,o=''){
 const p=`<path fill="none" stroke-width="${w}" d="${d}" ${o}`;
 paint.push(`${p} stroke="${c}"/>`);
 if(h!==null)depth.push(`${p} stroke="${mat(h,m)}"/>`)
}
function dot(x,y,r,c,h=null,m=50){
 const p=`<circle cx="${f(x)}" cy="${f(y)}" r="${f(r)}"`;
 paint.push(`${p} fill="${c}"/>`);
 if(h!==null)depth.push(`${p} fill="${mat(h,m)}"/>`);
}
const circ=(x,y,r)=>`M${pt(x,y-r)}a${r} ${r} 0 1 1 0 ${r*2}a${r} ${r} 0 1 1 0 -${r*2}`;
function ring(x,y,r,c,w,h=null,m=20){line(circ(x,y,r),c,w,h,m)}
function ramp(name,list,radial=false,dir='x1=".2" y1="0" x2=".8" y2="1"'){
 const kind=radial?'radialGradient':'linearGradient';
 defs.push(`<${kind} id="${name}" ${dir}>${list.map((c,i)=>`<stop offset="${Array.isArray(c)?c[0]:i/(list.length-1)}" stop-color="${Array.isArray(c)?c[1]:c}"/>`).join('')}</${kind}>`);
 return `url(#${name})`
}
const holly=ramp('holly',['#673515','#cca45a','#b98549','#8b5426','#4c240f']);
const walnut=ramp('walnut',['#411912','#9a502a','#a46830','#73361b','#30180c']);
const olive=ramp('olive',['#392c16','#93874a','#a2843d','#816337','#3c2616']);
const rust=ramp('rust',['#472016','#c97746','#ad4a24','#954023','#492015']);
const foil=ramp('foil',['#c08c4b','#f4c278','#b17939','#75421f']);
const leafBright=ramp('leafSilver',['#f8da98','#fae6b9','#d6ae6e','#867041','#634322']);
const gilt=ramp('gilt',['#71431b','#d49745','#f4cd83','#edbc67','#a1642b','#613616']);
const oxid=ramp('oxid',['#9ab59b','#6c8c72','#517561','#335956','#1a2e33']);
const berry=ramp('berry',['#ffe1a3','#e98445','#8d2a15','#381609'],true,'cx=".35" cy=".24" r=".75"');
const blueStone=ramp('blueStone',['#fffce9','#74e6bf','#148470','#03423a','#071918'],true,'cx=".37" cy=".27" r=".7"');
const brass=ramp('brass',['#784018','#f2ca78','#c48b43','#ac7434','#e7b365','#5c2d10']);
const ink='#190b07',incision='#331706';
function stipple(x,y,r,a=0){
 at(x,y,a,r,()=>{
  dot(0,0,1.35,ink,-.14,25);dot(0,0,1,'#c38b40',.17,160);dot(-.2,-.25,.58,'#f8de90',.34,230);
 });
}
function leaf(x,y,a,size=1,pig=holly,broad=1,delicate=false){
 group(`translate(${x} ${y}) rotate(${a}) scale(${size*broad} ${size})`,()=>{
  const shape='M0 1Q-5-7-12-10Q-19-16-18-27L-14-23Q-16-32-14-42L-10-37Q-8-51 9-64C2-51 20-40 11-27L16-31Q17-17 8-11Z';
  path(shape,pig,.02,55,ink,1.25);
  path('M0 0Q-5-20-2-31Q1-43 9-64C2-51 20-40 11-27L16-31Q17-17 8-11Z',pig===holly?walnut:pig===rust?'#723018':pig===olive?'#4b3b20':'#653819',.16,40);
  line('M0 1Q-5-20-2-31Q1-43 9-64',ink,1.2,-.11,15);
  line('M-1 0Q-6-20-3-31Q0-43 8-63','#f8c677',.72,.18,60);
  if(!delicate){
   for(let j=0;j<10;j++){
     const side=j%2?1:-1,t=-10-j*3.54,k=j<4?-2.8:-4.3+(j-2)*.94;
     const l=(18-j*.91)*.75;
     line(`M${pt(k,t)}q${pt(side*l*.83,-4)} ${pt(side*l,-12+j*.44)}`,j%2?'#c7934f':'#593015',.84,-.03,32);
     line(`M${pt(k,t+2)}q${pt(side*l*.8,-4.5)} ${pt(side*l,-11+j*.43)}`,j%2?'#a56d38':'#4a2911',.36);
   }
  }
  line('M-13-15Q-18-17-17-25M-11-40Q-11-46 4-58','#f7be69',.6);
 });
}
function flower(x,y,r,angle,scale=1){
 at(x,y,angle,r/34,()=>{
  const count=9;
  for(let i=0;i<count;i++)at(0,0,360*i/count,i%3?1:.92,()=>{
    path('M0 3C-10-7-14-24-9-31Q-6-37 0-33Q3-39 9-31Q15-12 0 3Z',i%3?rust:holly,.04,66,ink,1.1);
    line('M-6-30Q-3-15 0-7M0-29V-6M6-29Q7-18 2-8','#53220f',1,-.12,35);
    line('M-9-29Q-9-19-5-13M2-32Q9-35 9-25','#e7ae6a',1.2);
  });
  for(let i=0;i<count;i++)at(0,0,360*(i+.48)/count,.58,()=>{
   path('M0 0Q-18-16-4-31L0-39 5-32Q18-18 0 0Z',holly,.15,56,ink,1.8);
   line('M0-32V-12M-6-23L0-9M6-23L0-9','#51260e',1.1,-.05,30);
  });
  dot(0,0,10,'#4e210b',.02,65);
  for(let i=0;i<count;i++)at(0,0,i*40,1,()=>stipple(0,-7.3,1.5));
  dot(0,0,5,berry,.42,110);dot(-1.1,-1.7,1.2,'#fbde93');
 });
}
function curl(x,y,a,size,pig=holly){
 at(x,y,a,size,()=>{
  path('M0 0C-31-17-20-55 8-63C32-70 55-60 55-36Q55-10 34-13Q19-16 25-32Q37-25 34-21Q46-20 47-38Q46-61 20-59Q-17-55-9-23Q-7-12 4-6L12 2Z',pig,.06,58,ink,1.2);
  line('M5-1C-25-20-17-56 12-61Q45-67 51-42Q54-17 35-17','#54290f',.9,-.08);
  line('M-8-10Q-30-49 10-63M48-55Q72-25 40-12','#e8a656',.7);
  path('M1-50Q18-62 29-51Q9-52 2-34Q-3-31-5-24Q-9-36 1-50Z',walnut,.04,45,ink,.91);
  line('M-3-31Q1-46 19-52M-11-28L-17-29M-12-33L-17-34M-10-39L-15-41','#301403',.8);
  dot(30,-29,2.1,berry,.16,39);
 });
}
function stem(d,w=5,c='#b17b42'){
 line(d,ink,w+1.6,-.08,24);line(d,c,w,.06,66);line(d,'#57301b',w*.32,-.02,22)
}
function veneer(){
 stem('M-14 315C52 281 29 196 70 154C155 59 83-12 52-31',6.5);
 stem('M33 251C14 224-8 177 47 104C68 61 48 30-15 55',4.6);
 stem('M28 257C51 252 83 234 68 189Q69 172 83 158');
 stem('M45 194C28 198 30 157 12 146Q-13 130-20 140',3.3);
 stem('M-16 239Q55 295 57 362C61 431 147 429 127 517Q113 564 42 566',6.4);
 stem('M35 297Q47 358 14 407C-1 435-9 500 73 528Q120 559 97 626',5.3);
 stem('M26 381C57 429 99 425 79 516Q77 556 31 599');
 stem('M106 415C74 482 197 505 143 589L103 622',4);
 stem('M124 499C210 472 226 565 148 565');
 // Larger incised tendrils give the border its alternating masses.
 curl(83,126,126,1.3,holly);curl(85,101,-23,-1.15,holly);
 curl(20,68,35,.95);curl(18,115,-53,.8,olive);
 curl(32,250,-68,.7);curl(49,318,33,.93,holly);
 curl(25,321,207,.87,holly);curl(46,393,138,.92,walnut);
 curl(106,424,130,1.03,holly);curl(73,440,187,1.06);
 curl(142,566,74,1.2,holly);curl(88,539,223,1.29,olive);
 curl(155,595,94,1.1);
 [[86,95,-34,1.2,holly],[71,82,-70,.91,olive],[79,118,-116,1.17,walnut],
 [103,69,34,1.06,olive],[134,52,15,1.09,rust],[125,41,72,.72,holly],[157,7,97,.52,olive],
 [23,87,165,.85,holly],[53,132,22,.86,olive],[11,163,-26,1,holly],[46,178,-48,.98,holly],[26,207,162,.81,walnut],
 [57,210,29,.97,rust],[73,265,-154,.74,olive],[39,314,162,.95,holly],[34,345,-47,.98,rust],[65,384,13,.83,holly],
 [47,410,-64,.96,olive],[89,432,-44,1.23,rust],[104,464,30,.76,holly],[79,479,-54,.91,olive],
 [113,508,-152,.97,holly],[102,532,152,1.1,walnut],[87,558,-81,1.39,rust],[80,552,-128,1,olive],[160,554,13,.94,olive],[180,530,43,.73,rust],[169,558,106,.98,holly],[197,572,112,.87,walnut],
 [16,505,-146,1.17,holly],[137,591,-165,.76,olive]].forEach(args=>leaf(...args));
 flower(111,66,30,-21);flower(43,183,25,11);flower(40,451,32,28);flower(128,526,27,-11);
 // Fine cut centre and berry pins, kept away from the leather edge.
 for(let i=0;i<80;i++){
   const y=rng()*600,x=rng()*(boundary(y)-38);
   if(rng()<.54){dot(x,y,1.1,'#542610');continue}
   dot(x,y,1.6,'#261207',-.1,28);dot(x,y,1,'#bb7946',0,72)
 }
}
function vines(){
 for(const side of [1,-1])group(`translate(${side===1?0:900} 0) scale(${side} 1)`,()=>{
   defs.push(`<clipPath id="w${side+1}"><path d="M-20-5${rep(124,i=>'L'+pt(boundary(i*5-5)-27,i*5-5))}L-20 620Z"/></clipPath>`);
   group('',veneer,`clip-path="url(#w${side+1})"`);
   const rim=t=>'M'+rep(124,i=>pt(boundary(i*5-5)+t,i*5-5)+' ');
   line(rim(-30),'#bb8144',1.6,-.07,89);line(rim(-33),'#3a160c',1.4);
   line(rim(-26),'#391b0b',.9,-.06);line(rim(-19.5),'#dca049',1.2,.35,151);
   line(rim(-9),'#321507',1.8,-.25);line(rim(-1),'#170c08',1.7,-.44);
   line(rim(7),'#081712',2.2,-.7,12);line(rim(9.7),'#af8237',1.3,-.25,145);
   line(rim(24),'#09211c',3,-.72);line(rim(24),'#b28b42',1.3,-.33,168);
   line(rim(28),'#102720',1.5,-.51,20);
   for(let y=-13,i=0;y<620;i++){
     let slope=(boundary(y+1)-boundary(y-1))/2;
     at(boundary(y)+16.9,y,-Math.atan(slope)*180/PI,1,()=>{
       const motif='M0-8Q3-3 0-1Q-3-3 0-8M0 8Q3 3 0 1Q-3 3 0 8M-5 0L-3-2-1 0-3 2ZM5 0L3-2 1 0 3 2Z';
       path(motif,i%3===0?'#cda75d':'#7b723d',-.23,128,'#112116',.51);
       dot(0,0,1.6,'#d7b567',-.23,138);
     });y+=15.5/sqrt(1+slope*slope);
   }
 });
}
function sun(x,y,r,num,c,c2,h=0,metal=40,rot=0,length=.66){
 at(x,y,rot,1,()=>{
   for(let j=0;j<num;j++){
     let a=j*TAU/num,s=j%2?r*length:r;
     path(`M0 0L${xy(a-PI/num,r*.25)}L${xy(a,s)}Z`,c,h,metal);
     path(`M0 0L${xy(a+PI/num,r*.25)}L${xy(a,s)}Z`,c2,h===null?null:h+.26,metal);
   }
 });
}
function leather(){
 defs.push(`<clipPath id="hide"><path d="M${rep(124,i=>pt(boundary(i*5-5)+30,i*5-5)+' ')}${rep(124,i=>pt(900-boundary(610-i*5)-30,610-i*5)+' ')}Z"/></clipPath>`);
 for(const side of [1,-1])group(`translate(${side===1?0:900} 0) scale(${side} 1)`,()=>{
  group('',()=>{
    // A graduated spray is blind-tooled with just the berries and key lines gilded.
    const stroke=(d,w=2,foiled=false)=>{
     line(d,'#071c18',w+1.4,-.54,16);
     line(d,foiled?'#ae894f':'#285044',w,-.22,foiled?137:28);
     if(w>2.6)line(d,'#082923',w*.45,-.58,18)
    };
    for(let k=0;k<2;k++){
     group(`translate(0 ${k?552:0}) scale(1 ${k?-1:1})`,()=>{
      stroke('M182 170C252 90 207 59 300-7',3.3,true);
      stroke('M232 104C222 61 264 25 297 28Q347 35 303 73Q273 96 260 65Q254 50 271 46Q291 42 288 54Q285 63 279 56',3.7);
      stroke('M242 88C253 128 217 169 185 157Q170 150 178 130Q187 113 201 127Q211 136 202 142',2.8);
      stroke('M190 199Q148 172 162 150',3);
      stroke('M310 66C359 28 322-20 305 9Q300 18 306 23',2.4,true);
      stroke('M336 30Q337-23 396 8Q415 28 384 26Q365 26 359 14',2.9);
      stroke('M248 47Q211 29 241-10M212 65Q181 68 202 32',2.6);
      const accent='M0 0Q-16-9-13-34Q-3-31 0-48Q12-33 10-19Q8-7 0 0Z';
      [[234,93,-75,.74],[237,96,-44,1],[224,118,-95,.86],[193,166,153,.87],[253,54,-58,.84],[277,35,-27,1],[207,76,-24,.66],[321,59,32,.59],[301,37,43,.9],[333,27,42,.9],[182,198,-37,.61]].forEach(([x,y,a,z],i)=>{
        at(x,y,a,z,()=>{
          path(accent,'#113829',-.26,30,'#061d16',2.6);
          stroke('M0 0Q-6-14 0-41',1.3,i%2===0);
          stroke('M-3-14L-11-25M-1-21L6-32',1.3);
        });
      });
      for(let j=0;j<20;j++){
        const a=j*TAU/20,r=16;
        dot(280+r*cos(a),55+r*sin(a),j%2?1.1:1.75,'#b49555',-.28,114);
      }
      sun(278,54,10,8,'#d7ad61','#805928',-.4,119);
      sun(195,136,9,8,'#b38b40','#73542c',-.4,111);
     });
    }
    group(`translate(157 ${cy})`,()=>{
     const d='M0-64Q18-38 17-28Q15-9 5-6Q-7-11-5-26Q-1-36 4-28Q8-17 1-19';
     for(let k=0;k<4;k++)group(`scale(${k%2?1:-1} ${k>=2?1:-1})`,()=>{
       stroke(d,2.1);
       stroke('M-4-8Q-15-26 0-55',1.4,true);
       stroke('M-3-1Q-19-9 -24 0Q-17 7-6 3',1.7)
     });
     sun(0,0,14,8,'#b29147','#716136',-.4,123)
    });
  },'clip-path="url(#hide)"')
 });
 // The foiled rules disappear behind the cabinet mounts.
 ring(cx,cy,262.8,'#081813',1.8,-.52,18);
 ring(cx,cy,263,'#ac8744',1.08,-.28,129);
 ring(cx,cy,266.4,'#08241d',2.2,-.44,20);
 for(let i=0;i<164;i++){
   const a=i/164*TAU,x=cx+258.5*sin(a),y=cy-258.5*cos(a);
   dot(x,y,i%4?1:1.6,i%4?'#8f7942':'#d7a151',-.32,126);
 }
}
function screw(x,y,a,s=1){
 at(x,y,a,s,()=>{
   dot(0,0,10,'#1c130a',-.7,80);ring(0,0,9,'#895726',1.5,-.35,180);
   for(let i=0;i<7;i++)dot(0,0,8-i,`rgb(${150+i*9},${112+i*7},${67+i*8})`,sqrt(64-(8-i)**2)*.34,206);
   line('M-6.8-.1H6.8','#211507',2.2,.71,62);
   line('M-6.5 1.1H6.4','#805226',.6,1.56,112);
   line('M-6.7-1.2H6.4','#f4c778',.58,1.6,211);
 });
}
function mount(){
 // The fans between the board and the rim are pierced castings. Three ledges, three reflections.
 let outline='M-29 5Q-39-5-31-14L-22-20Q-11-26-12-43L-6-40Q-10-47 0-61Q10-47 6-40L12-43Q11-26 22-20L31-14Q39-5 29 5Q0 3-29 5Z';
 const cut='M-23 0Q-37-15-15-18Q-28-14-23 0ZM23 0Q37-15 15-18Q28-14 23 0Z';
 path(outline+cut,'#120b06',.3,42,'#080504',3.4);
 path(outline+cut,brass,2.5,174,'#64350f',1.5);
 line(outline,'#e1af60',1,3.8,209);
 for(const side of [1,-1])group(`scale(${side} 1)`,()=>{
   path('M17 7C15-14 28-14 23-26Q10-21 7-12Q10-23 5-34Q-3-28 1-10Z',gilt,4.2,186,incision,1);
   line('M18 5Q17-17 33-15Q42-13 37-3Q34 2 29-3Q27-8 32-8',ink,4.1,1.3,68);
   line('M18 5Q17-17 33-15Q42-13 37-3Q34 2 29-3Q27-8 32-8','#c68e42',2.2,3.8,182);
   line('M13-8Q13-13 18-19M10-9L5-23','#43200e',.86,3.1,48);
   for(let i=0;i<6;i++)dot(20-i*2.35,-24-i*1.89,1.6,'#ebc878',4.2,184)
 });
 dot(0,-41,6,'#633716',3.3,124);dot(0,-41,4.3,blueStone,4.4,135);dot(-1.3,-42.2,1.3,'#f8ffda',4.6,224);
 screw(0,-7,19,.98);
}
function dial(){
 // Pierced screws at the diagonals. The edge reeding is modelled in the turned profile.
 at(cx,cy,0,1,()=>{
  for(let j=0;j<4;j++)at(0,0,j*90+45,1,()=>at(0,-254,0,1,mount));
  for(let k=0;k<48;k++){
    at(0,0,7.5*k,1,()=>{
     const vine='M-14-218Q-7-231 0-218Q7-205 14-218M-14-218Q-7-205 0-218Q7-231 14-218';
     line(vine,incision,1.18,-.34,84);
     line('M-14-216.7Q-7-229.7 0-216.7Q7-203.7 14-216.7','#edbf6c',.42,.09,220);
     dot(-7,-218,1.92,'#78400e',-.43,66);
     dot(7,-218,1.6,'#55300f',-.44,58);
     for(const a of [-1,1])path(`M-2 ${-218-a*3}l2 ${a*2} 2 ${-a*2} -2 ${-a*1.6}Z`,'#45230b',-.31,54);
    })
  }
  for(let i=0;i<240;i++){
    const a=TAU*i/240,inner=199.85,outer=i%5?203.2:i%10?205.5:207.4;
    line(`M${xy(a,inner)}L${xy(a,outer)}`,i%5?'#bc9054':'#eec776',i%5?.73:1.38,.22,184);
    if(!(i%10))dot(sin(a)*210,-cos(a)*210,1.72,'#e5bf74',.41,204);
  }
  for(let i=0;i<144;i++){
    const a=TAU*i/144;
    const r=195.4;
    dot(sin(a)*r,-cos(a)*r,1.18,i%3?'#ba8445':'#e3b15a',.84,181);
  }
  for(let i=0;i<12;i++){
   at(0,0,i*30,1,()=>at(0,-217.6,0,i%3?.83:1.09,()=>{
     dot(0,0,11.3,'#44200a',.26,62);dot(0,0,10,brass,1.18,190);
     ring(0,0,8.5,incision,1,.57);
     if(i%3) screw(0,0,47*i,.73);
     else{
      dot(0,0,8.3,'#174439',1,141);
      sun(0,0,8.2,8,'#f3d288','#9b5729',1.7,194);
      dot(0,0,2.8,berry,2.7,174)
     }
   }))
  }
  for(let i=0;i<3300;i++){
   const a=rng()*TAU,r=183.2+rng()*60.3;
   const lx=sin(a)*r,ly=-cos(a)*r;
   if(i%8===0)line(`M${pt(lx,ly)}Q${xy(a+.022,r+.2)} ${xy(a+.037,r+.07)}`,rng()>.45?'#885424':'#fbda87',.19+rng()*.16);
   else dot(lx,ly,rng()*.32,i%3?'#774110':'#f3c872');
  }
 });
}
const moon=ramp('moon',['#fdde9c','#ffebb6','#a78050','#644334']);
const featherLight=ramp('featherLight',['#fdedb8','#d0b978','#b6ad78','#79937e','#536652']);
const featherShade=ramp('featherShade',['#4a6f6b','#336061','#1e454c','#1d2534']);
const pen='#131e25';
function feather(x,y,X,Y,w,sweep,tone=0){
 const l=Math.hypot(X-x,Y-y),a=Math.atan2(Y-y,X-x)*180/PI;
 at(x,y,a,1,()=>{
   const center=t=>sweep*t*(1-t)*4;
   const side=(t,k)=>center(t)+k*(.55+.45*sin(t*PI))*w*(1-t**1.8);
   const coords=(t,k)=>pt(t*l,side(t,k));
   const shape='M'+rep(13,i=>coords(i/12,-1)+' ')+rep(13,i=>coords(1-i/12,1)+' ')+'Z';
   path(shape,[foil,featherShade,holly,featherLight][tone],1.28,157,pen,1.3);
   path('M'+rep(13,i=>coords(i/12,-.16)+' ')+rep(13,i=>coords(1-i/12,1)+' ')+'Z',tone===1?'#182932':tone===0?walnut:tone===3?'#897847':oxid,1.51,167);
   for(let i=1;i<l/2.5;i++){
     let t=i*2.5/l;
     if(t>.94)break;
     const dt=min(.98-t,w*.77/l);
     line('M'+coords(t,-.12)+'Q'+coords(t+dt*.75,-.53)+' '+coords(t+dt,-.91),tone===1?'#6a9c92':'#664524',.59);
     line('M'+coords(t,-.13)+'L'+coords(t+dt,.73),tone===1?'#677c70':'#f1cb80',.46);
   }
   line('M'+rep(13,i=>coords(i/12,-.23)+' '),tone===1?'#ecc06a':'#ffe6a3',.93,1.77,166);
   line('M'+rep(13,i=>coords(i/12,-.92)+' '),tone===1?'#77a397':'#ffeaa6',.72,1.9,192)
 })
}
function skyBird(){
 at(432,243,-23,1,()=>{
  const wings='M16-12C19-57 13-88-52-126Q-40-99-47-81Q-50-47-35-32Q-21-19-20-4L13 5Q-4 35 44 65C78 75 102 73 125 71Q102 27 21-4L-42-5L-120-13Q-63-4-62 6Q-75 21-119 37L-33 13Z';
  path(wings,pen,.78,83,pen,4.7);
  path('M25 5C13-56 2-101-51-125Q-19-78-53-50L-42-14L-28 4Z',featherShade,1.2,158,'#f4cb70',1.8);
  // Forked tail.
  [[-26,1,-138,-19,5.3,-4,0],[-24,4,-117,-8,6.8,-1,1],[-29,6,-99,3,7,-2,3],[-34,10,-97,22,6,2,2],[-29,9,-116,34,6.8,2,1],[-28,8,-133,41,5.9,6.5,0]].forEach(args=>feather(...args));
  // Swept primaries on the near wing, then a staggered layer of gold coverts.
  const primary=[[-53,-128],[-55,-115],[-60,-102],[-66,-89],[-70,-75],[-71,-61],[-68,-48],[-63,-35],[-53,-23],[-44,-17],[-31,-11]];
  primary.forEach(([x,y],j)=>feather(9-j*.92,-32+j*2.45,x,y,9.3-j*.17,11-j*1.41,[0,3,1,3,1,0,1,0,1,2,1][j]));
  const coverts=[[-13,-89],[-19,-81],[-25,-71],[-30,-63],[-36,-52],[-39,-42],[-41,-33],[-36,-23],[-28,-16]];
  coverts.forEach(([x,y],j)=>feather(16-j*1.6,-21+j*1.5,x,y,6.9-j*.21,4.6-j*.68,[0,2,1][j%3]));
  for(let j=0;j<7;j++)feather(21-j*3.1,-13+j*1.25,4-j*4.2,-55+j*6,5.1,3-j*.9,j%2?1:3);
  // Foreshortened far wing, glazed in green enamel.
  path('M12-3Q98 10 124 72Q54 66 20 53L3 5Z',featherShade,1.1,120,'#ffe9a8',1.4);
  const far=[[132,73],[119,77],[106,80],[94,82],[81,83],[68,80],[56,77],[43,72],[32,65],[21,56],[13,47]];
  far.forEach(([x,y],j)=>feather(31-j*2.75,14,x,y,7.7+j*.14,-15+j*1.5,[0,1,3,1,3,1,2,1,0,3,1][j]));
  for(let j=0;j<10;j++)feather(33-j*3.5,8,90-j*7.9,41+j*1.3,6.25,-7+j*.8,(j%4===0)?0:j%2?1:3);
  for(let j=0;j<7;j++)feather(31-j*3.8,5,60-j*7.4,28+j*1.15,5.4,-5.7+j*1.2,j%2?1:0);
  // Back, head, bill and breast.
  path('M-51 8Q-28-3-10-12Q7-27 28-23Q42-39 59-30L65-21 83-15 64-11Q54-6 44 9Q14 29-19 17Z',featherLight,2.4,154,pen,2.4);
  path('M-50 9Q-19 5-6-4Q10-13 30-10L45-28Q30-19 17-27Q-14-14-50 9Z',featherShade,2.82,171,pen,1.34);
  path('M-21 15Q35 13 43-4Q19 5-4 1Z',foil,2.97,161,pen,1.1);
  path('M24-21Q41-40 56-32Q60-31 65-19Q58-12 44-12Q31-12 24-21Z',featherShade,2.9,168,pen,1.11);
  path('M32-27Q51-40 60-27Q45-32 40-20L29-21Z',foil,3.21,196);
  path('M33-13Q43-8 61-16Q53-5 41 2L22-5Z',rust,3.46,142,pen,1.3);
  path('M61-21L85-16 60-12Q66-19 61-21Z',leafBright,3.3,197,pen,1.1);
  line('M61-16H82',pen,1,3.04);
  line('M37-22Q47-30 58-26M26-24Q37-20 45-23M28-17Q35-14 40-15','#eec979',1.21,3.57,176);
  dot(51,-22,4,'#edc879',3.65,186);dot(51,-22,2.48,ink,3.78,62);dot(52,-23,.93,'#fff3bb');
  line('M-41 13Q-18 25 8 21Q34 19 44 8','#ffe7a4',1.2,2.92,196);
  for(let j=0;j<12;j++){
    const x=-19+j*4.1,y=5-j*.4;
    line(`M${pt(x,y)}q6 4 14 -1`,j%2?'#20352f':'#85572e',.78,2.36,95);
    line(`M${pt(x,y-1.6)}q6 4 14 -1`,'#f7dfa3',.54)
   }
  line('M-36 8Q-15 3-10-1M-15-6Q-1-11 0-19M13-17Q20-17 23-19','#ffdb8d',1.41,3,181);
  line('M-35-9Q-17-19-2-29M-37-15Q-22-21-19-26','#c08d46',.8);
 });
}
function star(x,y,r,active=false){
 const glow=ramp('star'+Math.abs(round(x*10+y))+Math.abs(round(y)),[[0,'#fffae5'],[.11,'#ffd57c'],[.43,'#d08c43'],[1,'#716030']],true,'cx=".5" cy=".5" r=".5"');
 if(active){
  defs.push('<radialGradient id="halo"><stop stop-color="#fff5a8" stop-opacity=".85"/><stop offset=".18" stop-color="#ffd879" stop-opacity=".6"/><stop offset=".57" stop-color="#ffab46" stop-opacity=".16"/><stop offset="1" stop-color="#ffa041" stop-opacity="0"/></radialGradient>');
  dot(x,y,r*2.6,'url(#halo)');
  for(let j=0;j<56;j++){
    const a=TAU*j/56,sz=r*(j%7?1.26+rng()*.52:1.9);
    line(`M${pt(x+cos(a)*r*.44,y+sin(a)*r*.44)}L${pt(x+cos(a)*sz,y+sin(a)*sz)}`,'#d7a455',j%7?.46:1.11);
  }
  ring(x,y,r*1.01,'#f8cb6d',.94);ring(x,y,r*.84,'#fff5b4',.52);
 }
 sun(x,y,r,8,'#fff4c2','#f0b955',null,10,0,.53);
 dot(x,y,r*.24,glow);dot(x,y,r*.15,'#fffde4');
}
function sky(){
 defs.push(`<clipPath id="window"><circle cx="${cx}" cy="${cy}" r="182.8"/></clipPath>`);
 group('',()=>{
  // Fine astrolabe grid, offset from the line of sight.
  paint.push('<g opacity=".34">');
  for(let i=0;i<9;i++){
   ring(470,271,29+i*24,'#81b0bd',i%3?.53:.81);
   ring(304,142,38+i*36,'#6d9aab',.68);
  }
  for(let i=0;i<24;i++){
   const a=i/24*TAU;
   line(`M470 271l${xy(a,231)}`,'#77adbc',.6)
  }
  paint.push('</g>');
  ring(cx,cy,176.8,'#b39050',.75);
  ring(cx,cy,173.6,'#89a2ab',.36);
  for(let i=0;i<1400;i++){
   const x=268+366*rng(),y=90+366*rng();
   if(Math.hypot(x-cx,y-cy)>180||y>339&&y<386&&abs(x-cx)<124)continue;
   dot(x,y,.18+Math.pow(rng(),4)*.79,['#e7d89c','#9ab0cb','#92b4bd','#7994a5'][i%4]);
  }
  for(let j=0;j<110;j++){
    const x=295+320*rng(),y=483-.56*x+(rng()-.5)*53;
    dot(x,y,rng()*.75,'#adcecd')
  }
  const con=[[314,205],[355,162],[398,141],[446,153],[481,123],[542,163],[579,219],[550,252],[598,291],[562,312],[492,298],[416,314],[387,286],[325,249],[314,205]];
  line('M'+con.map(p=>p.join(' ')).join(' '),'#d0b689',.95);
  line('M355 162L426 205 481 123M579 219L501 195 542 163 446 153M306 301L325 249 388 229 416 314M327 390L367 335 387 286M562 312L581 372','#83a49b',.72);
  for(const [x,y,r] of [...con.map(([x,y])=>[x,y,4.15+4.4*rng()]),[307,301,6],[436,119,4],[424,207,5],[442,420,4],[391,411,6],[505,400,5],[341,330,4],[584,261,8],[596,187,4]])if(x!==542)star(x,y,r);
  skyBird();
  star(542,163,25,true);
 },'clip-path="url(#window)"');
}
// A small family of hand-cut characters. The glass uses a swashed old-style H and R.
// The register below uses drawing-compass capitals with the first and last letters extended.
const letters={
 H:[32,'M0 0H14V1Q9 1 9 5V15H23V5Q23 1 18 1V0H32V1Q28 1 28 5V28Q28 31 32 31V32H18V31Q23 31 23 27V17H9V27Q9 31 14 31V32H0V31Q4 31 4 27V5Q4 1 0 1Z'],
 a:[19,'M2 16C1 12 9 9 12 10Q16 10 16 15V27Q16 31 19 29L19 30Q15 35 12 30Q8 33 5 33Q1 33 1 28Q1 24 12 20V16C12 10 6 11 6 15Q6 19 3 19Q2 19 2 16ZM12 21.5Q5 24 5 27Q5 32 12 28Z'],
 l:[11,'M0 0L7-2V28Q7 31 11 31V32H0V31Q3 31 3 28V4Q3 1 0 1Z'],
 d:[24,'M14 0L21-2V26Q21 30 24 29V30L17 33V30Q14 33 10 33Q1 33 1 23Q1 11 12 10L17 11V5Q17 1 14 1ZM17 14Q13 10 9 12Q5 14 5 21Q5 30 11 30Q14 31 17 28Z'],
 e:[19,'M18 18H5Q5 27 11 28Q15 29 18 25L19 26Q15 34 8 33Q0 31 1 22Q1 11 11 10Q18 10 18 18ZM5 16.5H13Q13 11 10 11Q6 11 5 16.5Z'],
 n:[24,'M0 12L7 10V14Q12 10 15 10Q20 10 20 17V28Q20 31 24 31V32H13V31Q16 31 16 28V17Q16 10 7 15.5V28Q7 31 10 31V32H0V31Q3 31 3 28V16Q3 13 0 13Z'],
 R:[31,'M0 0H15Q26 0 26 8Q26 15 18 17C24 29 28 34 37 34V35Q24 38 18 27L13 18H9V27Q9 31 14 31V32H0V31Q4 31 4 27V6Q4 1 0 1ZM9 2V16Q21 17 21 9Q21 0 9 2Z'],
 o:[21,'M0 22Q0 11 11 10Q21 10 21 21Q21 32 10 33Q0 33 0 22ZM4.5 20Q5 32 11 31.5Q17 31 16.5 22Q16 11 10 11.5Q4 12 4.5 20Z'],
 w:[31,'M0 11H10V12Q6 12 8 16L13 27 16 18 14 14Q13 12 11 12V11H21V12Q17 12 19 16L23 27 27 15Q28 12 24 12V11H31V12Q30 12 29 15L22 33H21L17 21 12 33H11L3 15Q2 12 0 12Z'],
 M:[37,'M0 0H10L20 23 29 0H38V1Q34 1 34 5L35 28Q35 31 39 31V32H26V31Q30 31 30 28L29 5 18 33H17L6 5 5 27Q5 31 10 31V32H0V31Q3 31 3 27L4 5Q4 1 0 1Z'],
 U:[31,'M0 0H14V1Q9 1 9 5V21Q9 31 17 31Q25 31 25 21V5Q25 1 20 1V0H31V1Q27 1 27 5V21Q27 33 16 33Q4 33 4 21V5Q4 1 0 1Z'],
 S:[22,'M19 0L20 10H19C16-1 5 0 5 6C5 12 21 13 21 24C21 32 13 35 6 32Q3 30 2 33H1V22H2C5 34 17 34 17 26C17 20 1 17 1 8Q2-2 14 0Q18 2 19 0Z'],
 I:[14,'M0 0H14V1Q9 1 9 5V28Q9 31 14 31V32H0V31Q5 31 5 28V5Q5 1 0 1Z'],
 C:[30,'M28 0L29 11H28Q25 1 17 1Q6 1 6 16Q6 31 18 31Q25 31 29 22L30 23Q26 33 16 33Q0 33 0 16Q1-1 17-1Q21-1 25 1Q28 2 28 0Z'],
 ' ':[10,null]
};
function word(s,x,y,size,track,metal=false){
 const len=[...s].reduce((w,c)=>letters[c][0]+w+track,-track);
 let pos=-len/2;
 at(x,y,0,size,()=>{
  for(const ch of s){
   const [w,g]=letters[ch];
   if(g)at(pos,0,0,1,()=>{
    if(metal){
     at(0,.92,0,1,()=>path(g,'#f4cb73',2.92,123,'#efc378',.61));
     path(g,'#36190d',2.11,21,'#361609',.57)
    }else{
     path(g,'#0b1524',0,8,'#0c1826',3.3);
     path(g,'#ffe7a9',.04,18,'#f9d79c',.41)
    }
   });
   pos+=w+track;
  }
 });
}
function legends(){
 // A discreet engraved flourish beneath the lettering, repeated on the cartouche below.
 word('Halden Row',450,345,1.08,1.6);
 for(const side of [1,-1])group(`translate(450 402) scale(${side} 1)`,()=>{
   line('M9 0C37-14 57 16 78-5Q85-15 75-14Q66-13 72-9','#e3b969',1.22);
   line('M9 0Q24-12 44-5Q66 3 74-6','#b18a4a',.67);
   path('M17 3Q36-3 45 4Q33 1 21 6Z','#eccb84',null);
   dot(9,0,1.66,'#eed892');dot(72,-9,1.57,'#ffdea3');
 });
 sun(450,402,8,8,'#ffdf95','#b07c34',null,20);
 // Full shell. The plate sits across the lower mounting lug and throws a separate shadow.
 at(450,545,0,1,()=>{
   const p='M0-38Q20-30 47-31L113-31Q118-17 132-16L148 0L132 16Q118 17 113 31H47Q23 30 0 38Q-23 30-47 31H-113Q-118 17-132 16L-148 0L-132-16Q-118-17-113-31H-47Q-20-30 0-38Z';
   for(const side of [1,-1])group(`scale(${side} 1)`,()=>{
     const wing='M107-9Q130-31 165-23Q193-14 173 1Q199 8 195-28Q233 14 171 13Q154 13 142 6Q172 13 166 48Q147 24 115 26Z';
     path(wing,brass,.8,131,ink,3);
     line(wing,'#e1ac59',.98,2.1,151);
     line('M118 2Q161-31 174-10Q179-1 170-2Q164-3 168-8M139 12Q150 15 164 39M164 4Q225 14 204-16',ink,2.8,.61,60);
     line('M119 1Q162-33 175-12M154 22Q157 24 163 34M172 3Q222 13 203-17','#e9bf6a',1.1,2.4,195)
   });
   path(p,ink,1.4,48,ink,8);
   path(p,brass,2.8,178,'#cf9853',3);
   line(p,'#54320f',1.9,1.49);
   group('scale(.965 .85)',()=>line(p,'#53250c',2.5,2.25,92));
   group('scale(.95 .81)',()=>line(p,'#ffdf8a',1.6,3.98,219));
   for(const side of [1,-1])group(`scale(${side} 1)`,()=>{
     screw(124,0,side*33,.84);
     for(const z of [1,-1])group(`scale(1 ${z})`,()=>{
       line('M113-1Q101-19 85-11Q78-6 89-5Q94-6 91-8M101-6Q95-18 83-18M110-6Q109-18 98-21',incision,1.44,2.13,61);
       path('M109-1Q93-3 92-1Q88 2 78 0Q95-6 96-3Z',incision,1.61,56);
       dot(90,-8,1.43,'#45230b',2.08,81);
     });
     line('M7-26H68M7 26H68','#613808',.93,2.27,99);
   });
   word('MUSIC',0,-14,.85,5.5,true);
   sun(0,25.9,4.7,8,incision,'#8e622b',1.9,79);sun(0,-25.9,4.7,8,incision,'#8e622b',1.9,79);
 });
}
function scuff(){
 let cuts='';
 const chip=(x,y,n,l,angle,scatter,width)=>{
   for(let i=0;i<n;i++){
     const a=angle+(rng()-.5)*scatter*.48,k=rng(),sz=.35*l+l*rng();
     const xx=x+k*sin(a)*width+(rng()-.5)*width,yy=y-k*cos(a)*width+(rng()-.5)*width;
     const c=rng()*.92+.19;
     const d=`M${pt(xx,yy)}q${pt(cos(a)*sz*.6+(rng()-.5)*3,sin(a)*sz*.55+(rng()-.5)*2)} ${pt(cos(a)*sz,sin(a)*sz)}`;
     cuts+=`<path d="${d}" transform="translate(0 1.15)" stroke="#ff0000" stroke-width="${f(c)}"/><path d="${d}" stroke="#00ff00" stroke-width="${f(c*.88)}"/>`;
   }
 };
 // Directional groups of scratches on the finger holds, the locking screws and the lower-right apron.
 [[179,379,11,32,.89,.55,12],[166,384,4,43,.49,.18,4],[262,465,13,28,.76,.14,9],[714,398,21,26,-.98,1.3,18],[753,389,12,53,-1.4,.48,6],[757,312,6,9,-.94,.37,20],[793,418,7,28,-1.1,.37,10],[594,539,20,12,-.91,2,18],[675,504,13,42,-.49,.62,20],[673,497,7,26,-.53,.1,3],[328,550,9,16,-.6,.77,14],[62,371,5,46,.57,.46,7],[64,378,4,18,.53,.27,14],[157,175,8,19,-1,.3,4],[827,128,8,36,-.31,.2,9],[311,74,7,26,.17,.72,8],[627,124,11,24,.47,.21,10]].forEach(args=>chip(...args));
 for(let j=0;j<310;j++){
   const a=rng()*TAU,r=181+rng()*69;
   chip(cx+cos(a)*r,cy+sin(a)*r,1,1.1+Math.pow(rng(),4)*9,a+1.25,4,0)
 }
 return `<g fill="none">${cuts}</g>`
}
async function bake(){
 ground();vines();leather();dial();sky();legends();
 const svg=art=>`<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 900 600" stroke-linecap="round" stroke-linejoin="round"><defs>${defs.join('')}</defs>${art}</svg>`;
 const raster=async text=>sharp(Buffer.from(svg(text))).ensureAlpha().raw().toBuffer();
 const [pigment,emboss,abrasion]=await Promise.all([raster(paint.join('')),raster(depth.join('')),raster(scuff())]);
 const normals=Buffer.alloc(T*3),weather=Buffer.alloc(T*3);
 // Register paint and graver cuts to the cabinet surface.
 for(let i=0;i<T;i++){
   const ag=pigment[4*i+3]/255,bg=emboss[4*i+3]/255;
   if(ag>0){
     const x=(i%W)/S,y=floor(i/W)/S,noise=(rng()-.5)*15;
     const variegated=sub[i]?1+n(x*.031,y*.56)*.15+n(x*.17,y*.73)*.19:1+n(x*.19,y*2.7)*.09;
     for(let c=0;c<3;c++)colors[i*3+c]=sat(mix(colors[i*3+c],pigment[4*i+c]*variegated+noise,ag));
   }
   if(bg>0){
      heights[i]+=(emboss[4*i]-128)*bg/19;
      spec[i]=sat(mix(spec[i],emboss[4*i+1],bg))
   }
    // Let the chasing sit on pitted stock. The alloy extends through the mount and nameplate.
    if(spec[i]>110){
      const x=(i%W)/S,y=floor(i/W)/S,r=sqrt((x-cx)*(x-cx)+(y-cy)*(y-cy));
      if(r>182){
        const k=cl((spec[i]-110)/54),scar=n(x*.163+y*.04,y*.21)-n(x*.511,y*.393)*.69;
        const bruise=n(x*.052,y*.056)+n(x*.18,y*.23)*.46, forged=cl((scar-.255)*4.7);
        const scratch=n(x*.03,y*.97+x*.06);
        const shade=1+k*(.14*scratch+.20*bruise-.41*forged);
        heights[i]+=k*(.09*scratch+.12*bruise-.37*forged);
        spec[i]=sat(spec[i]-k*(62*forged+bruise*39));
        for(let c=0;c<3;c++)colors[i*3+c]=sat(colors[i*3+c]*shade);
      }
    }
 }
 const wearSpots=[
  [735,377,29,52,1.05],[707,411,39,34,1.05],[678,498,23,58,.92],[587,548,38,18,.97],
  [187,382,32,31,.91],[317,542,34,28,.8],[148,178,23,61,.64],[827,135,69,25,.32],
  [60,384,52,29,.54],[346,48,37,48,.48],[252,450,44,31,.6],[665,181,54,30,.42],
  [444,585,109,18,.63],[844,448,43,86,.31]
 ];
 for(let py=0,j=0;py<H;py++)for(let px=0;px<W;px++,j++){
   const x=(px+.5)/S,y=(py+.5)/S,dx=x-cx,dy=y-cy,d=sqrt(dx*dx+dy*dy);
   // Compress the slopes of deep incisions. The ground remains much flatter than the tooling.
   const sx=px>1&&px<W-2?((heights[j-1]-heights[j+1])*.34+(heights[j-2]-heights[j+2])*.08)*S:0;
   const sy=py>1&&py<H-2?((heights[j-W]-heights[j+W])*.34+(heights[j-W*2]-heights[j+W*2])*.08)*S:0;
   const inv=1/sqrt(1+sx*sx+sy*sy);
   normals[j*3]=sat(128+sx*126*inv);normals[j*3+1]=sat(128+sy*126*inv);normals[j*3+2]=sat(spec[j]);
   const fuzz=rng()-.5,pox=n(x*.12,y*.12)+n(x*.32,y*.33)*.54+n(x*.59,y*.41)*.37+n(x*.057,y*.06)*.83+fuzz*.5;
   let touch=0;
   for(const [xx,yy,rx,ry,p] of wearSpots){
     const a=(x-xx)/rx,b=(y-yy)/ry;
     if(abs(a)<2&&abs(b)<2)touch+=p*exp(-a*a-b*b)
   }
   const face=cl((35-abs(dy-272))*.74)*cl((144-abs(dx)-abs(dy-272)*1.1)*.84);
   const k=abs(min(x,900-x)-boundary(y)),groove=cl(1-abs(d-248)/7)*(1-face),cast=cl(1-abs(d-210)/7)+cl(1-abs(d-227.7)/5);
   const casing=cl(1-k/22);
   const dark=cl((n(x*.033,y*.035)+.6+pox*.42)*.68);
   const lightcut=abrasion[4*j]/255,shadowcut=abrasion[4*j+1]/255;
   const copper=cl((spec[j]-95)/90),oxide=cl((dark+pox*.53-.25)*1.6);
   const rubbing=cl((touch*1.35+casing*.25+groove*.2)*(.54+pox*.84));
   const etched=(d>181&&d<254&&face<.5);
   const shiny=rubbing*(etched?.91:.77);
   const green=(groove+cast*.98+casing*.37+(etched?.43:0)+touch*.24)*oxide;
   const dirt=(groove+cast*.2+casing*.53+(etched?.42:0)+touch*.44)*cl((.6-dark+pox*.63)*1.4);
   weather[j*3]=sat((shiny+lightcut*1.3)*255);
   weather[j*3+1]=sat((dirt+shadowcut*1.05)*255);
   weather[j*3+2]=sat(255*green);
 }
 const compress=(buf,quality,dim)=>sharp(buf,{raw:{width:W,height:H,channels:3}}).resize(dim).webp({quality,effort:5,smartSubsample:true}).toBuffer();
 const buffers=await Promise.all([compress(colors,94,W),compress(normals,91,W),compress(weather,91,1800)]);
 console.log('WebP plates',buffers.map(b=>b.byteLength));
 fs.writeFileSync(out+'plates.js','const prints='+JSON.stringify(buffers.map(b=>'data:image/webp;base64,'+b.toString('base64')))+';');
 if(!fs.existsSync(scratch))return;
 await sharp(buffers[0]).resize(900).png().toFile(scratch+'unlit.png');
 await sharp(buffers[1]).resize(900).png().toFile(scratch+'relief.png');
 await sharp(buffers[2]).resize(900).png().toFile(scratch+'wear.png');
}
bake().catch(e=>{console.error(e);process.exit(1)});
