'use strict';
// node composer/qa/scene-paths.cjs — switch the scene and the tool independently.
const assert=require('node:assert/strict');
const path=require('node:path');
const {file,launch,settle}=require('../../../../../tools/browser.cjs');
const {listen}=require('../server.cjs');
const {scenes,sceneTools,sections}=require('../../../../navigation.js');
const routes=new Map(sections.scenes[1].map(([id,,path])=>[id,path]));
async function exercise(browser,base,width){
  const context=await browser.newContext({offline:base.startsWith('file:'),viewport:{width,height:844},reducedMotion:'reduce'});
  const faults=[];
  context.on('weberror',e=>faults.push(e.error().message));
  context.on('response',r=>{if(r.status()>=400)faults.push([r.status(),r.url()])});
  context.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')faults.push([r.failure().errorText,r.url()])});
  const p=await context.newPage();
  p.setDefaultTimeout(18000);
  const url=id=>new URL(routes.get(id),base);
  const hash=()=>new URLSearchParams(new URL(p.url()).hash.slice(1));
  const ready=async id=>{
    const ids=scenes.find(group=>group.includes(id));
    const active=ids[0];
    await p.locator('#mx-sections [data-mx-to="'+id+'"][aria-current]').waitFor();
    if(id==='scenes')await p.waitForSelector('#stage[aria-busy=false] #current img[data-frame]');
    if(id==='lighting')await p.waitForSelector('#pictures[aria-busy=false] img');
    if(id==='tidegate')await p.waitForSelector('#panorama[aria-busy=false]');
    if(id==='harbourBook')await p.waitForSelector('#study-frame[aria-busy=false]');
    await settle(p);
    assert.equal(new URL(p.url()).pathname,url(id).pathname);
    assert.deepEqual(await p.locator('#mx-scenes a').allTextContents(),['The Star Glass','The Tide Gate']);
    assert.deepEqual(await p.locator('#mx-scene-choices a').allTextContents(),['The Star Glass','The Tide Gate']);
    assert.deepEqual(await p.locator('#mx-scene-choices a').evaluateAll(as=>as.map(a=>a.dataset.mxTo)),
      scenes.map(group=>group[ids.indexOf(id)]));
    assert.equal(await p.getAttribute('#mx-scenes [aria-current]','data-mx-scene'),active);
    assert.equal(await p.getAttribute('#mx-scene-choices [aria-current=location]','data-mx-scene'),active);
    assert.deepEqual(await p.locator('#mx-sections a').allTextContents(),sceneTools);
    assert.equal(await p.locator('#mx-primary .mx-top[aria-current]').textContent(),'Scenes');
    assert.equal(await p.locator('#mx-sections [aria-current]').count(),1);
    const issues=await p.evaluate(()=>{
      window.scrollTo(0,0);
      const bad=[];
      if(document.documentElement.scrollWidth>innerWidth+1)bad.push('horizontal overflow');
      const places=document.querySelector('#mx-scenes').getBoundingClientRect();
      const views=document.querySelector('#mx-sections').getBoundingClientRect();
      if(views.top<places.bottom-1)bad.push('scene and tool rows overlap');
      for(const action of document.querySelectorAll('#mx-context .mx-tools a,#mx-context .mx-tools button')){
        if(action.offsetWidth&&action.getBoundingClientRect().top<places.bottom-1)bad.push('action in scene row');
      }
      for(const a of document.querySelectorAll('#mx-scenes a,#mx-sections a')){
        const r=a.getBoundingClientRect();
        if(!a.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)))bad.push(a.textContent);
      }
      return bad;
    });
    assert.deepEqual(issues,[],id+': '+issues.join(', '));
  };
  const switchTo=async(id,byScene=false)=>{
    const dest=p.locator((byScene?'#mx-scenes':'#mx-sections')+' [data-mx-to="'+id+'"]');
    await dest.click();
    await ready(id);
  };
  try{
    await p.goto(url('scenes').href+'#time=19:15&lamp=off&view=atlas&ref=06:15,auto&cut=32');
    await ready('scenes');
    const room=Object.fromEntries(hash());
    // Dismissing a menu must leave the comparison visible underneath it.
    for (const selector of ['#mx-picker', '#mx-scene-picker']) {
      const chooser=p.locator(selector+' button');
      await chooser.press('ArrowDown');
      const label=selector==='#mx-picker'?'Objects':'Scenes';
      assert.equal(await p.locator(selector).getByRole('group',{name:label}).count(),1);
      await p.keyboard.press('Escape');
      assert.equal(await chooser.getAttribute('aria-expanded'),'false');
      assert.equal(await p.getAttribute('#compare','aria-pressed'),'true');
      assert.deepEqual(Object.fromEntries(hash()),room);
    }
    await p.click('#mx-scene-picker button');
    await p.locator('#mx-scene-choices [data-mx-to=tidegate]').click();
    await ready('tidegate');
    await p.click('#clock [data-choice=night]');
    await p.click('#isolate');
    await p.click('#format [data-choice=split]');
    await p.selectOption('#against-light','day');
    await p.waitForSelector('#panorama .left img[data-key=day]');
    assert.equal(hash().get('ref'),'day');
    const lamp=hash().get('lights');
    assert(lamp);
    await p.click('#play');
    await p.waitForFunction(()=>document.querySelector('#play').getAttribute('aria-pressed')==='true');
    await p.click('#play');
    assert.equal(await p.getAttribute('#play','aria-pressed'),'false');
    await p.click('#later');
    await p.click('#clock [data-choice=night]');
    assert.equal(hash().get('lights'),lamp);
    await switchTo('harbour');
    assert.equal(hash().get('mood'),'night');
    await p.click('.switcher [data-study=staff]');
    await p.click('#moods [data-name=dawn]');
    await switchTo('tidegate');
    assert.equal(hash().get('mood'),'dawn');
    assert.equal(hash().get('lights'),lamp);
    assert.equal(hash().get('ref'),'day');
    await switchTo('harbour');
    assert.equal(hash().get('item'),'staff');
    await switchTo('roomObjects',true);
    assert.equal(hash().get('time'),room.time);
    assert.equal(hash().get('lamp'),room.lamp);
    assert.equal(hash().get('item'),'atlas');
    assert.equal(new URLSearchParams(hash().get('mood')).get('cut'),room.cut);
    await switchTo('harbour',true);
    assert.equal(hash().get('item'),'staff');
    assert.equal(hash().get('mood'),'dawn');
    await switchTo('harbourBook');
    await p.click('#mx-open');
    const menu=p.locator('#mx-directory details.mx-here');
    assert.deepEqual(await menu.locator('a:visible').allTextContents(),['The Star Glass','The Tide Gate']);
    await menu.getByRole('button',{name:'The Tide Gate tools'}).click();
    assert.deepEqual(await menu.locator('#mx-group-tidegate a:visible').allTextContents(),sceneTools);
    assert.equal(await menu.locator('[data-mx-scene=scenes]').getAttribute('data-mx-to'),'lighting');
    await p.locator('#mx-directory input').fill('scene');
    assert.deepEqual(await p.locator('#mx-directory nav a').evaluateAll(as=>as.map(a=>[a.textContent,a.dataset.mxTo])),
      [['The Star Glass','lighting'],['The Tide Gate','harbourBook']]);
    await p.keyboard.press('Escape');
    await p.click('#stops a[href="#study=fluids"]');
    await p.waitForFunction(()=>location.hash.includes('study=fluids'));
    await p.click('#related a[href="synthesis/index.html#fluids"]');
    await p.waitForSelector('html[data-mx-page=fieldNotes] #topics [aria-current]');
    assert.equal(await p.getAttribute('#topics [aria-current]','href'),'#fluids');
    assert.equal(await p.getAttribute('#mx-sections [aria-current]','data-mx-to'),'harbourBook');
    for(const topic of ['air','sky','water','glass','signal','dust','fluids']){
      await p.click('#topics [href="#'+topic+'"]');
      await p.waitForSelector('#topics [aria-current][href="#'+topic+'"]');
      const addresses=await p.locator('#experiment,a[data-mx-to=harbourBook]').evaluateAll(as=>as.map(a=>a.hash));
      assert.deepEqual(addresses,Array(4).fill('#study='+topic));
      assert.equal(await p.locator('article:visible').count(),1);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),topic);
    }
    await p.emulateMedia({media:'print'});
    assert(!await p.locator('#mx-header').isVisible());
    assert.equal(await p.locator('article:visible').count(),7);
    await p.emulateMedia({media:'screen'});
    await p.click('#experiment');
    await ready('harbourBook');
    assert.equal(hash().get('study'),'fluids');
    await switchTo('lighting',true);
    await switchTo('harbourBook',true);
    assert.equal(hash().get('study'),'fluids');
    await p.click('#mx-primary [data-mx-tab=concepts]');
    await p.click('#mx-primary [data-mx-tab=scenes]');
    await ready('tidegate');
    assert.equal(hash().get('lights'),lamp);
    await switchTo('scenes',true);
    assert.equal(hash().get('time'),room.time);
    await switchTo('roomObjects');
    const edited=hash().get('time');
    await switchTo('lighting');
    await switchTo('scenes');
    assert.equal(hash().get('time'),edited);
    await p.goBack();
    await ready('lighting');
    await p.goForward();
    await ready('scenes');
    await p.click('#mx-header .brand');
    const cards=p.locator('.room-study');
    assert.deepEqual(await cards.locator('h2').allTextContents(),['The Star Glass','The Tide Gate']);
    for(const [index,ids] of scenes.entries()){
      const actions=cards.nth(index).locator('.actions a');
      assert.deepEqual(await actions.allTextContents(),sceneTools);
      assert.deepEqual(await actions.evaluateAll(as=>as.map(a=>a.dataset.mxTo)),ids);
      assert.deepEqual(await actions.evaluateAll(as=>as.map(a=>a.pathname)),ids.map(id=>url(id).pathname));
    }
    await cards.nth(1).locator('.actions [data-mx-to=harbourBook]').click();
    await ready('harbourBook');
    assert.equal(hash().get('study'),'fluids');
    await p.click('#mx-header .brand');
    await cards.nth(1).locator('.room-view').click();
    await ready('tidegate');
    assert.equal(hash().get('mood'),'day');
    assert.equal(hash().get('ref'),'dawn');
    await p.waitForSelector('#panorama .left img[data-key=dawn]');
    assert.deepEqual(faults,[]);
    console.log(new URL(base).protocol,width,'px · matched tools, playback, comparison, circuit mix, selected item, notebook, Back and Forward passed.');
  }finally{await context.close()}
}
(async()=>{
  const b=await launch();
  try{
    await exercise(b,file(path.resolve(__dirname,'../../../../../index.html')),320);
    const server=await listen({port:0});
    try{await exercise(b,'http://127.0.0.1:'+server.address().port+'/index.html',1440)}
    finally{server.closeAllConnections();server.close()}
  }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
