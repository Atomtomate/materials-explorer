'use strict';
// Run from Studio against the installed Observatory prints and native picker.
const assert=require('node:assert/strict');
const fs=require('node:fs/promises');
const path=require('node:path');
const {file,launch,settle}=require('../../../../../tools/browser.cjs');
const M=require('../../scenes/model.js');
const room=require('../../scenes/inventory/observatory/room.js');
const atelier=require('../../scenes/inventory/staged/room.js');
const dir=path.resolve(__dirname,'../../scenes/inventory/observatory');
const url=file(path.join(dir,'../index.html')),mood=new URL('../index.html',url).href;
const hash=p=>new URLSearchParams(new URL(p.url()).hash.slice(1));
const item=id=>room.rows.find(r=>r.id===id);
const node=name=>room.items.find(n=>n.name===name);
const button=id=>'[data-edition='+id+']';

async function ready(p,edition,frame='0615-off'){
  const folder=edition==='original'?'frames':edition;
  const src=new URL(folder+'/'+frame+'.webp',mood).href;
  await p.waitForFunction(src=>{
    const img=document.getElementById('scene');
    return img?.complete&&img.currentSrc===src&&!document.getElementById('expand').disabled;
  },src);
  assert.equal(hash(p).get('edition'),edition);
  assert.equal(await p.getAttribute(button(edition),'aria-pressed'),'true');
  const current=edition==='observatory';
  const size=await p.locator('#scene').evaluate(i=>[i.naturalWidth,i.naturalHeight]);
  assert.deepEqual(size,current?[2304,1296]:[1664,936]);
  const masks=await p.locator('#mask,#large-mask').evaluateAll(cs=>cs.map(c=>[c.width,c.height]));
  assert.deepEqual(masks,current?[[1152,648],[1152,648]]:[[832,468],[832,468]]);
}

async function provisional(p,row){
  assert.match(await p.innerText('#atelier-note'),/Observatory scores are provisional/);
  assert.equal(await p.textContent('#item-name'),row.name);
  assert.deepEqual(await p.locator('#metrics .metric b').allTextContents(),[row.importance,row.detail,row.target].map(n=>n+' / 5'));
  for(const selector of ['#methods','#inspect-detail','#visual-score','#zoom','[data-sort=verified]','[data-sort=draftDetail]'])
    assert(await p.isHidden(selector),selector+' leaked from a study');
  for(const key of ['revise','accepted'])
    assert(await p.locator('#filter option[value='+key+']').evaluate(o=>o.hidden&&o.disabled));
}

async function roundTrip(p){
  const pin={time:'12:00',lamp:'on',lock:'lamp',view:'atlas',ref:'19:45,auto',match:'paintings',cut:'31'};
  await p.goto(mood+'#'+new URLSearchParams(pin));
  await p.waitForSelector('#stage[aria-busy=false]');
  assert.deepEqual(Object.fromEntries(hash(p)),pin);
  await p.locator('#mx-context [data-register]').click();
  await p.waitForURL(/\/inventory\/index\.html/);
  await ready(p,'observatory','1200-on');
  assert.equal(hash(p).get('item'),'atlas');
  await provisional(p,item('atlas'));
  assert.deepEqual(Object.fromEntries(new URLSearchParams(hash(p).get('mood'))),pin);
  assert(await p.isDisabled('#lamp'));
  await p.selectOption('#time','21:00');
  await ready(p,'observatory','2100-on');
  await p.click('#mood');
  await p.waitForURL(/\/scenes\/index\.html/);
  await p.waitForSelector('#stage[aria-busy=false]');
  assert.deepEqual(Object.fromEntries(hash(p)),{...pin,time:'21:00'});
  for(const [id,src] of [['current','observatory/2100-on.webp'],['reference','paintings/1945-on.webp']])
    assert.equal(await p.locator('#'+id+' img').evaluate(i=>i.currentSrc),new URL(src,mood).href);
  assert.equal(await p.inputValue('#split'),pin.cut);
  assert.equal(await p.getAttribute('[data-lock=lamp]','aria-pressed'),'true');
  console.log('Mood opened Observatory and retained the painting, lock, view and divider after changing the hour.');
}

async function selector(p){
  await p.goto(url+'#edition=observatory&item=rim-light&mode=parts&part=Rim');
  await ready(p,'observatory');
  assert.equal(node('Rim').owner,'rim-light');
  assert.equal(atelier.items.find(i=>i.name==='Rim').owner,'planter');
  assert.equal(await p.textContent('#item-name'),'Rim');
  for(const width of [320,360,390,600,768,820,1024,1440]){
    await p.setViewportSize({width,height:900});
    await settle(p);
    assert(await p.getByRole('group',{name:'Room design'}).evaluate(el=>{
      const buttons=[...el.querySelectorAll('button:not([hidden])')];
      return document.documentElement.scrollWidth<=innerWidth&&el.scrollWidth<=el.clientWidth+1&&
        buttons.length>=3&&buttons.every(b=>{
          const r=b.getBoundingClientRect();
          return b.scrollWidth<=b.clientWidth+1&&b.tabIndex>=0&&r.left>=0&&r.right<=innerWidth&&
            b.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
        });
    }),'Clipped or unreachable room selector at '+width);
  }
  for(const edition of ['atelier','original','observatory']){
    await p.click(button(edition));
    await ready(p,edition);
    assert.equal(hash(p).get('item'),'rim-light');
    assert(!hash(p).has('part'),'Rim is a different object in Atelier');
    assert.equal(await p.textContent('#item-name'),item('rim-light').name);
  }
  console.log('Checked eight selector widths and the Rim light / planter name collision across three rooms.');
}

async function csv(p,mode,filtered){
  await p.click('[data-mode='+mode+']');
  await p.selectOption('#section',filtered?'Field notes':'');
  const [download]=await Promise.all([p.waitForEvent('download'),p.click('#download')]);
  assert.equal(download.suggestedFilename(),'star-glass-observatory-'+mode+'.csv');
  const lines=async name=>(await fs.readFile(name,'utf8')).trim().split(/\r?\n/);
  const [header,...all]=await lines(path.join(dir,mode+'.csv'));
  const [columns,...actual]=await lines(await download.path());
  const group=mode==='parts'?'19 · Field notes':'Field notes';
  const expected=filtered?all.filter(row=>row.includes(',"'+group+'",')):all;
  assert.equal(columns,header);
  assert.equal(expected.length,filtered?2:mode==='parts'?room.items.length:room.rows.length);
  assert.equal(actual.length,expected.length);
  expected.sort();actual.sort();
  for(const [i,row] of expected.entries())assert.equal(actual[i],row,mode+' row '+i);
}

async function ink(p){
  const row=item('atlas-stipple');
  const names=['Atlas · Verso','Atlas · Recto','The linked stars','Copperplate spiral'];
  assert.deepEqual(row.sharedWith,names);
  await p.goto(url+'#edition=observatory&item=atlas-stipple&mode=parts&filter=revise&method=room&zoom=6');
  await ready(p,'observatory');
  await p.waitForFunction(name=>document.querySelector('#item-name').textContent===name,row.name);
  await provisional(p,row);
  assert.equal(await p.inputValue('#filter'),'');
  for(const key of ['filter','method','zoom'])assert(!hash(p).has(key));
  await p.click('#more');
  assert.equal(await p.locator('#latest-assessment,#review-history').count(),0);
  assert.deepEqual(await p.locator('#body [data-part]').allTextContents(),names);
  await p.keyboard.press('Escape');
  await p.mouse.move(1,1);
  const painted=selector=>p.locator(selector).evaluate(c=>{
    const pixels=c.getContext('2d').getImageData(0,0,c.width,c.height).data;
    let n=0;
    for(let i=3;i<pixels.length;i+=4)if(pixels[i])n++;
    return n;
  });
  const visible=names.reduce((sum,n)=>sum+node(n).visible,0);
  assert.equal(await painted('#mask'),visible);
  await p.click('#expand');
  await p.click('#actual');
  const img=p.locator('#large-original');
  assert.deepEqual(await img.evaluate(i=>[i.clientWidth,i.clientHeight]),[2304,1296]);
  assert.equal(await painted('#large-mask'),visible);
  for(const name of names){
    const part=node(name),[x,y]=part.sample;
    await p.locator('#large-viewport').evaluate((e,[x,y])=>{
      e.scrollLeft=x*e.scrollWidth-e.clientWidth/2;
      e.scrollTop=y*e.scrollHeight-e.clientHeight/2;
    },part.sample);
    const box=await img.boundingBox();
    await p.mouse.click(Math.round(box.x+x*box.width),Math.round(box.y+y*box.height));
    assert.equal(await p.textContent('#item-name'),name);
    assert((await p.textContent('#large-label')).endsWith(' · '+name));
    assert.equal(hash(p).get('part'),name);
    assert.equal(hash(p).get('item'),part.owner);
    assert.equal(await painted('#large-mask'),part.visible);
  }
  await p.keyboard.press('Escape');
  console.log('Checked provisional scores, native size, both masks and four distinct Atlas picks.');
}

async function fallback(p){
  const missing=new URL('observatory/1745-on.webp',mood).href;
  await p.route(missing,route=>route.abort('failed'),{times:1});
  await p.goto(url+'?missing#edition=observatory&item=atlas&part=Atlas%20%C2%B7%20Verso&time=17:45&lamp=on&lock=lamp');
  await ready(p,'original','1745-on');
  assert.match(await p.textContent('#status'),/Observatory frame is unavailable/i);
  assert.equal(hash(p).get('item'),'atlas');
  assert(!hash(p).has('part'));
  assert(await p.isDisabled('#lamp'));
  await p.click(button('observatory'));
  await ready(p,'observatory','1745-on');
  console.log('One missing print fell back to the original at the same hour, with a locked lamp. Retry succeeded.');
  return missing;
}

async function run(){
  const browser=await launch();
  try{
    const p=await browser.newPage({offline:true,viewport:{width:1440,height:900},reducedMotion:'reduce'}),errors=[],failed=[];
    p.on('pageerror',err=>errors.push(err.message));
    p.on('request',req=>{if(!req.url().startsWith('file:'))errors.push(req.url());});
    p.on('requestfailed',r=>{if(r.failure().errorText!=='net::ERR_ABORTED')failed.push(r.url());});
    await roundTrip(p);
    await selector(p);
    assert.equal(await p.getAttribute('.full-csv','href'),'observatory/objects.csv');
    assert.equal(await p.getAttribute('#parts-csv','href'),'observatory/parts.csv');
    for(const mode of ['objects','parts'])for(const subset of [false,true])await csv(p,mode,subset);
    console.log('Matched both entire exports and the filtered Field notes rows to the installed CSVs.');
    await ink(p);
    const missing=await fallback(p);
    await p.goto(url+'#edition=observatory&item=star-glass');
    await ready(p,'observatory');
    const seen=new Set();
    for(const {time} of M.entries)for(const lamp of ['off','on']){
      const {frame}=M.resolve(M.create(time,lamp));
      await p.selectOption('#time',time);
      await p.selectOption('#lamp',lamp);
      await ready(p,'observatory',frame);
      seen.add(frame);
    }
    assert.equal(seen.size,36);
    assert.deepEqual(failed,[missing]);
    assert.deepEqual(errors,[]);
    console.log('Verified all 36 Observatory prints offline.');
  }finally{await browser.close();}
}
run().catch(e=>{console.error(e);process.exitCode=1;});
