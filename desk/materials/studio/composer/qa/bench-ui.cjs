'use strict';
// Browser acceptance for the study and its link back to the editable source.
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs/promises');
const {fileURLToPath}=require('node:url');
const I=require('../../library/scenes/engine.js');
const root=path.resolve(__dirname,'../../../../..');
const qa=path.join(__dirname,'../.work/qa');
const draft=process.argv.includes('--draft');
const dir=path.join(root,draft?'.qa':'output','nocturne/bench-study');
const source=require('../../library/scenes/examples/cuff.json');
const study=file(path.join(dir,'index.html'));
const imageReady=async(p,sel)=>p.waitForFunction(sel=>{
  const list=[...document.querySelectorAll(sel)];
  return list.length&&list.every(i=>i.complete&&i.naturalWidth>0);
},sel);
async function links(p){
  for(const href of await p.locator('a[href]:not([download])').evaluateAll(links=>links.map(a=>a.href))){
    const target=new URL(href);
    assert.equal(target.protocol,'file:',href);
    const destination=fileURLToPath(target);
    const relative=path.relative(root,destination);
    assert.ok(!path.isAbsolute(relative)&&relative.split(path.sep)[0]!=='..',href);
    await fs.access(destination);
    if(destination===fileURLToPath(p.url())&&target.hash)
      assert(await p.evaluate(id=>!!document.getElementById(id),target.hash.slice(1)),href);
  }
}
async function fit(p,context){
  const [width,available]=await p.evaluate(()=>[document.documentElement.scrollWidth,innerWidth]);
  assert(width<=available+1,context+' overflows '+available+' at '+width);
}
async function run(){
  await fs.mkdir(qa,{recursive:true});
  const browser=await launch();
  try{
    const c=await browser.newContext({offline:true,viewport:{width:1440,height:940}});
    const errors=[];
    c.on('weberror',e=>errors.push(String(e.error())));
    c.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')errors.push(req.url());});
    const p=await c.newPage();
    p.setDefaultTimeout(12000);
    if(draft) await p.goto(study);
    else{
      await p.goto(file(path.join(root,'index.html')));
      await p.getByRole('link',{name:'Cuff study',exact:true}).click();
      await p.waitForURL(study);
    }
    await imageReady(p,'#pair img');
    await settle(p);
    for(const mode of ['light','camera','shadow']){
      await p.locator('[data-mode="'+mode+'"]').click();
      for(const choice of [0,1]){
        await p.locator('[data-choice="'+choice+'"]').click();
        const key=choice?'right':'left', view=choice?'low':'high';
        const ids=mode==='light'?[view+'-left',view+'-right']:mode==='camera'?
          ['high-'+key,'low-'+key]:['high-'+key,'high-'+key+'-bare'];
        await imageReady(p,'#pair img,#samples img');
        assert.deepEqual(await p.locator('#pair img').evaluateAll(imgs=>imgs.map(i=>i.getAttribute('src'))),ids.map(id=>id+'.png'));
        assert.deepEqual(await p.locator('#records a').evaluateAll(links=>links.map(i=>i.download)),ids.map(id=>id+'.json'));
        assert.equal(await p.locator('.probe').count(),mode==='shadow'?6:0);
        await p.locator('#detail').click();
        assert.equal(await p.locator('.probe').count(),0);
        assert.equal(await p.locator('#pair img').first().evaluate(i=>i.clientWidth>i.parentElement.clientWidth),mode!=='shadow');
        await p.locator('#detail').click();
        await links(p);
        for(const [i,id] of ids.entries()){
          await p.locator('[data-replay="'+i+'"]').click();
          const cmd=await p.locator('#command').textContent();
          const report=path.resolve(__dirname,'../..',cmd.split(' ').pop());
          assert.equal(report,path.join(dir,id+'.json'));
          const href=await p.locator('#records a').nth(i).getAttribute('href');
          assert.match(href,/^data:application\/json;charset=utf-8,/);
          const text=decodeURIComponent(href.slice(href.indexOf(',')+1));
          assert.equal(text,await fs.readFile(report,'utf8'));
          assert.deepEqual(JSON.parse(text).document,source);
        }
      }
    }
    await p.locator('.frame').first().click();
    await imageReady(p,'#large');
    await p.keyboard.press('ArrowRight');
    assert.equal(await p.locator('#large').getAttribute('src'),'high-right-bare.png');
    await p.keyboard.press('ArrowLeft');
    assert.equal(await p.locator('#large').getAttribute('src'),'high-right.png');
    await p.keyboard.press('Escape');
    await p.locator('#viewer').waitFor({state:'hidden'});
    await p.locator('#numbers').click();
    assert.equal(await p.locator('#readings details').evaluate(el=>el.open),true);
    assert.equal(await p.locator('#loss tbody tr').count(),3);
    assert.equal(await p.locator('#reflection tbody tr').count(),2);
    for(const width of [1440,820,390,320]){
      await p.setViewportSize({width,height:width>500?940:844});
      await fit(p,'Open measurement tables');
      await p.goto(study+'?compare=light&view=high');
      await imageReady(p,'#pair img,#samples img');
      await settle(p);
      await fit(p,'Overview');
      await p.screenshot({path:path.join(qa,'bench-'+width+'.png')});
      for(const size of [560,360,240]){
        await p.locator('[data-width="'+size+'"]').click();
        await imageReady(p,'#samples img');
        assert.deepEqual(await p.locator('#samples img').evaluateAll(items=>items.map(i=>[i.naturalWidth,i.clientWidth])),[[size,size],[size,size]]);
        await fit(p,'Size '+size);
      }
      await p.locator('[data-mode="shadow"]').click();
      await p.locator('#numbers').click();
      await fit(p,'Patches and measurements');
      if(width===1440) {
        await p.locator('#compare').screenshot({path:path.join(qa,'bench-patches.png')});
        await p.locator('#replay').screenshot({path:path.join(qa,'bench-replay.png')});
      }
      await p.locator('[data-mode="camera"]').click();
      await p.locator('[data-choice="0"]').click();
      await p.locator('#size-copy a').click();
      await imageReady(p,'#sensitivity img');
      await fit(p,'Glare comparison');
      assert.deepEqual(await p.locator('#sensitivity img').evaluateAll(items=>items.map(i=>i.clientWidth)),[240,240,240]);
      if(width===1440||width===390) await p.locator('#size').screenshot({path:path.join(qa,'bench-size-'+width+'.png')});
    }
    await p.goto(study+'?compare=shadow&light=right&width=240');
    await imageReady(p,'#pair img');
    assert.equal(await p.locator('#pair img').last().getAttribute('src'),'high-right-bare.png');
    assert.equal(await p.locator('[data-width="240"]').getAttribute('aria-pressed'),'true');
    assert.equal(await p.locator('.probe').count(),6);
    await p.locator('#detail').click();
    await p.locator('#comparison-link').click();
    await imageReady(p,'#pair img');
    assert.equal(await p.locator('.probe').count(),0);
    assert.equal(await p.locator('#pair img').last().getAttribute('src'),'high-right-bare.png');
    const [download]=await Promise.all([
      p.waitForEvent('download'),p.getByRole('link',{name:/^Original design/}).click()
    ]);
    assert.equal(download.suggestedFilename(),'cuff.json');
    const bytes=await fs.readFile(await download.path());
    assert.deepEqual(bytes,await fs.readFile(path.resolve(__dirname,'../../library/scenes/examples/cuff.json')));
    await p.locator('#edit').click();
    await imageReady(p,'#current img');
    assert.deepEqual(I.fromHash(new URL(p.url()).hash),source);
    await p.goto(file(path.resolve(__dirname,'../../library/index.html')));
    await p.getByRole('button',{name:'Open design'}).click();
    await p.locator('#file').setInputFiles({name:'cuff.json',mimeType:'application/json',buffer:bytes});
    await p.locator('#panel').waitFor({state:'hidden'});
    await imageReady(p,'#current img');
    assert.deepEqual(I.fromHash(new URL(p.url()).hash),source);
    await p.reload();
    await imageReady(p,'#current img');
    assert.deepEqual(I.fromHash(new URL(p.url()).hash),source);
    assert.deepEqual(errors,[]);
    console.log('Passed offline comparisons, both replay commands, 560/360/240 px crops, four viewport widths, direct editor link and download/import/reload.');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
