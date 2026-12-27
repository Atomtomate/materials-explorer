'use strict';
// Run with --live for a real Studio render, cancellation and package replay.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const I=require('../../library/scenes/engine.js');
const S=require('../../library/runtime.js');
const studio=path.resolve(__dirname,'../..');
const output=path.join(studio,'.work/stock-rig/layout');
const url=file(path.join(studio,'library/index.html'));
const desktop=[1440,900], mobile=[320,670];
const doc=p=>I.fromHash(new URL(p.url()).hash);
const pick=(p,key,value)=>p.click(`button[data-action=choice][data-key="${key}"][data-value="${value}"]` + (key==='scene.view'?':not(.callout)':''));
const lock=(p,key)=>p.click(`[data-action=lock][data-key="${key}"]`);
const action=(p,name)=>p.click('[data-action='+name+']');
const field=(p,k)=>p.locator(`input[id="edit-${k}"]`);
const set=async(p,k,value)=>{
  await field(p,k).fill(String(value));
  await field(p,k).press('Enter');
};
async function download(p,selector) {
  const wait=p.waitForEvent('download',{timeout:150000});
  await p.click(selector);
  const item=await wait;
  assert.equal(await item.failure(),null);
  return item.path();
}
function watch(p,faults,offline) {
  p.setDefaultTimeout(20000);
  p.on('pageerror',e=>faults.push(e.message));
  p.on('response',res=>{if(res.status()>=400)faults.push([res.status(),res.url()])});
  p.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')faults.push([req.url(),req.failure()])});
  if(offline)p.on('request',req=>{if(/^https?:/.test(req.url()))faults.push(req.url())});
}

async function screen(p,[width,height],name) {
  await p.setViewportSize({width,height});
  await settle(p);
  const errors=await p.evaluate(async()=>{
    await Promise.all([...document.images].filter(el=>el.src).map(el=>el.decode()));
    const bad=[...document.querySelectorAll('body,.shell,main,.field,dialog,#fields,.field-top,.mast,.links,.bar,.actions,.selectors,.switch,.choices,#tabs,#hosts,#views')]
      .filter(el=>el.clientWidth&&el.scrollWidth>el.clientWidth+1).map(el=>[el.id||el.className,el.clientWidth,el.scrollWidth]);
    const ids=[...document.querySelectorAll('[id]')].map(el=>el.id);
    return bad.concat(ids.filter((id,i)=>ids.indexOf(id)!==i));
  });
  assert.deepEqual(errors,[],`${name} ${width}px ${JSON.stringify(errors)}`);
  await p.screenshot({path:path.join(output,name+width+'.png'),fullPage:!(await p.locator('dialog[open]').count())});
}
async function offline(browser,faults) {
  const p=await browser.newPage({viewport:{width:1440,height:900},acceptDownloads:true});
  watch(p,faults,true);
  try {
    await p.goto(url);
    assert.deepEqual(doc(p),I.create());
    assert.equal(await p.locator('#current img').getAttribute('src'),S.preview(doc(p)));
    for(const size of [desktop,[1280,800],[1024,768],[868,750],[768,980],[390,844],mobile]) {
      await screen(p,size,'main');
    }
    await p.setViewportSize({width:1400,height:900});
    await p.click('.targets button:last-child');
    assert.equal(await p.locator('[role=tab][aria-selected=true]').textContent(),'Dial');
    // The central dial lies over the host. Pick the strap at the left edge.
    await p.click('.targets button:first-child',{position:{x:55,y:245}});
    assert.equal(await p.locator('[role=tab][aria-selected=true]').textContent(),'Finish');
    await field(p,'materials.wear').fill('0.76');
    await p.click('#tab-light');
    assert.equal(doc(p).values['materials.wear'],0.76);
    assert.equal(await p.locator('[role=tab][aria-selected=true]').textContent(),'Light');
    await p.click('#tab-finish');
    await field(p,'materials.wear').fill('0.33');
    await pick(p,'materials.alloy','copper');
    assert.equal(doc(p).values['materials.wear'],0.33);
    assert.equal(doc(p).values['materials.alloy'],'copper');
    await action(p,'reset');
    assert.deepEqual(doc(p),I.create());
    await action(p,'pin');
    await pick(p,'environment.id','parlour');
    assert.equal(doc(p).environment.reference,'parlour');
    assert.equal(await p.locator('#baseline img').getAttribute('src'),S.preview(I.create()));
    assert.equal(await p.locator('#current img').getAttribute('src'),S.preview(doc(p)));
    assert.match(await p.locator('#difference').textContent(),/Azimuth/);
    await screen(p,desktop,'compare');
    await screen(p,mobile,'compare');
    await action(p,'restore');
    assert.deepEqual(doc(p),I.create());
    await action(p,'pin');
    await lock(p,'materials.leather');
    await lock(p,'materials.alloy');
    const saved=doc(p);
    for(const id of ['control','cabinet','cuff']){
      await pick(p,'scene.host',id);
      assert.deepEqual(doc(p),I.patch(saved,I.hostChanges(id)));
      if(id==='control') {
        assert.deepEqual(await p.locator('#proof img').evaluate(el=>[el.width,el.height]),[96,48]);
        await screen(p,mobile,'control');
      }
    }
    await lock(p,'materials.alloy');
    await lock(p,'materials.leather');
    await p.setViewportSize({width:1440,height:900});
    assert.deepEqual(doc(p),I.create());
    await p.click('#overrides summary');
    await set(p,'gauge.roughness',0.615);
    assert.equal(doc(p).values['gauge.roughness'],0.615);
    // Both operations happen before the browser sends its async toggle event.
    assert.deepEqual(await p.evaluate(()=>{
      const state=()=>document.getElementById('overrides');
      return [false,true].map((open,i)=>{
        state().open=open;
        const n=document.getElementById('edit-gauge.roughness');
        n.value=i?'0.615':'0.625';
        n.dispatchEvent(new Event('change',{bubbles:true}));
        return state().open;
      });
    }),[false,true]);
    await set(p,'materials.roughness',0.365);
    assert.equal(I.resolve(doc(p)).values['gauge.roughness'],0.615);
    await p.click('[data-action=inherit][data-key="gauge.roughness"]');
    assert.equal(I.resolve(doc(p)).values['gauge.roughness'],0.365);
    await lock(p,'gauge.roughness');
    const frozen=doc(p);
    await set(p,'materials.roughness',0.715);
    assert.deepEqual(doc(p),frozen);
    assert.match(await p.locator('#toast').textContent(),/locked/);
    await lock(p,'gauge.roughness');
    await action(p,'reset');
    assert.deepEqual(doc(p),I.create());
    await screen(p,mobile,'inherit');
    await p.click('#tab-light');
    await screen(p,mobile,'light');
    await screen(p,desktop,'light');
    await p.evaluate(()=>scrollTo(0,0));
    await settle(p);
    const compass=await p.locator('[data-wheel="light.azimuthDeg"]').boundingBox();
    await p.mouse.click(compass.x+compass.width-10,compass.y+compass.height/2);
    await p.waitForURL(target=>I.fromHash(target.hash).values['light.azimuthDeg']===0);
    assert.equal(doc(p).values['light.azimuthDeg'],0);
    await action(p,'reset');
    await p.locator('[data-wheel="light.azimuthDeg"]').press('ArrowRight');
    assert.equal(doc(p).values['light.azimuthDeg'],138);
    const edits={'light.azimuthDeg':-125,'light.elevationDeg':-32,'light.power':1.65,
      'light.sizeMm':59,'light.kelvin':5700,'light.fill':0.21,'medium.density':0.27};
    for (const [k,v] of Object.entries(edits)) await set(p,k,v);
    await pick(p,'environment.id','platform');
    assert.deepEqual(I.resolve(doc(p)).environment.values,edits);
    await action(p,'reset');
    assert.deepEqual(I.resolve(doc(p)).environment.values,I.catalog.environments.find(e=>e.id==='platform').values);
    await pick(p,'environment.id','bench');
    assert.deepEqual(doc(p),I.create());
    await p.click('#tab-build');
    await pick(p,'gauge.construction',1);
    await pick(p,'gauge.ornament','sparse');
    await pick(p,'presentation.style','print');
    await screen(p,mobile,'build');
    await screen(p,desktop,'build');
    const comparison=new URL(await p.locator('[data-matrix]').evaluate(a=>a.href));
    const selected=new URLSearchParams(comparison.hash.slice(1));
    assert.equal(selected.get('case'),I.matrixId(doc(p)));
    assert.equal(selected.get('host'),'cuff');
    await action(p,'reset');
    await p.locator('#tab-build').press('ArrowRight');
    await screen(p,mobile,'dial');
    await screen(p,desktop,'dial');
    await p.evaluate(()=>scrollTo(0,0));
    await settle(p);
    const hand=await p.locator('[data-wheel="gauge.reading"]').boundingBox();
    await p.mouse.move(hand.x+hand.width/2,hand.y+hand.height*.2);
    await p.mouse.down();
    await p.mouse.move(hand.x+hand.width-8,hand.y+hand.height/2);
    await p.mouse.up();
    await p.waitForURL(target=>I.fromHash(target.hash).values['gauge.reading']===83);
    assert.equal(doc(p).values['gauge.reading'],83);
    await set(p,'gauge.reading',73);
    assert.equal(doc(p).values['gauge.reading'],73);
    assert.deepEqual(I.fromHash(new URL(await p.locator('#fields a.callout').evaluate(a=>a.href)).hash),doc(p));
    await set(p,'gauge.label','<BR> & CHANT');
    const lettered=doc(p);
    assert.equal(lettered.values['gauge.label'],'<BR> & CHANT');
    await set(p,'gauge.label','ABCDEFGHIJKLM');
    assert.deepEqual(doc(p),lettered);
    assert.match(await p.locator('#toast').textContent(),/12/);
    await p.click('#tab-camera');
    await set(p,'scene.yawDeg',13);
    await set(p,'scene.tiltDeg',-4);
    await pick(p,'scene.view','movement');
    const custom=doc(p);
    assert.equal(custom.camera.view,'movement');
    assert.equal(custom.camera.yawDeg,13);
    assert.equal(await p.locator('#current img').count(),0);
    await screen(p,mobile,'camera');
    await screen(p,desktop,'camera');
    await action(p,'undo');
    assert.equal(doc(p).camera.view,'full');
    await action(p,'redo');
    assert.deepEqual(doc(p),custom);
    assert.deepEqual(I.fromHash(new URL(await p.locator('a[data-shelf]').first().evaluate(el=>el.href)).hash),custom);
    await p.waitForSelector('#current[data-live="ready"] canvas');
    assert.match(await p.locator('#status').textContent(),/Live estimate/);
    assert.equal(await p.locator('#current [data-action=service]').count(),0);
    await action(p,'service');
    const liveLink=await p.getByRole('link',{name:'Continue with this design'}).getAttribute('href');
    assert.deepEqual(I.fromHash(new URL(liveLink).hash),custom);
    await p.locator('#renderer-setup').getByRole('button',{name:'Close'}).click();
    await action(p,'share');
    assert.deepEqual(I.fromHash(new URL(await p.inputValue('#share-url')).hash),custom);
    assert.deepEqual(JSON.parse(await p.inputValue('#design-json')),custom);
    await screen(p,mobile,'share');
    await action(p,'close');
    await action(p,'export');
    await screen(p,mobile,'export');
    await screen(p,desktop,'export');
    const savedJson=await download(p,'[data-action=download]');
    assert.deepEqual(I.parse(fs.readFileSync(savedJson,'utf8')),custom);
    await action(p,'close');
    await action(p,'reset');
    await action(p,'open');
    await p.fill('#json','{"model":"bad"}');
    await p.click('#open-form [type=submit]');
    assert.ok(await p.isVisible('#panel-alert'));
    await screen(p,mobile,'import');
    await p.setInputFiles('#file',savedJson);
    await p.locator('#panel').waitFor({state:'hidden'});
    assert.deepEqual(doc(p),custom);
    await p.reload();
    assert.deepEqual(doc(p),custom);
    await p.goto(url);
    await p.locator('#current img').waitFor();
    await action(p,'expand');
    await screen(p,mobile,'large');
    await p.keyboard.press('Escape');
    await action(p,'render');
    await screen(p,mobile,'render');
    await p.click('#render-form [type=submit]');
    assert.ok(await p.isHidden('#panel'));
  } finally {await p.close()}
}

async function online(browser,faults) {
  const server=await require('../server.cjs').listen({port:0});
  const p=await browser.newPage({viewport:{width:1280,height:800},acceptDownloads:true});
  watch(p,faults,false);
  const origin='http://127.0.0.1:'+server.address().port;
  const rpc=(request,method)=>request.url().endsWith('/api/studio')&&request.postDataJSON().method===method;
  try {
    await p.goto(origin+'/desk/materials/studio/library/index.html');
    assert.equal(await p.evaluate(()=>InstrumentStudio.online),true);
    await p.click('#tab-camera');
    await set(p,'scene.yawDeg',13);
    const changed=doc(p);
    await p.locator('#current img[src^="/artifact/"]').waitFor({timeout:180000});
    await screen(p,[1280,800],'online');
    await action(p,'render');
    await p.selectOption('#render-form select[name=quality]','final');
    const sent=p.waitForResponse(r=>rpc(r.request(),'render'));
    await p.click('#render-form [type=submit]');
    const work=await (await sent).json();
    assert.ok(work.result?.id);
    const canceled=p.waitForRequest(r=>rpc(r,'cancel'));
    await p.click('#progress [data-action=cancel]');
    assert.equal((await canceled).postDataJSON().params.id,work.result.id);
    assert.ok(await p.isHidden('#progress'));
    await action(p,'export');
    const zip=await download(p,'#render-form button[type=submit]');
    await action(p,'undo');
    assert.notDeepEqual(doc(p),changed);
    await action(p,'open');
    await p.setInputFiles('#file',zip);
    await p.locator('#panel').waitFor({state:'hidden'});
    assert.deepEqual(doc(p),changed);
    await p.locator('#current img[src^="/artifact/"]').waitFor();
  } finally {
    await p.close();
    server.closeAllConnections();
    server.close();
    await require('../operations.cjs').shutdown();
  }
}

(async()=>{
  fs.mkdirSync(output,{recursive:true});
  const browser=await launch(),faults=[];
  try {
    if(!process.argv.includes('--only-live')){
      await offline(browser,faults);
      assert.deepEqual(faults,[]);
      console.log('Offline controls, inheritance, locks, comparison, links, downloads and responsive layouts passed.');
    }
    if(process.argv.includes('--live') || process.argv.includes('--only-live')){
      await online(browser,faults);
      assert.deepEqual(faults,[]);
      console.log('Loopback preview, cancellation and package replay passed.');
    }
  } finally {await browser.close()}
})().catch(error=>{console.error(error);process.exitCode=1});
