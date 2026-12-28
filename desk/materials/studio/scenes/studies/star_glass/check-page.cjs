// Run from Studio with node scenes/studies/star_glass/check-page.cjs.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {launch, file, settle} = require('../../../../../../tools/browser.cjs');

(async () => {
  const scratch = path.resolve(__dirname, '../../../.work/study-star_glass/plate');
  fs.mkdirSync(scratch, {recursive:true});
  process.chdir(scratch);
  const browser = await launch();
  try {
    const context = await browser.newContext({offline:true});
    const faults = [];
    context.on('weberror', err => faults.push(err.error().message));
    context.on('request', req => { if (/^https?:/.test(req.url())) faults.push(req.url()); });
    context.on('requestfailed', req => { if (req.failure().errorText !== 'net::ERR_ABORTED') faults.push(req.url()); });
    const page = await context.newPage();
    page.setDefaultTimeout(15000);
    await page.goto(file(path.join(__dirname, 'index.html')));
    await settle(page);
    assert(await page.evaluate(() => {
      const ids = [...document.querySelectorAll('[id]')].map(node=>node.id);
      return new Set(ids).size === ids.length;
    }), 'Duplicate IDs in page');
    const compact = () => page.evaluate(() => document.documentElement.scrollWidth <= innerWidth);
    const output = async () => {
      const url = await page.getAttribute('#download','href');
      return JSON.parse(decodeURIComponent(url.slice(url.indexOf(',')+1)));
    };
    assert.equal(await page.getAttribute('#mx-sections [data-mx-to=roomObjects]', 'href'), '../../inventory/index.html#item=star-glass&card=1');
    const finishes = await page.evaluate(() => window.FINISH_TRIALS);
    assert(finishes?.length >= 5, 'Missing the whole register or a surface comparison in finish.js');
    assert.equal(await page.locator('#finish-choices button').count(), finishes.length);
    assert.equal(await page.locator('nav a[href="#finish"]').count(), 1);
    for (const pair of finishes) {
      const read = side => fs.readFileSync(path.join(__dirname, pair[side]));
      assert(!read('control').equals(read('revised')), 'Duplicate finish images for ' + pair.name);
    }
    const trials = await page.evaluate(() => window.PHYSICAL_TRIALS);
    assert(trials?.length, 'Missing the physical trial records in trials.js');
    assert.equal(await page.locator('#physical-choices button').count(), trials.length);
    assert.equal(await page.textContent('#methods h2'), 'First optical trials');
    for (const width of [1440,320]) {
      await page.setViewportSize({width,height:900});
      for (const key of ['original','west','east','prism','brass','transit']) {
        await page.click('[data-view="' + key + '"]');
        assert.equal(await page.getAttribute('#current','src'), 'plates/' + key + '.webp');
        assert.equal(await page.getAttribute('#full-plate','href'), 'plates/' + key + '.webp');
        assert.equal(await page.isVisible('#edit'), key !== 'original');
        assert(await compact());
        if (key === 'original') continue;
        const pathName = 'examples/' + key + '.json';
        const expected = JSON.parse(fs.readFileSync(path.join(__dirname,pathName),'utf8'));
        assert.equal(await page.getAttribute('#settings','href'), pathName);
        await page.click('#edit');
        assert.deepEqual(await output(), expected);
        await page.press('#reading','Escape');
      }
      await page.click('#compare');
      await page.selectOption('#against','brass');
      assert.equal(await page.getAttribute('#reference','src'), 'plates/brass.webp');
      assert.equal(await page.textContent('#change'), 'Scale brass → ink');
      await page.press('#bench input','Home');
      await page.press('#bench input','ArrowRight');
      assert.equal(await page.inputValue('#bench input'), '1');
      await page.click('#compare');
      await page.click('#edit');
      if (width === 1440) {
        await page.evaluate(() => {
          const slider = document.querySelector('#reading');
          for (let i=0; i<=500; i++) {
            slider.value = i / 10;
            slider.dispatchEvent(new Event('input',{bubbles:true}));
            const [a,b] = document.querySelectorAll('#rule line.match');
            const [degree,index] = document.querySelectorAll('#rule text.match');
            if (a.x1.baseVal.value !== b.x1.baseVal.value || +index.textContent !== i%10 ||
                +degree.textContent !== Math.floor(i/10) + i%10 ||
                JSON.parse(document.querySelector('#json').textContent).readingDeg !== i/10)
              throw new Error('Vernier mismatch at ' + i/10);
          }
        });
      }
      for (const value of ['50.1','-1','1.25','']) {
        await page.fill('#degrees',value);
        assert.equal(await page.isVisible('#download'), false);
      }
      await page.fill('#degrees','13.5');
      await page.press('#reading','ArrowLeft');
      await page.selectOption('#cut','prism');
      await page.selectOption('#scale','brass');
      assert.deepEqual(await output(), {readingDeg:13.4,scale:'brass',cut:'prism'});
      assert.equal(await page.isVisible('#match'), false);
      await page.click('#reset');
      await page.press('#reading','End');
      await page.click('#match');
      assert.equal(await page.getAttribute('#current','src'), 'plates/east.webp');
      const zoom = {bearing:['crown','collet'], vernier:['vernier','dial'], glass:['crystal','opal']};
      for (const [part,details] of Object.entries(zoom)) {
        await page.click('[data-sequence="'+part+'"]');
        for (const [i,name] of ['transit',...details].entries()) {
          const button = page.locator('[data-distance="'+i+'"]');
          await button.click();
          const src = 'plates/'+name+'.webp';
          assert.equal(await button.getAttribute('aria-pressed'),'true');
          assert.equal(await button.locator('img').getAttribute('src'),src);
          assert.equal(await page.getAttribute('#zoom-plate','href'),src);
          const img = page.locator('#zoom-plate img');
          assert.equal(await img.getAttribute('src'),src);
          const [w,h] = await img.evaluate(async el => {
            await el.decode();
            return [el.naturalWidth,el.naturalHeight];
          });
          assert.equal(w/h,i === 0 ? 1 : 1.5);
          const span = parseFloat(await button.locator('small').textContent());
          await page.waitForFunction(text => document.querySelector('#zoom-size').textContent === text,
            w+' × '+h+' · '+(w/span).toFixed(1)+' px/mm');
          assert(await page.textContent('#zoom-note'));
          assert(await compact());
        }
      }
      const finishView = page.locator('#finish-view');
      const stageBox = () => finishView.evaluate(el => [el.offsetTop, el.offsetWidth, el.offsetHeight]);
      const initialBox = await stageBox();
      for (const [index,pair] of finishes.entries()) {
        await page.click('[data-finish="'+index+'"]');
        assert.equal(await page.textContent('#finish-title'),pair.title);
        assert.equal(await page.isVisible('#finish-light'),!!pair.lighting);
        assert.equal(await page.textContent('#finish-note'),pair.note);
        for (const [i,side] of ['control','revised'].entries()) {
          const link = page.locator('#finish-' + side);
          assert.equal(await link.getAttribute('href'),pair[side]);
          assert((await link.textContent()).includes(pair.labels[i]));
          const img = finishView.locator(i === 0 ? '.left' : 'img:not(.left)');
          assert.equal(await img.getAttribute('src'),pair[side]);
          assert.deepEqual(await img.evaluate(async el => {
            await el.decode();
            return [el.naturalWidth,el.naturalHeight];
          }), [pair.width,pair.height]);
        }
        assert.deepEqual(await stageBox(),initialBox);
        assert(await compact());
      }
      const slider = finishView.locator('input');
      await slider.press('Home');
      await slider.press('ArrowRight');
      for (const mode of ['control','revised','split']) {
        await page.click('[data-finish-mode="'+mode+'"]');
        assert.equal(await slider.isVisible(),mode === 'split');
        assert.deepEqual(await stageBox(),initialBox);
        if (mode === 'split') continue;
        const img = finishView.locator('img:visible');
        assert.equal(await img.getAttribute('src'),finishes.at(-1)[mode]);
        assert.equal(await img.evaluate(el => getComputedStyle(el).clipPath),'none');
      }
      assert.equal(await slider.inputValue(),'1');
      for (const [index,pair] of trials.entries()) {
        await page.click('[data-physical="'+index+'"]');
        assert.equal(await page.textContent('#physical-title'),pair.title);
        assert.equal(await page.textContent('#physical-method'),pair.method);
        assert.equal(await page.textContent('#physical-finding'),pair.finding);
        assert.equal(await page.textContent('#physical-spec'),pair.width+' × '+pair.height+' px · '+pair.samples+' samples per image');
        await page.click('#paired');
        assert(await compact());
        for (const [i,side] of ['control','revised'].entries()) {
          const link = page.locator('#physical-' + side);
          assert.equal(await link.getAttribute('href'),pair[side]);
          assert.equal(await link.locator('.count').textContent(),pair.counts[i].toLocaleString('en-US')+' triangles');
          const img = link.locator('img');
          assert.equal(await img.getAttribute('src'),pair[side]);
          assert.deepEqual(await img.evaluate(async el => {
            await el.decode();
            return [el.naturalWidth,el.naturalHeight];
          }),[pair.width,pair.height]);
          const box = await img.boundingBox();
          assert(box.width > 0 && Math.abs(box.height - box.width*pair.height/pair.width) < 1);
        }
        await page.click('#split-pair');
        assert.equal(await page.getAttribute('#physical-view .left','src'),pair.control);
        assert.equal(await page.getAttribute('#physical-view img:not(.left)','src'),pair.revised);
        const box = await page.locator('#physical-view').boundingBox();
        assert(box.width > 0 && Math.abs(box.height - box.width*pair.height/pair.width) < 1);
        await page.press('#physical-view input','End');
        await page.press('#physical-view input','ArrowLeft');
        assert.equal(await page.inputValue('#physical-view input'),'99');
        assert(await compact());
      }
      for (const subject of ['facets','quiet','wear']) {
        await page.click('[data-trial="'+subject+'"]');
        const angles = subject==='wear' ? ['crown'] : ['transit','detail'];
        for (const view of angles) {
          if (view!=='crown') await page.click('[data-angle="'+view+'"]');
          assert.equal(await page.getAttribute('#control','src'),'plates/method-'+view+'-without-'+subject+'.webp');
          assert.equal(await page.getAttribute('#treated','src'),'plates/method-'+view+'.webp');
          await page.evaluate(async () => Promise.all([...document.querySelectorAll('#method-view img')].map(img=>img.decode())));
          await page.press('#method-view input','Home');
          await page.press('#method-view input','ArrowRight');
          assert.equal(await page.inputValue('#method-view input'),'1');
          assert(await compact());
        }
      }
      for (const details of await page.locator('#details details').all()) {
        await details.locator('summary').click();
        assert(await compact());
        assert(await details.evaluate(d => d.open));
        await details.locator('summary').click();
      }
      for (const size of [560,360,240]) {
        await page.click('[data-size="' + size + '"]');
        const rect = await page.locator('.sizes img').first().boundingBox();
        const available = await page.locator('.sizes').boundingBox();
        assert.equal(Math.round(rect.width),Math.round(Math.min(size, available.width)));
        assert(await compact());
      }
      await page.press('#room-view input','End');
      assert.equal(await page.inputValue('#room-view input'),'100');
    }
    await page.evaluate(async () => {
      await Promise.all([...document.images].map(img => { img.loading='eager'; return img.decode(); }));
    });
    assert.deepEqual(faults, []);
    console.log('Offline Star glass · three camera sequences, '+finishes.length+' surface pairs, '+trials.length+' physical pairs, all images, five settings files, 501 readings, custom JSON, five dividers and three sizes passed at desktop and phone widths.');
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
