'use strict';
// Run from Studio. No server, extensions, clipboard or user profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {file,launch,settle} = require('../../../../../../tools/browser.cjs');
const base = file(path.join(__dirname, 'index.html'));
const temp = path.resolve('.work/study-atlas');
fs.mkdirSync(temp, {recursive:true});
process.chdir(temp);
(async () => {
  const b = await launch();
  try {
    const context = await b.newContext({offline:true});
    const errors = [];
    context.on('request', r => {if (/^https?:/.test(r.url())) errors.push(r.url());});
    context.on('requestfailed', r => {if(r.failure().errorText!=='net::ERR_ABORTED') errors.push(r.url());});
    context.on('weberror', err => errors.push(String(err.error())));
    for (const width of [1440,390]) {
      const p = await context.newPage();
      p.setDefaultTimeout(45000);
      await p.setViewportSize({width,height:width>500?1000:844});
      await p.goto(base);
      await settle(p);
      const size = () => p.evaluate(()=>document.documentElement.scrollWidth);
      const recipe = async () => JSON.parse(await p.locator('#json').textContent());
      const initial = await recipe();
      assert.equal(Object.keys(initial).length,8);
      assert.equal(initial.route,'tucked');
      assert.equal(await p.locator('#pairs button').count(),16);
      assert.equal(await p.locator('#examples button').count(),5);
      assert.equal(initial.gatherings,12);
      assert.equal(initial.plate,'meridian');
      assert.deepEqual(await p.locator('#sizes img').evaluateAll(imgs=>imgs.map(img=>img.width)), [560,560,360,360,240,240]);
      await p.screenshot({path:'atlas-'+width+'.png',fullPage:true});
      await p.locator('#turn summary').click();
      assert.equal(await p.locator('#turn details[open] img').count(),2);
      await p.locator('#turn summary').click();
      const imgs = new Set();
      for (const btn of await p.locator('#pairs button').all()) {
        await btn.click();
        await p.locator('img').evaluateAll(images=>Promise.all(images.map(i=>i.decode())));
        for (const src of await p.locator('img').evaluateAll(images=>images.map(i=>i.getAttribute('src')))) imgs.add(src);
        assert.equal(await size(), width);
        await p.locator('[data-pos="50"]').click();
        await p.locator('#reveal').press('ArrowRight');
        assert.equal(await p.locator('#reveal').inputValue(), '51');
        for (const [pos, id] of [[100,'A'],[0,'B']]) {
          await p.locator('[data-pos="'+pos+'"]').click();
          assert.equal(await p.locator('#zoom').getAttribute('href'), await p.locator('#image'+id).getAttribute('src'));
        }
        await p.locator('#load').click();
        assert.equal(await p.locator('#current').textContent(),await p.locator('#load').textContent().then(s=>s.slice(5,-11)));
      }
      assert.equal(await p.locator('#distances button').count(),8);
      for (const btn of await p.locator('#distances button').all()) {
        await btn.click();
        await p.locator('#detailImage').evaluate(i=>i.decode());
        const url = await p.locator('#detailImage').evaluate(i=>i.src);
        assert.equal(await p.locator('#openDetail').evaluate(i=>i.href),url);
        imgs.add(url.split('/').pop());
      }
      assert.equal(imgs.size,36);
      for (const select of await p.locator('#fields select').all()) await select.selectOption({index:1});
      const patch = await recipe();
      assert.deepEqual(patch, {plate:'transit',detail:'survey',gatherings:20,tooling:'single',paper:'oat',cover:'indigo',ribbon:'plain',route:'exposed'});
      const address = p.url();
      await p.reload();
      assert.deepEqual(await recipe(), patch, address);
      assert.equal(await p.locator('#pairs button[aria-pressed=true]').textContent(), 'Finish');
      assert.equal(await p.locator('#distances button[aria-pressed=true]').textContent(), 'Fibres');
      const download = p.waitForEvent('download');
      await p.locator('#download').click();
      assert.deepEqual(JSON.parse(fs.readFileSync(await (await download).path(),'utf8')),patch);
      for (const btn of await p.locator('#examples button').all()) {
        await btn.click();
        assert.equal(await p.locator('#current').textContent(),await btn.textContent());
      }
      await p.locator('#examples button').first().click();
      assert.deepEqual(await recipe(),initial);
      await p.locator('nav a').last().click();
      assert.match(p.url(),/scenes\/inventory\/index\.html/);
      await p.close();
      console.log(width, 'px · 16 comparisons, 8 detail views, 36 images, 8 controls, 5 examples, JSON replay and exit');
    }
    assert.deepEqual(errors,[]);
  } finally { await b.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
