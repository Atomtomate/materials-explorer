'use strict';
// Exercise the standalone site using the routes a visitor follows offline.
const {launch,file,settle,navigationLink}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs/promises');
const {fileURLToPath}=require('node:url');
const root=path.resolve(__dirname,'../../../../..');
const qa=path.join(__dirname,'../.work/qa');
const url=name=>file(path.resolve(root,name));
const I=require('../../library/scenes/engine.js');
const C=require('../design.js');
const D=require('../../patterns/engine.js');
const gallery='examples/constellate/index.html';
const studio='desk/materials/studio/';
const examples=[
  {id:'cabinet',files:['cabinet-window','cabinet-lamp'],engine:C,editor:studio+'index.html',image:'#current img'},
  {id:'cuff',files:['cuff-brass','cuff-nickel'],engine:I,editor:studio+'library/index.html',image:'#current img'},
  {id:'dial',files:['dial-print','dial-physical'],engine:D,editor:studio+'patterns/index.html',image:'#image'}
];

async function image(page,selector){
  await page.waitForFunction(selector=>{
    const img=document.querySelector(selector);
    return img?.complete&&img.naturalWidth>0;
  },selector);
}

async function localLinks(page){
  for(const href of await page.locator('a[href]:visible').evaluateAll(links=>links.map(a=>a.href))){
    const target=new URL(href);
    if(target.protocol==='data:')continue;
    assert.equal(target.protocol,'file:',href);
    const destination=fileURLToPath(target);
    const relative=path.relative(root,destination);
    assert.ok(!path.isAbsolute(relative)&&relative.split(path.sep)[0]!=='..',href);
    await assert.doesNotReject(fs.access(destination),href);
    if(destination===fileURLToPath(page.url())&&target.hash){
      assert.equal(await page.evaluate(id=>!!document.getElementById(id),target.hash.slice(1)),true,href);
    }
  }
}

async function releasePages(page){
  for(const width of [1440,390]){
    await page.setViewportSize({width,height:900});
    await page.goto(url('index.html'));
    await image(page,'.feature img');
    await settle(page);
    await localLinks(page);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,'Home at '+width);
    await page.screenshot({path:path.join(qa,'standalone-home-'+width+'.png')});

    const examplesLink=page.locator('#mx-primary .mx-top[data-mx-to=examples]');
    if(await examplesLink.isVisible())await examplesLink.click();
    else {
      await page.click('#mx-open');
      await page.getByLabel('Search pages').fill('Constellate');
      await page.click('#mx-directory [data-mx-to=examples]');
    }
    await page.waitForURL(url(gallery));
    for(const {id} of examples)await image(page,'#'+id+' .frame img');
    await settle(page);
    await localLinks(page);
    assert.equal(await page.locator('#examples article').count(),examples.length);
    assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true,'Examples at '+width);
    await page.screenshot({path:path.join(qa,'constellate-examples-'+width+'.png')});
  }

  for(const {id,files,engine,editor,image:editorImage} of examples){
    const row=page.locator('#'+id);
    for(const [index,name] of files.entries()){
      const filename=name+'.json';
      const expected=JSON.parse(await fs.readFile(path.join(root,'examples/constellate',filename),'utf8'));
      const radios=row.getByRole('radio');
      assert.equal(await radios.count(),2);
      await row.locator('fieldset label').nth(index).click();
      assert.equal(await radios.nth(index).isChecked(),true,filename);
      await image(page,'#'+id+' .frame img');

      const [download]=await Promise.all([page.waitForEvent('download'),row.getByRole('link',{name:/^Save JSON/}).click()]);
      assert.equal(download.suggestedFilename(),filename);
      assert.deepEqual(JSON.parse(await fs.readFile(await download.path(),'utf8')),expected);
      await download.delete();

      await row.getByRole('button',{name:/^Enlarge/}).click();
      await image(page,'dialog[open] img');
      await page.getByRole('button',{name:'Close',exact:true}).click();
      await page.waitForSelector('dialog',{state:'hidden'});

      await row.getByRole('link',{name:/^Open in editor/}).click();
      await image(page,editorImage);
      const target=new URL(page.url());
      assert.equal(target.pathname,new URL(url(editor)).pathname,filename);
      assert.deepEqual(engine.fromHash(target.hash),expected,filename);
      await page.goBack();
      await page.waitForURL(url(gallery));
      assert.equal(await radios.nth(index).isChecked(),true,filename);
    }
  }
}

async function run(){
  const browser=await launch();
  try{
    await fs.mkdir(qa,{recursive:true});
    const c=await browser.newContext({offline:true,viewport:{width:1366,height:768},reducedMotion:'reduce'});
    const faults=[];
    c.on('weberror',e=>faults.push(e.error().message));
    c.on('request',r=>{if(/^https?:/.test(r.url()))faults.push(r.url())});
    c.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')faults.push([r.url(),r.failure()])});
    const p=await c.newPage();
    p.setDefaultTimeout(15000);
    await p.goto(url('index.html'));
    const start=p.locator('a[href="desk/materials/index.html"]');
    assert.equal(await start.getAttribute('href'),'desk/materials/index.html');
    await start.click();
    const w=p;
    await w.waitForSelector('#mx-primary');
    const widths=[1366,1024,768,670,580,480,431,420,390,360,320];
    for(const width of widths){
      const size={width,height:width>600?768:740};
      await w.setViewportSize(size);
      if(width!==1366)await w.reload();
      await settle(w);
      assert.equal(await w.evaluate(()=>scrollY),0);
      const elements=w.locator('#mx-primary .mx-top:visible');
      assert.equal(await elements.count(),width<=475?4:6);
      assert.ok(await w.locator('#mx-primary a[href="studio/library/browse.html"]').isVisible());
      assert.ok(await w.locator('#mx-picker button').isVisible());
      for(const a of await elements.all()){
        const rect=await a.boundingBox();
        assert.ok(rect&&rect.y>=0&&rect.y+rect.height<=size.height&&rect.x>=0&&rect.x+rect.width<=width+1,'entry off screen at '+width);
      }
      if([1366,390].includes(width))await w.screenshot({path:path.join(qa,'workshop-'+width+'.png')});
    }
    await (await navigationLink(w,'#mx-choices [data-mx-to=instrument]')).click();
    await w.waitForSelector('#current img');
    for(const width of widths){
      await w.setViewportSize({width,height:width>600?768:740});
      await settle(w);
      const [ok,clipped]=await w.evaluate(()=>{
        const link=document.querySelector('[data-mechanism]'),rect=link.getBoundingClientRect();
        const over=[...document.querySelectorAll('.under,.under .tools,.under button,.under a')].filter(el=>el.scrollWidth>el.clientWidth+1);
        return [rect.width>30&&rect.right<=innerWidth&&rect.left>=0,over.map(el=>el.textContent.trim())];
      });
      assert.ok(ok,'missing 3D shortcut at '+width);
      assert.deepEqual(clipped,[],'clipped controls at '+width+' '+clipped);
      if([1366,390,320].includes(width))await w.screenshot({path:path.join(qa,'instrument-entry-'+width+'.png')});
    }
    await w.locator('[data-mechanism]').click();
    await w.waitForSelector('#canvas[data-ready=true]');
    assert.deepEqual(I.fromHash(new URL(w.url()).hash),I.create());
    await releasePages(p);
    assert.deepEqual(faults,[]);
    console.log('Passed offline home and examples at desktop and mobile widths, all six downloads and editor links, and workshop and instrument layouts at '+widths.length+' widths through to the 3D mechanism.');
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
