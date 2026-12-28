'use strict';
// node composer/qa/placement-ui.cjs [--live | --only-live]
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const {engine:I}=require('../../library/editor.js');
const P=require('../../library/placement/engine.js');
const directory=path.resolve(__dirname,'../../.work/placement-ui');
const url=file(path.resolve(__dirname,'../../library/index.html'));
const sizes=[1440,1180,1080,970,870,768,670,500,390,360,320];
const hash=p=>new URL(p.url()).hash;
const source=p=>I.fromHash(hash(p));
const scene=p=>P.fromHash(hash(p));
const choose=(p,k,v)=>p.click('[data-placement='+k+'][data-choice='+v+']');
const action=(p,name)=>p.click('.files [data-action='+name+']');
const shot=(p,name)=>p.screenshot({path:path.join(directory,name+'.png'),fullPage:true});
async function set(p,selector,value) {
  const field=p.locator(selector);
  await field.fill(String(value));
  await field.press('Enter');
}
async function screen(p,width) {
  await p.setViewportSize({width,height:width<861?814:910});
  await settle(p);
  const errors=await p.evaluate(()=>{
    const elements=document.querySelectorAll('body,.shell,main,.under,.under .tools,.scene-options,.scene-controls,.bar,.scene-render,.scene-set,.scene-source,.files');
    return [...elements].filter(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+1)
      .map(e=>[e.id||e.className||e.tagName,e.scrollWidth,e.clientWidth]);
  });
  assert.deepEqual(errors,[],'Horizontal overflow at '+width+'px '+JSON.stringify(errors));
}
async function check(p,expected) {
  await p.locator('#placement').waitFor();
  assert.deepEqual(scene(p),expected);
  assert.equal(await p.isVisible('#instrument'),false);
  for(const name of ['#mx-choices [data-mx-to=instrument]','#mx-sections [data-mx-to=instrument]','header [data-shelf]','footer [data-shelf]','[data-mechanism]']) {
    const link=new URL(await p.getAttribute(name,'href'),p.url());
    assert.deepEqual(I.fromHash(link.hash),expected.design,name+' must open the original design');
  }
  for(const key of ['camera','light']) {
    const pressed=p.locator('[data-placement='+key+'][aria-pressed=true]');
    assert.equal(await pressed.getAttribute('data-choice'),expected[key]);
  }
  assert.equal(await p.isVisible('#placement-position'),expected.support==='bench');
  if(expected.support==='bench') {
    assert.equal(await p.inputValue('#placement-x'),String(expected.transform.translationMm[0]));
    assert.equal(await p.inputValue('#placement-slider'),String(expected.transform.translationMm[0]));
  }
}
async function exact(p,expected) {
  await check(p,expected);
  const img=p.locator('#placement-picture img'),src=P.preview(expected);
  assert.ok(src);
  await img.evaluate(e=>e.decode());
  await p.locator('#placement-status.bundle').waitFor();
  assert.equal(await img.getAttribute('src'),'../../../../output/nocturne/'+src);
  assert.ok(await p.isVisible('#placement-image'));
}
async function estimate(p,expected,kind='live') {
  await check(p,expected);
  assert.equal(P.preview(expected),null);
  await p.locator('#placement-status.'+kind).waitFor();
  assert.ok(await p.isVisible('#placement-picture '+(kind==='live'?'canvas':'.scene-diagram')));
  assert.equal(await p.locator('#placement-picture img').count(),0);
  assert.equal(await p.isVisible('#placement-image'),false);
  assert.ok(await p.isVisible('#placement-note'));
}
async function saved(p,expected) {
  await p.click('#placement-agent');
  assert.deepEqual(JSON.parse(await p.inputValue('#placement-request')),{method:'resolve',params:{spec:expected}});
  await p.keyboard.press('Escape');
  await p.locator('#panel').waitFor({state:'hidden'});
  await action(p,'share');
  const shared=new URL(await p.inputValue('#share-url'));
  assert.deepEqual(P.fromHash(shared.hash),expected);
  assert.deepEqual(JSON.parse(await p.inputValue('#design-json')),expected);
  await p.keyboard.press('Escape');
  await p.locator('#panel').waitFor({state:'hidden'});
  const [download]=await Promise.all([p.waitForEvent('download'),action(p,'export')]);
  const out=path.join(directory,download.suggestedFilename());
  await download.saveAs(out);
  assert.deepEqual(P.parse(fs.readFileSync(out,'utf8')),expected);
  await p.goto(url+'?host=station');
  await action(p,'open');
  await p.setInputFiles('#file',out);
  await p.locator('#panel').waitFor({state:'hidden'});
  await check(p,expected);
  await p.reload();
  await check(p,expected);
  await action(p,'open');
  await p.fill('#json',JSON.stringify({...expected,support:'unsupported'}));
  await p.click('#open-form button');
  await p.locator('#panel-alert').waitFor();
  assert.deepEqual(scene(p),expected);
  await p.keyboard.press('Escape');
  await p.locator('#panel').waitFor({state:'hidden'});
  await p.goto(shared.href);
  await check(p,expected);
}
async function offline(p) {
  const panel=P.create(P.example('station')), cuff=P.create(P.example('cuff'));
  const rail=P.patch(panel,{support:'rail'}), raised=P.patch(rail,{camera:'raised'});
  await p.goto(url+'?place=station&support=bench');
  await exact(p,panel);
  for(const size of sizes) {
    await screen(p,size);
    if([1440,390].includes(size))await shot(p,'station-'+size);
  }
  await screen(p,1280);
  await p.click('#placement-expand');
  await p.locator('#panel .enlarged').waitFor();
  await p.keyboard.press('Escape');
  await p.locator('#panel').waitFor({state:'hidden'});
  await set(p,'#placement-x',-8);
  const displaced=P.patch(panel,{lateralMm:-8});
  await estimate(p,displaced);
  await choose(p,'support','rail');
  await exact(p,rail);
  await p.click('#placement-undo');
  await estimate(p,displaced);
  await p.click('#placement-redo');
  await exact(p,rail);
  await choose(p,'camera','raised');
  await estimate(p,raised);
  await choose(p,'light','platform');
  await estimate(p,P.patch(raised,{light:'platform'}));
  await p.click('#placement-match');
  await exact(p,P.patch(rail,{light:'platform'}));
  await p.click('#placement-reset');
  await exact(p,panel);
  await p.goto(url+'?place=station&support=rail');
  await exact(p,rail);
  await p.click('header [data-shelf]');
  await p.locator('#return').waitFor({state:'attached'});
  assert.deepEqual(I.fromHash(new URL(await p.getAttribute('#return','href'),url).hash),panel.design);
  await p.goto(url+'?place=cuff&support=bench');
  await exact(p,cuff);
  assert.equal(await p.locator('[data-placement=support]').count(),0);
  await screen(p,390);
  await choose(p,'camera','low');
  await choose(p,'light','right');
  await exact(p,P.patch(cuff,{camera:'low',light:'right'}));
  await p.click('[data-shift="1"]');
  const moved=P.patch(cuff,{lateralMm:8,camera:'low',light:'right'});
  await estimate(p,moved);
  await shot(p,'cuff-390');
  await p.click('#placement-match');
  await exact(p,P.patch(moved,{lateralMm:0}));
  await p.keyboard.press('Control+z');
  await estimate(p,moved);
  await p.click('#placement-back');
  assert.deepEqual(source(p),cuff.design);
  await p.click('#place');
  await estimate(p,moved);
  await p.click('#placement-render');
  await p.locator('#renderer-setup').waitFor();
  await p.keyboard.press('Escape');
  await p.locator('#renderer-setup').waitFor({state:'hidden'});
  await saved(p,moved);
  await screen(p,1440);
  await p.goto(url+'?place=cuff&lateralMm=-3');
  await estimate(p,P.patch(cuff,{lateralMm:-3}));
  for (const bad of ['lateralMm=','camera=high&camera=low','support=rail']) {
    await p.goto(url+'?place=cuff&'+bad);
    await p.locator('#toast').waitFor();
    assert.ok(await p.isVisible('#instrument'));
  }
  await p.goto(url+'?host=station');
  const defaults=source(p);
  for(const size of sizes)await screen(p,size);
  await screen(p,1440);
  await p.click('#place');
  await estimate(p,P.create(defaults));
  await p.click('#placement-match');
  await exact(p,P.create(defaults,{light:'parlour'}));
  await p.click('#placement-back');
  await p.click('.binding[data-part=gauge]');
  await p.click('[id="choice-gauge.alloy-nickel"]');
  await p.click('#tab-dial');
  await set(p,'[id="edit-gauge.reading"]',42);
  await p.click('[id="lock-gauge.reading"]');
  await p.click('#tab-camera');
  await set(p,'[id="edit-scene.yawDeg"]',13);
  const edited=source(p);
  assert.ok(edited.locks.includes('gauge.reading'));
  assert.equal(edited.values['gauge.reading'],42);
  assert.equal(edited.values['gauge.alloy'],'nickel');
  assert.equal(edited.camera.yawDeg,13);
  await p.click('#place');
  await choose(p,'support','rail');
  await choose(p,'camera','raised');
  const custom=P.create(edited,{light:'parlour',support:'rail',camera:'raised'});
  await estimate(p,custom);
  assert.equal(await p.isVisible('#placement-match'),false);
  await shot(p,'custom-rail');
  await saved(p,custom);
  await p.click('#placement-back');
  assert.deepEqual(source(p),edited);
  await p.locator('#current canvas').waitFor();
  await p.click('#place');
  await estimate(p,custom);
  await action(p,'open');
  await p.fill('#json',JSON.stringify(edited));
  await p.click('#open-form button');
  await p.locator('#current canvas').waitFor();
  assert.deepEqual(source(p),edited);
  await p.click('#place');
  await estimate(p,P.create(edited));
  // A file opened without GPU support must not leave the previous plate in place.
  await p.addInitScript(()=>{
    const real=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...args) {
      return type==='webgl2'?null:real.call(this,type,...args);
    };
  });
  await p.goto(url+'?place=station&support=rail&camera=raised');
  await estimate(p,raised,'diagram');
}
async function online(p,origin) {
  const local=origin+'/desk/materials/studio/library/';
  await p.goto(local+'index.html?place=station&support=rail');
  await exact(p,P.create(P.example('station'),{support:'rail'}));
  await p.waitForFunction(()=>Rendering.ready);
  await p.selectOption('#placement-quality','final');
  assert.equal(await p.inputValue('#placement-size'),'1536');
  await screen(p,360);
  await p.selectOption('#placement-quality','preview');
  assert.equal(await p.inputValue('#placement-size'),'900');
  await screen(p,1280);
  const design=I.create({'scene.host':'cuff','gauge.reading':45});
  const expected=P.create(design,{camera:'low',light:'right',lateralMm:3});
  await p.goto(local+P.link(expected));
  await estimate(p,expected);
  await p.waitForFunction(()=>Rendering.ready);
  await p.selectOption('#placement-size','720');
  await p.click('#placement-render');
  await p.waitForSelector('#placement-status.render, #placement-error:not([hidden])',{timeout:300000});
  assert.equal(await p.textContent('#placement-error'),'');
  await check(p,expected);
  const img=p.locator('#placement-picture img');
  assert.deepEqual(await img.evaluate(e=>[e.naturalWidth,e.naturalHeight]),[720,480]);
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#placement-image')]);
  const image=path.join(directory,download.suggestedFilename());
  await download.saveAs(image);
  assert.equal(fs.readFileSync(image).subarray(8,12).toString(),'WEBP');
  await shot(p,'rendered');
  await set(p,'#placement-x',4);
  await estimate(p,P.patch(expected,{lateralMm:4}));
  await p.click('#placement-undo');
  await p.locator('#placement-status.render').waitFor();
  await check(p,expected);
}
async function run() {
  fs.mkdirSync(directory,{recursive:true});
  const browser=await launch(),faults=[];
  let server;
  try {
    async function test(offline,callback,origin) {
      const ctx=await browser.newContext({offline,acceptDownloads:true,viewport:{width:1440,height:910}});
      ctx.on('weberror',e=>faults.push(e.error().message));
      ctx.on('response',r=>{if(r.status()>=400)faults.push([r.status(),r.url()])});
      ctx.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')faults.push(r.url())});
      ctx.on('request',r=>{if(offline&&/^https?:/.test(r.url()))faults.push(r.url())});
      ctx.setDefaultTimeout(25000);
      const page=await ctx.newPage();
      try {
        await callback(page,origin);
        assert.deepEqual(faults,[]);
      }catch(error) {
        console.error(faults);
        await shot(page,'failure');
        throw error;
      }finally{await ctx.close();}
    }
    if(!process.argv.includes('--only-live')) {
      await test(true,offline);
      console.log('All three offline placements passed at '+sizes.length+' widths, including edits, locks, shelf links, exact plates, estimates, fallback, agent request and JSON round trips.');
    }
    if(process.argv.includes('--live')||process.argv.includes('--only-live')) {
      server=await require('../server.cjs').listen({port:0});
      await test(false,online,'http://127.0.0.1:'+server.address().port);
      console.log('Local placement passed for bundled image, custom render, WebP download and edit invalidation.');
    }
  }finally{
    await browser.close();
    if(server) {
      server.closeAllConnections();
      server.close();
      await require('../operations.cjs').shutdown();
    }
  }
}
run().catch(error=>{console.error(error);process.exitCode=1;});
