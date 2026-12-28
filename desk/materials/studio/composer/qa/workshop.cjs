'use strict';
const assert=require('node:assert/strict');
const path=require('node:path');
const {file,launch,navigationLink,settle}=require('../../../../../tools/browser.cjs');
const {listen}=require('../server.cjs');
const {sections,previews}=require('../../../../navigation.js');
const plates=sections.objects[1].filter(([, ,route])=>previews.includes(route));

async function exercise(browser,start,width){
  const p=await browser.newPage({offline:start.startsWith('file:'),viewport:{width,height:844},hasTouch:width<600});
  const errors=[];
  p.on('pageerror',err=>errors.push(err.stack));
  p.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url())});
  p.on('response',r=>{if(r.status()>=400)errors.push([r.status(),r.url()])});
  const params=()=>new URLSearchParams(new URL(p.url()).hash.slice(1));
  const local=async id=>(await navigationLink(p,'#mx-sections [data-mx-to="'+id+'"]')).click();
  try{
    await p.goto(start);
    await p.waitForSelector('#mx-context');
    await p.selectOption('#method-a','engraved');
    await p.click('#view button[value=b]');
    await p.selectOption('#method-b','plate');
    await p.check('#clean');
    await p.locator('#wear').fill('37');
    await p.click('#angle button[value="1"]');
    await p.click('#zoom button[value=lens]');
    await settle(p);
    const saved=new URL(p.url()).hash;
    assert.equal(params().get('wear'),'37');
    assert.equal(params().get('pin'),'1');
    assert.equal(new URLSearchParams(await p.locator('#a .open-plate').evaluate(a=>a.hash.slice(1))).get('wear'),'0');
    assert.equal(p.frames().length,3);
    for(const f of p.frames().slice(1))assert.equal(await f.locator('#mx-header,#mx-preview').count(),0);
    await p.click('#b .open-plate');
    for(const [id,title] of plates){
      if(id!=='plate')await local(id);
      await p.waitForSelector('html[data-mx-page="'+id+'"] #mx-medium');
      await settle(p);
      assert.equal(await p.locator('#mx-sections [aria-current]').textContent(),title);
      const medium=p.locator('#mx-medium > :is(#machine,canvas)');
      const box=await medium.boundingBox();
      assert(Math.abs(box.width-box.height*1.5)<1 && box.x>=0 && box.x+box.width<=width+1,id);
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),id);
      if(id==='plate'){
        assert.equal(await p.inputValue('#mx-wear'),'37');
        assert.equal(Number(params().get('x')),.86);
        assert.equal(Number(await p.locator('#salt').evaluate(e=>e.style.opacity)),.37);
        await medium.press('ArrowLeft');
        assert.equal(Number(params().get('x')),.76);
        await p.locator('#mx-wear').fill('52');
        await p.waitForFunction(()=>Number(document.querySelector('#salt').style.opacity)===.52);
      }else assert.equal(await p.inputValue('#mx-wear'),'52');
      await p.mouse.move(box.x+box.width*.3,box.y+box.height*.2);
      await p.mouse.down();
      await p.mouse.move(box.x+box.width*.65,box.y+box.height*.55,{steps:4});
      await p.mouse.up();
      await settle(p);
      assert(Math.abs(Number(params().get('x'))-.65)<.01,id);
      assert(Math.abs(Number(params().get('y'))-.55)<.01,id);
    }
    await local('workshop');
    await p.waitForSelector('#viewers[data-mode=b]');
    assert.equal(new URL(p.url()).hash,saved);
    assert.equal(await p.inputValue('#method-a'),'engraved');
    assert.equal(await p.inputValue('#method-b'),'plate');
    assert.equal(await p.inputValue('#wear'),'37');
    assert(await p.isChecked('#clean'));
    for(const selector of ['#zoom [value=lens]','#angle [value="1"]'])
      assert.equal(await p.getAttribute(selector,'aria-pressed'),'true');
    await p.click('#reset');
    assert.equal(new URL(p.url()).hash,'');
    assert.equal(await p.inputValue('#method-b'),'relief');
    assert.deepEqual(errors,[]);
    console.log(width+' px · four full previews, two embedded views, keyboard, light, wear and exact comparison return passed.');
  }finally{await p.close()}
}
(async()=>{
  const browser=await launch();
  try{
    await exercise(browser,file(path.join(__dirname,'../../../index.html')),320);
    const server=await listen({port:0});
    try{await exercise(browser,'http://127.0.0.1:'+server.address().port+'/desk/materials/index.html',1440)}
    finally{server.closeAllConnections();server.close()}
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
