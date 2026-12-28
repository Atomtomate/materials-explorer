'use strict';
// A local project check. Nothing is served and the page makes no network requests.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {chromium} = require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('playwright');

const here = path.resolve(__dirname,'..');
const url = pathToFileURL(path.join(here,'review.html')).href;
const dest = process.argv[2];
const chrome = process.env.CHROME_PATH || 'C:/Program Files/Google/Chrome/Application/chrome.exe';

async function main() {
  const browser = await chromium.launch({headless:true,args:['--disable-gpu'],
    ...(fs.existsSync(chrome)?{executablePath:chrome}:{})});
  try {
    const page = await browser.newPage({viewport:{width:1296,height:900}});
    const errors = [];
    page.on('pageerror', e=>errors.push(String(e)));
    page.on('requestfailed', r=>errors.push(r.url()+' '+r.failure().errorText));
    page.on('request', r=>{if(!/^(file|data):/.test(r.url())) errors.push(r.url())});
    await page.goto(url+'?blind');
    await page.evaluate(()=>document.fonts.ready);
    assert.equal(await page.isVisible('#notes'),false);
    assert.equal(await page.textContent('#leftLabel'),'');
    assert.equal(await page.textContent('#recipe'),'');
    const left = await page.getAttribute('#a','src');
    await page.click('#blind');
    assert.equal(await page.getAttribute('#a','src'),left);
    assert.equal(new URL(page.url()).searchParams.has('blind'),false);
    assert.equal(await page.isVisible('#notes'),true);
    assert.ok(await page.textContent('#leftLabel'));
    const count = await page.locator('#choose option').count();
    assert.ok(count>=2);
    assert.ok(await page.locator('#choose optgroup').count()>=3);
    for(const width of [1296,760,375,320]) {
      await page.setViewportSize({width,height:900});
      for(let i=0;i<count;i++) {
        await page.selectOption('#choose',String(i));
        await page.evaluate(()=>Promise.all(Array.from(document.images,p=>p.decode())));
        assert.equal(await page.isVisible('#notice'),false);
        const info=await page.evaluate(()=>({
          a:document.querySelector('#a').naturalWidth,b:document.querySelector('#b').naturalWidth,
          rows:document.querySelectorAll('#metrics tr').length,
          spill:document.documentElement.scrollWidth-innerWidth
        }));
        assert.ok(info.a>0 && info.a===info.b && info.rows>0 && info.spill<=0, JSON.stringify({width,i,info}));
        if(dest && !i) {
          fs.mkdirSync(dest,{recursive:true});
          await page.screenshot({path:path.join(dest,'viewer-'+width+'.png'),fullPage:true});
        }
      }
      await page.click('#slide');
      assert.equal(await page.isVisible('#pair'),false);
      await page.locator('#seam').press('Home');
      assert.ok((await page.locator('#over').evaluate(e=>e.style.clipPath)).includes('100%'));
      await page.locator('#seam').press('End');
      assert.ok(!(await page.locator('#over').evaluate(e=>e.style.clipPath)).includes('100%'));
      await page.click('#fill');
      assert.equal(await page.isVisible('#wipe'),false);
      assert.equal(await page.isVisible('#pair'),true);
      await page.click('#native');
    }
    await page.click('#blind');
    await page.selectOption('#choose','1');
    const saved=page.url();
    assert.equal(new URL(saved).searchParams.has('blind'),true);
    assert.ok(new URL(saved).searchParams.has('pair'));
    await page.reload();
    assert.equal(await page.isVisible('#notes'),false);
    assert.equal(await page.inputValue('#choose'),'1');
    await page.goto(url);
    assert.equal(await page.isVisible('#blindNote'),false);
    await page.setViewportSize({width:1280,height:940});
    for (const tag of ['clear-blue','oblique-double','cavity']) {
      await page.goto(url+'?pair='+tag);
      if(tag!=='cavity') await page.click('#fill');
      await page.evaluate(()=>Promise.all(Array.from(document.images,p=>p.decode())));
      assert.equal(await page.isVisible('#notice'),false);
      assert.equal(await page.evaluate(()=>glassPairs[+document.querySelector('#choose').value].id),tag);
      if(dest) await page.locator('#proof').screenshot({path:path.join(dest,tag+'.png')});
    }
    assert.deepEqual(errors,[]);
    console.log('Verified',count,'paired comparisons at four widths and both slider stops.');
  } finally { await browser.close(); }
}

main().catch(e=>{console.error(e);process.exitCode=1});
