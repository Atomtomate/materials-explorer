'use strict';
// From Studio run node scenes/studies/reading_lamp/check-finish.cjs [--screenshots].
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {fileURLToPath} = require('node:url');
const {launch,file,settle} = require('../../../../../../tools/browser.cjs');
const home = file(path.join(__dirname,'finish.html'));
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
    const shot = async (name,fullPage=false) => {
      if (process.argv.includes('--screenshots')) await page.screenshot({path:'finish-'+name+'.png',fullPage});
    };
    const loaded = async () => {
      await page.waitForSelector('#message',{state:'hidden'});
      await page.evaluate(() => Promise.all([...document.images].map(img => img.decode())));
      await settle(page);
    };
    const fits = async () => {
      const problem = await page.evaluate(() => {
        const selectors = '.controls,.inspection,.canvas,.variation,.held,.under,#well,#tiles,#capture,dialog[open]';
        return [...document.querySelectorAll(selectors)].filter(e => e.scrollWidth > e.clientWidth+1 ||
          e.getBoundingClientRect().right > innerWidth+1).map(e => e.className || e.id);
      });
      assert.deepEqual(problem,[],page.url()+' at '+page.viewportSize().width+' px');
      assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth+1));
      assert.ok((await page.locator('#window').boundingBox()).height > 90);
    };
    const aligned = async scale => {
      const info = await page.locator('#window img').evaluateAll(imgs => imgs.map(img => {
        const r = img.getBoundingClientRect();
        return [r.x,r.y,r.width,r.height,img.naturalWidth,img.naturalHeight,img.offsetLeft,img.offsetTop];
      }));
      assert.equal(info.length,2);
      assert.deepEqual(info[0],info[1]);
      const [, ,w,h,nw,nh,x,y] = info[0];
      if (scale) assert.deepEqual([w,h],[nw*scale,nh*scale]);
      assert.ok(Math.abs(w/h-nw/nh) < .01);
      const crops = await page.locator('#tiles .detail img').evaluateAll(imgs =>
        imgs.map(img => [img.offsetLeft,img.offsetTop,img.clientWidth,img.clientHeight]));
      for (const [cx,cy,cw,ch] of crops) assert.deepEqual([cx,cy,cw,ch],[...crops[0].slice(0,2),nw,nh]);
      return [x,y,...crops[0].slice(0,2)];
    };
    await page.setViewportSize({width:1366,height:768});
    await page.goto(home);
    await loaded();
    const {frames,samples} = await page.evaluate(() => window.LAMP_FINISH);
    const usable = frames.filter(f => !f.linkOnly);
    for (const f of frames) assert.ok(fs.existsSync(fileURLToPath(new URL(f.file,home))),f.file);
    assert.deepEqual(await page.locator('#tiles a:not(#bench)').evaluateAll(nodes => nodes.map(n => n.getAttribute('href'))),
      usable.map(f => f.file));
    for (const link of await page.locator('#bench,#sequence a').all()) {
      assert.equal(await link.getAttribute('href'),await link.locator('img').getAttribute('src'));
    }
    const verify = async (axis,fixed,left,right) => {
      const params = new URL(page.url()).searchParams;
      const hash = new URLSearchParams(new URL(page.url()).hash.slice(1));
      assert.equal([...params].length,0);
      assert.deepEqual([hash.get(axis),hash.get('left'),hash.get('right')],[fixed,left,right]);
      const variable = axis === 'light' ? 'finish' : 'light';
      const valid = usable.filter(f => f[axis] === fixed);
      assert.deepEqual(await page.locator('#right option').evaluateAll(rows => rows.map(e => e.value).sort()),
        valid.map(f => f[variable]).sort());
      for (const [index,id] of ['left','right'].entries()) {
        const expected = valid.find(f => f[variable] === [left,right][index]);
        assert.equal(await page.inputValue('#'+id),[left,right][index]);
        assert.equal(await page.getAttribute(index ? '#after' : '#before','src'),expected.file);
        assert.equal(await page.getAttribute('#'+id+'-open','href'),expected.file);
        const n = expected.samples ?? samples;
        if (n) assert.ok((await page.textContent('#capture')).includes(n+' samples'));
      }
      await aligned();
    };
    await shot('desktop',true);
    await fits();
    await verify('light','dawn','current','coined');
    await page.selectOption('#right','rough');
    await verify('light','dawn','current','rough');
    await page.selectOption('#left','rough');
    await verify('light','dawn','rough','current');
    if (usable.some(f => f.finish === 'earlier')) {
      await page.selectOption('#right','earlier');
      await verify('light','dawn','rough','earlier');
    }
    await page.click('#fixed [data-id="rake"]');
    await verify('light','rake','current','coined');
    await page.click('[data-fixed="finish"]');
    await verify('finish','current','dawn','rake');
    await page.setViewportSize({width:320,height:720});
    await settle(page);
    await fits();
    await page.click('#fixed [data-id="coined"]');
    await verify('finish','coined','dawn','rake');
    await shot('phone-lighting');
    await page.setViewportSize({width:1366,height:768});
    await page.click('#fixed [data-id="formed"]');
    await verify('finish','formed','dawn','rake');
    await page.click('#reverse');
    await verify('finish','formed','rake','dawn');
    await page.click('#left-plate');
    assert.equal(await page.inputValue('#cut'),'100');
    await page.click('#right-plate');
    assert.equal(await page.inputValue('#cut'),'0');
    await page.click('#right-plate');
    await page.locator('#cut').press('ArrowRight');
    assert.equal(await page.inputValue('#cut'),'51');
    const region = await page.locator('#window').boundingBox();
    const point = x => page.mouse.move(region.x+region.width*x,region.y+region.height*.4);
    await point(.51);
    await page.mouse.down();
    await point(.62);
    await page.mouse.up();
    assert.ok(Math.abs(Number(await page.inputValue('#cut'))-62)<=1);
    await page.click('[data-scale="1"]');
    const before = await aligned(1);
    await page.locator('#move').press('ArrowLeft');
    const shifted = await aligned(1);
    assert.equal(shifted[0]-before[0],16);
    assert.equal(shifted[2]-before[2],16);
    await point(.1);
    await page.mouse.down();
    await point(.2);
    await page.mouse.up();
    const dragged = await aligned(1);
    assert.ok(Math.abs(dragged[0]-shifted[0]-region.width*.1)<2);
    assert.equal(dragged[0]-shifted[0],dragged[2]-shifted[2]);
    assert.ok(Math.abs(Number(await page.inputValue('#cut'))-62)<=1);
    await page.click('[data-scale="2"]');
    await page.locator('#move').press('Shift+ArrowUp');
    const zoomed = await aligned(2);
    const url = page.url();
    await page.reload();
    await loaded();
    assert.equal(page.url(),url);
    assert.deepEqual(await aligned(2),zoomed);
    await shot('lighting');
    await page.goto(home+'#light=dawn&left=current&right=coined');
    await page.waitForFunction(() => document.getElementById('right').value === 'coined');
    await loaded();
    for (const [width,height] of [[1366,768],[1024,690],[902,820],[390,844],[320,720],[720,360]]) {
      await page.setViewportSize({width,height});
      await page.click('[data-scale="0"]');
      await settle(page);
      await fits();
      if (width === 390) await shot('phone',true);
      await page.click('#enlarge');
      await page.waitForSelector('#screen[open]');
      await page.click('[data-scale="1"]');
      await settle(page);
      await aligned(1);
      await fits();
      if ([1366,320,720].includes(width)) await shot('expanded-'+width);
      await page.keyboard.press('Escape');
      await page.waitForSelector('#dock #viewer');
    }
    assert.deepEqual(faults,[]);
    console.log(usable.length+' aligned offline frames. Both control axes, sparse options, scale, shared crops, keys, links, reload and responsive layouts passed.');
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
