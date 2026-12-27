'use strict';
// A non-photorealistic renderer for this fixed physical room. At each scale
// lay an opaque bed, a short tapered body stroke, then broken bristle marks.
// Depth and normals steer the marks. A glyph or a specular edge gets a much
// finer brush than a distant wall. All seeds are shared across the clock.
const {read}=require('./surfaces.cjs');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const {sin,cos,sqrt,min,max,abs}=Math;
const mix=(a,b,t)=>a+(b-a)*t;
const sat=x=>x<0?0:x>1?1:x;
function random(seed){
  let x=seed|0;
  return function next(){
    x^=x<<13;x^=x>>>17;x^=x<<5;
    return (x>>>0)/4294967296;
  };
}

function build(w,h,rgb,planes,sky){
  assert(rgb.length===w*h*3);
  const size=w*h,step=w/1664;
  const arr=()=>new Float32Array(size);
  const {day,after,haze}=sky;
  const [nx,ny,nz,z]=planes;
  const [r,g,b,luma,edge,tx,ty,scale,dstR,dstG,dstB]=Array.from({length:11},arr);
  const hue=.396+.32*day+.24*after;
  const paper=new Float32Array(size);
  const surface=new Uint8Array(size);
  // Z in the Cycles guide measures from the camera plane. Reconstruct the
  // room in millimetres. Use the same rack for cut paper and notebook leaves,
  // even where the bright highlights on them change completely at sunset.
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=y*w+x,d=z[i];
    const ax=((x+.5)/w-.5)*1672/1750,ay=(300-(y+.5)*940.5/h)/1750;
    const px=ax*d,py=310+d*ay,pz=1200-d;
    const vx=(px-240)*.984808-(pz-14)*.173648,vz=(px-240)*.173648+(pz-14)*.984808;
    const u=ax*1212+299,v=ay*1212-29;
    const crystal=(u*u+v*v)<124**2;
    const codex=abs(vx)<178&&abs(vz)<148&&py>6&&py<79;
    const almanac=px<39&&px>-188&&py>-175&&py<86&&pz>97&&pz<309&&px>.69*(pz-234)-192;
    const desk=abs(py)<2.2&&abs(ny[i])>.56&&d<1800;
    const plane=codex||almanac;
    paper[i]=codex?1:almanac?.72:0;
    surface[i]=plane?1:crystal?2:desk?3:d>15000?4:d>1920?5:6;
  }
  function paintGround(i){
    const R=rgb[i*3],G=rgb[i*3+1],B=rgb[i*3+2],Y=.255*R+.603*G+.142*B;
    const dark=sat((131-Y)/107),light=sat((Y-104)/145);
    const ochre=sat((R-B)/94+.18)*sat((R-G)/61+.19);
    const blue=sat((B-R)/73);
    const black=1-.043*sat((48-Y)/39);
    const cool=(1-ochre*.77)*dark*hue*(.67+.33*sat((B+G)/70));
    // Blue reflected light knits the low values together. The range where
    // brass goes from raw sienna to lemon stays warm, right to the highlights.
    r[i]=dstR[i]=black*R+cool*(12+day*5)+light*ochre*13-blue*2;
    g[i]=dstG[i]=black*G+cool*(18+day*5)+light*ochre*5+blue*1.5;
    b[i]=dstB[i]=black*B+cool*(31+day*15)+blue*9+light*4-ochre*(11*light+7);
    luma[i]=r[i]*.252+g[i]*.565+b[i]*.183;
  }
  for(let i=0;i<size;i++)paintGround(i);
  // World-space depth changes and a small structure tensor at each sample.
  // On flat forms use the direction of the grain or the sky's prevailing wind.
  for(let y=2;y<h-2;y++){
    for(let x=2;x<w-2;x++){
      const i=y*w+x,d=z[i],far=sat((d-1420)/2200),bd=d>15000;
      const lo=luma[i-1],hi=luma[i+1],up=luma[i-w],down=luma[i+w];
      const gx=.6*(hi-lo)+.22*(luma[i+2]-luma[i-2]);
      const gy=.6*(down-up)+.22*(luma[i+2*w]-luma[i-2*w]);
      const dx=abs(z[i+1]-z[i-1]),dy=abs(z[i+w]-z[i-w]);
      const nzx=nx[i+1]-nx[i-1],nzy=ny[i+w]-ny[i-w];
      const boundary=sat(max(dx,dy)/max(10,.02*d));
      const key=sat((gx*gx+gy*gy)/870+boundary+.94*(nzx*nzx+nzy*nzy));
      edge[i]=key;
      // Default shaft along a plank, across the leaves, up the curved steel.
      const sweep=sin(x*.018/step+y*.011/step)*.52+cos(y*.043/step-x*.007/step)*.28;
      const a=bd?-.38+sweep*.87:abs(ny[i])>.72?-.16+sweep*.27:
              far>.57?-1.045+sweep*.61:Math.atan2(-nx[i],ny[i])+.22*sweep;
      let ux=cos(a),uy=sin(a);
      const dir=ux*gy-uy*gx<0?-1:1;
      const flat=surface[i]===3?21:10+5*far;
      ux=ux*flat+dir*gy;uy=uy*flat-dir*gx;
      const len=sqrt(ux*ux+uy*uy)||1;
      tx[i]=ux/len;ty[i]=uy/len;
      const size=surface[i]===1?.83:surface[i]===2?1.013:surface[i]===3?1.37:bd?1.71:.94+.54*far;
      scale[i]=size*(1-.46*key);
    }
  }
  return {paper,surface,r,g,b,luma,edge,tx,ty,scale,dstR,dstG,dstB,w,h,size,step,nx,ny,nz,z,day,after,haze};
}

// Apply one tapered mark to the still-wet layer. A daub picks up a little of
// the underlying colour where it thins, especially across a sharp edge.
function layer(s,spacing,length,width,opacity,scatter,seed,accent=false){
  const {w,h,paper,surface,r,g,b,luma,edge,tx,ty,scale,dstR,dstG,dstB,step,nx,ny,nz,z}=s;
  const rand=random(seed);
  const number=Math.floor(w*h/(spacing*spacing*step*step));
  for(let n=0;n<number;n++){
    const u=rand()*w,v=rand()*h;
    const px=u|0,py=v|0;
    const i=py*w+px;
    // The full random sequence is independent of photometry, hour and lamp.
    const a=rand(),c=rand(),d=rand(),e=rand(),f=rand(),j=rand(),k=rand(),p=rand(),q=rand();
    if(px<2||px>=w-2||py<2||py>=h-2)continue;
    const sharp=edge[i],l=luma[i];
    const metal=sat((r[i]-b[i])*.019)*sat((l-99)*.014);
    const category=surface[i],vellum=paper[i];
    if(accent&&(vellum||sharp<.16||l<139)&&a>.076*sharp)continue;
    // Sparse brighter chips on warm edges, broad and quiet strokes in shade.
    const angle=(a-.5)*(sharp>.6?.18:category===3?.386:.697)+(e<.091?.682:0);
    const ca=cos(angle),sa=sin(angle);
    const dx=tx[i]*ca-ty[i]*sa,dy=tx[i]*sa+ty[i]*ca;
    const radius=step*scale[i];
    const half=max(1.09,radius*length*(.38+.99*c));
    const thick=max(.46,radius*width*(.58+.79*d));
    const turn=(f-.5)*.49;
    const sizeX=abs(dx)*half+abs(dy)*thick*1.52+1;
    const sizeY=abs(dy)*half+abs(dx)*thick*1.52+1;
    const x0=max(0,(u-sizeX)|0),x1=min(w-1,(u+sizeX)|0);
    const y0=max(0,(v-sizeY)|0),y1=min(h-1,(v+sizeY)|0);
    const midTone=(1-.43*abs(l-128)/128)*(1-.557*vellum);
    const shade=(k-.493)*scatter*midTone+4.4*(j-.5);
    const hue=(p-.5)*scatter*.917*(1-.612*vellum);
    const strength=opacity*(.497+.567*q)*(1-.349*vellum);
    const spec=accent?min(1.4,.61+.75*metal)*(.21+e*.86):0;
    const cr=r[i]+shade+hue*.78+spec*(48+metal*31);
    const cg=g[i]+shade+spec*41;
    const cb=b[i]+shade-hue+spec*(54-34*metal);
    const zLimit=z[i]*.018+11;
    const phase=e*18,seedx=.65+p*.83;
    const pigment=.199+.277*e;
    const threshold=accent?63:(49+sharp*21)*(1-.6*vellum);
    const thresholdInv=1/threshold;
    for(let y=y0;y<=y1;y++)for(let x=x0;x<=x1;x++){
      const deltaX=x+.5-u,deltaY=y+.5-v;
      const along=(deltaX*dx+deltaY*dy)/half;
      if(abs(along)>1.01)continue;
      const side=(deltaY*dx-deltaX*dy)/thick+turn*along*along;
      const a2=along*along;
      const rim=side*side+a2*(.74+.32*a2*a2);
      if(rim>1.18)continue;
      const t=y*w+x;
      const depth=abs(z[t]-z[i])/zLimit;
      if(depth>1.31||surface[t]!==category)continue;
      const dot=nx[i]*nx[t]+ny[i]*ny[t]+nz[i]*nz[t];
      const noise=(Math.imul(x,39827)^Math.imul(y,15485863)^seed)&255;
      const wet=sat((1.14-rim)*3.95+(noise/255-.5)*.26);
      // A broken edge and parallel bristle tracks along the tuft.
      const ridge=sin(phase+seedx*side*(5.2+width*2.9)+along*.71);
      const strand=1-pigment*sat((ridge-.16)*1.6);
      const respect=sat(1.18-abs(luma[t]-l)*thresholdInv);
      const flow=wet*strand*respect*(.32+.68*sat((dot+.14)*1.05))*sat(1.21-depth);
      const alpha=sat(strength*flow);
      if(alpha<.005)continue;
      const lift=accent?0:scatter*(.08*ridge+.04*along);
      dstR[t]=mix(dstR[t],cr+lift,alpha);
      dstG[t]=mix(dstG[t],cg+lift,alpha);
      dstB[t]=mix(dstB[t],cb+lift,alpha);
    }
  }
}

function finish(s){
  const {w,h,r,g,b,edge,dstR,dstG,dstB,z,paper,surface,luma,day}=s;
  const buf=Buffer.alloc(w*h*3);
  const clamp=x=>max(0,min(255,Math.round(x)));
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const i=y*w+x, j=i*3;
    const ridge=(Math.imul(x,1181783491)^Math.imul(y,368987167))>>>0;
    const tooth=(((ridge^(ridge>>>13))&255)/255-.5)*2.59;
    const keep=(z[i]>1560?.063:.086)+.317*edge[i]+.246*paper[i];
    const dark=sat((98-luma[i])/79);
    const lighten=dark*(surface[i]===5?1.38:surface[i]===3?.83:.28);
    // Slip a cool sliver of reflected light on one edge and a warm keyline
    // under the next. A printed stroke keeps its local contrast.
    let key=0;
    if(x>1&&x<w-2&&y>1&&y<h-2){
      const cross=luma[i]-(luma[i-1]+luma[i+1]+luma[i-w]+luma[i+w])*.25;
      key=max(-12,min(14,cross*(.27+.54*paper[i])));
    }
    const lift=tooth+key;
    buf[j]=clamp(mix(dstR[i],r[i],keep)+lift+lighten*(4+day*1.6));
    buf[j+1]=clamp(mix(dstG[i],g[i],keep)+lift+lighten*(5+day*1.7));
    buf[j+2]=clamp(mix(dstB[i],b[i],keep)+lift+lighten*(9+day*2.7));
  }
  return buf;
}

async function render(base,geometry,frame,sky){
  const {data,info:{width,height}}=await sharp(base).removeAlpha().raw().toBuffer({resolveWithObject:true});
  const planes=read(geometry,width,height);
  const names=['Normal.X','Normal.Y','Normal.Z','Depth.V'];
  const s=build(width,height,data,names.map(x=>planes[x]),sky);
  layer(s,7.16,22.94,4.93,.84,36,405);
  layer(s,4.64,10.43,2.42,.84,26,452);
  layer(s,2.96,6.32,1.16,.52,16,239);
  layer(s,3.46,4.58,.85,.77,18,186,true);
  const raw=finish(s);
  await sharp(raw,{raw:{width,height,channels:3}}).png({compressionLevel:4}).toFile(frame);
}
module.exports={render};
