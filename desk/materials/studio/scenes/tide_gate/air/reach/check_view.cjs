'use strict';
// A local file test in an isolated browser. Screenshots, when requested,
// stay in the supplied scratch folder.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('playwright');

async function run(folder) {
  const local=pathToFileURL(path.resolve(__dirname,'look.html')).href;
  const browser=await chromium.launch({headless:true,
    ...(fs.existsSync(chromium.executablePath())?{}:{channel:'chrome'})});
  const errors=[];
  try {
    const page=await browser.newPage({viewport:{width:1140,height:1000}});
    page.on('pageerror',e=>errors.push(String(e)));
    page.on('request',req=>assert(req.url().startsWith('file:')));
    await page.goto(local);
    const choice=await page.evaluate(()=>readings.selected);
    const select=(key,val)=>page.locator('#'+key).selectOption(val);
    const mode=k=>page.locator('[data-view="'+k+'"]').click();
    let seen=new Set(),checks=0;
    async function check(count,label){
      const paths=await page.locator('#pair img').evaluateAll(async images=>{
        await Promise.all(images.map(im=>im.decode()));
        return images.map(im=>im.getAttribute('src'));
      });
      assert.equal(paths.length,count);
      assert.equal(new Set(paths).size,count);
      for(const src of paths)seen.add(src);
      assert.equal(await page.locator('#status').innerText(),'');
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Horizontal overflow');
      assert.deepEqual(errors,[]);
      if(label && folder) await page.screenshot({path:path.join(folder,label+'.png'),fullPage:true});
      checks++;
    }
    await check(2,'inlet');
    const show=key=>page.locator('[data-frame="'+key+'"]').click();
    const shown=async()=>page.locator('figure:visible b').allTextContents();
    await show('a');
    const first=await page.locator('figure:visible img').boundingBox();
    assert.deepEqual(await shown(),['A  ·  Original field']);
    await show('b');
    assert.deepEqual(await page.locator('figure:visible img').boundingBox(),first);
    assert((await shown())[0].startsWith('B  ·  '));
    await show('both');
    assert.equal((await shown()).length,2);
    const shores=await page.evaluate(()=>shoreline.seeds);
    const history=await page.evaluate(()=>earlier);
    const hasTransfer=await page.evaluate(()=>typeof transfer!=='undefined');
    const extra=hasTransfer?2:0;
    await mode('shore');
    const bankWidth=async()=>(await page.locator('#pair img').first().boundingBox()).width;
    assert.equal(await bankWidth(),252);
    await page.locator('#native').uncheck();
    assert((await bankWidth())>450);
    await check(2,'cliff-full');
    await page.locator('#native').check();
    for (const id of shores){
      if(shores.length>1)await select('seed',String(id));
      for (const pair of ['open,D','open,local','D,local']){
        await select('edgePair',pair);
        await check(2,pair==='D,local'?'cliff-'+id:'');
      }
      for (const [label,seeds] of Object.entries(history.locals))if(seeds.includes(id)){
        for(const pair of ['D,'+label,label+',local']){
          await select('edgePair',pair);
          await check(2,pair===label+',local'?'earlier-'+id:'');
        }
      }
    }
    await mode('air');
    for(const light of ['day','dawn','night']) {
      await select('mood',light);
      for(const pair of ['open,original','open,wind','original,wind','open,wall','original,wall','wind,wall','wind,C','C,wall',
                         ...(light==='night'?[]:['original,A','A,wind'])]) {
        await select('fields',pair);
        await check(2,pair==='wind,wall'?'walls-'+light:'');
      }
    }
    await page.locator('#blind').click();
    await check(2);
    const masked=await page.locator('#pair img').evaluateAll(a=>a.map(x=>x.src));
    assert.deepEqual(await page.locator('figcaption').allTextContents(),['A','B']);
    await page.locator('#blind').click();
    assert.deepEqual(await page.locator('#pair img').evaluateAll(a=>a.map(x=>x.src)),masked);
    await page.locator('#marks').check();
    await mode('beam');
    for(const light of ['night','dawn']) for(const medium of ['original','wind','C','wall']){
      await select('mood',light);
      await select('state',medium);
      await check(2,light==='night' && medium===choice?'beam':'');
    }
    assert.equal(await page.locator('#pair svg').count(),2);
    if(hasTransfer){
      for(const light of ['dawn','night']){
        await page.goto(local+'#drift-'+light);
        await page.locator('[data-view="transfer"][aria-pressed=true]').waitFor();
        assert.equal(await page.locator('#mood').inputValue(),light);
        assert(await page.locator('#mood option[value=day]').evaluate(o=>o.disabled));
        assert.deepEqual(await shown(),['A  ·  Wall D','B  ·  Drift F']);
        await page.locator('#closer').check();
        assert.equal((await page.locator('#pair .print').first().boundingBox()).width,720);
        await check(2,'close-'+light);
        assert.deepEqual(await page.locator('#pair img').evaluateAll(a=>a.map(x=>x.getAttribute('src'))),
          ['plates/'+light+'-wall-inlet-on-1827.webp','transfer/'+light+'-drift-inlet-on-1827.webp']);
        await page.locator('#marks').check();
        assert.equal(await page.locator('#pair svg text').count(),12);
        const [img,overlay]=await Promise.all(['img','svg'].map(t=>page.locator('#pair '+t).first().boundingBox()));
        assert.deepEqual(img,overlay);
        await check(2,'marks-'+light);
        await page.locator('#closer').uncheck();
        assert.equal((await page.locator('#pair .print').first().boundingBox()).width,984);
        await check(2,'transfer-'+light);
        await page.locator('#marks').uncheck();
        await mode('beam');
        const y=await page.evaluate(l=>readings.index[l+'-wall-inlet-on-1827'].shaft,light);
        assert((await page.locator('#pair figcaption').last().innerText()).includes('Shaft Y '+y.toFixed(4)));
      }
      await page.locator('#marks').check();
    }
    if(await page.evaluate(()=>readings.stage==='inlet')){
      assert.equal(seen.size,18+3*shores.length+Object.keys(history.index).length+extra);
      assert(await page.locator('[data-view="stripe"]').isHidden());
      await page.setViewportSize({width:372,height:780});
      await mode('air');
      await check(2,'narrow');
      await mode('shore');
      await check(2);
      if(hasTransfer){
        await mode('transfer');
        await page.locator('#closer').check();
        await check(2,'close-small');
      }
      console.log(checks,'views tested with',seen.size,'local inlet prints');
      return;
    }
    await mode('stripe');
    for(const light of ['day','dawn'])for(const seed of ['1827','3929'])for(const print of ['clean','raw']) {
      await select('mood',light);
      await select('seed',seed);
      await select('print',print);
      for(const pair of ['open,original','open,'+choice,'original,'+choice]) {
        await select('fields',pair);
        await check(4,seed==='1827' && pair==='original,'+choice && print==='clean'?'lanterns-'+light:'');
      }
    }
    await select('mood','night');
    for(const seed of ['1827','3929'])for(const print of ['clean','raw']) {
      await select('seed',seed);
      await select('print',print);
      for(const pair of ['open,original','open,'+choice,'original,'+choice,'off,on']){
        await select('fields',pair);
        await check(2,seed==='1827'&&print==='clean'&&pair==='off,on'?'nightBands':'');
      }
    }
    await mode('angle');
    for(const light of ['day','dawn']){
      await select('mood',light);
      await select('crop','inlet');
      await check(2);
      await select('crop','scope');
      for(const size of ['1827','3929']){
        await select('seed',size);
        await check(2,light==='dawn' && size==='1827'?'angles':'');
      }
    }
    await page.setViewportSize({width:372,height:780});
    await check(2);
    await mode('stripe');
    await check(4,'narrow');
    await mode('air');
    await check(2);
    await mode('beam');
    await check(2);
    await mode('shore');
    await check(2);
    assert(hasTransfer);
    await mode('transfer');
    await page.locator('#closer').check();
    await check(2,'close-small');
    assert.equal(seen.size,88+3*shores.length+Object.keys(history.index).length+extra);
    for(const [key,mode] of [['walls','air'],['shore','shore'],['beam','beam'],['angle','angle'],['stripe','stripe']]){
      await page.goto(local+'#'+key);
      await page.locator('button[data-view="'+mode+'"][aria-pressed=true]').waitFor();
      if(key==='walls')assert.equal(await page.locator('#fields').inputValue(),'C,wall');
    }
    console.log(checks,'views tested with',seen.size,'local prints');
  } finally {await browser.close();}
}
run(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
