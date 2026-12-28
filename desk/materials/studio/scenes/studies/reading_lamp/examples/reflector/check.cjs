'use strict';
// Local UI verification. No render, no new published images or measurements.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {fileURLToPath}=require('node:url');
const {file,launch,settle}=require('../../../../../../../../tools/browser.cjs');
const api=require('./data.js');
const {tests,views,poses,selected}=api;
const scratch=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/page');
const save=process.argv.includes('--screenshots');
const pilot=process.argv.includes('--pilot');
const home=file(path.join(__dirname,'index.html'));
const evidence=path.join(__dirname,'evidence');
fs.mkdirSync(scratch,{recursive:true});
process.chdir(scratch);
process.env.TMP=process.env.TEMP=process.env.TMPDIR=scratch;

(async()=>{
  const browser=await launch();
  try{
    const faults=[];
    const context=await browser.newContext({offline:true,hasTouch:true});
    context.on('request',req=>{if(/^https?:/.test(req.url()))faults.push(req.url());});
    context.on('weberror',e=>faults.push(e.error().message));
    context.on('requestfailed',req=>{
      if(!['net::ERR_ABORTED'].includes(req.failure().errorText))faults.push(req.url());
    });
    const page=await context.newPage();
    page.setDefaultTimeout(13000);
    if(pilot&&!fs.existsSync(path.join(evidence,'section.js'))){
      const temp=version=>JSON.parse(fs.readFileSync(path.resolve(scratch,'../sections',version+'.json'),'utf8'));
      await page.addInitScript(data=>{globalThis.lampCuts=data;},{fitting:temp('fitting'),new:temp('cutdisk')});
    }
    const get=s=>page.locator(s);
    const shot=async(name,fullPage=false)=>{
      if(save)await page.screenshot({path:name+'.png',fullPage});
    };
    const click=async(group,value)=>get('#'+group+' button[value="'+value+'"]').click();
    const fits=async()=>{
      const issues=await page.evaluate(()=>{
        const selectors=['main','header','.lab','.bar','article','.selector','.technical','.key','.legend',
          '#question','#readout','figcaption','#beam','#angles-title','#test','dialog[open]','footer'];
        const result=[...document.querySelectorAll(selectors.join(','))].filter(e=>e.clientHeight>0&&
          (e.scrollWidth>e.clientWidth+1||e.getBoundingClientRect().right>innerWidth+1))
          .map(e=>[e.id||e.className||e.tagName,e.scrollWidth,e.clientWidth]);
        if(document.documentElement.scrollWidth>innerWidth+1)result.push('body');
        return result;
      });
      assert.deepEqual(issues,[],page.url()+' at '+page.viewportSize().width+' px '+JSON.stringify(issues));
    };
    const ready=async()=>{
      await page.waitForSelector('#frame[aria-busy=false]',{state:'attached'});
      if(!pilot)await page.waitForSelector('.beam-photo[aria-busy=false]',{state:'attached'});
      await page.evaluate(()=>Promise.all([...document.images].filter(im=>im.src).map(im=>im.decode())));
      await settle(page);
      assert.equal(await get('#message').textContent(),'');
      assert.deepEqual(faults,[]);
    };
    async function check(t,r){
      await ready();
      const p=await get('.photo img').evaluateAll(imgs=>imgs.map(im=>{
        const {x,y,width,height}=im.getBoundingClientRect();
        return [[x,y,width,height],[im.naturalWidth,im.naturalHeight],im.getAttribute('src'),im.alt];
      }));
      assert.equal(p.length,2);
      assert.deepEqual(p[0][0],p[1][0]);
      for(const [i,name] of [[0,r.right],[1,r.left]]){
        assert.deepEqual(p[i][1],views[r.view].slice(1,3));
        assert.equal(path.basename(p[i][2]),name+'.webp');
        assert(p[i][3].trim());
      }
      const info={...t,...t.views?.[r.view]};
      assert.equal(await get('#question').textContent(),info.question);
      assert.equal(await get('#result').textContent(),typeof info.caption==='string'?info.caption:info.caption[r.stage]);
      assert.equal(await get('#cue').textContent(),typeof info.cue==='string'?info.cue:info.cue[r.stage]);
      assert.equal(await get('#notes').getAttribute('href'),'INVESTIGATION.md#'+info.notes);
      assert.equal(await get('#time [aria-pressed=true]').getAttribute('value'),r.stage);
      assert.equal(await get('#view [aria-pressed=true]').getAttribute('value'),r.view);
      assert.equal(await get('#test').inputValue(),t.id);
      if(!pilot){
        const hdr=fs.readFileSync(path.join(__dirname,'INVESTIGATION.md'),'utf8')
          .split('\n').filter(a=>a.startsWith('## ')).map(a=>a.slice(3).toLowerCase().replace(/[^a-z0-9 ]/g,'').trim().replaceAll(' ','-'));
        assert(hdr.includes(info.notes),'Missing section '+info.notes);
      }
      await fits();
    }
    const resize=async(width,height)=>{await page.setViewportSize({width,height});await settle(page);};
    const back='../../../../inventory/index.html',register='item=reading-lamp&zoom=6&time=06:15&cut=88';
    await resize(1366,800);
    await page.goto(home+'?register='+encodeURIComponent(register));
    assert.equal(await get('header .inventory').getAttribute('href'),back+'#'+register);
    await page.goto(home);
    assert.equal(await get('header .inventory').getAttribute('href'),back+'#item=reading-lamp&card=1');
    assert.equal(await get('footer a').first().getAttribute('href'),back+'#item=reading-lamp&card=1');
    await check(tests[0],tests[0].records[0]);
    if(!pilot)for(const link of await get('a[href]').all()){
      const href=await link.getAttribute('href');
      if(href.startsWith('data:application/json'))continue;
      assert(fs.existsSync(fileURLToPath(new URL(href,home))),href);
    }
    await shot('desktop',true);
    await get('#cut').focus();
    for(const [key,value] of [['Home','0'],['ArrowRight','1'],['End','100'],['ArrowLeft','99']]){
      await page.keyboard.press(key);
      assert.equal(await get('#cut').inputValue(),value);
      assert.equal(new URLSearchParams(new URL(page.url()).hash.slice(1)).get('cut'),value);
    }
    const box=await get('#frame').boundingBox();
    await page.mouse.click(box.x+box.width*.34,box.y+box.height*.52);
    assert(Math.abs(Number(await get('#cut').inputValue())-34)<=1);
    for(const value of ['0','50','100']){
      await click('side',value);
      assert.equal(await get('#cut').inputValue(),value);
    }
    await click('side',50);
    await get('#enlarge').click();
    await page.waitForSelector('.film[aria-busy=false]');
    for(const width of ['native',894,560,390,360,240,'fit']){
      await get('#size').selectOption(String(width));
      await settle(page);
      if(width!=='fit')assert.equal(await get('#zoom').evaluate(im=>im.offsetWidth),
        width==='native'?views[tests[0].records[0].view][1]:width);
      await fits();
    }
    await click('zoom-side','left');
    await page.waitForSelector('.film[aria-busy=false]');
    assert.equal(path.basename(await get('#zoom').getAttribute('src')),tests[0].records[0].left+'.webp');
    await page.keyboard.press('v');
    await page.waitForSelector('.film[aria-busy=false]');
    assert.equal(path.basename(await get('#zoom').getAttribute('src')),tests[0].records[0].right+'.webp');
    await page.keyboard.press('Escape');
    assert(!await get('#large').isVisible());
    for(const t of tests){
      await get('#test').selectOption(t.id);
      for(const r of t.records){
        await click('time',r.stage);
        await click('view',r.view);
        await check(t,r);
        if(r.view==='beam'){
          assert.equal(await get('#time [value=dawn]').isDisabled(),true);
          assert((await get('#frame').boundingBox()).width<=456.5);
          if(save)await get('.lab').first().screenshot({path:'above.png'});
        }
        if(['reading','bulb'].includes(r.view)){
          const cut=r.view==='reading'?'88':'78';
          assert.equal(await get('#cut').inputValue(),cut);
          assert.equal(new URLSearchParams(new URL(page.url()).hash.slice(1)).get('cut'),cut);
        }
      }
    }
    for(const n of [7.5,11,15,19,22.5]){
      await click('ring',n);
      for(const [type,changes] of [['dense',16],['plain',0],['reed',32]]){
        await click('trace',type);
        if(n===19)assert.equal(await get('#turns').textContent(),'16 → '+changes+' reversals');
        if(await get('#incidence').isVisible()){
          assert.equal(await get('#incidence svg').count(),2);
          assert.equal(await get('#incidence img').count(),2);
          assert(!/NaN|undefined/.test(await get('#incidence').innerHTML()));
          if(n===19){
            assert.equal(await get('#incidence .sample').first().locator('.narrow:not(.under)').count(),3);
            assert.equal(await get('#incidence .sample').last().locator('.narrow:not(.under)').count(),({dense:3,plain:1,reed:2})[type]);
            await get('#overlay').click();
            assert(!await get('#incidence .sample svg').first().isVisible());
            await get('#overlay').click();
            assert(await get('#incidence .sample svg').first().isVisible());
          }
        }else assert(pilot,'No trace images for '+type);
        assert(!/NaN|undefined/.test(await get('#chart').innerHTML()));
      }
    }
    await get('#bend summary').click();
    await page.waitForFunction(()=>[...document.querySelectorAll('#bend img')].every(im=>im.naturalWidth===1608));
    const continuous=await page.evaluate(()=>!!globalThis.sweepLight);
    assert.equal(await get('#bend-value').textContent(),continuous?'91.9 → 0.0 px':'12.96 → 7.90 mm');
    if(save)await get('#bend').screenshot({path:'bend.png'});
    await get('#path-view').click();
    assert.equal(await get('#bend svg').first().isVisible(),false);
    await get('#curve-view').selectOption('cut');
    await get('#path-view').click();
    assert.equal(await get('#bend-value').textContent(),continuous?'60.9 → 0.0 px':'13.00 → 7.90 mm');
    if(continuous){
      await get('#curve-view').selectOption('faircovehand');
      assert.equal(await get('#bend-value').textContent(),'61.4 → 0.0 px');
    }
    await fits();
    await get('#bend summary').click();
    if(await get('#passes').isVisible()){
      await get('#passes summary').click();
      for(const object of ['fitting','new']){
        await click('pass-object',object);
        for(const hour of ['dawn','night']){
          await click('pass-hour',hour);
          for(const level of ['noisy','clean','glow']){
            await click('pass-level',level);
            await page.waitForSelector('#stage-photo[aria-busy=false] img');
            const img=get('#stage-photo img');
            const stem=hour+'-flare-'+(object==='new'?selected:'fitting');
            assert.equal(path.basename(await img.getAttribute('src')),stem+'-'+level+'.webp');
            assert.deepEqual(await img.evaluate(im=>[im.naturalWidth,im.naturalHeight]),[966,417]);
            assert.equal(path.basename(await get('#stage-data').getAttribute('href')),stem+'.json');
            assert((await get('#stage-change').textContent()).includes('Y′'));
            await fits();
            if(save&&object==='new'&&hour==='dawn'&&level==='clean')
              await get('#passes').screenshot({path:'passes.png'});
          }
        }
      }
      await get('#passes summary').click();
    }else assert(pilot,'Missing pass comparison');
    for(const die of ['fitting','new']){
      await click('die',die);
      for(const k of ['all','lip','neck','lamp','land']){
        await click('focus',k);
        assert(await get('#diagram svg path').count()>=3);
        assert(!/NaN|undefined/.test(await get('#diagram').innerHTML()));
        await fits();
      }
    }
    if(!pilot)for(const [pose,angleDeg] of Object.entries(poses)){
      await click('pose',pose);
      for(const stage of ['dark','night']){
        await click('power',stage);
        await ready();
        const body=decodeURIComponent((await get('#source-settings').getAttribute('href')).split(',')[1]);
        assert.deepEqual(JSON.parse(body),{angleDeg,shade:'bell',finish:'brass',reachMm:76});
        assert.equal(path.basename(await get('#paper').getAttribute('src')),[pose,stage,'beam',selected].join('-')+'.webp');
        assert(await get('#spot').evaluate(e=>e.offsetLeft>10&&e.offsetTop>10));
        assert.equal(await get('#exposure').getAttribute('href'),await get('#paper').getAttribute('src'));
        assert.equal(await get('#beam-die [value=fitting]').isDisabled(),pose!=='atlas');
        assert.equal(await get('#recipe').getAttribute('href'),'REVIEW.md');
        if(pose==='atlas'){
          await click('beam-die','fitting');
          await ready();
          assert.equal(await get('#recipe').getAttribute('href'),'../fitting/REVIEW.md');
          assert.equal(await get('#exposure').getAttribute('href'),'evidence/atlas-'+stage+'-beam-fitting.webp');
          assert.equal(await get('#exposure').getAttribute('href'),await get('#paper').getAttribute('src'));
          await fits();
          await click('beam-die','new');
          await ready();
          if(stage==='night'&&save)await get('#beam').screenshot({path:'paper.png'});
        }
      }
    }
    await page.goto(home+'#test=depth&time=night&view=part&cut=88');
    await ready();
    assert.equal(await get('#cut').inputValue(),'88');
    assert.equal(await get('#test').inputValue(),'depth');
    for(const [w,h] of [[1280,720],[1024,713],[850,790],[768,980],[430,884],[390,844],[360,740],[320,660]]){
      await resize(w,h);
      await page.goto(home);
      await ready();
      await fits();
      if([1024,390,320].includes(w))await shot(w===390?'phone':'width'+w,true);
      if([390,320].includes(w)&&await get('#passes').isVisible()){
        await get('#passes summary').click();
        await page.waitForSelector('#stage-photo[aria-busy=false] img');
        await fits();
        if(save&&w===390)await get('#passes').screenshot({path:'passes-phone.png'});
        await get('#passes summary').click();
        await page.evaluate(()=>window.scrollTo(0,0));
        await settle(page);
      }
      if(w===390){
        const b=await get('#frame').boundingBox();
        await page.touchscreen.tap(b.x+b.width*.76,b.y+b.height*.4);
        assert(Math.abs(Number(await get('#cut').inputValue())-76)<=2);
      }
      await get('#enlarge').click();
      await page.waitForSelector('.film[aria-busy=false]');
      await fits();
      await get('#exit').click();
    }
    assert.deepEqual(faults,[]);
    console.log('Checked',tests.length,'topics,',api.pairs.length,'pairs, zoom controls, 24 ring traces, ten sections and nine widths.');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
