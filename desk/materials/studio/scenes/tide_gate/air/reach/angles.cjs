'use strict';
// A single-direction HG crossover test. This is a geometric bound on
// possible directions, before shutter visibility, density or light energy.
const assert=require('node:assert/strict');
const deg=180/Math.PI;
const g0=.68,g1=.87;
const hg=(g,mu)=>(1-g*g)/(1+g*g-2*g*mu)**1.5;
const k=((1-g1*g1)/(1-g0*g0))**(2/3);
const muStar=(1+g1*g1-k*(1+g0*g0))/(2*(g1-k*g0));
const cross=deg*Math.acos(muStar);
const dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
const unit=p=>p.map(t=>t/Math.hypot(...p));
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;

function check(paths,dayAngle=.59){
  assert(Math.abs(hg(g0,muStar)-hg(g1,muStar))<1e-10);
  const out={g:[g0,g1],k,muStar,angle:cross,hull:{},probes:{}};
  const {azimuth,elevation,angle}=paths.key;
  assert.deepEqual([azimuth,elevation,angle],[22.5,8.2,.65]);
  // Proposed sun directions are only a sensitivity calculation. Neither
  // changes any render, mask, fitted hardware or previous angular test.
  const proposals=[['newAzimuth',21,8.2,.65],['lowerKey',21,6.8,.65]];
  const direction=(a,e)=>[Math.sin(a/deg)*Math.cos(e/deg),
                       Math.cos(a/deg)*Math.cos(e/deg),Math.sin(e/deg)];
  const e=elevation/deg;
  for(const id of ['hull','hullEnamel','cabin','buoy2-white','buoy3-white']){
    const sight=unit(paths.contacts[id].target.map((v,i)=>v-paths.camera[0][i]));
    const azi=deg*Math.atan2(sight[0],sight[1]),el=Math.asin(sight[2]);
    const cosine=(muStar-Math.sin(e)*Math.sin(el))/(Math.cos(el)*Math.cos(e));
    assert(Math.abs(cosine)<=1);
    const gap=deg*Math.acos(cosine);
    const p=out.probes[id]={azimuth:azi,elevation:deg*el,
      higherWithinAt8_2:[azi-gap,azi+gap]};
    for(const light of ['day','dawn']){
      const theta=paths.integrals.original.angular[id][light].angle;
      p[light]={theta,factors:[g0,g1].map(g=>hg(g,Math.cos(theta/deg)))};
    }
    for(const [name,a,e] of proposals){
      const mu=dot(sight,direction(a,e));
      p[name]={theta:deg*Math.acos(mu),factors:[g0,g1].map(g=>hg(g,mu))};
    }
  }
  const focal=1536*32/36,slope=.012;
  for(const [name,az0,el0,diameter] of [['dawn',azimuth,elevation,angle],
                           ['earlierBearing',25,8.2,.65],['day',38,37,dayAngle],...proposals]){
    const a=az0/deg,b=el0/deg;
    const sun=[Math.sin(a)*Math.cos(b),Math.cos(a)*Math.cos(b),Math.sin(b)];
    const broad=[],focused=[],angles=[];
    for(const [y,l,r] of paths.mask.scanlines)for(let x=l;x<r;x++){
      const v=432-y-.5;
      const ray=unit([(x+.5-768)*Math.hypot(1,slope),focal-slope*v,v+slope*focal]);
      const mu=dot(ray,sun);
      angles.push(deg*Math.acos(mu));
      broad.push(hg(g0,mu));
      focused.push(hg(g1,mu));
    }
    const n=angles.length;
    const higher=angles.filter(t=>t+diameter/2<cross).length;
    const lower=angles.filter(t=>t-diameter/2>cross).length;
    out.hull[name]={azimuth:az0,elevation:el0,diameter,n,higher,lower,
      straddling:n-higher-lower,higherOnAxis:angles.filter(v=>v<cross).length,
      range:[Math.min(...angles),Math.max(...angles)],meanFactors:[mean(broad),mean(focused)]};
  }
  return out;
}
module.exports=check;
if(require.main===module)console.log(JSON.stringify(check(require('./rays.json')),null,2));
