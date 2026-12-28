'use strict';
// node composer/qa/room-atelier.cjs [--fixture p9 [--with-studies]]
// The optional fixture serves a local preview and its own prints in memory.
// Set STAR_GLASS_CACHE to the render cache used by the Atelier builder.
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const R=require('../../scenes/inventory/register.js');
const M=require('../../scenes/model.js');
const studio=path.resolve(__dirname,'../..');
const inventory=path.join(studio,'scenes/inventory');
const option=process.argv.indexOf('--fixture');
const fixture=option<0?'':process.argv[option+1]||'p9';
assert(!fixture||/^[a-z0-9_-]+$/i.test(fixture));
const studyFixture=process.argv.includes('--with-studies');
assert(!studyFixture||fixture,'Use a fixture to simulate unpublished studies.');
const studies=studyFixture||!!R.reviews.edition;
const pack=fixture?path.join(studio,'.work/observatory-supervision/atelier-audit',fixture):path.join(inventory,'staged');
const stage=require(path.join(pack,'room.js'));
const url=fixture?'http://room-qa.invalid/desk/materials/studio/scenes/inventory/index.html':file(path.join(inventory,'index.html'));
const hash=p=>new URLSearchParams(new URL(p.url()).hash.slice(1));
const item=id=>stage.rows.find(r=>r.id===id);
const part=name=>stage.items.find(n=>n.name===name);

async function serve(context){
  const root=path.resolve(studio,'../../..');
  const cache=process.env.STAR_GLASS_CACHE||path.join(studio,'.work/star-glass');
  const frames=path.join(cache,'prints',fixture,'final');
  await fs.access(path.join(frames,'0615-off.webp'));
  await context.route('http://room-qa.invalid/**',async route=>{
    const {pathname}=new URL(route.request().url());
    // Only the explicit layout exercise reuses first light for the unpublished
    // study room. The Atelier images, objects and picker are always its own.
    if(studyFixture&&pathname.endsWith('/inventory/data.js')){
      const source=await fs.readFile(path.join(inventory,'data.js'),'utf8');
      const targets=require('../../scenes/edition/inspection/targets.json');
      const {geometrySHA256}=require('../../scenes/inventory/revised.js');
      return route.fulfill({contentType:'text/javascript',body:source+
        '\nStarGlassData.reviews.edition='+JSON.stringify({geometrySHA256})+';'+
        'StarGlassData.zoom='+JSON.stringify(targets)+';'});
    }
    if(studyFixture&&pathname.endsWith('/edition/frames/0615-off.webp')){
      return route.fulfill({path:path.join(inventory,'../frames/0615-off.webp')});
    }
    const preview=pathname.match(/\/inventory\/staged\/(room\.js|(?:parts|objects)\.csv)$/);
    if(preview)return route.fulfill({path:path.join(pack,preview[1])});
    const frame=pathname.match(/\/scenes\/atelier\/(\d{4}-(?:off|on)\.webp)$/);
    if(frame)return route.fulfill({path:path.join(frames,frame[1])});
    assert(/^\/(?:desk\/(?:materials\/studio\/(?:scenes\/|workspace\.js$)|fonts\.css|navigation\.(?:css|js)$)|assets\/fonts\/)/.test(pathname),pathname);
    await route.fulfill({path:path.join(root,pathname)});
  });
}
async function ready(p,edition,frame='0615-off'){
  await p.waitForFunction(([edition,frame])=>{
    const image=document.getElementById('scene');
    const folder=edition==='atelier'?'atelier':'frames';
    return document.querySelector('[data-edition][aria-pressed=true]')?.dataset.edition===edition&&
      !document.querySelector('#expand').disabled&&image.complete&&image.naturalWidth===1664&&
      image.currentSrc.endsWith('/'+folder+'/'+frame+'.webp');
  },[edition,frame]);
  assert.equal(hash(p).get('edition'),edition);
}
async function inspect(p,id,extra={}){
  await p.goto(url+'#'+new URLSearchParams({item:id,edition:'atelier',...extra}));
  await ready(p,'atelier');
  await p.waitForFunction(name=>document.getElementById('item-name').textContent===name,extra.part||item(id).name);
  for(const s of ['#methods','#inspect-detail','#visual-score','#revised-frame','#compare'])
    assert(await p.isHidden(s),s+' leaked from the study room');
  const study=R.study(R.get(id)?.study);
  assert.equal(await p.isVisible('#study-link'),!!study);
  if(study){
    const link=new URL(await p.getAttribute('#study-link','href'),url);
    assert(link.pathname.endsWith('/studies/'+study.path+'/index.html'));
    assert.equal(link.searchParams.get('register'),new URL(p.url()).hash.slice(1));
    assert.match(await p.textContent('#study-link'),/Related study/);
  }
}
async function csv(p,mode){
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#download')]);
  assert.equal(download.suggestedFilename(),'star-glass-atelier-'+mode+'.csv');
  const lines=s=>s.trim().split(/\r?\n/).sort();
  const expected=lines(await fs.readFile(path.join(pack,mode+'.csv'),'utf8'));
  const actual=lines(await fs.readFile(await download.path(),'utf8'));
  assert.equal(actual.length,expected.length);
  for(let i=0;i<actual.length;i++)assert.equal(actual[i],expected[i],mode+' CSV '+i);
}
async function pick(p,node,large=false){
  const [x,y]=node.sample;
  const image=p.locator(large?'#large-original':'#scene');
  if(large)await p.locator('#large-viewport').evaluate((e,[x,y])=>{
    e.scrollLeft=x*e.scrollWidth-e.clientWidth/2;
    e.scrollTop=y*e.scrollHeight-e.clientHeight/2;
  },[x,y]);
  else await image.scrollIntoViewIfNeeded();
  const box=await image.boundingBox();
  const left=Math.round(box.x+x*box.width),top=Math.round(box.y+y*box.height);
  const target=stage.pick((left-box.x)/box.width,(top-box.y)/box.height);
  assert(target,'Expected a surface at '+node.name);
  await p.mouse.click(left,top);
  assert.equal(await p.textContent('#item-name'),target);
  assert.equal(hash(p).get('part'),target);
  assert.equal(hash(p).get('item'),part(target).owner);
}
async function checks(p,mood){
  await inspect(p,'crossing-armilla');
  assert(await p.isHidden('#metrics'));
  await p.click('#row-link');
  const missing=p.locator('#results tr.current');
  assert.equal(await missing.locator('.tag').textContent(),'Absent');
  assert.deepEqual(await missing.locator('td[data-label]').allTextContents(),['—','—','—']);
  await p.click('#more');
  assert(!/procedural|Latest assessment/.test(await p.textContent('#body')));
  assert.equal(await p.locator('#body [data-part]').count(),0);
  await p.keyboard.press('Escape');
  await p.click('#more');
  await inspect(p,'atlas-edges');
  assert(await p.isHidden('#detail'),'a previous part list survived a new link');
  for(const id of ['atlas-edges','strip-charts']){
    await inspect(p,id);
    await p.click('#more');
    const row=item(id),names=[...row.parts,...row.sharedWith];
    assert.deepEqual(await p.locator('#body [data-part]').allTextContents(),names);
    await p.locator('#body [data-part]').last().click();
    assert.equal(hash(p).get('part'),names.at(-1));
    assert.equal(hash(p).get('item'),part(names.at(-1)).owner);
  }
  await inspect(p,'atelier-trunk');
  await p.fill('#query','Travel trunk');
  await p.selectOption('#section',item('atelier-trunk').group);
  await p.locator('#results tr[data-id=atelier-trunk] button').click();
  await p.click('[data-edition=original]');
  await ready(p,'original');
  assert.equal(hash(p).get('item'),'star-glass');
  assert.match(await p.textContent('#status'),/has no counterpart in Original/);
  assert.equal(await p.inputValue('#section'),'');
  assert.equal(await p.getAttribute('.full-csv','href'),'objects.csv');
  assert.equal(await p.getAttribute('#parts-csv','href'),'parts.csv');
  assert(await p.isHidden('#atelier-note'));
  for(const id of ['star-glass','atlas','reading-lamp']){
    await inspect(p,id,{zoom:'6',method:'room',subject:id});
    assert(await p.isHidden('#zoom'));
    assert(!hash(p).has('zoom')&&!hash(p).has('method'));
    await p.focus('#study-room');
    await p.keyboard.press('Enter');
    await ready(p,studies?'studies':'original');
    assert.equal(await p.textContent('#item-name'),R.get(id).name);
    assert(await p.isVisible('#methods'));
    if(studyFixture)assert(await p.isVisible('#inspect-detail'));
    await p.click('[data-edition=atelier]');
    await ready(p,'atelier');
    assert.equal(await p.textContent('#item-name'),item(id).name);
    assert(await p.isHidden('#methods'));
  }
  const activeStageURL=p.url();
  await p.goto(url+'#item=atlas');
  await ready(p,studies?'studies':'original');
  assert.equal(await p.textContent('#item-name'),R.get('atlas').name);
  await p.goto(activeStageURL);
  await ready(p,'atelier');
  for(const extra of [{edition:'original'},{part:'Sheet'},{method:'unavailable'},{zoom:'1'}]){
    await p.goto(url+'#'+new URLSearchParams({item:'atlas',mood,...extra}));
    await ready(p,'original');
    assert.equal(await p.textContent('#item-name'),extra.part||R.get('atlas').name);
    if(extra.part)assert.equal(hash(p).get('part'),extra.part);
    if(studyFixture&&extra.zoom)assert(await p.isVisible('#zoom'));
    if(await p.isVisible('#zoom'))await p.keyboard.press('Escape');
    await p.click('[data-edition=atelier]');
    await ready(p,'atelier');
    assert(!hash(p).has('part'));
    assert.equal(hash(p).get('mood'),String(mood));
  }
  await inspect(p,'atlas',{part:'Atlas · Verso'});
  const target=studies?'split':'original';
  await p.click('[data-edition='+target+']');
  await ready(p,target);
  assert.equal(hash(p).get('item'),'atlas');
  assert(!hash(p).has('part'));
  if(studies){
    assert(await p.isVisible('#compare'));
    await p.press('#divider','ArrowRight');
    assert.equal(hash(p).get('cut'),'51');
  }
  await p.click('[data-edition=atelier]');
  await ready(p,'atelier');
  assert(await p.isHidden('#compare'));
  assert.equal(await p.locator('#mask').evaluate(canvas=>canvas.getContext('2d')
    .getImageData(0,0,canvas.width,canvas.height).data.some(Boolean)),false);
  console.log('Checked absent and shared roles, search, added objects, linked studies and camera transitions.'+
    (studyFixture?' Revised and zoom controls used an unpublished layout fixture.':''));
  for(const row of M.entries){
    for(const lamp of ['off','on']){
      const key=M.resolve(M.create(row.time,lamp)).frame;
      await p.selectOption('#time',row.time);
      await p.selectOption('#lamp',lamp);
      await ready(p,'atelier',key);
    }
  }
  console.log('Verified all '+(M.entries.length*2)+' Atelier frames '+(fixture?'in preview '+fixture:'offline')+'.');
}
async function run(){
  if(!stage){
    console.log('Atelier has no published picker. Use --fixture NAME for the offline preview.');
    return;
  }
  const browser=await launch();
  try{
    const context=await browser.newContext({offline:true,viewport:{width:1440,height:1040},reducedMotion:'reduce'});
    if(fixture)await serve(context);
    const p=await context.newPage(),errors=[];
    p.on('pageerror',err=>errors.push(err.message));
    p.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url());});
    const mood=new URLSearchParams({time:'06:15',lamp:'off',lock:'lamp',view:'atlas',ref:'19:45,auto',match:'paintings',cut:'31'});
    await p.goto(url+'#'+new URLSearchParams({item:'atlas',mood,edition:'atelier'}));
    await ready(p,'atelier');
    assert(await p.isDisabled('#lamp'));
    assert.equal(await p.textContent('#item-name'),item('atlas').name);
    assert.match(await p.textContent('#counts'),new RegExp('^'+stage.rows.length+' entries'));
    assert(await p.isVisible('#atelier-note'));
    assert.equal(await p.getAttribute('.full-csv','href'),'staged/objects.csv');
    assert.equal(await p.getAttribute('#parts-csv','href'),'staged/parts.csv');
    assert(await p.isHidden('#verified-csv'));
    await p.selectOption('#time','21:00');
    await ready(p,'atelier','2100-off');
    const incoming=new URLSearchParams(mood);
    incoming.set('time','21:00');
    for(const link of ['#room','#mood']){
      const target=new URL(await p.getAttribute(link,'href'),p.url());
      assert.deepEqual(Object.fromEntries(new URLSearchParams(target.hash.slice(1))),Object.fromEntries(incoming));
    }
    await p.selectOption('#time','06:15');
    await ready(p,'atelier');
    for(const width of [320,390,768,1024,1440]){
      await p.setViewportSize({width,height:980});
      await settle(p); // Measure after the context bar has fitted its controls to the new width.
      assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),'overflow at '+width);
      assert(await p.locator('#edition .mode').evaluate(el=>el.scrollWidth<=el.clientWidth+1),'clipped selector at '+width);
      await p.click('.pin[data-item=star-glass]');
      assert.equal(await p.textContent('#item-name'),item('star-glass').name);
      await p.click('.switcher [data-item=atlas]');
    }
    await csv(p,'objects');
    await p.click('[data-mode=parts]');
    await csv(p,'parts');
    await pick(p,part('Atlas · Verso'));
    await p.click('#more');
    for(const key of ['sheet.left','print','Atlas · Star Glass','"edition":"atelier"'])
      assert((await p.textContent('#body')).includes(key),key);
    await p.keyboard.press('Escape');
    await p.click('#expand');
    assert(await p.isHidden('#large-revised'));
    assert((await p.getAttribute('#full-frame','href')).endsWith('/atelier/0615-off.webp'));
    await p.click('#actual');
    await pick(p,part('Delphinium transfer'),true);
    await p.keyboard.press('Escape');
    await p.click('#row-link');
    assert.equal(await p.getAttribute('#results tr.current','data-part'),hash(p).get('part'));
    await p.reload();
    await ready(p,'atelier');
    assert.equal(await p.textContent('#item-name'),hash(p).get('part'));
    console.log('Checked staged selection, locks, 5 widths, picker, native size, exact parts and both CSVs.');
    await checks(p,mood);
    assert.deepEqual(errors,[]);
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
