'use strict';
const by=id=>document.getElementById(id);
let seed=1217;
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296),noise=()=>rand()+rand()+rand()-1.5;
const Tau=2*Math.PI;
let brass='';
for(let d=0;d<180;d++){
 const size=d%15===0?22:d%5===0?14:7;
 brass+=`<path transform="rotate(${d*2} 756 478)" d="M756 132v${size}" stroke-width="${d%5?1.4:3}" opacity=".72"/>`;
}
for(let r of [132,209,279,320,348])brass+=`<circle cx="756" cy="478" r="${r}" opacity="${r===320?.52:.22}" stroke-width="1.8"/>`;
for(let a of [-55,0,55])brass+=`<ellipse cx="756" cy="478" rx="119" ry="320" transform="rotate(${a} 756 478)" opacity=".21" stroke-width="1.4"/>`;
for(let d=0;d<12;d++)brass+=`<path d="M756 158V405" transform="rotate(${d*30} 756 478)" opacity=".16"/>`;
by('lathe').innerHTML=`<g fill="none" stroke="url(#horizon)">${brass}</g>`;
function star(x,y,r,maj=false){
 return `<g transform="translate(${x} ${y}) scale(${r})">
 <circle r="1" fill="url(#lumen)"/>
 ${maj?'<circle r=".35" stroke="#ffd889" stroke-width=".017" fill="none"/><circle r=".51" stroke="#ecc797" stroke-width=".008" fill="none"/>':''}
 <path d="m0 -.78 .035 .7 .28 -.24 -.236 .28 .72 .04 -.72 .04 .236 .28 -.28 -.24 -.035 .7 -.035 -.7 -.28 .24 .235 -.28 -.7 -.04 .7 -.04 -.235 -.28 .28 .24Z" fill="#fff5c3"/><circle r=".087" fill="#fff"/></g>`;
}
let stars='';
for(let i=0;i<91;i++){
 const a=Tau*rand(),r=310*Math.sqrt(rand());stars+=star(756+Math.cos(a)*r,478+Math.sin(a)*r,rand()**3*16+3)
}
for(const [x,y,r] of [[512,510,29],[601,371,60],[693,448,27],[766,486,105],[822,348,28],[982,404,58],[936,510,31],[872,654,74],[695,710,22],[573,634,42],[711,609,19],[673,260,32],[777,232,40]])stars+=star(x,y,r,r>58);
by('lamps').innerHTML=stars+[[743,320,43,'Paper Tide'],[674,427,37,'Lanternfall'],[768,583,68,'Halden Row'],[808,716,46,'Mire Atlas']].map(([x,y,r,s])=>`<text x="${x}" y="${y}" font-weight="${r>50?600:500}" font-size="${r}" paint-order="stroke" stroke="#080b13" stroke-width="8" fill="${r>50?'#ffdf95':'#f8eaca'}">${s}</text>`).join('');
// Wear follows the real paths of moving parts. Each mark has a dark cut and a bright lip.
const c=by('wear').getContext('2d');
const dot=(x,y,r,color)=>{c.fillStyle=color;c.beginPath();c.arc(x,y,r,0,Tau);c.fill()};
function abrasion(x,y,angle,length,b=1,wood=false){
 c.save();c.translate(x,y);c.rotate(angle);
 const k=noise()*length*.08;
 for(const i of [1,0]){
 c.fillStyle=i?(wood?'#ffbd7188':'#fff3b18a'):'#1c0d0bb0';
 c.beginPath();c.moveTo(0,b*i);c.quadraticCurveTo(length*.4,k+b*1.6+b*i,length,b*i);
 c.lineTo(length*.35,k*.5+b*i);c.fill()
 }c.restore()
}
function cloud(x,y,r,color){
 const g=c.createRadialGradient(x,y,0,x,y,r);g.addColorStop(0,color);g.addColorStop(1,color.slice(0,7)+'00');c.fillStyle=g;c.fillRect(x-r,y-r,2*r,2*r)
}
function tarnish(x,y,angle=0,f=.9,grit=true){
 c.save();c.translate(x,y);c.rotate(angle);c.scale(f,f*.62);
 cloud(0,0,59,'#2b100ad0');
 for(let i=0;i<190;i++){
  const u=noise()*48,v=noise()*30;
  dot(u,v,rand()**4*9+.28,grit&&rand()>.79?'#3e665770':'#34120448')
 }
 for(let i=0;i<45;i++)dot(noise()*44,noise()*26,rand()*2.2+.22,rand()<.76?'#140e06ed':'#cb965777');c.restore()
}
for(const [x,y] of [[385,256],[324,493],[407,735],[762,37],[1131,256],[1194,496],[1111,729],[617,946],[917,946]]){
 tarnish(x,y,rand(),.69);
 for(let i=0;i<12;i++){
  const a=rand()*Tau;abrasion(x+Math.cos(a)*14,y+Math.sin(a)*14,a+noise(),rand()*21,rand()*3);
 }
}
for(let i=0;i<65;i++){
 const a=rand()*Tau,r=rand()>.35?426+noise()*12:381+noise()*12;
 tarnish(756+r*Math.cos(a),478+r*Math.sin(a),a+Math.PI*.5,.14+rand()**2*.72);
}
for(let i=0;i<410;i++){
 const a=rand()<.4?Tau*rand():2.37+.31*noise(),r=rand()>.43?434+noise()*18:372+noise()*8;
 abrasion(756+r*Math.cos(a),478+r*Math.sin(a),a+1.57+noise()*.42,rand()**2*57+3,rand()**2*2+.48)
}
// Break the dark polish through to the warm core, especially at the bottom of the fluted rails.
for(const [x,y,a] of [[66,956,-.84],[172,797,-1.56],[250,421,-1.54],[1310,886,-1.48],[1499,723,-1.21],[220,993,.01],[1224,997,0],[568,998,.01]]){
 for(let i=0;i<6;i++)tarnish(x+noise()*16,y+noise()*47,a,.4,false);
 for(let i=0;i<66;i++){
 const X=x+noise()*24,Y=y+noise()*46;
 abrasion(X,Y,a+noise()*.27,rand()**2*83+6,rand()**2*5+.42,true)
 }
}
for(let i=0;i<200;i++){
 const x=600+rand()*322,y=rand()<.5?909:980;
 abrasion(x,y+noise()*8,noise()*.2,rand()*27,rand()*2.8)
}
for(const x of [639,883])tarnish(x,974,-.15,.62,false);
let wear=.88;
function light(x=.16,y=.14,w=wear){
 const ax=x-.5,ay=y-.5,a=Math.atan2(ay,ax),t=Math.hypot(ax,ay)*1.6;
 const x1=49.25+26.55*Math.cos(a),y1=46.68+39.85*Math.sin(a);
 by('glimmer').style.background=`radial-gradient(ellipse 20% 28% at ${x1}% ${y1}%,#ffd3838c,transparent 71%),radial-gradient(ellipse 9% 12% at ${98.5-x1}% ${93.36-y1}%,#ffb13b8a,transparent 95%),radial-gradient(ellipse 11% 22% at ${x*100}% ${y*100}%,#ffe4b76b,transparent)`;
 by('glimmer').style.opacity=t;
 by('shadow').style.background=`radial-gradient(ellipse at ${x*100}% ${y*100}%,transparent 34%,#391904a6 100%)`;
 by('glass').setAttribute('transform','rotate('+(a*180/Math.PI+132)+' 756 478)');
 wear=w;by('wear').style.opacity=w*.51;by('salt').style.opacity=w;
}
light();
window.addEventListener('message',e=>{const d=e.data;if(d?.type==='light')light(d.x,d.y,d.wear)});
by('machine').onpointermove=e=>{let b=e.currentTarget.getBoundingClientRect();light((e.clientX-b.left)/b.width,(e.clientY-b.top)/b.height)};

