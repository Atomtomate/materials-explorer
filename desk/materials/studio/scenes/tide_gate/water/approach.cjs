'use strict';
// Cheap geometric screen of translations without altering the sea. Direct
// camera rays refract at z=0. The oak crest is an analytic opaque boundary.
const fs=require('node:fs'),path=require('node:path');
const held=require('./assembly/aligned/turned.json');
const s=held.day.variant;
const dot=(a,b)=>a.reduce((z,x,i)=>z+x*b[i],0);
const norm=a=>a.map(x=>x/Math.hypot(...a));
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
function camera(rec,width){
  const [eye,aim,lens]=rec.camera;
  const forward=norm(aim.map((x,i)=>x-eye[i])),right=norm(cross(forward,[0,0,1])),up=cross(right,forward);
  const F=width*lens/36,H=width*9/16,h=eye[2],ior=1.333;
  const f=h*h*ior*ior,g=ior*ior-1;
  return function project(x,y,d){
    const dx=x-eye[0],dy=y-eye[1],R=Math.hypot(dx,dy);
    let r=R;
    for(let i=0;i<5;i++){
      const b=Math.sqrt(f+g*r*r);
      r-=(r+d*r/b-R)/(1+d*f/(b*b*b));
    }
    const a=dx*r/R,b=dy*r/R;
    const k=F/(a*forward[0]+b*forward[1]-h*forward[2]);
    const u=width*.5+k*(a*right[0]+b*right[1]);
    const v=H*.5-k*(a*up[0]+b*up[1]-h*up[2]);
    // The oak top is .805 m high and its waterward edge has normal (.765,1).
    const t=(h-.804)/h;
    const clear=((eye[1]+b*t-.244)+.765*(eye[0]+a*t))/Math.hypot(1,.765);
    const c=forward[1],sn=forward[2];
    const dockV=288+F*(.836*(c+.765*(u-512)/F)+3.644*sn)/(3.644*c-.836*sn);
    return {u,v,clear,ok:u>=3&&u<=width-3&&v>=3&&v<=H-3&&(width===576||v<=dockV-3)};
  };
}
const dock=camera(held.day,1024),shelf=camera(held.shelf,576);

function inspect(dx,dy,view=dock,n=180){
  const staff=view(s.staff[0]+dx,s.staff[1]+dy,0);
  const face=s.stairs.map(([q,d],j)=>{
    const [a,b]=s.ends[j];
    let count=0,height=0,area=0,previous=null,low=0;
    const ranges=Array.from({length:5},()=>[Infinity,-Infinity]);
    for(let i=0;i<=n;i++){
      const x=a+(b-a)*i/n,y=q+s.skew*(x-.9)+dy;
      const front=(v,z)=>view(x+dx,y+v,z);
      const m=front(.003,(d+s.depthBelow[j])/2);
      const top=front(.003,d),foot=front(.003,s.depthBelow[j]),tread=front(.52,d),tile=front(.123,d-.008);
      for(const [k,p] of [m,tread,tile,top,foot].entries())if(p.ok){
        ranges[k][0]=Math.min(p.u,ranges[k][0]);
        ranges[k][1]=Math.max(p.u,ranges[k][1]);
      }
      if(!m.ok||!top.ok||!foot.ok)continue;
      const h=foot.v-top.v;
      count++;height+=h;
      if(previous)area+=(m.u-previous.u)*(h+previous.h)*.5;
      low=Math.max(low,foot.v);
      previous={u:m.u,h};
    }
    const intersect=arr=>[Math.max(...arr.map(a=>a[0])),Math.min(...arr.map(a=>a[1]))];
    const [first,last]=intersect(ranges),[midFirst,midLast]=intersect(ranges.slice(0,3));
    return {first:isFinite(first)?first:null,last:isFinite(last)?last:null,width:Math.max(0,last-first),
      midFirst:isFinite(midFirst)?midFirst:null,midLast:isFinite(midLast)?midLast:null,midWidth:Math.max(0,midLast-midFirst),
      meanHeight:height/Math.max(1,count),area,low,visible:count/(n+1)};
  });
  const common=(a,b)=>Math.max(0,Math.min(...face.map(f=>f[b]??-Infinity))-Math.max(...face.map(f=>f[a]??Infinity)));
  return {dx,dy,staff:[staff.u,staff.v],face,common:common('first','last'),commonMid:common('midFirst','midLast'),
    totalArea:face.reduce((z,f)=>z+f.area,0),minWidth:Math.min(...face.map(f=>f.width)),
    summedWidth:face.reduce((z,f)=>z+f.width,0)};
}
const short=r=>[r.dx,r.dy,...r.staff.map(Math.round),...[r.common,r.commonMid,r.minWidth,r.summedWidth,r.totalArea].map(Math.round),
  r.face.map(f=>[Math.round(f.width),+f.meanHeight.toFixed(1),Math.round(f.low)])];
if(require.main===module){
  for(const [x,y] of [[0,0],[-.74,-1.38],[-.3,-.6],[-.2,-.4],[-.15,-.3],[-.1,-.2],[-.08,-.15],
                      [-.14,-.38],[-.03,-.21],[-.2,-.23],[-1.5,-.1],[0,-.20]]){
    console.log(JSON.stringify(short(inspect(x,y,dock,700))));
  }
}
module.exports={inspect,dock,shelf,short};
