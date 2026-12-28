'use strict';
// Run from desk/materials/studio. Use --first-light for a partial image set,
// or --edition-fixture to test controls before publishing the revised room.
const {launch,settle,file}=require('../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const {existsSync}=require('node:fs');
const path=require('node:path');
const R=require('../../scenes/inventory/register.js');
const P=require('../../scenes/inventory/picking.js');
const M=require('../../scenes/model.js');
const qa=path.resolve(__dirname,'../../.work/observatory-register');
const inventory=path.resolve(__dirname,'../../scenes/inventory');
const fixture=process.argv.includes('--edition-fixture');
const partial=fixture||process.argv.includes('--first-light');
const available=fixture||!!R.reviews.edition;
const firstPrint=!fixture&&require('../../scenes/inventory/staged/room.js');
const currentPrint=!fixture&&existsSync(path.join(inventory,'observatory/room.js'))&&require('../../scenes/inventory/observatory/room.js');
const staged=currentPrint||firstPrint;
const moodRoom=currentPrint?'observatory':firstPrint?'atelier':'original',moodFolder=staged?moodRoom:'frames';
const url=fixture?'http://room-qa.invalid/desk/materials/studio/scenes/inventory/index.html':file(path.join(inventory,'index.html'));
const bind=require('../../scenes/inventory/map.js');
const original=bind(R,P);
const assignments=available?require('../../scenes/inventory/assignments.json'):null;
const reviewed=available?bind(R,require('../../scenes/inventory/revised.js'),assignments):null;
const hash=p=>new URLSearchParams(new URL(p.url()).hash.slice(1));

// Follow the catalog as pairs are published. Reserve the last slot for the
// 18× option using local images only in the unpublished layout fixture.
const macroSources={
  'star-glass':['glass-scale','plates/register18'],
  'reading-lamp':['lamp-hem','evidence/finish/dawn-current'],
  atlas:['atlas-tips','stock']
};
const macroVariants=['matched-device','matched','early'];
function fixtureComparisons(s){
  const tests=s.comparisons||[];
  if(tests.some(c=>c.id==='macro'))return tests;
  const [stem,study]=macroSources[s.id];
  const variant=macroVariants.find(v=>existsSync(path.join(inventory,'proofs/'+stem+'-'+v+'.webp')));
  assert(variant,'Missing 18× proof for '+s.id);
  const matched=variant!=='early',earlier='proofs/'+stem+'-'+variant+'.webp';
  const revised='../edition/inspection/frames/'+s.id+'/0615-off-18.webp';
  const native=existsSync(path.join(inventory,revised));
  return [...tests,{id:'macro',title:'18×',
    left:{src:earlier,label:'Earlier · '+(matched?28:12)+' samples'},
    right:native?{src:revised,label:'Revised · 28 samples'}:{src:'../studies/'+s.path+'/'+study+'.webp',label:'Study'},
    note:!native?'Layout check with a local study image.':
      matched?'Same light, camera and sample count.':'The model and sample count both changed.'}];
}
const studies=R.reviews.studies.map(s=>fixture?{...s,comparisons:fixtureComparisons(s)}:s);
const testsFor=id=>studies.find(s=>s.id===id).comparisons||[];
const vernierFixture={name:'Sliding vernier',role:'Read the graduation below 40.'};

// Exercise the unpublished interaction branch in an offline context. Only this
// explicit fixture uses the same first-light plate for both layers. The surface
// maps, assignments, UI and exports come from the actual study builds.
async function installFixture(context){
  const root=path.resolve(inventory,'../../../../..');
  const library=require('../../concepts/library.js');
  const methods=Object.fromEntries(R.reviews.studies.flatMap(s=>s.methods.map(m=>[m.id,library.byId.get(m.id).title])));
  const data={rows:require('../../scenes/inventory/objects.json'),assignments,methods,
    zoom:require('../../scenes/edition/inspection/targets.json')};
  await context.route('http://room-qa.invalid/**',async route=>{
    const {pathname}=new URL(route.request().url());
    if(pathname.endsWith('/inventory/observatory/room.js')){
      return route.fulfill({contentType:'text/javascript',body:'globalThis.StarGlassObservatoryRoom=null;'});
    }
    if(pathname.endsWith('/inventory/staged/room.js')){
      return route.fulfill({contentType:'text/javascript',body:'globalThis.StarGlassAtelierRoom=null;'});
    }
    if(pathname.endsWith('/inventory/data.js')){
      const params=new URL(route.request().frame().url()).searchParams;
      // Only exercise the post-review links on the dedicated offline fixture.
      const linked=params.has('check-return')?studies.map(s=>({...s,status:'Accepted',score:s.score||R.get(s.id).detail})):studies;
      if(params.has('check-return')){
        const globe=linked.find(s=>s.id==='star-glass');
        globe.findings={...globe.findings,vernier:{score:4,assessment:'Test finding.',revisedIdentity:vernierFixture}};
      }
      const reviews={...R.reviews,studies:linked,edition:params.has('no-edition')?null:{geometrySHA256:reviewed.geometrySHA256}};
      return route.fulfill({contentType:'text/javascript',
        body:'globalThis.StarGlassData='+JSON.stringify({...data,reviews})+';'});
    }
    const name=pathname.replace(/\/(?:edition\/)?frames\/\d{4}-(?:on|off)\.webp$/, '/frames/0615-off.webp');
    assert(/^\/(?:desk\/(?:materials\/studio\/(?:scenes\/|workspace\.js$)|fonts\.css|navigation\.(?:css|js)$)|assets\/fonts\/)/.test(name),name);
    return route.fulfill({path:path.join(root,name)});
  });
  console.log('Offline interaction fixture. Room layers reuse first light. Fixed comparisons use local study images.');
}
async function loaded(p,selector,tail){
  await p.waitForFunction(([selector,tail])=>{
    const image=document.querySelector(selector);
    return image?.complete&&image.naturalWidth&&image.currentSrc.endsWith(tail);
  },[selector,tail]);
}
async function checkPair(p,id,frame='0615-off'){
  if(!available){
    assert(!await p.isVisible('#method-pair'));
    assert.equal(await p.locator('#method-pair img[src]').count(),0);
    return;
  }
  const pair=p.locator('#method-pair');
  await p.waitForSelector('#method-pair[data-frame="'+frame+'"]');
  assert(!await p.isVisible('#method-proof'));
  const light=frame.replace(/^(\d\d)(\d\d)-/,'$1:$2 · Reading lamp ');
  assert.equal(await p.textContent('#method-light'),light);
  assert.deepEqual(await pair.locator('figcaption').allTextContents(),['Original','Revised']);
  const expected={'star-glass':[20,0,640,471],atlas:[860,615,710,321],'reading-lamp':[1300,235,364,527]}[id];
  const boxes=[];
  for(const version of ['original','revised']){
    const img=p.locator('#method-'+version),prefix=version==='original'?'../frames/':'../edition/frames/';
    assert.equal(await img.evaluate(o=>o.currentSrc),new URL(prefix+frame+'.webp',url).href);
    assert.equal(await img.getAttribute('alt'),R.study(id).name+', '+version+' design. '+light);
    // Recover the source rectangle from the actual layout, including at phone widths.
    const {rect,box,scale}=await img.evaluate(o=>{
      const {x,y,width,height}=o.parentElement.getBoundingClientRect(),a=o.getBoundingClientRect();
      const scale=a.width/o.naturalWidth;
      return {rect:[x-a.x,y-a.y,width,height].map(v=>v/scale),box:{x,y,width,height},scale};
    });
    assert(scale>0&&scale<=1.001,'room crop exceeds native resolution');
    assert(rect.every((v,i)=>Math.abs(v-expected[i])<1),id+' source crop '+JSON.stringify(rect));
    boxes.push(box);
  }
  const [a,b]=boxes;
  assert(a.x+a.width<b.x&&a.y===b.y&&Math.abs(a.width-b.width)<.1&&Math.abs(a.height-b.height)<.1);
}
async function chooseMethod(p,id){
  await p.locator('#method-choices input[value="'+id+'"] + span').click();
}
async function checkProof(p,id,choice){
  const test=testsFor(id).find(o=>o.id===choice);
  const block=p.locator('#method-proof');
  await p.waitForSelector('#method-proof[data-study="'+id+'"][data-comparison="'+choice+'"]');
  assert.equal(hash(p).get('method'),choice);
  assert.equal(await p.inputValue('#method-choices input:checked'),choice);
  assert(!await p.isVisible('#method-pair'));
  assert.match(await block.innerText(),/Fixed study images/);
  assert.equal(await p.textContent('#method-note'),test.note);
  assert.deepEqual(await block.locator('figcaption').allTextContents(),[test.left.label,test.right.label]);
  if(choice==='macro'){
    const variant=macroVariants.find(v=>test.left.src==='proofs/'+macroSources[id][0]+'-'+v+'.webp');
    assert(variant,'Unexpected early image '+test.left.src);
    assert.equal(test.left.label,'Earlier · '+(variant==='early'?12:28)+' samples');
    if(!fixture||test.right.src.startsWith('../edition/'))assert.equal(test.right.label,'Revised · 28 samples');
  }
  const boxes=[];
  for(const [i,side] of [test.left,test.right].entries()){
    const link=block.locator('a').nth(i),img=link.locator('img');
    const expected=new URL(side.src,url).href;
    assert.equal(await img.evaluate(o=>o.currentSrc),expected);
    assert.equal(await img.getAttribute('alt'),R.study(id).name+' · '+test.title+' · '+side.label);
    assert.equal(await link.evaluate(o=>o.href),expected);
    assert.equal(await link.getAttribute('target'),'_blank');
    assert((await link.getAttribute('aria-label')).includes(side.label));
    const data=await img.evaluate(o=>({
      fit:getComputedStyle(o).objectFit,width:o.naturalWidth,height:o.naturalHeight,
      box:o.getBoundingClientRect().toJSON()
    }));
    assert.equal(data.fit,'contain');
    assert(data.box.width>0&&data.box.height>0&&data.width>=data.box.width-.1&&data.height>0);
    boxes.push(data.box);
  }
  const [a,b]=boxes;
  assert(a.right<b.left&&Math.abs(a.top-b.top)<.1&&Math.abs(a.width-b.width)<.1&&Math.abs(a.height-b.height)<.1);
  assert(await p.locator('#methods').evaluate(o=>o.scrollWidth<=o.clientWidth+1));
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
}
async function checkMethods(p,s){
  const tests=s.comparisons||[];
  assert.equal(await p.isVisible('#method-choices'),!!tests.length);
  if(!tests.length)return;
  assert.deepEqual(await p.locator('#method-choices span').allTextContents(),['Room',...tests.map(o=>o.title)]);
  assert.equal(await p.isDisabled('#method-choices input[value=room]'),!available);
  const before=hash(p);
  before.delete('method');
  for(const test of tests){
    await chooseMethod(p,test.id);
    await checkProof(p,s.id,test.id);
    if(fixture&&s.id==='star-glass'&&test===tests[1]){
      const [popup]=await Promise.all([p.waitForEvent('popup'),p.locator('#method-proof a').first().click()]);
      await popup.waitForLoadState();
      assert.equal(popup.url(),new URL(test.left.src,url).href);
      await popup.close();
      for(const width of [320,390,768,1440]){
        await p.setViewportSize({width,height:1080});
        await checkProof(p,s.id,test.id);
        if([390,1440].includes(width))await p.locator('#methods').screenshot({path:path.join(qa,'fixture-methods-'+width+'.png')});
      }
    }
  }
  if(available){
    await chooseMethod(p,'room');
    await checkPair(p,s.id);
  }
  const after=hash(p);
  after.delete('method');
  assert.deepEqual([...after],[...before],'method choice changed room settings');
}
async function checkReferences(p,study){
  const links=await p.locator('.method-tools a[href]').evaluateAll(list=>list.map(a=>a.getAttribute('href')));
  const paths=study?['AGENT-GUIDE','INVESTIGATION'].map(name=>'../studies/'+study.path+'/'+name+'.md'):[];
  if(study?.experiment)paths.unshift('../studies/'+study.path+'/'+study.experiment.path+'/index.html?register='+
    encodeURIComponent(new URL(p.url()).hash.slice(1)));
  assert.deepEqual(links,paths);
  for(const href of paths)assert(existsSync(path.resolve(inventory,href.split('?')[0])),href);
  if(study)assert.equal(await p.textContent('#method-return'),'Back to '+await p.textContent('#item-name'));
}
async function checkMethodLinks(p){
  const subject=studies.find(s=>s.id==='star-glass'),tests=subject.comparisons||[];
  const selected=tests.find(test=>test.id==='roughness')||tests.at(-1);
  if(!selected)return;
  const panel=p.locator('#methods'),row=R.get('meridian');
  const urls=new Set(studies.flatMap(s=>(s.comparisons||[]).flatMap(t=>
    [t.left,t.right].map(side=>new URL(side.src,url).href))));
  const requests=[];
  const track=r=>{if(urls.has(r.url()))requests.push(r.url());};
  p.on('request',track);
  const args=new URLSearchParams({item:row.id,part:row.parts[0],mode:'parts',query:'meridian',section:row.group,
    filter:'visible',sort:'importance',desc:'1',time:'06:15',lamp:'off',lock:'lamp',
    mood:'time=06:15&lamp=off&lock=lamp&view=glass&match=paintings&ref=19:45,auto&cut=29',
    ...(available?{edition:'split',source:'original',cut:'31'}:{})});
  const unchanged=()=>{
    const state=hash(p);
    state.delete('method');
    // Pin the original camera on copied links even before Revised ships.
    // Otherwise removing the last part from a Mood link would reopen the painted room.
    const expected=Object.fromEntries(args);
    if(staged&&!available)expected.edition='original';
    assert.deepEqual(Object.fromEntries(state),expected);
  };
  const verify=async()=>{
    await checkProof(p,subject.id,selected.id);
    await settle(p);
    unchanged();
    assert(await panel.evaluate(el=>{
      const {top}=el.getBoundingClientRect();
      const bar=document.getElementById('mx-header')?.getBoundingClientRect().bottom??0;
      const radio=el.querySelector('input:checked');
      const selection=radio.closest('label').getBoundingClientRect();
      return top>=bar-1&&top<bar+32&&radio===document.activeElement&&
        selection.top>=bar&&selection.bottom<=innerHeight;
    }),'Comparison was not in view with its radio focused');
  };
  try{
    await p.goto(url+'?check-links#item=meridian&method=..%2Finvalid');
    await settle(p);
    assert(!await panel.evaluate(el=>el.open));
    assert(!hash(p).has('method'));
    assert.equal(await panel.locator('img[src]').count(),0);
    assert.deepEqual(requests,[]);
    await p.goto(url+'?check-links#item=invalid&method='+selected.id);
    assert(!await panel.evaluate(el=>el.open));
    assert(!hash(p).has('method'));
    await p.goto(url+'?check-links#'+args+'&method='+selected.id);
    await verify();
    await checkReferences(p,subject);
    const expected=[selected.left,selected.right].map(o=>new URL(o.src,url).href);
    assert(requests.every(src=>expected.includes(src)),'Loaded an unselected comparison');
  }finally{p.off('request',track);}
  const deep=p.url(),mood=await p.getAttribute('#mood','href');
  // Neither copy path should read or replace the system clipboard during QA.
  await p.evaluate(()=>Object.defineProperty(navigator,'clipboard',{value:undefined}));
  for(const button of ['#method-copy','#copy']){
    await p.click(button);
    await p.waitForSelector('#url');
    assert.equal(await p.inputValue('#url'),deep);
    await p.keyboard.press('Escape');
  }
  await p.reload();
  await verify();
  // Deliver both changes in one turn. The queued native toggle must not
  // replace a newer URL while the browser is dispatching hashchange.
  const lamp=testsFor('reading-lamp')[0];
  if(lamp){
    await p.evaluate(id=>{
      document.querySelector('#methods summary').click();
      location.hash='item=lamp-foot&method='+id;
    },lamp.id);
    await checkProof(p,'reading-lamp',lamp.id);
    assert.equal(hash(p).get('item'),'lamp-foot');
    await p.goto(deep);
    await verify();
  }
  for(const width of [320,390,480,521,620,768,930,951,1024,1440]){
    await p.setViewportSize({width,height:928});
    assert(await panel.evaluate(el=>{
      const summary=el.querySelector('summary'),link=el.querySelector('#method-copy');
      const title=el.querySelector('#method-title').getBoundingClientRect(),button=link.getBoundingClientRect();
      return summary.clientHeight>=button.height&&title.right<=button.left+1&&el.scrollWidth<=el.clientWidth+1&&
        [...el.querySelectorAll('label span')].every(o=>o.scrollWidth<=o.clientWidth+1&&o.clientHeight>=40);
    }),'Comparison choices clipped at '+width);
    if(width===390||width===1440){
      await p.getByRole('button',{name:'Back to '+row.parts[0],exact:true}).press('Enter');
      assert(await p.locator('#item-name').evaluate(el=>el===document.activeElement&&el.getBoundingClientRect().top>=0&&el.getBoundingClientRect().bottom<=innerHeight));
      await p.click('#row-link');
      assert.equal(await p.getAttribute('#results tr.current','data-part'),row.parts[0]);
      assert.equal(p.url(),deep,'Returning to the table changed a compatible filter, sort or Mood setting');
      await panel.locator('input:checked').focus();
    }
  }
  if(tests.length>1){
    const i=tests.indexOf(selected),next=i?i-1:i+1;
    await p.keyboard.press(i?'ArrowLeft':'ArrowRight');
    await checkProof(p,subject.id,tests[next].id);
    unchanged();
    await chooseMethod(p,selected.id);
  }
  if(available){
    await p.click('#inspect-detail');
    await p.waitForSelector('#zoom[open]');
    assert.equal(hash(p).get('method'),selected.id);
    assert.equal(hash(p).get('zoom'),'1');
    const zoomed=p.url();
    await p.reload();
    await p.waitForSelector('#zoom[open]');
    assert.equal(p.url(),zoomed);
    await p.keyboard.press('Escape');
    await p.waitForURL(deep);
  }
  await panel.locator('summary').press('Enter');
  await p.waitForFunction(()=>!location.hash.includes('method='));
  unchanged();
  assert.equal(await p.getAttribute('#mood','href'),mood);
  await p.reload();
  await settle(p);
  assert(!await panel.evaluate(el=>el.open));
  assert.equal(await panel.locator('img[src]').count(),0);
  await p.goto(url+'?check-links#item=meridian&method=room');
  if(available){
    await checkPair(p,subject.id);
    assert.equal(hash(p).get('method'),'room');
  }else assert(!await panel.evaluate(el=>el.open));
  await p.goto(url+'?check-links#item=meridian&method=unknown');
  assert(!await panel.evaluate(el=>el.open));
  assert(!hash(p).has('method'));
  console.log('Checked lazy comparison links, copy, keyboard, layout and restoration on a component.');
}
async function studyReturns(p){
  const children={'star-glass':'meridian','reading-lamp':'lamp-foot',atlas:'atlas-bookmark'};
  const back=p.locator('a[href^="../../inventory/index.html"]');
  for(const s of studies){
    const target=new URL('../studies/'+s.path+'/index.html',url).href;
    await p.setViewportSize({width:s.id==='star-glass'?1440:390,height:900});
    const clickReturn=async expected=>{
      await settle(p);
      const links=await back.evaluateAll(list=>list.map(a=>a.getAttribute('href')));
      assert(links.length&&links.every(href=>href==='../../inventory/index.html#'+expected),s.id+' return link');
      await p.locator('a[href^="../../inventory/index.html"]:not(.brand):visible').first().click();
      await p.waitForSelector('#item-name');
    };
    if(!fixture){
      await p.goto(target);
      await clickReturn('item='+s.id+'&card=1');
      assert.equal(hash(p).get('item'),s.id);
      assert(!hash(p).has('card'));
      assert(await p.locator('#item-name').evaluate(el=>el===document.activeElement&&el.getBoundingClientRect().bottom<=innerHeight));
      await p.goto(target+'?register='+encodeURIComponent('https://outside.invalid/#item=other'));
      await clickReturn('item='+s.id+'&card=1');
    }
    if(!fixture&&s.status!=='Accepted')continue;
    const child=R.get(children[s.id]),method=s.comparisons[0].id;
    const state=new URLSearchParams({item:child.id,query:child.id,section:child.group,sort:'name',method,
      time:'06:15',lamp:'off',lock:'lamp',mood:'time=06:15&view=glass&match=paintings&cut=29&ref=19:45,auto',
      ...(child.parts[0]?{mode:'parts',part:child.parts[0]}:{}),
      ...(available?{edition:'split',source:'original',cut:'31'}:{edition:'original'})});
    await p.goto(url+'?check-return#'+state);
    await checkProof(p,s.id,method);
    const original=p.url(),fragment=new URL(original).hash.slice(1);
    await p.click('#study-link');
    await back.first().waitFor({state:'attached'});
    assert.equal(new URL(p.url()).searchParams.get('register'),fragment);
    if(s.id==='star-glass'){
      await p.goBack();
      await checkProof(p,s.id,method);
      assert.equal(p.url(),original);
      await p.click('#study-link');
      await p.locator('a[href="#finish"]:visible').first().click();
      assert.equal(new URL(p.url()).hash,'#finish');
    }else if(s.id==='reading-lamp'){
      const initial=new URL(p.url()).hash;
      await p.click('#compare');
      assert.notEqual(new URL(p.url()).hash,initial);
    }else{
      await p.locator('#distances button').first().click();
      assert(new URL(p.url()).searchParams.has('zoom'));
    }
    assert.equal(new URL(p.url()).searchParams.get('register'),fragment);
    await clickReturn(fragment);
    await checkProof(p,s.id,method);
    assert.equal(p.url(),url+'#'+fragment);
  }
}
async function downloadRows(p){
  const [file]=await Promise.all([p.waitForEvent('download'),p.click('#download')]);
  return fs.readFile(await file.path(),'utf8');
}
async function checkParts(p,source,items=source.items){
  const actual=(await downloadRows(p)).split('\r\n');
  const wanted=('\ufeff'+R.exportParts(items,source)).split('\r\n');
  assert.equal(actual.length,wanted.length,'exported parts row count');
  for(const [i,row] of wanted.entries())assert.equal(actual[i],row,'parts CSV row '+(i+1));
}
async function checkCut(p,value,large=false){
  const layer=p.locator(large?'#large-revised':'#revised-frame');
  const rule=p.locator(large?'#large-image .rule':'#compare .rule');
  const box=await layer.boundingBox(),line=await rule.boundingBox();
  assert(box&&line,'comparison layers must be visible');
  assert(Math.abs(line.x-box.x-value*box.width/100)<2,'divider rule did not track the slider');
  const clip=await layer.evaluate(el=>getComputedStyle(el).clipPath);
  assert(clip.includes(value+'%'),'the revised layer was not clipped at '+value+'%: '+clip);
}
async function pickAt(p,selector,[x,y],source){
  const layer=p.locator(selector);
  if(selector==='#large-image'&&await p.isVisible('#large.actual')){
    await p.locator('#large-viewport').evaluate((o,[x,y])=>{
      o.scrollLeft=x*o.scrollWidth-o.clientWidth/2;
      o.scrollTop=y*o.scrollHeight-o.clientHeight/2;
    },[x,y]);
  }else await layer.scrollIntoViewIfNeeded();
  const box=await p.locator(selector==='#image'?'#scene':'#large-original').boundingBox();
  const left=Math.round(box.x+x*box.width),top=Math.round(box.y+y*box.height);
  const target=source.pick((left-box.x)/box.width,(top-box.y)/box.height);
  assert(target,'expected a surface at '+x+', '+y);
  await p.mouse.click(left,top);
  assert.equal(await p.textContent('#item-name'),target.name);
  assert.equal(hash(p).get('part'),target.name);
  assert.equal(hash(p).get('item'),source.owning(target.name).id);
  return target;
}
async function enlarged(p,split=false){
  const dlg=p.getByRole('dialog',{name:'Inspect at full size'});
  await p.waitForFunction(()=>!document.querySelector('#expand').disabled);
  await p.focus('#expand');
  await p.keyboard.press('Enter');
  await dlg.waitFor();
  await loaded(p,'#large-original','/frames/0615-off.webp');
  if(split)await loaded(p,'#large-revised','/edition/frames/0615-off.webp');
  assert.equal(await p.locator('#large-split').isVisible(),split);
  assert(await dlg.evaluate(o=>o.scrollWidth<=o.clientWidth+1&&o.getBoundingClientRect().width<=innerWidth),'enlarged view does not fit');
  assert(await dlg.getByRole('button',{name:'Close enlarged view'}).isVisible());
  assert.equal(await p.getAttribute('#actual','aria-pressed'),'false');
  await p.click('#actual');
  assert.equal(await p.getAttribute('#actual','aria-pressed'),'true');
  const size=await p.locator('#large-original').evaluate(o=>[o.clientWidth,o.clientHeight,o.naturalWidth,o.naturalHeight]);
  assert.deepEqual(size.slice(0,2),size.slice(2),'actual size must give one CSS pixel per source pixel');
  assert(await p.locator('#large-viewport').evaluate(o=>o.scrollWidth>o.clientWidth&&o.tabIndex===0&&document.documentElement.scrollWidth<=innerWidth+1));
  if(split){
    const leaf=await pickAt(p,'#large-image',sample('atlas'),reviewed);
    assert.equal(leaf.study,'atlas','panned native-size selection lost its offset');
    assert((await p.textContent('#large-label')).includes(leaf.name));
    assert((await p.getAttribute('#full-frame','href')).endsWith('/edition/frames/0615-off.webp'));
  }
  assert(await dlg.getByRole('button',{name:'Fit to window'}).isVisible());
  await p.click('#actual');
  assert.equal(await p.getAttribute('#actual','aria-pressed'),'false');
  assert(await dlg.evaluate(o=>o.scrollWidth<=o.clientWidth+1),'fitted view still scrolls horizontally');
  assert(await p.locator('#large-viewport').evaluate(o=>o.scrollWidth<=o.clientWidth+1&&!o.scrollLeft&&!o.scrollTop));
  if(split){
    const range=dlg.getByRole('slider',{name:'Original width in enlarged comparison'});
    const before=Number(await range.inputValue());
    await range.press('ArrowRight');
    assert.equal(await p.inputValue('#divider'),String(before+1));
    assert.equal(hash(p).get('cut'),String(before+1));
    await checkCut(p,before+1,true);
    const part=await pickAt(p,'#large-image',sample('reading-lamp'),reviewed);
    assert(await dlg.isVisible());
    assert((await p.textContent('#large-label')).includes(part.name));
  }
  await p.keyboard.press('Escape');
  await dlg.waitFor({state:'hidden'});
  assert(await p.locator('#expand').evaluate(button=>document.activeElement===button),'enlarged view lost keyboard focus');
}
function sample(study){
  // Use interior points of the widest visible pieces, never Blender suffixes.
  return reviewed.items.filter(n=>n.study===study&&n.sample&&n.visible).sort((a,b)=>b.visible-a.visible)[0].sample;
}
async function selectEdition(p,id){
  const button=p.locator('[data-edition='+id+']');
  await button.click();
  await p.waitForFunction(()=>!document.querySelector('#expand').disabled);
  assert.equal(await button.getAttribute('aria-pressed'),'true');
  assert.equal(await p.locator('#edition [aria-pressed=true]').count(),1);
  assert.equal(await p.isVisible('#compare'),id==='split');
  assert.equal(await p.getAttribute('#scene','aria-hidden'),String(id==='studies'));
  assert.equal(hash(p).get('edition'),id);
  if(id!=='original')await loaded(p,'#revised-frame','/edition/frames/0615-off.webp');
}
async function checkIdentity(p){
  const row=R.get('vernier'),changed=fixture?vernierFixture:row.revisedIdentity;
  if(!available||!changed)return;
  await p.setViewportSize({width:1440,height:1000});
  await p.goto(url+(fixture?'?check-return':'')+'#item=vernier&edition=original&query='+encodeURIComponent(changed.name));
  if(fixture)assert(await p.locator('#filter option[value=revise]').evaluate(o=>o.hidden&&o.disabled));
  const entry=p.locator('#results tr[data-id=vernier]').first();
  assert.equal(await entry.locator('button').textContent(),row.name);
  assert.equal(await p.textContent('#role'),row.role);
  await selectEdition(p,'split');
  await p.press('#divider','Home');
  const part=reviewed.parts(row).map(reviewed.node).sort((a,b)=>b.visible-a.visible)[0];
  const [x,y]=part.sample;
  const box=await p.locator('#scene').boundingBox();
  const point=[Math.round(box.x+x*box.width),Math.round(box.y+y*box.height)];
  await p.mouse.move(...point);
  assert.equal(await p.textContent('#tooltip'),'Revised · '+changed.name);
  assert.equal(await p.textContent('#item-name'),row.name,'hover changed the selected half');
  await p.mouse.click(...point);
  assert.equal(hash(p).get('item'),row.id);
  assert.equal(hash(p).get('source'),'studies');
  assert.equal(await p.textContent('#item-name'),changed.name);
  assert.equal(await p.textContent('#role'),changed.role);
  await p.fill('#query',row.name);
  assert.equal(await entry.locator('button').textContent(),changed.name);
  assert.equal(await entry.locator('td').nth(2).textContent(),'Original qty. '+row.quantity);
  await selectEdition(p,'studies');
  await p.click('[data-mode=parts]');
  assert((await entry.locator('small').first().textContent()).startsWith(changed.name+' · '));
  await entry.locator('button').click();
  assert((await p.textContent('#group-label')).endsWith(changed.name));
  await p.click('#more');
  assert.equal(await p.textContent('#dialog-title'),changed.name);
  const notes=await p.textContent('#body');
  for(const text of [row.name,changed.role,row.evidence,'Original quantity '+row.quantity,'Original source '+row.source])assert(notes.includes(text),text);
  assert.equal(await p.getAttribute('#body a[href*="register="]','href'),await p.getAttribute('#study-link','href'));
  await p.keyboard.press('Escape');
}
async function compareEditions(p){
  await p.goto(url);
  await p.reload();
  const editions=p.getByRole('group',{name:'Room design'});
  assert(await editions.isVisible());
  for(const name of ['Original','Revised','Compare'])assert(await editions.getByRole('button',{name,exact:true}).isEnabled());
  assert.equal(await p.getAttribute('[data-edition=studies]','aria-pressed'),'true');
  await selectEdition(p,'original');
  assert(await p.isHidden('#revised-frame'));
  await selectEdition(p,'studies');
  assert(await p.isVisible('#revised-frame'));
  await p.click('#pins');
  await p.click('[data-mode=parts]');
  for(const id of ['star-glass','reading-lamp','atlas']){
    const node=await pickAt(p,'#image',sample(id),reviewed);
    assert.equal(node.study,id);
  }
  await checkParts(p,reviewed);
  await p.selectOption('#filter','study');
  await checkParts(p,reviewed,reviewed.items.filter(n=>n.study));
  await p.click('#reset');
  await selectEdition(p,'split');
  const range=p.getByRole('slider',{name:'Width of original scene in percent'});
  await range.scrollIntoViewIfNeeded();
  const r=await p.locator('#image').boundingBox();
  const before=await p.textContent('#item-name');
  await p.mouse.move(r.x+r.width*Number(await range.inputValue())/100,r.y+r.height/2);
  await p.mouse.down();
  await p.mouse.move(r.x+r.width*.43,r.y+r.height/2,{steps:10});
  await p.mouse.up();
  const value=Number(await range.inputValue());
  assert(Math.abs(value-43)<=1,'dragging the divider missed its pointer target');
  assert.equal(await p.textContent('#item-name'),before,'divider drag selected a surface');
  await range.press('ArrowRight');
  assert.equal(await range.inputValue(),String(value+1));
  assert.equal(hash(p).get('cut'),String(value+1));
  await checkCut(p,value+1);
  await pickAt(p,'#image',sample('star-glass'),original);
  assert.equal(hash(p).get('source'),'original');
  await checkParts(p,original);
  await pickAt(p,'#image',sample('reading-lamp'),reviewed);
  assert.equal(hash(p).get('source'),'studies');
  const saved=p.url(),picked=await p.textContent('#item-name');
  await p.reload();
  await loaded(p,'#revised-frame','/edition/frames/0615-off.webp');
  assert.equal(p.url(),saved);
  assert.equal(await p.textContent('#item-name'),picked);
  assert.equal(await range.inputValue(),String(value+1));
  await checkCut(p,value+1);
  await enlarged(p,true);
  await p.setViewportSize({width:390,height:844});
  await settle(p);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
  await checkCut(p,Number(await range.inputValue()));
  await enlarged(p,true);
  await p.setViewportSize({width:1440,height:1080});
}
async function moodReturn(p){
  const incoming=new URLSearchParams({time:'06:15',lamp:'off',lock:'lamp',view:'atlas',ref:'00:00,on',cut:'31'});
  const args=new URLSearchParams({item:'atlas',time:'06:15',lamp:'off',lock:'lamp',mood:incoming.toString()});
  await p.goto(url+'#'+args);
  await p.waitForFunction(()=>document.querySelector('#lamp').disabled);
  if(available||staged)assert.equal(await p.getAttribute('[data-edition='+moodRoom+']','aria-pressed'),'true');
  if(available){
    await selectEdition(p,'split');
    await p.press('#divider','ArrowRight');
  }
  if(!partial){
    await p.selectOption('#time','21:00');
    incoming.set('time','21:00');
    await loaded(p,'#scene','/'+(available?'frames':moodFolder)+'/2100-off.webp');
    if(available)await loaded(p,'#revised-frame','/edition/frames/2100-off.webp');
  }
  for(const link of ['#mood','#room']){
    const target=new URL(await p.getAttribute(link,'href'),p.url());
    assert.deepEqual(Object.fromEntries(new URLSearchParams(target.hash.slice(1))),Object.fromEntries(incoming));
  }
  if(!partial){
    await p.click('#mood');
    await p.waitForSelector('[data-register]');
    assert.equal(await p.inputValue('#choose'),'21:00');
    assert.equal(await p.inputValue('#split'),'31');
    assert(await p.isDisabled('[data-lamp=on]'));
  }
}
// Start in the actual Mood viewer. Its reference and wipe live inside the
// nested fragment, independently of any comparison selected in Objects.
async function moodRoundTrip(p){
  const mood=new URL('../index.html',url).href;
  await p.goto(mood);
  assert.equal(await p.locator('script[src="observatory/samples.js"]').count(),1);
  const atelier=await p.locator('script[src="atelier/samples.js"]').count()>0;
  assert.equal(await p.isVisible('#first-model'),atelier);
  const context=p.locator('#mx-context');
  const objects=context.getByRole('link',{name:'Scene objects',exact:true});
  for(const width of [320,360,390,1440]){
    await p.setViewportSize({width,height:844});
    await settle(p); // The context row adapts to its measured width and loaded fonts.
    const collapsed=width===320&&!await objects.isVisible();
    const toggle=context.getByRole('button',{name:/Scenes pages$/});
    if(collapsed){
      assert(await toggle.isVisible());
      await toggle.press('Enter');
      assert.equal(await toggle.getAttribute('aria-expanded'),'true');
    }
    assert(await objects.evaluate((a,collapsed)=>{
      const bar=document.getElementById('mx-header').getBoundingClientRect();
      const row=a.closest('#mx-context').getBoundingClientRect();
      const rect=a.getBoundingClientRect();
      const hit=document.elementFromPoint(rect.left+rect.width/2,rect.top+rect.height/2);
      return a.matches('a.objects-link[data-register][href]')&&a.innerText==='Scene objects'&&a.tabIndex>=0&&
        bar.bottom>0&&Math.abs(row.top-bar.bottom)<=1&&rect.top>=bar.bottom&&(collapsed||rect.bottom<=row.bottom)&&
        rect.width>0&&rect.height>0&&rect.left>=0&&rect.right<=innerWidth&&rect.bottom<=innerHeight&&a.contains(hit);
    },collapsed),'Room objects must be reachable below the Mood header at '+width+' px');
    if(collapsed){
      await objects.press('Escape');
      assert.equal(await toggle.getAttribute('aria-expanded'),'false');
      assert(await toggle.evaluate(el=>el===document.activeElement));
    }
    assert(await p.locator('.times').evaluate(el=>{
      const marks=[...el.querySelectorAll('span')].map(e=>e.getBoundingClientRect()).filter(r=>r.width);
      return marks.length>=3&&marks.every((r,i)=>!i||r.left-marks[i-1].right>=3);
    }),'Time labels run together at '+width);
  }
  await p.selectOption('#choose','12:00');
  await p.click('[data-lamp=on]'); // Deliberately override daylight.
  await p.click('[data-lock=lamp]');
  for(const match of atelier?['paintings','frames']:['paintings']){
    const art=match==='paintings',view=art?'atlas':'window',item=art?'atlas':'vault-ribs';
    await p.setViewportSize(art?{width:390,height:844}:{width:1440,height:900});
    await settle(p);
    const lock=art?'time,lamp':'lamp',cut=art?'40':'60';
    await p.click('[data-lock=time]'); // Unlock for the second trip to test following a new hour.
    if(await p.isVisible('#detail'))await p.selectOption('#detail',view);
    else await p.click('[data-view='+view+']');
    await p.click(art?'#art':'#first-model');
    if(art)await p.selectOption('#ref-choose','paintings/19:45');
    await p.press('#split',art?'PageDown':'PageUp');

    async function checkMood(time){
      await p.waitForSelector('#stage[aria-busy=false]');
      assert(await p.isHidden('#unavailable'));
      const live=M.create(time,'on'),pin=art?M.create('19:45'):live;
      assert.deepEqual(Object.fromEntries(hash(p)),{time,lamp:'on',lock,view,ref:M.format(pin),match,cut});
      assert.equal(await p.inputValue('#choose'),time);
      assert.equal(await p.isDisabled('#choose'),art);
      assert(await p.isDisabled('[data-lamp=off]'));
      assert.equal(await p.getAttribute('[data-lamp][aria-pressed=true]','data-lamp'),'on');
      assert.equal(await p.getAttribute('[data-lock=time]','aria-pressed'),String(art));
      assert.equal(await p.getAttribute('[data-lock=lamp]','aria-pressed'),'true');
      assert.equal(await p.getAttribute('[data-view][aria-pressed=true]','data-view'),view);
      assert.equal(await p.inputValue('#detail'),view);
      assert.equal(await p.inputValue('#ref-choose'),art?'paintings/19:45':'frames');
      assert.equal(await p.getAttribute(art?'[data-plate="19:45"]':'#first-model','aria-pressed'),'true');
      assert.equal(await p.inputValue('#split'),cut);
      const box=await p.locator('#stage').boundingBox(),line=await p.locator('#split-line').boundingBox();
      assert(Math.abs(line.x+line.width/2-box.x-box.width*Number(cut)/100)<1,'Mood divider misplaced');
      // Mood opens the matching map. An explicit edition can still address an older room.
      for(const [id,set,spec] of [['current','observatory',live],['reference',match,pin]]){
        const img=p.locator('#'+id+' img'),frame=M.resolve(spec).frame;
        assert(await img.isVisible());
        assert.deepEqual(await img.evaluate(e=>[e.dataset.set,e.dataset.frame,e.currentSrc]),
          [set,frame,new URL(set+'/'+frame+'.webp',mood).href]);
        if(id==='current')assert.deepEqual(await img.evaluate(e=>[e.naturalWidth,e.naturalHeight]),[2304,1296]);
      }
    }

    await checkMood('12:00');
    const incoming=Object.fromEntries(hash(p));
    await objects.click();
    await p.waitForURL(/\/inventory\/index\.html/);
    await loaded(p,'#scene','/'+moodFolder+'/1200-on.webp');
    assert.deepEqual(await p.locator('#scene').evaluate(e=>[e.naturalWidth,e.naturalHeight]),currentPrint?[2304,1296]:[1664,936]);
    assert.deepEqual(Object.fromEntries(new URLSearchParams(hash(p).get('mood'))),incoming);
    assert.equal(hash(p).get('item'),item);
    assert.equal(await p.textContent('#item-name'),(staged?staged.rows.find(r=>r.id===item):R.get(item)).name);
    assert.equal(await p.inputValue('#time'),'12:00');
    assert.equal(await p.inputValue('#lamp'),'on');
    assert.equal(await p.isDisabled('#time'),art);
    assert(await p.isDisabled('#lamp'));
    if(available||staged)assert.equal(await p.getAttribute('[data-edition='+moodRoom+']','aria-pressed'),'true');
    if(!art){
      await p.selectOption('#time','21:00');
      await loaded(p,'#scene','/'+moodFolder+'/2100-on.webp');
    }
    await p.click(art?'#mood':'#room');
    await p.waitForURL(/\/scenes\/index\.html/);
    await checkMood(art?'12:00':'21:00');
  }
  console.log('Checked Observatory → Room objects ('+moodFolder+') → Observatory with a pinned painting, both locks, view and divider.'+
    (atelier?' Checked First model following a changed hour.':' Atelier is unpublished.'));
}
async function checkHistory(p){
  const context=p.context(),requests=[];
  const proofs=new Set(studies.flatMap(s=>s.history.filter(h=>h.proof).map(h=>new URL(h.proof,url).href)));
  const track=r=>{
    if(proofs.has(r.url())||/\/(AGENT-GUIDE|INVESTIGATION)\.md(?:[?#]|$)/.test(r.url()))requests.push(r.url());
  };
  context.on('request',track);
  try{
    for(const s of studies){
      const root=R.get(s.id),child=R.rows.find(r=>r.study===s.id&&!r.primary&&r.parts.length);
      await p.goto(url+'#item='+s.id+'&edition=original');
      for(const row of [root,child]){
        const inspect=row===child&&s===studies.at(-1);
        if(inspect)await p.setViewportSize({width:390,height:844});
        assert.equal(await p.textContent('#item-name'),row.name);
        await p.getByRole('button',{name:'Inspect parts',exact:true}).click();
        const dialog=p.locator('#detail'),log=dialog.locator('#review-history'),summary=log.locator('summary');
        assert.equal(await dialog.locator('#dialog-title').textContent(),row.name);
        assert(await dialog.locator('#latest-assessment').isVisible());
        assert.equal(await dialog.locator('#latest-assessment').textContent(),(row.status!=='Original'?row:root).reason);
        assert.equal(await summary.textContent(),'Review history · '+s.history.length+' entries');
        assert(!await log.evaluate(e=>e.open));
        assert(await log.locator('li').first().isHidden());
        assert(await dialog.locator('[data-part]').first().isVisible());
        assert.deepEqual(await dialog.locator('[data-part]').allTextContents(),row.parts);
        await summary.press('Enter');
        assert(await summary.evaluate(e=>e.matches(':focus-visible')&&getComputedStyle(e).outlineStyle!=='none'));
        assert(await log.locator('li').first().isVisible());
        assert.deepEqual(await log.locator('li b').allTextContents(),s.history.map(h=>h.event));
        const links=log.locator('a'),expected=s.history.filter(h=>h.proof).map(h=>new URL(h.proof,url).href);
        assert.deepEqual(await links.evaluateAll(as=>as.map(a=>a.href)),expected);
        assert(await dialog.evaluate(e=>e.scrollWidth<=e.clientWidth+1));
        assert.equal(await log.locator('img,iframe,video').count(),0);
        assert.deepEqual(requests,[],'A proof or archived study was requested without following a link.');
        if(inspect){
          const [image]=await Promise.all([p.waitForEvent('popup'),links.first().click()]);
          try{
            await loaded(image,'img',expected[0]);
            assert.deepEqual(requests,[expected[0]]);
          }finally{await image.close();}
          assert(await dialog.isVisible());
          assert(await log.evaluate(e=>e.open));
        }
        await summary.press('Space');
        assert(!await log.evaluate(e=>e.open));
        if(row===root)await dialog.locator('[data-id="'+child.id+'"]').click();
        else await p.keyboard.press('Escape');
        assert(await dialog.isHidden());
      }
    }
  }finally{context.off('request',track);}
  console.log('Checked collapsed review history, study and component parts, and one explicitly opened proof.');
}
async function checkReviseFilter(p){
  const rows=R.rows.filter(r=>r.status==='Revise');
  await p.goto(url+'?check-filter#item=star-glass&edition=original');
  const option=p.locator('#filter option[value=revise]');
  assert.equal(await option.textContent(),'Needs revision');
  if(!rows.length){
    assert(await option.evaluate(o=>o.hidden&&o.disabled));
    return;
  }
  assert(await option.evaluate(o=>!o.hidden&&!o.disabled));
  await p.selectOption('#filter','revise');
  assert.equal(hash(p).get('filter'),'revise');
  await p.reload();
  assert.equal(await p.inputValue('#filter'),'revise');
  const ids=await p.locator('#results tr').evaluateAll(trs=>trs.map(tr=>tr.dataset.id));
  assert.deepEqual(ids.sort(),rows.map(row=>row.id).sort());
  assert(await p.isDisabled('#next'));
  const unmet=rows.filter(row=>row.verified<row.target).length;
  assert((await p.textContent('#filtered')).includes(unmet+' below the detail target'));
  if(unmet!==rows.length)assert((await p.textContent('#filtered')).includes((rows.length-unmet)+' at target'));
  await p.click('#scores');
  assert((await p.textContent('#body')).includes(R.study('star-glass').criterion));
  await p.keyboard.press('Escape');
  // Construction levels use the same scale on the card and in the table.
  // A visual revision may be needed even when construction meets its target.
  const score=n=>n==null?'—':n+'/5';
  const hasDrafts=R.rows.some(row=>row.draftDetail!=null);
  for(const row of rows){
    const entry=p.locator('#results tr[data-id="'+row.id+'"]');
    const expected=[row.importance,row.detail,row.verified,...(hasDrafts?[row.draftDetail]:[]),row.target];
    assert.deepEqual(await entry.locator('td[data-label]').allTextContents(),expected.map(score),row.id);
    await entry.locator('button').click();
    const levels=await p.locator('#metrics .metric').evaluateAll(items=>items.map(el=>[
      el.firstElementChild.textContent,el.querySelector('b').textContent.replaceAll(' ',''),
      el.querySelectorAll('.level i.on').length]));
    assert.deepEqual(levels,[['Verified',row.verified],...(row.draftDetail!=null?[['Draft',row.draftDetail]]:[]),
      ['Target',row.target]].map(([label,n])=>[label,score(n),n]),row.id);
    assert.match(await p.textContent('#metrics .detail-gap'),row.verified<row.target?/below target/:/meets the target/);
    assert.equal(await p.textContent('#verdict p'),row.reason);
    assert.equal(await p.textContent('#verdict .tag'),row.status);
    if(row.reviewVisual)assert.match(await p.textContent('#visual-score'),/Draft visual rating/);
  }
  if(hasDrafts){
    // Narrow layouts use cards in place of the sortable column headings.
    await p.setViewportSize({width:1280,height:900});
    await p.click('[data-sort=draftDetail]');
    await p.reload();
    assert.equal(hash(p).get('sort'),'draftDetail');
    const drafts=await p.locator('#results [data-label=Draft]').allTextContents();
    assert.deepEqual(drafts,rows.map(r=>r.draftDetail).sort((a,b)=>b-a).map(score));
  }
  await p.selectOption('#filter','gap');
  const below=R.rows.filter(r=>r.verified<r.target);
  assert((await p.textContent('#filtered')).startsWith(below.length+' '));
  const seen=[];
  do{
    seen.push(...await p.locator('#results tr').evaluateAll(trs=>trs.map(tr=>tr.dataset.id)));
    if(await p.isDisabled('#next'))break;
    await p.click('#next');
  }while(seen.length<=R.rows.length);
  assert.deepEqual(seen.sort(),below.map(r=>r.id).sort());
  await p.selectOption('#filter','revise');
  for(const row of rows.filter(r=>!r.primary)){
    await p.click('#results tr[data-id="'+row.id+'"] button');
    await p.getByRole('button',{name:'Inspect parts',exact:true}).click();
    assert.equal(await p.textContent('#latest-assessment'),row.reason,row.id);
    await p.keyboard.press('Escape');
  }
  if(staged){ // Printed rooms have their own preliminary scores.
    await p.click('[data-edition='+moodRoom+']');
    await loaded(p,'#scene','/'+moodFolder+'/0615-off.webp');
    assert(await option.evaluate(o=>o.hidden&&o.disabled));
    assert(await p.isHidden('[data-sort=draftDetail]'));
    assert(await p.isHidden('#visual-score'));
    assert.equal(await p.inputValue('#filter'),'');
    assert(!hash(p).has('filter'));
    await p.click('[data-edition=original]');
    await loaded(p,'#scene','/frames/0615-off.webp');
    assert(await option.evaluate(o=>!o.hidden&&!o.disabled));
  }
  if(fixture){
    await p.goto(url+'?check-return#item=star-glass&edition=original&sort=draftDetail');
    assert(await p.isHidden('[data-sort=draftDetail]'));
    assert.equal(hash(p).get('sort'),'verified');
    assert.equal(await p.textContent('#verdict .tag'),'Accepted');
    assert.equal(await p.locator('#metrics .level.draft').count(),0);
    const study=R.study('star-glass');
    assert.equal(await p.locator('#metrics .level.detail i.on').count(),study.score||R.get(study.id).detail);
    if(study.reviewVisual)assert.match(await p.textContent('#visual-score'),/Revised visual rating/);
  }
  console.log('Checked Needs revision against '+rows.length+' entries, including each flagged component assessment.'+
    (staged?' Switching to the painted room cleared and hid the filter.':''));
}
async function snapshot(p,width){
  await p.setViewportSize({width,height:width<600?884:1080});
  await p.goto(url);
  await p.waitForFunction(()=>document.querySelector('#results tr')&&document.querySelector('#scene').naturalWidth===1664);
  await settle(p);
  assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),'inventory page overflow '+width);
  const clipped=await p.evaluate(()=>[...document.querySelectorAll('button,a,td,.metric')].filter(o=>{
    if(!o.clientWidth||o.scrollWidth<=o.clientWidth+2||!o.getBoundingClientRect().height)return false;
    // Measure the label itself, excluding the deliberately enlarged pin tap area.
    const range=document.createRange();
    range.selectNodeContents(o);
    return range.getBoundingClientRect().width>o.clientWidth+2;
  }).map(o=>[o.tagName,o.textContent.slice(0,30),o.clientWidth,o.scrollWidth]));
  if([390,820,1440].includes(width))await p.screenshot({path:path.join(qa,(fixture?'fixture-':'inventory-')+width+'.png')});
  assert.deepEqual(clipped,[],'clipped text at '+width+' '+JSON.stringify(clipped.slice(0,4)));
  await p.locator('#scores').click();
  assert(await p.locator('#detail').isVisible());
  assert(await p.locator('#detail').evaluate(o=>o.scrollWidth<=o.clientWidth+1));
  await p.keyboard.press('Escape');
}
async function run(){
  await fs.mkdir(qa,{recursive:true});
  const browser=await launch();
  try{
    const c=await browser.newContext({offline:true,viewport:{width:1440,height:1040},reducedMotion:'reduce'});
    if(fixture)await installFixture(c);
    const p=await c.newPage(),errors=[];
    p.setDefaultTimeout(30000);
    c.on('weberror',e=>errors.push(String(e.error())));
    c.on('request',r=>{if(/\/(AGENT-GUIDE|INVESTIGATION)\.md$/.test(r.url()))errors.push('Unrequested study document '+r.url());});
    c.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')errors.push(r.url().slice(0,130));});
    await checkHistory(p);
    await checkReviseFilter(p);
    await checkMethodLinks(p);
    await studyReturns(p);
    await checkIdentity(p);
    for(const width of [1440,390,320,360,600,720,768,820,920,942,1024,1180,1280,1536,1920])
      await snapshot(p,width);
    await p.setViewportSize({width:1440,height:1080});
    // A repeat of the default Star glass URL does not fire hashchange.
    // Follow a real change of item from a scrolled table.
    await p.goto(url+'#item=reading-lamp&edition=original');
    await p.waitForFunction(()=>location.hash.startsWith('#item=reading-lamp'));
    await p.locator('#scores').scrollIntoViewIfNeeded();
    await p.goto(url+'#item=star-glass&edition=original');
    await settle(p);
    assert.equal(await p.locator('#item-name').textContent(),R.get('star-glass').name);
    assert.equal(await p.isVisible('#edition'),available||!!staged);
    await enlarged(p);
    await p.click('#pins');
    assert(await p.isHidden('#markers'));
    const rect=await p.locator('#scene').boundingBox();
    assert(rect.y>=(await p.locator('#mx-header').boundingBox()).height&&rect.y+rect.height<=1080,
      'Opening an object link from the scrolled table must bring the whole room back into view');
    for(const [x,y,name] of [[350,260,'Star glass · cut flint'],[1430,390,'Shade'],[1158,720,'Sheet'],[1300,220,'Outer sky'],[1435,613,'Porcelain']]){
      assert.equal(P.pick(x/1664,y/936),name);
      await p.mouse.click(rect.x+x*rect.width/1664,rect.y+y*rect.height/936);
      assert.equal(await p.locator('#item-name').textContent(),R.owning(name).name);
    }
    await p.locator('.switcher [data-item=atlas]').click();
    await p.click('#more');
    await p.click('#detail [data-part="Sheet.001"]');
    assert.equal(await p.locator('#item-name').textContent(),'Sheet.001');
    await p.click('#row-link');
    assert.equal(await p.locator('#results tr.current').getAttribute('data-part'),'Sheet.001');
    const exact=p.url();
    await p.reload();
    assert.equal(await p.locator('#item-name').textContent(),'Sheet.001');
    assert.equal(p.url(),exact);
    await p.click('[data-mode=objects]');
    await p.selectOption('#filter','study');
    assert.equal(await p.locator('#results tr').count(),3);
    const csv=await downloadRows(p);
    assert.equal(csv.trim().split('\n').length,4);
    assert(csv.includes('"reading-lamp"'));
    await p.click('#reset');
    await p.fill('#query','bookmark');
    assert.equal(await p.locator('#results tr[data-id=atlas-bookmark]').count(),1);
    await p.click('#results tr[data-id=atlas-bookmark] button');
    assert.equal(await p.locator('#item-name').textContent(),R.get('atlas-bookmark').name);
    await p.selectOption('#section',R.get('atlas-bookmark').group);
    await p.selectOption('#filter','study');
    await p.click('[data-sort=name]');
    await p.click('#row-link');
    assert.equal(await p.getAttribute('#results tr.current','data-id'),'atlas-bookmark');
    assert.match(await p.textContent('#filtered'),/^1 entry ·/);
    assert.equal(await p.inputValue('#filter'),'');
    assert.equal(await p.inputValue('#query'),'bookmark');
    assert.equal(await p.inputValue('#section'),R.get('atlas-bookmark').group);
    assert.equal(hash(p).get('sort'),'name');
    await p.click('#reset');
    await p.click('[data-mode=parts]');
    await p.click('#next');
    assert((await p.locator('#range').textContent()).startsWith('37'));
    await p.click('#previous');
    await checkParts(p,original);
    await p.fill('#query','nothing-matches-z253');
    assert(await p.isVisible('#none'));
    await p.click('#reset');
    await p.click('[data-mode=objects]');
    await p.click('[data-sort=importance]');
    assert.equal(await p.getAttribute('[data-sort=importance] >> ..','aria-sort'),'descending');
    await p.click('[data-sort=importance]');
    assert.equal(await p.getAttribute('[data-sort=importance] >> ..','aria-sort'),'ascending');
    await p.goto(url+'#item=reading-lamp');
    assert.equal(await p.locator('#item-name').textContent(),R.get('reading-lamp').name);
    assert.equal(await p.locator('#method-pair img[src]').count(),0,'closed disclosure loaded images');
    assert.equal(await p.locator('#method-proof img[src]').count(),0,'closed disclosure loaded fixed images');
    for(const s of studies){
      await p.goto(url+'#item='+s.id);
      await p.waitForFunction(id=>document.getElementById('methods').dataset.study===id,s.id);
      assert.equal(await p.isVisible('#visual-score'),!!(s.userVisual||s.reviewVisual));
      if(s.userVisual)assert.match(await p.textContent('#visual-score'),/≈3\/10/);
      if(s.reviewVisual)assert((await p.textContent('#visual-score')).includes(s.reviewVisual.score+'/10'));
      const selectedProof=p.locator('#visual-score a');
      assert.equal(await selectedProof.count(),s.reviewVisual?.proof?1:0);
      if(s.reviewVisual?.proof){
        assert.equal(await selectedProof.getAttribute('href'),s.reviewVisual.proof);
        assert.equal(await selectedProof.getAttribute('rel'),'noopener');
        assert.equal(await selectedProof.getAttribute('target'),'_blank');
      }
      if(!await p.locator('#methods').evaluate(o=>o.open))await p.locator('#methods summary').click();
      await checkReferences(p,s);
      const links=await p.locator('#method-list a').evaluateAll(as=>as.map(a=>[a.textContent,a.hash]));
      assert.deepEqual(links,s.methods.map(m=>[require('../../concepts/library.js').byId.get(m.id).title,'#concept='+m.id]));
      assert.deepEqual(await p.locator('#method-list p').allTextContents(),s.methods.map(m=>m.check));
      assert.equal(await p.textContent('#method-brief'),s.takeaway);
      await checkPair(p,s.id);
      await checkMethods(p,s);
      if(available)await p.locator('#methods').screenshot({path:path.join(qa,(fixture?'fixture-':'')+'study-'+s.id+'.png')});
      if(s.id==='atlas'){
        for(const width of [320,390,768,1024,1440]){
          await p.setViewportSize({width,height:1080});
          assert(await p.locator('#methods').evaluate(o=>o.scrollWidth<=o.clientWidth+1));
          assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
          await checkPair(p,s.id);
          if(available&&width===390)await p.locator('#methods').screenshot({path:path.join(qa,(fixture?'fixture-':'')+'study-atlas-mobile.png')});
        }
      }
      await p.click('#methods summary');
      assert(await p.isVisible('#study-link'),s.id+' must be reachable during review');
      const href=new URL(await p.getAttribute('#study-link','href'),url);
      assert(href.pathname.endsWith('/studies/'+s.path+'/index.html'));
      assert.equal(href.searchParams.get('register'),new URL(p.url()).hash.slice(1));
      assert.doesNotMatch(await p.textContent('#study-link'),/verified|accepted/i);
    }
    await p.goto(url+'#item=atlas-bookmark');
    assert(!await p.isVisible('#visual-score'));
    assert(await p.isVisible('#methods'));
    if(available&&(!partial||fixture)){
      const common=testsFor('atlas').find(t=>testsFor('star-glass').some(b=>b.id===t.id))?.id;
      await p.selectOption('#time','00:00');
      await loaded(p,'#scene','/frames/0000-on.webp');
      for(const image of await p.locator('#method-pair img').all())
        assert((await image.getAttribute('src')).endsWith('/0615-off.webp'),'closed disclosure fetched a new light');
      await p.click('#methods summary');
      await checkPair(p,'atlas','0000-on');
      if(fixture){
        await chooseMethod(p,common);
        await checkProof(p,'atlas',common);
      }
      await p.selectOption('#lamp','off');
      if(fixture){
        await loaded(p,'#scene','/frames/0000-off.webp');
        await checkProof(p,'atlas',common);
      }else await checkPair(p,'atlas','0000-off');
      await p.goto(url+'#item=meridian&time=00:00&lamp=off&lock=lamp&edition=original');
      await p.waitForFunction(()=>document.getElementById('methods').dataset.study==='star-glass');
      if(fixture){
        await checkProof(p,'star-glass',common);
        await chooseMethod(p,'room');
      }
      await checkPair(p,'star-glass','0000-off');
      assert(await p.isDisabled('#lamp'));
      await p.click('#methods summary');
    }
    await p.goto(url+'#item='+R.rows.find(r=>!r.study).id);
    assert(!await p.isVisible('#visual-score'));
    assert(!await p.isVisible('#methods'));
    await checkReferences(p,null);
    if(available)await compareEditions(p);
    await moodReturn(p);
    if(fixture){
      await p.goto(url+'?no-edition#item=star-glass');
      await p.waitForFunction(()=>document.getElementById('methods').dataset.study==='star-glass');
      assert(!await p.isVisible('#edition'));
      assert.equal(await p.locator('#method-proof img[src]').count(),0);
      await p.click('#methods summary');
      assert(await p.isDisabled('#method-choices input[value=room]'));
      const [first,second]=testsFor('star-glass');
      await checkProof(p,'star-glass',first.id);
      await p.getByRole('radio',{name:first.title}).focus();
      await p.keyboard.press('ArrowRight');
      await checkProof(p,'star-glass',second.id);
      await p.goto(url+'?no-edition#item=atlas-bookmark');
      const atlas=testsFor('atlas');
      await checkProof(p,'atlas',atlas.find(t=>t.id===second.id)?.id||atlas[0].id);
      assert.equal(await p.locator('#method-pair img[src]').count(),0);
      console.log('Checked fixed study comparisons with and without the revised room.');
    }
    if(!partial){
      await moodRoundTrip(p);
      await p.goto(url+'#item=atlas&time=00:00&lamp=off&lock=lamp');
      await p.waitForFunction(()=>document.querySelector('#scene').src.endsWith('0000-off.webp'));
      assert(await p.isDisabled('#lamp'));
      await p.selectOption('#time','21:00');
      await p.waitForFunction(()=>document.querySelector('#scene').src.endsWith('2100-off.webp'));
      await p.goto(url+'#item=star-glass&edition='+(available?'split':'original'));
      for(const row of M.entries){
        for(const lamp of ['off','on']){
          const id=M.resolve(M.create(row.time,lamp)).frame;
          await p.selectOption('#time',row.time);
          await p.selectOption('#lamp',lamp);
          await loaded(p,'#scene','/frames/'+id+'.webp');
          if(available)await loaded(p,'#revised-frame','/edition/frames/'+id+'.webp');
        }
      }
    }
    assert.deepEqual(errors,[]);
    console.log('Verified 15 widths, native size, surface selection, part mapping, deep links, filters, CSV exports, pagination and Mood return on '+(partial?'first light.':'all 36 room frames.'));
    console.log(available?'Compared both maps, drag and keyboard, split reload, native-size picks, study crops and edition-specific CSV.':
      staged?'Revised edition is unpublished. Checked the original room and painted room navigation.':
      'Revised edition is unpublished. Checked the original room only.');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
