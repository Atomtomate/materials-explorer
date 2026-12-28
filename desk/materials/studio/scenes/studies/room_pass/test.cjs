'use strict';
const A=require('node:assert/strict');
const path=require('node:path');
const {launch,file,settle}=require('../../../../../../tools/browser.cjs');
async function main(){
  const browser=await launch();
  try{
    for(const width of [320,390,768,1440]){
      const p=await browser.newPage({offline:true,viewport:{width,height:844},hasTouch:width<700});
      const errors=[];p.on('pageerror',e=>errors.push(String(e)));
      await p.goto(file(path.join(__dirname,'index.html')));await settle(p);
      const n=()=>p.locator('#rows tr').count();
      A.equal(await n(),150);
      A.equal(await p.locator('#rows tr a[href*="#item="]').count(),150);
      for(const v of ['night','press','dawn']){
        await p.locator('[data-view='+v+']').click();
        A.equal(await p.locator('[data-view='+v+']').getAttribute('aria-pressed'),'true');
        await p.locator('figure img').evaluateAll(imgs=>Promise.all(imgs.map(im=>im.decode())));
        A.equal(await p.locator('#after').evaluate(el=>el.naturalWidth),v==='press'?1296:1664);
        A((await p.locator('#before').getAttribute('src')).endsWith(v+'-base.webp'));
        A((await p.locator('#open').getAttribute('href')).endsWith(v+'-pass.webp'));
        await p.click('#right');A.equal(await p.inputValue('#cut'),'0');
        await p.click('#left');A.equal(await p.inputValue('#cut'),'100');
        await p.locator('#cut').press('ArrowLeft');A.equal(await p.inputValue('#cut'),'99');
        A(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'layout '+width);
      }
      await p.locator('#cut').press('Home');await p.locator('#cut').press('PageUp');
      await p.selectOption('#status',{label:'Control'});A.equal(await n(),20);
      await p.selectOption('#status',{label:'Reworked'});A.equal(await n(),130);
      await p.selectOption('#group',{label:'Cobalt press'});A.equal(await n(),32);
      await p.fill('#search','drive-teeth');A.equal(await n(),1);
      await p.selectOption('#group','');await p.fill('#search','');await p.selectOption('#status',{label:'Below target'});
      A(await n()>0);A.equal(await p.locator('#rows .short').count(),await n());
      await p.selectOption('#status','');A.equal(await n(),150);
      A.deepEqual(errors,[]);
      console.log(width,'px, 3 registered pairs, filters and layout passed');
      await p.close();
    }
  }finally{await browser.close()}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
