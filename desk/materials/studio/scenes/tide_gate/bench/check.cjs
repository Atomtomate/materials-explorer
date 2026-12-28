'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {fileURLToPath}=require('node:url');
const {launch,file}=require('../../../../../../tools/browser.cjs');
const guide=require('../guide.js');
const review=require('../review.js');
const out=path.resolve(process.argv[2]||'.work/tide-gate');
const portable=process.argv.includes('--portable'),quick=process.argv.includes('--quick');
const source=portable?path.join(out,'The Tide Gate.html'):path.resolve(__dirname,'../index.html');
const visit=async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await launch();
  try{
    const page=await browser.newPage({viewport:{width:1480,height:960},offline:true});
    const faults=[],links=new Set(),seen=new Set();
    page.setDefaultTimeout(25000);
    page.on('pageerror',e=>{faults.push(e.message);console.log('Page error',e.message);});
    page.on('requestfailed',r=>faults.push(r.url().slice(0,132)));
    page.on('request',r=>{if(/^https?:/.test(r.url()))faults.push(r.url());});
    const start=file(source);
    const shot=async(name,fullPage=false)=>{
      if(fullPage)await page.evaluate(async()=>{
        window.scrollTo({top:0,left:0,behavior:'instant'});
        await new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)));
      });
      return page.screenshot({path:path.join(out,(portable?'single-':'gate-')+name+'.png'),fullPage});
    };
    const ready=async (id='harbour',key=null)=>{
      await page.waitForFunction(([id,key])=>{
        const area=document.getElementById(id);
        if(!area||area.hidden)return false;
        const frame=area.querySelector('.frame');
        if(!frame)return true;
        if(!frame.querySelector('.error').hidden)throw Error(frame.querySelector('.error').textContent);
        return frame.getAttribute('aria-busy')==='false'&&(!key||[...frame.querySelectorAll('img')].some(im=>im.dataset.key===key));
      },[id,key]);
      const state=await page.evaluate(id=>{
        const area=document.getElementById(id);
        const pictures=[...area.querySelectorAll('.frame img')];
        return {
          wide:document.documentElement.scrollWidth-innerWidth,
          loaded:pictures.every(im=>im.alt&&im.naturalWidth===TideGate.plates[im.dataset.key].width),
          current:document.querySelector('#route [aria-current]')?.dataset.route,
          keys:pictures.map(im=>im.dataset.key),
          bad:/\b(NaN|Infinity|undefined)\b/.test(area.innerText),
          hrefs:[...document.links].filter(a=>!a.hidden&&!a.download&&a.href).map(a=>a.href).filter(u=>u.length<300)
        };
      },id);
      assert(state.wide<=1,'Overflow '+id+' by '+state.wide);
      assert(state.loaded&&!state.bad,id+' text and images');
      assert.equal(state.current,id==='blind'?'study':id);
      state.keys.forEach(k=>seen.add(k));
      state.hrefs.forEach(u=>links.add(u));
    };
    const jump=async(hash,pageId,k)=>{
      await page.evaluate(h=>{window.location.hash=h;},hash);
      await ready(pageId,k);
    };
    const click=async selector=>{await page.click(selector);await ready();};
    const mosaic=async()=>page.evaluate(()=>{
      const canvas=document.querySelector('#panorama canvas');
      if(canvas.hidden)return null;
      const data=canvas.getContext('2d').getImageData(0,0,canvas.width,canvas.height).data;
      let total=0;
      for(let i=0;i<data.length;i+=4)total+=data[i]+data[i+1]+data[i+2];
      return total;
    });
    await page.goto(start,{waitUntil:'domcontentloaded'});
    await ready('harbour','dawn');
    await page.evaluate(()=>document.fonts.ready);
    await shot('dawn');
    // Keep the filmstrip buttons separate from the notebook's previous/next links.
    await click('#earlier');await ready('harbour','night');
    await click('#later');await ready('harbour','dawn');
    await click('#play');await ready('harbour','day');
    assert.equal(await page.locator('#play').getAttribute('aria-pressed'),'true');
    await click('#play');
    assert.equal(await page.locator('#play').getAttribute('aria-pressed'),'false');
    await click('#clock [data-choice=day]');
    assert.equal(await page.locator('#circuits button:disabled').count(),8);
    assert.equal(await page.locator('#circuits [aria-pressed=true]').count(),0);
    await click('#pins');
    assert.equal(await page.locator('.pins a:visible').count(),7);
    await shot('day');
    await click('#pins');
    await click('#clock [data-choice=night]');
    await click('#format [data-choice=split]');
    await page.selectOption('#against-light','dawn');
    await ready('harbour','dawn');
    await ready('harbour','night');
    assert.match(page.url(),/[&]ref=dawn/);
    await page.selectOption('#against-light','art');
    await ready('harbour','night-art');
    await page.locator('#panorama input').press('Home');
    assert.equal(await page.locator('#panorama input').inputValue(),'0');
    await page.locator('#panorama input').press('End');
    assert.equal(await page.locator('#panorama input').inputValue(),'100');
    await page.locator('#panorama input').press('Home');
    for(let i=0;i<5;i++)await page.locator('#panorama input').press('PageUp');
    await shot('compare');
    await click('#format [data-choice=model]');
    await click('#isolate');
    assert.equal(await page.locator('#circuits [aria-pressed=true]').count(),1);
    const intensity={};
    for(const [id] of guide.circuits){
      await click('[data-lamp="'+id+'"]');
      const value=await mosaic();
      assert(value>0,id+' missing in light desk');
      intensity[id]=value;
    }
    assert.equal(new Set(Object.values(intensity)).size,8);
    await click('[data-lamp="Near"]');
    await shot('beam');
    await click('#base input');
    const boosted=await mosaic();
    assert(boosted>intensity.Near);
    const link=page.url();
    await click('#all');
    assert.equal(await mosaic(),null);
    await page.goto(link);
    await page.waitForFunction(()=>!document.querySelector('#panorama canvas').hidden);
    await ready();
    assert.equal(await mosaic(),boosted);
    if(review.light.lens?.length){
      assert.deepEqual([...review.light.lens].sort(),['dawn','day','night']);
      await click('#lens [data-choice="12"]');
      const nightScatter=await mosaic();
      assert(nightScatter>0&&nightScatter!==boosted);
      const optical=page.url();
      assert.match(optical,/scatter=12/);
      await click('#lens [data-choice="1"]');
      assert.notEqual(await mosaic(),nightScatter);
      await click('#lens [data-choice="0"]');
      assert.equal(await mosaic(),boosted);
      await page.goto(optical);
      await page.waitForFunction(()=>document.querySelector('#lens button[data-choice="12"]').getAttribute('aria-pressed')==='true');
      await ready();
      assert.equal(await mosaic(),nightScatter);
      await shot('beam-lens');
      await click('#clock [data-choice=day]');
      assert.equal(await page.locator('#circuits button:disabled').count(),8);
      assert.equal(await page.locator('#circuits [aria-pressed=true]').count(),0);
      assert(await mosaic()>nightScatter);
      await click('#clock [data-choice=night]');
      assert.equal(await mosaic(),nightScatter);
      await click('#all');
      await click('#lens [data-choice="4"]');
      await shot('night-lens');
      await click('#lens [data-choice="0"]');
      await ready('harbour','night');
    }
    await click('#natural');
    if(!review.draft)await ready('harbour','night-unlit');
    await click('#all');
    await click('#clock [data-choice=dawn]');
    if(!review.draft){
      await click('#natural');await ready('harbour','dawn-unlit');
      await click('#all');await ready('harbour','dawn');
    }
    await click('[data-lamp="Pilot"]');
    assert.equal(await page.locator('#circuits [aria-pressed=true]').count(),7);
    assert(await mosaic()>0);
    await click('#all');
    await click('.plate-area .expand');
    assert(await page.locator('body').evaluate(n=>n.classList.contains('expanded')));
    await page.keyboard.press('Escape');
    assert(!await page.locator('body').evaluate(n=>n.classList.contains('expanded')));
    await jump('detail=locker','study','locker-1');
    await shot('locker');
    if(review.locker?.disks){
      await page.click('#sampling [data-mark=strips]');
      assert.equal(await page.locator('#locations polygon').count(),2);
      assert.match(await page.textContent('#readout'),/17,712/);
      await shot('strips');
      await page.click('#sampling [data-mark=centres]');
      assert.equal(await page.locator('#locations circle').count(),31);
      assert.equal(await page.locator('#locations .aqua').count(),1);
      await page.click('#sampling [data-mark="203"]');
      assert.match(page.url(),/[&]marks=203/);
      assert.match(await page.textContent('#readout'),/3\.9642/);
      await shot('fleck');
      await page.click('#enlarge-area');
      assert.match(page.url(),/[&]zoom=203/);
      const zoomReadout=()=>page.locator('#study-frame').evaluate(n=>[...n.querySelectorAll('img,#locations')].map(t=>getComputedStyle(t).transform));
      const crop=await zoomReadout();
      assert.equal(crop.length,3);
      assert.equal(new Set(crop).size,1);
      assert(crop[0].startsWith('matrix(4.5,'));
      await shot('zoom-fleck');
      await page.click('#sampling [data-mark=off]');
      assert.equal(await page.locator('#locations').isVisible(),false);
      assert.equal((await zoomReadout())[0],crop[0]);
      const location=page.url();
      await page.goto(location);
      await ready('study','locker-1');
      assert.deepEqual((await zoomReadout()).slice(0,2),crop.slice(0,2));
      await page.click('#sampling [data-mark="203"]');
      assert.deepEqual(await zoomReadout(),crop);
      assert(Math.abs(Number(await page.inputValue('#study-frame input'))-50)>=7);
      const label=await page.locator('#locations text').boundingBox();
      const bounds=await page.locator('#study-frame .reel').boundingBox();
      assert(label.y>bounds.y&&label.x+label.width<bounds.x+bounds.width);
      await page.click('#enlarge-area');
      assert.deepEqual(await zoomReadout(),['none','none','none']);
      await jump('detail=locker&marks=132&a=1&b=2','study','locker-2');
      assert.match(await page.textContent('#readout'),/91\/197 rays/);
    }
    for(const id of Object.keys(guide.stops)){
      const topic=guide.stops[id];
      await jump('study='+id,'study',id+'/'+topic.start[1]);
      await page.click('#swap');
      await ready('study');
      assert.equal(await page.inputValue('#left'),topic.start[1]);
      assert(!await page.locator('#sampling').isVisible());
      const study=review.studies[id];
      assert.equal(await page.locator('#refs a').count(),study.sources.length);
      assert.equal(await page.locator('#left option').count(),study.plates.length);
      if(!quick)for(const {key} of study.plates){
        await page.selectOption('#right',key.slice(id.length+1));await ready('study',key);
      }
      if(['sky','glass','fluids'].includes(id)){
        await jump('study='+id,'study',id+'/'+topic.start[1]);await shot(id);
      }
      await page.click('#mode [data-choice=b]');
      await ready('study');
      assert.equal(await page.locator('#study-frame img').count(),1);
    }
    for(const p of review.pairs){
      await jump('detail='+p.tag,'study',p.tag+'-1');
      if(p.tag==='shallows')await shot('shallows');
      if(p.zones){
        await page.click('#sampling [data-mark=treads]');
        assert.equal(await page.locator('#locations path.footprint').count(),5);
        assert(!await page.locator('[data-mark="203"]').isVisible());
        await shot('masks',true);
        await page.click('#sampling [data-mark=step2]');
        assert.equal(await page.locator('#locations path.footprint').count(),1);
        assert.match(await page.textContent('#readout'),/9\.87 levels/);
        assert.match(page.url(),/marks=step2/);
        await page.click('#sampling [data-mark=off]');
        assert.equal(await page.locator('#locations path').count(),0);
      }
      if(p.sites){
        assert.equal(await page.locator('#sampling [data-site]').count(),p.sites.length);
        assert(!await page.locator('[data-mark="203"]').isVisible());
        assert(!await page.locator('[data-mark="treads"]').isVisible());
        assert(await page.locator('#enlarge-area').isVisible());
        for(const [j,site] of p.sites.entries()){
          await page.click('#sampling [data-site][data-mark="'+site.key+'"]');
          assert.equal(await page.locator('#locations path,#locations circle').count(),
            site.shapes.reduce((n,k)=>n+1+(k.ring?.[2]>0?1:0),0));
          assert.equal(await page.textContent('#readout strong'),site.name);
          assert.equal(await page.textContent('#readout span'),site.explain);
          assert.equal(new URL(page.url()).hash.includes('marks='+site.key),true);
          if(!j)await shot(p.tag+'-sample',true);
          if(p.tag==='passage'){
            if(!j)await page.click('#enlarge-area');
            assert.equal(new URLSearchParams(new URL(page.url()).hash.slice(1)).get('zoom'),site.key);
            const c=await page.locator('#study-frame').evaluate(n=>[...n.querySelectorAll('img,#locations')].map(t=>getComputedStyle(t).transform));
            assert.equal(new Set(c).size,1);
            assert.notEqual(c[0],'none');
            if(!j)await shot('zoom-stair');
          }
        }
        await page.click('#sampling [data-mark=off]');
        assert.equal(await page.locator('#locations > *').count(),0);
      }else assert.equal(await page.locator('#sampling [data-site]').count(),0);
      const compare=async(a,b)=>{
        const readings=page.locator('#pair-reading');
        assert.equal(await readings.isVisible(),!!p.readings);
        if(!p.readings)return;
        const expected=[a,b].map((k,i)=>'AB'[i]+' · '+p.labels[k]);
        assert.deepEqual(await readings.locator('thead th').allTextContents(),['Measurement',...expected]);
        assert.deepEqual(await readings.locator('tbody td').allTextContents(),
          p.readings.rows.flatMap((_,i)=>[a,b].map(k=>String(p.readings.columns[k][i]))));
      };
      await compare(0,1);
      if(p.workshop||p.secondary){
        if(p.tag==='routes'){
          assert.match(await page.textContent('#pair-reading'),/7,330 \/ 60,086/);
          await shot('routes',true);
        }
        assert.equal(await page.textContent('#series'),p.series);
        assert.equal(await page.locator('#shelves a[href="#detail='+p.tag+'"]').count(),1);
        assert.equal(await page.locator('#related a[href="#detail='+p.tag+'"]').count(),0);
        if(p.tag==='direct'||p.tag==='glare'){
          const row=p.tag==='direct'?'5.94%':'34.07';
          assert((await page.textContent('#pair-reading')).includes(row));
          await shot(p.tag,true);
        }
        if(p.tag==='spacing')await shot('spacing',true);
        if(p.tag==='cuts')await shot('cuts',true);
        await page.click('#swap');await ready('study');await compare(1,0);
        for(const [name,left,right] of p.matches.length>1?p.matches:[]){
          await page.locator('#presets').getByRole('button',{name,exact:true}).click();
          await ready('study',p.tag+'-'+right);
          await compare(Number(left),Number(right));
        }
      }
      if(!quick)for(let i=0;i<p.labels.length;i++){
        await page.selectOption('#right',String(i));await ready('study',p.tag+'-'+i);
      }
    }
    for(const [id] of guide.paintings){
      await jump('view=art&plate='+id,'art',id);
    }
    await shot('art');
    await jump('view=ledger','ledger');
    await shot('ledger');
    assert.equal(await page.locator('#register article').count(),7);
    assert.equal(await page.locator('#register .ruling h3').count(),7);
    assert.equal(await page.locator('#register .evidence').count(),7);
    const chapters=Object.values(guide.sections).flat().filter(([,tags])=>tags.some(id=>review.pairs.some(p=>p.tag===id)));
    assert(chapters.length>=6);
    assert.equal(await page.locator('#shelves .routes').count(),chapters.length);
    const checks=Object.values(guide.decisions).map(d=>'#'+d.proof[0]);
    assert.deepEqual(await page.locator('#register .evidence').evaluateAll(nodes=>nodes.map(a=>a.getAttribute('href'))),checks);
    await page.locator('#register .evidence').nth(2).click();
    await page.waitForURL(url=>url.hash==='#'+guide.decisions.water.proof[0]);
    await page.locator('#related details[open] a[href="#detail=inspection-dawn"]').click();
    await page.waitForURL(/detail=inspection-dawn/);
    await jump('detail=indigo-close','study','indigo-close-1');
    await page.locator('#related details[open] a[href="#detail=approach"]').click();
    await page.waitForURL(/detail=approach/);
    await jump('view=ledger','ledger');
    assert.equal(await page.locator('#audit tbody tr').count(),9);
    const sitting=review.pairs.find(p=>p.tag==='globe');
    if(sitting?.blind){
      const letter=(p,k)=>p.tag+'-'+p.blind[k];
      await jump('view=blind','blind',letter(sitting,'A'));
      assert(await page.locator('#key-sheet').isHidden());
      assert.equal(await page.locator('#four-crowns button').count(),4);
      assert.doesNotMatch(await page.innerText('#blind'),/cool|clear|return/i);
      await page.locator('#vote').click();
      await page.keyboard.press('d');
      await ready('blind',letter(sitting,'D'));
      await page.locator('#vote').click();
      assert.equal(await page.locator('#ballot-box div:first-child strong').textContent(),'A · D');
      await shot('jury',true);
      const pm=review.pairs.find(p=>p.tag==='globe-dawn');
      await page.locator('#sittings [data-choice=dawn]').click();
      await ready('blind',letter(pm,'A'));
      await page.locator('#four-crowns [data-letter=B]').click();
      await ready('blind',letter(pm,'B'));
      await page.locator('#vote').click();
      assert.equal(await page.locator('#ballot-box div:nth-child(2) strong').textContent(),'B');
      assert.match(page.url(),/hour=dawn&letter=B/);
      await page.locator('#reveal').click();
      assert(await page.locator('#key-sheet').isVisible());
      assert(await page.locator('#vote').isDisabled());
      assert.equal(await page.locator('#ballot-tables .picked').count(),3);
      assert.deepEqual(await page.locator('#ballot-tables .picked span:nth-child(2)').allTextContents(),
        [sitting.labels[sitting.blind.A],sitting.labels[sitting.blind.D],pm.labels[pm.blind.B]]);
      await shot('jury-key',true);
      await page.locator('#reveal').click();
      assert(await page.locator('#key-sheet').isHidden());
      assert(await page.locator('#vote').isEnabled());
      await page.locator('#reveal').click();
      await page.locator('#ballot-tables a').first().click();
      await ready('study',letter(sitting,'D'));
      assert.equal(await page.locator('#left').inputValue(),sitting.blind.A);
      assert.equal(await page.locator('#right').inputValue(),sitting.blind.D);
    }
    for(const [w,h] of [[1152,830],[886,1024],[390,844],[320,736]]){
      await page.setViewportSize({width:w,height:h});
      await jump('view=harbour&mood=night','harbour','night');
      await shot('w'+w);
      if(sitting?.blind){
        await jump('view=blind&hour=day&letter=C','blind','globe-'+sitting.blind.C);
        if(w===390)await shot('phone-jury',true);
      }
      await jump('study=dust','study','dust/field');
      if(w===390)await shot('phone-dust');
      if(review.pairs.some(p=>p.tag==='spacing')){
        await jump('detail=spacing&a=4&b=3','study','spacing-3');
        if(w===390)await shot('phone-spacing',true);
      }
      await jump('study=fluids','study','fluids/field');
      await jump('view=art&plate=day-art','art','day-art');
      await jump('view=ledger','ledger');
    }
    for(const u of links){
      if(u.startsWith('file:')){
        const filename=fileURLToPath(u);
        assert(fs.existsSync(filename),'Missing '+filename);
        if(portable)assert.equal(path.resolve(filename),source);
      }else assert(u.startsWith('https:'),'Unexpected URL '+u.slice(0,100));
    }
    assert.deepEqual(faults,[]);
    if(!quick)assert.deepEqual([...seen].sort(),Object.keys(review.plates).sort());
    console.log(portable?'Single file':'Native folder',seen.size,'plates',links.size,'links',
      'plus eight isolated light groups, hash restoration and five sizes');
  }finally{await browser.close();}
};
visit().catch(e=>{console.error(e);process.exitCode=1;});
