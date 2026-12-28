'use strict';
// node scenes/qa/viewer.cjs [--server | --portable]
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const M=require('../model.js');
const {execute}=require('../../composer/operations.cjs');
const site=path.resolve(__dirname,'../../../../..');
const base=path.resolve(process.env.STAR_GLASS_CACHE||path.join(__dirname,'../../.work/star-glass'));
const qa=path.join(base,'screens');
const http=process.argv.includes('--server'),portable=process.argv.includes('--portable');
const html=fs.readFileSync(path.resolve(__dirname,'../index.html'),'utf8');
const edition=['observatory','atelier','frames'].find(set=>html.includes('src="'+set+'/samples.js"'));
const records=JSON.parse(fs.readFileSync(path.resolve(__dirname,'../'+edition+'/index.json')));
const sha=b=>createHash('sha256').update(b).digest('hex');
const hash=p=>new URLSearchParams(new URL(p.url()).hash.slice(1));
const wait=async page=>{
  await page.waitForSelector('#stage[aria-busy=false]',{timeout:28000});
  assert.equal(await page.isVisible('#unavailable'),false,'Frame failed to load');
};
async function check(p,t,lamp='auto',ref=null){
  await wait(p);
  assert.equal(await p.textContent('#digital'),t);
  assert.equal(await p.inputValue('#choose'),t);
  assert.equal(hash(p).get('time'),t);
  assert.equal(hash(p).get('lamp')||'auto',lamp);
  assert.equal(await p.getAttribute('[data-lamp][aria-pressed=true]','data-lamp'),lamp);
  const model=M.resolve(M.create(t,lamp));
  assert.equal(await p.inputValue('#time'),String(model.index));
  assert.equal(await p.textContent('#phase'),model.name);
  assert.equal(await p.isVisible('#reference'),!!ref);
  assert.equal(await p.isVisible('#wipe'),!!ref);
  assert.equal(await p.getAttribute('#compare','aria-pressed'),String(!!ref));
  assert.equal(hash(p).get('ref'),ref);
  for(const [which,frame] of [['current',model.frame],['reference',ref&&M.resolve(M.read(ref)).frame]]){
    if(!frame)continue;
    const image=p.locator('#'+which+' img');
    await image.evaluate(e=>e.decode());
    assert.deepEqual(await image.evaluate(e=>[e.dataset.frame,e.naturalWidth,e.naturalHeight]),[frame,records.width,records.height]);
    if(!portable)assert.equal(await image.getAttribute('src'),edition+'/'+frame+'.webp');
  }
}
async function layout(page,width,height,save){
  await page.setViewportSize({width,height});
  await settle(page);
  await wait(page);
  const result=await page.evaluate(()=>{
    const elements=document.querySelectorAll('body,header,.titlebar,.workspace,.tools,.presets,.meter,.lamp,.shade,.models,button,dialog[open]');
    const overflow=[...elements].filter(e=>e.clientWidth&&e.clientWidth<e.scrollWidth-1)
      .map(e=>[e.id||e.className||e.tagName,e.scrollWidth,e.clientWidth]);
    const box=document.querySelector('#stage').getBoundingClientRect();
    const marks=[...document.querySelectorAll('.times span')].filter(e=>e.offsetWidth).map(e=>e.getBoundingClientRect());
    const collision=marks.some((e,i)=>i&&e.left<marks[i-1].right);
    return {overflow,collision,distortion:Math.abs(box.width/box.height-16/9)};
  });
  assert.deepEqual(result.overflow,[],'Horizontal overflow at '+width+': '+JSON.stringify(result.overflow));
  assert(!result.collision,'Labels overlap at '+width);
  assert(result.distortion<.002);
  if(save)await page.screenshot({path:path.join(qa,save+'.png'),fullPage:true});
}
async function download(p,id){
  const [item]=await Promise.all([p.waitForEvent('download',{timeout:18000}),p.click('#'+id)]);
  const bytes=fs.readFileSync(await item.path());
  await item.delete();
  return {bytes,name:item.suggestedFilename()};
}
async function importFile(p,buffer,part){
  await p.setInputFiles('#upload',{name:'example.json',mimeType:'application/json',buffer});
  await p.waitForFunction(text=>document.getElementById('status').textContent.includes(text),part);
  await wait(p);
}
async function run(){
  fs.mkdirSync(qa,{recursive:true});
  assert(!(http&&portable));
  const browser=await launch();
  let server;
  try{
    if(http)server=await require('../../composer/server.cjs').listen({port:0});
    const origin=server?'http://127.0.0.1:'+server.address().port:'';
    const faults=[];
    const context=await browser.newContext({viewport:{width:1440,height:900},acceptDownloads:true,
      reducedMotion:'reduce',hasTouch:true,serviceWorkers:'block'});
    // Keep clipboard checks inside the disposable context.
    await context.addInitScript(()=>{
      Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{
        if(window.failCopy)throw Error('Denied');
        window.copied=text;
      }}});
    });
    const page=await context.newPage();
    page.setDefaultTimeout(30000);
    page.on('pageerror',err=>faults.push(err.message));
    page.on('response',r=>{if(r.status()>=400)faults.push(r.status()+' '+r.url().slice(0,200));});
    page.on('requestfailed',r=>{
      if(r.failure().errorText!=='net::ERR_ABORTED')faults.push(r.url().slice(0,200)+' '+r.failure().errorText);
    });
    await page.route(/^https?:/,r=>{
      if(origin&&new URL(r.request().url()).origin===origin)return r.continue();
      faults.push('Unexpected request outside the study');
      return r.abort();
    });
    const entry=portable?file(path.join(base,'portable','The Star Glass.html')):origin?origin+'/index.html':file(path.join(site,'index.html'));
    await page.goto(entry,{waitUntil:'load'});
    if(!portable){
      const link=page.locator('#mx-primary [data-mx-tab=scenes][href$="/scenes/index.html"]');
      assert.equal(await link.textContent(),'Scenes');
      await link.click();
      await page.waitForURL(/\/scenes\/index\.html/);
    }
    await check(page,'06:15');
    const address=page.url().split('#')[0];
    const click=async selector=>{await page.click(selector);await wait(page);};
    const choose=async t=>{await page.selectOption('#choose',t);await wait(page);};
    const esc=()=>page.keyboard.press('Escape');
    const lamp=v=>click('[data-lamp='+v+']');
    const lock=k=>click('[data-lock='+k+']');
    await layout(page,1440,900,'first-light');
    await click('#art');
    assert.equal(hash(page).get('match'),'paintings');
    assert.equal(await page.inputValue('#ref-choose'),'paintings/06:15');
    assert.equal(await page.getAttribute('#reference img','data-set'),'paintings');
    assert(await page.isHidden('#swap'));
    await layout(page,1440,900,'painting');
    await click('#meter-button');
    assert.match(await page.textContent('#reading-note'),/both readings/i);
    await esc();
    await click('[data-plate="19:45"]');
    assert.equal(await page.getAttribute('#reference img','data-frame'),'1945-on');
    assert.equal(await page.inputValue('#choose'),'19:45');
    await page.selectOption('#ref-choose','paintings/00:00');await wait(page);
    assert.equal(await page.getAttribute('#reference img','data-frame'),'0000-on');
    await page.reload();await wait(page);
    assert.equal(await page.getAttribute('#reference img','data-set'),'paintings');
    await lock('time');
    await click('[data-plate="06:15"]');
    assert.equal(await page.inputValue('#choose'),'19:45');
    assert.equal(await page.getAttribute('#reference img','data-frame'),'0615-off');
    await lock('time');
    await click('[data-plate="06:15"]');
    await click('#art');await check(page,'06:15');
    // Match the phase, then pin it as time advances. Changing the lamp
    // must not change the art. When the register changes the clock, the
    // pinned painting follows the designer back to the same comparison.
    for(const [hour,art] of [['04:30','0000-on'],['12:00','0615-off'],['19:15','1945-on']]){
      await choose(hour);await click('#art');
      assert.equal(await page.getAttribute('#reference img','data-frame'),art);
      await lamp('off');await choose('06:15');
      assert.equal(await page.getAttribute('#reference img','data-frame'),art);
      await lamp('auto');await click('#art');await check(page,'06:15');
    }
    if(!portable){
      await click('#art');
      await page.click('.objects-link');
      await page.waitForURL(/\/inventory\/index\.html/);
      await page.selectOption('#time','00:00');
      await page.click('#mood');
      await page.waitForURL(/\/scenes\/index\.html/);await wait(page);
      assert.equal(await page.getAttribute('#reference img','data-set'),'paintings');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'0615-off');
      assert.equal(await page.getAttribute('#current img','data-frame'),'0000-on');
      await click('#art');await choose('06:15');
    }
    if(portable)assert.equal(await page.locator('[data-notebook]').count(),0);
    else if(edition==='observatory'){
      await click('#without');
      await lock('lamp');
      const original=page.url();
      await page.click('[data-notebook]');
      await page.waitForSelector('#pictures[aria-busy=false] img');
      assert.equal(hash(page).get('page'),'joins');
      await page.click('#back');
      await wait(page);
      assert.equal(page.url(),original);
      assert.equal(await page.getAttribute('#reference img','data-set'),'no-occlusion');
      await lock('lamp');
      await click('#without');
      await check(page,'06:15');
    }
    if(edition!=='frames'){
      await click('#first-model');
      assert.equal(hash(page).get('match'),'frames');
      for(const hour of ['00:00','12:00','06:15']){
        await choose(hour);
        for(const power of ['on','off','auto']){
          await lamp(power);
          assert.equal(await page.getAttribute('#reference img','data-frame'),await page.getAttribute('#current img','data-frame'));
          assert.equal(await page.getAttribute('#reference img','data-set'),'frames');
          assert.equal(await page.getAttribute('#current img','data-set'),edition);
        }
      }
      await layout(page,1440,900,'first-model');
      await click('#meter-button');
      assert.match(await page.textContent('#reading-a'),/first model/i);
      const measured=await page.locator('#readings tbody tr td').allTextContents();
      const a=require('../frames/samples.js').values['0615-off'];
      const b=require('../'+edition+'/samples.js').values['0615-off'];
      assert.deepEqual(measured,a.flatMap((v,i)=>[v.toFixed(1),b[i].toFixed(1)]));
      await esc();
      await click('#compare');await check(page,'06:15');
    }
    if(edition==='observatory'){
      // Exact hour and switch through the comparison sets, even across a
      // reload. The mask is invariant. The bypass is a separate print.
      const now=require('../observatory/samples.js').values;
      const base=require('../no-occlusion/samples.js').values;
      for(const [angle,item] of [['press','cobalt-press'],['library','bookcase']]){
        await click('[data-view='+angle+']');
        assert.equal(hash(page).get('view'),angle);
        assert.equal(await page.inputValue('#detail'),angle);
        if(!portable){
          const href=await page.getAttribute('.objects-link','href');
          assert.equal(new URLSearchParams(href.split('#')[1]).get('item'),item);
        }
        await layout(page,1440,900,angle);
      }
      await click('#previous');
      assert.equal(hash(page).get('match'),'atelier');
      assert.equal(await page.getAttribute('#reference img','data-set'),'atelier');
      assert.equal(await page.getAttribute('#current img','data-set'),edition);
      assert.equal(await page.locator('#reference img').evaluate(i=>i.naturalWidth),1664);
      await layout(page,1440,900,'previous-room');
      await choose('00:00');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'0000-on');
      await click('#native');
      assert.equal(hash(page).get('match'),'unpainted');
      assert.equal(await page.inputValue('#ref-choose'),'unpainted');
      assert.equal(await page.getAttribute('#reference img','data-set'),'unpainted');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'0000-on');
      assert.equal(await page.locator('#reference img').evaluate(i=>i.naturalWidth),records.width);
      await layout(page,1440,900,'before-brushwork');
      await click('#meter-button');
      assert.match(await page.textContent('#reading-note'),/Blender render/);
      const native=require('../unpainted/samples.js').values;
      assert.deepEqual(await page.locator('#readings tbody tr td').allTextContents(),
        native['0000-on'].flatMap((v,i)=>[v.toFixed(1),now['0000-on'][i].toFixed(1)]));
      await esc();
      await click('#without');
      assert.equal(hash(page).get('match'),'no-occlusion');
      assert.equal(await page.inputValue('#ref-choose'),'no-occlusion');
      assert(await page.isHidden('#swap'));
      await lamp('off');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'0000-off');
      await page.reload();await wait(page);
      assert.equal(await page.getAttribute('#reference img','data-set'),'no-occlusion');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'0000-off');
      assert.equal(await page.getAttribute('#current img','data-frame'),'0000-off');
      assert.equal(await page.getAttribute('[data-view=library]','aria-pressed'),'true');
      await click('#meter-button');
      assert.match(await page.textContent('#reading-note'),/ambient occlusion/i);
      assert.deepEqual(await page.locator('#readings tbody tr td').allTextContents(),
        base['0000-off'].flatMap((v,i)=>[v.toFixed(1),now['0000-off'][i].toFixed(1)]));
      await esc();
      await click('[data-view=press]');
      await choose('06:15');await lamp('auto');
      await layout(page,1440,900,'ambient-occlusion');
      await click('#mask');
      assert.equal(await page.inputValue('#split'),'68');
      assert.equal(hash(page).get('match'),'shelter');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'shelter');
      assert.equal(await page.getAttribute('#reference img','data-set'),'shelter');
      await choose('12:00');
      assert.equal(await page.getAttribute('#reference img','data-frame'),'shelter');
      await layout(page,1440,900,'hemisphere');
      await click('#meter-button');
      assert.match(await page.textContent('#reading-note'),/opposite lamp/i);
      await esc();
      await layout(page,390,844);
      await page.selectOption('#detail','library');
      assert.equal(hash(page).get('view'),'library');
      await page.selectOption('#ref-choose','atelier');await wait(page);
      assert.equal(await page.getAttribute('#reference img','data-set'),'atelier');
      await layout(page,1440,900);
      await click('[data-view=room]');
      await click('#compare');await choose('06:15');await check(page,'06:15');
    }
    await click('#compare');
    await check(page,'06:15','auto','00:00,auto');
    const track=await page.locator('#stage').boundingBox();
    await page.mouse.move(track.x+track.width/2,track.y+.65*track.height);
    await page.mouse.down();
    await page.mouse.move(track.x+.28*track.width,track.y+.65*track.height,{steps:10});
    await page.mouse.up();
    assert.equal(await page.inputValue('#split'),'28');
    await page.locator('#split').press('ArrowRight');
    assert.equal(hash(page).get('cut'),'29');
    await click('[data-view=glass]');
    await page.reload();
    await check(page,'06:15','auto','00:00,auto');
    assert.equal(await page.inputValue('#split'),'29');
    assert.equal(await page.getAttribute('[data-view=glass]','aria-pressed'),'true');
    if(!portable){
      await lock('time');
      const original=hash(page).toString();
      await page.click('.objects-link');
      await page.waitForURL(/\/inventory\/index\.html/);
      assert.equal(hash(page).get('item'),'star-glass');
      assert.equal(await page.inputValue('#time'),'06:15');
      assert(await page.isDisabled('#time'));
      await page.click('#mood');
      await page.waitForURL(/\/scenes\/index\.html/);
      await check(page,'06:15','auto','00:00,auto');
      assert.equal(hash(page).toString(),original);
      await lock('time');
    }
    await click('#swap');
    await check(page,'00:00','auto','06:15,auto');
    await click('#swap');
    await check(page,'06:15','auto','00:00,auto');
    await page.selectOption('#ref-choose','06:15,on');
    await check(page,'06:15','auto','06:15,on');
    await click('#compare');
    await click('[data-view=room]');
    for(const mode of ['auto','on','off']){
      await lamp(mode);
      for(const row of M.entries){
        await choose(row.time);
        await check(page,row.time,mode);
      }
    }
    await lamp('auto');
    await click('#next');
    await check(page,'00:00');
    await click('#prev');
    await check(page,'22:30');
    await page.locator('#time').press('Home');
    await check(page,'00:00');
    await click('#play');
    await page.waitForFunction(()=>document.querySelector('#digital').textContent==='05:15');
    await click('#play');
    await check(page,'05:15');
    assert.equal(await page.getAttribute('#play','aria-pressed'),'false');
    await click('[data-hour="06:15"]');
    await lock('lamp');
    await choose('00:00');
    await check(page,'06:15');
    assert.match(await page.textContent('#status'),/lamp is locked/);
    await lock('lamp');
    await lamp('on');
    await lock('lamp');
    await choose('12:00');
    await check(page,'12:00','on');
    await lock('time');
    assert(await page.isDisabled('#choose')&&await page.isDisabled('#time')&&await page.isDisabled('#play'));
    assert(await page.isDisabled('[data-lamp=auto]'));
    await click('[data-study=lamp]');
    await check(page,'12:00','on');
    await click('#save');
    const design=await download(page,'json');
    const spec=M.parse(design.bytes.toString());
    assert.deepEqual(spec,{...M.create('12:00','on'),locks:['mood.time','mood.lamp']});
    assert.equal(design.name,'star-glass-1200-on.json');
    if(portable||http){
      const image=await download(page,'still');
      assert.equal(image.name,'star-glass-1200-on.webp');
      assert.equal(sha(image.bytes),records.frames['1200-on'].webpSHA256);
    }else{
      assert.equal(await page.textContent('#still-title'),'Open full image');
      const [tab]=await Promise.all([context.waitForEvent('page'),page.click('#still')]);
      await tab.waitForLoadState('load');
      assert.equal(tab.url(),new URL(edition+'/1200-on.webp',address).href);
      assert.equal(await tab.locator('img').evaluate(i=>i.naturalWidth),records.width);
      await tab.close();
    }
    await page.click('#agent');
    const request=JSON.parse(await page.evaluate(()=>window.copied));
    assert.deepEqual(execute(request.method,request.params).spec,spec);
    await page.click('#copy');
    assert.equal(await page.evaluate(()=>window.copied),page.url());
    await page.evaluate(()=>{window.failCopy=true;});
    await page.click('#copy');
    assert.equal(await page.inputValue('#manual-link'),page.url());
    await page.evaluate(()=>{window.failCopy=false;});
    await esc();
    await lock('lamp');await lock('time');
    await lamp('auto');
    await choose('00:00');
    await importFile(page,design.bytes,'Opened');
    await check(page,'12:00','on');
    assert.equal(hash(page).get('lock'),'time,lamp');
    await importFile(page,Buffer.from('bad'),'Invalid JSON');
    await importFile(page,Buffer.alloc(4097),'exceeds');
    await importFile(page,Buffer.from('{"model":"wrong"}'),'missing field');
    await check(page,'12:00','on');
    await lock('lamp');await lock('time');
    await lamp('auto');
    await click('[data-study=lamp]');
    await check(page,'00:00','auto','00:00,off');
    assert.equal(hash(page).get('view'),'atlas');
    await layout(page,1280,720,'read-at-midnight');
    if(!portable){
      await page.click('.objects-link');
      await page.waitForURL(/\/inventory\/index\.html/);
      assert.equal(hash(page).get('item'),'atlas');
      assert.equal(await page.inputValue('#time'),'00:00');
      await page.selectOption('#lamp','off');
      await page.click('#mood');
      await page.waitForURL(/\/scenes\/index\.html/);
      await check(page,'00:00','off','00:00,off');
      assert.equal(hash(page).get('view'),'atlas');
      await lamp('auto');
    }
    await click('#meter-button');
    const values=await page.locator('#readings tbody tr:last-child td').allTextContents();
    const paper=require('../'+edition+'/samples.js').values;
    assert.deepEqual(values,['0000-off','0000-on'].map(id=>paper[id][4].toFixed(1)));
    assert(+values[1]>2*(+values[0]));
    assert.equal(await page.locator('#readings .sample').count(),10);
    await layout(page,390,844,'lamp-samples');
    await page.click('#see-light');
    await click('#save');await page.click('#agent');
    const pair=JSON.parse(await page.evaluate(()=>window.copied));
    assert.equal(pair.method,'diff');
    assert.deepEqual(execute(pair.method,pair.params).frames.map(f=>f.frame),['0000-off','0000-on']);
    await esc();
    await click('#compare');
    await click('#meter-button');await page.click('#see-light');
    await check(page,'00:00','auto','00:00,off');
    assert(!hash(page).has('view'));
    for(const name of ['window','glass']){
      await click('[data-study='+name+']');
      if(name==='glass'&&edition!=='frames'){
        await check(page,'19:15','off','18:30,off');
        assert.equal(await page.inputValue('#split'),'33');
        await layout(page,1440,900,'sunset-glint');
      }else await check(page,name==='window'?'20:15':'12:00','off','06:15,off');
      assert.equal(hash(page).get('view'),name);
    }
    await click('#wide');
    assert(await page.evaluate(()=>document.body.classList.contains('expanded')));
    await layout(page,320,720);
    await esc();
    assert(!await page.evaluate(()=>document.body.classList.contains('expanded')));
    assert.equal(await page.getAttribute('#compare','aria-pressed'),'true');
    await esc();
    await wait(page);
    assert.equal(await page.getAttribute('#compare','aria-pressed'),'false');
    assert(!hash(page).has('ref'));
    await click('#method');assert(await page.isVisible('#notes'));await esc();
    await page.goto(address+'#time=24:62&view=nothing');
    await page.waitForFunction(()=>document.querySelector('#status').textContent.includes('first light'));
    await check(page,'06:15');
    await click('#compare');
    const box=await page.locator('#stage').boundingBox();
    await page.touchscreen.tap(box.x+.69*box.width,box.y+.72*box.height);
    assert(Math.abs(Number(await page.inputValue('#split'))-69)<=1);
    await page.locator('#split').press('End');
    assert.equal(hash(page).get('cut'),'100');
    await page.locator('#split').press('Home');
    assert.equal(hash(page).get('cut'),'0');
    await page.locator('#split').press('PageUp');
    await click('#compare');
    await click('#compare');
    for(const [w,h] of [[320,740],[360,780],[390,844],[520,840],[540,840],[720,900],[768,1024],
      [900,900],[999,810],[1000,820],[1024,768],[1121,780],[1221,840],[1280,720],[1440,900],[1920,1080]]){
      await layout(page,w,h,[390,1440].includes(w)?'comparison-'+w:null);
    }
    await settle(page);
    assert.deepEqual(faults,[]);
    console.log(portable?'Single file':http?'Loopback':'Disk','54 states, timing, locks, compare, keyboard, touch, downloads, JSON, agent requests and 16 widths passed');
  }finally{
    await browser.close();
    if(server)await new Promise(resolve=>server.close(resolve));
  }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
