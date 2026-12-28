'use strict';
// A separate geometric prediction. Millimetres locally, pixels on a 1024 px gate.
// Two smooth, concentric spherical interfaces. No spectral filter or scattering.
const {hypot,cos,sin,PI}=Math;
const length=v=>hypot(...v);
const scale=(v,s)=>v.map(x=>x*s);
const add=(a,b)=>a.map((x,i)=>x+b[i]);
const sub=(a,b)=>a.map((x,i)=>x-b[i]);
const unit=v=>scale(v,1/length(v));
const dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const E=[0,-hypot(980,3150),-385], O=[0,-48,0];
const tri=(a,b,c)=>{
  const u=sub(b,a),v=sub(c,a);
  return .5*length(u.map((_,i)=>u[(i+1)%3]*v[(i+2)%3]-v[(i+1)%3]*u[(i+2)%3]));
};
function transmit(p,d,r,eta) {
  const a=dot(p,d);
  const x=add(p,scale(d,-a-Math.sqrt(a*a-dot(p,p)+r*r)));
  const n=unit(x),c=-dot(n,d);
  return [x,unit(add(scale(d,eta),scale(n,eta*c-Math.sqrt(1-eta*eta*(1-c*c)))))];
}
function aim(t) {
  const axis=unit(scale(E,-1));
  const across=unit(sub(t,scale(axis,dot(t,axis))));
  let lo=0,hi=.04,d;
  for(let i=0;i<42;i++) {
    const m=.5*(lo+hi);
    d=add(scale(axis,cos(m)),scale(across,sin(m)));
    const [x,y]=transmit(E,d,398,1/1.52);
    const [z,w]=transmit(x,y,382,1.52);
    const hit=add(z,scale(w,(t[1]-z[1])/w[1]));
    if(dot(sub(hit,t),across)>0) hi=m;
    else lo=m;
  }
  return d;
}
function gate([u,v,z]) {
  const s=980/-E[1],c=3150/-E[1];
  const x=c*u-s*v,y=s*u+c*v,tilt=.012;
  const f=(1024*32/36)/(y+tilt*z);
  return [512+f*hypot(1,tilt)*x,288-f*(z-y*tilt)];
}
function forecast(radius) {
  const ring=[];
  for(let i=0;i<16;i++){
    const r=[149*.445,57*.72,124*.445,57*.72,146*.445,57*.72,124*.445,57*.72][i%8]*.36;
    const a=PI*i/8;
    ring.push([radius*cos(a),O[1]+(i%2?12.5:6)*radius/r,radius*sin(a)]);
  }
  const screen=ring.map(p=>gate(aim(p)));
  const area=ring.reduce((s,p,i)=>s+tri(O,p,ring[(i+1)%16]),0);
  const projected=screen.reduce((s,[x,y],i)=>{
    const [a,b]=screen[(i+1)%16];
    return s+(y*a-x*b)*.5;
  },0);
  const extent=[0,1].map(c=>Math.max(...screen.map(p=>p[c]))-Math.min(...screen.map(p=>p[c])));
  return {radius,area,projected,extent,halfFrameArea:projected/4};
}
function study() {
  return {bare:gate(unit(sub(O,E))),wall:gate(aim(O)),small:forecast(5),broad:forecast(8)};
}
if(require.main===module) console.log(study());
module.exports={study};
