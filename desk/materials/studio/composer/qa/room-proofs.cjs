'use strict';
// From Studio run node composer/qa/room-proofs.cjs with the installed study images.
const assert=require('node:assert/strict');
const path=require('node:path');
const sharp=require('sharp');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const {studies}=require('../../scenes/inventory/reviews.json');
const home=file(path.resolve(__dirname,'../../scenes/inventory/index.html'));
const qa=path.resolve(__dirname,'../../.work/observatory-register');

async function capture(p,name){
  await settle(p);
  const {bad,x,top,bottom,rgb}=await p.locator('#proof-dialog').evaluate(dialog=>{
    const box=dialog.getBoundingClientRect();
    const bad=[dialog,...dialog.querySelectorAll('strong,button,#proof-stage')].filter(el=>{
      const {top,left,right,bottom,width,height}=el.getBoundingClientRect();
      const hit=document.elementFromPoint(left+width/2,top+height/2);
      return top<0||left<0||bottom>innerHeight||right>innerWidth||!el.contains(hit)||
        (el.tagName==='BUTTON'&&(height<40||el.disabled||el.scrollWidth>el.clientWidth));
    }).map(el=>el.id||el.textContent);
    return {bad,x:Math.round(box.x)+5,top:Math.round(box.top)+5,bottom:Math.round(box.bottom)-5,
      rgb:getComputedStyle(dialog).backgroundColor.match(/\d+/g).map(Number)};
  });
  assert.deepEqual(bad,[],name+' controls outside viewport or obstructed');
  // Check that the capture contains both edges of the panel at the measured
  // position, including after the browser scrolls the deep link into view.
  const bytes=await p.screenshot({path:path.join(qa,name+'.png')});
  const {data,info}=await sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject:true});
  for(const y of [top,bottom]){
    const i=3*(y*info.width+x);
    assert.deepEqual([...data.subarray(i,i+3)],rgb,name+' panel at '+y);
  }
}

async function check(p,width,id,method='roughness'){
  const pair=studies.find(s=>s.id===id).comparisons.find(c=>c.id===method);
  const sides=[pair.left,pair.right],urls=sides.map(s=>new URL(s.src,home).href);
  await p.goto(home+'#item='+id+'&method='+method);
  const opener=p.locator('#proof-open'),dialog=p.locator('#proof-dialog'),stage=p.locator('#proof-stage');
  await opener.waitFor();
  const original=p.url();
  assert.equal(await stage.locator('img').count(),0);
  assert.deepEqual(await p.locator('#method-proof a').evaluateAll(as=>as.map(a=>a.href)),urls);
  if(width<900&&method==='silver')await opener.tap();
  else{await opener.focus();await p.keyboard.press('Enter');}
  await dialog.waitFor();
  await stage.locator('img').evaluateAll(images=>Promise.all(images.map(im=>im.decode())));
  assert.equal(await dialog.evaluate(el=>el.scrollWidth===el.clientWidth&&el.scrollHeight===el.clientHeight),true);
  assert.deepEqual(await p.locator('#proof-sides button').allTextContents(),['A · '+pair.left.label,'B · '+pair.right.label]);
  const active=stage.locator('img:visible');
  const pos=()=>stage.evaluate(el=>[el.scrollLeft,el.scrollTop]);
  const photo=mode=>capture(p,'proof-'+id+(method==='roughness'?'':'-'+method)+'-'+width+'-'+mode);
  assert.equal(await active.evaluate(img=>img.src),urls[0]);
  assert.equal(await p.getAttribute('#proof-fit','aria-pressed'),'true');
  assert(await stage.evaluate(el=>el.scrollWidth===el.clientWidth&&el.scrollHeight===el.clientHeight));
  await photo('fit');
  await p.click('#proof-size');
  assert.equal(await p.getAttribute('#proof-size','aria-pressed'),'true');
  assert(await active.evaluate(img=>img.width===img.naturalWidth&&img.height===img.naturalHeight));
  await stage.evaluate(el=>el.scrollTo((el.scrollWidth-el.clientWidth)*.37,(el.scrollHeight-el.clientHeight)*.61));
  const offset=await pos();
  if(width<900||id==='reading-lamp')assert(offset[0]>0);
  if(id==='reading-lamp')assert(offset[1]>0);
  const b=p.locator('#proof-sides button').last();
  if(width<900)await b.tap();else await b.click();
  assert.equal(await active.evaluate(img=>img.src),urls[1]);
  assert.equal(await b.getAttribute('aria-pressed'),'true');
  assert.deepEqual(await pos(),offset);
  await photo('native');
  await b.press('ArrowLeft');
  assert.equal(await active.evaluate(img=>img.src),urls[0]);
  assert.deepEqual(await pos(),offset);
  await p.click('#proof-fit');
  assert.deepEqual(await pos(),[0,0]);
  await p.click('#proof-size');
  assert.deepEqual(await pos(),offset);
  if(id==='reading-lamp')await p.keyboard.press('Escape');else await p.click('#proof-close');
  await dialog.waitFor({state:'hidden'});
  await p.waitForFunction(()=>document.activeElement.id==='proof-open');
  assert.equal(p.url(),original);
}

(async()=>{
  const browser=await launch();
  try{
    for(const [width,height] of [[320,680],[390,844],[1440,900]]){
      const p=await browser.newPage({offline:true,viewport:{width,height},hasTouch:width<900});
      const errors=[];
      p.on('pageerror',e=>errors.push(e.message));
      p.on('request',r=>{if(!r.url().startsWith('file:'))errors.push(r.url());});
      p.setDefaultTimeout(7500);
      for(const id of ['reading-lamp','star-glass']){
        await check(p,width,id);
        await check(p,width,id,'silver');
      }
      await check(p,width,'reading-lamp','tint');
      await check(p,width,'atlas','corners');
      assert.deepEqual(errors,[]);
      console.log(width,'px · fit, 1:1, A/B, scroll, link and focus passed');
      await p.close();
    }
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
