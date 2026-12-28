'use strict';
// node composer/qa/scene-review-ui.cjs [--archive] — exercise the page from file://
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const JSZip=require('jszip');
const {file,launch,settle}=require('../../../../../tools/browser.cjs');
const {root,work,write}=require('../store.cjs');
const {design}=require('../scene-trial.cjs');
const I=require('../../library/station/engine.js');
const base=path.resolve(root,'../../../output/nocturne');
const evidence=path.join(work,'scene-trial');
const images=['native-window','native-platform','native-window-platform','native-platform-window',
  'ai-window','ai-platform','ruby-window','ruby-platform'];
const examples=['window','platform'];
const cases={
  workflow:(s)=>['native-'+s,'ai-'+s],
  setting:(s)=>s==='window'?['native-window','native-platform-window']:['native-window-platform','native-platform'],
  light:(s)=>s==='window'?['native-window','native-window-platform']:['native-platform-window','native-platform'],
  design:(s)=>['native-'+s,'ruby-'+s]
};

async function unpack(){
  const target=fs.mkdtempSync(path.join(evidence,'standalone-'));
  const zip=await JSZip.loadAsync(fs.readFileSync(path.join(base,'Station-3A-trial.zip')),{checkCRC32:true});
  for(const entry of Object.values(zip.files)){
    assert(/^(fonts\/)?[\w.-]+$/.test(entry.name)&&!entry.name.includes('..'));
    write(path.join(target,entry.name),await entry.async('nodebuffer'));
  }
  return target;
}
async function view(browser,dir,portable,width){
  const narrow=width<500;
  const page=await browser.newPage({offline:true,viewport:{width,height:narrow?844:980},reducedMotion:'reduce'});
  page.setDefaultTimeout(15000);
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  page.on('requestfailed',request=>{if(request.failure().errorText!=='net::ERR_ABORTED')errors.push(request.url())});
  page.on('request',req=>{if(!/^(file|data):/.test(req.url()))errors.push(req.url())});
  await page.goto(file(path.join(dir,'index.html')));
  const click=selector=>page.locator(selector).click();
  const shot=async label=>{
    await settle(page);
    await page.screenshot({path:path.join(evidence,(portable?'zip':'web')+'-'+width+'-'+label+'.png')});
  };
  const decode=()=>page.evaluate(async()=>{
    await Promise.all([...document.querySelectorAll('img[src]')].map(img=>img.decode()));
    return [...document.querySelectorAll('.full img')].map(img=>img.getAttribute('src').slice(0,-4));
  });
  assert.deepEqual(await decode(),cases.workflow('platform'));
  await shot('start');
  const seen=new Set();
  await click('#settings summary');
  for(const [mode,expected] of Object.entries(cases)){
    await click('[data-mode="'+mode+'"]');
    for(const choice of examples){
      await click('[data-set="'+choice+'"]');
      const frames=await decode();
      assert.deepEqual(frames,expected(choice));
      const inputs=await page.locator('#settings tbody tr').evaluateAll(rows=>Object.fromEntries(rows.map(row=>{
        const [title,...fields]=Array.from(row.cells,cell=>cell.textContent);
        return [title,fields];
      })));
      const diff=Object.keys(inputs).filter(key=>inputs[key][1]?.startsWith('◇ '));
      assert.deepEqual(diff,{
        workflow:[],setting:['Placement'],
        light:['Light preset','Azimuth','Elevation','Key power','Source size','Temperature','Fill','Haze density'],
        design:['Reading','Shared alloy','Lens','Lamp power','Locked fields']
      }[mode]);
      assert.equal(inputs.Reading[0],'65%');
      assert.equal(inputs['Lamp power'][0],'75%');
      if(mode==='design')assert.equal(inputs.Reading[1],'◇ 38%');
      if(mode==='workflow')assert.match(inputs.Placement[1],/no editable settings/);
      frames.forEach(f=>seen.add(f));
      const links=await page.locator('.pair a[download]').evaluateAll(anchors=>anchors.map(a=>a.getAttribute('href')));
      assert.deepEqual(links,frames.map(f=>f+'.png'));
      for(const location of ['dial','lamp','station','screw','panel']){
        await click('[data-detail="'+location+'"]');
        await decode();
        const result=await page.evaluate(()=>{
          const crops=[...document.querySelectorAll('#crops img')];
          const visible=crops.every(img=>{
            const r=img.getBoundingClientRect(),box=img.parentElement.getBoundingClientRect();
            return r.width>0 && r.left<=box.left+1 && r.top<=box.top+1 && r.right>=box.right-1 && r.bottom>=box.bottom-1;
          });
          return {visible,files:crops.map(i=>i.getAttribute('src')),note:document.querySelector('#observation').textContent,
                  overflow:document.documentElement.scrollWidth>innerWidth};
        });
        assert(result.visible&&!result.overflow&&result.note.length>40,JSON.stringify({mode,choice,location,result}));
        assert.deepEqual(result.files,[choice+'.webp',...links]);
        if(choice==='window'&&mode==='workflow'&&location==='lamp'){
          await page.locator('#detail').evaluate(e=>e.scrollIntoView());
          await shot('lamp');
        }
      }
    }
  }
  assert.deepEqual([...seen].sort(),[...images].sort());
  await click('#settings summary');
  await click('#a button');
  const source=()=>page.locator('#enlarged').getAttribute('src');
  assert.equal(await source(),'native-platform.png');
  await page.keyboard.press('ArrowRight');
  assert.equal(await source(),'ruby-platform.png');
  await decode();
  await shot('enlarged');
  await click('#left');
  assert.equal(await source(),'native-platform.png');
  await page.keyboard.press('Escape');
  assert(!await page.locator('dialog').isVisible());
  await click('#method summary');
  assert((await page.locator('#mounts').textContent()).includes('453,224'));
  if(!portable && !await page.isVisible('nav a[href="#files"]'))await click('#mx-toggle');
  await click('nav a[href="#files"]');
  await shot('files');
  const urls=await page.locator('a[href]').evaluateAll(links=>links.map(a=>a.getAttribute('href')));
  for(const href of urls){
    if(href.startsWith('#')){assert.equal(await page.locator(href).count(),1);continue;}
    const target=path.resolve(dir,href.split(/[?#]/)[0]);
    if(portable)assert(target.startsWith(dir+path.sep),target);
    assert(fs.statSync(target).isFile(),href);
  }
  const shortcuts=await page.locator('.edit a').evaluateAll(nodes=>nodes.map(a=>a.href));
  assert.equal(shortcuts.length,portable?0:4);
  if(!narrow)for(const url of shortcuts){
    const spec=I.fromHash(new URL(url).hash);
    const name=(spec.locks.length?'':'ruby-')+(spec.environment.id==='parlour'?'window':'platform');
    assert.deepEqual(spec,design(fs.readFileSync(path.join(dir,name+'.json'))).scene.spec);
    const tab=await browser.newPage({offline:true});
    try{
      tab.on('pageerror',err=>errors.push(err.message));
      await tab.goto(url);
      await tab.waitForSelector(spec.locks.length?'#current img':'#current[data-live="ready"] canvas',{timeout:15000});
      const active=tab.locator('[data-action="choice"][data-key="materials.alloy"][data-value="'+spec.values['materials.alloy']+'"]');
      assert.equal(await active.getAttribute('aria-pressed',{timeout:4000}),'true');
      assert.deepEqual(I.fromHash(new URL(tab.url()).hash),spec);
    }finally{await tab.close();}
  }
  await page.close();
  assert.deepEqual(errors,[]);
  console.log(width+' px · 8 comparisons, 40 detail states, keyboard, all files and '+shortcuts.length+' editor links passed offline.');
}

(async()=>{
  fs.mkdirSync(evidence,{recursive:true});
  const portable=process.argv.includes('--archive');
  const dir=portable?await unpack():path.join(base,'scene-trial');
  const browser=await launch();
  try{for(const width of [1440,390])await view(browser,dir,portable,width);}
  finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
