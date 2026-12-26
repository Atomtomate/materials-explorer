'use strict';
// A single registration film. Outside the crystal, R is a cutter mask,
// G is deposited leaf, B is the hairline scratch field. The central disk
// holds the self-luminous, printed star chart below the glass.
function makeFilm(size){
  const c=document.createElement('canvas'),s=size/900;c.width=size;c.height=size*2/3;
  const g=c.getContext('2d',{alpha:false});
  let seed=18031;
  const R=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
  g.scale(s,s);g.lineCap='round';g.lineJoin='round';
  const circle=(x,y,r,fill)=>{g.fillStyle=fill;g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fill()};
  const line=(d,col,width)=>{g.lineWidth=width;g.strokeStyle=col;g.stroke(new Path2D(d))};
  const paint=(d,col)=>{g.fillStyle=col;g.fill(new Path2D(d))};
  const golden='#00fc00',cut='#f50000';
  function flourish(x,y,sx,sy){
    g.save();g.translate(x,y);g.scale(sx,sy);
    const stem='M0 94 Q12 76 9 44 C5 12 26 9 45 14 S83 22 107 3';
    line(stem,golden,2);
    line('M-3 83 Q6 66 4 38 C2 10 23 1 43 7 Q81 19 96 4',golden,.85);
    line('M0 92Q4 84 3 80Q-4 86 0 92 M104 6Q106 2 114 0Q111 6 104 6',golden,1.3);
    const tendril='M10 58C15 31 44 31 41 52C38 68 13 61 24 48C29 42 36 51 30 54';
    line(tendril,golden,1.9);line('M16 23C34 8 44 32 30 33C21 33 23 20 29 26',golden,1.4);
    line('M45 14C71 25 61 51 47 37C40 30 52 21 54 31',golden,1.8);
    line('M15 66Q20 78 35 71Q57 54 52 40 M65 18Q71 30 92 18',golden,1.1);
    line('M8 67Q29 90 50 67C72 40 77 19 60 17',golden,.9);
    for(const [a,b,t,z] of [[15,67,-.23,.7],[11,45,-.58,.53],[40,58,.17,.6],[65,29,.26,.77],[70,32,.78,.68],[88,17,-.4,.6],[38,16,.91,.44],[21,78,-.75,.41],[2,31,2,.48],[4,47,2,.44]]){
      g.save();g.translate(a,b);g.rotate(t);g.scale(z,z);
      paint('M0 0C11 -17 22 -5 33 -8Q19 11 0 0',golden);
      line('M2 -1Q13 -5 23 -4',cut,1.3);
      g.restore();
    }
    for(const [a,b] of [[30,54],[54,31],[29,26],[80,29],[30,68],[7,10]])circle(a,b,1.5,golden);
    g.restore();
  }
  for(const ix of [-1,1])for(const iy of [-1,1]){
    flourish(450+ix*265,300+iy*202,-ix*1.16,-iy*1.17);
    g.save();g.translate(450+ix*275,300+iy*207);
    for(let i=0;i<8;i++){g.rotate(Math.PI/4);paint('M0 4 Q5 8 0 15 Q-5 8 0 4',golden)}
    circle(0,0,3.8,golden);g.restore();
  }
  // Opposed scrolls pressed into the nameplate reveal the blackened underlayer.
  for(const sign of [-1,1]){
    g.save();g.translate(450+sign*62,513);g.scale(sign,1);
    line('M0 0C10 -17 32 -10 26 0C22 7 11 4 17 -2M0 0C12 8 29 9 35 -5',cut,1.15);
    paint('M2 3Q9 5 17 10Q6 10 2 3 M9 -9Q15 -15 25 -11Q15 -10 9 -9',cut);
    g.restore();
  }
  g.fillStyle=cut;g.font='600 34px "Besley",Georgia';g.textAlign='center';g.textBaseline='middle';
  g.fillText('Music',450,515.2);
  // Fine marks in the bronzework. No orientation is repeated exactly.
  g.globalCompositeOperation='lighter';
  for(let i=0;i<2300;i++){
    const x=R()*900,y=R()*600,a=R()*Math.PI*2,l=.6+R()**3*29;
    g.strokeStyle='rgba(0,0,255,'+(.03+R()*.48)+')';
    g.lineWidth=.2+R()*.72;
    g.beginPath();g.moveTo(x,y);g.lineTo(x+Math.sin(a)*l,y+Math.cos(a)*l);g.stroke();
  }
  // Groups of key scuffs follow the direction of travel across exposed areas.
  for(const [x,y,a,l] of [[40,328,.67,51],[126,557,-.11,35],[714,568,.29,72],[227,346,-.35,45],[166,349,-.4,22],[688,405,.73,31],[544,523,-.52,25],[350,500,.71,16],[618,386,.74,32],[432,69,-.26,14],[837,180,-.64,21]]){
    g.save();g.translate(x,y);g.rotate(a);
    for(let i=0;i<9;i++){
      const oy=R()*13-7,off=R()*l*.56;
      g.beginPath();g.moveTo(-l*.67+off,oy);
      g.lineWidth=.26+R()**2*1.1;
      g.strokeStyle='rgba(0,0,255,'+(.35+.63*R())+')';
      g.quadraticCurveTo(off*.4,oy+R()*3-1.5,l*.64*R(),oy+R()*7-3);
      g.stroke();
    }
    g.restore();
  }
  // Concentrated blows with a torn entry, broken lip and shallow tail.
  // Keep the deep part narrow enough to show the two separate bevels.
  const chips=[
    // Missing chips and splits on the stiles and lower rail.
    [24,226,-.59,39,10],[44,204,-.54,34,2.4],[8,238,-.43,29,1.9],
    [80,408,1.77,41,4.7],[70,452,1.84,59,1.6],[837,440,-.86,82,2.9],
    [857,409,-.91,23,6.6],[845,150,-1.92,61,1.9],[764,571,.14,71,6.9],
    [713,566,.33,84,2.7],[788,577,.17,82,1.3],[266,582,-.27,51,7.4],
    [280,579,-.17,64,1.4],[109,39,-.1,25,4.9],[214,19,-.16,86,1.1],
    // Torn leather along the two hand rests.
    [164,341,-.4,52,5.7],[182,334,-.52,30,1.6],[147,350,.16,28,2.3],
    [714,308,.86,37,5.4],[732,327,.63,49,1.3],[709,295,1.07,29,1.6],
    [694,396,-.31,46,2.5],[712,393,-.19,42,1.1],
    // Impacts in the exposed brass shoulders.
    [252,255,.55,19,4.9],[265,264,.63,21,1.3],[240,241,.74,19,1.5],
    [320,117,-.31,13,3.8],[332,110,-.51,27,1.6],[587,118,-.97,12,4.6],
    [645,315,-.62,13,3.7],[652,308,-.7,21,1.1],[658,302,-.6,18,.9],
    [339,433,.64,26,2.8],[346,438,.8,17,5.6],[355,448,.78,15,2.3],
    [509,460,.48,18,3.9],[520,466,.53,15,1.7],[553,495,-.51,12,3.6],
    [349,502,.34,24,1.7],[362,538,-.1,23,5.8],[376,536,-.21,29,1.4]
  ];
  const saved=seed;
  for(const [x,y,angle,length,width] of chips){
    g.save();g.translate(x,y);g.rotate(angle);
    const pts=Array.from({length:23},(_,i)=>{
      const t=i/22;
      const radius=.56*Math.pow(Math.sin(Math.PI*t),.75)*width*(.63+R()*.69);
      return [(t-.5)*length,(R()-.5)*width*.28+Math.sin(t*7)*width*.088,radius];
    });
    for(const scale of [1.32,.96,.59]){
      g.beginPath();
      pts.forEach(([u,v,r])=>g.lineTo(u,v-r*scale));
      for(const [u,v,r] of [...pts].reverse())g.lineTo(u,v+r*scale);
      g.closePath();g.fillStyle='rgba(0,0,255,'+(scale>1?.29:.41)+')';g.fill();
    }
    for(let i=0;i<11;i++)circle((R()-.5)*length*1.21,(R()-.5)*width*1.65,.21+R()*.65,'#0000bb');
    g.restore();
  }
  seed=saved;
  g.globalCompositeOperation='source-over';
  g.save();g.translate(450,269);
  const TAU=Math.PI*2;
  for(let i=0;i<12;i++){
    g.save();g.rotate(i*TAU/12);
    if(i%3===0){paint('M-5 -181 L0 -193 L5 -181Z',golden);paint('M-2 -182 L0 -188 L2 -182Z',cut)}
    else{line('M-1 -181L0 -189L1 -181',golden,1.15)}
    g.restore();
  }
  // The gold meridians, star field and artist are underneath the lens.
  g.beginPath();g.arc(0,0,174.8,0,TAU);g.clip();
  const bg=g.createRadialGradient(-12,-19,8,2,2,200);
  bg.addColorStop(0,'#1b3853');bg.addColorStop(.64,'#0c172e');bg.addColorStop(.9,'#06101c');bg.addColorStop(1,'#000308');
  g.fillStyle=bg;g.fillRect(-176,-176,352,352);
  for(let i=0;i<165;i++){
    const u=R()*375-180,x=u+R()*28-14,y=-u*.65+R()*76-51+16*Math.sin(.035*u),r=R()*48;
    const sw=g.createRadialGradient(x,y,0,x,y,r+1);
    sw.addColorStop(0,R()>.4?'rgba(75,142,171,.082)':'rgba(98,89,165,.095)');sw.addColorStop(1,'rgba(0,0,0,0)');
    g.fillStyle=sw;g.fillRect(x-r,y-r,2*r,2*r);
  }
  g.save();g.translate(-40,16);g.rotate(-.27);
  for(let i=0;i<7;i++){
    g.strokeStyle=i===3?'#d1b57378':'#c6cfd644';g.lineWidth=i===3?.9:.55;
    g.beginPath();g.ellipse(0,0,36+i*30,30+i*25,0,0,TAU);g.stroke();
  }
  for(let i=0;i<24;i++){
    g.rotate(Math.PI/12);line('M0 -9 Q11 -106 0 -242','#d2d7d33c',.55);
  }
  g.restore();
  for(let i=0;i<3900;i++){
    const x=R()*352-176,y=i<1900?R()*352-176:-x*.65+R()*86-61+16*Math.sin(.035*x);
    const v=R();circle(x,y,.12+.68*R()**3.8,'rgba(204,231,247,'+(.06+.7*v*v)+')');
  }
  const lines=[
    [[-128,-67],[-96,-41],[-54,-55],[-23,-24],[13,-51],[37,-117],[100,-92]],
    [[-96,-41],[-109,19],[-127,47],[-77,82],[-39,63],[-23,-24]],
    [[-39,63],[27,93],[67,52],[115,23],[129,-21],[76,-43],[13,-51]],
    [[27,93],[56,126]]
  ];
  for(const route of lines)line('M'+route.map(v=>v.join(' ')).join('L'),'#f7d894b3',1.22);
  function flare(x,y,r,color){
    g.save();g.translate(x,y);
    const glow=g.createRadialGradient(0,0,0,0,0,r*7);
    glow.addColorStop(0,color);glow.addColorStop(.21,color+'75');glow.addColorStop(.63,color+'22');glow.addColorStop(1,color+'00');
    circle(0,0,r*7,glow);
    g.scale(r,r);
    paint('M0 -4.3L.32 -.42L3.7 0L.32 .42L0 4.3L-.32 .42L-3.7 0L-.32 -.42Z','#fffdf3');
    circle(0,0,.61,'#fffdf3');g.restore();
  }
  const used=new Set();
  for(const route of lines)for(const [x,y] of route){
    if(used.has(x))continue;used.add(x);
    if(x===-23){flare(x,y,5.3,'#ffb847');g.strokeStyle='#ffdc8a';g.lineWidth=1.38;g.beginPath();g.arc(x,y,12,0,TAU);g.stroke()}
    else flare(x,y,1.22+R()*1.68,R()>.3?'#b0e8ff':'#ffe1a1');
  }
  g.font='500 24px "Besley",Georgia';g.textBaseline='middle';g.textAlign='center';
  g.fillStyle='#ffdf99';g.strokeStyle='#071322';g.lineWidth=2.6;
  g.strokeText('Halden Row',18,12);g.fillText('Halden Row',18,12);
  g.restore();
  return c;
}
