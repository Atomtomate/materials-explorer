'use strict';
// This suite exercises the exact offline pictures without requiring bpy, the
// optional material maps, or a running Studio server.
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('sharp');
const home=path.resolve(__dirname,'../.work');
fs.mkdirSync(home,{recursive:true});
const temp=fs.mkdtempSync(path.join(home,'placement-'));
process.env.NOCTURNE_CACHE=temp;
process.env.NOCTURNE_PYTHON=path.join(temp,'no-runtime-required');
after(()=>{
  assert.equal(path.dirname(fs.realpathSync(temp)),fs.realpathSync(home));
  fs.rmSync(temp,{recursive:true,force:true,maxRetries:3});
});
const R=require('../placement-renderer.cjs');
const P=require('../../library/placement/engine.js');
const {artifact,root,sha}=require('../store.cjs');

const station=P.example('station'),cuff=P.example('cuff');
const enabled=P.create(station);
const bracelet=P.create(cuff);
const cases=[];
for(const support of ['bench','rail']){
  const place=support==='bench'?'window':'platform';
  for(const light of ['parlour','platform']){
    const source=light==='parlour'?'window':'platform';
    cases.push([P.create(station,{support,light}),'scene-trial/native-'+place+(place===source?'':'-'+source)+'.png']);
  }
  const id='ruby-'+place;
  const ruby=require('../../../../../output/nocturne/scene-trial/'+id+'.json');
  cases.push([P.create(ruby,{support}),'scene-trial/'+id+'.png']);
}
for(const camera of ['high','low'])for(const light of ['left','right'])
  cases.push([P.create(cuff,{camera,light}),'bench-study/'+camera+'-'+light+'.png']);

test('placement render profiles keep the source seed and use a separate 3:2 frame',()=>{
  assert.deepEqual(R.settings({},enabled),{quality:'preview',width:900,height:600,samples:6,seed:station.seed});
  for(const [spec,samples] of [[enabled,48],[bracelet,40]]){
    assert.deepEqual(R.settings({quality:'final'},spec),
      {quality:'final',width:1536,height:1024,samples,seed:spec.design.seed});
    for(const width of [720,900,1200,1536])
      assert.equal(R.settings({width},spec).height,width*2/3);
  }
  for(const [bad,code] of [[null,'OPTIONS'],[{width:96},'WIDTH'],[{width:'900'},'WIDTH'],
      [{quality:'draft'},'QUALITY'],[{samples:1},'UNKNOWN_FIELD'],[{views:['high']},'UNKNOWN_FIELD']])
    assert.throws(()=>R.settings(bad,enabled),e=>e.issue?.code===code);
});

test('all ten fitted previews reuse their verified source PNG and measured contact points offline',async()=>{
  const keys=new Set();
  for(const [spec,file] of cases){
    const original=JSON.stringify(spec);
    const options=R.settings({width:720},spec);
    const {receipt:r,data,renderer}=await R.frame(spec,options);
    for(const key of ['sharp','vips','webp'])assert.equal(renderer.encoder[key],sharp.versions[key]);
    assert.equal(renderer.encoder.resize.kernel,sharp.kernel.lanczos3);
    assert.deepEqual(renderer.encoder.options,{quality:94,effort:5,smartSubsample:true});
    const report=r.report;
    assert.equal(r.model,P.model);
    assert.equal(report.source,'bundled');
    assert.equal(report.sourceFrame.file,file);
    assert.equal(report.sourceFrame.imageSHA256,sha(fs.readFileSync(path.resolve(root,'../../../output/nocturne',file))));
    assert.deepEqual(report.transform,spec.transform);
    assert.deepEqual(report.assemblyCamera,spec.design.camera);
    assert.equal(report.contacts.length,report.host==='station'&&report.support==='bench'?2:4);
    assert.equal(report.reading,spec.design.values['gauge.reading']);
    assert.equal(report.light,spec.light);
    assert.equal(report.camera,spec.camera);
    assert.equal(r.cached,true);
    const meta=await sharp(data).metadata();
    assert.deepEqual([meta.width,meta.height,meta.format],[720,480,'webp']);
    assert(data.equals(artifact(r.sha256+'.webp')));
    assert.equal(sha(data),r.sha256);
    keys.add(r.renderKey);
    assert.equal(JSON.stringify(spec),original);
  }
  assert.equal(keys.size,cases.length);
});

test('different source camera and locks survive reusing the same fitted view',async()=>{
  const I=require('../../library/scenes/engine.js');
  const custom=P.create(I.create({'scene.host':'cuff','scene.view':'gauge','scene.yawDeg':6},['gauge.reading']));
  const [base,next]=await Promise.all([R.frame(bracelet),R.frame(custom)]);
  assert(base.data.equals(next.data));
  assert.notEqual(base.receipt.renderKey,next.receipt.renderKey);
  assert.deepEqual(next.receipt.report.assemblyCamera,custom.design.camera);
  assert.deepEqual(custom.design.locks,['gauge.reading']);
});

test('invalid support or cancellation never falls back to another image',async()=>{
  await assert.rejects(R.frame({...bracelet,support:'rail'}),e=>e.issue?.code==='UNSUPPORTED_PLACEMENT');
  await assert.rejects(R.frame(enabled,{width:720,quality:'preview',samples:5}),
    e=>e.issue?.code==='UNKNOWN_FIELD');
  const canceled=AbortSignal.abort();
  for(const request of [R.frame,R.check])
    await assert.rejects(request(enabled,{},canceled),e=>e.name==='AbortError');
});
