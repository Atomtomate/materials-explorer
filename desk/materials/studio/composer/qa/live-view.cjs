'use strict';
// The live estimate is never a cached or exportable render. Check this from
// outside the editor by comparing public links, visible controls and pixels.
const assert=require('node:assert/strict');
const path=require('node:path');
const sharp=require('sharp');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const I=require('../../library/scenes/engine.js');
const S=require('../../library/runtime.js');
const dir=path.resolve(__dirname,'../../library');
const out=path.resolve(__dirname,'../.work/qa');
const route=spec=>new URL(I.link(spec),file(path.join(dir,'index.html'))).href;
const read=p=>I.fromHash(new URL(p.url()).hash);
const exact=p=>p.waitForFunction(()=>!document.querySelector('#current').dataset.live&&document.querySelector('#current img')?.naturalWidth>0);
const active=(p,id='current')=>p.waitForSelector('#'+id+'[data-live=ready] canvas');
const field=(p,k)=>p.locator('[id="edit-'+k+'"]');
const click=(p,action)=>p.locator('[data-action="'+action+'"]').first().click();
const photo=async(p,id='current')=>{
  await settle(p);
  const bytes=await p.locator('#'+id+' canvas').screenshot();
  const stats=await sharp(bytes).stats();
  assert.ok(stats.channels.some(c=>c.stdev>12),'scene looks blank');
  return sharp(bytes).resize(180,90).removeAlpha().raw().toBuffer();
};
const delta=(a,b)=>a.reduce((sum,n,i)=>sum+Math.abs(n-b[i]),0)/a.length;
const shot=async(p,name)=>{
  await settle(p);
  await p.screenshot({path:path.join(out,'live-scene-'+name+'.png')});
};
async function run(){
  const browser=await launch(),faults=[],packs=[];
  try{
    const context=await browser.newContext({offline:true,viewport:{width:1366,height:840}});
    context.on('weberror',e=>faults.push(e.error().message));
    context.on('request',req=>{
      const url=new URL(req.url());
      if(url.protocol==='http:'||url.protocol==='https:')faults.push(req.url());
      if(url.pathname.includes('/mechanism/'))packs.push(path.basename(url.pathname));
    });
    context.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')faults.push(req.url())});
    const p=await context.newPage();
    p.setDefaultTimeout(22000);
    p.on('console',message=>{if(message.text().startsWith('Live preview unavailable.'))console.warn(message.text())});
    const start=I.create();
    await p.goto(route(start));
    await exact(p);
    assert.deepEqual(packs,[],'no geometry should load for a rendered document');
    await click(p,'pin');
    await settle(p);
    const range=p.locator('[id="range-materials.wear"]');
    const box=await range.boundingBox();
    const drag=(x)=>p.mouse.move(box.x+box.width*x,box.y+box.height/2,{steps:5});
    await drag(.5);
    await p.mouse.down();
    await drag(.84);
    await active(p);
    await active(p,'baseline');
    assert.deepEqual(read(p),start,'drag wrote to the URL before committing');
    assert.equal(await p.isDisabled('[data-action="undo"]'),true);
    assert.deepEqual(packs.filter(n=>n.startsWith('host-mesh-')),['host-mesh-cuff.js']);
    const first=await photo(p);
    const pinned=await photo(p,'baseline');
    assert.ok(delta(first,pinned)>.1,'wear must affect the live preview');
    await drag(.27);
    const second=await photo(p);
    assert.ok(delta(first,second)>.1,'drag must redraw');
    await p.mouse.up();
    await active(p);
    assert.notEqual(read(p).values['materials.wear'],.5);
    assert.equal(S.preview(read(p)),null);
    assert.deepEqual(await p.locator('#baseline img').getAttribute('src'),S.preview(start));
    assert.ok(delta(await photo(p,'baseline'),pinned)<.1,'pinned side changed');
    assert.equal(await p.locator('#current img').count(),0);
    assert.match(await p.textContent('#status'),/Live estimate/);
    await shot(p,'pinned');
    await click(p,'undo');
    await exact(p);
    assert.deepEqual(read(p),start,'the whole drag must undo in one step');
    assert.equal(await p.locator('#stage canvas').count(),0);
    await click(p,'pin');
    // A held lamp drag also leaves the committed design untouched.
    await p.click('#tab-light');
    await settle(p);
    const wheel=p.locator('[data-wheel="light.azimuthDeg"]');
    const lamp=await wheel.boundingBox();
    await p.mouse.move(lamp.x+lamp.width*.7,lamp.y+lamp.height*.19);
    await p.mouse.down();
    await active(p);
    const light=await photo(p);
    assert.deepEqual(read(p),start);
    await p.mouse.move(lamp.x+lamp.width*.18,lamp.y+lamp.height*.7,{steps:5});
    assert.ok(delta(light,await photo(p))>.5,'azimuth must affect highlights');
    await p.mouse.up();
    await active(p);
    assert.notEqual(read(p).values['light.azimuthDeg'],null);
    assert.ok(await p.isDisabled('[data-action="expand"]'));
    await click(p,'render');
    assert.ok(await p.isDisabled('#render-form [type=submit]'));
    await click(p,'close');
    const custom=I.create({'gauge.reading':67,'materials.roughness':.46,'materials.leather':'forest','gauge.roughness':.13},['gauge.roughness']);
    for(const host of ['control','cabinet','cuff']){
      const doc=I.patch(custom,I.hostChanges(host));
      assert.equal(S.preview(doc),null);
      await p.goto(route(doc));
      await active(p);
      await photo(p);
      const alt=await p.locator('#current canvas').getAttribute('aria-label');
      assert.ok(alt.includes('67%')&&alt.includes(I.catalog.hosts.find(h=>h.id===host).name));
      assert.deepEqual(read(p),doc);
      await shot(p,host);
    }
    assert.equal(new Set(packs).size,packs.length,'a script was fetched twice');
    for(const size of [320,390,670,768,861,950,1024,1440]){
      await p.setViewportSize({width:size,height:780});
      await settle(p);
      const bad=await p.evaluate(()=>[document.documentElement,...document.querySelectorAll('#current,.under,.under button,.under .tools,.live-mark')]
        .filter(el=>el.clientWidth&&el.scrollWidth>el.clientWidth+1).map(el=>el.id||el.className||el.tagName));
      assert.deepEqual(bad,[],'overflow at '+size+' '+bad.join(','));
      const [width,height,max]=await p.locator('#current canvas').evaluate(el=>[el.width,el.height,el.clientWidth]);
      assert.equal(width,2*height);
      assert.ok(Math.abs(width-max)<=2);
      if(size===320)await shot(p,'phone');
    }
    await p.goto(route(I.patch(custom,{'gauge.label':'ÉTÉ'})));
    await p.waitForFunction(()=>document.querySelector('#current .live-mark').textContent.includes('caption omitted'));
    await p.goto(route(start));
    await exact(p);
    // Locks on inherited values must also protect the transient view.
    const fixed=I.create({},['gauge.wear']);
    await p.goto(route(fixed));
    await p.click('#tab-finish');
    await field(p,'materials.wear').fill('.67');
    await field(p,'materials.wear').press('Enter');
    await p.waitForSelector('#toast:not([hidden])');
    assert.deepEqual(read(p),fixed);
    await exact(p);
    const soft=await context.newPage();
    await soft.addInitScript(()=>{
      const previous=HTMLCanvasElement.prototype.getContext;
      HTMLCanvasElement.prototype.getContext=function(name,...args){
        return name==='webgl2'?null:previous.call(this,name,...args);
      };
    });
    await soft.goto(route(custom));
    await soft.waitForSelector('#current[data-live=unavailable] .blank');
    assert.equal(await soft.isVisible('#current .blank [data-action=service]'),true);
    assert.equal(await soft.isVisible('#current .targets'),false);
    assert.deepEqual(read(soft),custom);
    await soft.goto(route(start));
    await exact(soft);
    assert.deepEqual(faults,[]);
    console.log('Offline live preview passed for three hosts, matched comparison, transient drags, undo, lamps, captions, locks, GPU fallback, lazy loading, eight widths and output separation.');
  }finally{await browser.close()}
}
run().catch(e=>{console.error(e);process.exitCode=1});
