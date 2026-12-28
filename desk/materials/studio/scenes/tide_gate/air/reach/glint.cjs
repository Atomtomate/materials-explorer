'use strict';
// Approximate a 32-sided smooth drum by its ideal frustum. The real
// material, subpixel integration and shading normals remain Cycles' job.
const assert=require('node:assert/strict');
const spec=require('./windows.json');
const deg=180/Math.PI;
const unit=v=>v.map(t=>t/Math.hypot(...v));
const dot=(a,b)=>a.reduce((s,n,i)=>s+n*b[i],0);
const mean=a=>a.reduce((s,n)=>s+n)/a.length;
// Frozen port.py / float_lantern. Heights and radii at both ends.
const profile={white:[.368,.483,.383,.339],blue:[.483,.706,.339,.237]};

function estimate(colour,uv,sun,centre=spec.buoys[0]){
  const [z0,z1,r0,r1]=profile[colour],beta=(r0-r1)/(z1-z0);
  const x=uv[0]-768,v=432-uv[1],f=1536*32/36,s=.012;
  const ray=unit([x*Math.hypot(1,s),f-s*v,v+s*f]);
  const e=[-centre[0],-3.4-centre[1],1.64];
  const r=r0-beta*(e[2]-z0);
  const a=ray[0]**2+ray[1]**2-(beta*ray[2])**2;
  const b=e[0]*ray[0]+e[1]*ray[1]+r*beta*ray[2];
  const c=e[0]**2+e[1]**2-r*r;
  const t=(-b-Math.sqrt(b*b-a*c))/a;
  const p=e.map((v,i)=>v+t*ray[i]);
  assert(p[2]>z0 && p[2]<z1);
  const localRadius=Math.hypot(p[0],p[1]);
  assert(Math.abs(localRadius-r0+beta*(p[2]-z0))<1e-8);
  const n=unit([p[0]/localRadius,p[1]/localRadius,beta]);
  const half=unit(sun.map((v,i)=>v-ray[i]));
  return deg*Math.acos(dot(n,half));
}

function measure(areas,source){
  const [a,e]=source.map(n=>n/deg);
  const sun=[Math.sin(a)*Math.cos(e),Math.cos(a)*Math.cos(e),Math.sin(e)];
  const out={};
  for(const band of ['white','blue']){
    const [l,t,r,b]=areas[band].box;
    const columns=[];
    for(let i=l;i<r;i++){
      const values=[];
      for(let j=t;j<b;j++)values.push(estimate(band,[i+.5,j+.5],sun));
      columns.push(mean(values));
    }
    out[band]=columns;
  }
  return out;
}

if(require.main===module){
  const frames=require('./metrics.json').frames;
  for (const [id,f] of Object.entries(frames)){
    if(f.meta.state!=='wall'||!f.hull||!f.meta.lights.Beam)continue;
    console.log(id);
    const angles=measure(f.stripes.near,f.meta.solar);
    const trim=a=>mean(a.slice(0,-2));
    const [w,b]=[f.nearColumns.white,f.nearColumns.blue];
    const rows=w.map((white,i)=>({column:i+1,white,blue:b[i],
      whiteAngle:angles.white[i],blueAngle:angles.blue[i]}));
    console.table(rows);
    console.log('Registered',f.stripes.near.mean,'without last two columns',
      (trim(w)-trim(b))/(trim(w)+trim(b)));
  }
}
module.exports=measure;
