'use strict';
// Browser check for the illustrated guide. No rendering, project writes or network.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('playwright');
const topics=require('./observations.js');
test('Field notes work by file URL, on narrow screens and on paper',async()=>{
  const browser=await chromium.launch({headless:true,
    ...(!fs.existsSync(chromium.executablePath())?{channel:'chrome'}:{})});
  const errors=[];
  try {
    const page=await browser.newPage();
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',r=>errors.push(r.url()));
    const entry=pathToFileURL(path.join(__dirname,'index.html')).href;
    await page.goto(entry);
    await page.evaluate(()=>document.fonts.ready);
    assert.deepEqual(errors,[]);
    const checkLayout=async()=>{
      const issues=await page.evaluate(()=>{
        const issues=[];
        if(document.documentElement.scrollWidth>innerWidth)issues.push('horizontal overflow');
        for(const img of document.querySelectorAll('article img')){
          if(!img.complete||!img.naturalWidth)issues.push(img.src);
        }
        for(const a of document.querySelectorAll('#topics a, article:not([hidden]) table, footer')){
          const box=a.getBoundingClientRect();
          if(box.left<-.1||box.right>innerWidth+.1)issues.push(a.outerHTML.slice(0,85));
        }
        return issues;
      });
      assert.deepEqual(issues,[]);
    };
    const preview=process.env.TIDE_GATE_PREVIEW;
    if(preview)fs.mkdirSync(preview,{recursive:true});
    const save=async name=>{if(preview)await page.screenshot({path:path.join(preview,name+'.png'),fullPage:true});};
    for (const width of [1366,800,375,320]) {
      await page.setViewportSize({width,height:width>500?850:740});
      for(const o of topics){
        await page.locator('#topics a[href="#'+o.key+'"]').click();
        await page.waitForFunction(title=>document.querySelector('article:not([hidden]) h2').textContent===title,o.title);
        const current=page.locator('article:not([hidden])');
        assert.equal(await current.count(),1);
        assert.equal(await current.locator('tbody tr').count(),o.readings.length);
        await checkLayout();
        if(width===1366||width===375) {
          await page.evaluate(()=>window.scrollTo(0,0));
          await save(o.key+'-'+width);
        }
        const rects=await current.locator('.pair img').evaluateAll(imgs=>imgs.map(i=>i.naturalWidth/i.naturalHeight));
        assert.equal(rects[0],rects[1]);
        await current.locator('.markToggle').click();
        assert.equal(await current.locator('svg:visible').count(),o.secondary?4:2);
        assert(await current.locator('svg').evaluateAll(svg=>svg.every(s=>{
          const img=s.previousElementSibling;
          return img.naturalWidth===s.viewBox.baseVal.width && img.naturalHeight===s.viewBox.baseVal.height;
        })));
        if(o.key==='sky'&&width===1366)await save('marks-'+width);
        await current.locator('.markToggle').click();
        await current.locator('.overlay').click();
        await page.waitForFunction(()=>[...document.querySelectorAll('#plateOverlay img')].every(i=>i.complete&&i.naturalWidth>0));
        assert(await page.locator('#plateOverlay').isVisible());
        await page.keyboard.press('ArrowLeft');
        assert.equal(await page.locator('#reveal').inputValue(),'49');
        await page.locator('#onlyB').click();
        assert.equal(await page.locator('#reveal').inputValue(),'0');
        await page.locator('#onlyA').click();
        assert.equal(await page.locator('#reveal').inputValue(),'100');
        await page.locator('#half').click();
        assert.equal(await page.locator('#reveal').inputValue(),'50');
        if(o.key==='glass'&&width===1366)await save('overlay-'+width);
        assert(await page.locator('#plateOverlay').evaluate(n=>n.scrollWidth<=n.clientWidth+1));
        await page.keyboard.press('Escape');
        assert(!await page.locator('#plateOverlay').isVisible());
        await current.locator('summary').click();
        await checkLayout();
        await current.locator('summary').click();
      }
    }
    await page.goto(entry+'#water');
    await page.waitForFunction(()=>document.querySelector('#topics [aria-current]').hash==='#water');
    assert.equal(await page.locator('article:not([hidden]) h2').innerText(),topics[2].title);
    await page.emulateMedia({media:'print'});
    const bytes=await page.pdf({preferCSSPageSize:true,printBackground:true});
    assert.equal((bytes.toString('latin1').match(/\/Type\s*\/Page\b/g)||[]).length,topics.length);
    assert.deepEqual(errors,[]);
  } finally {await browser.close();}
});
