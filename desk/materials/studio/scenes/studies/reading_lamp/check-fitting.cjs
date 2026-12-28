'use strict';
// Run from Studio. The browser has no network access.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {fileURLToPath} = require('node:url');
const {launch,file,settle} = require('../../../../../../tools/browser.cjs');
const {views,trials,motion,cards} = require('./fitting-data.js').lampFittings;
const home = file(path.join(__dirname,'fitting.html'));
const scratch = path.resolve(__dirname,'../../../.work/study-reading_lamp/spring/page');
fs.mkdirSync(scratch,{recursive:true});
process.chdir(scratch);
process.env.TMP = process.env.TEMP = process.env.TMPDIR = scratch;

(async () => {
  const browser = await launch();
  try {
    const context = await browser.newContext({offline:true,hasTouch:true});
    const faults = [];
    context.on('weberror', err => faults.push(err.error().message));
    context.on('request', r => { if (/^https?:/.test(r.url())) faults.push(r.url()); });
    context.on('requestfailed', r => { if (r.failure().errorText !== 'net::ERR_ABORTED') faults.push(r.url()); });
    const page = await context.newPage();
    const shot = async (name,fullPage=false) => {
      if (process.argv.includes('--screenshots')) await page.screenshot({path:name+'.png',fullPage});
    };
    const get = selector => page.locator(selector);
    const loaded = async () => {
      await page.waitForSelector('#stage[aria-busy=false]');
      await page.waitForSelector('#motion[aria-busy=false]');
      assert.equal(await get('#message').textContent(),'');
      await page.evaluate(() => Promise.all([...document.images].filter(img=>img.src&&img.loading!=='lazy').map(img=>img.decode())));
      await settle(page);
    };
    const fits = async () => {
      const bad = await page.evaluate(() => {
        const issues = [...document.querySelectorAll('main,header,.bar,.page,.titles,aside,#stage,figcaption,#note,#places,#places button,#rake,.strip-slider,.travel,.arm,.arm-controls,#section,.depths,.log,.experiment,footer,dialog[open]')]
          .filter(e=>e.scrollWidth>e.clientWidth+1 || e.getBoundingClientRect().right>innerWidth+1)
          .map(e=>e.id||e.className||e.tagName);
        if (document.documentElement.scrollWidth>innerWidth+1) issues.push('body');
        return issues;
      });
      assert.deepEqual(bad,[],page.url()+' at '+page.viewportSize().width+' px');
    };
    const aligned = async (box,old,img,full=false) => {
      const [a,b]=await get(box+' img').evaluateAll(nodes=>nodes.map(i=>{
        const r=i.getBoundingClientRect();
        return [r.x,r.y,r.width,r.height,i.naturalWidth,i.naturalHeight];
      }));
      assert.deepEqual(a,b);
      const [, ,w,h,nw,nh] = a;
      assert(w>175 && h>75 && Math.abs(w/h-nw/nh)<.017,[w,h,nw,nh]);
      if(full) assert.deepEqual([w,h],[nw,nh]);
      for(const [key,name] of [['first',old],['revised',img]]) {
        const slot = get(box+' .'+key);
        assert.equal(path.basename(await slot.getAttribute('src')),name+'.webp');
        assert(await slot.getAttribute('alt'));
      }
    };
    const verify = async (v,p,hash=true) => {
      await loaded();
      assert.equal(await get('#places [aria-current=true]').textContent(),v.name);
      assert.equal(await get('#light [aria-pressed=true]').textContent(),p.label);
      assert.equal(await get('#title').textContent(),p.title||v.title);
      assert((await get('#resolution').textContent()).endsWith(p.spp+' spp'));
      const recipe=JSON.parse(decodeURIComponent((await get('#save').getAttribute('href')).split(',')[1]));
      assert.deepEqual(recipe,{angleDeg:0,reachMm:p.reach||76,finish:'brass',shade:'bell'});
      assert((await get('#settings-editor').getAttribute('href')).endsWith(({70:'short',82:'long'})[p.reach]||'atlas'));
      if (hash) assert.equal(new URL(page.url()).hash,'#'+v.id+'/'+p.id);
      await aligned('#window',p.old,p.img);
      await fits();
    };
    const resize = async (width,height) => {await page.setViewportSize({width,height});await settle(page);};
    await resize(1366,800);
    const back='../../inventory/index.html';
    const register='item=reading-lamp&zoom=18&time=06:15';
    await page.goto(home+'?register='+encodeURIComponent(register));
    assert.equal(await get('header .inventory').getAttribute('href'),back+'#'+register);
    await page.goto(home);
    assert.equal(await get('header .inventory').getAttribute('href'),back+'#item=reading-lamp&card=1');
    assert.equal(await get('footer a').first().getAttribute('href'),back+'#item=reading-lamp&card=1');
    await verify(views[0],views[0].photos[0],false);
    assert.equal(await get('#window input').inputValue(),'0');
    assert(await get('#window').evaluate(el=>getComputedStyle(el,'::after').content==='none'));
    for (const link of await get('a[href]').all()) {
      const href=await link.getAttribute('href');
      if(href.startsWith('data:application/json'))continue;
      assert.ok(fs.existsSync(fileURLToPath(new URL(href,home))),href);
    }
    await shot('desktop',true);
    {
      const positions=await page.evaluate(()=>window.lampSection.rows);
      assert.equal(positions.length,321);
      await get('#probe').focus();
      for (const [key,index] of [['Home',0],['ArrowRight',1],['End',320],['ArrowLeft',319]]){
        await page.keyboard.press(key);
        assert.equal(await get('#probe').inputValue(),String(index));
        assert.equal(await get('#peak').textContent(),'—');
      }
      const area=await get('#meridian').boundingBox();
      await page.mouse.click(area.x+area.width/2,area.y+area.height/2);
      assert.equal(await get('#probe').inputValue(),'160');
      const centre=positions[160];
      assert.equal(await get('#peak').textContent(),(centre[6]-centre[4]).toFixed(3)+' mm');
      assert.equal(await get('#vitreous').textContent(),(centre[5]-centre[3]).toFixed(3)+' mm');
      assert.equal(await get('#foil').textContent(),'0.041 mm');
      assert.equal(await get('#support').textContent(),(centre[2]-centre[1]).toFixed(3)+' mm');
      assert.equal(await get('#meridian path[d]').count(),6);
      await get('#section a').click();
      await page.waitForFunction(()=>document.querySelector('#light [aria-pressed=true]').textContent==='Star');
      const star=views[0].photos.at(-1);
      await verify(views[0],star);
      assert(await get('#rake').isVisible());
      assert.equal(await get('#strip').getAttribute('aria-pressed'),'false');
      await get('#strip').click();
      await loaded();
      assert.equal(await get('#strip').getAttribute('aria-pressed'),'true');
      for(const [i,c] of cards.entries()){
        await get('#raking').press(i===0?'Home':'ArrowRight');
        await loaded();
        assert.equal(await get('#raking').inputValue(),String(c.angle));
        assert.equal(new URL(page.url()).hash,'#band/rose/'+c.angle);
        await aligned('#window',c.old,c.img);
        await fits();
      }
      await page.reload();
      await loaded();
      await aligned('#window',cards.at(-1).old,cards.at(-1).img);
      assert.equal(await get('#raking').inputValue(),'10');
      await shot('card');
      await resize(390,844);
      await get('#desk').evaluate(e=>e.scrollIntoView());
      await loaded();
      const knob=await get('#raking').boundingBox();
      await page.touchscreen.tap(knob.x+knob.width/2,knob.y+knob.height/2);
      await loaded();
      await aligned('#window',cards[2].old,cards[2].img);
      await fits();
      await shot('card-390');
      await get('#strip').click();
      await verify(views[0],star);
      await resize(1366,800);
      await get('#light button').first().click();
      await verify(views[0],views[0].photos[0]);
    }
    for(const light of ['night','dawn']){
      await get('#light button').nth(light==='night'?1:0).click();
      await loaded();
      for(const [index,id] of [[0,'whole'],[1,'head'],[2,'band']]){
        const v=views.find(view=>view.id===id);
        const step=get('#room-steps button').nth(index);
        await step.hover();
        if(index){
          assert(await get('#finder').isVisible());
          const crop=await get('#finder').boundingBox();
          const source=await get('#window').boundingBox();
          assert(Math.abs(crop.width/source.width-[0,268/430,88/268][index])<.001);
        }
        await step.click();
        await verify(v,v.photos.find(frame=>frame.id===light));
        assert.equal(await step.getAttribute('aria-pressed'),'true');
        assert(!(await get('#finder').isVisible()));
      }
    }
    for(const [i,v] of views.entries()){
      assert.equal(new Set(v.photos.map(p=>p.id)).size,v.photos.length);
      await get('#places button').nth(i).click();
      await loaded();
      for(const [j,p] of v.photos.entries()){
        await get('#light button').nth(j).click();
        await verify(v,p);
      }
    }
    await page.reload();
    await verify(views.at(-1),views.at(-1).photos.at(-1));
    const joint=views.find(v=>v.id==='pivot');
    await get('#places button').nth(views.indexOf(joint)).click();
    await loaded();
    await get('#light button').last().click();
    for(const width of [320,390,590,600,646,647,742,900,930,1099,1100]){
      await resize(width,820);
      await verify(joint,joint.photos.at(-1));
    }
    await resize(1366,800);
    const band=views.find(v=>v.id==='band'), p=band.photos[0];
    await page.goto(home+'#band/'+p.id);
    await page.waitForFunction(()=>document.querySelector('#entry').textContent.includes('Star band'));
    await verify(band,p);
    for (const k of [100,0,50]) {
      await get('#desk [data-cut="'+k+'"]').click();
      assert.equal(await get('#window input').inputValue(),String(k));
    }
    await get('#window input').press('ArrowRight');
    assert.equal(await get('#window input').inputValue(),'51');
    const region=await get('#window').boundingBox();
    const point=x=>page.mouse.move(region.x+region.width*x,region.y+region.height*.4);
    await point(.51);
    await page.mouse.down();
    await point(.72);
    await page.mouse.up();
    assert.ok(Math.abs(Number(await get('#window input').inputValue())-72)<=1);
    await shot('wipe');
    for (const [width,height] of [[1366,768],[1024,690],[902,820],[895,850],[390,844],[320,720],[720,360]]) {
      await resize(width,height);
      await verify(band,p);
      if (width===390) {
        const b=await get('#window').boundingBox();
        await page.touchscreen.tap(b.x+b.width*.43,b.y+b.height*.53);
        assert(Math.abs(Number(await get('#window input').inputValue())-43)<=1);
        await shot('phone',true);
      }
      await get('#full').click();
      await page.waitForSelector('dialog[open]');
      await loaded();
      await aligned('#zoom',p.old,p.img,true);
      assert.equal(await get('#open-image').getAttribute('href'),'evidence/fitting/'+p.img+'.webp');
      await fits();
      if([1366,390].includes(width)) await shot('inspect-'+width);
      if(width===390) {
        const box=await get('.scroll').boundingBox();
        const left=await get('.scroll').evaluate(e=>e.scrollLeft);
        await page.mouse.move(box.x+50,box.y+94);
        await page.mouse.down();
        await page.mouse.move(box.x+115,box.y+80,{steps:4});
        await page.mouse.up();
        assert(await get('.scroll').evaluate(e=>e.scrollLeft)<left-56);
        await get('dialog [data-cut="50"]').click();
        const line=await get('#zoom .line').boundingBox();
        assert(Math.abs(line.x-box.x-box.width*.5)<10);
      }
      await get('#fit').click();
      await settle(page);
      assert.equal(await get('#fit').getAttribute('aria-pressed'),'true');
      await aligned('#zoom',p.old,p.img);
      assert(await get('.scroll').evaluate(e=>e.scrollWidth<=e.clientWidth+1&&e.scrollHeight<=e.clientHeight+1));
      for (const size of [894,560,390,360,240]) {
        await get('#preview').selectOption(String(size));
        assert.equal((await get('#zoom').boundingBox()).width,size);
        assert.equal(await get('#fit').getAttribute('aria-pressed'),'false');
        await aligned('#zoom',p.old,p.img);
        await fits();
      }
      await get('#preview').selectOption('native');
      await aligned('#zoom',p.old,p.img,true);
      await get('dialog [data-cut="0"]').click();
      assert.equal(await get('#zoom input').inputValue(),'0');
      await page.keyboard.press('Escape');
      await page.waitForSelector('dialog',{state:'hidden'});
    }
    await resize(1260,810);
    for(const category of ['band','fit','finish','all']){
      await get('#groups [data-group="'+category+'"]').click();
      const names=await get('.experiment:not([hidden]) h3').allTextContents();
      assert.deepEqual(names,trials.filter(t=>category==='all'||category===t.group).map(t=>t.title));
      assert.equal(new URL(page.url()).hash,'#trails'+(category==='all'?'':'/'+category));
      if(category==='finish'){
        await page.reload();
        await loaded();
        assert.equal(await get('#groups [aria-pressed=true]').getAttribute('data-group'),category);
        assert.deepEqual(await get('.experiment:not([hidden]) h3').allTextContents(),names);
      }
    }
    for(const [i,t] of trials.entries())for(const [j,[label,img]] of t.tests.entries()){
      await get('.experiment').nth(i).locator('button').nth(j).click();
      await page.waitForSelector('dialog[open]');
      await loaded();
      await get('.experiment').nth(i).locator('img').nth(j).evaluate(i=>i.decode());
      assert((await get('#inspected').textContent()).endsWith(label));
      await aligned('#zoom',t.old,img,true);
      await get('#leave').click();
    }
    await get('#guide').click();
    assert(await get('#ray').isVisible());
    for(const [i,p] of motion.entries()){
      await get('#poses button').nth(i).click();
      await loaded();
      assert.equal(await get('#poses [aria-pressed=true]').textContent(),p.label);
      for(const [id,key] of [['beam',p.beam],['pointer',p.clutch]]){
        const src=await get('#'+id).getAttribute('src');
        assert.equal(path.basename(src),key+'.webp');
        assert.equal(src,await get('#'+id+'-link').getAttribute('href'));
      }
      const guide=await get('#ray line').evaluate(el=>['x1','y1','x2','y2']
        .map((k,i)=>parseFloat(el.getAttribute(k))/(i%2===0?1500:1000)));
      p.path.flat().forEach((value,i)=>assert(Math.abs(guide[i]-value)<.000001));
      const recipe=JSON.parse(decodeURIComponent((await get('#save-angle').getAttribute('href')).split(',')[1]));
      assert.deepEqual(recipe,{angleDeg:p.angle,reachMm:76,finish:'brass',shade:'bell'});
      await get('#power').click();
      await loaded();
      assert.equal(await get('#power').getAttribute('aria-pressed'),'false');
      assert.equal(new URL(page.url()).hash,'#motion/'+p.id+'/off');
      assert.equal(path.basename(await get('#beam').getAttribute('src')),p.off+'.webp');
      assert.equal(path.basename(await get('#pointer').getAttribute('src')),p.clutch+'.webp');
      if(i===2){
        await page.reload();
        await loaded();
        assert.equal(await get('#power').getAttribute('aria-pressed'),'false');
        assert.equal(path.basename(await get('#beam').getAttribute('src')),p.off+'.webp');
      }
      await get('#power').click();
      await loaded();
      assert.equal(await get('#power').getAttribute('aria-pressed'),'true');
      assert.equal(path.basename(await get('#beam').getAttribute('src')),p.beam+'.webp');
      await fits();
    }
    await page.reload();
    await loaded();
    assert.equal(await get('#poses [aria-pressed=true]').textContent(),'Lower');
    assert(!(await get('#ray').isVisible()));
    for (const [width,height] of [[1366,800],[390,844],[320,720]]){
      await resize(width,height);
      await get('#motion').evaluate(e=>e.scrollIntoView());
      if (!(await get('#ray').isVisible())) await get('#guide').click();
      await fits();
      if(width!==320)await shot('motion-'+width);
    }
    assert.deepEqual(faults,[]);
    console.log(views.reduce((n,v)=>n+v.photos.length,0),'aligned comparisons,',
      trials.reduce((n,t)=>n+t.tests.length,0),'trials, five real strip positions, measured section, three poses and their power controls, aim overlays, five preview widths, fit, pan, pointer, touch, keys, links, reload and seven offline layouts passed.');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
