'use strict';
// Run from Studio after renderer setup. No flag checks the actual Blender
// geometry. --render also makes three edited pictures and tests exact replays.
const assert=require('node:assert/strict');
const path=require('node:path');
const P=require('../../library/placement/engine.js');
const I=require('../../library/scenes/engine.js');
const S=require('../../library/station/engine.js');
const R=require('../placement-renderer.cjs');
const {work,write}=require('../store.cjs');

const cases=[
  ['cuff','bench','high','right',-8,5],
  ['station','bench','raised','platform',8,2],
  ['station','rail','raised','design',0,4]
];
const options={width:720};

function edit([host,support,camera,light,lateralMm,level]){
  const engine=host==='cuff'?I:S;
  const design=engine.create({
    'gauge.construction':level,'gauge.reading':level===2?78:35,'gauge.label':'RADIO',
    'scene.view':'gauge','scene.yawDeg':6,'materials.alloy':'nickel',
    ...(host==='station'?{'lamp.lens':'ruby'}:{})
  },['materials.alloy','gauge.reading']);
  return P.create(design,{support,camera,light,lateralMm});
}

async function measure(spec){
  const before=JSON.stringify(spec);
  const a=P.resolve(spec);
  const report=await R.check(spec,options);
  assert.equal(report.source,'native');
  assert.equal(report.seed,a.assembly.seed);
  assert.deepEqual(report.transform,spec.transform);
  assert.deepEqual(report.assemblyCamera,spec.design.camera);
  assert.equal(report.contextCamera.yawDeg,a.cameraPlan.yawDeg);
  assert.equal(report.contextCamera.elevationDeg,a.cameraPlan.elevationDeg);
  assert.equal(report.contextCamera.spanAtTargetMm,a.cameraPlan.spanAtTargetMm);
  assert.equal(report.reading,spec.design.values['gauge.reading']);
  const [x,y,w,h]=report.boundsPx;
  assert(x>0 && y>0 && x+w<report.width && y+h<report.height);
  assert.deepEqual(report.mountsMm.gauge,a.host==='cuff'?[a.lateralMm,-6,0]:[a.lateralMm-24,3,0]);
  if(a.host==='station')assert.deepEqual(report.mountsMm.lamp,[a.lateralMm+39,3,0]);
  if(spec.support==='bench'){
    assert(report.benchClearance.lowerBoundMm>0);
    assert(report.benchClearance.objects>0);
  }
  assert.equal(report.contacts.length,a.support==='bench'&&a.host==='station'?2:4);
  const error=Math.max(...report.contacts.flatMap(c=>[c.seatDistanceMm,c.strapDistanceMm??c.panelDistanceMm]));
  assert(error<=.005);
  assert.equal(JSON.stringify(spec),before);
  console.log(a.host,a.support,a.camera,a.light,a.lateralMm+'mm',report.contacts.length+' seats',
    error.toFixed(6)+'mm max error',report.assembly.vertices+' vertices',
    report.benchClearance?'bench clearance ≥'+report.benchClearance.lowerBoundMm.toFixed(2)+'mm':'');
  return report;
}

async function main(args){
  assert(args.length===0||args.length===1&&args[0]==='--render','Use node composer/qa/placement-native.cjs [--render]');
  // Exercise cancellation inside the process. The next check requires that
  // both the child and its shared Cycles lease were released.
  const controller=new AbortController();
  await assert.rejects(R.check(edit(cases[0]),options,controller.signal,
    progress=>{if(progress>=6)controller.abort();}),{name:'AbortError'});
  for(const {host,support} of P.list()){
    const doc=P.create(P.example(host),{support});
    const measured=await measure(doc);
    const ready=(await R.frame(doc,options)).receipt.report;
    assert.equal(ready.source,'bundled');
    for(const key of ['meshDigest','pieces','vertices'])
      assert.equal(measured.assembly[key],ready.assembly[key],key);
    assert.deepEqual(measured.contacts,ready.contacts);
    assert.deepEqual(measured.mountsMm,ready.mountsMm);
  }
  const sparse=P.create(I.create({'scene.host':'cuff','gauge.construction':1,'gauge.reading':100}),
    {camera:'low',light:'left',lateralMm:8});
  const plain=await measure(sparse);
  assert(plain.assembly.gaugeContacts>0);
  for(const item of cases){
    const doc=edit(item);
    assert.equal(P.preview(doc),null);
    const report=await measure(doc);
    if(!args.length)continue;
    const frame=await R.frame(doc,options);
    assert.deepEqual(frame.receipt.report,report);
    const replay=P.parse(JSON.stringify(doc));
    const repeated=await R.frame(replay,options);
    assert(repeated.receipt.cached && repeated.data.equals(frame.data));
    assert.deepEqual(repeated.receipt.report,report);
    const stem=path.join(work,'placement-m9',item[0]+'-'+item[1]);
    write(stem+'.webp',frame.data);
    write(stem+'.json',JSON.stringify(report,null,2)+'\n');
    write(stem+'.placement.json',JSON.stringify(doc,null,2)+'\n');
    console.log(item[0],item[1],frame.receipt.sha256,frame.receipt.cached?'verified cache':'rendered');
  }
  console.log('Verified native placement, source geometry, cancellation and all three supported fits.');
}
main(process.argv.slice(2)).catch(error=>{console.error(error);process.exitCode=1;});
