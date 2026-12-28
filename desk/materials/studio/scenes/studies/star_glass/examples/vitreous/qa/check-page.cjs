// Check the local inspection page at both drawing and phone scale.
'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const studio=path.resolve(__dirname,'../../../../../..');
const {launch,file,settle}=require(path.join(studio,'../../../tools/browser.cjs'));

(async()=>{
  const out=path.join(studio,'.work/study-star_glass/vitreous/viewer');
  fs.mkdirSync(out,{recursive:true});
  process.chdir(out);
  const browser=await launch();
  try{
    const context=await browser.newContext({offline:true});
    const faults=[];
    context.on('request',req=>{if(/^https?:/.test(req.url()))faults.push(req.url());});
    context.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')faults.push(req.url());});
    context.on('weberror',err=>faults.push(err.error().message));
    const page=await context.newPage();
    page.setDefaultTimeout(45000);
    const url=file(path.join(__dirname,'index.html'));
    await page.goto(url+'#one');
    await settle(page);
    const decode=()=>page.evaluate(async()=>{
      const images=[...document.querySelectorAll('#bench img')];
      await Promise.all(images.map(im=>im.decode()));
      return images.map(im=>[im.naturalWidth,im.naturalHeight]);
    });
    const check=async(mode,view,labels)=>{
      await page.click('[data-show="'+mode+'"]');
      await page.waitForSelector('[data-show="'+mode+'"][aria-pressed=true]');
      assert.equal(await page.locator('#options button').count(),labels.length);
      const dim=view==='patch'?[896,640]:[1188,792];
      for(const [i,name] of labels.entries()){
        if(labels.length>1)await page.locator('#options button').nth(i).click();
        assert.deepEqual(await decode(),[dim,dim]);
        assert.equal(await page.locator('#options button[aria-pressed=true]').count(),1);
        assert.equal(await page.getAttribute('#candidate','src'),'plates/'+name+'-'+view+'.webp');
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow '+mode);
        assert(await page.evaluate(()=>document.querySelector('#right-file').href===document.querySelector('#candidate').src &&
          document.querySelector('#left-file').href===document.querySelector('#original').src));
        for(const href of await page.evaluate(()=>[...document.links].map(a=>a.getAttribute('href')))){
          if(!href.startsWith('#'))assert(fs.existsSync(path.resolve(__dirname,href.split('#')[0])),href);
        }
      }
      for(const v of [100,0,50]){
        await page.click('[data-seam="'+v+'"]');
        assert.equal(await page.locator('#bench').evaluate(el=>el.style.getPropertyValue('--edge')),v+'%');
        assert.equal(await page.locator('.hairline').isVisible(),v===50);
      }
    };
    assert.equal(await page.locator('[data-show="one"]').getAttribute('aria-pressed'),'true');
    for(const width of [1440,1024,768,390,320]){
      await page.setViewportSize({width,height:width>900?960:844});
      await check('figure','patch',['meniscus','opal','curved']);
      await check('macro','macro',['meniscus','opal','curved']);
      await check('reflection','glance',['polish']);
      await check('one','one',['refit','curved']);
      await check('lip','patch',['vault','desk','linen']);
      for(const [key,w,h] of [['dial',1584,1152],['phone',390,284],['angle',1188,792],['dawn',1584,1152],['midnight',1584,1152],['hours',390,284],['globe',1280,1200],['room',1664,936]]){
        await page.click('[data-result="'+key+'"]');
        const sizes=await page.evaluate(async()=>{
          const images=[...document.querySelectorAll('#comparison figure:not([hidden]) img')];
          await Promise.all(images.map(i=>i.decode()));
          return images.map(i=>[i.clientWidth,i.naturalWidth,i.naturalHeight,i.src===i.closest('figure').querySelector('a').href]);
        });
        assert.equal(sizes.length,key==='globe'||key==='room'?1:2);
        for(const [widthPx,iw,ih,linked] of sizes){
          assert(linked);
          if(w===390 && (width===1440||width===390))assert.equal(widthPx,390);
          assert.deepEqual([iw,ih],key==='phone'?[1584,1152]:[w,h]);
        }
        assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'Overflow '+key);
        if(w===390&&width===1440){
          await page.locator('#comparison').screenshot({path:path.join(out,'precision-'+key+'.png')});
        }
      }
      await page.click('#options button:first-child');
      await decode();
      if(width===390||width===1440){
        await page.evaluate(()=>scrollTo(0,0));
        await page.screenshot({path:path.join(out,'bench-'+width+'.png')});
      }
    }
    const slider=page.locator('#seam');
    for(const [key,value] of [['Home','0%'],['End','100%'],['ArrowLeft','99%']]){
      await slider.press(key);
      assert.equal(await page.locator('#bench').evaluate(el=>el.style.getPropertyValue('--edge')),value);
    }
    await page.setViewportSize({width:3600,height:1800});
    await page.goto(url+'#dial');
    await page.waitForSelector('[data-result="dial"][aria-pressed=true]');
    await page.evaluate(()=>Promise.all([...document.querySelectorAll('#comparison img')].map(img=>img.decode())));
    assert.equal(await page.locator('#comparison img').first().evaluate(img=>img.clientWidth),1584);
    await page.locator('#comparison').screenshot({path:path.join(out,'precision-18.png')});
    for(const light of ['dawn','midnight']){
      await page.goto(url+'#'+light);
      await page.waitForSelector('[data-result="'+light+'"][aria-pressed=true]');
      await page.evaluate(()=>Promise.all([...document.querySelectorAll('#comparison img')].map(img=>img.decode())));
      await page.locator('#comparison').screenshot({path:path.join(out,'precision-'+light+'.png')});
    }
    await page.goto(url+'#hours');
    await page.waitForSelector('[data-result="hours"][aria-pressed=true]');
    await page.goto(url+'#room');
    await page.waitForSelector('[data-result="room"][aria-pressed=true]');
    await page.goto(url+'#phone');
    await page.waitForSelector('[data-result="phone"][aria-pressed=true]');
    assert.deepEqual(faults,[]);
    console.log('Offline. Five inspections, twelve pairs, eight combined views, five widths, slider and direct links passed.');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
