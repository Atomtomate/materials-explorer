'use strict';
// Four offline regressions from the 2026-12-27 logic review.
const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const {launch,file}=require('../../../../../tools/browser.cjs');
const studio=path.resolve(__dirname,'../..');
const at=name=>file(path.join(studio,name));
const hash=p=>new URLSearchParams(new URL(p.url()).hash.slice(1));
let browser;
before(async()=>{browser=await launch();});
after(async()=>{await browser?.close();});
async function page(t){
  const p=await browser.newPage({offline:true,reducedMotion:'reduce'});
  t.after(()=>p.close());
  p.setDefaultTimeout(12000);
  return p;
}

test('objects-2 · Auto describes the hour even when the frame uses a manual lamp',async t=>{
  const p=await page(t);
  await p.goto(at('scenes/inventory/index.html')+'#item=atlas&edition=original&time=06:15&lamp=on');
  for(const [hour,manual,auto] of [['06:15','on','Off'],['19:15','off','On']]){
    await p.selectOption('#time',hour);
    await p.selectOption('#lamp',manual);
    await p.waitForSelector('#image[aria-busy=false]');
    assert.equal(await p.textContent('#lamp option[value=auto]'),'Auto · '+auto);
    assert.equal(hash(p).get('lamp'),manual);
    assert((await p.getAttribute('#scene','src')).endsWith(hour.replace(':','')+'-'+manual+'.webp'));
    await p.selectOption('#lamp','auto');
    await p.waitForSelector('#image[aria-busy=false]');
    assert((await p.getAttribute('#scene','src')).endsWith(hour.replace(':','')+'-'+auto.toLowerCase()+'.webp'));
  }
});

test('mood-1 · Align an unlocked clock while respecting both manual and effective Auto locks',async t=>{
  const p=await page(t);
  for(const [start,lamp,lock,plate,hour,setting,frame] of [
    ['06:15','off','lamp','19:45','19:45','off','1945-off'],
    ['00:00','on','lamp','06:15','06:15','on','0615-on'],
    ['06:15','auto','lamp','19:45','06:15','auto','0615-off'],
    ['19:45','auto','lamp','00:00','00:00','auto','0000-on'],
    ['06:15','off','time,lamp','19:45','06:15','off','0615-off'],
    ['06:15','off','','19:45','19:45','auto','1945-on']
  ]){
    await p.goto(at('scenes/index.html')+'#time='+start+'&lamp='+lamp+(lock?'&lock='+lock:''));
    await p.click('[data-plate="'+plate+'"]');
    await p.waitForSelector('#stage[aria-busy=false]');
    const state=hash(p);
    assert.equal(state.get('time'),hour);
    assert.equal(state.get('lamp')||'auto',setting);
    assert.equal(state.get('lock')||'',lock);
    assert.equal(state.get('match'),'paintings');
    assert.equal(state.get('ref'),plate+',auto');
    assert.equal(await p.getAttribute('#current img','data-frame'),frame);
    assert.equal(await p.getAttribute('#reference img','data-set'),'paintings');
  }
});

test('objects-3 · Save each preset on disk without navigating away or changing its settings',async t=>{
  const p=await page(t);
  const study='scenes/studies/star_glass/',url=at(study+'index.html');
  await p.goto(url);
  for(const key of ['west','east','brass','prism','transit']){
    await p.click('[data-view="'+key+'"]');
    const [saved]=await Promise.all([p.waitForEvent('download'),p.click('#settings')]);
    assert.equal(p.url(),url);
    assert.equal(saved.suggestedFilename(),key+'.json');
    const original=await fs.readFile(path.join(studio,study,'examples',key+'.json'),'utf8');
    assert.deepEqual(JSON.parse(await fs.readFile(await saved.path(),'utf8')),JSON.parse(original));
    await saved.delete();
  }
});

test('units-2 · Station front elevation projects each socket from Y-up mm to SVG Y-down',async t=>{
  const p=await page(t);
  await p.addInitScript(()=>{
    const get=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...args){
      return type==='webgl2'?null:get.call(this,type,...args);
    };
  });
  const {sockets}=require('../../library/station/host.json');
  for(const support of ['rail','bench']){
    await p.goto(at('library/index.html')+'?place=station&support='+support+'&camera=raised');
    const x=support==='rail'?0:-8;
    if(x){await p.fill('#placement-x',String(x));await p.press('#placement-x','Enter');}
    await p.waitForSelector('#placement-status.diagram');
    const points=await p.locator('.scene-diagram circle').evaluateAll(nodes=>nodes.map(c=>{
      const transform=c.parentNode.transform.baseVal.getItem(0).matrix;
      return [c.cx.baseVal.value+transform.e,c.cy.baseVal.value+transform.f];
    }));
    assert.deepEqual(points,sockets.map(({originMm:[u,v]})=>[u+x,-v]));
  }
});
