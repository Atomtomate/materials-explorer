// Check the browser controls against a local, unpublished release archive.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {launch}=require('../browser.cjs');
const build=path.resolve(__dirname,'../../.work/release');
const composer=path.join(build,'app/desk/materials/studio/composer');
const load=require('node:module').createRequire(path.join(composer,'package.json'));
const {pack}=load('./release.json');
process.env.MATERIALS_DATA=fs.mkdtempSync(path.join(build,'Browser test '));
process.env.MATERIALS_RENDERER_ARCHIVE=path.join(build,'dist',path.basename(pack.url));
async function run(){
  const browser=await launch();
  const {server,url}=await load('./open.cjs').openStudio({port:0,launch:false,editor:'home'});
  try{
    const page=await browser.newPage({viewport:{width:1280,height:840}});
    const faults=[];
    page.on('pageerror',e=>faults.push(e.message));
    page.on('response',res=>{if(res.status()>=400)faults.push(res.status()+' '+res.url())});
    await page.goto(url);
    const dialog=page.locator('#renderer-setup');
    const button=text=>dialog.getByRole('button',{name:text,exact:true});
    await page.getByRole('button',{name:'Enable local rendering'}).click();
    await button('Enable local rendering').click();
    await button('Cancel setup').click();
    await button('Enable local rendering').click();
    await button('Repair renderer').waitFor({timeout:360000});
    assert.equal(await dialog.locator('p').textContent(),'Local renderer ready');
    await button('Close').click();
    for(const editor of ['/desk/materials/studio/index.html','/desk/materials/studio/library/index.html','/desk/materials/studio/library/index.html?host=station']){
      await page.goto(new URL(editor,url).href);
      await page.waitForFunction(()=>window.Rendering?.ready===true);
      await page.locator('#current img').first().waitFor({state:'attached'});
      await page.locator('[data-action="service"]').first().click();
      await button('Repair renderer').waitFor();
      await button('Close').click();
    }
    await page.goto(url);
    await page.getByRole('button',{name:'Local renderer ready'}).click();
    page.on('dialog',d=>d.accept());
    await button('Remove renderer').click();
    await button('Enable local rendering').waitFor({timeout:90000});
    assert.equal(await dialog.locator('p').textContent(),'Renderer removed');
    assert.deepEqual(faults,[]);
    await button('Quit app').click();
    await page.getByText('The app has closed.',{exact:false}).waitFor();
    console.log('Passed setup, cancellation, retry, all three editors, removal and quit.');
  }finally{
    server.closeAllConnections();server.close();await browser.close();
  }
}
run().catch(e=>{console.error(e);process.exitCode=1});
