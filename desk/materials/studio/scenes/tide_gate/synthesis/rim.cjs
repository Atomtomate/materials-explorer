'use strict';
// node rim.cjs .../glass/proof
// Reproject the frontal annulus by ray distance to the globe in world space.
// This is an influence calculation on absolute Y differences, not a denoiser.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes,weights,round}=require('./groups.cjs');

function measure(dir) {
  function frame(tag) {
    const file=path.join(dir,tag+'.json');
    const m=JSON.parse(fs.readFileSync(file,'utf8'));
    assert.equal(m.case,tag);
    const p=planes(file,{files:m.hashes,size:[m.width,m.width]},tag);
    const y=Float64Array.from(p[0],(v,i)=>weights[0]*v+weights[1]*p[1][i]+weights[2]*p[2][i]);
    return {m,y,receipt:digest(file)};
  }
  const a=frame('control'), b=frame('cut');
  for(const key of ['device','version','width','samples','seed','camera']) assert.deepEqual(a.m[key],b.m[key]);
  for(const key of ['module.py','study.py']) assert.equal(a.m.hashes[key],b.m.hashes[key]);
  const {cuts:from,state:s0,...first}=a.m.shell,{cuts:to,state:s1,...second}=b.m.shell;
  assert.deepEqual(first,second);
  assert.deepEqual([from,to],[0,24]);
  const {width:w, camera:{angle,shift,sensor}}=a.m;
  assert.equal(angle,0);
  const [X,Y,Z]=first.centre.map((x,i)=>x-[0,-3.4,1.64][i]);
  const h=Math.hypot(1,.012);
  const values=[];
  for(let i=0;i<w*w;i++) {
    // Camera points down +Y with slope .012. |centre x ray| / |ray| is
    // the shortest distance from the optical centre of the shell to each ray.
    const u=((i%w+.5)/w-.5+shift[0])*sensor/32;
    const v=(.5-(Math.floor(i/w)+.5)/w+shift[1])*sensor/32;
    const y=(1-.012*v)/h, z=(.012+v)/h;
    const d=Math.hypot(Y*z-Z*y,Z*u-X*z,X*y-Y*u)/Math.hypot(u,y,z);
    if(d>.31 && d<.38) values.push(Math.abs(a.y[i]-b.y[i]));
  }
  values.sort((a,b)=>a-b);
  const total=v=>v.reduce((sum,n)=>sum+n,0), sum=total(values), n=values.length;
  assert(Number.isFinite(sum) && n>100);
  return {receipts:[a.receipt,b.receipt],width:w,seed:a.m.seed,samples:a.m.samples,
          pixels:n,mean:round(sum/n),median:round(values[Math.floor(n/2)]),
          p95:round(values[Math.floor(n*.95)]),over01:round(values.filter(v=>v>.1).length/n),
          tail:[1,5,20,100].map(count=>({count,shareOfSum:round(total(values.slice(-count))/sum),
                                       meanRemainder:round(total(values.slice(0,-count))/(n-count))}))};
}
if(require.main===module) console.log(JSON.stringify(measure(process.argv[2]),null,2));
module.exports={measure};
