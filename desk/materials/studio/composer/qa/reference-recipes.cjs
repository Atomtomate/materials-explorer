'use strict';
// node composer/qa/reference-recipes.cjs [--complete] [--screenshots]
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const {launch, file, settle} = require('../../../../../tools/browser.cjs');
const {engine:I,studio:S} = require('../../library/editor.js');
const refs = require('../../patterns/references.js');
const recipes = new Map(I.catalog.recipes.filter(r => r.reference).map(r => [r.reference, r]));
const url = file(path.resolve(__dirname, '../../library/references.html'));
const directory = path.resolve(__dirname, '../.work/qa');
const complete = process.argv.includes('--complete');
const screenshots = process.argv.includes('--screenshots');

function shelfLink(doc, ref) {
  return url + '?reference=' + ref + new URL(I.link(doc), url).hash;
}

function watch(page, faults) {
  page.setDefaultTimeout(7500);
  page.on('pageerror', e => faults.push(e.message));
  page.on('requestfailed', r => {
    if (r.failure().errorText !== 'net::ERR_ABORTED') faults.push([r.url(), r.failure()]);
  });
  page.on('request', r => { if (/^https?:/.test(r.url())) faults.push(r.url()); });
}

async function screen(p, width, height, image) {
  await p.setViewportSize({width,height});
  await settle(p);
  const errors = await p.evaluate(async () => {
    const bad = [];
    await Promise.all([...document.images].filter(el => el.src).map(el => el.decode()));
    const checks = 'body,.shell,header,nav,.mast,.intro,.step,.pair,.frame,.decision,.choices,.inspection,table,pre,dialog[open],.dialog-head,.dialog-foot';
    for (const el of document.querySelectorAll(checks)) {
      if (el.clientWidth && el.scrollWidth > el.clientWidth + 1) {
        bad.push([el.id || el.className || el.tagName, el.scrollWidth, el.clientWidth]);
      }
    }
    const ids = [...document.querySelectorAll('[id]')].map(e => e.id);
    if (new Set(ids).size !== ids.length) bad.push('duplicate element id');
    const active = document.querySelector('#shelf [aria-pressed=true]').getBoundingClientRect();
    const shelf = document.querySelector('#shelf').getBoundingClientRect();
    if (active.x < shelf.x - 1 || active.right > shelf.right + 1) bad.push(['hidden active source', active.x, active.right]);
    const heading = document.querySelector('h1').getBoundingClientRect();
    const back = document.querySelector('.intro .step').getBoundingClientRect();
    if (heading.right > back.x && heading.bottom > back.y) {
      const range = document.createRange();
      range.selectNodeContents(document.querySelector('h1'));
      if (range.getBoundingClientRect().right > back.x - 2) bad.push('title overlaps navigation');
    }
    return bad;
  });
  assert.deepEqual(errors, [], width + ' ' + JSON.stringify(errors));
  if (screenshots && image) await p.screenshot({path:path.join(directory, 'references-' + image + '.png'), fullPage:true});
}

async function main() {
  assert.equal(refs.length, 7);
  assert.deepEqual(new Set(refs.map(ref => ref.id)), new Set(recipes.keys()));
  if (screenshots) fs.mkdirSync(directory, {recursive:true});
  const browser = await launch();
  const faults = [];
  try {
    const p = await browser.newPage({viewport:{width:1440,height:900}});
    watch(p, faults);
    await p.goto(url);
    await settle(p);
    assert.deepEqual(faults, []);
    const link = async id => I.fromHash(new URL(await p.locator('#' + id).getAttribute('href'), url).hash);
    const diff = async () => JSON.parse(await p.locator('#diff').textContent());
    async function checkPair(before, after, plate) {
      assert.equal(await p.locator('#original').getAttribute('src'), S.preview(before));
      assert.equal(await p.locator('#preview').getAttribute('src'), S.preview(after));
      assert.equal(await p.locator('#missing').isVisible(), !S.preview(after));
      if (plate) {
        const thumb = p.locator('#shelf [aria-pressed=true] img');
        assert.equal(await thumb.evaluate(img => img.src), new URL('../patterns/' + plate, url).href);
        if (S.preview(after)) assert.equal(await thumb.evaluate(img => img.src), new URL(S.preview(after), url).href);
      }
    }
    assert.equal(await p.locator('#shelf button').count(), 7);
    assert.equal(await p.locator('[aria-pressed=true][data-reference]').getAttribute('data-reference'), 'parlour');
    let ready = 0;
    for (const ref of refs) {
      await p.locator('[data-reference="' + ref.id + '"]').click();
      const recipe = recipes.get(ref.id);
      const output = I.patch(I.create(), recipe.changes);
      assert.deepEqual(await link('apply'), output);
      assert.deepEqual(await diff(), I.diff(I.create(), output));
      assert.deepEqual(JSON.parse(await p.locator('#settings').textContent()), recipe.changes);
      await checkPair(I.create(), output, ref.file);
      if (S.preview(output)) ready++;
      for (const id of ['transfer','scope']) assert((await p.locator('#' + id).textContent()).length > 32);
      await screen(p, 1440, 900, ref.id);
    }
    console.log(ready + '/7 bundled recipe previews');
    if (complete) assert.equal(ready, 7);
    await p.locator('[data-reference="watches"]').press('ArrowRight');
    assert.equal(await p.locator('#shelf [aria-pressed=true] span').textContent(), refs[0].title);
    await p.locator('#shelf [aria-pressed=true]').press('ArrowLeft');
    assert.equal(await p.locator('#shelf [aria-pressed=true] span').textContent(), refs.at(-1).title);
    await p.locator('[data-reference="parlour"]').click();
    const sizes = [[1440,900],[1920,1080],[1366,768],[1140,850],[980,700],[979,720],[768,1024],
      [720,900],[719,870],[621,800],[620,840],[550,800],[440,840],[390,844],[360,780],[320,670],[844,390]];
    for (const [w,h] of sizes) {
      await screen(p, w, h, [1440, 980, 768, 390, 320].includes(w) ? 'shelf-' + w : '');
    }

    const panel = I.create({'scene.host':'station'});
    const stationRecipes=new Map(require('../../library/station/engine.js').catalog.recipes
      .filter(r=>r.reference).map(r=>[r.reference,r]));
    await p.goto(shelfLink(panel,'platform'));
    let panelReady=0;
    for (const ref of refs) {
      await p.locator('[data-reference="' + ref.id + '"]').click();
      const recipe=stationRecipes.get(ref.id);
      const output=I.patch(panel,recipe.changes);
      assert.equal(output.values['scene.host'],'station');
      assert.deepEqual(JSON.parse(await p.locator('#settings').textContent()),recipe.changes);
      assert.deepEqual(await link('apply'),output);
      assert.deepEqual(await link('return'),panel);
      assert.deepEqual(await diff(),I.diff(panel,output));
      await checkPair(panel,output,ref.stationFile);
      if(S.preview(output))panelReady++;
    }
    console.log(panelReady+'/7 bundled station recipe previews');
    if(complete)assert.equal(panelReady,7);
    const coolPanel=I.patch(panel,stationRecipes.get('parlour').changes);
    await p.goto(shelfLink(coolPanel,'platform'));
    await checkPair(coolPanel,I.patch(coolPanel,stationRecipes.get('platform').changes));
    assert.equal(await p.locator('#before-kind').textContent(), 'Your design');
    const protectedPanel=I.locks(panel,['environment.id','lamp.lens']);
    await p.goto(shelfLink(protectedPanel,'terminal'));
    assert.equal(await p.locator('#apply').getAttribute('href'),null);
    assert.deepEqual(await link('return'),protectedPanel);
    assert.deepEqual(await link('example'),I.patch(panel,stationRecipes.get('terminal').changes));
    await screen(p,390,844,'station');
    const custom = I.create({'light.elevationDeg':17,'gauge.reading':38,'gauge.label':'OPUS'}, ['gauge.label']);
    await p.goto(shelfLink(custom, 'platform'));
    const output = I.patch(custom, recipes.get('platform').changes);
    assert.deepEqual(await link('apply'), output);
    assert.deepEqual(await link('return'), custom);
    assert.deepEqual(await diff(), I.diff(custom, output));
    assert.equal(await p.locator('tr.kept[data-path="light.elevationDeg"]').count(), 1);
    assert.deepEqual(await link('example'), I.patch(I.create(), recipes.get('platform').changes));
    assert.equal(await p.locator('#preview-kind').textContent(), 'Default example');
    await checkPair(I.create(), I.patch(I.create(), recipes.get('platform').changes));
    await p.locator('#raw summary').click();
    await screen(p, 1280, 850, 'overrides');
    await p.locator('[data-reference="lenses"]').click();
    assert.deepEqual(await link('apply'), I.patch(custom, recipes.get('lenses').changes));
    assert.deepEqual(await link('return'), custom);

    const locked = I.create({'gauge.reading':23}, ['environment.id']);
    await p.goto(shelfLink(locked, 'watches'));
    for (const ref of refs) {
      await p.locator('[data-reference="' + ref.id + '"]').click();
      assert.equal(await p.locator('#apply').getAttribute('href'), null);
      assert.equal(await p.locator('#issue').isVisible(), true);
      assert.equal(await p.locator('#example').getAttribute('target'), '_blank');
      assert.deepEqual(await link('example'), I.patch(I.create(), recipes.get(ref.id).changes));
      assert.deepEqual(await link('return'), locked);
    }
    await screen(p, 1440, 900, 'locked');
    await p.goto(shelfLink(I.create({}, ['light.power']), 'platform'));
    assert.equal(await p.locator('#apply').getAttribute('href'), null);
    assert.match(await p.locator('#issue').textContent(), /locked/i);
    await p.goto(url + '#spec=%7Bbad');
    assert.equal(await p.locator('#apply').getAttribute('href'), null);
    assert.match(await p.locator('#issue').textContent(), /invalid/i);

    // Follow the actual editor links, preserving the original values and locks.
    const current = () => I.fromHash(new URL(p.url()).hash);
    await p.goto(new URL(I.link(custom), url).href);
    await settle(p);
    assert.deepEqual(current(), custom);
    await p.locator('a[data-shelf]').first().click();
    await settle(p);
    assert.deepEqual(current(), custom);
    await p.locator('[data-reference=platform]').click();
    await p.locator('#apply').click();
    await settle(p);
    assert.deepEqual(current(), output);
    await p.locator('a[data-matrix]').click();
    await settle(p);
    assert.equal(await p.locator('#identifier').textContent(), I.matrixId(output));
    const mounted = I.patch(I.matrix()[0], I.hostChanges(custom.values['scene.host']));
    await p.locator('.card').first().click();
    await p.locator('#references').click();
    await settle(p);
    assert.deepEqual(current(), mounted);
    assert.match(await p.locator('#issue').textContent(), /locked/i);
    await p.locator('#return').click();
    await settle(p);
    assert.deepEqual(current(), mounted);

    const phone = await browser.newPage({viewport:{width:390,height:844}, hasTouch:true, isMobile:true});
    watch(phone, faults);
    await phone.goto(url);
    await phone.locator('[data-reference="platform"]').tap();
    await phone.locator('[data-view="source"]').tap();
    assert(await phone.locator('#viewer').isVisible());
    assert.equal(await phone.locator('#full').getAttribute('src'), S.preview(I.create()));
    await phone.locator('[data-side="instrument"]').tap();
    assert.equal(await phone.locator('#full').getAttribute('src'), await phone.locator('#preview').getAttribute('src'));
    await phone.locator('#full').evaluate(el => el.decode());
    const large = await phone.locator('#full').boundingBox();
    assert(Math.abs(large.width - 2*large.height) < 1);
    await phone.keyboard.press('ArrowRight');
    assert.equal(await phone.locator('#caption').textContent(), recipes.get('parlour').name);
    await screen(phone, 390, 844, 'viewer');
    await phone.locator('#close').tap();
    assert(!(await phone.locator('#viewer').isVisible()));
    assert.deepEqual(faults, []);
    console.log('Passed seven before/after studies per model, exact diffs and editor links, locked and inherited writes, ' +
      sizes.length + ' viewport checks, offline, keyboard and touch.');
  } finally {
    await browser.close();
  }
}

main().catch(e => { console.error(e); process.exitCode = 1; });
