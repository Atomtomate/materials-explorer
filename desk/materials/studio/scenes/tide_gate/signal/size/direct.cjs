'use strict';
// A separate projected solid angle for each of the 16 rear triangles.
// Same signed edge-integral convention as the isolated study (Kuge et al., Eq. 1).
const assert=require('node:assert/strict');
const {cos,sin,atan2,hypot,PI}=Math;
const rim=Array.from({length:16},(_,i)=>{
  const radius=[135,40,100,40][i%4];
  return [radius*cos(i*PI/8),radius*sin(i*PI/8)];
});
function half(x,side,h=116,z=0) {
  let total=0,area=0;
  for(let k=0;k<16;k++) {
    const a=rim[k],b=rim[(k+1)%16];
    if(side*(a[0]+b[0])<0) continue;
    area+=.5*(a[0]*b[1]-a[1]*b[0]);
    const v=[[0,0],a,b].map(([u,w])=>[u-x,w-z]);
    for(let i=0;i<3;i++) {
      const [u,w]=v[i],[s,t]=v[(i+1)%3];
      const cross=u*t-w*s,n=hypot(cross,h*(w-t),h*(s-u));
      total+=atan2(n,u*s+w*t+h*h)*cross/n;
    }
  }
  const F=total/(2*PI);
  return {F,areaMm2:area,blue:10*.488*F};
}
function targets() {
  const prior=require('../measurements.json').dawn.rows;
  const result={};
  for(const [k,x] of [['near',-174],['far',-224]]) {
    const west=half(x,-1),east=half(x,1);
    assert(Math.abs(west.areaMm2-east.areaMm2)<1e-8);
    assert(Math.abs(west.F+east.F-prior[k].centreF)<1e-7);
    const original=west.blue+east.blue,delta=.125*(west.blue-east.blue);
    result[k]={west,east,original,balanced:original+delta,delta};
  }
  return result;
}
module.exports={targets};
if(require.main===module) console.log(targets());
