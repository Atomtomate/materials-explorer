'use strict';
// From Studio run node scenes/studies/reading_lamp/check-form.cjs [--screenshots].
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {fileURLToPath} = require('node:url');
const {launch, file, settle} = require('../../../../../../tools/browser.cjs');
const home = file(path.join(__dirname,'form.html'));
const scratch = path.resolve(__dirname,'../../../.work/study-reading_lamp/page');
fs.mkdirSync(scratch,{recursive:true});
process.chdir(scratch);
process.env.TMP = process.env.TEMP = process.env.TMPDIR = scratch;

(async () => {
  const browser = await launch();
  try {
    const context = await browser.newContext({offline:true});
    const faults = [];
    context.on('weberror', err => faults.push(err.error().message));
    context.on('request', r => { if (/^https?:/.test(r.url())) faults.push(r.url()); });
    context.on('requestfailed', r => { if (r.failure().errorText !== 'net::ERR_ABORTED') faults.push(r.url()); });
    const page = await context.newPage();
    const shot = async name => {
      if (process.argv.includes('--screenshots')) await page.screenshot({path:'form-'+name+'.png',fullPage:true});
    };
    const loaded = async () => {
      await page.waitForSelector('#message',{state:'hidden'});
      await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())));
    };
    const fits = async () => assert.equal(await page.evaluate(() =>
      document.documentElement.scrollWidth <= innerWidth+1 &&
      [...document.querySelectorAll('.controls,.under,#well,#strip,#capture,.finish-studies,.treatments,dialog[open]')].every(e =>
        e.scrollWidth <= e.clientWidth+1 && e.getBoundingClientRect().right <= innerWidth+1)),true,page.url());
    const at = async scale => {
      const shown = await page.evaluate(() => ['before','after'].map(key => {
        const img = document.getElementById(key);
        const r = img.getBoundingClientRect();
        return [img.clientWidth/img.naturalWidth,img.clientHeight/img.naturalHeight,img.offsetLeft,img.offsetTop,r.x,r.y];
      }));
      assert.deepEqual(shown[0],shown[1]);
      assert.deepEqual(shown[0].slice(0,2),[scale,scale]);
      return shown[0].slice(2,4);
    };
    const verifyCrops = async () => {
      const positions = await page.locator('.sample img').evaluateAll(imgs => imgs.map(i =>
        [i.clientWidth-i.naturalWidth,i.clientHeight-i.naturalHeight,i.offsetLeft,i.offsetTop]));
      assert.equal(positions.length,3);
      assert.deepEqual(positions[0].slice(0,2),[0,0]);
      assert.deepEqual(positions[0],positions[1]);
      assert.deepEqual(positions[1],positions[2]);
    };
    await page.setViewportSize({width:1366,height:768});
    await page.goto(home);
    await loaded();
    const {views,sources,macros,enamel,optics} = await page.evaluate(() => window.LAMP_FORM);
    assert.ok(views.length >= 2 && sources.length > 0);
    assert.equal(await page.getAttribute('.return','href'),'index.html');
    assert.deepEqual(macros.map(m=>m.id).sort(),['clutch','hem','seat']);
    async function checkPlates(id,pairs,leftCaption,rightCaption,detail) {
      const section = page.locator('#'+id);
      assert.equal(pairs.length,2);
      const expected = pairs.flatMap(p => [p.control,p.trial]);
      const notes = pairs.map(p => p.note);
      if (detail) {
        expected.push(detail.file);
        notes.push(detail.note);
      }
      assert.equal(new Set(expected).size,expected.length);
      assert.deepEqual(await section.locator('.pairs h3').allTextContents(),pairs.map(p => p.label));
      const links = await section.locator('a').evaluateAll(nodes => nodes.map(link => {
        const img = link.querySelector('img');
        const {x,y,width,height} = img.getBoundingClientRect();
        return {href:link.getAttribute('href'),src:img.getAttribute('src'),target:link.target,
          caption:link.textContent,ratio:img.naturalWidth/img.naturalHeight,x,y,width,height};
      }));
      assert.equal(links.length,expected.length);
      links.forEach((plate,i) => {
        assert.equal(plate.href,'evidence/' + expected[i]);
        assert.equal(plate.src,plate.href);
        assert.equal(plate.target,'_blank');
        assert.ok(plate.width >= 135 && Math.abs(plate.ratio - 1.5) < .002,plate.href);
        if (i>=2*pairs.length || i%2) return;
        const right = links[i+1];
        assert.ok(plate.caption.startsWith(leftCaption));
        assert.ok(right.caption.startsWith(rightCaption));
        assert.ok(plate.x+plate.width <= right.x && plate.y === right.y &&
          Math.abs(plate.height-right.height) < 1);
      });
      assert.deepEqual(await section.locator('.finding').allTextContents(),notes);
      if (process.argv.includes('--screenshots')) {
        await section.screenshot({path:'form-'+id+'-'+page.viewportSize().width+'.png'});
      }
    }
    async function checkMacros() {
      await checkPlates('enamel',enamel.pairs,'Smooth control','Fired enamel',enamel.bolt);
      await checkPlates('optics',optics,'Amber base','Pale enamel');
      await page.click('#macro-jump');
      await page.waitForSelector('#gallery');
      for (const m of macros) {
        assert.ok(m.span > 0 && m.target.length === 3 && m.target.every(Number.isFinite));
        const button = page.locator('[data-macro="' + m.id + '"]');
        const expected = 'evidence/' + m.file;
        assert.equal(await button.locator('img').getAttribute('src'),expected);
        const [bar,span] = await button.locator('.measure').evaluate(el => [
          el.firstElementChild.getBoundingClientRect().width / el.getBoundingClientRect().width,
          parseFloat(el.textContent)
        ]);
        assert.ok(Math.abs(bar - span/m.span)<.001);
        await button.click();
        await page.waitForSelector('#macro-screen[open]');
        assert.equal(await page.getAttribute('#macro-file','href'),expected);
        const size = await page.locator('#macro-stage img').evaluate(async img => {
          await img.decode();
          return [img.clientWidth,img.clientHeight,img.naturalWidth,img.naturalHeight];
        });
        assert.deepEqual(size.slice(0,2),size.slice(2));
        assert.ok(Math.abs(size[0]/size[1] - 1.5) < .002);
        assert.ok(await page.locator('#macro-stage').evaluate(node =>
          Math.abs(node.scrollWidth-node.clientWidth-2*node.scrollLeft) <= 2 &&
          Math.abs(node.scrollHeight-node.clientHeight-2*node.scrollTop) <= 2));
        if (m.id === 'hem' && process.argv.includes('--screenshots')) {
          await page.screenshot({path:'form-macro-' + page.viewportSize().width + '.png'});
        }
        await fits();
        await page.keyboard.press('Escape');
        await page.waitForSelector('#macro-screen',{state:'hidden'});
      }
    }
    assert.deepEqual(await page.locator('#links a').evaluateAll(rows => rows.map(a => a.getAttribute('href'))),
      sources.map(s => s.href));
    for (const {href} of sources) {
      const url = new URL(href,home);
      if (url.protocol === 'file:') assert.ok(fs.existsSync(fileURLToPath(url)),href);
    }
    await shot('desktop');
    await checkMacros();
    for (const view of views) {
      await page.click('[data-view="' + view.id + '"]');
      await loaded();
      assert.equal(view.frames.map(f=>f.id).join(''),'abc');
      const [a,b,c] = view.frames;
      assert.ok(view.camera && view.description && view.samples > 0);
      assert.ok(view.frames.every(f => f.note && Number.isInteger(f.triangles) && f.triangles > 0));
      assert.ok(b.triangles > a.triangles);
      assert.equal(c.triangles,b.triangles);
      assert.deepEqual(await page.locator('#strip .count').allTextContents(),
        view.frames.map(f=>f.triangles.toLocaleString('en-US')+' triangles'));
      await verifyCrops();
      for (const [left,right] of [[a,b],[b,c],[a,c]]) {
        await page.click('[data-pair="' + left.id + right.id + '"]');
        assert.equal(await page.getAttribute('#before','src'),'evidence/'+left.file);
        assert.equal(await page.getAttribute('#after','src'),'evidence/'+right.file);
        await page.click('#reverse');
        assert.equal(await page.getAttribute('#after','src'),'evidence/'+left.file);
        await page.click('#left-plate');
        assert.equal(await page.inputValue('#cut'),'100');
        await page.click('#right-plate');
        assert.equal(await page.inputValue('#cut'),'0');
        await page.click('#right-plate');
        await page.locator('#cut').press('ArrowRight');
        assert.equal(await page.inputValue('#cut'),'51');
        await fits();
      }
    }

    await page.setViewportSize({width:1024,height:690});
    await page.click('[data-pair="bc"]');
    await page.click('[data-scale="1"]');
    await settle(page);
    const origin = await at(1);
    const box = await page.locator('#window').boundingBox();
    const point = x => page.mouse.move(box.x + x*box.width,box.y + .4*box.height);
    await point(.5);
    await page.mouse.down();
    await point(.35);
    await page.mouse.up();
    assert.ok(Math.abs(Number(await page.inputValue('#cut'))-35) <= 1);
    await point(.65);
    await page.mouse.down();
    await point(origin[0] < -20 ? .8 : .5);
    await page.mouse.up();
    assert.notDeepEqual(await at(1),origin);
    await shot('native');
    await page.click('[data-scale="2"]');
    const before = await at(2);
    await page.locator('#move').press(before[0] < -20 ? 'ArrowLeft' : 'ArrowRight');
    assert.notDeepEqual(await at(2),before);
    await page.click('#enlarge');
    await page.waitForSelector('#screen[open]');
    await at(2);
    await fits();
    await page.keyboard.press('Escape');
    await page.waitForSelector('#dock #viewer');

    const old = await page.textContent('#location');
    await page.click('#choose');
    await page.waitForSelector('#target');
    await page.locator('#move').press('ArrowLeft');
    await page.keyboard.press('Escape');
    assert.equal(await page.textContent('#location'),old);
    await page.click('#choose');
    await page.locator('#move').press('ArrowLeft');
    await page.locator('#move').press('Enter');
    assert.notEqual(await page.textContent('#location'),old);
    await verifyCrops();
    const url = page.url();
    const zoomed = await at(2);
    await page.reload();
    await loaded();
    assert.equal(page.url(),url);
    assert.deepEqual(await at(2),zoomed);
    for (const width of [940,390,320]) {
      await page.setViewportSize({width,height:820});
      await page.click('[data-scale="0"]');
      await settle(page);
      await fits();
      await verifyCrops();
      if (width === 390) await shot('phone');
      if (width === 320) await checkMacros();
      await page.click('#enlarge');
      await page.click('[data-scale="1"]');
      await at(1);
      await fits();
      await page.click('#enlarge');
      await page.waitForSelector('#dock #viewer');
    }
    assert.deepEqual(faults,[]);
    console.log(views.length + ' offline triplets, ' + macros.length + ' macros, enamel and lighting pairs. Pairing, counts, native crops, pan, divider, zoom, links, reload and mobile layout passed.');
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
