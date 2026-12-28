'use strict';
// node composer/qa/release-browser.cjs
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch}=require('../../../../../tools/browser.cjs');

test('Check again reruns the source probe after texture preparation',async t=>{
  const parent=path.resolve(__dirname,'../.work'),cwd=process.cwd();
  fs.mkdirSync(parent,{recursive:true});
  const temp=fs.mkdtempSync(path.join(parent,'recheck-'));
  process.env.NOCTURNE_CACHE=path.join(temp,'cache');
  process.env.NOCTURNE_PYTHON=path.join(temp,'no-python');
  process.chdir(temp);
  const store=require('../store.cjs');
  const {listen,setup}=require('../server.cjs');
  const {maps}=require('../prepare.cjs');
  // The missing executable is intentional. Reaching it proves the second
  // check observed the newly available maps without starting a renderer.
  t.mock.method(store,'runtime',()=>({cwd:temp,python:process.env.NOCTURNE_PYTHON}));
  let browser,server;
  try{
    server=await listen({port:0});
    const origin='http://127.0.0.1:'+server.address().port;
    browser=await launch();
    const page=await browser.newPage();
    page.setDefaultTimeout(12000);
    await page.route('**/*',route=>new URL(route.request().url()).origin===origin?route.continue():route.abort());
    await page.goto(origin+'/index.html');
    await page.locator('#renderer button').click();
    const status=page.locator('#renderer-setup p');
    await status.filter({hasText:'Missing textures'}).waitFor();
    assert.equal(setup.status().managed,false);
    for(const name of maps){
      const file=path.join(temp,name);
      fs.mkdirSync(path.dirname(file),{recursive:true});
      fs.writeFileSync(file,'fixture');
    }
    const posted=page.waitForRequest(origin+'/api/studio/renderer');
    await page.getByRole('button',{name:'Check again'}).click();
    assert.deepEqual((await posted).postDataJSON(),{action:'check'});
    await status.filter({hasText:'Python or Blender could not start'}).waitFor();
  }finally{
    await browser?.close();
    setup.stop();
    await setup.wait();
    if(server)await new Promise(resolve=>server.close(resolve));
    process.chdir(cwd);
    assert.equal(path.dirname(fs.realpathSync(temp)),fs.realpathSync(parent));
    fs.rmSync(temp,{recursive:true,force:true,maxRetries:3});
  }
});
