'use strict';
// node composer/qa/library-history.cjs [--live]
// Exercise the address bar, browser history and real controls without WebGL.
const {before,after,test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const {launch,file}=require('../../../../../tools/browser.cjs');
const L=require('../../library/collection.js');
const {engine:I}=require('../../library/editor.js');
const P=require('../../library/placement/engine.js');
const hash=doc=>I.link(doc).slice('index.html'.length);
const params=url=>new URLSearchParams(new URL(url).hash.slice(1));
const current=p=>I.fromHash(new URL(p.url()).hash);
const urlOf=(p,selector)=>p.locator(selector).evaluate(a=>a.href);
const panel=I.create({'scene.host':'station','lamp.lens':'green','gauge.reading':38},['lamp.lens']);
const placement=P.create(panel,{support:'rail',camera:'raised',light:'platform'});
const origin=new URLSearchParams({returnSpec:JSON.stringify(placement),focus:'signal'});
let browser,server,base;
before(async()=>{
  browser=await launch();
  if(process.argv.includes('--live'))server=await require('../server.cjs').listen({port:0});
  base=server?'http://127.0.0.1:'+server.address().port+'/desk/materials/studio/library/':
    file(path.resolve(__dirname,'../../library'))+'/';
});
after(async()=>{
  await browser?.close();
  server?.closeAllConnections();
  server?.close();
});
async function open(t,route){
  const ctx=await browser.newContext({offline:!server,viewport:{width:1440,height:900}});
  const faults=[];
  t.after(async()=>{await ctx.close();assert.deepEqual(faults,[])});
  ctx.setDefaultTimeout(15000);
  ctx.on('weberror',e=>faults.push(e.error().message));
  await ctx.route(/^https?:/,r=>{
    if(new URL(r.request().url()).origin===new URL(base).origin)return r.continue();
    faults.push(r.request().url());
    return r.abort();
  });
  await ctx.addInitScript(()=>{
    const get=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(name,...args){
      return name==='webgl2'?null:get.call(this,name,...args);
    };
    Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.copied=text}}});
  });
  const p=await ctx.newPage();
  await p.goto(base+route);
  return p;
}

test('filtered gauge keeps a different assembly and its preset across reload, history and public links',async t=>{
  const p=await open(t,'browse.html#assembly=station&'+origin);
  await p.click('[data-id="nocturne.gauge@1"]');
  assert.equal(await p.inputValue('#host'),'station');
  await p.selectOption('#host','cuff');
  await p.selectOption('#preset','preset.watches');
  const expected=L.design('nocturne.gauge@1',{host:'cuff',preset:'preset.watches'});
  async function check(page){
    assert.equal(await page.inputValue('#where'),'station');
    assert.equal(await page.inputValue('#host'),'cuff');
    assert.equal(await page.inputValue('#preset'),'preset.watches');
    assert.deepEqual(I.fromHash(new URL(await urlOf(page,'#edit')).hash),expected);
    const data=await urlOf(page,'#download');
    assert.deepEqual(JSON.parse(decodeURIComponent(data.slice(data.indexOf(',')+1))),expected);
  }
  await check(p);
  await p.click('[data-copy=link]');
  const share=await p.evaluate(()=>window.copied);
  assert.ok(!params(share).has('returnSpec')&&!params(share).has('focus'));
  await p.reload();
  await check(p);
  await p.click('[data-id="nocturne.lamp@1"]');
  await p.goBack();
  await check(p);
  await p.goForward();
  assert.equal(params(p.url()).get('item'),'nocturne.lamp@1');
  await p.goBack();
  await check(p);
  assert.deepEqual(P.fromHash(new URL(await urlOf(p,'#resume')).hash),placement);
  const guest=await p.context().newPage();
  await guest.goto(share);
  await check(guest);
  assert.ok(await guest.isHidden('#resume'));
});

test('the Explorer mark opens home and only the Library tab retains a return document',async t=>{
  const p=await open(t,'browse.html');
  const home=new URL('../../../../index.html',base).href;
  assert.equal(await urlOf(p,'.brand'),home);
  await p.goto(base+'browse.html#'+origin);
  assert.equal(await urlOf(p,'.brand'),home);
  assert.deepEqual(JSON.parse(params(await urlOf(p,'#mx-primary .mx-top[aria-current]')).get('returnSpec')),placement);
  assert.equal(await urlOf(p,'#instrument'),await urlOf(p,'#resume'));
  await p.click('.brand');
  await p.waitForURL(home);
});

test('an unavailable item and invalid return link both get reported and old links are cleared',async t=>{
  const p=await open(t,'browse.html#'+origin);
  assert.ok(await p.isVisible('#resume'));
  const invalid=new URLSearchParams({item:'nocturne.lamp@1',assembly:'cuff',returnSpec:'{"model":',focus:'dial'});
  await p.goto(base+'browse.html#'+invalid);
  const warning=await p.locator('#message:visible').textContent();
  assert.match(warning,/return design was invalid/);
  assert.match(warning,/item is unavailable/);
  assert.ok(await p.isHidden('#resume'));
  assert.equal(await p.getAttribute('#resume','href'),null);
  assert.equal(new URL(await urlOf(p,'#instrument')).hash,'');
  await p.goBack();
  assert.ok(await p.isHidden('#message'));
  assert.deepEqual(P.fromHash(new URL(await urlOf(p,'#resume')).hash),placement);
});

test('Reset follows the inspector history entry, while a shared URL starts its own inspection',async t=>{
  const p=await open(t,'mechanism/index.html'+hash(panel));
  const edited=I.patch(panel,{'gauge.reading':25,'gauge.construction':2});
  await p.click('[data-reading="25"]');
  await p.click('[data-level="2"]');
  assert.deepEqual(current(p),edited);
  await p.reload();
  assert.deepEqual(current(p),edited);
  const guest=await p.context().newPage();
  await guest.goto(p.url());
  await guest.click('[data-reading="100"]');
  await guest.click('#reset');
  assert.deepEqual(current(guest),edited);
  await p.click('#reset');
  assert.deepEqual(current(p),panel);
  assert.deepEqual(I.fromHash(new URL(await urlOf(p,'.intro .back')).hash),panel);
  const fresh=I.create({'gauge.reading':12});
  await p.goto(base+'mechanism/index.html'+hash(fresh));
  await p.click('[data-reading="75"]');
  await p.reload();
  await p.click('#reset');
  assert.deepEqual(current(p),fresh);
});

test('context loss and restoration cannot revive a previous design after a broken inspector link',async t=>{
  const p=await open(t,'mechanism/index.html'+hash(panel));
  assert.ok(await p.isEnabled('#export'));
  await p.goto(base+'mechanism/index.html#spec=x');
  await p.locator('#error:visible').waitFor();
  assert.ok(await p.isHidden('.workbench'));
  assert.ok(await p.isDisabled('#export'));
  await p.dispatchEvent('#canvas','webglcontextlost');
  await p.dispatchEvent('#canvas','webglcontextrestored');
  assert.ok(await p.isDisabled('#export'));
  assert.equal(await urlOf(p,'#compare'),base+'comparison.html');
  assert.ok((await p.locator('.back').evaluateAll(els=>els.map(a=>a.hash))).every(h=>!h));
  assert.match(await p.textContent('#error'),/design link is invalid/);
  await p.goBack();
  await p.locator('.workbench:visible').waitFor();
  assert.ok(await p.isEnabled('#export'));
  assert.deepEqual(JSON.parse(params(await urlOf(p,'#compare')).get('returnSpec')),panel);
});

test('exact readings reject out-of-range, fractional and blank edits while preset stops still work',async t=>{
  const p=await open(t,'mechanism/index.html');
  const before=current(p);
  for(const entry of ['150','33.5','-7','','33.00000000000001']){
    await p.fill('#number',entry);
    await p.press('#number','Enter');
    assert.deepEqual(current(p),before,entry);
    assert.ok(await p.isVisible('#error'));
    assert.match(await p.textContent('#error'),/0 to 100 in steps of 1/);
    assert.equal(await p.inputValue('#number'),'65');
    assert.deepEqual(I.fromHash(new URL(await urlOf(p,'.intro .back')).hash),before);
  }
  await p.fill('#number','43');
  await p.press('#number','Tab');
  assert.deepEqual(current(p),I.patch(before,{'gauge.reading':43}));
  assert.ok(await p.isHidden('#error'));
  await p.fill('#number','13');
  await p.press('#number','Escape');
  assert.equal(current(p).values['gauge.reading'],43);
  await p.click('[data-reading="100"]');
  assert.equal(current(p).values['gauge.reading'],100);
});

test('a redraw preserves an exact-reading draft but opening another design discards it',async t=>{
  const p=await open(t,'mechanism/index.html');
  await p.fill('#number','81');
  await p.setViewportSize({width:390,height:844});
  await p.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
  assert.equal(await p.inputValue('#number'),'81');
  await p.evaluate(next=>{location.hash=next},hash(panel));
  await p.waitForFunction(()=>document.getElementById('reading').value==='38');
  assert.equal(await p.inputValue('#number'),'38');
  await p.press('#number','Tab');
  assert.deepEqual(current(p),panel);
});
