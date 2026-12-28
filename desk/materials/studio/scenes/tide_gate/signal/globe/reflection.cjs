'use strict';
// A separate consistency check. A chief ray is not a sampled light path weight.
const fs=require('node:fs');
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {read}=require('../../../trial/surfaces.cjs');
const {digest,json,mean,defaultRoot}=require('./frames.cjs');
const label=['neither','outer','inner','both'];
function stats(rows) {
  function one(values) {
    return {n:values.length,red:mean(values.map(p=>p[5]))};
  }
  const warm=rows.filter(p=>p[2]);
  const flags=Object.fromEntries(label.map((name,i)=>[name,one(rows.filter(p=>p[3]+2*p[4]===i))]));
  return {warm:one(warm),anyPath:warm.filter(p=>p[3]||p[4]).length,
    outer:warm.filter(p=>p[3]).length,inner:warm.filter(p=>p[4]).length,
    both:warm.filter(p=>p[3]&&p[4]).length,entireWindow:flags};
}
function run() {
  const args=process.argv.slice(2).filter(a=>a!=='--archive');
  const root=resolve(args[0]||defaultRoot),model=resolve(args[1]||'D:/Constellate-render-cache/TideGate/joint/model-3');
  const destination=process.argv.includes('--archive')?__dirname:root;
  const r=json(join(destination,'readings.json'));
  const check=json(join(destination,'provenance.json')).night;
  const survey=json(join(root,'rays/mirror.json'));
  assert.equal(survey.worker,digest(join(__dirname,'reflection.py')));
  assert.equal(survey.fixture,digest(join(__dirname,'lock.json')));
  assert.deepEqual(survey.device,r.audit.device);
  assert.equal(check.receipt,digest(join(model,'night.json')));
  const ref=json(join(model,'night.json'));
  const slate=r.circuits['night-old-on-1-slate'];
  const sizes={1024:{file:join(model,'night-Pilot.exr'),hash:ref.files['night-Pilot.exr'],
      box:[0,0,1024,576],reference:check.fields.Pilot.warm[0],source:'Pilot'},
    2048:{file:join(root,'circuits','slate','night-old-on-1.exr'),hash:slate.files['night-old-on-1.exr'],
      box:slate.box,reference:slate.regions.warm.combined[0],source:'Combined, black ivory'}};
  survey.columns.push('red');
  for(const [w,zone] of Object.entries(survey.grids)) {
    const {file,hash,box,reference,source}=sizes[w];
    assert.equal(digest(file),hash);
    const [x0,y0,width,height]=box;
    const red=read(file,width,height)['Linear.R'];
    for(const row of zone.rows) {
      const [x,y]=row;
      row.push(red[x-x0+width*(y-y0)]);
    }
    const result=stats(zone.rows);
    assert(Math.abs(result.warm.red-reference)<2e-7);
    console.log(w,source,result);
    Object.assign(zone,{hash,source,result});
  }
  fs.writeFileSync(join(destination,'mirror.json'),JSON.stringify(survey)+'\n');
}
if(require.main===module) run();
module.exports={stats};
