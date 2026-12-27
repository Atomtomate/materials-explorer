'use strict';
// A separate brush treatment of the locked physical exposure. Depth removes
// strokes at silhouettes. Projected normals shape the painted planes. No
// illustration, painted mask or reference pixels enter this renderer.
const {read}=require('../trial/surfaces.cjs');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const {min,max,sin,cos,sqrt,abs,floor,ceil}=Math;
const sat=x=>x<0?0:x>1?1:x;
const blend=(a,b,t)=>a+(b-a)*t;
const byte=x=>max(0,min(255,Math.round(x)));
function random(seed){
  let x=seed;
  return ()=>{x^=x<<13;x^=x>>>17;x^=x<<5;return (x>>>0)/4294967296};
}

// Finite shaft in the air behind the desk. Integrate the visible part
// of each camera ray up to its actual Cycles surface. The light enters
// through the sloping lower panes of the bay, measured in room mm. The
// brass sashes, crossbar and deep sill interrupt the beam. A hard cutout
// on the final picture would also light the book, chair and window frames.
function daylight(w,h,sky){
  const first=sky.raking;
  if(first<=.01)return ()=>0;
  const traverse=sky.traverse||0;
  const dx=1,dy=.455+.027*traverse,dz=-.647-.056*traverse;
  const den=.813733*dx-.581238*dz;
  const bars=[0,347,622,898,1150,1370,1590,1802,2020,2270,2550,2810];
  const fades=new Float32Array(3200);
  for(let i=0;i<fades.length;i++){
    const occlusion=bars.reduce((m,b,j)=>min(m,abs(i-b)-(j===0?78:j%2?13:31)),200);
    fades[i]=sat((occlusion+11)/17)*sat((i-61)/176)*sat((2240-i)/490);
  }
  return (u,v,depth)=>{
    if(depth<1680||u<-.16||v>.057)return 0;
    const start=1710, stop=min(4310,depth-10);
    if(stop<=start)return 0;
    const slices=31,step=(stop-start)/slices;
    const dist0=(.813733*523+.581238*4315)/den;
    const dt=(.813733*u+.581238)/den;
    let acc=0;
    for(let i=0;i<slices;i++){
      const d=start+(i+.5)*step;
      const t=dist0-dt*d;
      if(t<0)break;
      const s=(u*d-523+t*dx)*.581238+(4315-d+t*dz)*.813733;
      if(s<76||s>=2240)continue;
      const y=310+d*v+t*dy;
      if(y<-150||y>506)continue;
      const head=132+s*.121;
      const opening=sat((head-y-4)/31)*sat((y+136)/32);
      const bob=sat((y-head-9)/17)*sat((490-y)/154);
      const veil=sat((1875-t)/1247)*sat(t/210)*sat((d-1880)/483);
      acc+=veil*fades[s|0]*(opening+.13*bob);
    }
    return sat(acc*step/598)*first;
  };
}

function prepare(w,h,rgb,planes,sky){
  assert(rgb.length===w*h*3);
  const n=w*h,k=w/1664;
  const [nx,ny,nz,z]=planes;
  const make=()=>new Float32Array(n);
  const [r,g,b,luma,tx,ty,energy,size]=Array.from({length:8},make);
  const media=new Uint8Array(n);
  const {day,after,haze}=sky;
  const dawn=day*.63+after*.83;
  const night=(1-haze)**2;
  const beam=daylight(w,h,sky);
  const raking=sky.raking;
  const [sx,sy]=sky.sunPixel||[-2000,0];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=y*w+x,d=z[i],j=i*3;
    const R=rgb[j],G=rgb[j+1],B=rgb[j+2];
    const Y=.232*R+.626*G+.142*B;
    const u=((x+.5)/w-.5)*1672/1750,v=(300-(y+.5)*940.5/h)/1750;
    const X=d*u,H=310+d*v,Z=1200-d;
    const ax=(X-219)*.951057-(Z+10)*.309017,az=(X-219)*.309017+(Z+10)*.951057;
    const cx=u*1212+299,cy=v*1212-29;
    const vault=d>1830&&d<16000;
    const ether=d>=16000;
    const page=abs(ax)<188&&abs(az)<161&&H>3&&H<81;
    const tape=X>-186&&X<88&&H<88&&H>-188&&Z>87&&Z<314&&X>.65*(Z-241)-193&&B>R*1.1;
    const jewel=cx*cx+cy*cy<121**2&&H>213;
    const wood=abs(H)<2.7&&d<1780&&abs(ny[i])>.5;
    const apron=d<1220&&H<-.81&&Z>77;
    const enamel=H>22&&H<129&&X<-119&&Z>-158&&d<1450&&B>G*1.213&&B>R*1.31;
    const m=media[i]=ether?0:vault?1:page?2:jewel?3:tape?7:wood||apron?4:enamel?6:5;
    const dark=sat((128-Y)/104);
    const gold=sat((R-B)/86)*sat((R-G)/38+.16);
    const blue=sat((B-R)/89);
    const lead=sat(1-abs(Y-108)/144);
    // Cold reflected light in a warm room. Near black intervals remain open
    // between gold teeth and along the undercut of the mouldings.
    const wrap=sat((Y+4)/47);
    const cool=(1-gold*.76)*dark*wrap*(.44+dawn*.71)*(vault?1.32:m===4?1.14:ether?.15:1);
    const mid=lead*(.12+day*.28+after*.34)*(ether?.021:vault?.201:m===4?.25:.145);
    const shine=sat((Y-152)/93)*gold;
    const warm=after*lead*(vault?.025:m===4?.021:ether?0:.016);
    const amber=gold*sat((Y-93)/62);
    const brassy=sat((R-B)/57)*sat((Y-111)/61);
    const fire=amber*lead*dawn;
    const skyLight=blue*lead;
    const shadow=dark*night*(ether?.173:m===5?.637:.834);
    const ray=beam(u,v,d)*sat((222-Y)/120)*.498;
    const shade=night*sat((155-Y)/114)*sat(Y/25.1);
    const bright=dawn*sat(lead-.1);
    const bounce=m===1?bright*sat((255-Y)/155):0;
    const glint=(m===5||m===3?1:m===4?.68:0)*sat((171-Y)/116)*sat(Y/47);
    const oak=m===4?1:0;
    const chip=m===6?sat((B-78)/90):0;
    const paper=m===2?sat((G-113)/91):0;
    r[i]=R*(1+mid+warm)+cool*9.3+shine*17+blue*1.1+shadow*8.4+ray*67+bounce*14-shade*4
      +oak*(amber*19-3)+paper*4-chip*26-glint*3+fire*3;
    g[i]=G*(1+mid)+cool*16.1+shine*5+blue*2.7+shadow*8.6+ray*47+bounce*19-shade*5
      +oak*(amber*11+2+brassy*5)+paper*4-chip*9-glint*3+fire*7;
    b[i]=B*(1+mid*.89)+cool*27.3+blue*6.9+lead*(oak?6:1)-shine*8+shadow*5.7+ray*22+bounce*19-shade*8.5
      +skyLight*(m===0?6:5)+paper*12+oak*(7-amber*10)+chip*6-glint*3-fire*3;
    // The solar disc is behind a brass upright at first light. Keep the
    // bright radial marks cut into the lit side of the glass, losing some
    // red over the distant hills while the sash still picks up the glare.
    if(ether){
      const U=u*1750+836,V=300-v*1750;
      const dx=U-sx,dy=V-sy;
      const dist=dx*dx+dy*dy;
      const around=raking*sky.disc/(1+dist/1895);
      const veil=raking*sat((Y-102)/102)*sat((V-106)/174);
      const ridge=veil*sat((V-372)/51);
      r[i]+=around*43-veil*11-ridge*13;
      g[i]+=around*9-veil*12-ridge*9;
      b[i]-=around*83;
      const glaze=night*sat((141-Y)/94);
      r[i]+=glaze*6.8;
      g[i]+=glaze*3;
      b[i]=b[i]*(1-.074*glaze)+glaze*5;
    }
    const wax=sat((Y-136)/83)*sat((R-B+46)/66)*raking;
    const gilt=amber*sat((Y-35)/125);
    if(m===4){
      // Warm brush-load on the sunlit edges of walnut. At night the
      // pores close into the indigo reflection of the bay.
      const deep=night*(1-gold*.81)*sat(Y/67);
      const ivory=raking*sat((Y-103)/113)*sat((235-Y)/73);
      r[i]=r[i]*(1-.28*deep)+wax*18+ivory*11;
      g[i]=g[i]*(1-.27*deep)-wax*2;
      b[i]=b[i]*(1-.34*deep)-wax*33-ivory*6;
    }else if(vault){
      const settle=night*sat(Y/35)*(1-.66*gilt)+raking*sat((Y-51)/99);
      r[i]=r[i]*(1-.099*settle)+3.5*gold;
      g[i]=g[i]*(1-.123*settle)+2.4*gold;
      b[i]=b[i]*(1-.139*settle)-12*wax;
      const leaf=sat((G-B-7)/37)*sat((G-R+17)/31);
      const sun=leaf*raking*sat((Y-71)/97);
      const bronze=raking*sat((R-B)/59)*sat((Y-126)/81);
      r[i]+=-leaf*14+sun*32+bronze*37;
      g[i]+=-leaf*7+sun*25+bronze*13;
      b[i]+=-leaf*18-sun*11-bronze*11;
    }else if(m===2){
      b[i]+=4.1*raking-3.1*gold;
      g[i]+=5*raking+3*night;
      const fox=sat((Y-72)/128);
      r[i]+=7*raking*fox;
      b[i]+=4*raking*fox;
    }else if(m===3){
      const sapphire=night*sat((B-R)/93)*sat(1-Y/177);
      r[i]+=sapphire*2;
      b[i]-=sapphire*19;
      g[i]-=sapphire*5;
    }else if(m===5){
      const brass=sat((R-B+12)/72)*sat(Y/101);
      g[i]+=2.3*brass;
      b[i]-=brass*8.2+night*26*sat((Y-132)/94)*sat((R-B+17)/54);
      r[i]+=brass*7.7;
    }
    luma[i]=r[i]*.237+g[i]*.606+b[i]*.157;
  }
  for(let y=2;y<h-2;y++)for(let x=2;x<w-2;x++){
    const i=y*w+x,d=z[i],m=media[i];
    const gx=(luma[i+1]-luma[i-1])*.61+(luma[i+2]-luma[i-2])*.23;
    const gy=(luma[i+w]-luma[i-w])*.61+(luma[i+2*w]-luma[i-2*w])*.23;
    const dz=max(abs(z[i+1]-z[i-1]),abs(z[i+w]-z[i-w]));
    const normal=abs(nx[i+1]-nx[i-1])+abs(nz[i+w]-nz[i-w]);
    const edge=energy[i]=sat((gx*gx+gy*gy)*.001173+dz/max(12,d*.036)+normal*.74);
    const breeze=sin((x+y)*.014/k)*.37+cos((y*.041-x*.007)/k)*.32;
    const a=m===0?-.275+breeze*.817:m===4?-.26+breeze*.68:
            m===6?1.421+breeze*.92:m===7?1.198+breeze*.81:
            m===1?-.986+breeze*.781:abs(ny[i])>.71?-.23+breeze*.32:
            Math.atan2(-nx[i],ny[i])+breeze*.51;
    let u=cos(a),v=sin(a);
    const sign=gx*v>gy*u?-1:1;
    const base=m===4||m===6?43:m===1?24:13;
    u=u*base+sign*gy;
    v=v*base-sign*gx;
    const len=sqrt(u*u+v*v)||1;
    tx[i]=u/len;
    ty[i]=v/len;
    size[i]=(m===0?1.56:m===1?1.53:m===2?.815:m===3?.826:m===4?2.184:m===6?1.78:1.232)*(1-.47*edge);
  }
  return {w,h,k,r,g,b,dr:r.slice(),dg:g.slice(),db:b.slice(),luma,nx,ny,nz,z,tx,ty,size,energy,media,day,haze,sky};
}

// Each stroke is a curved, split flat with a loaded toe, skipped dry
// bristles and a short, more saturated ridge on one edge. The sparse final
// dabs pick up light from a high neighbour on the same physical surface.
function stroke(s,spacing,width,length,paint,range,seed,accent=false){
  const {w,h,k,r,g,b,dr,dg,db,luma,z,tx,ty,nx,ny,nz,size,energy,media,day}=s;
  const rand=random(seed);
  const step=max(1.075,spacing*k);
  for(let yy=2;yy<h-2;yy+=step)for(let xx=2;xx<w-2;xx+=step){
    const x=floor(xx+rand()*step),y=floor(yy+rand()*step);
    const t=rand(),f=rand(),j=rand(),hue=rand(),twist=rand(),amount=rand();
    if(x>=w-2||y>=h-2)continue;
    const i=y*w+x,m=media[i],value=luma[i],e=energy[i];
    const plane=size[i]*k;
    const L=max(1.08,plane*length*(.45+.73*f)),W=max(.57,plane*width*(.43+.81*t));
    const a=(twist-.5)*(m===0?.782:m===4?.271:.659);
    const u=tx[i]*cos(a)-ty[i]*sin(a);
    const v=tx[i]*sin(a)+ty[i]*cos(a);
    const bend=(j-.5)*.81;
    const radiusX=ceil(abs(u)*L+1.6*abs(v)*W);
    const radiusY=ceil(abs(v)*L+1.6*abs(u)*W);
    const strength=paint*(.64+.43*amount)*(1-e*.42)*(m===2?.64:1);
    const spice=(m===2?.476:m===5?.881:m===4||m===6?1.611:m===0?.849:.873)*(.26+.79*sat((value+23)/139))*(1-.39*sat((value-188)/67));
    const glint=accent?sat((value-147)/78)*sat((262-value)/83):0;
    const strokeTint=m===3||m===5?.83:m===0?.621:1;
    const delta=range*strokeTint*(accent?(j-.62)*.24+glint*1.35:j-.53)*spice;
    const pigment=range*(hue-.5)*spice*(m===4?.789:1.16);
    const cr=r[i]+delta+pigment*.718;
    const cg=g[i]+delta*.83-pigment*.144;
    const cb=b[i]+delta*.77-pigment*.673;
    const depthLimit=1/max(5,z[i]*(m===4?.0691:.026));
    const colourLimit=1/(accent?52:m===1?64:m===2?27:m===4||m===6?82:43);
    const dotLimit=m===4?.21:.551;
    for(let b0=max(0,y-radiusY);b0<min(h,y+radiusY+1);b0++){
      for(let a0=max(0,x-radiusX);a0<min(w,x+radiusX+1);a0++){
        const target=b0*w+a0;
        if(media[target]!==m)continue;
        const relX=a0-x,relY=b0-y;
        const along=(u*relX+v*relY)/L;
        if(abs(along)>1)continue;
        const across=(v*relX-u*relY)/W+bend*along*along;
        const q=across*(7+11*twist)+along*1.42;
        const split=sin(q)*.11+sin(2.71*q+.1)*.067;
        const bristle=(1-abs(across))+.287*along+split;
        const taper=sat((1-abs(along)+split-abs(across)*.161)*3.11);
        if(bristle<=0||!taper)continue;
        const depth=sat(1.17-abs(z[target]-z[i])*depthLimit);
        const dot=nx[target]*nx[i]+ny[target]*ny[i]+nz[target]*nz[i];
        const key=sat(1.39-abs(luma[target]-value)*colourLimit);
        const respect=m===0?1:sat(1-(1-dot)*dotLimit)*depth;
        const alpha=sat(strength*taper*sat(bristle*3.79)*(.96+split)*key*respect);
        if(alpha<.003)continue;
        const ridge=sat(1-abs(across-.67-split)*6.7);
        const heel=sat(1-abs(across+.601)*3.1);
        const load=spice*(ridge-.53*heel)*range*(.448+.485*day);
        dr[target]=blend(dr[target],cr+load,alpha);
        dg[target]=blend(dg[target],cg+load*.91,alpha);
        db[target]=blend(db[target],cb+load*.81,alpha);
      }
    }
  }
}

// The last touches use a short knife. Pick up the local reflection on
// polished timber and on fired enamel. Pull it along each plane, breaking
// over faults. A gap at a desk object terminates the stroke.
function skim(s){
  const {w,h,k,r,g,b,dr,dg,db,luma,z,tx,ty,nx,ny,nz,media}=s;
  const rand=random(21663);
  const n=Math.floor(w*h/5.89);
  for(let turn=0;turn<n;turn++){
    const x=1+Math.floor(rand()*(w-2)),y=1+Math.floor(rand()*(h-2)),i=w*y+x;
    const m=media[i];
    const wax=m===4,cobalt=m===6,brass=m===5;
    // Consume every draw so that a changing highlight never moves other marks.
    const angle=rand(),distance=rand(),length=rand(),size=rand(),load=rand(),tint=rand(),fray=rand();
    const toe=rand();
    if(!wax&&!cobalt&&!brass)continue;
    const N=luma[i];
    const glint=sat((N-72)/139);
    const edge=sat((N-58)/35)*(1-.637*sat((N-189)/69));
    const grade=sat((N-21)/129)*sat((267-N)/61);
    const sparkle=(wax?.913:cobalt?.673:.524)*grade;
    if(load>sparkle||!edge)continue;
    const dir=(angle-.5)*(wax?.383:.915);
    const u=tx[i]*cos(dir)-ty[i]*sin(dir),v=tx[i]*sin(dir)+ty[i]*cos(dir);
    const L=1.3+Math.floor((wax?13.19:cobalt?8.21:6.3)*k*length*length);
    const W=.56+size*size*k*(wax?2.19:1.324);
    const x0=ceil(abs(u)*L+1.6*abs(v)*W),y0=ceil(abs(v)*L+1.6*abs(u)*W);
    const light=toe<.252?-.83:.432+toe;
    const opacity=(.347+.587*distance)*edge*(wax?.873:cobalt?.957:.749);
    const honey=tint>.41?1:-.717;
    const delta=light*(26+glint*37);
    const R=r[i]+delta*(1+honey*.389),G=g[i]+delta*.797,B=b[i]+delta*(.791-honey*.525);
    for(let b0=max(0,y-y0);b0<min(h,y+y0+1);b0++)for(let a0=max(0,x-x0);a0<min(w,x+x0+1);a0++){
      const target=b0*w+a0;
      if(media[target]!==m||abs(z[target]-z[i])>z[i]*(wax?.086:.024))continue;
      const dx=a0-x,dy=b0-y,along=(dx*u+dy*v)/L,across=(dx*v-dy*u)/W;
      if(abs(along)>1||abs(across)>1.11)continue;
      const normal=nx[target]*nx[i]+ny[target]*ny[i]+nz[target]*nz[i];
      if(normal<.59)continue;
      const split=sin(across*19.4+along*2.7+fray*36)*.227+sin(across*12.7+along*4.76)*.196;
      const tooth=sat(3.2*(1-abs(across)-abs(along)*.219+split));
      const cut=sat(3.41*(1-abs(along)+.19*across+split));
      const gain=sat(1.37-abs(luma[target]-N)/99);
      const f=opacity*tooth*cut*gain;
      dr[target]=blend(dr[target],R,f);
      dg[target]=blend(dg[target],G,f);
      db[target]=blend(db[target],B,f);
    }
  }
}

function finish(s){
  const {w,h,luma,media,energy,r,g,b,dr,dg,db}=s;
  const raw=Buffer.alloc(w*h*3);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=y*w+x,j=i*3,m=media[i];
    const hf=x&&y&&x<w-1&&y<h-1?luma[i]-(luma[i-1]+luma[i+1]+luma[i-w]+luma[i+w])*.25:0;
    const keep=(m===2?.437:m===1?.072:m===3?.194:m===4?.096:m===6?.054:.133)+.351*energy[i];
    const spur=Math.imul(x,3020939)^Math.imul(y,5737173);
    const grain=(((spur^(spur>>>12))&511)/511-.5)*3.21;
    const sharpness=max(-13,min(15,hf*(m===2?.389:.277)));
    const value=grain+sharpness;
    const knee=c=>c>234?234+22*(1-1/(1+(c-234)/29)):c;
    let ratio=keep,disk=0;
    if(m===0&&s.sky.sunPixel&&s.sky.disc>.03){
      const dx=(x+.5)/w*1672-s.sky.sunPixel[0],dy=(y+.5)/h*940.5-s.sky.sunPixel[1];
      ratio=blend(ratio,.927,s.sky.disc/(1+.000197*(dx*dx+dy*dy)));
      disk=s.sky.disc*sat((11.65-Math.hypot(dx,dy))*1.51);
    }
    const finish=(src,base)=>byte(knee(blend(src,base,ratio)+value));
    raw[j]=finish(dr[i],r[i]);
    raw[j+1]=finish(dg[i],g[i]);
    raw[j+2]=finish(db[i],b[i]);
    if(disk){
      raw[j]=byte(blend(raw[j],255,disk));
      raw[j+1]=byte(blend(raw[j+1],254,disk));
      raw[j+2]=byte(blend(raw[j+2],242,disk));
    }
  }
  return raw;
}
async function render(base,geometry,frame,sky){
  const {data,info:{width,height}}=await sharp(base).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const planes=read(geometry,width,height);
  const s=prepare(width,height,data,['Normal.X','Normal.Y','Normal.Z','Depth.V'].map(n=>planes[n]),sky);
  stroke(s,8.58,5.51,13.18,1.083,63,303);
  stroke(s,5.873,3.376,8.653,.879,59,119);
  stroke(s,4.77,1.684,5.291,.724,38,71);
  stroke(s,4.94,.873,5.61,.91,38,845,true);
  skim(s);
  await sharp(finish(s),{raw:{width,height,channels:3}}).png({compressionLevel:4}).toFile(frame);
}
module.exports={render};
