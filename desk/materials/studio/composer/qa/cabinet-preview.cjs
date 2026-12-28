'use strict';
// node composer/qa/cabinet-preview.cjs
// Playwright supplies every response, including the Studio API. No listener or renderer.
const {before,after,test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {launch}=require('../../../../../tools/browser.cjs');
const C=require('../design.js');
const S=require('../runtime.js');
const root=path.resolve(__dirname,'../../../../..');
const origin='http://127.0.0.1',base='/desk/materials/studio/';
const image=fs.readFileSync(path.resolve(__dirname,'../..',S.preview(C.create())));
const artifact='/artifact/'+'a'.repeat(64)+'.webp';
process.env.NOCTURNE_CACHE=path.resolve(__dirname,'../.work/preview-ui-'+process.pid);
let browser;
before(async()=>{browser=await launch()});
after(async()=>{
  await browser?.close();
  assert.equal(fs.existsSync(process.env.NOCTURNE_CACHE),false);
});

for(const mode of ['preview','preview on return','final'])test('Cabinet retries a missing '+mode+' at its original quality and URL',async t=>{
  const final=mode==='final',quality=final?'final':'preview',spec=C.create(final?{}:{'scene.yawDeg':13});
  const {width}=S.settings({quality});
  const ctx=await browser.newContext({offline:true,serviceWorkers:'block',viewport:{width:1440,height:960}});
  const faults=[],calls=[];
  t.after(async()=>{await ctx.close();assert.deepEqual(faults,[])});
  ctx.on('weberror',e=>faults.push(e.error().message));
  let submissions=0,transient=!final,damaged=mode!=='preview on return';
  await ctx.route('**/*',route=>{
    const request=route.request(),url=new URL(request.url());
    if(url.origin!==origin){faults.push(url.href);return route.abort()}
    if(url.pathname==='/api/studio/health')return route.fulfill({json:{renderer:{stage:'ready',ready:true}}});
    if(url.pathname==='/api/studio'){
      const {method,params}=request.postDataJSON();
      calls.push([method,params.options]);
      submissions++;
      return route.fulfill({json:{result:{status:'complete',url:artifact}}});
    }
    if(url.pathname===artifact){
      const head=request.method()==='HEAD';
      const status=head&&transient?503:damaged&&submissions===1?404:200;
      if(head)calls.push(['HEAD',status]);
      return route.fulfill({status,headers:{'Cache-Control':'no-store'},
        ...(status===200?{body:image,contentType:'image/webp'}:{})});
    }
    const file=path.resolve(root,'.'+decodeURIComponent(url.pathname));
    if(!file.startsWith(root+path.sep)||!fs.statSync(file,{throwIfNoEntry:false})?.isFile())
      return route.fulfill({status:404});
    return route.fulfill({path:file});
  });
  const p=await ctx.newPage();
  p.setDefaultTimeout(20000);
  const missing=p.waitForResponse(r=>r.url()===origin+artifact&&r.status()===404);
  await p.goto(origin+base+C.link(spec));
  if(final)await p.getByRole('button',{name:'Render final',exact:true}).click();
  if(!damaged){
    await p.waitForFunction(()=>document.querySelector('#current img')?.naturalWidth>0);
    await p.evaluate(()=>{location.hash=''});
    await p.waitForFunction(()=>document.querySelector('#status').textContent.startsWith('Included preview')&&
      document.querySelector('#current img')?.naturalWidth>0);
    // Drop Chromium's decoded image in this private test profile, leaving Studio's
    // session map intact for the return to the original design.
    const cdp=await ctx.newCDPSession(p);
    await cdp.send('Network.clearBrowserCache');
    await cdp.detach();
    damaged=true;
    await p.evaluate(hash=>{location.hash=hash},C.link(spec).split('#')[1]);
  }
  await missing;
  // Wait beyond the editor's automatic preview delay. Only a user retry may run.
  await p.waitForTimeout(650);
  const render=['render',{quality,width}];
  assert.deepEqual(calls,[render]);
  assert.equal(await p.locator('#current img').count(),0,await p.textContent('#status'));
  assert.equal(await p.locator('#targets svg').count(),0);
  assert.match(await p.textContent('#status'),/needed|unavailable/i);
  const retry=p.locator('#current [data-action=render]');
  assert.equal(await retry.textContent(),'Render '+quality);
  if(transient){
    await retry.click();
    await p.locator('#toast').filter({hasText:'Could not verify'}).waitFor();
    assert.deepEqual(calls,[render,['HEAD',503]]);
    transient=false;
  }
  await retry.click();
  await p.waitForFunction(()=>document.querySelector('#current img')?.naturalWidth>0);
  await p.locator('#render').waitFor();
  assert.deepEqual(calls,final?[render,['HEAD',404],render]:[render,['HEAD',503],['HEAD',404],render]);
  assert.equal(await p.getAttribute('#current img','src'),artifact);
  assert.equal(await p.textContent('#status'),(final?'Final render':'Rendered preview')+' · '+width+' px');
  assert.equal(await p.textContent('#render'),final?'Export final':'Render final');
  assert.equal(await p.locator('#export-form').count(),0);
  if(!final){
    const old=await p.locator('#current img').elementHandle();
    await p.evaluate(()=>{location.hash=''});
    await p.locator('#status').filter({hasText:'Included preview'}).waitFor();
    await old.evaluate(el=>el.dispatchEvent(new Event('error')));
    await p.click('[data-action=undo]');
    await p.waitForFunction(()=>document.querySelector('#current img')?.naturalWidth>0);
    assert.equal(await p.getAttribute('#current img','src'),artifact);
    assert.equal(submissions,2);
  }
});
