'use strict';
// Run with --live to exercise the loopback renderer and ZIP round trip as well.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const C=require('../design.js');
const root=path.resolve(__dirname,'../..');
const out=path.join(__dirname,'../.work/qa');
const url=file(path.join(root,'index.html'));
const desktop=[1440,900],mobile=[320,670];
const live=process.argv.includes('--live');

async function screen(p,[width,height],name) {
  await p.setViewportSize({width,height});
  await settle(p);
  const errors=await p.evaluate(async()=>{
    await Promise.all([...document.images].filter(el=>el.loading!=='lazy'&&el.src).map(el=>el.decode()));
    const bad=[...document.querySelectorAll('body,.shell,main,.field,.node,dialog,#panel-content,.variant-head,.panel-top,.tabs,.strip,.mast,.intro,.actions')]
      .filter(el=>el.clientWidth&&el.scrollWidth>el.clientWidth+1).map(el=>[el.id||el.className,el.clientWidth,el.scrollWidth]);
    const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);
    return bad.concat(ids.filter((id,i)=>ids.indexOf(id)!==i));
  });
  assert.deepEqual(errors,[],`${name} ${width}px ${JSON.stringify(errors)}`);
  await p.screenshot({path:path.join(out,name+width+'.png'),fullPage:!(await p.locator('dialog[open]').count())});
}
const doc=page=>C.fromHash(new URL(page.url()).hash);
const set=async(p,key,value)=>{
  const input=p.locator(`input[data-key="${key}"]`);
  await input.fill(String(value));
  await input.press('Enter');
};
async function download(p,selector) {
  const wait=p.waitForEvent('download',{timeout:90000});
  await p.locator(selector).click();
  const data=await wait;
  assert.equal(await data.failure(),null);
  return data.path();
}
function watch(p,faults,offline) {
  p.setDefaultTimeout(5000);
  p.on('pageerror',e=>faults.push(e.message));
  p.on('response',res=>{if(res.status()>=400)faults.push([res.status(),res.url()])});
  p.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')faults.push([req.url(),req.failure()])});
  if(offline)p.on('request',req=>{if(/^https?:/.test(req.url()))faults.push(req.url())});
}

async function offline(browser,faults) {
  const p=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true});
  watch(p,faults,true);
  const click=s=>p.locator(s).click();
  const part=id=>click(`#tree [data-action="select"][data-id="${id}"]`);
  const action=id=>click(`[data-action="${id}"]`);
  const value=k=>doc(p).values[k];
  await p.goto(url);
  for(const size of [mobile,[375,720],[390,844],[560,770],[768,980],[1024,768],[1280,720],desktop])await screen(p,size,'main');
  assert.equal(await p.locator('.variant img').count(),4);
  await p.selectOption('#second','materials.hardware.alloy');
  assert.equal(await p.locator('.variant img').count(),12);
  await screen(p,mobile,'grid');
  await screen(p,desktop,'grid');
  await click('.variant[aria-label="Lamplight · Copper"]');
  assert.equal(value('scene.lighting'),'lamp');
  assert.equal(value('materials.hardware.alloy'),'copper');
  await action('undo');
  assert.deepEqual(doc(p),C.create());
  await action('redo');
  assert.equal(value('materials.hardware.alloy'),'copper');
  await action('undo');
  await p.selectOption('#second','');
  const box=await p.locator('#stage').boundingBox();
  for(const [x,y,id] of [[.5,.4,'dial'],[.18,.39,'ornaments'],[.5,.85,'plaque'],[.81,.87,'handles.right'],[.19,.87,'handles.left']]){
    await p.mouse.click(box.x+box.width*x,box.y+box.height*y);
    assert.equal(await p.locator('#components').inputValue(),id);
  }
  const slider=p.locator('[data-slider="handles.left.angleDeg"]');
  await slider.press('ArrowRight');
  await p.keyboard.press('ArrowRight');
  assert.equal(value('handles.left.angleDeg'),2);
  await action('reset');
  await action('focus');
  assert.equal(value('scene.view'),'left');
  await action('focus');
  assert.equal(value('scene.view'),'cabinet');
  await screen(p,mobile,'handle');
  await screen(p,desktop,'handle');
  await action('pin');
  await set(p,'handles.left.angleDeg',35);
  assert.equal(value('handles.left.angleDeg'),35);
  assert.ok(await p.locator('#comparison').isVisible());
  await p.locator('#split').press('ArrowRight');
  assert.equal(await p.locator('#split').inputValue(),'51');
  await screen(p,desktop,'comparison');
  await action('expand');
  await action('shrink');
  await action('restore');
  await action('pin');
  await set(p,'handles.left.wear',.75);
  assert.equal(value('handles.left.wear'),.75);
  await click('[data-action="inherit"][data-key="handles.left.wear"]');
  assert.equal(value('handles.left.wear'),null);
  await click('[data-action="lock"][data-key="handles.left.wear"]');
  await part('materials.hardware');
  assert.ok(await p.locator('input[data-key="materials.hardware.wear"]').isDisabled());
  await part('handles.left');
  await click('[data-action="lock"][data-key="handles.left.wear"]');
  await part('plaque');
  await p.fill('input[data-key="plaque.label"]','<br> & Valse');
  await click('[data-action=lock][data-key="plaque.alloy"]');
  assert.ok(doc(p).locks.includes('plaque.alloy'));
  await click('[data-action=lock][data-key="plaque.alloy"]');
  assert.equal(await p.locator('#current .plaque').textContent(),'<BR> & VALSE');
  const labelSpec=doc(p);
  await set(p,'plaque.label','A line that is too long');
  assert.deepEqual(doc(p),labelSpec);
  assert.match(await p.locator('#toast').textContent(),/18/);
  await click('#assembly [data-action=save]');
  await p.fill('#save-form [name=name]','QA Valse');
  await click('#save-form [type=submit]');
  await action('reset');
  await p.reload();
  await click('#recipes [data-id="qa-valse"]');
  assert.equal(value('plaque.label'),'<br> & Valse');
  await action('export');
  await screen(p,mobile,'export');
  const json=await download(p,'[data-action=download]');
  assert.deepEqual(C.parse(fs.readFileSync(json,'utf8')),labelSpec);
  await action('close');
  await action('import');
  await p.fill('#json','{"model":"bad"}');
  await action('apply');
  assert.ok(await p.locator('#panel').isVisible());
  await p.setInputFiles('#file',json);
  await p.locator('#panel').waitFor({state:'hidden'});
  await screen(p,desktop,'label');
  await action('library');
  for(const [id,n] of [['materials',42],['references',7],['recipes',C.catalog.recipes.length+1],['model',13]]){
    await click(`[data-action=section][data-id="${id}"]`);
    assert.equal(await p.locator('#results>*').count(),n);
    await screen(p,mobile,id);
    await screen(p,desktop,id);
    await p.fill('#search','noResultsForThis');
    assert.match(await p.locator('#results').textContent(),/No matches/);
  }
  await click('[data-action=section][data-id=recipes]');
  const recipe=await download(p,'[data-action=download-recipe][data-id="qa-valse"]');
  const raw=fs.readFileSync(recipe,'utf8');
  assert.deepEqual(C.parse(raw),C.recipe('QA Valse',{'plaque.label':'<br> & Valse'}));
  await action('close');
  await part('plaque');
  await action('reset');
  await click('[data-action=lock][data-key="plaque.label"]');
  const locked=doc(p);
  await action('import');
  await p.setInputFiles('#file',recipe);
  await p.locator('#toast').filter({hasText:'locked'}).waitFor();
  assert.deepEqual(doc(p),locked);
  await action('close');
  await click('[data-action=lock][data-key="plaque.label"]');
  await action('import');
  await p.fill('#json',raw);
  await action('apply');
  assert.equal(value('plaque.label'),'<br> & Valse');
  await action('reset');
  await action('import');
  await p.setInputFiles('#file',recipe);
  await p.locator('#panel').waitFor({state:'hidden'});
  assert.equal(value('plaque.label'),'<br> & Valse');
  await action('library');
  await click('[data-action=section][data-id=materials]');
  await p.fill('#search','Honey board');
  await click('[data-action=material][data-id=plain]');
  assert.equal(value('frame.wood'),'plain');
  await action('history');
  await click('[data-action=checkout][data-index="0"]');
  await part('scene');
  await set(p,'scene.yawDeg',4);
  assert.equal(value('scene.yawDeg'),4);
  assert.equal(await p.locator('#current img').count(),0);
  await screen(p,mobile,'missing');
  await screen(p,desktop,'missing');
  await click('.missing [data-action=service]');
  const u=new URL(await p.getByRole('link',{name:'Continue with this design'}).getAttribute('href'));
  assert.deepEqual(C.fromHash(u.hash),doc(p));
  await p.locator('#renderer-setup').getByRole('button',{name:'Close'}).click();
  await click('footer [href="composer/guide.html"]');
  await screen(p,mobile,'guide');
  await screen(p,desktop,'guide');
  await click('#open-example');
  assert.deepEqual(doc(p),require('../examples/asymmetric-wear.json'));
  await p.locator('#current img').waitFor();
  await p.goto(url+'#touch',{waitUntil:'commit'});
  await p.waitForURL(/studies\.html#touch/);
  assert.ok(await p.locator('#cabinet').isVisible());
  await p.close();
}
async function online(browser,faults) {
  const server=await require('../server.cjs').listen({port:0});
  const p=await browser.newPage({viewport:{width:1280,height:780},acceptDownloads:true});
  watch(p,faults,false);
  const origin='http://127.0.0.1:'+server.address().port;
  try {
    await p.goto(origin);
    assert.equal(await p.evaluate(()=>Studio.online),true);
    await set(p,'scene.yawDeg',4);
    await p.locator('#current img[src^="/artifact/"]').waitFor({timeout:150000});
    assert.equal(doc(p).values['scene.yawDeg'],4);
    await screen(p,[1280,780],'live');
    // A final render is intentionally canceled. No fixed sleeps or simulated progress.
    const canceled=p.waitForRequest(req=>req.url().endsWith('/api/studio')&&req.postDataJSON().method==='cancel');
    const started=p.waitForResponse(r=>r.url().endsWith('/api/studio')&&r.request().postDataJSON().method==='render');
    await p.click('#render');
    const work=await (await started).json();
    await p.locator('#elapsed').waitFor();
    await p.waitForFunction(()=>document.querySelector('#elapsed').textContent!=='00:00');
    await p.click('#progress [data-action=cancel]');
    const request=await canceled;
    assert.equal(request.postDataJSON().params.id,work.result.id);
    assert.ok(await p.locator('#progress').isHidden());
    assert.match(await p.locator('#toast').textContent(),/canceled/);
    const before=doc(p);
    await p.click('[data-action=export]');
    await p.selectOption('#export-form select[name=quality]','preview');
    const zip=await download(p,'#export-form button[type=submit]');
    await p.click('[data-action=undo]');
    await p.click('[data-action=import]');
    await p.setInputFiles('#file',zip);
    await p.locator('#panel').waitFor({state:'hidden'});
    assert.deepEqual(doc(p),before);
    await p.click('footer [href="composer/guide.html"]');
    await p.click('#open-example');
    assert.deepEqual(doc(p),require('../examples/asymmetric-wear.json'));
  } finally {await p.close();server.closeAllConnections();server.close()}
}

(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await launch(),faults=[];
  try {
    await offline(browser,faults);
    assert.deepEqual(faults,[]);
    console.log('Offline interactions, archive, downloads and responsive layouts passed.');
    if(live){
      await online(browser,faults);
      assert.deepEqual(faults,[]);
      console.log('Loopback preview and ZIP round trip passed.');
    }
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
