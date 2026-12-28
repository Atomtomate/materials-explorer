'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const studio=path.resolve(__dirname,'../../../../../../..');
const {launch,file,settle}=require(path.join(studio,'../../../tools/browser.cjs'));
(async()=>{
  const output=path.join(studio,'.work/study-star_glass/vitreous/viewer');
  fs.mkdirSync(output,{recursive:true});
  process.chdir(output);
  const browser=await launch();
  try{
    const context=await browser.newContext({offline:true});
    const faults=[];
    context.on('request',req=>{if(/^https?:/.test(req.url()))faults.push(req.url());});
    context.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')faults.push(req.url());});
    context.on('weberror',e=>faults.push(e.error().message));
    const page=await context.newPage();
    page.setDefaultTimeout(45000);
    const url=file(path.join(__dirname,'index.html'));
    await page.goto(url);
    await settle(page);
    const verify=async()=>{
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout overflow');
      const failures=await page.evaluate(()=>[...document.querySelectorAll('#drawing text')].filter(el=>{
        const b=el.getBBox();
        return b.x<0||b.y<0||b.x+b.width>720||b.y+b.height>480;
      }).map(el=>el.textContent));
      assert.deepEqual(failures,[]);
    };
    await page.evaluate(()=>Promise.all([...document.images].map(img=>{img.loading='eager';return img.decode();})));
    for(const width of [1440,1024,768,390,320]){
      await page.setViewportSize({width,height:width>900?960:844});
      await page.goto(url);
      await page.reload();
      await settle(page);
      assert.equal(await page.locator('#what').textContent().then(s=>s.includes('35 µm')),true);
      if(width===1440||width===390){
        await page.screenshot({path:path.join(output,'joint-'+width+'.png')});
        await page.locator('#fit').screenshot({path:path.join(output,'contact-'+width+'.png')});
      }
      for(const [name,value] of [['empty','Absent'],['lifted','0.065 mm'],['seated','0.035 mm']]){
        await page.click('[data-fit="'+name+'"]');
        assert.equal(await page.locator('[data-fit="'+name+'"]').getAttribute('aria-pressed'),'true');
        const ok=await page.evaluate(async name=>{
          const im=document.getElementById('image');
          await im.decode();
          return im.naturalWidth===1188&&im.naturalHeight===792&&im.src.endsWith('reading-'+name+'.webp')&&
                 im.src===document.getElementById('native').href;
        },name);
        assert(ok);
        assert.equal(await page.locator('#top-value').textContent(),value);
        for(const [index,mm] of ['0.472','0.471','0.472','0.466'].entries()){
          await page.click('[data-part="'+index+'"]');
          assert.equal(await page.locator('#under').textContent(),mm+' mm');
          assert(await page.locator('#spot').isVisible());
          assert.equal(await page.locator('[data-part][aria-pressed=true]').count(),1);
          await verify();
        }
      }
      await page.click('#locate');
      assert(!await page.locator('#spot').isVisible());
      for(const key of ['arch','cut']){
        await page.click('[data-camera="'+key+'"]');
        assert(await page.evaluate(async key=>{
          const im=document.getElementById('cut-image');
          await im.decode();
          return im.naturalWidth===1188&&im.naturalHeight===792&&im.src.endsWith(key+'-fired.webp')&&
                 im.src===document.getElementById('cut-file').href;
        },key));
        await verify();
        if(width===1440||width===390)await page.locator('#cut').screenshot({path:path.join(output,'joint-'+key+'-'+width+'.png')});
      }
      await page.click('#rays');
      assert(await page.locator('#map').isVisible());
      for(const [key,value] of [['647','187.3'],['927','5.3'],['751','23.0'],['703','10.7']]){
        await page.click('[data-ray="'+key+'"]');
        assert.equal(await page.locator('#filled').textContent(),value);
        await verify();
      }
      if(width===1440||width===390)await page.locator('#light').screenshot({path:path.join(output,'light-'+width+'.png')});
      await page.click('#rays');
      assert(!await page.locator('#map').isVisible());
    }
    await page.goto(url+'#lifted');
    await page.waitForSelector('[data-fit=lifted][aria-pressed=true]');
    await page.goto(url+'#arch');
    await page.waitForSelector('[data-camera=arch][aria-pressed=true]');
    await page.goto(url+'#paths');
    await page.waitForSelector('#map:visible');
    for(const href of await page.evaluate(()=>[...document.links].map(el=>el.getAttribute('href')))){
      if(!href.startsWith('#'))assert(fs.existsSync(path.resolve(__dirname,href.split('#')[0])),href);
    }
    assert.deepEqual(faults,[]);
    console.log('Offline. Three states, four section stations, two cut cameras, four ray probes, direct links and five widths passed.');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
