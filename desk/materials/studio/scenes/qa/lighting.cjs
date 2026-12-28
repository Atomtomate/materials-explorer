'use strict';
// A separate offline visit. Nothing in this check depends on the renderer.
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {fileURLToPath}=require('node:url');
const S=require('../trial/stage.cjs');
const {check,files}=require('./lighting-archive.cjs');
const root=path.resolve(__dirname,'../lighting');
const screenshots=path.resolve(S.base,'../screens');
const test='time=19:15&lamp=off&view=glass&ref=18:30,off&cut=33';
const packed=process.argv.includes('--portable');
const source=packed?path.resolve(S.base,'../portable/Lighting notebook.html'):path.join(root,'index.html');
const address=file(source)+'#mood='+encodeURIComponent(test);
function safeLocal(address){
  const u=new URL(address);
  assert.equal(u.protocol,'file:');
  assert(fs.existsSync(fileURLToPath(u)),'Missing link to '+u.pathname);
}
async function run(){
  await check();
  fs.mkdirSync(screenshots,{recursive:true});
  const browser=await launch();
  try{
    const page=await browser.newPage({viewport:{width:1440,height:940},offline:true});
    const errors=[];
    page.on('pageerror',e=>errors.push(e.message));
    page.on('requestfailed',r=>errors.push(r.url()));
    page.on('response',r=>{if(r.status()>=400)errors.push(r.url());});
    await page.goto(address);
    await page.waitForSelector('#pictures[aria-busy=false] img');
    const plates=await page.evaluate(()=>window.StarGlassNotebook);
    assert(plates.length>=7);
    assert.equal(await page.locator('#topics a').count(),plates.length);
    if(packed)assert.equal(await page.locator('#back,#topic,#visit').count(),0);
    else assert.equal(new URL(await page.locator('#back').getAttribute('href'),address).hash,'#'+test);
    const visited=new Set(),links=new Set();
    async function read(plate,key){
      await page.waitForFunction(([plate,key])=>{
        const state=new URLSearchParams(location.hash.slice(1));
        return state.get('page')===plate&&state.get('show')===key&&
          document.querySelector('#pictures[aria-busy=false]');
      },[plate,key]);
      const result=await page.evaluate(()=>{
        const imgs=[...document.querySelectorAll('#pictures img')];
        return {
          wide:document.documentElement.scrollWidth>innerWidth+1,
          selected:document.querySelectorAll('#options [aria-pressed=true]').length,
          title:document.querySelector('#topics [aria-current=page]').innerText,
          active:document.querySelector('#options [aria-pressed=true]').textContent,
          caption:document.querySelector('#caption').textContent,
          visible:imgs.every(img=>img.complete&&img.naturalWidth&&img.alt&&img.clientWidth&&img.clientHeight),
          names:imgs.map(img=>img.dataset.experiment),
          expected:imgs.every(img=>window.StarGlassEvidence?
            img.src===window.StarGlassEvidence[img.dataset.experiment]:
            new URL(img.src).pathname.endsWith('/evidence/'+img.dataset.experiment+'.webp')),
          targets:[...document.links].map(el=>el.href)
        };
      });
      assert.equal(result.wide,false);
      assert(result.visible&&result.expected);
      assert.equal(result.selected,1);
      const record=plates.find(p=>p.key===plate);
      assert(result.title.endsWith(record.title));
      const [choice,id,caption,also]=record.choices.find(r=>r[1]===key);
      assert.equal(result.active,choice);
      assert.equal(result.caption,caption);
      assert.deepEqual(result.names,[also,['morning','joins'].includes(id)?'dawn':id].filter(Boolean));
      result.names.forEach(name=>{assert(files.has(name));visited.add(name);});
      result.targets.forEach(a=>{safeLocal(a);links.add(a);});
      assert.equal(new URL(page.url()).search,'');
    }
    const shot=async label=>{
      await settle(page);
      await page.screenshot({path:path.join(screenshots, 'notebook-'+(packed?'portable-':'')+label+'.png'),fullPage:true});
    };
    for(let i=0;i<plates.length;i++){
      const plate=plates[i];
      await page.locator('#topics a').nth(i).click();
      await read(plate.key,plate.choices[0][1]);
      assert.equal(await page.locator('#options button').count(),plate.choices.length);
      for(let j=0;j<plate.choices.length;j++){
        await page.locator('#options button').nth(j).click();
        await read(plate.key,plate.choices[j][1]);
        if(j===(i===0?1:0))await shot(plate.key);
      }
    }
    const plate=plates.at(-1),last=plate.choices.at(-1)[1];
    await page.reload();
    await read(plate.key,last);
    for(const width of [320,390,540,556,676,820,881,960,1112,1280,1680]){
      await page.setViewportSize({width,height:840});
      await read(plate.key,last);
      if(width===390)await shot(plate.key+'-narrow');
    }
    await page.goto(address+'&page=bogus&show=nothing');
    await read(plates[0].key,plates[0].choices[0][1]);
    // Rapid input must never replace a new selection with an older decode.
    await page.locator('#options button').evaluateAll(elements=>{
      for(const button of [elements[1],elements[3],elements[0],elements[2]])button.click();
    });
    await read(plates[0].key,plates[0].choices[2][1]);
    assert.deepEqual(errors,[]);
    console.log('Checked',plates.length,'chapters,',visited.size,'images and',links.size,'local links.');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
