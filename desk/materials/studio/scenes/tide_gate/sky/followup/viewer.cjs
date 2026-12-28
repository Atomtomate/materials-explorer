'use strict';
// A local, headless test of the comparison page. No web server or remote requests.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL,fileURLToPath}=require('node:url');
const {chromium}=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('playwright');
const {fixtures}=require('./lock.cjs');
const {pairs}=require('./sets.cjs');
const [dest,flag]=process.argv.slice(2);
const preview=flag==='--preview';
if(!dest || flag&&!preview)throw Error('Usage: node viewer.cjs SCRATCH [--preview]');

async function main(){
  const url=pathToFileURL(path.resolve(__dirname,'compare.html')).href;
  const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu']});
  try{
    const page=await browser.newPage({viewport:{width:1180,height:840}});
    const errors=[];
    page.on('pageerror',err=>errors.push(err.message));
    await page.route(/^https?:/,route=>route.abort());
    if(preview)await page.route('**/plates/*.webp',route=>{
      const tag=path.basename(fileURLToPath(route.request().url()),'.webp');
      return route.fulfill({path:path.join(dest,'frames',tag+'.png'),contentType:'image/png'});
    });
    const claims=preview?pairs.filter(p=>[p.from,p.to].every(t=>fs.existsSync(path.join(dest,'frames',t+'.png')))):pairs;
    assert(claims.length);
    const key=p=>p.from+'|'+p.to;
    const valid=async item=>{
      const panel=item.from.split('-')[0];
      const [spp,[l,t,r,b]]=fixtures[panel];
      const status=await page.evaluate(async()=>{
        const el=id=>document.getElementById(id);
        await Promise.all(['left','right'].map(id=>el(id).decode()));
        return {value:el('test').value,error:!el('missing').hidden,
          images:['left','right'].map(id=>[el(id).naturalWidth,el(id).naturalHeight]),
          scope:el('scope').textContent,overflow:document.documentElement.scrollWidth>window.innerWidth,
          cut:el('range').value,marks:el('marks').children.length};
      });
      assert.equal(status.value,key(item));
      assert(!status.error && !status.overflow && status.marks);
      assert(status.scope.includes(spp+' samples'));
      assert.deepEqual(status.images,[[r-l,b-t],[r-l,b-t]]);
      assert.equal(status.cut,'50');
    };
    await page.goto(url+'#'+key(claims[0]));
    await valid(claims[0]);
    assert.equal(await page.locator('#test option').count(),pairs.length);
    for(const entry of claims){
      await page.selectOption('#test',key(entry));
      await valid(entry);
      assert(page.url().endsWith(key(entry))||decodeURIComponent(page.url()).endsWith(key(entry)));
    }
    const night=claims.find(p=>p.from==='watch-spire-night-5-1827'&&p.to==='watch-ledge-night-5-1827');
    if(night){
      await page.selectOption('#test',key(night));
      await page.reload();
      await valid(night);
      await page.check('#show');
      assert(await page.isVisible('#marks')&&await page.isVisible('#guide'));
      await page.click('#before');
      assert.equal(await page.inputValue('#range'),'100');
      await page.click('#after');
      assert.equal(await page.inputValue('#range'),'0');
      await page.click('#split');
      assert.equal(await page.inputValue('#range'),'50');
      await page.locator('#range').press('ArrowRight');
      assert.equal(await page.inputValue('#range'),'51');
      const box=await page.locator('#stage').boundingBox();
      await page.mouse.click(box.x+.25*box.width,box.y+.5*box.height);
      assert(Math.abs(Number(await page.inputValue('#range'))-25)<=1);
      await page.screenshot({path:path.join(dest,'viewer-night.png'),fullPage:true});
      await page.setViewportSize({width:380,height:760});
      for(const entry of [claims[0],night]){
        await page.selectOption('#test',key(entry));
        await valid(entry);
      }
      await page.screenshot({path:path.join(dest,'viewer-mobile.png'),fullPage:true});
      await page.uncheck('#show');
      assert(!await page.isVisible('#marks'));
    }
    assert.deepEqual(errors,[]);
    console.log('PASS',claims.length,'pairs, slider, guides, mobile layout and deep links',preview?'with scratch PNGs':'with archived prints');
  }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
