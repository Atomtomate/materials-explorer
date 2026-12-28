'use strict';
// node scenes/tide_gate/synthesis/beam.cjs PATH_TO_REACH
// One-sided trims ask whether a few bright returns determine the ordering.
// They do not estimate the total flux. Retain the full group beside each trim.
const assert=require('node:assert/strict');
const path=require('node:path');
const meter=require('../air/reach/meter.cjs');
const rays=require('../air/reach/rays.json');
const {round}=require('./groups.cjs');
const mean=x=>x.reduce((a,b)=>a+b,0)/x.length;
function inspect(root){
  const out={};
  for(const mood of ['dawn','night']){
    const [on,off]=['on','off'].map(state=>
      meter.load(path.join(root,'final'),mood+'-wind-inlet-'+state+'-1827-24'));
    assert.equal(on.meta.state,'wall');assert.equal(on.meta.variant,rays.integrals.wall.source);
    assert.deepEqual(on.meta.lights,{...off.meta.lights,Beam:true});assert.equal(off.meta.lights.Beam,false);
    for(const k of ['mood','solar','variant','size','rect','seed','samples','ev','banks',
        'sunAngle','energy','volumeBounces','device','version'])assert.deepEqual(on.meta[k],off.meta[k],k);
    const pairs=meter.difference(on,off,['shaft','waterHit','darkAir'],rays.receiverMasks);
    const entry=out[mood]={on:on.meta.receipt,off:off.meta.receipt,variant:on.meta.variant,pairs,regions:{}};
    for(const [name,mask] of Object.entries(rays.receiverMasks)){
      const sample=[];
      for(const [y,x0,x1] of mask.scanlines)for(let x=x0;x<x1;x++){
        const i=on.w*(y-on.top)+x-on.left;
        assert.equal(off.beam[i],0);
        sample.push({x,y,group:on.beam[i],delta:on.signal[i]-off.signal[i]});
      }
      const n=sample.length;
      assert.equal(n,mask.pixels);
      const points=sample.sort((a,b)=>b.group-a.group);
      const avg=mean(points.map(v=>v.group));
      assert(Math.abs(avg-pairs[name].group)<1e-8);
      const trims=[0,1,Math.ceil(n*.05),Math.ceil(n*.10)].map(remove=>{
        const chosen=points.slice(remove);
        return {remove,group:mean(chosen.map(v=>v.group)),delta:mean(chosen.map(v=>v.delta))};
      });
      const above=[.0025,.005,.01].map(limit=>({limit,
        group:points.filter(v=>v.group>limit).length,delta:points.filter(v=>v.delta>limit).length}));
      entry.regions[name]={n,peak:points[0],trims,above};
    }
  }
  return JSON.parse(JSON.stringify(out,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect};
