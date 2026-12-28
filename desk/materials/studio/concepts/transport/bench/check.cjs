'use strict';
// node concepts/transport/bench/check.cjs DEST [--portable]
const {launch,file}=require('../../../../../../tools/browser.cjs');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const {fileURLToPath}=require('node:url');
const {bench}=require('../../library.js');
const {studies,references,future,cases}=require('../guide.js');
const evidence=require('../evidence.js');
const out=path.resolve(process.argv[2]||'.work/transport');
const packed=process.argv.includes('--portable');
const source=packed?path.join(out,'Light in matter.html'):path.resolve(__dirname,'../index.html');
const visit=async()=>{
  fs.mkdirSync(out,{recursive:true});
  const browser=await launch();
  try {
    const page=await browser.newPage({viewport:{width:1440,height:940},offline:true});
    const faults=[],links=new Set(),seen=new Set();
    page.on('pageerror',e=>faults.push(e.message));
    page.on('requestfailed',r=>faults.push(r.url().slice(0,125)));
    page.on('request',r=>{if(/^https?:/.test(r.url()))faults.push(r.url());});
    const start=file(source);
    await page.goto(start);
    const picture=async(id,a,b)=>{
      await page.waitForFunction(([id,a,b])=>{
        const $=s=>document.querySelector(s);
        return $('#heading').textContent===BenchGuide.studies[id].title &&
          $('#field[aria-busy=false]') && $('#a img')?.dataset.frame===a &&
          $('#b img')?.dataset.frame===b;
      },[id,a,b],{timeout:8000});
      const check=await page.evaluate(()=>{
        const frame=document.querySelector('#field');
        return {
          ok:document.querySelector('#problem').hidden,
          wide:document.documentElement.scrollWidth>innerWidth+1,
          table:document.querySelector('#meter').scrollWidth-document.querySelector('#meter').clientWidth,
          loaded:[...document.querySelectorAll('.plane img')].every(el=>el.complete&&el.alt&&
            el.naturalWidth===BenchEvidence.size[0]&&el.naturalHeight===BenchEvidence.size[1]),
          selected:document.querySelectorAll('#modes [aria-pressed=true], #other [aria-pressed=true]').length,
          links:[...document.links].filter(a=>!a.hidden).map(a=>a.href),
          current:document.querySelector('#chapters [aria-current=page]').hash,
          applications:[...document.querySelectorAll('#applications a')].map(a=>a.hash.slice(1)),
          src:[...document.querySelectorAll('#refs a')].map(a=>a.href),
          cells:document.querySelectorAll('#meter tbody tr').length,
          copy:document.querySelector('#workspace').innerText,
          mode:frame.dataset.mode
        };
      });
      assert(check.ok&&check.loaded&&!check.wide,id+' framing');
      assert(check.table<=1,id+' reading width +'+check.table);
      assert(!/\b(NaN|undefined|Infinity)\b/.test(check.copy),id);
      assert(check.cells>=2);
      assert.equal(check.selected,1);
      assert.equal(check.current,'#study='+id);
      assert.deepEqual(check.src,studies[id].refs.map(k=>new URL(references[k].url).href));
      assert.deepEqual(check.applications,packed?[]:studies[id].cases.map(key=>cases[key].hash));
      check.links.forEach(u=>links.add(u));
      seen.add(a);seen.add(b);
      return check.mode;
    };
    const screen=async tag=>page.screenshot({path:path.join(out,(packed?'portable-':'')+tag+'.png')});
    await picture('emission','unlit','beacon');
    await page.evaluate(()=>document.fonts.ready);
    await screen('emission');
    await page.keyboard.press('a');
    assert.equal(await page.locator('#field').getAttribute('data-mode'),'a');
    await page.keyboard.press('b');
    assert.equal(await page.locator('#field').getAttribute('data-mode'),'b');
    await page.keyboard.press('c');
    assert.equal(await page.locator('#field').getAttribute('data-mode'),'split');
    await page.locator('#cut').press('Home');
    assert.equal(await page.locator('#cut').inputValue(),'0');
    await page.locator('#cut').press('End');
    assert.equal(await page.locator('#cut').inputValue(),'100');
    const go=async id=>{
      const [, , , ,a,b]=bench[id];
      await page.evaluate(id=>{location.hash='study='+id;},id);
      await picture(id,a,b);
    };
    for(const [width,height] of [[1440,940],[1024,768],[390,844],[320,709]]) {
      await page.setViewportSize({width,height});
      for (const [id,entry] of Object.entries(studies)) {
        await go(id);
        const [, , , ,a,b]=bench[id];
        await page.locator('#points').click();
        assert(await page.locator('#marks').isVisible());
        await page.locator('#regions button').first().click();
        assert.equal(await page.locator('#zoom').getAttribute('aria-pressed'),'true');
        await page.locator('#zoom').click();
        assert.equal(await page.locator('#zoom').getAttribute('aria-pressed'),'false');
        await page.locator('#points').click();
        if(id==='dust'&&width===390) await screen('dust-phone');
        if(width===1440 || width===320) {
          for(const [extra] of entry.extra||[]) {
            await page.locator('#other [data-frame="'+extra+'"]').click();
            assert.equal(await picture(id,extra,b),'extra');
          }
          await page.locator('#modes [data-mode=split]').click();
          assert.equal(await picture(id,a,b),'split');
        }
        if(id==='afterglow') {
          const y=page.locator('.signals output').first();
          assert.equal(await y.textContent(),'0.300');
          await page.locator('#travel').press('Home');
          assert.equal(await y.textContent(),'2.400');
        }
        if(id==='water') {
          const y=page.locator('.signals output').first();
          assert.equal(await y.textContent(),'3.3%');
          await page.locator('#travel').press('Home');
          assert.equal(await y.textContent(),'100.0%');
          await page.locator('#plot select').selectOption('lowiron');
          assert.equal(await y.textContent(),'81.3%');
          if(width===1440) {
            await page.locator('#plot').scrollIntoViewIfNeeded();
            await screen('model');
          }
        }
      }
      await page.locator('#all').click();
      await page.locator('#table').waitFor();
      assert.equal(await page.locator('#catalogue tbody tr').count(),Object.keys(studies).length);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
      if(width===1440) await screen('table');
      await page.locator('#table a.more').click();
      await page.locator('#future').waitFor();
      assert.equal(await page.locator('#questions article').count(),future.length);
      assert(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1));
    }
    await page.locator('#jump').selectOption('#study=dust');
    await picture('dust','forward','motes');
    await page.locator('#next').click();
    await picture('condensation','still','steam');
    await page.goBack();
    await picture('dust','forward','motes');
    for (const href of links) {
      const url=new URL(href);
      if (url.protocol==='https:') continue;
      assert.equal(url.protocol,'file:');
      if(packed) assert.equal(fileURLToPath(url),source);
      else assert(fs.existsSync(fileURLToPath(url)),href);
    }
    assert.deepEqual([...seen].sort(),Object.keys(evidence.outputs).sort());
    assert.deepEqual(faults,[]);
    console.log(packed?'Offline file':'Source reader',seen.size,'plates',Object.keys(studies).length,
      'studies',future.length,'questions across 4 widths. Links and model readouts checked.');
  } finally {await browser.close();}
};
visit().catch(e=>{console.error(e);process.exitCode=1;});
