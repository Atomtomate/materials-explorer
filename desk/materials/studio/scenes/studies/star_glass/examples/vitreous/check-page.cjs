// Check the local page without a server or external requests.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const studio = path.resolve(__dirname,'../../../../..');
const {launch,file,settle} = require(path.join(studio,'../../../tools/browser.cjs'));

(async () => {
  const out = path.join(studio,'.work/study-star_glass/vitreous/viewer');
  fs.mkdirSync(out,{recursive:true});
  process.chdir(out);
  const browser = await launch();
  try {
    const context = await browser.newContext({offline:true});
    const faults = [];
    context.on('request', req => { if (/^https?:/.test(req.url())) faults.push(req.url()); });
    context.on('requestfailed', req => { if(req.failure().errorText!=='net::ERR_ABORTED') faults.push(req.url()); });
    context.on('weberror', err => faults.push(err.error().message));
    const page = await context.newPage();
    page.setDefaultTimeout(90000);
    await page.goto(file(path.join(__dirname,'index.html')));
    await settle(page);
    const decode = async selector => page.evaluate(async selector=>{
      const images=[...document.querySelectorAll(selector)];
      await Promise.all(images.map(img=>{img.loading='eager'; return img.decode();}));
      return images.map(img=>[img.naturalWidth,img.naturalHeight]);
    },selector);
    const images = await decode('img');
    assert(images.length>=11);
    for(const href of await page.evaluate(()=>[...document.links].map(a=>a.getAttribute('href')))){
      if(!href.startsWith('#')) assert(fs.existsSync(path.resolve(__dirname,href.split('#')[0])),href);
    }
    for(const width of [1440,1024,768,390,320]) {
      await page.setViewportSize({width,height:width>900?960:844});
      for(const [mode,w,h] of [['fit',1584,1152],['one',1584,1152],['phone',390,284],['joint',1110,970]]){
        await page.click('[data-mode="'+mode+'"]');
        assert.deepEqual(await decode('.pane img'),[[w,h],[w,h]]);
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow '+mode+' '+width);
        assert.equal(await page.locator('[data-mode][aria-pressed=true]').count(),1);
        assert(await page.evaluate(()=>[...document.querySelectorAll('#pair figure')].every(
          fig=>fig.querySelector('img').src===fig.querySelector('a').href)));
        if(mode==='one'){
          await page.evaluate(()=>{
            const a=document.querySelector('.pane');
            a.scrollTo(416,229);
          });
          await page.waitForFunction(()=>[...document.querySelectorAll('.pane')].every(
            p=>Math.abs(p.scrollLeft-416)<1 && Math.abs(p.scrollTop-229)<1));
        }
        if(mode==='phone' && (width>=1024||width===390)) assert.equal(await page.locator('.pane img').first().evaluate(
          img=>img.getBoundingClientRect().width),390);
        if((width===1440 && mode==='fit') || (width===390 && mode==='phone')){
          await page.evaluate(()=>scrollTo(0,0));
          await page.screenshot({path:path.join(out,'view-'+width+'.png')});
        }
      }
    }
    const gauge=page.locator('#trace input');
    const readGlass=()=>page.inputValue('#trace input').then(i=>Number(i));
    const thickness=()=>page.locator('#glass-mm').textContent();
    assert.equal(await readGlass(),505);
    assert.equal(await thickness(),'0.558 mm');
    for(const width of [1440,390,320]){
      await page.setViewportSize({width,height:width>900?960:844});
      await page.click('[data-station="peak"]');
      assert.equal(await thickness(),'0.691 mm');
      assert.equal(await page.locator('#trace button[aria-pressed=true]').count(),1);
      await page.click('[data-station="7.645"]');
      assert.equal(await readGlass(),782);
      assert.equal(await thickness(),'0.254 mm');
      await gauge.press('Home');
      assert.equal(await readGlass(),0);
      assert((await gauge.getAttribute('aria-valuetext')).includes('−7.995 mm'));
      await gauge.press('ArrowRight');
      assert.equal(await thickness(),'0.274 mm');
      await gauge.press('End');
      assert.equal(await readGlass(),782);
      await page.click('[data-station="-5.25"]');
      assert.equal(await readGlass(),137);
      assert.equal(await thickness(),'0.570 mm');
      await page.click('[data-station="2.1"]');
      assert.equal(await page.locator('#metal-mm').textContent(),'0.735 mm');
      await page.locator('#trace').screenshot({path:path.join(out,'trace-'+width+'.png')});
    }
    for(const state of ['intact','section']){
      await page.click('[data-section="'+state+'"]');
      await decode('#reveal img');
      assert((await page.getAttribute('#reveal img','src')).endsWith(state+'.webp'));
    }
    await page.setViewportSize({width:1440,height:960});
    for(const state of ['room','whole']){
      await page.click('[data-room="'+state+'"]');
      const [size]=await decode('#wide img');
      assert.deepEqual(size,state==='room'?[1664,936]:[1280,1200]);
      assert((await page.getAttribute('#wide img','src')).endsWith(state+'.webp'));
    }
    const slider=page.locator('#wipe input');
    for(const [key,value] of [['Home','0%'],['End','100%'],['ArrowLeft','99%']]){
      await slider.press(key);
      assert.equal(await page.locator('#wipe').evaluate(el=>el.style.getPropertyValue('--edge')),value);
    }
    await page.click('[data-mode="phone"]');
    await decode('.pane img');
    await page.locator('#pair').screenshot({path:path.join(out,'pair-phone.png')});
    await page.click('[data-baseline="early"]');
    assert.deepEqual(await decode('.pane img'),[[1584,1152],[390,284]]);
    assert.equal(await page.locator('.pane img').first().evaluate(img=>img.getBoundingClientRect().width),390);
    await page.locator('#pair').screenshot({path:path.join(out,'pair-original-phone.png')});
    await page.click('[data-mode="joint"]');
    assert(await page.locator('[data-baseline="early"]').isDisabled());
    assert.deepEqual(await decode('.pane img'),[[1110,970],[1110,970]]);
    await page.setViewportSize({width:3600,height:1580});
    await page.click('[data-mode="fit"]');
    await decode('.pane img');
    assert.equal(await page.locator('.pane img').first().evaluate(img=>img.getBoundingClientRect().width),1584);
    assert((await page.locator('.pane img').first().getAttribute('src')).endsWith('glass-scale-early.webp'));
    await page.locator('#pair').screenshot({path:path.join(out,'pair-original-18.png')});
    await page.click('[data-baseline="coat"]');
    await decode('.pane img');
    assert((await page.locator('.pane img').first().getAttribute('src')).endsWith('coat-dial.webp'));
    await page.locator('#pair').screenshot({path:path.join(out,'pair-18.png')});
    const base=file(path.join(__dirname,'index.html'));
    for(const [hash,ref,mode] of [['first','early','fit'],['first-phone','early','phone'],['phone','coat','phone'],['matched','coat','fit']]){
      await page.goto(base+'#'+hash);
      await page.waitForSelector('[data-baseline="'+ref+'"][aria-pressed=true]');
      await page.waitForSelector('[data-mode="'+mode+'"][aria-pressed=true]');
      await decode('.pane img');
    }
    await page.goto(base+'#observatory');
    await page.waitForSelector('[data-room="room"][aria-pressed=true]');
    assert.deepEqual(await decode('#wide img'),[[1664,936]]);
    console.log(images.length,'images. Five widths, four modes, local links, linked pan, section gauge, slider, room and five direct views passed.');
    assert.deepEqual(faults,[]);
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});

