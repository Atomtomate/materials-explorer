'use strict';
// A single horizontal section of the cylindrical reader. Millimetres.
// Trace the four interfaces explicitly, for the filled and empty parts of a tube.
const path=require('node:path');
const assert=require('node:assert/strict');
const {round,digest}=require('./groups.cjs');
const glass=1.473;
const tubes={oil:[247,-290,32,28,1.46945],aqua:[161,-287,21,18,1.33299]};
const radians=a=>a*Math.PI/180;
function trace(x,y,R,r,inside,side,b){
  const ex=side?178+3020*Math.sin(radians(side)):0;
  const ey=side?-275-3020*Math.cos(radians(side)):-Math.hypot(980,3150);
  const a=Math.atan2(x-ex,y-ey)+Math.asin(b/Math.hypot(x-ex,y-ey));
  let u=Math.sin(a),v=Math.cos(a);
  const h=Math.sqrt(R*R-b*b);
  let px=b*v-h*u,py=-b*u-h*v;
  let s=1,p=1;
  for(const [radius,inward,eta1,eta2] of [[R,true,1,glass],[r,true,glass,inside],
                                         [r,false,inside,glass],[R,false,glass,1]]){
    const jump=-(px*u+py*v),offset=px*v-py*u;
    const t=jump+(inward?-1:1)*Math.sqrt(radius*radius-offset*offset);
    assert(t>=-1e-8);
    px+=t*u;py+=t*v;
    const sign=(inward?1:-1)/radius;
    const nx=px*sign,ny=py*sign,ci=-(u*nx+v*ny),eta=eta1/eta2;
    const d=1-eta*eta*(1-ci*ci);
    if(d<0)return null; // No direct path through the bore. Reflected branches not traced.
    const ct=Math.sqrt(d);
    s*=1-((eta1*ci-eta2*ct)/(eta1*ci+eta2*ct))**2;
    p*=1-((eta1*ct-eta2*ci)/(eta1*ct+eta2*ci))**2;
    u=eta*u+(eta*ci-ct)*nx;v=eta*v+(eta*ci-ct)*ny;
    assert(Math.abs(u*u+v*v-1)<1e-8 && Math.abs(eta2*(px*v-py*u)-b)<1e-7);
  }
  const near=R+3.5,half=R-3.5;
  const flat=depth=>v>0 && Math.abs(px+u*(depth-py)/v)<half;
  const t=-(px*u+py*v)+Math.sqrt(near*near-(px*v-py*u)**2);
  const angle=Math.abs(Math.atan2(px+t*u,py+t*v));
  return {weight:(s+p)/2,hits:[flat(-242.25-y),flat(near),angle<half/near,angle<radians(51)]};
}
function sweep(order){
  const result={};
  for(const [key,[x,y,R,r,n]] of Object.entries(tubes))for(const side of [-30,0,30]){
    const record=result[key+' '+(side>=0?'+':'')+side]={};
    for(const [kind,index] of [['liquid',n],['gas',1]]){
      const count=[0,0,0,0],power=[0,0,0,0];let missing=0;
      for(let j=0;j<order;j++){
        const ray=trace(x,y,R,r,index,side,R*(2*(j+.5)/order-1));
        if(!ray){missing++;continue;}
        ray.hits.forEach((on,k)=>{if(on){count[k]++;power[k]+=ray.weight;}});
      }
      record[kind]={internalReflection:missing/order,
        coverage:count.map(c=>round(c/order)),firstPass:power.map(c=>round(c/order))};
    }
  }
  return result;
}
function inspect(){
  const n=20000,views=sweep(n),check=sweep(4*n);
  let maxDrift=0;
  for(const [k,v] of Object.entries(views))for(const region of ['liquid','gas'])
    for(const stat of ['coverage','firstPass'])for(const [i,t] of v[region][stat].entries())
      maxDrift=Math.max(maxDrift,Math.abs(t-check[k][region][stat][i]));
  return {inputs:Object.fromEntries(['module.py','intercepts.py','candidate.py']
      .map(file=>[file,digest(path.resolve(__dirname,'../fluids',file))])),
    n,checkOrder:4*n,maxDrift:round(maxDrift),glass,tubes,
    columns:['stock','near_flat','equal_length_arc','candidate'],views};
}
if(require.main===module)console.log(JSON.stringify(inspect(),null,2));
module.exports={trace,sweep,inspect};
