// Run against the staged app with no installed Python, no Python path and no network.
// Serve the exact release bytes from disk instead of publishing them before the test.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {Readable}=require('node:stream');
const build=path.resolve(__dirname,'../.work/release');
const composer=path.join(build,'app/desk/materials/studio/composer');
const load=require('node:module').createRequire(path.join(composer,'package.json'));
const {pack}=load('./release.json');
process.env.MATERIALS_DATA=fs.mkdtempSync(path.join(build,'Acceptance test '));
for(const key of ['NOCTURNE_PYTHON','NOCTURNE_CACHE','PYTHONPATH','PYTHONHOME','CABINET_CUDA','MATERIALS_RENDERER_ARCHIVE'])delete process.env[key];
const setup=load('./setup.cjs').manager();
// Report the real installation device even if the first test image times out.
const cycles=load('./cycles.cjs');
const resolve=cycles.resolve;
cycles.resolve=async options=>{
  const selected=await resolve(options);
  console.log('Packaged Cycles selection',selected);
  return selected;
};
const file=path.join(build,'dist',path.basename(pack.url));
async function exercise(){
  assert.equal(setup.status().stage,'idle');
  const placement=load('../library/placement/engine.js');
  const renderer=load('./placement-renderer.cjs');
  const examples=placement.list().map(({host,support})=>placement.create(placement.example(host),{support}));
  for(const spec of examples){
    const {receipt}=await renderer.frame(spec,{width:720});
    assert.equal(receipt.report.source,'bundled');
    assert.equal(receipt.report.support,spec.support);
  }
  global.fetch=async url=>{
    assert.equal(url,pack.url);
    return new Response(Readable.toWeb(fs.createReadStream(file)));
  };
  setup.start('install');
  await setup.wait();
  assert.ok(setup.status().ready,setup.status().detail);
  global.fetch=async()=>{throw Error('Offline')};
  const reopened=load('./setup.cjs').manager();
  assert.ok(load('./store.cjs').current());
  reopened.status();
  await reopened.wait();
  assert.ok(reopened.status().ready,reopened.status().detail);
  const jobs=load('./jobs.cjs');
  for(const spec of examples){
    const edited=placement.patch(spec,{lateralMm:spec.support==='rail'?0:4,
      camera:spec.design.model==='nocturne.station@1'?'raised':'low'});
    const check=await renderer.check(edited,{width:720});
    assert.equal(check.source,'native');
    assert.deepEqual(check.transform,edited.transform);
    assert.equal(check.camera,edited.camera);
    assert.equal(check.support,edited.support);
  }
  console.log('Checked three embedded scene previews and three native placements.');
  for(const design of [load('./design.js').create(),load('../library/scenes/examples/cuff.json'),load('../library/station/examples/station.json')]){
    const result=await jobs.wait(jobs.start('render',design,{width:720}).id);
    assert.equal(result.status,'complete',JSON.stringify(result.error));
    assert.equal(result.cached,false);
    console.log('Rendered',design.model,result.sha256);
  }
  const before=load('./store.cjs').current();
  global.fetch=async()=>new Response('bad download');
  setup.start('install');await setup.wait();
  assert.equal(setup.status().stage,'error');
  assert.equal(load('./store.cjs').current(),before);
  assert.ok(setup.status().ready);
  setup.start('remove');await setup.wait();
  assert.equal(setup.status().installed,false);
  assert.ok(!fs.existsSync(before));
  console.log('Passed offline restart, repair rollback and removal.');
}
exercise().catch(e=>{console.error(e);process.exitCode=1});
