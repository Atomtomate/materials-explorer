// Run from Studio. No network or running server required.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {fileURLToPath}=require('node:url');
const studio=path.resolve(__dirname,'../../../../..');
const {launch,file,settle}=require(path.join(studio,'../../../tools/browser.cjs'));
const root=path.join(studio,'.work/study-star_glass/orrery/viewer');
const url=file(path.join(__dirname,'index.html'));
const evidence=JSON.parse(fs.readFileSync(path.join(__dirname,'proofs.js'),'utf8').trim().split(' = ')[1].slice(0,-1));
fs.mkdirSync(root,{recursive:true});
process.chdir(root);
(async()=>{
  const browser=await launch();
  try{
    const context=await browser.newContext({offline:true,acceptDownloads:true});
    const faults=[];
    context.on('request',req=>{if(/^https?:/.test(req.url()))faults.push(req.url());});
    context.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')faults.push(req.url());});
    context.on('weberror',err=>faults.push(err.error().message));
    const page=await context.newPage();
    page.setDefaultTimeout(45000);
    const get=async()=>page.evaluate(async()=>{
      await Promise.all([...document.images].filter(el=>el.getAttribute('src')).map(el=>el.decode()));
      const pick=id=>document.getElementById(id);
      const selected=document.querySelector('[data-model][aria-pressed=true]');
      return {view:pick('image').getAttribute('src'),full:pick('full').getAttribute('href'),
        model:selected.dataset.model,doc:document.documentElement.scrollWidth,
        size:[pick('image').naturalWidth,pick('image').naturalHeight],
        native:[...document.querySelectorAll('.shot img')].map(img=>img.clientWidth).filter(n=>n>0),
        hrefs:[...document.links].map(el=>el.href).filter(url=>url.startsWith('file:'))};
    });
    const check=async(w)=>{
      const state=await get();
      assert.equal(state.view,state.full);
      assert(state.doc<=w,JSON.stringify(state));
      for(const src of state.hrefs)assert(fs.existsSync(fileURLToPath(src)),src);
      if(w===390 || w===1440)assert(state.native.every(n=>n===390),state.native.join());
      return state;
    };
    await page.setViewportSize({width:1440,height:1010});
    await page.goto(url);
    await settle(page);
    const model=(await check(1440)).model;
    for(const entry of Object.values(evidence.frames)){
      if(!['desk','room','pair'].includes(entry.view)||entry.label==='lapped')continue;
      const hash='#model='+entry.label+'&light='+entry.frame+'&view='+entry.view;
      await page.goto(url+hash);
      await page.waitForFunction(src=>document.getElementById('image').getAttribute('src')===src,entry.file);
      const state=await check(1440);
      assert.equal(await page.locator('#builder').getAttribute('href'),entry.label==='held'?'../vitreous/study.py':'study.py');
      assert.deepEqual(state.size,[entry.width,entry.height]);
      assert.equal(state.model,entry.label);
      const available=!!evidence.frames['held-'+entry.frame+'-'+entry.view]&&entry.label!=='held';
      assert.equal(await page.locator('#split').isVisible(),available);
      if(available){
        await page.click('#split');
        await page.focus('#position');
        await page.keyboard.press('ArrowRight');
        assert.equal(await page.locator('#position').inputValue(),'51');
        assert(await page.locator('#seam').isVisible());
        await page.keyboard.press('Home');
        assert(!await page.locator('#seam').isVisible());
        await page.click('#split');
        const ref=entry.label==='almanac'?'chart':'eclipse';
        const base=evidence.frames[ref+'-'+entry.frame+'-'+entry.view];
        const hands=['almanac','chart'].includes(entry.label) && !!base;
        assert.equal(await page.locator('#against').isVisible(),hands);
        if(hands){
          await page.click('#against');
          assert.equal(await page.locator('#original').getAttribute('src'),base.file);
          assert.equal(await page.locator('#names span').first().textContent(),ref==='chart'?'Chart pointers':'Shaded pair');
          assert((await page.url()).includes('&base='+ref));
          await page.reload();
          await settle(page);
          assert(await page.locator('#seam').isVisible());
          assert.equal(await page.locator('#original').getAttribute('src'),base.file);
          await page.click('#split');
          assert.equal(await page.locator('#original').getAttribute('src'),evidence.frames['held-'+entry.frame+'-'+entry.view].file);
          await page.click('#split');
        }
      }
    }
    await page.goto(url+'#model='+model+'&view=desk&light=0615-off');
    await page.waitForSelector('[data-model="'+model+'"][aria-pressed=true]');
    const trial=evidence.frames[model+'-0615-off-desk'];
    const pending=page.waitForEvent('download');
    await page.click('#example');
    const download=await pending;
    const dest=path.join(root,'example.json');
    await download.saveAs(dest);
    assert.deepEqual(JSON.parse(fs.readFileSync(dest,'utf8')),trial.defaults['star-glass']);
    const proofs=page.locator('#proofs');
    assert.equal(await proofs.locator('.shot').count(),2);
    for(const light of ['0000-on','0615-off']){
      const button=page.locator('[data-phone-light="'+light+'"]');
      if(await button.isVisible() && await button.isEnabled())await button.click();
      else if(light!=='0615-off')continue;
      for(const field of ['room','desk']){
        const select=page.locator('[data-phone-view="'+field+'"]');
        if(await select.isVisible() && await select.isEnabled())await select.click();
        else if(field!=='desk')continue;
        await check(1440);
        const shots=await proofs.locator('img').evaluateAll(all=>all.map(el=>el.getAttribute('src')));
        assert.deepEqual(shots,['held',model].map(name=>evidence.frames[name+'-'+light+'-'+field].file));
        await proofs.screenshot({path:'paired-'+field+'-'+light+'.png'});
      }
    }
    const focus=page.locator('#focus');
    const lip=page.locator('#mouth');
    if(await focus.isVisible()){
      for(const light of ['0000-on','0615-off']){
        const button=page.locator('[data-focus-light="'+light+'"]');
        if(await button.isVisible() && await button.isEnabled())await button.click();
        else if(light!=='0615-off')continue;
        const images=await page.locator('#samples img').all();
        const visible=await page.locator('#samples article h3').allTextContents();
        if(evidence.frames['almanac-'+light+'-pair'])assert.deepEqual(visible.slice(0,2),['Original','Linked stars']);
        assert(images.length>=4&&images.length%2===0);
        await check(1440);
        for(const img of images){
          assert((await img.getAttribute('src')).includes(light+'-pair'));
          assert(await img.evaluate(n=>n.clientWidth===n.naturalWidth&&n.clientHeight===n.naturalHeight));
        }
      }
      if(await page.locator('#crossing').isVisible()){
        await page.click('#crossing summary');
        await check(1440);
        if(await page.locator('#wire-options').isVisible()){
          for(const variant of ['chart','flute']){
            await page.click('[data-wire="'+variant+'"]');
            const entry=evidence.frames[variant+'-0615-off-pair'];
            assert.equal(await page.locator('#bare-wire img').getAttribute('src'),entry.file);
          }
          assert.equal(await page.locator('#wire a').getAttribute('href'),evidence.frames['almanac-0615-off-pair'].file);
        }
        if(await page.locator('#follow').isVisible()){
          await page.click('#follow');
          assert.equal(await page.locator('#target').inputValue(),'crossing');
          assert(await page.locator('#locator').isVisible());
          await page.selectOption('#target','');
        }
      }
      if(await lip.isVisible()){
        await page.click('#mouth summary');
        const gate=evidence.frames['lapped-0615-off-pair'];
        const reference=evidence.frames['orbit-0615-off-pair'];
        assert.equal(await page.locator('#rough .slice').getAttribute('href'),reference.file);
        assert.equal(await page.locator('#lapped .slice').getAttribute('href'),gate.file);
        assert.equal(gate.mesh,reference.mesh);
        for(const target of [reference,gate]){
          const delta=Math.abs(target.portCheck[0].deficit).toFixed(1);
          assert((await page.locator('#dark-reading').innerText()).includes(delta));
        }
        const file=page.waitForEvent('download');
        await page.click('#repairfile');
        const d=await file;
        const dest=path.join(root,'normal.json');
        await d.saveAs(dest);
        assert.deepEqual(JSON.parse(fs.readFileSync(dest,'utf8')),gate.defaults['star-glass']);
      }
    }
    const paper=page.locator('#paper');
    if(await paper.isVisible()){
      await page.click('#show-print');
      const entry=evidence.frames['almanac-0615-off-room'];
      for(let run=0;run<2;run++){
        await page.click('[data-trail="'+run+'"]');
        for(let i=1;i<=7;i++){
          await page.click('[data-sample="'+i+'"]');
          for(const role of ['glass','tape']){
            const box=page.locator('#'+role+'-field');
            assert.equal(await box.getAttribute('href'),entry.file);
            const pos=await box.evaluate(el=>{
              const rect=el.getBoundingClientRect();
              const a=el.querySelector('img').getBoundingClientRect();
              const b=el.querySelector('span').getBoundingClientRect();
              return [b.x+b.width*.5-a.x,b.y+b.height*.5-a.y,Math.min(b.left-rect.left,b.top-rect.top,rect.right-b.right,rect.bottom-b.bottom),a.width];
            });
            assert(pos[2]>0 && pos[3]===entry.width);
            const actual=entry.record[run][i-1][role];
            assert(Math.hypot(pos[0]-actual[0],pos[1]-actual[1])<.15,JSON.stringify({role,i,actual,pos}));
          }
        }
      }
      await page.click('[data-sample="0"]');
      assert(!await page.locator('#tape-field span').isVisible());
      await page.click('[data-sample="3"]');
    }
    const cuts=page.locator('#workings');
    if(await cuts.isVisible()){
      await page.click('#show-cut');
      for(const field of ['body','foot','bead','rolled','span','join']){
        await page.click('[data-section="'+field+'"]');
        assert.equal(await page.locator('[data-section="'+field+'"]').getAttribute('aria-pressed'),'true');
        await check(1440);
        const shapes=page.locator('#section-drawing .member');
        assert(await shapes.count()>=4);
        for(const choice of await page.locator('#piece-list button').all()){
          const tag=await choice.getAttribute('data-role');
          await choice.click();
          assert.equal(await choice.getAttribute('aria-pressed'),'true');
          assert(await page.locator('#section-drawing [data-role="'+tag+'"]').count());
          assert(await page.locator('#section-drawing .member').evaluateAll(nodes=>nodes.some(n=>n.style.opacity!=='1')));
        }
        await page.click('#show-all');
        assert(await page.locator('#show-all').isDisabled());
        await cuts.screenshot({path:'section-'+field+'.png'});
      }
    }
    if(await cuts.isVisible()){
      for(const field of ['rolled','span','join','bead']){
        await page.goto(url+'#'+field);
        await page.waitForSelector('[data-section="'+field+'"][aria-pressed=true]');
        assert(await cuts.evaluate(el=>el.open));
      }
      await page.goto(url+'#join');
      await page.waitForSelector('[data-section=join][aria-pressed=true]');
    }
    const moving=await page.locator('#move').isVisible();
    if(moving){
      for(const run of Object.keys(evidence.tracking)){
        const control=page.locator('[data-track="'+run+'"]');
        if(await control.isVisible())await control.click();
        for(const key of ['left','right','centre']){
        await page.selectOption('#target','high');
        await page.click('[data-side="'+key+'"]');
        assert.equal(await page.locator('[data-side="'+key+'"]').getAttribute('aria-pressed'),'true');
        await check(1440);
        assert.equal(await page.locator('#angle').getAttribute('src'),evidence.frames[run+'-'+key].file);
        assert(await page.locator('#drift tr').count()>=3);
        assert.equal(await page.locator('#target').inputValue(),'high');
        const fit=await page.locator('#drift [data-point=high] td').allTextContents();
        assert.equal(fit.length,5);
        assert.equal(fit[2],evidence.tracking[run].high.fittedMm.toFixed(1));
        const reference=evidence.tracking[run].high;
        const expected=key==='centre'?reference.front:reference[key].px;
        const position=await page.locator('#locator').evaluate(t=>{
          const mark=t.getBoundingClientRect();
          const img=document.getElementById('angle');
          const bits=img.getBoundingClientRect();
          return [(mark.left+.5*mark.width-bits.left)/bits.width*img.naturalWidth,
                  (mark.top+.5*mark.height-bits.top)/bits.height*img.naturalHeight];
        });
        assert(Math.hypot(...position.map((x,i)=>x-expected[i]))<.15,JSON.stringify({position,expected}));
        const strip=page.locator('#triplet');
        const files=await strip.locator('img').evaluateAll(imgs=>imgs.map(img=>img.getAttribute('src')));
        assert.deepEqual(files,['left','centre','right'].map(k=>evidence.frames[run+'-'+k].file));
        assert.equal(await strip.locator('[aria-pressed=true]').getAttribute('data-pose'),key);
        for(const target of Object.keys(evidence.tracking[run])){
          await page.selectOption('#target',target);
          const origin=evidence.tracking[run][target].front.map(Math.round);
          await strip.locator('img').evaluateAll(imgs=>Promise.all(imgs.map(img=>img.decode())));
          const points=await strip.locator('img').evaluateAll(imgs=>imgs.map(img=>{
            const frame=img.parentNode.getBoundingClientRect();
            const r=img.getBoundingClientRect();
            if(!r.width||!r.height)throw new Error(JSON.stringify({frame,r,src:img.src}));
            return [(frame.x+frame.width*.5-r.x)/r.width*img.naturalWidth,
                    (frame.y+frame.height*.5-r.y)/r.height*img.naturalHeight];
          }));
          for(const pt of points) assert(Math.hypot(...pt.map((x,i)=>x-origin[i]))<.15,JSON.stringify({pt,origin}));
        }
        await page.selectOption('#target','');
        assert(!await page.locator('#locator').isVisible());
        await strip.locator('[data-pose="left"]').click();
        assert.equal(await page.locator('#angle').getAttribute('src'),evidence.frames[run+'-left'].file);
        await strip.locator('[data-pose="centre"]').click();
        }
      }
    }
    const details=JSON.parse(fs.readFileSync(path.join(__dirname,'diagnostics.js'),'utf8').trim().split(' = ')[1].slice(0,-1));
    if(details['almanac-0615-off-fan']){
      const cases=['held','almanac','no-vault'].filter(tag=>details[tag+'-0615-off-fan']);
      await page.goto(url+'#fan');
      assert(await page.locator('#fan').evaluate(node=>node.open));
      for(const exposure of cases){
        const ref=details[exposure+'-0615-off-fan'];
        await page.click('[data-fan="'+exposure+'"]');
        assert.equal(await page.locator('#inside-link').getAttribute('href'),ref.file);
        assert.equal(await page.locator('#inside').getAttribute('src'),ref.file);
        if(exposure==='held'){
          assert(!await page.locator('#sight').isVisible());
          continue;
        }
        for(const target of ['panel','core','both','between']){
          await page.click('[data-spot="'+target+'"]');
          const loc=await page.evaluate(()=>{
            const a=document.getElementById('inside').getBoundingClientRect();
            const r=document.getElementById('sight').getBoundingClientRect();
            return [1080*(r.left+r.width*.5-a.left)/a.width,936*(r.top+r.height*.5-a.top)/a.height];
          });
          const [x,y]=ref.choices[target].location;
          assert(Math.hypot(loc[0]-x-.5,loc[1]-y-.5)<.2,JSON.stringify({loc,x,y}));
          assert.equal(await page.locator('#path-plate').getAttribute('data-point'),target);
          assert(await page.locator('#path-plate [data-layer=mirror]').count());
          assert.equal((await page.locator('#path-plate [data-layer=core]').count())>0,['core','both'].includes(target));
          const bits=await page.locator('.patches img:visible').evaluateAll(nodes=>nodes.map(el=>{
            const r=el.parentNode.getBoundingClientRect();
            const p=el.getBoundingClientRect();
            return [r.x+r.width*.5-p.x,r.y+r.height*.5-p.y,p.width,p.height,el.getAttribute('src')];
          }));
          assert.equal(bits.length,cases.length);
          for(const [i,value] of bits.entries()){
            assert(Math.hypot(value[0]-x-.5,value[1]-y-.5)<.2,JSON.stringify({value,x,y}));
            assert(value[2]===1080 && value[3]===936);
            assert.equal(value[4],details[['held','almanac','no-vault'][i]+'-0615-off-fan'].file);
          }
          assert((await page.locator('#inside-score').innerText()).includes(String(Math.round(ref.choices[target].luma))));
        }
      }
      await page.click('[data-fan="almanac"]');
      await page.click('[data-spot="panel"]');
    }
    await page.goto(url+'#density');
    assert(await page.locator('#density').evaluate(node=>node.open));
    for(const id of ['held','almanac']){
      await page.click('[data-density="'+id+'"]');
      const urls=await page.locator('.density-pair a').evaluateAll(nodes=>nodes.map(el=>el.getAttribute('href')));
      assert.deepEqual(urls,['plates/'+id+'-0615-off-pair.webp','plates/'+id+'-0615-off-fan.webp']);
    }
    await page.goto(url+'#inlet');
    assert(await page.locator('#inlet').evaluate(node=>node.open));
    for(const [id,count] of [['all',7],['foot',3],['cup',5]]){
      await page.click('[data-inlet="'+id+'"]');
      const group=page.locator('svg[data-inlet-view="'+id+'"]');
      assert.equal(await group.count(),2);
      assert.equal(await group.locator('path[data-inlet-part]').count(),count*2);
      const positions=await group.locator('[data-inlet-part="stem"]').evaluateAll(list=>list.map(x=>x.getAttribute('d')));
      assert.equal(positions.length,2);
      assert.notEqual(positions[0],positions[1]);
      if(id!=='cup'){
        const dish=await group.locator('[data-inlet-part="dish"]').evaluateAll(list=>list.map(x=>x.getAttribute('d')));
        assert.equal(dish[0],dish[1]);
      }
    }
    await page.click('[data-inlet="all"]');
    await page.goto(url+'#numerals');
    assert(await page.locator('#numerals').evaluate(node=>node.open));
    for(const [key,blue] of ['0.469','0.470','0.472','0.465'].entries()){
      await page.click('[data-stroke="'+key+'"]');
      const part=page.locator('#number-shape');
      for(const state of ['empty','seated']){
        await page.click('[data-letter="'+state+'"]');
        assert.equal(await part.locator('[data-zone="ivory"]').count(),state==='empty'?0:4);
        assert.equal(await part.locator('[data-zone="blue"]').count(),1);
        assert.equal(await part.locator('[data-zone="silver"]').count(),1);
        assert((await part.getAttribute('aria-label')).includes(blue+' mm'));
      }
    }
    await page.click('[data-stroke="2"]');
    const edge=details['no-vault-0615-off-fan']?.edge;
    if(edge){
      await page.goto(url+'#edge');
      assert(await page.locator('#edge').evaluate(node=>node.open));
      assert.equal(await page.locator('#edge-profile polyline').count(),2);
      const slider=page.locator('#edge-distance');
      await slider.focus();
      for(const [key,i] of [['Home',0],['ArrowRight',1],['End',50],['ArrowLeft',49]]){
        await slider.press(key);
        assert.equal(await slider.inputValue(),String(edge.offset[i]));
        assert.equal(await page.locator('#edge-lit').textContent(),String(Math.round(edge.lit[i])));
        assert.equal(await page.locator('#edge-dim').textContent(),String(Math.round(edge.dark[i])));
        const xy=await page.locator('.edge-exposures .field img').evaluateAll(imgs=>imgs.map(img=>{
          const p=img.getBoundingClientRect(),q=img.nextElementSibling.getBoundingClientRect();
          return [q.x+q.width/2-p.x,q.y+q.height/2-p.y,p.width,p.height];
        }));
        for(const [x,y,w,h] of xy){
          assert(Math.abs(x-625.5)<1&&Math.abs(y-502.5-edge.offset[i])<1&&w===1080&&h===936);
        }
      }
      await slider.fill('0');
    }
    if(details['terminal-0615-off-pair']){
      await page.goto(url+'#terminal');
      assert(await page.locator('#terminal').evaluate(node=>node.open));
      const savedTip=page.waitForEvent('download');
      await page.click('#tip-choice');
      const tip=await savedTip;
      assert.equal(tip.suggestedFilename(),'star-glass-terminal.json');
      const out=path.join(root,tip.suggestedFilename());
      await tip.saveAs(out);
      assert.deepEqual(JSON.parse(fs.readFileSync(out,'utf8')),details['terminal-0615-off-pair'].defaults['star-glass']);
      for(const time of ['0615-off','0000-on']){
        if(!details['terminal-'+time+'-desk'])continue;
        if(await page.locator('#terminal-light').isVisible())await page.click('[data-end-light="'+time+'"]');
        for(const view of ['room','desk','pair']){
          await page.click('[data-terminal="'+view+'"]');
          const row=details['terminal-'+time+'-'+view];
          const expected=evidence.frames['almanac-'+time+'-'+view];
          const href=await page.locator('#tip-choice').getAttribute('href');
          assert.deepEqual(JSON.parse(decodeURIComponent(href.split(',')[1])),row.defaults['star-glass']);
          const boxes=[];
          for(const [role,data] of [['fixed',expected],['turned',row]]){
            const clip=page.locator('#tip-'+role);
            const target=await clip.getAttribute('href');
            assert(target.endsWith(data.file));
            boxes.push(await clip.evaluate(el=>{
              const a=el.getBoundingClientRect(),b=el.querySelector('img').getBoundingClientRect();
              return [a.x+a.width/2-b.x,a.y+a.height/2-b.y,b.width,b.height];
            }));
          }
          assert.deepEqual(boxes[0].map(Math.round),boxes[1].map(Math.round));
          assert(boxes[0][2]===row.width && boxes[0][3]===row.height);
          assert(Math.abs(boxes[0][0]-(482-row.rect[0])*row.factor)<.2);
          assert(Math.abs(boxes[0][1]-(262.625-row.rect[1])*row.factor)<.2);
          assert.equal(await page.locator('#terminal-size').isVisible(),view!=='pair');
          assert.equal(await page.locator('#terminal-focus').isVisible(),view==='pair');
          if(view==='pair'){
            for(const [role,x,y] of [['return',1338.5,670.5],['link',1333.5,698.5]]){
              await page.click('[data-end-focus="'+role+'"]');
              const clips=await page.locator('.tip-pair .field').evaluateAll(elements=>elements.map(el=>{
                const m=el.querySelector('.tip-mark').getBoundingClientRect();
                const p=el.querySelector('img').getBoundingClientRect();
                return [(m.x+m.width/2-p.x)/6,(m.y+m.height/2-p.y)/6,p.width,p.height];
              }));
              for(const [u,v,w,h] of clips){
                assert(Math.abs(u-x)<.1&&Math.abs(v-y)<.1&&w===8136&&h===7380);
              }
              assert(await page.locator('#ghost-proof').isVisible());
            }
            await page.click('[data-end-focus="end"]');
            assert(!await page.locator('.tip-pair .tip-mark').first().isVisible());
          }
          if(view!=='pair'){
            await page.click('[data-end-size="390"]');
            await check(1440);
            const widths=await page.locator('.tip-pair .field img').evaluateAll(nodes=>nodes.map(el=>el.clientWidth));
            assert.deepEqual(widths,[390,390]);
            const text=await page.locator('#end-score').textContent();
            assert(text.includes(String(Math.round(row.terminal['390'].separation))));
            assert(text.includes(row.span.terminal['390'][0].toFixed(2)));
            await page.click('[data-end-size="native"]');
          }
        }
      }
      if(await page.locator('#terminal-light').isVisible())await page.click('[data-end-light="0615-off"]');
    }
    for(const width of [1440,1080,941,768,390,320]){
      await page.setViewportSize({width,height:width<500?881:1010});
      await page.evaluate(()=>scrollTo(0,0));
      await settle(page);
      await check(width);
      const matching=await page.evaluate(()=>{
        const both=Array.from(document.querySelectorAll('.density-pair .field'));
        return both.map(el=>{
          const a=el.getBoundingClientRect(),b=el.querySelector('img').getBoundingClientRect();
          return [a.x+a.width/2-b.x,a.y+a.height/2-b.y,b.width,b.height,a.width,a.height];
        });
      });
      const controls=await page.locator('#density .toggle').boundingBox();
      assert(controls.width>Math.min(width-70,264));
      const inside=await page.locator('#density .toggle').evaluate(e=>e.scrollWidth-e.clientWidth);
      assert(inside<=1);
      assert.deepEqual(matching[0].slice(0,4).map(Math.round),[384,672,1356,1230]);
      assert.deepEqual(matching[1].slice(0,4).map(Math.round),[180,156,360,312]);
      assert(Math.abs(matching[0][4]-matching[1][4])<.1&&matching[1][4]<=360.1&&matching[1][5]<=312.1);
      if(await paper.isVisible()){
        const rest=await page.evaluate(()=>{
          // Measure every glass and print ring at this width. Restore selection.
          const found=(query)=>document.querySelector(query);
          const selected=q=>found('['+q+'][aria-pressed=true]');
          const old=[selected('data-trail'),selected('data-sample')];
          const margins=[];
          for(const row of document.querySelectorAll('[data-trail]')){
            row.click();
            for(const b of document.querySelectorAll('[data-sample]:not([data-sample="0"])')){
              b.click();
              for(const outer of document.querySelectorAll('.paper-crops .field')){
                const a=outer.getBoundingClientRect(),r=outer.querySelector('span').getBoundingClientRect();
                margins.push(Math.min(r.left-a.left,r.top-a.top,a.right-r.right,a.bottom-r.bottom));
              }
            }
          }
          old.forEach(b=>b.click());
          return [margins.length,Math.min(...margins)];
        });
        assert(rest[0]===28 && rest[1]>0,JSON.stringify({width,rest}));
      }
      if(width===1440 || width===390 || width===320){
        await page.screenshot({path:'viewer-'+width+'.png'});
        await page.locator('#phone').screenshot({path:'phone-'+width+'.png'});
        if(await focus.isVisible())await focus.screenshot({path:'focus-'+width+'.png'});
        if(await cuts.isVisible())await cuts.screenshot({path:'section-'+width+'.png'});
        if(await paper.isVisible())await paper.screenshot({path:'paper-'+width+'.png'});
        if(await page.locator('#density').isVisible())await page.locator('#density').screenshot({path:'density-'+width+'.png'});
        if(await page.locator('#inlet').isVisible()){
          for(const id of ['all','foot','cup']){
            await page.click('[data-inlet="'+id+'"]');
            await page.locator('#inlet').screenshot({path:'inlet-'+id+'-'+width+'.png'});
          }
          await page.click('[data-inlet="all"]');
        }
        if(await page.locator('#fan').isVisible())await page.locator('#fan').screenshot({path:'fan-'+width+'.png'});
        if(await lip.isVisible())await lip.screenshot({path:'ports-'+width+'.png'});
        if(await page.locator('#terminal').isVisible()){
          await page.locator('#terminal').screenshot({path:'tip-'+width+'.png'});
          await page.click('[data-terminal="desk"]');
          await page.click('[data-end-size="390"]');
          await check(width);
          const sizes=await page.locator('.tip-pair img').evaluateAll(nodes=>nodes.map(el=>el.clientWidth));
          assert.deepEqual(sizes,[Math.min(width,390),Math.min(width,390)]);
          await page.locator('#terminal').screenshot({path:'tip-desk-'+width+'.png'});
          await page.click('[data-end-size="native"]');
          await page.click('[data-terminal="pair"]');
        }
        if(moving){
          const hasCrossing=await page.locator('#target option[value=crossing]').count();
          await page.selectOption('#target',hasCrossing?'crossing':'high');
          await page.locator('#move').screenshot({path:'angle-'+width+'.png'});
          await page.selectOption('#target','');
        }
      }
      const trials=page.locator('#trials summary');
      if(await trials.isVisible()){
        await trials.click();
        await check(width);
        assert.equal(await page.locator('#tests img:visible').count(),(await page.locator('[data-model]').count())-2);
        await trials.click();
      }
      if(await page.locator('#chooser').isVisible()){
        const names=await page.locator('#interior option').evaluateAll(nodes=>nodes.map(n=>n.value));
        for(const name of names){
          await page.selectOption('#interior',name);
          assert.equal((await check(width)).model,name);
        }
        await page.click('#following');
        assert.equal((await check(width)).model,names[0]);
        await page.click('#previous');
        assert.equal((await check(width)).model,names.at(-1));
        assert.equal(await page.locator('#interior').inputValue(),names.at(-1));
      }else for(const button of await page.locator('[data-model]').all()){
        await button.click();
        await check(width);
      }
    }
    for(const which of ['view','light']){
      for(const button of await page.locator('[data-'+which+']:visible:enabled').all()){
        await button.click();
        assert.equal(await button.getAttribute('aria-pressed'),'true');
        await check(320);
      }
    }
    // The global bar supplies its own scroll padding. A local jump must
    // leave the relevant controls under it, including on a phone.
    const arrival=await context.newPage();
    for(const width of [390,1440]){
      await arrival.setViewportSize({width,height:width===390?844:1010});
      for(const key of ['move','fan','edge','density','terminal','shoulder','inlet','paper','join','numerals']){
        if(key==='edge'&&!edge)continue;
        if(key==='shoulder'&&!details['terminal-0000-on-pair'])continue;
        if(key==='terminal' && !details['terminal-0615-off-pair'])continue;
        if(key==='fan' && !details['almanac-0615-off-fan'])continue;
        await arrival.goto('about:blank');
        await arrival.goto(url+'#'+key);
        await settle(arrival);
        const status=await arrival.evaluate(async name=>{
          await Promise.all([...document.images].filter(el=>el.getAttribute('src')).map(el=>el.decode()));
          const root=document.getElementById(name==='join'?'workings':name==='shoulder'?'terminal':name);
          const nav=document.getElementById('mx-header');
          return {
            key:name,width:innerWidth,top:root.getBoundingClientRect().top-(nav?nav.getBoundingClientRect().bottom:0),
            open:root.tagName!=='DETAILS'||root.open,
            end:document.querySelector('#target').getBoundingClientRect().bottom
          };
        },key);
        assert(status.open&&status.top>=-1&&status.top<=35,JSON.stringify(status));
        if(key==='shoulder'){
          assert.equal(await arrival.locator('[data-end-focus="return"]').getAttribute('aria-pressed'),'true');
          assert.equal(await arrival.locator('[data-end-light="0000-on"]').getAttribute('aria-pressed'),'true');
        }
        if(key==='move' && width===390)assert(status.end<=844,JSON.stringify(status));
        await arrival.screenshot({path:'arrival-'+key+'-'+width+'.png'});
      }
    }
    await arrival.close();
    assert.deepEqual(faults,[]);
    console.log('Offline. '+Object.keys(evidence.frames).length+' registered views, '+Object.keys(details).length+' diagnostics, six widths, '+(moving?'three orbit poses, ':'')+'keyboard comparison, model settings and links passed.');
  }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
