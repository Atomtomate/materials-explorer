'use strict';
// Cabinet and instrument keep their own documents. Test a real header round trip
// on file URLs and a temporary HTTP server, including opening the surface dialog.
const assert=require('node:assert/strict');
const path=require('node:path');
const {launch,file,settle,navigationLink}=require('../../../../../tools/browser.cjs');
const {listen}=require('../server.cjs');
const C=require('../design.js');
const I=require('../../library/scenes/engine.js');
const root=path.resolve(__dirname,'../..');
const base=file(path.join(root,'index.html'));
const link=(route,home)=>new URL(route,home).href;
const from=(page,engine)=>engine.fromHash(new URL(page.url()).hash);
const dialWidths=[1440,1420,1101,1100,1024,901,900,768,721,720,690,631,630,511,510,476,475,390,370,369,360,320];

async function studyLinks(page,home){
  // A trip to either separate study must leave the exact design open.
  const design=I.create({'gauge.reading':25,'gauge.label':'LEVEL'},['gauge.reading','materials.wear']);
  await page.goto(link('library/'+I.link(design),home));
  const original=page.url();
  for(const width of [1440,320]){
    await page.setViewportSize({width,height:780});
    for(const [label,route,selector] of [
      ['Light workshop','../index.html#moving','#mx-primary'],
      ['Texture maps','studies.html#textures','#textures .texture-links']
    ]){
      const anchor=page.locator('footer').getByRole('link',{name:label+' (opens in a new tab)',exact:true});
      assert.equal(await anchor.getAttribute('target'),'_blank');
      assert.match(await anchor.getAttribute('rel'),/\bnoopener\b/);
      assert.match(await anchor.getAttribute('title'),/new tab/i);
      const [tab]=await Promise.all([page.context().waitForEvent('page',{timeout:15000}),anchor.click()]);
      try{
        await tab.waitForURL(link(route,home));
        await tab.waitForSelector(selector);
        assert.ok(await tab.evaluate(()=>window.opener===null));
      }finally{await tab.close()}
      assert.equal(page.url(),original);
      assert.deepEqual(from(page,I),design);
    }
  }
  return design;
}

async function dialLink(page,home,design){
  await page.goto(link('patterns/index.html',home));
  const editor=page.locator('#mx-choices [data-mx-to=instrument]');
  await page.waitForFunction(()=>document.querySelector('#image')?.naturalWidth>0);
  for(const width of dialWidths){
    await page.setViewportSize({width,height:740});
    await settle(page);
    await navigationLink(page,'#mx-choices [data-mx-to=instrument]');
    const layout=await editor.evaluate(a=>{
      const rect=a.getBoundingClientRect();
      const visible=rect.left>=0&&rect.right<=innerWidth&&rect.top>=0&&rect.bottom<=innerHeight&&rect.height>=40;
      const hits=a.contains(document.elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2));
      const overflows=[...document.querySelectorAll('body,#mx-header,#mx-choices,#mx-context,nav')]
        .some(el=>el.clientWidth&&el.scrollWidth>el.clientWidth+1);
      return {visible,hits,overflows};
    });
    assert.deepEqual(layout,{visible:true,hits:true,overflows:false},'Volume dial header at '+width);
    await editor.press('Escape');
  }
  await navigationLink(page,'#mx-choices [data-mx-to=instrument]');
  await editor.press('Enter');
  await page.waitForURL(u=>u.pathname===new URL('library/index.html',home).pathname);
  await page.locator('#fields button').first().waitFor({state:'attached'});
  assert.deepEqual(from(page,I),design);
}

async function inspect(browser,home,offline){
  const context=await browser.newContext({offline,viewport:{width:1280,height:840},reducedMotion:'reduce'});
  const faults=[];
  context.on('weberror',e=>faults.push(e.error().message));
  context.on('response',r=>{if(r.status()>=400)faults.push([r.status(),r.url()])});
  context.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')faults.push([r.url(),r.failure()])});
  if(offline)context.on('request',r=>{if(/^https?:/.test(r.url()))faults.push(r.url())});
  const page=await context.newPage();
  page.setDefaultTimeout(15000);
  const switchTo=async name=>{
    const route=name==='instrument'?'library/index.html':'index.html';
    const target=await navigationLink(page,'a[data-editor="'+name+'"]');
    assert.ok(await target.isVisible());
    await target.click();
    await page.waitForURL(u=>u.pathname===new URL(route,home).pathname);
    await page.waitForFunction(()=>document.querySelector('#current img')?.naturalWidth>0);
    await settle(page);
    assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  };
  try{
    const instrument=I.create({'environment.id':'parlour'},['materials.leather','gauge.reading']);
    const cabinet=C.create({'scene.lighting':'lamp'},['scene.lighting']);
    await page.goto(link(C.link(cabinet),home));
    await switchTo('instrument');
    assert.deepEqual(from(page,I),I.create());
    await page.goto(link('library/'+I.link(instrument),home));
    await page.waitForFunction(()=>document.querySelector('#current img')?.naturalWidth>0);
    await switchTo('cabinet');
    assert.deepEqual(from(page,C),cabinet);
    await page.setViewportSize({width:320,height:680});
    await switchTo('instrument');
    assert.deepEqual(from(page,I),instrument);
    await switchTo('cabinet');
    assert.deepEqual(from(page,C),cabinet);
    // Opening the plain URL must always give a fresh start.
    await page.goto(link('library/index.html',home));
    assert.deepEqual(from(page,I),I.create());
    const lastInstrument=await studyLinks(page,home);
    await dialLink(page,home,lastInstrument);
    for(const route of ['studies.html#textures','../index.html#moving']){
      await page.goto(link(route,home));
      const selector=route.startsWith('studies')?'#textures .intro+.texture-links':'#mx-context .mx-extra';
      const nav=page.locator(selector);
      for(const size of [320,390,760,1024,1440]){
        await page.setViewportSize({width:size,height:780});
        await settle(page);
        if(!await nav.isVisible())await page.click('#mx-toggle');
        const overshoot=await nav.evaluate(e=>e.scrollWidth-e.clientWidth);
        assert.ok(overshoot<=1,route+' wraps at '+size);
      }
      await nav.locator('a[href$="index.html?panel=surfaces"]').click();
      await page.waitForSelector('#panel.surfaces[open]');
      assert.equal(await page.locator('#panel.surfaces [data-action=jump]').count(),19);
      await page.keyboard.press('Escape');
      assert.ok(await page.locator('[data-action=surfaces]').isVisible());
    }
    assert.deepEqual(faults,[]);
    console.log(new URL(home).protocol,'Editors retained separate locked designs. Both studies opened in separate tabs and reached all 19 surface fields. Volume dial link passed '+dialWidths.length+' widths.');
  }finally{await context.close()}
}

(async()=>{
  const browser=await launch();
  try{
    await inspect(browser,base,true);
    const server=await listen({port:0});
    try{
      await inspect(browser,'http://127.0.0.1:'+server.address().port+'/desk/materials/studio/index.html',false);
    }finally{server.closeAllConnections();server.close()}
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
