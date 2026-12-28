'use strict';
// node scenes/tide_gate/synthesis/scope.cjs PATH_TO_REACH
// Split the change of a nonlinear paint contrast into two numerical terms.
const path=require('node:path'),assert=require('node:assert/strict');
const meter=require('../air/reach/meter.cjs'),rays=require('../air/reach/rays.json');
const {round}=require('./groups.cjs');
const C=(white,blue)=>(white-blue)/(white+blue);
function split(a,b){
  const before=C(a.white,a.blue),after=C(b.white,b.blue);
  const wFirst=C(b.white,a.blue),bFirst=C(a.white,b.blue);
  const white=((wFirst-before)+(after-bFirst))/2;
  const blue=((bFirst-before)+(after-wFirst))/2;
  assert(Math.abs(white+blue-(after-before))<1e-12);
  return {before,after,change:after-before,white,blue};
}
async function inspect(dir){
  const results=[];
  for(const seed of [1827,3929]){
    const f={},rows={};
    for(const slot of ['open','original','wind']){
      const id='day-'+slot+'-scope-off-'+seed+'-24';
      const frame=meter.load(path.join(dir,'final'),id);
      const label=slot==='wind'?'wall':slot;
      f[label]=frame;
      const m=frame.meta;
      for(const key of ['rect','gate','samples','seed','mood','solar','sunAngle','neighbours','device','version','ev','volumeBounces'])
        assert.deepEqual(m[key],f.open.meta[key],key);
      assert.equal(m.gate[0],6144);
      assert(!Object.values(m.lights).some(Boolean));
      assert.equal(m.state,label);
      if(label!=='open')assert.equal(m.variant,rays.integrals[label].source);
      const raw=meter.stripes(frame).far;
      const fine=meter.stripes(meter.reduce4(frame)).far;
      const print=(await meter.display(frame,frame.png)).far;
      assert.deepEqual([raw.white.n,raw.blue.n],[60,60]);
      const row={receipt:m.receipt,raw:{white:raw.white.mean,blue:raw.blue.mean,blocks:raw.blocks},
        reduced:{white:fine.white.mean,blue:fine.blue.mean},display:print.mean};
      if(label!=='open')row.transmission=meter.survival(frame,f.open,rays).far;
      rows[label]=row;
    }
    const {original,wall}=rows;
    const raw=split(original.raw,wall.raw),reduced=split(original.reduced,wall.reduced);
    results.push({seed,rows,raw,reduced,display:wall.display-original.display});
  }
  return JSON.parse(JSON.stringify(results,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect,split};
