'use strict';
// From studio, node composer/qa/comparison.cjs [--complete]
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {launch, file, settle, navigationLink} = require('../../../../../tools/browser.cjs');
const {engine:I} = require('../../library/editor.js');
const url = file(path.resolve(__dirname, '../../library/comparison.html'));
const directory = path.resolve(__dirname, '../.work/qa');
const matrix = I.matrix();
const complete = process.argv.includes('--complete');

function observe(page, faults) {
  page.setDefaultTimeout(7500);
  page.on('pageerror', e => faults.push(e.message));
  page.on('requestfailed', r => {
    if (r.failure().errorText !== 'net::ERR_ABORTED') faults.push([r.url(), r.failure()]);
  });
  page.on('request', r => { if (/^https?:/.test(r.url())) faults.push(r.url()); });
}

async function screen(page, width, height, size, screenshot) {
  await page.setViewportSize({width, height});
  await settle(page);
  const errors = await page.evaluate(async size => {
    const bad = [];
    await Promise.all([...document.images].filter(el => el.src).map(el => el.decode()));
    const checks = 'body,.shell,header,nav,.mast,.toolbar,.switch,.desk,.study,.headers,.card,#matrix,#detail,.detail-head,#quick,.step,dialog[open],.dialog-head,.dialog-foot';
    for (const el of document.querySelectorAll(checks)) {
      if (el.clientWidth && el.scrollWidth > el.clientWidth + 1) {
        bad.push([el.id || el.className || el.tagName, el.scrollWidth, el.clientWidth]);
      }
    }
    const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
    if (new Set(ids).size !== ids.length) bad.push('duplicate element id');
    for (const img of document.querySelectorAll('.plate img:not([hidden])')) {
      const {width:w, height:h} = img.getBoundingClientRect();
      if (size === 'actual' && (w !== 96 || h !== 48)) bad.push([w, h]);
      if (Math.abs(w - h * 2) > 1 || !img.naturalWidth) bad.push('image aspect ratio or missing image');
    }
    return bad;
  }, size);
  assert.deepEqual(errors, [], width + ' ' + size + ' ' + JSON.stringify(errors));
  if (screenshot) await page.screenshot({path:path.join(directory, 'comparison-' + screenshot + '.png'), fullPage:true});
}

async function roundTrip(page, phone) {
  const design = I.create({'gauge.label':'A+B & #7', 'gauge.reading':23, 'gauge.construction':3,
    'gauge.ornament':'sparse', 'light.azimuthDeg':-37}, ['gauge.label','gauge.reading','light.azimuthDeg']);
  const open = selector => phone ? page.locator(selector).first().tap() : page.locator(selector).first().click();
  await page.goto(new URL(I.link(design), url).href);
  if (phone) {
    await (await navigationLink(page,'[data-shelf]')).tap();
    await (await navigationLink(page,'#comparison')).tap();
  } else {
    await open('#tabs [data-tool=build]');
    assert.equal(await page.locator('#fields .callout').getAttribute('href'),
      await page.locator('[data-matrix]').getAttribute('href'));
    await open('[data-matrix]');
  }
  assert.equal(await page.locator('#identifier').textContent(), I.matrixId(design));
  const study = I.patch(matrix[7], I.hostChanges('cabinet'));
  await open('[data-host=cabinet]');
  await open('[data-case="' + I.matrixId(study) + '"]');
  await open('[data-size=actual]');
  await page.reload();
  const saved = page.url();
  const params = new URLSearchParams(new URL(saved).hash.slice(1));
  assert.deepEqual(Object.fromEntries(params), {host:'cabinet',case:I.matrixId(study),size:'actual',returnSpec:JSON.stringify(design)});
  assert.equal(await page.locator('#return').textContent(), 'Return to design');
  assert.equal(await page.locator('#return').getAttribute('href'), I.link(design));
  assert.equal(await page.locator('#mx-choices [data-mx-to=instrument]').getAttribute('href'), I.link(design));
  assert.equal(await page.getAttribute('#mx-header .brand','href'),'../../../../index.html');
  const actions = await page.locator('.editor').evaluateAll(nodes => nodes.map(n => n.getAttribute('href')));
  assert.deepEqual(actions, Array(3).fill(I.link(study)));
  if (phone) await screen(page, 320, 680, 'actual');
  await navigationLink(page,'#return');
  await open('#return');
  await page.waitForURL(u => u.hash.startsWith('#spec='));
  assert.deepEqual(I.fromHash(new URL(page.url()).hash), design);
  await page.goto(saved);
  if (phone) await open('#jump');
  await open(phone ? '#quick .editor' : '#detail .editor');
  await page.waitForURL(u => u.hash.startsWith('#spec='));
  assert.deepEqual(I.fromHash(new URL(page.url()).hash), study);
}

async function invalidReturns(page) {
  const doc = JSON.stringify(I.create());
  for (const values of [['javascript:alert(1)'],['{'],[JSON.stringify('https://invalid.example/')],
    [JSON.stringify({...I.create(),href:'//invalid.example'})],[doc,doc]]) {
    const params = new URLSearchParams({host:'cuff',case:'4-dense-print'});
    values.forEach(v => params.append('returnSpec',v));
    await page.goto(url + '#' + params);
    await page.waitForFunction(() => !new URLSearchParams(location.hash.slice(1)).has('returnSpec'));
    assert.equal(await page.locator('#identifier').textContent(), '4-dense-print');
    assert.equal(await page.locator('#return').textContent(), 'Instrument editor');
    assert.equal(await page.locator('#return').getAttribute('href'), 'index.html');
    assert.equal(await page.getAttribute('#mx-header .brand','href'),'../../../../index.html');
  }
}

async function main() {
  fs.mkdirSync(directory, {recursive:true});
  const browser = await launch();
  const faults = [];
  try {
    const page = await browser.newPage({viewport:{width:1440, height:900}});
    observe(page, faults);
    await page.goto(url);
    await settle(page);
    assert.deepEqual(faults, []);
    assert.deepEqual(await page.locator('.card').evaluateAll(nodes => nodes.map(n => n.dataset.case)),
      matrix.map(I.matrixId));
    assert.deepEqual(await page.locator('.study').evaluateAll(nodes => nodes.map(n => n.querySelectorAll('.card').length)),
      [4,4,4,4,4]);
    const current = () => page.locator('#identifier').textContent();
    assert.equal(await current(), '5-dense-physical');
    assert.equal(await page.locator('#mx-choices a[href="../index.html"]').count(), 1);
    assert.equal(await page.locator('#mx-sections a[href="index.html"]').count(), 1);
    const sizes = [[1440,900],[1920,1080],[1366,768],[1200,820],[1024,768],[980,700],
      [979,720],[768,1024],[720,900],[719,870],[576,800],[575,840],
      [440,840],[436,820],[390,844],[360,780],[320,670],[844,390]];
    for (const size of ['fit', 'actual']) {
      await page.locator('[data-size="' + size + '"]').click();
      for (const [w,h] of sizes) {
        const save = [1440, 980, 768, 390, 320].includes(w);
        await screen(page, w, h, size, save ? size + '-' + w : '');
      }
    }
    await page.setViewportSize({width:1440, height:900});
    await page.locator('[data-size="fit"]').click();
    for (const host of ['control','cuff','cabinet','station']) {
      const active = await current();
      await page.locator('[data-host="' + host + '"]').click();
      assert.equal(await current(), active);
      const docs = I.matrix(host).map(doc => I.patch(doc, I.hostChanges(host)));
      const expected = await page.evaluate(h => Explorer.engine.matrix(h).map(d =>
        Explorer.studio.preview(Explorer.engine.patch(d, Explorer.engine.hostChanges(h)))), host);
      assert.deepEqual(await page.locator('.plate img').evaluateAll(nodes => nodes.map(n => n.getAttribute('src'))), expected);
      const ready = expected.filter(Boolean).length;
      if (complete) assert.equal(ready, docs.length, host + ' preview count');
      console.log(host, ready + '/' + docs.length, 'bundled');
      const items = await page.evaluate(() => [...document.querySelectorAll('.card')].map(b => {
        b.click();
        const shelf = new URL(document.querySelector('#references').href);
        const editor = new URL(document.querySelector('.editor').href);
        if (!shelf.pathname.endsWith('/references.html') || shelf.hash !== editor.hash) throw Error('Reference link mismatch');
        return [document.querySelector('#identifier').textContent, document.querySelector('#reading').textContent,
          document.querySelector('.editor').getAttribute('href'), document.querySelector('#picture').getAttribute('src')];
      }));
      for (const [i, doc] of docs.entries()) {
        const [id, reading, href, src] = items[i];
        assert.equal(id, I.matrixId(doc));
        assert.equal(reading, '65% · 40.5° clockwise');
        assert.equal(src, expected[i]);
        assert.deepEqual(I.fromHash(new URL(href, url).hash), doc);
      }
      await screen(page, 1440, 900, 'fit', host);
    }
    await page.locator('[data-host="control"]').click();
    const card = page.locator('.card[aria-pressed=true]');
    await card.press('Home');
    assert.equal(await current(), '1-sparse-physical');
    await card.press('ArrowDown');
    await card.press('ArrowRight');
    assert.equal(await current(), '2-sparse-print');
    await page.locator('#enlarge').click();
    assert(await page.locator('#large').isVisible());
    await screen(page, 1440, 900, 'fit', 'large');
    await page.keyboard.press('ArrowUp');
    assert.equal(await current(), '1-sparse-print');
    await page.keyboard.press('Escape');
    assert(!(await page.locator('#large').isVisible()));
    await page.locator('#detail [data-step="-1"]').click();
    assert.equal(await current(), '1-sparse-physical');
    await page.reload();
    assert.equal(await current(), '1-sparse-physical');
    await page.goto(url + '?size=actual&host=cuff&case=4-dense-print');
    assert.equal(await current(), '4-dense-print');
    assert.equal(await page.locator('body').getAttribute('data-scale'), 'actual');
    const phone = await browser.newPage({viewport:{width:390,height:844}, hasTouch:true, isMobile:true});
    observe(phone, faults);
    await phone.goto(url);
    await phone.locator('#jump').tap();
    await phone.locator('#quick').waitFor({state:'visible'});
    const top=(await phone.locator('.study').first().boundingBox()).y;
    const bar=await phone.locator('#mx-header').boundingBox();
    assert(top>=bar.height&&top<bar.height+70,'Jump to comparisons clears the global bar');
    await phone.locator('[data-case="5-sparse-physical"]').tap();
    assert(await phone.locator('#quick').isVisible());
    await phone.locator('#inspect').tap();
    assert(await phone.locator('#large').isVisible());
    await screen(phone, 390, 844, 'fit', 'large-phone');
    await phone.locator('#large [data-step="1"]').tap();
    assert.equal(await phone.locator('#identifier').textContent(), '5-sparse-print');
    await phone.locator('#close').tap();
    await phone.goto(url + '#case=unavailable&host=unknown&size=tiny');
    assert.equal(await phone.locator('#identifier').textContent(), '5-dense-physical');
    assert.equal(await phone.locator('[data-host][aria-pressed=true]').getAttribute('data-host'), 'control');
    await roundTrip(page, false);
    await roundTrip(phone, true);
    await invalidReturns(page);
    assert.deepEqual(faults, []);
    console.log('Passed offline comparison, 80 exact links, ' + sizes.length*2 + ' viewport checks, keyboard, touch and design returns.');
  } finally {
    await browser.close();
  }
}

main().catch(e => { console.error(e); process.exitCode = 1; });
