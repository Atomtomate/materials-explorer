'use strict';
// An incomplete offline copy must still let a reader leave a study and
// return to the exact scene or object. Exercise the missing-file path even
// when every asset is present in the checkout.
const assert=require('node:assert/strict');
const {launch,navigationLink,settle}=require('../../../../../tools/browser.cjs');
const {sections}=require('../../../../navigation.js');
const {listen}=require('../server.cjs');
const routes=new Map(Object.values(sections).flatMap(([,items])=>items.map(([id,,file])=>[id,file])));

async function exercise(browser,base,width){
  const p=await browser.newPage({viewport:{width,height:844},reducedMotion:'reduce'});
  const errors=[];
  p.on('pageerror',err=>errors.push(err.stack||err.message));
  const blocked=[
    '**/reading_lamp/examples/reflector/data.js',
    '**/reading_lamp/evidence/fitting/*.webp','**/tide_gate/dust/blind/*.webp',
    '**/tide_gate/air/reach/readings.js','**/tide_gate/sky/followup/plates/*.webp'
  ];
  for(const mask of blocked)await p.route(mask,r=>r.abort());
  const url=id=>base+routes.get(id);
  const at=async id=>{
    await p.waitForURL(u=>u.pathname===new URL(url(id)).pathname);
    await p.waitForSelector('#mx-header');
    await settle(p);
    assert.equal(await p.getAttribute('html','data-mx-page'),id);
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),id+' @ '+width);
  };
  const open=async(id,state='')=>{
    await p.goto(url(id)+(state?'?register='+encodeURIComponent(state):''));
    await at(id);
  };
  const go=async id=>{
    const a=await navigationLink(p,'#mx-sections [data-mx-to="'+id+'"]');
    await a.click();
    await at(id);
  };
  try{
    const room='item=reading-lamp&edition=original&time=19:15&lamp=off&filter=revise';
    await open('reflector',room);
    assert(await p.locator('#no-comparison').isVisible());
    await p.click('#no-comparison a');
    await at('lamp');
    assert.equal(new URL(p.url()).searchParams.get('register'),room);
    assert.match(new URL(p.url()).hash,/view=shade/);
    await go('fitting');
    await p.waitForSelector('#places .missing-print');
    assert.equal(new URL(p.url()).searchParams.get('register'),room);
    await go('roomObjects');
    const selection=new URLSearchParams(new URL(p.url()).hash.slice(1));
    for(const [key,value] of new URLSearchParams(room))assert.equal(selection.get(key),value,key);

    const harbour='item=hoist&mood=night&filter=gap&through=1';
    await open('tide',harbour);
    await go('blind');
    assert.equal(new URL(p.url()).searchParams.get('register'),harbour);
    for(const name of ['s','m','l']){
      await p.click('main label[for="'+name+'"]');
      assert.equal(await p.locator('main .pair:visible').count(),0);
      assert.equal(await p.locator('main [role=status]:visible').count(),2);
    }
    await go('tide');
    assert.equal(new URL(p.url()).searchParams.get('register'),harbour);
    await go('harbour');
    assert.equal(new URL(p.url()).hash.slice(1),harbour);

    for(const [id,notice,key] of [['smoke','main > a','air'],['cloud','#missing a','sky']]){
      await open(id);
      assert.equal(await p.getAttribute('#mx-sections [aria-current]','data-mx-to'),'harbourBook');
      assert.deepEqual(await p.locator('a[data-mx-scene=tidegate]').evaluateAll(as=>as.map(a=>a.hash)),
        ['#study='+key,'#study='+key]);
      await p.click(notice);
      await at('tidegate');
      assert.equal(new URLSearchParams(new URL(p.url()).hash.slice(1)).get('study'),key);
    }
    assert.deepEqual(errors,[]);
    console.log(width+' px · missing study data, links back to both scenes and notebook recovery passed.');
  }finally{await p.close()}
}
(async()=>{
  const b=await launch();
  try{
    const server=await listen({port:0});
    try{
      for(const width of [320,1440])await exercise(b,'http://127.0.0.1:'+server.address().port+'/',width);
    }finally{server.closeAllConnections();server.close()}
  }finally{await b.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
