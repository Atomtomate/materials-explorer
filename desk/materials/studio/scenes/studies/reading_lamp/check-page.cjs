'use strict';
// Run from Studio with node scenes/studies/reading_lamp/check-page.cjs [--screenshots].
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {launch, file, settle} = require('../../../../../../tools/browser.cjs');
const {views, defaultId} = require('./examples.js');
const concepts = require('../../../concepts/library.js');
const home = file(path.join(__dirname, 'index.html'));
const scratch = path.resolve(__dirname, '../../../.work/study-reading_lamp/page');
const saveShots = process.argv.includes('--screenshots');
fs.mkdirSync(scratch, {recursive:true});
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
    await context.addInitScript(() => Object.defineProperty(navigator, 'clipboard', {
      value: {writeText: async t => { window.copied = t; }}
    }));
    const p = await context.newPage();
    p.setDefaultTimeout(15000);
    const shot = async name => {
      if (saveShots) await p.screenshot({path:name + '.png',fullPage:true});
    };
    const hash = () => new URL(p.url()).hash;
    const upload = value => p.setInputFiles('#file', {
      name:'lamp.json', mimeType:'application/json', buffer:Buffer.from(JSON.stringify(value))
    });
    const dimensions = () => p.locator('#current').evaluate(async el => {
      await el.decode();
      return [el.naturalWidth, el.naturalHeight];
    });
    const noOverflow = async () => assert.equal(await p.evaluate(() =>
      document.documentElement.scrollWidth <= innerWidth + 1 &&
      [...document.querySelectorAll('dialog[open], #stage, .workspace, .tray')].every(el =>
        el.getBoundingClientRect().right <= innerWidth + 1 && el.scrollWidth <= el.clientWidth + 1)), true, p.url());

    await p.setViewportSize({width:1366,height:768});
    await p.goto(home);
    await settle(p);
    const base='../../inventory/index.html';
    const html=fs.readFileSync(path.join(__dirname,'index.html'),'utf8');
    assert(html.includes('class="return" href="'+base+'"'));
    assert.equal(await p.getAttribute('.return','href'),base+'#item=reading-lamp&card=1');
    await shot('desktop');
    for (const [width,height] of [[1024,640],[1280,720]]) {
      await p.setViewportSize({width,height});
      await settle(p);
      await noOverflow();
      assert.equal(await p.evaluate(() =>
        document.querySelector('#stage').getBoundingClientRect().bottom <= innerHeight &&
        document.querySelector('.workspace').getBoundingClientRect().bottom <= innerHeight + 50),true);
      await p.click('#edit');
      await noOverflow();
      assert.equal(await p.evaluate(() => document.querySelector('#editor').scrollHeight <= innerHeight),true);
      await p.keyboard.press('Escape');
    }
    for (const width of [560,360,240,0]) {
      await p.click('[data-width="' + width + '"]');
      const area = await p.locator('#stage').boundingBox();
      if (width) assert.equal(area.width,width);
      else assert.ok(area.width > 560);
      if (width && saveShots) {
        await dimensions();
        await p.locator('#stage').screenshot({path:'proof-'+width+'.png'});
      }
    }

    let count = 0;
    for (const view of views) {
      await p.click('#views button[value="' + view.id + '"]');
      let size;
      for (const f of view.frames) {
        await p.click('#examples button[value="' + f.id + '"]');
        assert.equal(await p.getAttribute('#current','src'),'evidence/' + f.file);
        assert.equal(await p.getAttribute('#open','href'),'evidence/' + f.file);
        const wh = await dimensions();
        if (size) assert.deepEqual(wh,size);
        size = wh;
        assert.ok(wh[0] > 0 && wh[1] > 0);
        await noOverflow();
        if (f.settings) {
          await p.click('#edit');
          assert.deepEqual(JSON.parse(await p.inputValue('textarea')), f.settings);
          assert.equal(await p.isEnabled('#show'),true);
          await p.keyboard.press('Escape');
        } else if (f.diagnostic) {
          assert.equal(f.settings,null);
          assert.equal(await p.isVisible('#edit'),false);
          assert.equal(await p.isVisible('#inspection'),true);
          assert.ok((await p.getAttribute('#concept','href')).endsWith('#concept=' + f.method));
        }
        count++;
      }
    }

    // Follow the guide as an offline reader would. Halfway leaves the
    // divider far from the only changed object in the room.
    const manual=fs.readFileSync(path.join(__dirname,'AGENT-GUIDE.md'),'utf8');
    for (const id of ['dawn','night']) {
      const match = [...manual.matchAll(/\]\(index\.html(#view=[^)]+)\)/g)].find(m =>
        new URLSearchParams(m[1].slice(1)).get('view') === id);
      assert(match,'Missing guide link to ' + id);
      await p.goto(home+match[1]);
      await p.waitForSelector('#views button[value="'+id+'"][aria-pressed=true]');
      assert.equal(await p.inputValue('#left'),'original');
      assert.equal(await p.inputValue('#right'),'atlas');
      assert.equal(await p.inputValue('#reveal'),'88');
      assert.equal(await p.isVisible('#wipe'),true);
      assert.deepEqual(await dimensions(),[1248,702]);
      await p.evaluate(()=>document.querySelector('#reference').decode());
      await noOverflow();
      if(saveShots)await p.locator('#stage').screenshot({path:'guide-'+id+'.png'});
    }

    await p.goto(home+'#view=beam&frame=lowered&ref=raised');
    await p.click('#guide');
    await p.locator('#reveal').press('ArrowLeft');
    assert.equal(await p.inputValue('#reveal'),'49');
    const before = hash();
    await p.reload();
    await settle(p);
    assert.equal(hash(),before);
    assert.equal(await p.isVisible('#aim'),true);
    assert.equal(await p.isVisible('#left-aim'),true);
    await shot('beam-comparison');
    await p.click('#swap-sides');
    assert.equal(await p.inputValue('#right'),'raised');
    assert.equal(await p.inputValue('#left'),'lowered');
    for (const [prefix, id] of [['#aim','raised'],['#left-aim','lowered']]) {
      const guide = views.find(v => v.id==='beam').frames.find(f => f.id===id).ray;
      const coords = await p.locator(prefix+' line').evaluate(line => ['x1','y1','x2','y2'].map(key =>
        Number(line.getAttribute(key))/(key[0]==='x' ? 1500 : 1000)));
      coords.forEach((v,i) => assert.ok(v>0 && v<1 && Math.abs(v-guide.flat()[i])<1e-6));
    }
    await p.click('#expand');
    await p.locator('#large #reveal').press('End');
    assert.equal(await p.inputValue('#reveal'),'100');
    await p.keyboard.press('Escape');
    await p.waitForSelector('#mount #stage');
    await p.click('#compare');
    await p.click('#edit');
    await p.click('#reset');
    assert.equal(await p.textContent('#height'),'233.0 mm');
    assert.equal(await p.textContent('#hit'),'277.0, 85.0 mm');
    await shot('editor');
    await p.fill('[name=angleDeg]','12.01');
    assert.equal(await p.isDisabled('#download'),true);
    assert.equal(await p.isDisabled('#show'),true);
    await p.fill('[name=angleDeg]','-6.75');
    await p.fill('[name=reachMm]','80.25');
    await p.selectOption('[name=shade]','cone');
    await p.selectOption('[name=finish]','jade');
    const custom = {angleDeg:-6.75,reachMm:80.25,shade:'cone',finish:'jade'};
    assert.equal(await p.isDisabled('#show'),true);
    await p.click('#copy');
    assert.deepEqual(await p.evaluate(() => JSON.parse(window.copied)),custom);
    const [download] = await Promise.all([p.waitForEvent('download'),p.click('#download')]);
    assert.deepEqual(JSON.parse(fs.readFileSync(await download.path(),'utf8')),custom);
    await p.keyboard.press('Escape');
    await upload(custom);
    await p.waitForSelector('#editor[open]');
    assert.deepEqual(JSON.parse(await p.inputValue('textarea')),custom);
    await p.keyboard.press('Escape');
    for (const invalid of [{foo:1}, {angleDeg:'2'}, {reachMm:82.01}, {finish:false}, {shade:'drum'}, []]) {
      await upload(invalid);
      await p.waitForSelector('#error');
      assert.equal(await p.isVisible('#editor'),false);
      await p.click('#examples button[value="atlas"]');
    }
    await upload({finish:'ink'});
    await p.click('#show');
    assert.equal(await p.getAttribute('#current','src'),'evidence/profile-ink.webp');

    async function checkMethods() {
      for (const [method, view, ref] of [['hierarchy','shade','unbanded'],['wear','pivot','clean'],['specular','pivot','nostrip']]) {
        const row = p.locator('#method-' + method);
        assert.equal(await row.locator('h3 a').textContent(), concepts.byId.get(method).title);
        assert.equal(await row.locator('h3 a').getAttribute('href'), '../../../concepts/index.html#concept=' + method);
        await row.locator('.test').click();
        await p.waitForFunction(id => document.getElementById('left').value === id, ref);
        assert.equal(await p.inputValue('#right'),'atlas');
        assert.equal(await p.getAttribute('#reference','src'),'evidence/' + view + '-' + ref + '.webp');
        assert.equal(await p.getAttribute('#current','src'),'evidence/' + view + '-atlas.webp');
        assert.equal(await p.isVisible('#wipe'),true);
        await row.locator('img').evaluateAll(imgs => Promise.all(imgs.map(img => img.decode())));
        await noOverflow();
      }
    }
    await checkMethods();
    await shot('concepts');

    for (const width of [940,390,320]) {
      await p.setViewportSize({width,height:820});
      await p.goto(home + '#view=profile&frame=' + defaultId);
      await settle(p);
      await noOverflow();
      assert.equal(await p.locator('#views button').evaluateAll(buttons => buttons.every(b =>
        b.getBoundingClientRect().left >= 0 && b.getBoundingClientRect().right <= innerWidth)),true);
      await shot('layout-' + width);
      await p.click('#edit');
      await noOverflow();
      await p.keyboard.press('Escape');
      for (const id of ['pivot','beam','night']) {
        await p.locator('.plates a[href*="' + id + '"]').click();
        await p.waitForSelector('#views button[value="'+id+'"][aria-pressed=true]');
        assert.equal(await p.isVisible('#wipe'),true);
        await noOverflow();
      }
      if (width === 320) await checkMethods();
    }
    assert.deepEqual(faults,[]);
    console.log(count + ' offline plates across ' + views.length + ' views. Widths, paired aim, exact replay, JSON, invalid edits, concept comparisons and phone navigation passed.');
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
