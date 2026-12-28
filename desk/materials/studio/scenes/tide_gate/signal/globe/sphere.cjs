'use strict';
// Reference solution for a smooth concentric wall and two far-side sites.
// The radial invariant n r sin(i) gives the angular span of each straight leg.
// Only the locked camera, C, the design radii and the old mark coordinates enter.
const assert=require('node:assert/strict');
const {sqrt,asin,acos,cos,sin,PI,hypot}=Math;
const dot=(a,b)=>a.reduce((s,n,i)=>s+n*b[i],0);
const norm=a=>a.map(c=>c/hypot(...a));
const v=(a,s,b,t)=>a.map((x,i)=>x*s+b[i]*t);
const scale=32*2048/36;
const heading=Math.atan2(.98,3.15);
const eye=[0,-hypot(.98,3.15),1.64-2.025];
const er=norm(eye), radius=hypot(...eye);
const forward=norm([0,1,.012]),up=norm([0,-.012,1]);
function project([u,v,z]) {
  const d=[u*cos(heading)-v*sin(heading),u*sin(heading)+v*cos(heading),z];
  const f=scale/dot(d,forward);
  return [1024+f*d[0],576-f*dot(d,up)];
}
function solve(target,n=1.52) {
  const inner=.382,outer=.398;
  const r=hypot(...target),q=dot(er,target);
  assert(q<0 && r<inner && n>=1);
  const tangent=norm(v(target,1,er,-q));
  const beta=acos(q/r);
  // External approach, shell, then a point past closest approach in the cavity.
  const phi=b=>asin(b/outer)-asin(b/radius) + asin(b/(n*inner))-asin(b/(n*outer))
                  + PI-asin(b/r)-asin(b/inner);
  let lo=0,hi=r;
  assert(phi(lo)>=beta&&beta>phi(hi));
  for (let k=0;k<64;k++) {
    const m=(lo+hi)/2;
    if(phi(m)>beta) lo=m;
    else hi=m;
  }
  const b=(lo+hi)/2;
  const d=v(er,-sqrt(1-(b/radius)**2),tangent,b/radius);
  const pixel=project(d),bare=project(v(target,1,eye,-1));
  return {pixel,bare,shift:v(pixel,1,bare,-1),incidenceDeg:asin(b/outer)*180/PI,
      pathMm:1000*(sqrt(outer**2-(b/n)**2)-sqrt(inner**2-(b/n)**2))};
}
function targets() {
  const result={};
  for (const [site,x] of [['near',-.174],['far',-.224]]) {
    const t=[x,.121,0];
    assert(hypot(...solve(t,1).shift)<1e-8);
    result[site]=solve(t);
  }
  return result;
}
module.exports={targets};
if(require.main===module) console.log(targets());
