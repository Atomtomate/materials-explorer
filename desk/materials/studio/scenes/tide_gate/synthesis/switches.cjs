'use strict';
// node switches.cjs .../model-2/night.json .../model-2/night-unlit.json .../layers/night-unlit.json
// Recheck raw EXRs. Include the coordinator's print comparison separately.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {inspect,planes,weights,round,digest} = require('./groups.cjs');
const json = file => JSON.parse(fs.readFileSync(file,'utf8'));

function held(a,b) {
  for(const key of ['mood','view','camera','device','version','size','seed','samples',
                    'volumeBounces','exposure','clampIndirect','natural','source','lightgroups']) {
    assert(a[key]!=null && b[key]!=null,key);
    assert.deepEqual(a[key],b[key],key+' changed');
  }
  assert.deepEqual(Object.keys(a.lights).sort(),Object.keys(b.lights).sort());
  assert(Object.values(a.lights).length && Object.values(a.lights).every(v=>v===true));
  assert(Object.values(b.lights).every(v=>v===false));
  const parts = structuredClone(a.parts);
  // Only illumination fields may change in this pair.
  parts.signal.active=false;
  parts.signal.rearStrength=0;
  parts.fluids.pilot=false;
  parts.city.watch=false;
  parts.ferry.lit=false;
  for(const v of Object.values(parts.port.lights)) v.watts=v.emission=0;
  parts.frame.readingLamp=false;
  assert.deepEqual(parts,b.parts,'Check non-light changes');
}

function region(planes,[w,h],[l,t,r,b]) {
  const sums=[0,0,0];
  let n=0, abs=0;
  for(let y=Math.floor(h*t);y<Math.floor(h*b);y++) {
    for(let x=Math.floor(w*l);x<Math.floor(w*r);x++) {
      const i=y*w+x;
      const yy=planes.map(p=>weights[0]*p[0][i]+weights[1]*p[1][i]+weights[2]*p[2][i]);
      for(let j=0;j<3;j++) sums[j]+=yy[j];
      abs+=Math.abs(yy[1]-yy[2]);
      n++;
    }
  }
  assert(n && sums.every(Number.isFinite));
  const [lit,natural,off]=sums.map(s=>s/n);
  return {pixels:n,litY:round(lit),naturalPassY:round(natural),offY:round(off),
          signedY:round(natural-off),absoluteY:round(abs/n),changeY:round(lit-off)};
}

function compare(lit,off,validation) {
  const a=json(lit),b=json(off),v=json(validation);
  held(a,b);
  const x=inspect(lit),y=inspect(off);
  assert.equal(v.control,y.tag);
  assert.deepEqual(v.lamps,[]);
  assert.deepEqual(v.size,x.size,'Print must be full size for this test');
  const raw=[planes(lit,a,x.tag),planes(lit,a,x.tag+'-Natural'),planes(off,b,y.tag)];
  const areas=Object.fromEntries(Object.entries(v.regions).map(([k,rect])=>[k,region(raw,a.size,rect)]));
  return {mood:a.mood,version:a.version,size:a.size,samples:a.samples,seed:a.seed,
          sourceCount:Object.keys(a.source).length,receipts:[x.receipt,y.receipt,digest(validation)],
          disabled:Object.keys(b.lights),offGroups:y.meanY,
          definition:'Mean raw Y. Signed error is Natural in lit minus actual off. Absolute takes the magnitude per pixel. Change is Combined lit minus Combined off.',
          areas,regions:v.regions,displayCodeErrors:v.displayCodeErrors};
}
if(require.main===module) console.log(JSON.stringify(compare(...process.argv.slice(2)),null,2));
module.exports={held,region,compare};
