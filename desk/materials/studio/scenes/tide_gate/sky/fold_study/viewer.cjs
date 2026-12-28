'use strict';
// Local UI check of all seven paired views. The browser has no network access.
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('playwright');
const {cases,file}=require('./archive.cjs');

async function review(root){
  const url=pathToFileURL(path.resolve(__dirname,'compare.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu']});
  try{
    const page=await browser.newPage({viewport:{width:1160,height:840}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    await page.route(/^https?:/,route=>route.abort());
    async function check(view){
      const result=await page.evaluate(async()=>{
        const el=id=>document.getElementById(id);
        const sizes=[];
        for(const id of ['a','b']){
          const item=el(id);
          await item.decode();
          sizes.push([item.getAttribute('src'),item.naturalWidth,item.naturalHeight]);
          if(item.src!==item.parentElement.href)throw Error('Mismatched link');
        }
        return {key:el('pair').value,note:el('note').textContent,sizes,scale:!el('key').hidden,
          missing:!el('missing').hidden,overflow:document.documentElement.scrollWidth>innerWidth};
      });
      assert.equal(result.key,view);
      assert(result.note.length>30&&!result.missing&&!result.overflow);
      assert.equal(result.scale,!view.includes('-'));
      assert.deepEqual(result.sizes,['ledge','fold'].map(b=>[file(b,view),240,135]));
    }
    await page.goto(url+'#dawn-1827');
    await check('dawn-1827');
    assert.equal(await page.locator('#pair option').count(),cases.length);
    for(const viewport of [{width:1160,height:840},{width:375,height:760}]){
      await page.setViewportSize(viewport);
      for(const key of cases){
        await page.selectOption('#pair',key);
        await check(key);
        assert(page.url().endsWith('#'+key));
      }
      const mobile=viewport.width<500;
      await page.selectOption('#pair',mobile?'dawn-1827':'day-1827');
      await page.reload();
      await check(mobile?'dawn-1827':'day-1827');
      await page.screenshot({path:path.join(root,mobile?'mobile.png':'desktop.png'),fullPage:true});
      for(const v of ['a','b','native','both']){
        await page.click('button[data-view="'+v+'"]');
        assert.equal(await page.isVisible('#a'),v!=='b');
        assert.equal(await page.isVisible('#b'),v!=='a');
        if(v==='native')assert.equal((await page.locator('#a').boundingBox()).width,240);
      }
    }
    assert.deepEqual(errors,[]);
    console.log('PASS',cases.length,'pairs, links, scales, A and B, native size, desktop and mobile');
  }finally{await browser.close();}
}
if(require.main===module){
  if(process.argv.length!==3)throw Error('Supply a scratch folder for the two local screenshots');
  review(process.argv[2]).catch(err=>{console.error(err);process.exitCode=1;});
}
