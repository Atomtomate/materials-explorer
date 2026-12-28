'use strict';
// Run from Studio. No server, extensions, clipboard or user profile.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {file,launch,settle} = require('../../../../../../tools/browser.cjs');
const base = file(path.join(__dirname, 'index.html'));
const temp = path.resolve('.work/study-atlas');
fs.mkdirSync(path.join(temp,'.qa','downloads'), {recursive:true});
// Keep Chromium's temporary profile and the QA download on the same local
// workspace volume. Windows can cancel the save from an external temp folder.
if (process.platform==='win32') process.env.TEMP = process.env.TMP = temp;
process.chdir(temp);
(async () => {
  const b = await launch();
  try {
    const context = await b.newContext({offline:true,acceptDownloads:true});
    const errors = [];
    context.on('request', r => {if (/^https?:/.test(r.url())) errors.push(r.url());});
    context.on('requestfailed', r => {if(r.failure().errorText!=='net::ERR_ABORTED') errors.push(r.url());});
    context.on('weberror', err => errors.push(String(err.error())));
    for (const width of [1440,390,820,320]) {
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
      assert.equal(await p.locator('#pairs button').count(),19);
      assert.equal(await p.locator('#examples button').count(),5);
      assert.equal(initial.gatherings,12);
      assert.equal(initial.plate,'meridian');
      assert.deepEqual(await p.locator('#sizes img').evaluateAll(imgs=>imgs.map(img=>img.width)), [560,560,360,360,240,240]);
      const proportions = () => p.locator('img').evaluateAll(async images=>{
        await Promise.all(images.map(i=>i.decode()));
        return images.filter(i=>i.width && i.height &&
          Math.abs(i.height - i.width * i.naturalHeight / i.naturalWidth)>1.5)
          .map(i=>[i.getAttribute('src'),i.width,i.height]);
      });
      assert.deepEqual(await proportions(),[]);
      await p.locator('#edges').screenshot({path:'paper-desk-'+width+'.png'});
      await p.evaluate(()=>scrollTo(0,0));
      if(width===1440) {
        await p.locator('#sizes').screenshot({path:'sizes-'+width+'.png'});
        await p.evaluate(()=>scrollTo(0,0));
      }
      for (const [view,version,other,gate,light] of [
        ['edges','u','r','18','0615-off'],
        ['midnight','u','r','18','0000-on'],
        ['ends','u','t','cut','0615-off']
      ]) {
        const name = view[0].toUpperCase()+view.slice(1);
        await p.locator('#pairs').getByRole('button',{name,exact:true}).click();
        await p.locator('#imageB').evaluate(i=>i.decode());
        for (const [side,stamp] of [['B',version],['A',other]]) {
          const key = 'evidence/edge-'+stamp+'-'+gate+'-'+light+'.webp';
          assert.equal(await p.locator('#image'+side).getAttribute('src'),key);
        }
        assert.equal(await size(),width);
        if(view==='edges')await p.screenshot({path:'edges-'+width+'.png'});
      }
      await p.locator('#pairs button').first().click();
      await p.screenshot({path:'atlas-'+width+'.png',fullPage:true});
      await p.locator('#turn summary').click();
      assert.equal(await p.locator('#turn details[open] img').count(),2);
      await p.locator('#turn summary').click();
      const imgs = new Set();
      for (const btn of await p.locator('#pairs button').all()) {
        await btn.click();
        assert.deepEqual(await proportions(),[]);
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
      assert.equal(imgs.size,44);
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
      const room=p.locator('#mx-sections [data-mx-to=roomObjects]');
      if(!await room.isVisible())await p.click('#mx-toggle');
      await room.click();
      assert.match(p.url(),/scenes\/inventory\/index\.html/);
      await p.close();
      console.log(width, 'px · 19 comparisons, 8 detail views, 44 images, 8 controls, 5 examples, JSON replay and exit');
    }
    assert.deepEqual(errors,[]);
  } finally { await b.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
