'use strict';
// From desk/materials/studio run node composer/qa/room-zoom.cjs.
// While the native images bake, --fixture exercises only the viewer contract.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {launch,file,settle}=require('../../../../../tools/browser.cjs');
const targets=require('../../scenes/edition/inspection/targets.json');
const fixture=process.argv.includes('--fixture');
const scenes=path.resolve(__dirname,'../../scenes');
const base=fixture?'http://zoom.invalid/desk/materials/studio/scenes/inventory/index.html':file(path.join(scenes,'inventory/index.html'));
const subjects=['star-glass','reading-lamp','atlas'],lights=['0615-off','0000-on'];
const factors=[1,2,6,18];
const overview={factor:1,rect:[0,0,targets.width,targets.height]};
const views=id=>[overview,...targets.views[id]];
const asset=(id,light,n)=>n===1?'edition/frames/'+light+'.webp':'edition/inspection/frames/'+id+'/'+light+'-'+n+'.webp';
const href=src=>new URL('../'+src,base).href;
const plates=new Map();
for(const id of subjects){
  assert.deepEqual(views(id).map(v=>v.factor),factors);
  for(const light of lights)for(const {factor,rect:[,,w,h]} of views(id))
    plates.set(asset(id,light,factor),[w*factor,h*factor]);
}
assert.equal(plates.size,20);
if(!fixture)for(const src of plates.keys())assert(fs.existsSync(path.join(scenes,src)),'Missing native image '+src);
// Exercise the real archived images while the revised inspection is unpublished.
// The fixture deliberately leaves the atlas uncalibrated.
const calibration=fixture?{
  'star-glass':{point:[431,333],mmPerPixel:.61,label:'the scale'},
  'reading-lamp':{point:[1421,397],mmPerPixel:.70,label:'the shade'}
}:require('../../scenes/edition/inspection/frames/index.json').scale;
const archives={'star-glass':'glass-scale','reading-lamp':'lamp-hem',atlas:'atlas-tips'};
const variants=['matched-device','matched','early'];
const proof=(id,variant)=>'proofs/'+archives[id]+'-'+variant+'.webp';
function fixturePair(id,variant=variants.find(v=>fs.existsSync(path.join(scenes,'inventory',proof(id,v))))){
  assert(variants.includes(variant),'Missing earlier proof for '+id);
  const matched=variant!=='early';
  return {id:'macro',title:'18×',left:{src:proof(id,variant),label:'Earlier · '+(matched?28:12)+' samples'},
    right:{src:'../'+asset(id,lights[0],18),label:'Revised · 28 samples'},
    note:matched?'Same light, camera and sample count.':'The model and sample count both changed.'};
}
const pairs=new Map(fixture?subjects.map(id=>[id,fixturePair(id)]):
  require('../../scenes/inventory/register.js').reviews.studies
    .map(s=>[s.id,s.comparisons?.find(c=>c.id==='macro')]).filter(([,c])=>c?.left?.src&&c.left.label));
const published=new Set(pairs.keys());
const archived=id=>new URL(pairs.get(id).left.src,base).href;
// Exercise the other label layouts without ever fetching those earlier plates.
const alternates=fixture?variants.filter(v=>proof('atlas',v)!==pairs.get('atlas').left.src):[];

async function mock(context){
  const root=path.resolve(scenes,'../../../..');
  const data=fs.readFileSync(path.join(scenes,'inventory/data.js'),'utf8');
  await context.route('http://zoom.invalid/**',route=>{
    const {pathname}=new URL(route.request().url());
    const src=pathname.replace(/^\/desk\/materials\/studio\/scenes\//,'');
    if(src==='inventory/data.js'){
      const args=new URL(route.request().frame().url()).searchParams;
      const choices=args.has('no-comparisons')?{}:args.has('alternate-labels')?{atlas:[fixturePair('atlas',args.get('alternate-labels'))]}:
        Object.fromEntries([...pairs].map(([id,pair])=>[id,[pair]]));
      return route.fulfill({contentType:'text/javascript',body:data+
        '\nglobalThis.StarGlassData.zoom='+JSON.stringify({...targets,scale:calibration})+';'+
        'globalThis.StarGlassData.reviews.studies.forEach(s=>s.comparisons=('+JSON.stringify(choices)+')[s.id]);'});
    }
    if(plates.has(src)){
      const [w,h]=plates.get(src);
      return route.fulfill({contentType:'image/svg+xml',body:
        '<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'"><rect width="100%" height="100%" fill="#142335"/></svg>'});
    }
    if(src.startsWith('frames/'))return route.fulfill({path:path.join(scenes,'frames/0615-off.webp')});
    assert(/^\/(?:desk\/(?:materials\/studio\/(?:scenes\/|workspace\.js$)|fonts\.css|navigation\.(?:css|js)$)|assets\/fonts\/)/.test(pathname),pathname);
    return route.fulfill({path:path.join(root,pathname)});
  });
  console.log('Offline fixture. Revised images use dimensioned SVGs. Earlier views use the archived WebPs.');
}
const level=n=>'#zoom-levels [data-factor="'+n+'"]';
const focused=(page,selector)=>page.locator(selector).evaluate(o=>document.activeElement===o);
async function check(p,id,light,n,earlier=false,pair=pairs.get(id)){
  const src=asset(id,light,n), expected=earlier?archived(id):href(src);
  const compare=!!pair&&light==='0615-off'&&n===18;
  const items=views(id),index=factors.indexOf(n),view=items[index],next=items[index+1];
  await p.waitForFunction(([url,id])=>{
    const image=document.getElementById('zoom-image');
    return document.getElementById('zoom').open&&document.getElementById('zoom-subject').value===id&&
      image.currentSrc===url&&image.complete&&image.naturalWidth&&!document.getElementById('zoom-frame').hidden;
  },[expected,id]);
  const state=await p.locator('#zoom').evaluate(async d=>{
    // Let font layout and the scale bar's ResizeObserver settle on a direct link.
    await document.fonts.ready;
    await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
    const get=s=>d.querySelector(s),box=s=>get(s).getBoundingClientRect().toJSON();
    const image=get('#zoom-image'),guide=get('#zoom-guide');
    return {image:box('#zoom-image'),stage:box('#zoom-stage'),size:[image.naturalWidth,image.naturalHeight],
      full:get('#zoom-full').href,alt:image.alt,level:get('[data-factor][aria-pressed=true]').dataset.factor,
      light:get('[data-light][aria-pressed=true]').dataset.light,name:get('#zoom-name').textContent,
      check:get('#zoom-check').textContent,guide:guide.hidden?null:box('#zoom-guide'),
      toggleHidden:get('#zoom-toggle').hidden,comparison:get('#zoom-comparison').hidden?null:get('#zoom-comparison').textContent,
      version:get('#zoom-version').hidden?null:get('[data-version][aria-pressed=true]')?.dataset.version,
      samples:[...d.querySelectorAll('#zoom-version small')].map(e=>e.textContent),
      fullLabel:get('#zoom-full').getAttribute('aria-label'),
      scale:get('#zoom-scale').hidden?null:{bar:box('#zoom-bar'),mm:parseFloat(get('#zoom-unit').textContent),
        extent:get('#zoom-extent').textContent,description:get('#zoom-scale').getAttribute('aria-label')},
      disabled:get('#zoom-toggle').disabled,overflow:d.scrollWidth>d.clientWidth+1||d.clientWidth>innerWidth,
      verticalOverflow:d.scrollHeight>d.clientHeight+1};
  });
  const args=new URLSearchParams(new URL(p.url()).hash.slice(1));
  assert.equal(args.get('zoom'),String(n));
  assert.equal(args.get('light'),light);
  assert.equal(args.get('earlier'),earlier?'1':null);
  assert.equal(state.full,expected);
  assert.deepEqual(state.size,plates.get(src),src);
  assert.equal(state.level,String(n));
  assert.equal(state.light,light);
  assert.equal(state.toggleHidden,compare);
  assert.equal(state.version,compare?(earlier?'earlier':'revised'):null);
  if(compare){
    assert(!state.verticalOverflow,'Comparison actions clipped at '+p.viewportSize().width);
    const variant=variants.find(v=>pair.left.src===proof(id,v));
    assert(variant,'Unexpected early image '+pair.left.src);
    const matched=variant!=='early';
    const count=matched?'28 samples':'12 samples';
    assert.equal(pair.left.label,'Earlier · '+count);
    assert.equal(pair.right.label,'Revised · 28 samples');
    assert.deepEqual(state.samples,[count,'28 samples']);
    assert(state.alt.endsWith(earlier?pair.left.label:pair.right.label));
    assert(state.fullLabel.endsWith(state.alt));
    assert(state.comparison.includes(earlier?'Showing Earlier':'Showing Revised'));
    assert.match(state.comparison,matched?/same light, camera and sample count/i:/model and sample count both changed/i);
  }else assert.equal(state.comparison,null);
  assert(state.alt.includes(n+'×')&&state.alt.includes(light==='0615-off'?'06:15':'00:00'));
  assert(!state.overflow,'Detail viewer overflow at '+p.viewportSize().width);
  if(n>1){
    assert.equal(state.name,view.name);
    assert.equal(state.check,view.check);
  }
  const {image:i,stage:s,guide:g}=state;
  assert(i.width>0&&i.height>0&&i.left>=s.left-1&&i.top>=s.top-1&&i.right<=s.right+1&&i.bottom<=s.bottom+1,src);
  const ref=calibration?.[id],ruler=state.scale;
  if(n===1||!ref)assert.equal(ruler,null,'Unexpected scale on '+src);
  else{
    // Measure against the registered full-room pixel pitch and the actual fitted image.
    const span=state.size[0]*ref.mmPerPixel/n;
    assert(ruler&&ruler.mm>0&&ruler.bar.top>=i.bottom-.1,'Missing or overlapping scale on '+src);
    assert(Math.abs(ruler.bar.width-i.width*ruler.mm/span)<.1,'Incorrect scale bar on '+src);
    assert(ruler.extent.includes(span.toLocaleString('en-US',{maximumSignificantDigits:3})+' mm')&&
      ruler.extent.includes(ref.label)&&ruler.description.includes(ref.label),'Incorrect local width on '+src);
  }
  assert.equal(state.disabled,!next);
  if(!next){assert.equal(g,null);return state;}
  // Compare the guide to the next native source rectangle, excluding letterboxing.
  const [x,y,w,h]=view.rect,[u,v,a,b]=next.rect;
  const bounds=[i.x+i.width*(u-x)/w,i.y+i.height*(v-y)/h,i.width*a/w,i.height*b/h];
  assert(g&&[g.x,g.y,g.width,g.height].every((v,k)=>Math.abs(v-bounds[k])<1.1),'Misregistered guide '+src);
}
async function compareEarlier(p,requests){
  assert.deepEqual(requests,[],'Earlier images loaded during ordinary inspection');
  const first='#zoom-light [data-light="0615-off"]',night='#zoom-light [data-light="0000-on"]';
  const earlier=p.getByRole('button',{name:/^Earlier (12|28) samples$/}),revised=p.getByRole('button',{name:'Revised 28 samples'});
  for(const [id,width,height] of [['star-glass',1440,980],['reading-lamp',320,740],['atlas',844,390]]){
    await p.setViewportSize({width,height});
    await p.selectOption('#zoom-subject',id);
    await p.click(first);
    const current=await check(p,id,lights[0],18);
    if(!published.has(id))continue;
    assert(!requests.includes(archived(id)),'Prefetched an earlier render of '+id);
    await earlier.press('Enter');
    const prior=await check(p,id,lights[0],18,true);
    assert.equal(requests.filter(src=>src===archived(id)).length,1);
    assert.deepEqual(prior.image,current.image,'Switching versions moved the native frame');
    assert.deepEqual(prior.scale,current.scale,'Switching versions moved the ruler');
    assert(await focused(p,'[data-version=earlier]'));
    await revised.click();
    await check(p,id,lights[0],18);
  }
  if(published.size){
    const id=[...published][0];
    await p.setViewportSize({width:568,height:320});
    await p.selectOption('#zoom-subject',id);
    await earlier.click();
    await check(p,id,lights[0],18,true);
    await p.click('#zoom-copy');
    await p.waitForSelector('#zoom-url');
    const shared=await p.inputValue('#zoom-url');
    assert.equal(shared,p.url());
    const loaded=[],watch=r=>loaded.push(r.url());
    p.on('request',watch);
    await p.reload();
    await check(p,id,lights[0],18,true);
    p.off('request',watch);
    assert(!loaded.includes(href(asset(id,lights[0],18))),'Earlier link prefetched the revised macro');
    assert.equal(p.url(),shared);
    await p.click(night);
    await check(p,id,lights[1],18);
    await p.click(first);
    await check(p,id,lights[0],18);
    await earlier.click();
    await p.click(level(6));
    await check(p,id,lights[0],6);
    await p.click(level(18));
    await check(p,id,lights[0],18);
    await earlier.click();
    const other=subjects.find(s=>s!==id);
    await p.selectOption('#zoom-subject',other);
    await check(p,other,lights[0],18);
  }
  const count=requests.length;
  for(const [light,n] of [[lights[1],18],[lights[0],6]]){
    await p.goto(base+'#item=atlas&zoom='+n+'&light='+light+'&earlier=1');
    await check(p,'atlas',light,n);
  }
  if(fixture){
    for(const variant of alternates){
      await p.goto(base+'?alternate-labels='+variant+'#item=atlas&zoom=18&light=0615-off');
      await check(p,'atlas',lights[0],18,false,fixturePair('atlas',variant));
    }
    await p.goto(base+'?no-comparisons#item=atlas&zoom=18&light=0615-off&earlier=1');
    await check(p,'atlas',lights[0],18,false,false);
  }
  assert.equal(requests.length,count,'An unsupported earlier link fetched an archive');
  console.log('Checked '+published.size+' registered 18× comparisons, isolation, URL restoration and optional data.');
}
async function run(){
  const browser=await launch();
  try{
    const context=await browser.newContext({offline:true,reducedMotion:'reduce',viewport:{width:1440,height:980}});
    if(fixture)await mock(context);
    const errors=[],requests=[],archives=new Set(subjects.flatMap(id=>variants.map(v=>new URL(proof(id,v),base).href)));
    context.on('request',r=>{if(archives.has(r.url()))requests.push(r.url());});
    context.on('weberror',e=>errors.push(String(e.error())));
    const p=await context.newPage();
    // Force the copy fallback without reading or overwriting a system clipboard.
    await p.addInitScript(()=>Object.defineProperty(navigator,'clipboard',{value:undefined}));
    await p.goto(base+'#item=atlas-bookmark&time=00:00&lamp=on&lock=time,lamp&edition=original');
    await p.waitForSelector('#inspect-detail');
    await settle(p);
    const original=p.url(),mood=await p.getAttribute('#mood','href');
    assert.equal(await p.locator('#zoom-image[src]').count(),0);
    await p.click('#inspect-detail');
    await check(p,'atlas','0000-on',1);
    assert(await focused(p,level(1)));
    await p.click('#zoom-toggle');
    assert(!await p.isVisible('#zoom-guide'));
    await p.click('#zoom-toggle');
    await p.click('#zoom-guide');
    await check(p,'atlas','0000-on',2);
    assert(await focused(p,level(2)));
    for(const [key,n] of [['ArrowRight',6],['End',18],['ArrowLeft',6],['Home',1]]){
      await p.keyboard.press(key);
      await check(p,'atlas','0000-on',n);
      assert(await focused(p,level(n)));
    }
    await p.click('#zoom-light [data-light="0615-off"]');
    await check(p,'atlas','0615-off',1);
    await p.keyboard.press('Escape');
    await p.waitForURL(original);
    assert(await focused(p,'#inspect-detail'));
    assert.equal(await p.getAttribute('#mood','href'),mood);
    assert(await p.isDisabled('#time')&&await p.isDisabled('#lamp'));
    assert.equal(await p.inputValue('#time'),'00:00');
    assert.equal(await p.inputValue('#lamp'),'on');

    await p.goto(base+'#item=atlas&zoom=6&light=0000-on');
    await check(p,'atlas','0000-on',6);
    await p.selectOption('#zoom-subject','reading-lamp');
    await check(p,'reading-lamp','0000-on',6);
    const deep=p.url(),args=new URLSearchParams(new URL(deep).hash.slice(1));
    assert.equal(args.get('subject'),'reading-lamp');
    assert.equal(args.get('item'),'atlas');
    await p.click('#zoom-copy');
    await p.waitForSelector('#zoom-url');
    assert.equal(await p.inputValue('#zoom-url'),deep);
    await p.reload();
    await check(p,'reading-lamp','0000-on',6);
    assert.equal(p.url(),deep);
    assert(await focused(p,level(6)));
    for(const id of subjects){
      await p.selectOption('#zoom-subject',id);
      for(const light of lights){
        await p.click('#zoom-light [data-light="'+light+'"]');
        for(const n of factors){
          await p.click(level(n));
          await check(p,id,light,n);
        }
      }
    }
    for(const [width,height,id] of [[320,740,'reading-lamp'],[390,844,'atlas'],[844,390,'star-glass']]){
      await p.setViewportSize({width,height});
      await p.selectOption('#zoom-subject',id);
      await p.click(level(1));
      await check(p,id,'0000-on',1);
      for(const n of [2,6,18]){
        await p.click('#zoom-guide');
        await check(p,id,'0000-on',n);
      }
    }
    await compareEarlier(p,requests);
    await p.click('#zoom-close');
    await p.waitForFunction(()=>!location.hash.includes('zoom='));
    const after=new URLSearchParams(new URL(p.url()).hash.slice(1));
    assert.equal(after.get('item'),'atlas');
    assert(!after.has('subject')&&!after.has('light')&&!after.has('earlier'));
    await p.goto(base+'#item=cobalt-press');
    await p.waitForSelector('#inspect-detail',{state:'hidden'});
    assert.deepEqual(errors,[]);
    console.log('Checked 3 subjects at 1×, 2×, 6× and 18× under both lights, guide registration, focus, deep links, locked Mood and mobile navigation.');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
