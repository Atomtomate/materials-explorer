'use strict';
// node composer/qa/editor-actions.cjs
// Real editor controls. File tests are offline, HTTP tests intercept the job API.
const {before,after,test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const {launch,file}=require('../../../../../tools/browser.cjs');
const C=require('../design.js');
const {engine:I,studio:S}=require('../../library/editor.js');
const P=require('../../library/placement/engine.js');
const local=file(path.resolve(__dirname,'../../index.html'));
const storageKey=C.catalog.model+'.recipes';
let browser,server;
before(async()=>{browser=await launch()});
after(async()=>{
  await browser?.close();
  server?.closeAllConnections();
  server?.close();
});

async function session(t,http=false){
  if(http&&!server)server=await require('../server.cjs').listen({port:0});
  const home=http?'http://127.0.0.1:'+server.address().port+'/desk/materials/studio/index.html':local;
  const ctx=await browser.newContext({offline:!http,viewport:{width:1440,height:900},reducedMotion:'reduce'});
  const faults=[],requests=[];
  t.after(async()=>{await ctx.close();assert.deepEqual(faults,[])});
  ctx.setDefaultTimeout(15000);
  ctx.on('weberror',e=>faults.push(e.error().message));
  await ctx.route(/^https?:/,route=>{
    const request=route.request(),url=new URL(request.url());
    if(url.origin!==new URL(home).origin){faults.push(url.href);return route.abort()}
    if(url.pathname==='/api/studio/health')return route.fulfill({json:{renderer:{stage:'idle',ready:false}}});
    if(url.pathname==='/api/studio'){
      requests.push(request.postDataJSON());
      return route.fulfill({json:{error:{message:'Request captured'}}});
    }
    return route.continue();
  });
  return {ctx,requests,url:route=>new URL(route,home).href};
}

const stored=p=>p.evaluate(key=>JSON.parse(localStorage.getItem(key)),storageKey);
async function nameRecipe(p,name){
  await p.click('#assembly [data-action=save]');
  await p.fill('#save-form [name=name]',name);
}
async function save(p,name){
  await nameRecipe(p,name);
  await p.click('#save-form [type=submit]');
  await p.locator('#panel').waitFor({state:'hidden'});
}
async function remove(p,id){
  p.once('dialog',d=>d.accept());
  const button=p.locator('#results [data-action=remove][data-id="'+id+'"]');
  await button.click();
  await button.waitFor({state:'detached'});
}

test('a stale Cabinet tab merges additions and deletes only the selected recipe without Web Locks',async t=>{
  const {ctx,url}=await session(t);
  const a=await ctx.newPage(),b=await ctx.newPage();
  // Simulate a browser with no lock manager and delayed storage events.
  await ctx.addInitScript(()=>{
    Object.defineProperty(navigator,'locks',{value:undefined});
    addEventListener('storage',e=>e.stopImmediatePropagation(),true);
  });
  const home=url('index.html');
  await a.goto(home);
  await save(a,'Original');
  const [original]=await stored(a);
  await b.goto(home);
  await save(a,'Alpha');
  await save(b,'Beta');
  const [beta,alpha,last]=await stored(b);
  assert.equal(beta.name,'Beta');
  assert.equal(alpha.name,'Alpha');
  assert.deepEqual(last,original);
  await a.click('[data-action=recipes]');
  await remove(a,'original');
  assert.deepEqual(await stored(a),[beta,alpha]);
  await save(b,'Gamma');
  assert.deepEqual((await stored(b)).map(r=>r.name),['Gamma','Beta','Alpha']);
  await a.reload();
  assert.deepEqual(await a.locator('#recipes button span').allTextContents(),['Gamma','Beta','Alpha']);
});

test('parallel Cabinet saves keep both recipes, reject duplicate names and update another open list',async t=>{
  const {ctx,url}=await session(t,true);
  const a=await ctx.newPage(),b=await ctx.newPage();
  await Promise.all([a,b].map(p=>p.goto(url('index.html'))));
  await Promise.all([save(a,'Alpha'),save(b,'Beta')]);
  const list=await stored(a);
  assert.deepEqual(list.map(r=>r.id).sort(),['alpha','beta']);
  await a.click('[data-action=recipes]');
  await a.fill('#search','beta');
  await a.locator('#results [data-id=beta]').first().waitFor();
  await nameRecipe(b,'ALPHA!');
  await b.click('#save-form [type=submit]');
  await b.locator('#toast').filter({hasText:'already in use'}).waitFor();
  assert.deepEqual(await stored(b),list);
  await b.keyboard.press('Escape');
  await b.click('[data-action=recipes]');
  await remove(b,'beta');
  await a.locator('#results [data-id=beta]').first().waitFor({state:'detached'});
  assert.equal(await a.inputValue('#search'),'beta');
  assert.deepEqual((await stored(a)).map(r=>r.id),['alpha']);
});

test('Cabinet preserves unfamiliar records, unreadable storage and replacements with the same name',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  await p.goto(url('index.html'));
  const store=raw=>p.evaluate(([key,raw])=>localStorage.setItem(key,raw),[storageKey,raw]);
  const unfamiliar={model:C.catalog.model,name:'Future',changes:{other:true}};
  const old=C.recipe('Original',{'scene.view':'dial'});
  await store(JSON.stringify([unfamiliar,old]));
  await p.reload();
  await save(p,'New');
  const [fresh,...others]=await stored(p);
  assert.deepEqual(others,[unfamiliar,old]);
  await p.click('[data-action=recipes]');
  const replacement=C.recipe('Original',{'scene.view':'left'});
  const next=[fresh,unfamiliar,replacement];
  await store(JSON.stringify(next));
  p.once('dialog',d=>d.accept());
  await p.click('#results [data-action=remove][data-id=original]');
  await p.locator('#toast').filter({hasText:'changed in another tab'}).waitFor();
  assert.deepEqual(await stored(p),next);
  await p.keyboard.press('Escape');
  const broken='[{"model":';
  await store(broken);
  await nameRecipe(p,'One more');
  await p.click('#save-form [type=submit]');
  await p.locator('#toast').filter({hasText:'Could not read'}).waitFor();
  assert.equal(await p.evaluate(key=>localStorage.getItem(key),storageKey),broken);
});

const instrument=spec=>'library/'+I.link(spec);
const current=(p,engine=I)=>engine.fromHash(new URL(p.url()).hash);
const exact=(p,key)=>p.locator('[id="edit-'+key+'"]');
test('Enter leaves inherited numbers intact, a real edit still overrides',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  const start=I.create({'scene.host':'station'});
  await p.goto(url(instrument(start)));
  await p.click('#overrides summary');
  await exact(p,'gauge.wear').press('Enter');
  await p.click('#tab-signal');
  await exact(p,'lamp.roughness').press('Enter');
  await p.click('#tab-light');
  const power=exact(p,'light.power');
  await power.press('Enter');
  assert.deepEqual(current(p),start);
  assert.equal(await p.locator('[data-action=undo]').isDisabled(),true);
  await p.click('[id="choice-environment.id-platform"]');
  const changed=I.patch(start,{'environment.id':'platform'});
  assert.deepEqual(current(p),changed);
  assert.equal(Number(await power.inputValue()),I.resolve(changed).values['light.power']);
  await power.fill('1');
  await power.press('Enter');
  assert.deepEqual(current(p),I.patch(changed,{'light.power':1}));
});

test('Reset keeps direct and inherited locks, changing only the free fields in one undo step',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  for(const host of ['cuff','station']){
    const locks=['materials.roughness',host==='station'?'lamp.alloy':'gauge.alloy'];
    const start=I.create({'scene.host':host,'materials.alloy':'copper','materials.wear':0.8,
      'materials.roughness':0.35,'gauge.wear':0.15},locks);
    await p.goto(url(instrument(start)));
    await p.click('#fields [data-action=reset]');
    assert.deepEqual(current(p),I.patch(start,{'materials.wear':0.5,'gauge.wear':null}));
    await p.click('[data-action=undo]');
    assert.deepEqual(current(p),start);
  }
});

test('slider focus allows Undo and Redo for a whole drag on both editors',async t=>{
  const {ctx,url}=await session(t);
  for(const [engine,start,slider] of [
    [I,I.create(),'[id="range-materials.wear"]'],
    [I,I.create({'scene.host':'station'}),'[id="range-materials.wear"]'],
    [C,C.create(),'[data-slider="scene.yawDeg"]']
  ]){
    const p=await ctx.newPage();
    await p.goto(url(engine===I?instrument(start):C.link(start)));
    const input=p.locator(slider);
    await input.hover();
    const {x,y,width,height}=await input.boundingBox();
    await p.mouse.down();
    await p.mouse.move(x+width*0.85,y+height/2,{steps:5});
    await p.mouse.up();
    await p.locator('[data-action=undo]:enabled').waitFor();
    const dragged=current(p,engine);
    assert.notDeepEqual(dragged,start);
    assert.ok(await input.evaluate(el=>el===document.activeElement));
    await p.keyboard.press('Control+z');
    await p.locator('[data-action=redo]:enabled').waitFor();
    assert.deepEqual(current(p,engine),start);
    await p.keyboard.press('Control+Shift+z');
    await p.locator('[data-action=redo]:disabled').waitFor();
    assert.deepEqual(current(p,engine),dragged);
    await p.keyboard.press('Control+z');
    await p.locator('[data-action=redo]:enabled').waitFor();
    await p.keyboard.press('Control+y');
    await p.locator('[data-action=redo]:disabled').waitFor();
    assert.deepEqual(current(p,engine),dragged);
    await p.close();
  }
});

test('Final defaults to the saved host width in Render and Export and permits a custom size',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  for(const host of ['cuff','control','station','cabinet']){
    const spec=I.create({'scene.host':host});
    await p.goto(url(instrument(spec)));
    await p.locator('#hosts [data-value='+host+'][aria-pressed=true]').waitFor();
    for(const action of ['render','export']){
      await p.click('[data-action='+action+']');
      const quality=p.locator('#render-form [name=quality]'),width=p.locator('#render-form [name=width]');
      await quality.selectOption('final');
      assert.equal(Number(await width.inputValue()),S.settings({quality:'final'},spec).width);
      await width.selectOption('1600');
      assert.equal(await width.inputValue(),'1600');
      await quality.selectOption('preview');
      assert.equal(Number(await width.inputValue()),S.settings({quality:'preview'},spec).width);
      await p.keyboard.press('Escape');
    }
  }
});

test('export sends a locked current view with no additional views or renderer',async t=>{
  const {ctx,url,requests}=await session(t,true);
  const p=await ctx.newPage();
  for(const [engine,spec] of [
    [I,I.create({},['scene.view'])],
    [I,I.create({'scene.host':'station'},['scene.view'])],
    [C,C.create({},['scene.view'])]
  ]){
    await p.goto(url(engine===I?instrument(spec):C.link(spec)));
    await p.click('[data-action=export]');
    const form=p.locator(engine===I?'#render-form':'#export-form');
    await form.locator('[name=quality]').selectOption('preview');
    assert.equal(await form.locator('[name=view]:enabled').count(),1);
    assert.equal(await form.locator('[name=view]:checked').inputValue(),spec.values['scene.view']);
    if(engine===I)assert.ok(await p.locator('#panel-alert').isHidden());
    await form.locator('[type=submit]').click();
    await p.locator('#toast').filter({hasText:'Request captured'}).waitFor();
    assert.deepEqual(requests.splice(0),[{method:'export',params:{spec,
      options:{quality:'preview',width:900,views:[spec.values['scene.view']]}}}]);
  }
});

const cabinet=C.create({'materials.hardware.alloy':'copper','handles.left.angleDeg':35},['scene.lighting']);
const panel=I.create({'scene.host':'station','lamp.lens':'green','gauge.reading':25},['gauge.reading','lamp.lens']);

async function checkContinuation(p,engine,expected){
  await p.click(engine===P?'#placement-render':'#status');
  const dialog=p.locator('#renderer-setup');
  const target=new URL(await dialog.getByRole('link',{name:'Continue with this design'}).getAttribute('href'));
  assert.ok(await dialog.evaluate(el=>el.contains(document.activeElement)));
  assert.deepEqual(current(p,engine),expected);
  assert.equal(target.origin,'http://127.0.0.1:47321');
  const help=await dialog.locator('p').innerText();
  assert.ok(help.includes(target.host));
  assert.match(help,/save .*JSON.*open the file/i);
  assert.equal(target.pathname,'/desk/materials/studio/'+(engine===C?'':'library/')+'index.html');
  assert.deepEqual(engine.fromHash(target.hash),expected);
  await dialog.getByRole('button',{name:'Close'}).click();
}

test('offline renderer link follows Cabinet lettering edits',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  await p.goto(url(C.link(cabinet)));
  await checkContinuation(p,C,cabinet);
  await p.click('#tree [data-action=select][data-id=plaque]');
  await p.fill('input[data-key="plaque.label"]','Panel + 4');
  await checkContinuation(p,C,C.patch(cabinet,{'plaque.label':'Panel + 4'}));
});

test('offline renderer link follows Instrument edits and placement activation',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  const start=I.create({'gauge.reading':38},['gauge.wear']);
  await p.goto(url(instrument(start)));
  await checkContinuation(p,I,start);
  await p.click('#tab-dial');
  await exact(p,'gauge.reading').fill('21');
  const changed=I.patch(start,{'gauge.reading':21});
  await checkContinuation(p,I,changed);
  await p.click('#place');
  await checkContinuation(p,P,P.create(changed));
});

test('offline renderer link follows placement camera changes and return to Instrument',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  const placed=P.create(panel,{support:'rail',camera:'raised',light:'platform'});
  await p.goto(url('library/'+P.link(placed)));
  await checkContinuation(p,P,placed);
  await p.click('[data-placement=camera][data-choice=front]');
  await checkContinuation(p,P,P.patch(placed,{camera:'front'}));
  await p.click('#placement-back');
  await checkContinuation(p,I,panel);
});

test('Cabinet clears a refused file so the same filename can be imported after correction',async t=>{
  const {ctx,url}=await session(t);
  const page=await ctx.newPage();
  await page.goto(url(C.link(cabinet)));
  await page.click('[data-action=import]');
  const saved=C.patch(cabinet,{'plaque.label':'Étoile'});
  const upload=encoding=>page.setInputFiles('#file',{name:'cabinet.json',mimeType:'application/json',
    buffer:Buffer.from(JSON.stringify(saved),encoding)});
  await upload('latin1');
  await page.locator('#toast').filter({hasText:'UTF-8'}).waitFor();
  assert.equal(await page.inputValue('#file'),'');
  assert.deepEqual(current(page,C),cabinet);
  await upload('utf8');
  await page.locator('#panel').waitFor({state:'hidden'});
  assert.deepEqual(current(page,C),saved);
});

async function switchTo(p,editor){
  await p.click('#mx-picker button');
  await p.click('#mx-choices [data-editor='+editor+']');
  await p.locator(editor==='cabinet'?'#recipes button':'#fields button').first().waitFor({state:'attached'});
}
async function browse(p){
  await p.click('header [data-browse]');
  await p.locator('#query').waitFor();
}

async function checkReturn(p,engine,expected){
  await browse(p);
  const origin=new URLSearchParams(new URL(p.url()).hash.slice(1)).get('returnSpec');
  const key=engine===C?'cabinet':'instrument';
  const saved=await p.evaluate(k=>sessionStorage.getItem('nocturne.last.'+k),key);
  assert.deepEqual(engine.fromHash(saved),expected);
  assert.deepEqual(JSON.parse(origin),expected);
  await p.click('#resume');
  await p.waitForURL(u=>u.hash.startsWith(engine===P?'#placement=':'#spec='));
  assert.deepEqual(current(p,engine),expected);
}

test('a direct click on Library commits the focused placement or instrument field before leaving',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  const station=I.create({'scene.host':'station','gauge.reading':38,'lamp.lens':'green'},['lamp.lens','gauge.wear']);
  const placed=P.create(station,{camera:'raised',light:'platform',lateralMm:2});
  await p.goto(url('library/'+P.link(placed)));
  await p.fill('#placement-x','6');
  await checkReturn(p,P,P.patch(placed,{lateralMm:6}));
  await p.click('#placement-back');
  await p.click('#tab-dial');
  await exact(p,'gauge.reading').fill('21');
  await checkReturn(p,I,I.patch(station,{'gauge.reading':21}));
  await p.locator('#tab-dial[aria-selected=true]').waitFor();
});

test('a direct click after typing carries Cabinet lettering and newly placed readings into Library',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  await p.goto(url(C.link(cabinet)));
  await p.click('#tree [data-action=select][data-id=plaque]');
  await p.fill('input[data-key="plaque.label"]','Panel + 4');
  await checkReturn(p,C,C.patch(cabinet,{'plaque.label':'Panel + 4'}));
  assert.equal(await p.inputValue('#components'),'plaque');
  await switchTo(p,'instrument');
  const cuff=current(p);
  await p.click('#tab-dial');
  await exact(p,'gauge.reading').fill('41');
  await p.click('#place');
  await checkReturn(p,P,P.create(I.patch(cuff,{'gauge.reading':41})));
});

for(const http of [false,true])test('Library remembers both editors and preserves explicit returns on '+(http?'loopback':'disk'),async t=>{
  const {ctx,url}=await session(t,http);
  const p=await ctx.newPage();
  await p.goto(url(C.link(cabinet)));
  await switchTo(p,'instrument');
  await p.goto(url(instrument(panel)));
  await p.click('#tab-signal');
  await browse(p);
  await switchTo(p,'cabinet');
  await p.locator('#components').waitFor({state:'attached'});
  assert.deepEqual(current(p,C),cabinet);
  await switchTo(p,'instrument');
  assert.deepEqual(current(p),panel);
  await switchTo(p,'cabinet');
  await p.click('#tree [data-action=select][data-id=plaque]');
  await browse(p);
  await switchTo(p,'instrument');
  await p.locator('#tab-signal').waitFor();
  assert.deepEqual(current(p),panel);
  // An explicit returnSpec wins over tab state, even after history traversal.
  const other=I.create({'gauge.reading':42},['gauge.reading']);
  const direct=url('library/browse.html#'+new URLSearchParams({returnSpec:JSON.stringify(other),focus:'dial'}));
  await p.goto(direct);
  await p.click('#list [data-id="nocturne.lamp@1"]');
  await p.goBack();
  await switchTo(p,'instrument');
  await p.locator('#tab-dial[aria-selected=true]').waitFor();
  assert.deepEqual(current(p),other);
  await p.goto(url('library/index.html'));
  await p.waitForURL(u=>u.hash.startsWith('#spec='));
  assert.deepEqual(current(p),I.create());
});

test('a placed Station survives the editor switch, the Library switch and Return to design',async t=>{
  const {ctx,url}=await session(t);
  const p=await ctx.newPage();
  const placed=P.create(panel,{support:'rail',camera:'raised',light:'platform'});
  await p.goto(url(instrument(panel)));
  await p.click('#tab-signal');
  await p.click('#place');
  for(const field of ['support','camera','light'])
    await p.click('[data-placement='+field+'][data-choice='+placed[field]+']');
  assert.deepEqual(current(p,P),placed);
  await switchTo(p,'cabinet');
  await switchTo(p,'instrument');
  assert.deepEqual(current(p,P),placed);
  await browse(p);
  await switchTo(p,'cabinet');
  await switchTo(p,'instrument');
  assert.deepEqual(current(p,P),placed);
  await p.click('[data-placement=camera][data-choice=front]');
  const moved=P.patch(placed,{camera:'front'});
  await browse(p);
  await p.reload();
  await p.click('#resume');
  await p.locator('#placement-back').waitFor();
  assert.deepEqual(current(p,P),moved);
  await p.click('#placement-back');
  assert.deepEqual(current(p),panel);
});

test('a placement can return without session storage and invalid return documents are rejected',async t=>{
  const {ctx,url}=await session(t);
  await ctx.addInitScript(()=>Object.defineProperty(window,'sessionStorage',{get(){throw new Error('Storage disabled')}}));
  const p=await ctx.newPage();
  const placed=P.create(I.create({'gauge.reading':25},['gauge.reading']),{camera:'low',light:'right',lateralMm:6});
  await p.goto(url('library/'+P.link(placed)));
  await browse(p);
  await switchTo(p,'instrument');
  await p.locator('#placement-back').waitFor();
  assert.deepEqual(current(p,P),placed);
  const invalid={...placed,support:'rail'};
  await p.goto(url('library/browse.html#'+new URLSearchParams({returnSpec:JSON.stringify(invalid)})));
  await p.locator('#message').filter({hasText:'return design was invalid'}).waitFor();
  assert.ok(await p.locator('#resume').isHidden());
  assert.equal(await p.locator('#instrument').evaluate(a=>a.hash),'');
});
