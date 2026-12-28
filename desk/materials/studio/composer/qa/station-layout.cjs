'use strict';
// node composer/qa/station-layout.cjs [--live] [--complete]
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch,file,settle,navigationLink}=require('../../../../../tools/browser.cjs');
const {engine:I,studio:S}=require('../../library/editor.js');
const P=require('../../library/station/engine.js');
const {execute}=require('../operations.cjs');
const directory=path.resolve(__dirname,'../../.work/station-check');
const url=file(path.resolve(__dirname,'../../library/index.html'));
const complete=process.argv.includes('--complete');
const sizes=[1440,1366,1280,1190,1100,1024,975,870,780,670,550,450,390,360,320];
const current=p=>I.fromHash(new URL(p.url()).hash);
const pick=(p,key,value)=>p.locator('[id="choice-'+key+'-'+value+'"]').click();
const toggle=(p,k)=>p.locator('[id="lock-'+k+'"]').click();
const tab=(p,name)=>p.click('#tab-'+name);
const action=(p,name)=>p.click('[data-action='+name+']');
async function set(p,k,n){
  const field=p.locator('input[id="edit-'+k+'"]');
  await field.fill(String(n));
  await field.press('Enter');
}
async function check(p,spec){
  await p.waitForFunction(()=>location.hash.startsWith('#spec='));
  assert.deepEqual(current(p),spec);
  assert.deepEqual(await p.evaluate(()=>Explorer.engine.resolve(Explorer.engine.fromHash(location.hash))),
    execute('resolve',{spec}));
}
async function exact(p){
  await p.locator('#current img').waitFor();
  await p.locator('#current img').evaluate(img=>img.decode());
  assert.equal(await p.locator('#current img').getAttribute('src'),S.preview(current(p)));
}
async function screen(p,width,name,save=false){
  await p.setViewportSize({width,height:width>=860?900:814});
  await settle(p);
  const errors=await p.evaluate(async()=>{
    await Promise.all([...document.images].filter(el=>el.src).map(el=>el.decode()));
    const seen=new Set(),problems=[];
    for(const el of document.querySelectorAll('[id]')){
      if(seen.has(el.id))problems.push('duplicate id '+el.id);
      seen.add(el.id);
    }
    const checks='body,.shell,main,.field,dialog,#fields,.field-top,.mast,.links,.bar,.actions,.selectors,.switch,.choices,#tabs,#hosts,#views,.bindings,.binding,.field-title,.diff-rows';
    for(const el of document.querySelectorAll(checks))if(el.clientWidth&&el.scrollWidth>el.clientWidth+1)
      problems.push([el.id||el.className,el.clientWidth,el.scrollWidth]);
    return problems;
  });
  assert.deepEqual(errors,[],name+' '+width+'px '+JSON.stringify(errors));
  if(save)await p.screenshot({path:path.join(directory,'station-'+name+width+'.png'),fullPage:true});
}
async function navigate(p,spec){
  await p.goto(new URL(I.link(spec),url).href);
  await p.locator('#tab-signal').waitFor();
  await check(p,spec);
  await p.click('[data-matrix]');
  assert.equal(await p.locator('#hosts [aria-pressed=true]').getAttribute('data-host'),'station');
  if(complete)assert.equal(await p.locator('.card img:not([hidden])').count(),20);
  await p.click('#return');
  await check(p,spec);
  await (await navigationLink(p,'[data-shelf]')).click();
  assert.match(await p.locator('#context').textContent(),/Signal panel/);
  await p.click('#return');
  await check(p,spec);
  await p.click('[data-mechanism]');
  await p.locator('#canvas').waitFor();
  await p.locator('#number').fill('37');
  await p.locator('#number').press('Enter');
  await p.locator('a.back').first().click();
  await check(p,I.patch(spec,{'gauge.reading':37}));
  const carry=current(p);
  await (await navigationLink(p,'[data-editor=cabinet]')).click();
  await (await navigationLink(p,'[data-editor=instrument]')).click();
  await check(p,carry);
}
async function offline(p){
  const base=P.create(),copper=I.patch(base,{'materials.alloy':'copper'});
  const nickel=I.patch(copper,{'lamp.alloy':'nickel'});
  for(const name of ['shared-alloy','lamp-alloy','station-light']){
    const {tool,before,after}=require('../../library/editor.js').study(name);
    await p.goto(url+'?study='+name);
    await check(p,after);
    await exact(p);
    assert.equal(await p.locator('#tab-'+tool).getAttribute('aria-selected'),'true');
    assert.equal(await p.locator('#baseline img').getAttribute('src'),S.preview(before));
    const description={'shared-alloy':'1 edit · 2 inherited','lamp-alloy':'1 edit','station-light':'1 edit · 7 inherited'};
    assert.equal(await p.locator('#difference strong').textContent(),description[name]);
    await screen(p,1440,name,true);
    await screen(p,390,name,true);
    await p.reload();
    await check(p,after);
    if(name==='lamp-alloy'){
      await pick(p,'scene.host','control');
      const standalone=current(p);
      await p.reload();
      await check(p,standalone);
      assert.equal(await p.locator('#tab-finish').getAttribute('aria-selected'),'true');
      assert.equal(await p.locator('#tab-signal').count(),0);
    }
    await action(p,'restore');
    await check(p,before);
    await action(p,'pin');
    assert.equal(new URL(p.url()).searchParams.has('study'),false);
    await p.reload();
    assert.equal(await p.locator('#baseline').isVisible(),false);
    await p.setViewportSize({width:1440,height:910});
  }
  await p.goto(url+'?host=station');
  await check(p,base);
  await exact(p);
  assert.equal(await p.locator('#tabs button').count(),6);
  assert.equal(await p.locator('#views .segment button').count(),4);
  for(const name of ['finish','signal']){
    await tab(p,name);
    for(const width of sizes)await screen(p,width,name,[1440,1024,390,320].includes(width));
    await p.setViewportSize({width:1440,height:910});
  }
  assert.equal(await p.locator('.lenses i').count(),3);
  await p.locator('#tab-signal').press('ArrowRight');
  assert.equal(await p.locator('[role=tab][aria-selected=true]').textContent(),'Camera');
  assert.match(await p.locator('#fields .hint').textContent(),/full panel/);
  await tab(p,'build');
  assert.equal(await p.locator('[id="label-gauge.construction"]').textContent(),'Gauge parts');
  await p.locator('#current .targets [data-tool=dial]').click();
  assert.equal(await p.locator('[role=tab][aria-selected=true]').textContent(),'Dial');
  await p.locator('#current .targets [data-tool=signal]').click();
  assert.equal(await p.locator('[role=tab][aria-selected=true]').textContent(),'Signal');
  await pick(p,'scene.view','lamp');
  await exact(p);
  assert.equal(await p.locator('.targets button').count(),1);
  await p.click('#fields [data-key="scene.view"]');
  await check(p,base);
  await tab(p,'finish');
  await action(p,'pin');
  await pick(p,'materials.alloy','copper');
  await check(p,copper);
  await exact(p);
  assert.equal(await p.locator('.diff-rows>div').count(),3);
  assert.deepEqual(await p.locator('.binding small').allTextContents(),['Copper · Shared','Copper · Shared']);
  await screen(p,1440,'shared',true);
  await p.click('.binding[data-part=lamp]');
  await pick(p,'lamp.alloy','nickel');
  await check(p,nickel);
  await exact(p);
  await tab(p,'finish');
  assert.deepEqual(await p.locator('.binding small').allTextContents(),['Copper · Shared','Nickel · Local']);
  await screen(p,320,'paired',true);
  await p.setViewportSize({width:1440,height:910});
  await action(p,'restore');
  await action(p,'pin');
  await check(p,base);
  await tab(p,'signal');
  await toggle(p,'lamp.alloy');
  await tab(p,'finish');
  await pick(p,'materials.alloy','copper');
  await check(p,P.locks(base,['lamp.alloy']));
  assert.match(await p.locator('#toast').textContent(),/locked/i);
  await tab(p,'signal');
  await toggle(p,'lamp.alloy');
  await pick(p,'lamp.lens','ruby');
  await set(p,'lamp.power',0.37);
  await toggle(p,'lamp.lens');
  const custom=P.create({'lamp.power':0.37,'lamp.lens':'ruby'},['lamp.lens']);
  await check(p,custom);
  await p.locator('#current[data-live=ready] canvas').waitFor();
  assert.equal(await p.locator('#current img').count(),0);
  assert.equal(await p.locator('[data-action=expand]').isDisabled(),true);
  await screen(p,1440,'live',true);
  await action(p,'pin');
  await pick(p,'scene.host','cuff');
  assert.equal(await p.locator('#tab-signal').count(),0);
  assert.equal(await p.locator('#views .segment button').count(),3);
  assert.doesNotMatch(await p.locator('#difference').textContent(),/undefined/);
  await pick(p,'scene.host','station');
  await check(p,custom);
  await action(p,'undo');
  assert.equal(current(p).values['scene.host'],'cuff');
  await action(p,'redo');
  await check(p,custom);
  await action(p,'pin');
  await p.reload();
  await check(p,custom);
  await tab(p,'signal');
  await action(p,'reset');
  await check(p,P.create({'lamp.lens':'ruby'},['lamp.lens']));
  await navigate(p,custom);
  await p.goto(url);
  await action(p,'open');
  await p.setInputFiles('#file',path.resolve(__dirname,'../../library/station/examples/ruby.json'));
  await p.locator('#panel').waitFor({state:'hidden'});
  await check(p,require('../../library/station/examples/ruby.json'));
  await pick(p,'scene.host','cabinet');
  await pick(p,'scene.host','station');
  await check(p,require('../../library/station/examples/ruby.json'));
  await p.goto(url);
  await pick(p,'scene.host','station');
  await check(p,base);
  await p.click('.binding[data-part=gauge]');
  assert.equal(await p.locator('#overrides').evaluate(el=>el.open),true);
  await pick(p,'gauge.alloy','nickel');
  await check(p,P.patch(base,{'gauge.alloy':'nickel'}));
  await p.click('[id="inherit-gauge.alloy"]');
  await check(p,base);
}
async function online(p,origin){
  await p.goto(origin+'/desk/materials/studio/library/index.html?host=station');
  await exact(p);
  await action(p,'export');
  const views=await p.locator('#render-form input[name=view]').all();
  assert.equal(views.length,4);
  for(const field of views)await field.check();
  const waiting=p.waitForEvent('download',{timeout:120000});
  await p.click('#render-form button[type=submit]');
  const download=await waiting;
  assert.equal(await download.failure(),null);
  assert.match(download.suggestedFilename(),/^nocturne-[a-f0-9]{12}\.zip$/);
  const zip=await download.path();
  const report=await require('../verify.cjs').verify(zip);
  assert.deepEqual(report.views,['full','gauge','movement','lamp']);
  assert.deepEqual(report.local,{changed:[],missing:[],skipped:[]});
  await pick(p,'scene.host','control');
  await action(p,'open');
  await p.setInputFiles('#file',zip);
  await p.locator('#panel').waitFor({state:'hidden'});
  await check(p,P.create());
  await tab(p,'signal');
  await set(p,'lamp.power',0.37);
  await check(p,P.create({'lamp.power':0.37}));
  const image=p.locator('#current img[src^="/artifact/"]');
  await image.waitFor({timeout:300000});
  await image.evaluate(img=>img.decode());
  await screen(p,1280,'online',true);
  const expected=await require('../station.cjs').R.frame(current(p),{quality:'preview',width:900},new AbortController().signal);
  assert.equal(await image.getAttribute('src'),expected.receipt.url);
}
async function run(){
  fs.mkdirSync(directory,{recursive:true});
  const browser=await launch(),faults=[];
  let server;
  try{
    async function context(offline){
      const ctx=await browser.newContext({offline,acceptDownloads:true,viewport:{width:1440,height:910}});
      ctx.on('weberror',e=>faults.push(e.error().message));
      ctx.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')faults.push(r.url())});
      ctx.on('response',r=>{if(r.status()>=400)faults.push([r.status(),r.url()])});
      ctx.on('request',r=>{if(offline&&/^https?:/.test(r.url()))faults.push(r.url())});
      ctx.setDefaultTimeout(25000);
      return ctx;
    }
    if(!process.argv.includes('--only-live')){
      const local=await context(true);
      await offline(await local.newPage());
      await local.close();
      assert.deepEqual(faults,[]);
      console.log('Offline station, '+sizes.length+' widths, housing links, locks, pin, live controls, editor and agent parity, file import and round trips passed.');
    }
    if(process.argv.includes('--live')||process.argv.includes('--only-live')){
      server=await require('../server.cjs').listen({port:0});
      const http=await context(false);
      await online(await http.newPage(),'http://127.0.0.1:'+server.address().port);
      await http.close();
      assert.deepEqual(faults,[]);
      console.log('Live station download, four-view ZIP verification, reimport and custom Cycles image passed.');
    }
  }finally{
    await browser.close();
    if(server){
      server.closeAllConnections();
      server.close();
      await require('../operations.cjs').shutdown();
    }
  }
}
run().catch(error=>{console.error(error);process.exitCode=1});
