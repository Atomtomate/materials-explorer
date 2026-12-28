'use strict';
// node desk/materials/studio/composer/qa/concepts.cjs
const assert = require('node:assert/strict');
const path = require('node:path');
const {launch, file, settle} = require('../../../../../tools/browser.cjs');
const {concepts, examples, sources} = require('../../concepts/library.js');
const home = file(path.resolve(__dirname, '../../../../../index.html'));

(async () => {
  const browser = await launch();
  try {
    const context = await browser.newContext({offline: true});
    const faults = [];
    context.on('weberror', e => faults.push(e.error().message));
    context.on('request', r => { if (/^https?:/.test(r.url())) faults.push(r.url()); });
    context.on('requestfailed', r => { if (r.failure().errorText !== 'net::ERR_ABORTED') faults.push(r.url()); });
    // Keep the system clipboard untouched.
    await context.addInitScript(() => Object.defineProperty(navigator, 'clipboard', {
      value: {writeText: async text => { window.copied = text; }}
    }));
    const p = await context.newPage();
    p.setDefaultTimeout(7500);
    await p.goto(home);
    await p.getByRole('link', {name:'Concepts', exact:true}).click();
    const base = p.url();
    const current = async id => p.locator('#viewer[data-concept="' + id + '"]').waitFor();
    await current('roughness');
    await p.locator('#reveal').press('ArrowLeft');
    assert.equal(await p.inputValue('#reveal'), '49');
    await p.locator('#choices button').last().click();
    assert.equal(await p.inputValue('#reveal'), '0');
    await p.click('#copy');
    assert.equal(await p.evaluate(() => window.copied), await p.textContent('#prompt'));
    await p.fill('#query','floating');
    await current('contact');
    await p.fill('#query','zzz-no-match');
    await p.locator('#empty').waitFor();
    await p.click('#empty .reset');
    await current('roughness');
    const {execute} = require('../operations.cjs');
    const long = 'metal '.repeat(20)+'reflections on a polished brass gauge';
    for (const q of ['The handle looks detached from the drawer','glare hides the reading','my brass looks fake',
      'glare, plastic, floating pull, steam, storm clouds, rolling terrain',long,'metal '.repeat(39)+'glints']) {
      await p.goto(base+'#'+new URLSearchParams({q}));
      await p.waitForFunction(value=>document.querySelector('#query').value===value,q);
      const shown = await p.locator('#results a').evaluateAll(as=>as.map(a=>new URLSearchParams(a.hash.slice(1)).get('concept')));
      assert.deepEqual(shown,execute('catalog',{concepts:{q}}).items.map(c=>c.id),q);
    }
    await p.fill('#query',long);
    assert.equal(await p.inputValue('#query'),long);
    const briefs = require('./discovery.json');
    const shortlists = await p.evaluate(tasks => tasks.map(q=>
      ConceptMatcher.search(q).rows.map(c=>c.id)), briefs.map(b=>b.task));
    for (const [i,{task,want,avoid=[]}] of briefs.entries()) {
      for (const id of want) assert.ok(shortlists[i].includes(id),task);
      for (const id of avoid) assert.ok(!shortlists[i].includes(id),task);
    }
    // Exercise the actual input, URL and camera or material evidence in
    // addition to checking all of the phrases against the browser matcher.
    for (const {task,first,object:study} of briefs.filter(row=>row.first)) {
      await p.fill('#query',task);
      await current(first);
      await p.locator('#viewer[data-demo="'+study+'"]').waitFor();
      assert.equal(await p.textContent('#heading'),'Suggested techniques');
      assert.equal(await p.locator('#diagnosis a').count(),1);
      assert.ok(await p.evaluate(async()=>{
        const pair=document.querySelectorAll('#images img');
        await Promise.all([...pair].map(image=>image.decode()));
        return pair.length===2 && pair[0].src!==pair[1].src;
      }));
      await p.press('#query','Enter');
      await p.waitForFunction(()=>new URLSearchParams(location.hash.slice(1)).has('concept'));
      const selected=p.url();
      const target=await p.locator('#diagnosis a').evaluate(a=>a.href);
      await p.click('#diagnosis a');
      await p.waitForURL(url=>url.pathname===new URL(target).pathname);
      await p.goBack();
      await p.locator('#viewer[data-demo="'+study+'"]').waitFor();
      assert.equal(p.url(),selected);
      assert.equal(await p.inputValue('#query'),task);
    }
    const finishes = require('./concepts-finishes.json');
    const {studies} = require('../../scenes/inventory/reviews.json');
    for (const {task,subjects,trial='roughness'} of finishes) {
      await p.fill('#query',task);
      await p.press('#query','Enter');
      const links = p.locator('#diagnosis a');
      assert.deepEqual(await links.evaluateAll(as=>as.map(a=>a.hash)),subjects.map(id=>'#item='+id+'&method='+trial));
      for (const [i,id] of subjects.entries()) {
        if (i) await p.click('#results a[href*="concept=roughness"]');
        const viewer = p.locator('#viewer[data-demo="'+id+'-'+trial+'"]');
        await viewer.waitFor();
        const study = studies.find(s=>s.id===id);
        const {left,right} = study.comparisons.find(c=>c.id===trial);
        const expected = [left,right].map(side=>new URL(side.src,new URL('../scenes/inventory/',base)).href);
        const urls = await p.locator('#images img').evaluateAll(async images=>{
          await Promise.all(images.map(img=>img.decode()));
          return images.map(img=>img.src);
        });
        assert.deepEqual(urls,expected);
        assert.deepEqual(await p.locator('#choices button:not(:nth-child(2))').allTextContents(),[left.label,right.label]);
        await p.waitForFunction(()=>{
          const img=document.querySelector('#images img');
          return img && Math.abs(img.width/img.height-img.naturalWidth/img.naturalHeight)<.01;
        });
        if (subjects.length===1) {
          await links.first().click();
          await p.locator('#method-proof[data-study="'+id+'"][data-comparison="'+trial+'"]').waitFor();
          assert.deepEqual(await p.locator('#method-proof img').evaluateAll(images=>images.map(img=>img.src)),expected);
          await p.goBack();
          await viewer.waitFor();
          if (trial!=='roughness') {
            const q = task.toLowerCase();
            await p.goto('about:blank');
            await p.goto(base+'#'+new URLSearchParams({q}));
            await viewer.waitFor();
            assert.equal(await p.inputValue('#query'),q);
            assert.deepEqual(await p.locator('#images img').evaluateAll(imgs=>imgs.map(img=>img.src)),expected);
          }
        }
      }
    }
    await p.goto(base);
    await current('roughness');
    assert.ok(await p.isHidden('#diagnosis'));
    for (const [source, {terms}] of Object.entries(sources)) {
      await p.selectOption('#collection',source);
      const ids = Object.keys(terms);
      await current(ids[0]);
      assert.equal(await p.locator('#results a').count(), ids.length);
      await p.click('#previous');
      await current(ids.at(-1));
      await p.goBack();
      await current(ids[0]);
    }
    for (const width of [1366, 320]) {
      await p.setViewportSize({width, height:820});
      await settle(p);
      for (const id of ['pbr','roughness']) {
        await p.goto(base+'#concept='+id+'&q='+encodeURIComponent(finishes[2].task));
        await current(id);
        assert.equal(await p.locator('#diagnosis a:visible').count(),2);
        assert(await p.evaluate(async()=>{
          await Promise.all([...document.querySelectorAll('#images img')].map(img=>img.decode()));
          return document.documentElement.scrollWidth <= innerWidth + 1;
        }),id+' finish at '+width);
      }
      for (const {id, title, related} of concepts) {
        await p.goto(base + '#concept=' + id);
        await current(id);
        assert.equal(await p.textContent('#name'), title);
        assert.equal(await p.locator('#related a').count(), related.length);
        assert.equal(await p.evaluate(async () => {
          const images = [...document.querySelectorAll('#images > *')];
          for (const image of images) if (image.decode) await image.decode();
          return images.length === 2 && document.documentElement.scrollWidth <= innerWidth + 1 &&
            (!images[0].toDataURL || images[0].toDataURL() !== images[1].toDataURL());
        }), true, id + ' at ' + width);
      }
    }
    await p.click('#browse');
    await p.locator('summary').first().click();
    await p.getByRole('link', {name:'PBR materials', exact:true}).click();
    await current('pbr');
    assert.equal(await p.isVisible('#index'), false);
    await p.locator('#studies a').first().click();
    await p.locator('#cuff .concepts').waitFor();
    for (const [id, row] of Object.entries(examples)) {
      assert.deepEqual(await p.locator('#' + id + ' .concepts a').evaluateAll(links =>
        links.map(a => new URLSearchParams(a.hash.slice(1)).get('concept'))), row.concepts);
    }
    await p.locator('#cuff fieldset label').last().click();
    await p.locator('#cuff .concepts a').first().click();
    await current('pbr');
    await p.goBack();
    assert.ok(await p.locator('#cuff input').last().isChecked());
    assert.deepEqual(faults, []);
    console.log('Offline navigation, '+briefs.length+' discovery cases, '+finishes.length+' finish queries, study links, caption order, prompt, slider, comparisons and gallery return passed.');
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
