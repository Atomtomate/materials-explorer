'use strict';
// Run with node composer/qa/archive.cjs. No server, worker or downloads required.
const assert=require('node:assert/strict');
const path=require('node:path');
const {file,launch,navigationLink}=require('../../../../../tools/browser.cjs');
const C=require('../design.js');
const url=name=>file(path.resolve(__dirname,'../..',name));
const editor=url('index.html'),studies=url('studies.html');
const catalog=url('catalog/index.html'),dial=url('patterns/index.html');
const original='day evening rake flat new oxblood stamp touch bare stored rub blend joiner maple burl grown'.split(' ');
const chapters=['cabinet','textures','metals','boards','details','scale','notes'];

async function images(page,selector) {
  await page.waitForFunction(selector=>{
    const images=[...document.querySelectorAll(selector)];
    return images.length>0&&images.every(img=>img.complete&&img.naturalWidth>0);
  },selector);
}
async function scene(page,key) {
  await page.waitForFunction(key=>{
    const img=document.querySelector('#main-image');
    return document.querySelector('#picture')?.dataset.plate===key&&
      img.complete&&img.naturalWidth>0&&img.currentSrc===new URL('plates/'+key+'.webp',location.href).href;
  },key);
  // The blend chip appears in two groups. Exactly one must be visible and selected.
  const active=page.locator('#studies [data-key][aria-pressed=true]:visible');
  assert.equal(await active.getAttribute('data-key'),key);
  await images(page,'#studies [data-key="'+key+'"] img');
}
async function chapter(page,id) {
  await page.waitForFunction(id=>{
    const rect=document.getElementById(id)?.getBoundingClientRect();
    return rect&&rect.top<innerHeight&&rect.bottom>0;
  },id);
  if(id==='cabinet')await scene(page,'touch');
  else if(id!=='notes')await images(page,'#'+id+' img');
}

async function run() {
  const browser=await launch();
  const errors=[];
  let route='Editor';
  try {
    const page=await browser.newPage({offline:true,reducedMotion:'reduce',viewport:{width:1440,height:900}});
    page.setDefaultTimeout(5000);
    page.on('pageerror',err=>errors.push(route+' '+err.message));
    page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push(req.url())});
    page.on('requestfailed',req=>{
      if(req.failure().errorText!=='net::ERR_ABORTED')errors.push(req.url()+' '+req.failure().errorText);
    });
    const follow=async(selector,target)=>{
      route=target;
      await page.locator(selector).click();
      await page.waitForURL(target);
    };
    const spec=C.create({'scene.lighting':'lamp'});
    const resume=async()=>{
      const link=await navigationLink(page,'#mx-choices [data-mx-to=cabinet]');
      await link.click();
      await page.waitForURL(u=>u.pathname===new URL(editor).pathname);
      await images(page,'#current img');
      assert.deepEqual(C.fromHash(new URL(page.url()).hash),spec);
    };
    const linked=new URL(C.link(spec),editor).href;
    await page.goto(linked);
    await images(page,'#current img');
    assert.equal(page.url(),linked);
    await follow('nav a.studies',studies);
    await scene(page,'touch');
    const keys=await page.locator('#studies [data-key]').evaluateAll(nodes=>[...new Set(nodes.map(n=>n.dataset.key))]);
    for(const key of original)assert.ok(keys.includes(key),'Missing original study '+key);
    const sections=await page.locator('main > section[id]').evaluateAll(nodes=>nodes.map(n=>n.id));
    for(const id of chapters)assert.ok(sections.includes(id),'Missing original chapter '+id);

    // Direct hash transitions exercise viewer.js. Each legacy URL then loads the editor
    // from scratch and must redirect to the same selection, including its query string.
    for(const base of [studies,editor]) {
      for(const id of [...sections,...keys]){
        const suffix=(base===editor?'?from=archive':'')+'#'+id;
        route=base+suffix;
        await page.goto(route,{waitUntil:'commit'});
        await page.waitForURL(studies+suffix,{waitUntil:'domcontentloaded'});
        if(keys.includes(id))await scene(page,id);
        else await chapter(page,id);
      }
    }
    await resume();
    await images(page,'#current img');
    await follow('footer a[href="patterns/index.html"]',dial);
    await images(page,'#image');
    await follow('footer a[href="../catalog/index.html"]',catalog);
    await images(page,'#image, #control');
    await follow('#use',studies+'#touch');
    await scene(page,'touch');
    await resume();
    await follow('footer a[href="catalog/index.html"]',catalog);
    await resume();
    await images(page,'#current img');
    route=editor+'#textures';
    const query=new URL(page.url()).search;
    await page.evaluate(()=>{location.hash='textures'});
    await page.waitForURL(studies+query+'#textures');
    await chapter(page,'textures');
    assert.deepEqual(errors,[]);
    console.log('Offline archive passed: '+keys.length+' scenes and '+sections.length+
      ' chapters on both routes, editor links, catalog and volume dial.');
  } catch(e) {
    throw new Error('Archive check failed on '+route,{cause:e});
  } finally {await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
