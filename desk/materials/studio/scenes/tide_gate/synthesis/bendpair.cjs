'use strict';
// node scenes/tide_gate/synthesis/bendpair.cjs PATH_TO_JOINT
// Compare the earlier and later assemblies under one water treatment, then exchange the treatment.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {digest,planes,weights}=require('./groups.cjs');
const glint=require('./glint.cjs');
const {masks}=require('../bench/angle.cjs');

const sum=v=>v.reduce((s,n)=>s+n,0);
function inspect(joint){
  const files=['model-12/dawn','model-13/dawn-chord','model-13/dawn'].map(k=>path.join(joint,k+'.json'));
  const r=files.map(f=>JSON.parse(fs.readFileSync(f)));
  const [early,late,bent]=r;
  const fixed=['mood','view','camera','lights','device','version','size','seed','samples',
    'volumeBounces','exposure','clampIndirect','natural','lightgroups'];
  for(const name of fixed)for(const other of [late,bent])assert.deepEqual(early[name],other[name],name);
  assert.deepEqual(early.size,[1024,576]);
  for(const k of Object.keys(bent))if(!['parts','source','files','wallIncludingQueue'].includes(k))
    assert.deepEqual(late[k],bent[k]);
  for(const k of Object.keys(bent.parts))if(!['bent','focusing','water'].includes(k))
    assert.deepEqual(late.parts[k],bent.parts[k]);
  assert.deepEqual({...bent.parts.water,shadowApproximation:true},late.parts.water);
  assert.equal(bent.parts.water.shadowApproximation,false);
  const {'bent.py':extra,...unchanged}=bent.source;
  assert.deepEqual(unchanged,late.source);
  assert.equal(digest(path.join(__dirname,'../bent.py')),extra);
  const modes=r.map(p=>p.parts.focusing.mode);
  assert.deepEqual(modes,['chord','chord','ripple']);
  const indices=r.map(p=>Object.fromEntries(masks(p).rows.map(field=>[field.key,field.indices])));
  for(const v of indices.slice(1))assert.deepEqual(indices[0],v);
  const at=indices[0];
  const outputs=[...require('./inlet-12.json'),...require('./inlet-13.json')];
  const report=files.map((f,i)=>{
    const rec=r[i],reference=outputs.find(t=>t.receipt===digest(f));
    assert(reference);
    const streak=glint.inspect(f);
    const [red,green,blue]=planes(f,rec,path.basename(f,'.json')+'-Natural');
    const moments={};
    for(const [key,ids] of Object.entries(at)){
      const y=ids.map(t=>red[t]*weights[0]+green[t]*weights[1]+blue[t]*weights[2]).sort((a,b)=>a-b);
      const n=y.length;
      moments[key]={n,mean:sum(y)/n,median:(y[Math.floor(n/2)]+y[Math.floor((n-1)/2)])/2,
        trimmed:sum(y.slice(0,Math.floor(.95*n)))/Math.floor(.95*n)};
    }
    assert.equal(streak.mean,reference.meanY.Natural);
    return {receipt:reference.receipt,mean:streak.mean,median:streak.median,box:streak.regions.main,moments};
  });
  const a=report[0].mean,b=report[1].mean,c=report[2].mean;
  return {modes,extra,report,assemblyChange:b-a,waterChange:c-b,waterShare:(c-b)/(c-a)};
}
module.exports={inspect};
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
