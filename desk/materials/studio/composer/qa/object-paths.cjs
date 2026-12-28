'use strict';
// node composer/qa/object-paths.cjs — exercise the links a visitor actually sees.
const assert=require('node:assert/strict');
const path=require('node:path');
const {file,launch,settle}=require('../../../../../tools/browser.cjs');
const {sections,objects}=require('../../../../navigation.js');
const {listen}=require('../server.cjs');
const routes=new Map(Object.values(sections).flatMap(([,items])=>items.map(([id,,route])=>[id,route])));
const app=path.resolve(__dirname,'../../../../..');

async function exercise(browser,base,width){
  const context=await browser.newContext({offline:base.startsWith('file:'),viewport:{width,height:844},reducedMotion:'reduce'});
  const errors=[];
  context.on('weberror',error=>errors.push(error.error().message));
  context.on('response',r=>{if(r.status()>=400)errors.push([r.status(),r.url()])});
  context.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url())});
  const p=await context.newPage();
  p.setDefaultTimeout(20000);
  const url=id=>new URL(routes.get(id),base).href;
  const data=()=>new URL(p.url());
  const hash=()=>new URLSearchParams(data().hash.slice(1));
  const on=async id=>{
    await p.locator('html[data-mx-page="'+id+'"]').waitFor({state:'attached'});
    assert.equal(data().pathname,new URL(url(id)).pathname);
    await settle(p);
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),id+' @ '+width);
  };
  const choose=async(id,key)=>{
    const button=p.locator('#mx-picker button');
    await button.click();
    assert.equal(await button.getAttribute('aria-expanded'),'true');
    const choice=p.locator('#mx-choices [data-mx-to="'+id+'"]');
    assert(await choice.isVisible());
    if(key)await choice.press('Enter');
    else await choice.click();
    await on(id);
  };
  const local=async id=>{
    const anchor=p.locator('#mx-sections [data-mx-to="'+id+'"]');
    if(!await anchor.isVisible())await p.click('#mx-toggle');
    await anchor.click();
    await on(id);
  };
  try{
    await p.goto(url('home'));
    await p.click('#mx-primary .mx-top[data-mx-to=objects]');
    await on('objects');
    assert.deepEqual(await p.locator('#mx-collection h2').allTextContents(),objects.map(o=>o.name));
    assert.deepEqual(await p.locator('#mx-choices a').allTextContents(),[...objects.map(o=>o.name),'All objects']);
    await p.evaluate(()=>Promise.all([...document.querySelectorAll('#mx-collection img')].map(img=>img.decode())));
    for(const [category,room] of [['harbour','harbour'],['editors',undefined],['observatory','roomObjects'],['all','all']]){
      await p.click('#mx-groups [href="#'+category+'"]');
      await p.waitForSelector('#mx-groups [href="#'+category+'"][aria-current]');
      assert.deepEqual(await p.locator('#mx-collection h2:visible').allTextContents(),
        objects.filter(o=>room==='all'||o.room===room).map(o=>o.name));
    }
    await p.locator('#mx-picker button').press('ArrowDown');
    assert(await p.locator('#mx-choices a:first-child:focus').count());
    await p.keyboard.press('Escape');
    assert(await p.locator('#mx-picker button:focus').count());
    await p.click('#mx-groups [href="#observatory"]');
    await p.click('#mx-collection [data-mx-to=lamp]');
    await on('lamp');
    await local('form');
    await p.click('#mx-open');
    const index=p.locator('#mx-directory details.mx-here');
    assert.deepEqual(await index.locator('a:visible').allTextContents(),['All objects',...objects.map(o=>o.name)]);
    assert.equal(await index.locator('a[aria-current]:visible').textContent(),'Reading lamp');
    await index.getByRole('button',{name:'Reading lamp pages'}).click();
    assert.equal(await index.locator('#mx-group-lamp [aria-current=page]').getAttribute('data-mx-to'),'form');
    await p.keyboard.press('Escape');
    await p.click('#mx-primary .mx-top[data-mx-to=objects]');
    await on('objects');
    assert.equal(data().hash,'#observatory');
    assert.equal(await p.locator('#mx-collection a:visible').count(),3);
    await choose('objects');
    assert.equal(data().hash,'');
    assert.equal(await p.locator('#mx-collection a:visible').count(),objects.length);
    for(const entry of objects){
      const id=entry.pages[0];
      await p.click('#mx-collection [data-mx-to="'+id+'"]');
      await on(id);
      assert.equal(await p.locator('#mx-primary .mx-top[aria-current]').textContent(),'Objects');
      assert.equal(await p.locator('#mx-choices [aria-current=location]').textContent(),entry.name);
      assert.equal(await p.locator('#mx-sections [aria-current]').getAttribute('data-mx-to'),id);
      await p.click('#mx-primary .mx-top[data-mx-to=objects]');
      await on('objects');
    }

    await choose('vernier',true);
    await p.click('[data-view=west]');
    await p.click('#compare');
    await p.locator('#bench input').fill('64');
    const glass=data().search;
    assert.equal(data().searchParams.get('view'),'west');
    assert.equal(data().searchParams.get('cut'),'64');
    await choose('lamp');
    await p.click('#views button[value=beam]');
    await p.click('#examples button[value=raised]');
    const lamp=data().hash;
    assert.equal(hash().get('frame'),'raised');
    await choose('atlas');
    await p.locator('#pairs button').nth(1).click();
    await p.selectOption('#ribbon','plain');
    const atlas=data().search;
    assert.equal(data().searchParams.get('ribbon'),'plain');
    await choose('vernier');
    assert.equal(data().search,glass);
    assert.equal(await p.locator('#bench input').inputValue(),'64');
    await choose('lamp');
    assert.equal(data().hash,lamp);
    assert.equal(await p.getAttribute('#current','src'),'evidence/beam-raised.webp');
    await choose('atlas');
    assert.equal(data().search,atlas);
    assert.equal(await p.inputValue('#ribbon'),'plain');

    for(const [item,steps] of [['star-glass',['vernier','orrery','enamel','lip','joint']],['reading-lamp',['lamp','form','band']],['atlas',['atlas','progress']]]){
      await p.goto(url('roomObjects')+'#item='+item+'&edition=original&filter=revise&time=19:15&lamp=off');
      await on('roomObjects');
      const state=data().hash.slice(1);
      await p.click('#study-link');
      await on(steps[0]);
      for(const id of steps.slice(1)){
        await local(id);
        assert.equal(data().searchParams.get('register'),state);
        assert.deepEqual(await p.locator('#mx-primary [data-mx-to=scenes]').evaluateAll(links=>links.map(a=>
          new URLSearchParams(a.hash.slice(1)).get('time'))),['19:15','19:15']);
      }
      await local('roomObjects');
      for(const [key,value] of new URLSearchParams(state))assert.equal(hash().get(key),value,key);
      await p.click('#mx-primary .mx-top[data-mx-to=objects]');
      await on('objects');
      await p.click('#mx-collection [data-mx-to="'+steps[0]+'"]');
      await on(steps[0]);
      assert.equal(data().searchParams.get('register'),state);
    }

    for(const [item,id] of [['crown','signal'],['hoist','tide']]){
      await p.goto(url('harbour')+'#item='+item+'&mood=night&filter=gap&through=1');
      await on('harbour');
      const state=data().hash.slice(1);
      await p.click('#study-link');
      await on(id);
      assert.equal(data().searchParams.get('register'),state);
      assert.equal(await p.locator('#mx-primary [data-mx-tab=scenes]').evaluate(a=>
        new URLSearchParams(a.hash.slice(1)).get('mood')),'night');
      if(id==='signal')await p.selectOption('#choose',{index:1});
      await local('harbour');
      assert.equal(data().hash.slice(1),state);
      await p.click('#mx-primary .mx-top[data-mx-to=objects]');
      await on('objects');
      await p.click('#mx-collection [data-mx-to="'+id+'"]');
      await on(id);
      assert.equal(data().searchParams.get('register'),state);
      if(id==='signal')assert.equal(await p.inputValue('#choose'),'1');
    }

    // Explicit links remain authoritative even after visiting a different view.
    await p.goto(url('vernier')+'?view=east');
    await on('vernier');
    assert.equal(await p.getAttribute('#current','src'),'plates/east.webp');
    await p.goto(url('lamp'));
    await on('lamp');
    assert.equal(await p.getAttribute('#current','src'),'evidence/profile-atlas.webp');
    assert.deepEqual(errors,[]);
    console.log(new URL(base).protocol,width,'px · all object cards, quick switching, three saved views, nested studies, inventory returns and direct links passed.');
  }finally{await context.close()}
}
(async()=>{
  const browser=await launch();
  try{
    await exercise(browser,file(path.join(app,'index.html')),390);
    const server=await listen({port:0});
    try{await exercise(browser,'http://127.0.0.1:'+server.address().port+'/index.html',1440)}
    finally{server.closeAllConnections();server.close()}
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
