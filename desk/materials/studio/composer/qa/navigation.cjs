'use strict';
// node composer/qa/navigation.cjs — every directly openable screen, offline.
const assert=require('node:assert/strict');
const path=require('node:path');
const {file,launch,settle,navigationLink}=require('../../../../../tools/browser.cjs');
const {sections,previews,objects}=require('../../../../navigation.js');
const app=file(path.resolve(__dirname,'../../../../../index.html'));
const pages=Object.entries(sections).flatMap(([section,[,items]])=>items.map(([id,,route])=>({section,id,route})));
const tabs=Object.keys(sections).filter(k=>k!=='home').map(k=>sections[k][0]);
const address=id=>new URL(pages.find(p=>p.id===id).route,app).href;
const screens=pages.filter(p=>!/[?#]/.test(p.route));
const probes=['home','cabinet','instrument','roomObjects','tidegate','harbour','vernier','library','lamp'];
const sizes=[1440,320,390,768,1024];
const thresholds=[350,380,475,476,520,565,650,800,801,865,866,995,996,1150,1151,1920];
const baseline=new Map(),issues=[],failedResources=new Set();
function inspect(){
  const all=s=>[...document.querySelectorAll(s)];
  const visible=el=>el.offsetWidth&&el.offsetHeight;
  const rect=el=>{
    const {x,y,width,height}=el.getBoundingClientRect();
    return [x,y,width,height].map(Math.round);
  };
  const primary=all('#mx-primary .mx-top');
  const header=all('#mx-header')[0];
  if(!header)return {errors:['Missing global header']};
  const main=[header,header.querySelector('.brand'),...primary,...all('#mx-primary .mx-picker button'),header.querySelector('#mx-open')];
  const errors=[];
  if(all('#mx-header').length!==1)errors.push('duplicate header');
  if(document.documentElement.hasAttribute('data-mx-preview')){
    const medium=document.querySelector('#mx-medium > :is(#machine,canvas)')?.getBoundingClientRect();
    if(!medium||medium.width<280||Math.abs(medium.width-1.5*medium.height)>1||
       medium.x<0||medium.right>innerWidth+1||medium.top<document.querySelector('#mx-context').getBoundingClientRect().bottom)
      errors.push('preview is cropped, distorted or hidden');
  }
  if(document.documentElement.scrollWidth>innerWidth+1)errors.push('overflow '+document.documentElement.scrollWidth);
  for(const el of all('#mx-header a,#mx-header button,#mx-context a,#mx-context button').filter(visible)){
    const r=el.getBoundingClientRect();
    const top=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);
    if(!el.contains(top)||r.x < -1||r.right>innerWidth+1){
      errors.push((el.id||el.textContent.trim())+' at '+rect(el)+' covered by '+(top?.id||top?.tagName));
    }
  }
  return {errors,id:document.documentElement.dataset.mxPage,tabs:primary.map(el=>el.textContent),
    current:primary.filter(el=>el.hasAttribute('aria-current')).map(el=>el.dataset.mxTab),
    geometry:main.map(el=>[...rect(el),getComputedStyle(el).fontSize])};
}

async function layout(browser){
  const p=await browser.newPage({offline:true,reducedMotion:'reduce'});
  p.on('pageerror',err=>issues.push(p.url().slice(app.length-10)+' — '+err.message));
  p.on('requestfailed',r=>{
    if(r.failure().errorText!=='net::ERR_ABORTED')failedResources.add(r.url().slice(app.length-10));
  });
  let count=0;
  for(const {id,route,section} of screens){
    await p.goto(new URL(route,app).href);
    for(const width of probes.includes(id)?sizes.concat(thresholds):sizes){
      await p.setViewportSize({width,height:width<866?800:900});
      await p.evaluate(()=>scrollTo(0,0));
      await settle(p);
      const read=await p.evaluate(inspect);
      const label=route+' @ '+width;
      if(previews.includes(route)&&!await p.locator('#mx-medium').isVisible())issues.push(label+' missing preview');
      if(read.errors.length)issues.push(label+' '+read.errors.join(', '));
      if(!read.geometry)break;
      if(!baseline.has(width))baseline.set(width,read.geometry);
      for(const [name,actual,expected] of [
        ['page',read.id,id],['current',read.current,section==='home'?[]:[section]],['tabs',read.tabs,tabs],
        ['bar geometry',read.geometry,baseline.get(width)]
      ])if(JSON.stringify(actual)!==JSON.stringify(expected))issues.push(label+' '+name+' '+JSON.stringify(actual));
      count++;
    }
    await p.evaluate(()=>scrollTo(0,document.documentElement.scrollHeight));
    await settle(p);
    if(Math.round(await p.locator('#mx-header').evaluate(el=>el.getBoundingClientRect().top))!==0)issues.push(route+' loses bar on scroll');
  }
  await p.close();
  console.log(screens.length+' screens, '+count+' layouts, '+baseline.size+' widths, sticky positions and all visible header controls checked.');
  console.log(issues.length+' navigation or script failures. '+failedResources.size+' unavailable local resources.');
}

async function navigate(browser,width){
  const p=await browser.newPage({offline:true,viewport:{width,height:844},reducedMotion:'reduce'});
  p.setDefaultTimeout(12000);
  p.on('pageerror',e=>issues.push(e.message));
  try{
    await p.goto(app);
    await p.keyboard.press('Tab');
    assert(await p.locator('#mx-skip:focus').count());
    await p.keyboard.press('Enter');
    assert(await p.locator('main:focus').count());
    await p.locator('#mx-scene-picker button').press('ArrowDown');
    assert.deepEqual(await p.locator('#mx-scene-choices a:visible').allTextContents(),['The Star Glass','The Tide Gate']);
    await p.keyboard.press('Escape');
    assert(await p.locator('#mx-scene-picker button:focus').count());
    // The full object list is taller than a phone in landscape. The first
    // and last keyboard stops must both scroll into the visible menu.
    if(width===320){
      await p.setViewportSize({width:568,height:320});
      const chooser=p.getByRole('button',{name:'Switch object',exact:true});
      await chooser.press('ArrowUp');
      const choices=p.getByRole('group',{name:'Objects',exact:true});
      for(const stop of ['last','first']){
        const focused=choices.locator('a:'+stop+'-child:focus');
        assert(await focused.evaluate(a=>{
          const r=a.getBoundingClientRect();
          return r.top>=0&&r.bottom<=innerHeight&&a.contains(document.elementFromPoint(r.left+r.width/2,r.top+r.height/2));
        }),stop+' object choice is covered');
        if(stop==='last')await p.keyboard.press('ArrowDown');
      }
      await p.keyboard.press('Escape');
      assert(await chooser.evaluate(button=>button===document.activeElement));
      await p.setViewportSize({width,height:844});
    }
    await p.keyboard.press('Control+k');
    const panel=p.locator('#mx-directory');
    const search=panel.getByLabel('Search pages');
    await search.waitFor();
    const links=await panel.locator('nav a').evaluateAll(as=>as.map(a=>[a.dataset.mxTo,a.pathname]));
    assert.deepEqual(new Map(links),new Map(pages.map(({id})=>[id,new URL(address(id)).pathname])));
    await panel.locator('summary').filter({hasText:'Scenes'}).click();
    const places=panel.locator('details').filter({has:p.locator('[data-mx-to=scenes]')});
    assert.deepEqual(await places.locator('a:visible').allTextContents(),['The Star Glass','The Tide Gate']);
    await search.fill('scenes');
    assert.deepEqual(await panel.locator('nav a').allTextContents(),['The Star Glass','The Tide Gate']);
    await search.fill('');
    await panel.locator('summary').filter({hasText:'Objects'}).click();
    const index=panel.locator('details').filter({has:p.locator('[data-mx-to=objects]')});
    assert.deepEqual(await index.locator('a:visible').allTextContents(),['All objects',...objects.map(o=>o.name)]);
    await panel.getByRole('button',{name:'Reading lamp pages'}).click();
    assert(await panel.locator('[data-mx-to=band]').isVisible());
    await panel.getByRole('button',{name:'Reading lamp pages'}).click();
    assert(!await panel.locator('[data-mx-to=band]').isVisible());
    for(const [term,id] of [['lamp','lamp'],['atlas','atlas'],['Cabinet','cabinet'],['Star glass','vernier'],['The Star Glass','scenes'],['tide gate','tidegate'],['objects','objects']]){
      await search.fill(term);
      assert.equal(await panel.locator('nav a').first().getAttribute('data-mx-to'),id,term);
    }
    await search.fill('no matching material or page');
    assert.equal(await panel.locator('nav a').count(),0);
    await search.press('Escape');
    await panel.waitFor({state:'detached'});
    await p.click('#mx-open');
    await search.fill('open atlas');
    await search.press('ArrowDown');
    assert(await panel.locator('[data-mx-to=atlas]:focus').count());
    await p.keyboard.press('Enter');
    await p.waitForURL(address('atlas')+'*');
    await p.click('#mx-open');
    await search.fill('reading lamp');
    await search.press('Enter');
    await p.waitForURL(address('lamp')+'*');
    if(width<500){
      await p.click('#mx-toggle');
      assert(await p.locator('#mx-sections [data-mx-to=band]').isVisible());
      await p.keyboard.press('Escape');
      assert.equal(await p.getAttribute('#mx-toggle','aria-expanded'),'false');
    }
    await p.click('#mx-open');
    await search.fill('xyz');
    await search.fill('');
    await panel.locator('summary').filter({hasText:'Guides'}).click();
    await panel.locator('[data-mx-to=guides]').click();
    await p.waitForURL(address('guides'));
    await p.click('#mx-header .brand');
    await p.waitForURL(app);
    console.log(width+' px · content skip, directory, ranking, keyboard focus, disclosure and home passed.');
    await p.goto(address('catalog')+'#service');
    const active=p.locator('#cards a[aria-current=true]');
    const check=async()=>{
      await active.waitFor();
      assert.equal(await active.locator('strong').textContent(),await p.textContent('#name'));
    };
    await check();
    await p.getByRole('button',{name:'Wood',exact:true}).click();
    await check();
    assert.match(await p.textContent('#meta'),/^Wood/);
    await p.fill('#find','no-matching-sample');
    assert.equal(await p.locator('#cards a').count(),0);
    assert(await p.locator('#record').isHidden());
    await p.click('#clear');
    assert(await p.locator('#find:focus').count());
    await check();
    await p.getByRole('button',{name:'Metal',exact:true}).click();
    await p.locator('#cards [data-id=worked]').click();
    await check();
    await p.locator('#channels button').nth(1).click();
    await p.click('#solo');
    const url=p.url();
    await p.reload();
    await check();
    assert.equal(await active.getAttribute('data-id'),'worked');
    assert.equal(await p.locator('#channels button').nth(1).getAttribute('aria-pressed'),'true');
    assert(await p.locator('#photo').isHidden());
    if(width<500){
      await p.click('#back');
      assert(await p.locator('#find:focus').count());
      assert.equal(p.url(),url);
    }
    await p.goBack();
    await p.waitForSelector('#cards [data-id=service][aria-current=true]');
    await p.goForward();
    await p.waitForSelector('#cards [data-id=worked][aria-current=true]');
    await p.click('#mx-primary [data-mx-tab=library]');
    await (await navigationLink(p,'#mx-sections [data-mx-to=catalog]')).click();
    await p.waitForURL(url);
    await check();
    console.log(width+' px · filtered catalog, empty results, maps, Back, Forward and return from Library passed.');
  }finally{await p.close()}
}
(async()=>{
  const browser=await launch();
  try{
    if(!process.argv.includes('--layout'))for(const width of [320,1440])await navigate(browser,width);
    if(!process.argv.includes('--links'))await layout(browser);
    assert.equal(issues.length,0,[...new Set(issues)].join('\n'));
    assert.equal(failedResources.size,0,[...failedResources].join('\n'));
  }finally{await browser.close()}
})().catch(err=>{console.error(err);process.exitCode=1});
