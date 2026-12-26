'use strict';
// node composer/qa/library-navigation.cjs [--live]
// Real links and downloads between the shared index and all three design models.
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const C=require('../design.js');
const I=require('../../library/scenes/engine.js');
const P=require('../../library/station/engine.js');
const L=require('../../library/collection.js');
const api=require('../operations.cjs');
const {listen}=require('../server.cjs');
const root=path.resolve(__dirname,'../..');
const out=path.join(root,'.work/library-check');
const widths=[1580,1440,1366,1210,1150,1101,1041,1024,975,915,861,801,800,710,670,530,431,390,360,320];
const lamp='nocturne.lamp@1',gauge='nocturne.gauge@1';
const ruby=L.design(lamp,{preset:'preset.ruby'});
const tile=id=>'button[data-id="'+id+'"]';
const address=p=>new URL(p.url());
function current(p,e){return e.fromHash(address(p).hash);}

async function screen(p,width,name,save=false){
  await p.setViewportSize({width,height:width>=850?900:800});
  await settle(p);
  const errors=await p.evaluate(()=>{
    const issues=[];
    const selectors='html,body,header,.shell,.mast,.switch,.workspace-switch,.links,main,#kinds,#matches,#record,.query,.actions,.mount,.options,.group,.tiles,.relations,details,.documents';
    for (const el of document.querySelectorAll(selectors)) {
      if (el.clientWidth && el.scrollWidth>el.clientWidth+1)
        issues.push([el.id||el.className||el.tagName,el.clientWidth,el.scrollWidth]);
    }
    for (const el of document.querySelectorAll('header a,header button,#kinds button')) {
      const r=el.getBoundingClientRect();
      if (!r.width) continue;
      if (r.x<0 || r.right>innerWidth+1 || !el.contains(document.elementFromPoint(r.x+r.width/2,r.y+r.height/2)))
        issues.push(el.textContent.trim());
    }
    return issues;
  });
  assert.deepEqual(errors,[],name+' at '+width+'px '+JSON.stringify(errors));
  if (save) await p.screenshot({path:path.join(out,'library-'+name+width+'.png')});
}
async function inspect(browser,home,offline){
  const ctx=await browser.newContext({offline,acceptDownloads:true,viewport:{width:1440,height:900},reducedMotion:'reduce'});
  const faults=[];
  ctx.on('weberror',e=>faults.push(e.error().message));
  ctx.on('response',r=>{if(r.status()>=400)faults.push([r.status(),r.url()])});
  ctx.on('requestfailed',r=>{if(!['net::ERR_ABORTED'].includes(r.failure()?.errorText))faults.push([r.url(),r.failure()])});
  if(offline)ctx.on('request',r=>{if(/^https?:/.test(r.url()))faults.push(r.url())});
  const p=await ctx.newPage();
  p.setDefaultTimeout(13000);
  const page=link=>new URL(link,home).href;
  const url=page('library/browse.html');
  const mode=offline?'file':'HTTP';
  const start=async route=>{await p.goto(page(route));await p.waitForSelector('a[data-browse]')};
  const go=async()=>{await p.click('a[data-browse]');await p.waitForSelector('#query')};
  const back=async()=>{await p.click('#resume');await p.waitForSelector('a[data-browse]')};
  const size=width=>p.setViewportSize({width,height:850});
  try {
    await p.goto(url);
    await p.waitForSelector(tile(lamp));
    assert.deepEqual(await p.locator('#kinds button span').allTextContents(),[L.items.length,...['component','assembly','material','environment','preset'].map(kind=>L.search({kind}).length)].map(String));
    assert.equal(await p.locator('#resume').isVisible(),false);
    for(const width of offline?widths:[1440,390])await screen(p,width,'index',offline&&[1440,390].includes(width));
    await size(1440);
    await p.fill('#query','sIgNaL lamp');
    await p.click('#kinds [data-filter="component"]');
    assert.equal(await p.locator('#list .tile').count(),1);
    await p.locator(tile(lamp)).press('Enter');
    assert.equal(await p.evaluate(()=>document.activeElement.id),'item-title');
    assert.deepEqual(await p.locator('[data-control]').evaluateAll(els=>els.map(e=>e.dataset.control)),L.get(lamp).controls.map(c=>c.path));
    const alloy=p.locator('[data-control="lamp.alloy"]');
    await alloy.locator('summary').click();
    assert.match(await alloy.textContent(),/materials\.alloy/);
    await p.selectOption('#preset','preset.ruby');
    const chosen=p.url();
    assert.equal(new URLSearchParams(address(p).hash.slice(1)).get('preset'),'preset.ruby');
    await p.reload();
    assert.equal(await p.inputValue('#preset'),'preset.ruby');
    const request=JSON.parse(await p.locator('#payload').textContent());
    assert.deepEqual(api.execute('catalog',request).spec,ruby);
    assert.deepEqual(P.fromHash(new URL(await p.locator('#edit').getAttribute('href'),url).hash),ruby);
    const [download]=await Promise.all([p.waitForEvent('download'),p.click('#download')]);
    assert.deepEqual(P.parse(fs.readFileSync(await download.path(),'utf8')),ruby);
    await p.click('#edit');
    await p.waitForSelector('#tab-signal[aria-selected="true"]');
    assert.deepEqual(current(p,P),ruby);
    assert.equal(await p.locator('#current img').getAttribute('src'),require('../../library/station/runtime.js').preview(ruby));
    await p.goBack();
    assert.equal(p.url(),chosen);
    assert.equal(await p.inputValue('#preset'),'preset.ruby');
    await p.click('.mount [data-related]');
    assert.equal(await p.locator('#item-title').textContent(),'Signal panel');
    assert.deepEqual(await p.locator('.related button').evaluateAll(a=>a.map(b=>b.dataset.related)),[gauge,lamp]);
    await p.click('[data-related="'+gauge+'"]');
    assert.equal(await p.locator('#host option').count(),4);
    assert.equal(await p.inputValue('#host'),'station');
    await p.selectOption('#host','control');
    await p.click('#edit');
    await p.waitForSelector('#tab-dial[aria-selected="true"]');
    assert.deepEqual(current(p,I),L.design(gauge,{host:'control'}));

    // A control's shortcut should open the right inspector with the same design.
    for (const [id,field,expected,e] of [
      [gauge,'gauge.roughness','#overrides[open] [id="edit-gauge.roughness"]',I],
      [gauge,'gauge.construction','#tab-build[aria-selected="true"]',I],
      ['environment.platform','light.azimuthDeg','#tab-light[aria-selected="true"]',I],
      [lamp,'lamp.power','#tab-signal[aria-selected="true"]',P],
      ['component.cabinet.handles.left','handles.left.angleDeg','.field.active[data-field="handles.left.angleDeg"]',C]
    ]) {
      await p.goto(url+'#item='+id);
      const target=p.locator('[data-control="'+field+'"]');
      await target.locator('summary').click();
      await target.locator('a').click();
      await p.waitForSelector(expected);
      assert.deepEqual(current(p,e),L.design(id));
    }

    await p.goto(url);
    await p.fill('#query','<img src=x onerror=alert(1)>');
    await p.waitForSelector('[data-clear]');
    assert.equal(await p.locator('#record').isVisible(),false);
    await p.click('[data-clear]');
    await p.selectOption('#where','station');
    await p.click('#kinds [data-filter="material"]');
    await p.click(tile('material.wood'));
    assert.equal(await p.locator('#edit').count(),0);
    assert.match(await p.locator('#detail .locked').textContent(),/Signal panel/);
    await p.selectOption('#where','cabinet-editor');
    await p.click(tile('material.copper'));
    assert.ok(await p.locator('.changed[data-control="materials.hardware.alloy"]').isVisible());
    await p.click(tile('material.wood'));
    await p.click('#edit');
    await p.waitForSelector('[data-action="select"][data-id="frame"][aria-pressed=true]');
    assert.deepEqual(current(p,C),L.design('material.wood'));
    await p.goto(url+'#item=preset.front');
    const view=p.locator('[data-control="scene.view"]');
    assert.doesNotMatch(await view.textContent(),/Lamp/);
    await p.selectOption('#host','station');
    assert.match(await view.textContent(),/Lamp/);

    const locked=[
      [P,P.create({'lamp.lens':'green','gauge.reading':38},['lamp.lens','gauge.reading'])],
      [I,I.create({'scene.host':'cabinet','gauge.reading':44},['materials.leather','gauge.reading'])],
      [C,C.create({'plaque.label':'M & G + 40%','scene.lighting':'lamp'},['scene.lighting','plaque.label'])]
    ];
    for (const [e,spec] of locked) {
      const hint=e===C?'part=plaque':e===P?'tool=signal':'tool=light';
      await start((e===C?'':'library/')+e.link(spec).replace('#','?'+hint+'#'));
      if (offline)for (const width of [1440,1201,1101,1041,860,670,390,320])await screen(p,width,'origin');
      await go();
      assert.ok(await p.locator('#resume').isVisible());
      if (offline && e===P)for (const width of widths)await screen(p,width,'resume');
      await size(320);
      await p.click(tile(lamp));
      await p.selectOption('#preset','preset.ruby');
      await p.waitForSelector('#back-to-list');
      await screen(p,320,'ruby',offline && e===P);
      await p.evaluate(()=>{window.copied=''; Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.copied=text}},configurable:true})});
      await p.click('[data-copy=link]');
      const share=new URL(await p.evaluate(()=>window.copied));
      assert.ok(!share.hash.includes('returnSpec'));
      assert.equal(new URLSearchParams(share.hash.slice(1)).get('preset'),'preset.ruby');
      await p.click('#back-to-list');
      assert.ok(await p.locator('#query').isVisible());
      await back();
      assert.deepEqual(current(p,e),spec);
      if (e===C) {
        await p.waitForSelector('#components');
        assert.equal(await p.inputValue('#components'),'plaque');
        await p.waitForSelector('[data-field="plaque.label"]');
      } else await p.waitForSelector('#tab-'+(e===P?'signal':'light')+'[aria-selected=true]');
      await size(1440);
    }
    await p.goto(url+'#item=bogus&returnSpec=javascript%3Aalert(1)');
    await p.waitForSelector('#query');
    assert.equal(await p.locator('#resume').isVisible(),false);
    assert.deepEqual(faults,[]);
    console.log(mode+' · '+(offline?widths.length:2)+' layouts, locked return links for all three models, ruby JSON, editor and agent agreement, framing and fixed stock passed.');
  }finally{await ctx.close()}
}
(async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await launch();
  try{
    await inspect(browser,file(path.join(root,'index.html')),true);
    if(process.argv.includes('--live')){
      const server=await listen({port:0});
      try{await inspect(browser,'http://127.0.0.1:'+server.address().port+'/desk/materials/studio/index.html',false)}
      finally{server.closeAllConnections();server.close()}
    }
  }finally{await browser.close();api.shutdown()}
})().catch(err=>{console.error(err);process.exitCode=1});
