'use strict';
// A person saves a fitted design, an agent edits it, and both reopen the result.
// Run from Studio. Add --native to require the local Cycles renderer.
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs/promises');
const {execFileSync}=require('node:child_process');
const {listen}=require('../server.cjs');
const api=require('../operations.cjs');
const P=require('../../library/placement/engine.js');
const {root,work}=require('../store.cjs');
const qa=path.join(work,'placement-replay');
const home=file(path.resolve(root,'../../../index.html'));
const editor=file(path.resolve(root,'library/index.html'));
const native=process.argv.includes('--native');

function cli(method,input){
  return JSON.parse(execFileSync(process.execPath,[require.resolve('../cli.cjs'),method,'-'],{
    input:JSON.stringify(input),windowsHide:true,encoding:'utf8',timeout:30000
  }));
}
async function download(p){
  const [job]=await Promise.all([p.waitForEvent('download'),p.locator('.files [data-action=export]').click()]);
  assert.match(job.suggestedFilename(),/-placement\.json$/);
  return JSON.parse(await fs.readFile(await job.path(),'utf8'));
}
async function upload(p,record){
  await p.goto(editor);
  await p.locator('.files [data-action=open]').click();
  await p.locator('#file').setInputFiles({name:'placement.json',mimeType:'application/json',buffer:Buffer.from(JSON.stringify(record))});
  await p.locator('#panel').waitFor({state:'hidden'});
  await p.locator('#placement').waitFor({state:'visible'});
}
async function picture(p){
  await p.waitForFunction(()=>{
    const img=document.querySelector('#placement-picture img');
    return img?.complete&&img.naturalWidth;
  });
  return p.locator('#placement-picture img').getAttribute('src');
}
async function check(p,origin){
  const entries=P.list();
  for(const [index,entry] of entries.entries()){
    await p.goto(home);
    await p.locator('a[href="#placements"]').click();
    assert.equal(new URL(p.url()).hash,'#placements');
    const links=p.locator('#placements a');
    assert.equal(await links.count(),3);
    assert.equal(await p.locator('.feature .photo').getAttribute('href'),await links.first().getAttribute('href'));
    assert.equal(await p.locator('.feature .photo img').getAttribute('src'),await links.first().locator('img').getAttribute('src'));
    const img=await links.nth(index).locator('img').getAttribute('src');
    await links.nth(index).click();
    await p.locator('#placement').waitFor({state:'visible'});
    const original=P.fromHash(new URL(p.url()).hash);
    assert.deepEqual(original.design,P.example(entry.host));
    assert.equal(original.support,entry.support);
    const plate=P.preview(original);
    assert.equal(img,'output/nocturne/'+plate);
    assert((await picture(p)).endsWith(plate));
    await p.locator('#placement-agent').click();
    const request=JSON.parse(await p.locator('#placement-request').inputValue());
    assert.deepEqual(request,{method:'resolve',params:{spec:original}});
    const response=await fetch(origin+'/api/studio',{method:'POST',
      headers:{'Content-Type':'application/json'},body:JSON.stringify(request)});
    assert.equal(response.status,200);
    assert.deepEqual((await response.json()).result,P.resolve(original));
    await p.keyboard.press('Escape');
    await p.locator('#panel').waitFor({state:'hidden'});
    const light=entry.host==='cuff'?'right':original.light==='platform'?'parlour':'platform';
    await p.locator('[data-placement=light][data-choice="'+light+'"]').click();
    const saved=await download(p);
    assert.deepEqual(saved,P.patch(original,{light}));
    assert.deepEqual(cli('resolve',saved),P.resolve(saved));
    const changes={camera:entry.cameras[1],lateralMm:entry.support==='bench'?4:0};
    const edited=cli('patch',{spec:saved,changes});
    assert.deepEqual(edited,P.patch(saved,changes));
    const {url}=cli('link',edited);
    await p.goto(url);
    await p.locator('#placement').waitFor({state:'visible'});
    assert.deepEqual(await download(p),edited);
    await upload(p,edited);
    await p.reload();
    await p.locator('#placement').waitFor({state:'visible'});
    assert.deepEqual(P.fromHash(new URL(p.url()).hash),edited);
    await p.locator('#placement-back').click();
    const engine=api.engine(original.design.model);
    assert.deepEqual(engine.fromHash(new URL(p.url()).hash),original.design);
    await p.locator('#place').click();
    assert.deepEqual(await download(p),edited);
    console.log(entry.host,entry.support,'· example, saved JSON, agent request, CLI edit, link, import, reload and original design passed');
  }
}
async function nativeReplay(p,origin){
  const spec=P.create(P.example('cuff'),{camera:'high',light:'right',lateralMm:4});
  const edited=P.patch(spec,{'gauge.reading':54});
  assert.equal(P.preview(edited),null);
  const local=origin+'/desk/materials/studio/library/'+P.link(edited);
  await p.goto(local);
  await p.locator('#placement').waitFor({state:'visible'});
  await p.locator('#placement-size').waitFor({state:'visible',timeout:90000});
  await p.locator('#placement-size').selectOption('720');
  const response=p.waitForResponse(r=>r.request().method()==='POST'&&r.url()===origin+'/api/studio'&&
    r.request().postDataJSON().method==='render',{timeout:30000});
  await p.locator('#placement-render').click();
  const first=await response;
  const submitted=first.request().postDataJSON();
  assert.deepEqual(submitted.params.spec,edited);
  const {result,error}=await first.json();
  assert(result,error?.message);
  const job=await require('../jobs.cjs').wait(result.id);
  assert.equal(job.status,'complete',job.error?.message);
  assert.equal(job.report.source,'native');
  assert.equal(job.report.reading,54);
  assert.deepEqual(job.report.transform,edited.transform);
  assert.equal(await picture(p),job.url);
  await p.locator('#placement-status.render').waitFor({state:'visible'});
  assert.deepEqual(await download(p),edited);
  await p.screenshot({path:path.join(qa,'native.png')});
  console.log('Native render and original placement round trip passed.',job.sha256);
}
async function run(){
  await fs.mkdir(qa,{recursive:true});
  const browser=await launch();
  let server;
  try{
    server=await listen({port:0});
    const origin='http://127.0.0.1:'+server.address().port;
    const c=await browser.newContext({offline:true,viewport:{width:1440,height:960},reducedMotion:'reduce'});
    const errors=[];
    c.on('weberror',e=>errors.push(e.error().message));
    c.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url().slice(0,200));});
    const p=await c.newPage();
    p.setDefaultTimeout(20000);
    for(const width of [390,820,1440]){
      await p.setViewportSize({width,height:960});
      await p.goto(home+'#placements');
      await p.locator('#placements').scrollIntoViewIfNeeded();
      await p.waitForFunction(()=>[...document.querySelectorAll('#placements img')].every(i=>i.complete&&i.naturalWidth));
      await settle(p);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'home overflows at '+width);
      await p.screenshot({path:path.join(qa,'home-'+width+'.png'),fullPage:true});
    }
    await check(p,origin);
    if(native){
      await c.setOffline(false);
      await nativeReplay(p,origin);
    }
    assert.deepEqual(errors,[]);
  }finally{
    await browser.close();
    api.shutdown();
    if(server)await new Promise(resolve=>server.close(resolve));
  }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
