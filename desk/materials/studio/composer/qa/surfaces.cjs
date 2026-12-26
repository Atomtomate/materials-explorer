'use strict';
// node desk/materials/studio/composer/qa/surfaces.cjs
// Uses bundled images and an ephemeral local server. No Blender jobs.
const assert = require('node:assert/strict');
const path = require('node:path');
const {launch, file, settle} = require('../../../../../tools/browser.cjs');
const {listen, entrance} = require('../server.cjs');
const C = require('../design.js');
const project = path.resolve(__dirname, '../../../../..');
const viewport = {width:1320, height:910};

async function workshop(page, capture) {
  const a = page.locator('#a .specimen'), b = page.locator('#b .specimen');
  assert.equal(await page.inputValue('#method-a'), 'light');
  assert.equal(await page.inputValue('#method-b'), 'relief');
  assert.equal(await page.getAttribute('#viewers', 'data-mode'), 'both');
  await page.frameLocator('#a iframe').locator('html[data-render]').waitFor();
  // The workshop sends the same light coordinates to both iframe origins.
  const frames = await Promise.all(['a','b'].map(async side =>
    (await page.locator('#'+side+' iframe').elementHandle()).contentFrame()));
  async function expectLight(x, y, wearA, wearB) {
    await Promise.all(frames.map((frame, i) => frame.waitForFunction(([x,y,wear]) => {
      const m = window.lastLamp;
      return m && Math.abs(m.x-x)<.01 && Math.abs(m.y-y)<.01 && m.wear===wear;
    }, [x,y,i ? wearB : wearA])));
    await settle(page);
  }
  const initial = Number(await page.inputValue('#wear'))/100;
  await expectLight(.14,.14,initial,initial);
  if (capture) await page.screenshot({path:path.join(project,'.qa/lamp-workshop.png')});
  const before = [await a.screenshot(), await b.screenshot()];
  const angles = [[.14,.14],[.86,.14],[.5,.5],[.86,.86],[.14,.86]];
  for (const [i,[x,y]] of angles.entries()) {
    const preset = page.locator('#angle button[value="'+i+'"]');
    await preset.click();
    assert.equal(await preset.getAttribute('aria-pressed'),'true');
    await expectLight(x,y,initial,initial);
  }
  assert.ok(!before[0].equals(await a.screenshot()), 'Light changed the live shading');
  assert.ok(!before[1].equals(await b.screenshot()), 'Light changed the cast relief');
  const box = await b.boundingBox();
  await page.mouse.move(box.x+box.width*.3,box.y+box.height*.6);
  await page.mouse.down();
  await page.mouse.move(box.x+box.width*.7,box.y+box.height*.4,{steps:5});
  await page.mouse.up();
  await expectLight(.7,.4,initial,initial);
  assert.equal(await page.locator('#angle [aria-pressed=true]').count(),0);
  await page.check('#clean');
  await expectLight(.7,.4,0,initial);
  const clean = await a.screenshot(), worn = await b.screenshot();
  await page.locator('#wear').press('Home');
  await page.locator('#wear').press('ArrowRight');
  await expectLight(.7,.4,0,.01);
  assert.equal(await page.textContent('#age'),'1%');
  assert.ok(clean.equals(await a.screenshot()), 'Pinned A stayed clean');
  assert.ok(!worn.equals(await b.screenshot()), 'Wear changed B');
  await page.uncheck('#clean');
  await page.locator('#wear').press('End');
  await expectLight(.7,.4,1,1);
  assert.ok(!clean.equals(await a.screenshot()), 'Released A follows wear');
  await page.setViewportSize({width:390,height:844});
  for (const side of ['b','a']) {
    await page.click('#view button[value='+side+']');
    assert.equal(await page.getAttribute('#viewers','data-mode'),side);
    assert.ok(await page.locator('#'+side+' .specimen').isVisible());
  }
}

async function textures(page) {
  const mix = page.locator('#mix-amount');
  for (const suffix of ['', '-height', '-rough']) {
    const channel = page.locator('button[data-map="'+suffix+'"]');
    await channel.click();
    assert.equal(await channel.getAttribute('aria-pressed'),'true');
    for (let i=0;i<5;i++) {
      await mix.press(i ? 'ArrowRight' : 'Home');
      assert.equal(await page.textContent('#percentage'),i*25+'%');
      const maps = await page.locator('.swatch-pair img').evaluateAll(images =>
        Promise.all(images.map(async img => {await img.decode(); return img.getAttribute('src')})));
      assert.deepEqual(maps,['timber','metal'].map(name=>'plates/'+name+i+suffix+'.webp'));
    }
  }
}

async function cabinet(page, url, offline) {
  await page.goto(url+'?part=unknown');
  assert.equal(await page.inputValue('#components'),'scene');
  await page.goto(url+'?part=materials.hardware');
  assert.equal(await page.inputValue('#components'),'materials.hardware');
  const picker = page.getByRole('button',{name:'Edit surfaces'});
  const jumps = page.locator('#panel.surfaces [data-action="jump"]');
  await picker.click();
  const keys = C.keys.filter(k=>C.catalog.axes[k].group==='Surface');
  assert.deepEqual((await jumps.evaluateAll(list=>list.map(b=>b.dataset.key))).sort(),keys.sort());
  for (const [index,key] of ['frame.wood','backing.roughness','handles.left.roughness','materials.hardware.wear'].entries()) {
    if(index===2) await page.setViewportSize({width:390,height:844});
    if(index) await picker.click();
    await page.locator('#panel.surfaces [data-action="jump"][data-key="'+key+'"]').click();
    assert.ok(await page.locator('#panel').isHidden());
    assert.equal(await page.inputValue('#components'),C.catalog.axes[key].component);
    assert.equal(await page.getAttribute('#inspector .field.active:focus-within','data-field'),key);
  }
  // Use a bundled preview. The two comparisons must not disturb the cabinet edit.
  await page.locator('[data-slider="materials.hardware.wear"]').press('End');
  const edited = page.url();
  assert.equal(C.fromHash(new URL(edited).hash).values['materials.hardware.wear'],1);
  for (const [href,test] of [['../index.html#moving',workshop],['studies.html#textures',textures]]) {
    const link = page.locator('a[href="'+href+'"]');
    const [tab] = await Promise.all([page.waitForEvent('popup'),link.click()]);
    await tab.waitForLoadState();
    assert.equal(tab.url(),new URL(href,url).href);
    await test(tab,offline);
    await tab.close();
    assert.equal(page.url(),edited);
    assert.equal(await page.inputValue('[data-slider="materials.hardware.wear"]'),'1');
    await page.setViewportSize(viewport);
  }
}

async function check(browser, url, offline) {
  const context = await browser.newContext({viewport,offline,reducedMotion:'reduce'});
  const errors = [];
  context.setDefaultTimeout(7500);
  context.on('weberror', e=>errors.push(e.error().message));
  context.on('response', r=>{if(r.status()>=400)errors.push([r.status(),r.url()])});
  context.on('requestfailed', r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push([r.url(),r.failure()])});
  await context.addInitScript(()=>{
    if (window!==parent) addEventListener('message',e=>{
      if (e.source===parent && e.data?.type==='light') window.lastLamp=e.data;
    });
  });
  try {
    await cabinet(await context.newPage(),url,offline);
    assert.deepEqual(errors,[]);
    console.log(new URL(url).protocol, 'Cabinet links, surface controls, lamp, wear, A/B and all 30 texture maps passed.');
  } finally {await context.close()}
}

(async()=>{
  const browser = await launch();
  let server;
  try {
    await check(browser,file(path.join(project,entrance)),true);
    server = await listen({port:0});
    await check(browser,'http://127.0.0.1:'+server.address().port+entrance,false);
  } finally {
    await browser.close();
    if(server) await new Promise(resolve=>server.close(resolve));
  }
})().catch(error=>{console.error(error);process.exitCode=1});
