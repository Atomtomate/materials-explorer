/* Relief templates. Every line on the fitments below cuts into the geometry.
   The star chart is printed behind the glass. Coordinates in cabinet units. */
const sharp=require('../../../tools/browser.cjs').dependency('sharp');
const count=(n,fn)=>Array.from({length:n},(_,i)=>fn(i)).join('');
const point=(x,y,r,a)=>[x+r*Math.cos(a),y+r*Math.sin(a)].map(t=>t.toFixed(2)).join(' ');
const star=(x,y,r,t=.23)=>'<path d="M'+Array.from({length:16},(_,i)=>point(x,y,r*(i%2?t:i%4?.54:1),i*Math.PI/8)).join('L')+'Z"/>';
const at=(x,y,a,s)=>'<g transform="translate('+x+' '+y+') rotate('+a+')">'+s+'</g>';
const spins=(n,fn)=>count(n,i=>at(450,274,i*360/n,fn(i)));
const line=(x,y,X,Y,w=1,o=1)=>'<path d="M'+x+' '+y+'L'+X+' '+Y+'" fill="none" stroke="white" stroke-width="'+w+'" opacity="'+o+'"/>';
const circle=(x,y,r,w=1,o=1)=>'<circle cx="'+x+'" cy="'+y+'" r="'+r+'" fill="none" stroke="white" stroke-width="'+w+'" opacity="'+o+'"/>';
function chart(){
 const points=[[-125,-38],[-100,-61],[-72,-41],[-31,-79],[10,-103],[55,-69],[98,-83],[128,-35],[96,-19],[57,-41],[19,-22],[-43,-38],[-93,88],[-40,111],[17,94],[65,75],[101,100]];
 const route=[0,1,2,3,4,5,6,7,8,9,5,10,11,2],second=[12,13,14,15,16];
 const connect=a=>a.slice(1).map((j,i)=>line(...points[a[i]],...points[j],1.2,.78)).join('');
 return '<g transform="translate(450 274)">'+circle(0,0,162,.7,.52)+circle(0,0,165,.55,.44)+circle(0,0,151,.4,.32)
 +'<g transform="rotate(-23)" stroke="white" fill="none" stroke-width=".58" opacity=".23">'+count(3,i=>'<ellipse rx="'+[65,111,142][i]+'" ry="163"/>')+count(5,i=>'<ellipse cy="'+(i-2)*61+'" rx="'+[108,151,162,151,108][i]+'" ry="'+[25,14,3,14,25][i]+'"/>')+'</g>'
 +count(180,i=>at(0,0,i*2,line(0,-162,0,i%5?-159:-154,i%5?.7:1.05,i%5?.46:.76)))
 +connect(route)+connect(second)
 +points.map(([x,y],i)=>star(x,y,i===5?18:i===0||i===14?10:6+(i*3%4))+'<circle cx="'+x+'" cy="'+y+'" r="'+(i===5?4.8:1.8)+'"/>').join('')
 +circle(55,-69,14,.7,.9)+circle(55,-69,16,.55,.4)+circle(-40,111,9,.7,.68)
 +'<text x="0" y="46" font-family="Georgia" font-size="32" fill="#ffffff" text-anchor="middle" letter-spacing=".35">Halden Row</text>'
 +line(-59,63,-7,63,.7,.68)+line(7,63,59,63,.7,.68)+star(0,63,4)
 +'</g>'
}
function fitting(){
 // Flame-shaped openwork fittings, hand traced as one corner of the insert.
 const side=`<g transform="translate(118 86)">
 <path d="M0 26V9L9 0H44C35 4 25 6 25 14Q24 24 11 25L0 44Z"/>
 <path d="M9 10C44 2 80 4 101 22C128 46 99 72 78 54C66 43 85 29 94 40C88 36 78 46 87 49C103 57 112 39 98 27C79 10 36 13 9 10Z"/>
 <path d="M45 6Q69 0 94 6L129 1C117 4 112 17 102 17Q87 7 45 6Z"/>
 <path d="M102 4Q122 4 132 10C156 22 161 -4 183 3C167 5 163 16 153 18C127 22 124 8 102 4Z"/>
 <path d="M15 22C32 45 46 23 37 19C29 16 26 23 30 26C18 27 23 12 35 14C59 15 43 58 15 22Z"/>
 <path d="M33 59C61 37 87 87 112 62Q105 76 85 71C61 65 56 48 33 59Z"/>
 <path d="M20 6Q9 45 14 67Q20 88 34 85C45 82 44 66 34 69Q27 71 33 77C24 79 21 66 34 63C50 59 59 87 38 92Q14 99 9 72Q5 21 20 6Z"/>
 <path d="M29 36C51 58 65 33 56 30C53 29 47 30 51 35C39 35 43 20 57 21C81 24 59 76 29 36Z"/>
 <path d="M7 67C2 91 23 120 19 135Q12 156 5 162C14 137 6 127 4 121Q2 97 7 67Z"/>
 <path d="M6 128C27 122 67 106 88 115C57 119 27 134 6 151Q20 131 6 128Z"/>
 <path d="M62 112C93 121 103 83 77 84C64 84 61 98 75 98C61 109 46 87 67 79C111 67 108 126 62 112Z"/>
 <path d="M152 21Q118 37 102 86Q103 63 113 47Q122 30 152 21Z"/>
 <path d="M153 14Q120 28 120 53Q144 22 166 15Z"/>
 <path d="M20 135C30 148 53 130 45 122Q36 112 33 125C23 120 34 102 47 111C75 129 30 167 20 135Z"/>
 <path d="M13 163C37 138 50 146 55 139Q31 161 14 169Z"/>
 ${star(30,52,10,.39)+star(72,34,8,.35)+star(122,24,7,.35)+star(52,105,6,.37)+star(26,104,10,.36)}
 </g>`;
 return side+'<g transform="translate(900 0) scale(-1 1)">'+side+'</g><g transform="translate(0 558) scale(1 -1)">'+side+'</g><g transform="translate(900 558) scale(-1 -1)">'+side+'</g>'
}
function cuts(){
 const name='<text x="450" y="562" font-size="39" font-family="Georgia" text-anchor="middle" letter-spacing="2.1" font-weight="bold">Music</text>';
 return name+line(367,548,378,548,1.3)+line(522,548,533,548,1.3)+star(369,548,6)+star(531,548,6)
 +spins(240,i=>line(0,-205,0,-205+(i%5===0?10:i%2?4:6),i%5===0?1.6:.85))
 +spins(12,i=>i%3===0?'<path d="M0-204L5-195L0-190L-5-195Z"/>':'<circle cy="-193.5" r="1.7"/>')
 +spins(12,i=>at(0,-225,0,star(0,0,7,.39)+line(-21,0,-10,0,.8)+line(10,0,21,0,.8)))
 +spins(12,i=>at(0,-225,0,count(5,j=>'<circle cx="'+(23+j*2.9)+'" r=".65"/><circle cx="'+(-23-j*2.9)+'" r=".65"/>')))
}
function scratches(){
 let seed=395,rand=()=>((seed=seed*48271%2147483647)/2147483647);
 const scuffs=[[49,178,34,34],[82,456,24,52],[249,568,92,26],[578,553,64,18],[744,79,75,27],[856,391,21,80],[435,46,99,19],[235,176,32,63],[602,437,45,43],[147,283,50,59],[720,247,57,79]];
 const gullies=scuffs.map(([x,y,a,b])=>count(27,i=>{
 const u=x+a*(rand()*2-1),v=y+b*(rand()*2-1),f=rand()*Math.PI,w=.13+rand()**3*.9,L=2+rand()**3*37;
 return at(u,v,f*180/Math.PI,'<path d="M0 0L'+(L*.92)+' '+w+'L'+L+' 0L'+(L*.25)+' '+(-w)+'Z" opacity="'+(.53+rand()*.45)+'"/>'+count(4,j=>line(rand()*8-5,-3+j*1.7,L+rand()*7,1+j*.31,.22,.71)))
 })).join('');
 return gullies+count(1800,i=>{
 const x=rand()*900,y=rand()*600,a=rand()*Math.PI,l=rand()**3*48+.8;
 return line(x,y,x+Math.sin(a)*l,y+Math.cos(a)*l,.18+rand()**3*.49,.3+rand()*.63)
 })
}
function distanceField(mask,W,H){
 const d=new Float32Array(W*H);
 for(let i=0;i<d.length;i++)d[i]=mask[i]>12?5000:0;
 for(let pass=0;pass<2;pass++){
 const t=pass?-1:1;
 for(let y=1;y<H-1;y++)for(let x=1;x<W-1;x++){
 const i=pass?(H-y-1)*W+(W-x-1):y*W+x;
 if(d[i])d[i]=Math.min(d[i],d[i-t]+1,d[i-t*W]+1,d[i-t*(W+1)]+1.414,d[i-t*(W-1)]+1.414)
 }}
 return d
}
module.exports=async function(W,H){
 const render=x=>sharp(Buffer.from('<svg width="'+W+'" height="'+H+'" viewBox="0 0 900 600" xmlns="http://www.w3.org/2000/svg"><rect width="900" height="600" fill="black"/><g fill="white">'+x+'</g></svg>')).removeAlpha().greyscale().raw().toBuffer();
 const [atlas,applied,etch,damage]=await Promise.all([chart(),fitting(),cuts(),scratches()].map(render));
 return{atlas,applied,etch,damage,distance:distanceField(applied,W,H)}
}
