// Fast offline checks. The browser check is optional and never contacts a renderer.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {catalog}=require('./objects.cjs');
const {objects,parts,reviews}=globalThis.TideInventory;
const joint=globalThis.TideJoint, fitted=globalThis.TideFitted;
const completed=require('./fitted/manifest.json');
const build=require('./joint/manifest.json');
const records=require('./plates/records.json');
const {createHash}=require('node:crypto');
const hash=p=>createHash('sha256').update(fs.readFileSync(path.join(__dirname,p))).digest('hex');
const digest=require('./manifest.json');
const expected=new Map(objects.map(o=>[o.ID,o]));
const fit=require('./measurements.json');
const workshop=require('./workshop.json');
const sections=require('./sections.json');
const earlier=require('./sections_early.json');
assert.equal(earlier.blend,workshop.copy.sha256);
assert.equal(sections.blend,fit.copy.sha256);
assert.equal(sections.source,fit.study['sections.py']);
assert.deepEqual(fit.observed,workshop.observed);
for(const [id,part] of Object.entries(workshop.carriers)) {
  if(id!=='valve')assert.deepEqual(part,fit.carriers[id]);
}
assert.equal(fit.carriers.valve.faces,workshop.carriers.valve.faces+50);
assert.equal(fit.addedFaces,workshop.addedFaces+50);
const checkSections=sections.observed;
for(const k of ['cups','bonnet','ticks','gear','equator'])assert.deepEqual(checkSections[k],earlier.observed[k]);
for(const row of [...checkSections.cups.upper,...checkSections.cups.lower]) {
  assert.ok(row.fitted[0]>0 && row.fitted[1]<1 && row.original[0]>6);
}
assert.equal(checkSections.gear.bridged,35);
assert.equal(checkSections.bonnet.joints.length,4);
for(const row of Object.values(checkSections.ticks)) {
  assert.equal(row.count,96);
  assert.equal(row.suspended+row.hidden,0);
}
assert.ok(checkSections.equator.fitted.radialGapMm[0]>2);
assert.equal(earlier.observed.feed.fitted.vertices,20);
assert.equal(checkSections.feed.fitted.vertices,checkSections.feed.inlet.vertices);
assert.ok(checkSections.feed.fitted.nearestVertexMm<.001);
assert.ok(checkSections.feed.fitted.edgeDifferenceMm<.001);
assert.ok(earlier.observed.feed.fitted.edgeDifferenceMm>.1);
assert.equal(fit.originalObjects,digest.original.objects);
assert.equal(fit.originalFaces,digest.original.meshFaces);
assert.deepEqual(fit.beforeAndAfter,digest.paths);
assert.equal(fit.copy.carriers,Object.keys(fit.carriers).length);
assert.ok(fit.copy.verified && fit.copy.externalImages===0 && fit.copy.linkedLibraries===0);
assert.equal(fit.addedFaces,Object.values(fit.carriers).reduce((sum,c)=>sum+c.faces-c.originalFaces,0));
// Bind the builders and contact tests to the reopened file. Generators for
// the register and the independent lighting trial have separate checks.
for(const file of ['armillary.py','buoy/fitting.py','landing.py','metal.py','module.py',
                   'pedestal.py','reader.py','staff.py','valve.py','check.py','contacts.py','lamp_test.py','sections.py']){
  const sha=fit.study[file];
  assert.ok(sha,file);
  const bytes=fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r\n/g,'\n');
  assert.ok([hash(file),createHash('sha256').update(bytes).digest('hex')].includes(sha),file+' changed since the fit');
}
assert.ok(Math.abs(fit.observed.staffGapMm)<.001);
assert.equal(fit.observed.chart.study.looseStuds,0);
assert.equal(fit.observed.chart.study.wires.buried,0);
assert.equal(fit.observed.chart.study.wires.loose,0);
assert.equal(fit.observed.valve.study.boreMm,26);
assert.equal(fit.observed.valve.study.slotMm,3.85);
if (fit.carriers.cleat) {
  assert.equal(fit.observed.cleat.ropeCrossings,0);
  assert.ok(fit.observed.cleat.studyMarginMm>=5 && fit.observed.cleat.originalMarginMm<0);
  assert.ok(fit.observed.cleat.gasketCompressionMm.every(n=>n>0 && n<1));
}
for (const stage of [require('./instrument.json'),require('./landing.json')]) {
  for(const [id,part] of Object.entries(stage.carriers)) assert.deepEqual(part,workshop.carriers[id]);
  assert.deepEqual(stage.beforeAndAfter,fit.beforeAndAfter);
  assert.ok(stage.copy.verified);
}
const lamp=fit.observed.workLamp;
const mantle=require('./mantle.json');
const lid=require('./mantle_seat.json');
assert.deepEqual(mantle.inlet.lamp.opal,lamp.opal);
assert.equal(mantle.reader,fit.study['reader.py']);
assert.equal(mantle.inlet.source['wick.py'],mantle.source);
assert.ok([hash('../wick.py'),createHash('sha256').update(
  fs.readFileSync(path.join(__dirname,'../wick.py'),'utf8').replace(/\r\n/g,'\n')).digest('hex')].includes(mantle.source));
assert.equal(mantle.before.offsetMm,923.8749);
assert.equal(mantle.before.vertices,mantle.before.outside);
assert.equal(lid.after.find(v=>!v.fitted).guardCrossings,144);
assert.equal(mantle.after.length,8);
assert.equal(mantle.inlet.objects,263);
assert.equal(mantle.inlet.paths.sun.open,31);
assert.ok(Object.values(mantle.inlet.paths.targets).every(t=>!t.blocker));
for(const [k,v] of Object.entries(mantle.inlet.source)){
  const builder=k.startsWith('inventory/') && fit.study[k.slice(10)];
  if(builder)assert.equal(v,builder,k);
}
for(const v of [...mantle.after,mantle.inlet.lamp]){
  assert.equal(v.outside+v.guardCrossings+v.opalCrossings,0);
  assert.equal(v.lit,v.pilot && v.mood!=='day');
  assert.equal(v.areaStrength,v.lit?mantle.before.areaStrength:0);
  assert.ok(v.offsetMm<.001 && v.closestVertexMm>0);
}
const trials=require('./lamp_trials.json');
for(const key of ['original','opal','circuit','strength'])assert.deepEqual(trials[key],lamp[key]);
assert.equal(lamp.opal.faces,1152);
assert.equal(lamp.circuit,'Pilot');
assert.ok(lamp.strength>0);
assert.ok(lamp.original.surfaceCrossings>0);
assert.equal(lamp.study.surfaceCrossings,0);
assert.ok(lamp.study.seatRangeMm.every(mm=>Math.abs(mm-.1)<.001));
const departure=v=>Math.max(...Object.keys(lamp.original.directions).map(k=>
  Math.abs(lamp.original.directions[k].percent-v.directions[k].percent)));
const best=trials.variants.filter(v=>!v.surfaceCrossings).sort((a,b)=>departure(a)-departure(b))[0];
assert.equal(trials.variants.length,28);
assert.deepEqual(best.directions,lamp.study.directions);
assert.ok(departure(best)<.70);
for(const data of [fit,require('./joint/measurements.json'),require('./joint/dawn.json'),require('./joint/night.json')]){
  assert.ok(Object.values(data.observed.overlaps).every(o=>!o.glass && !o.dew));
  if (data===fit) continue;
  const r=records['joint-'+data.mood];
  for(const f of ['receipt','samples','version','camera','source','fit','fittings'])assert.deepEqual(data[f],r[f],f);
  assert.deepEqual(data.fitted,build.fitted);
  assert.equal(data.restored,true);
  assert.equal(data.activeObjects,build.active.objects);
  const rays=Object.values(data.paths.targets);
  assert.equal(rays.length,10);
  assert.ok(rays.every(o=>o.blocker===null));
  assert.equal(data.paths.sun.open,{day:0,dawn:31,night:28}[data.mood]);
}
const lightLab=require('../review.js');
const guide=require('../guide.js');
const circuits=new Set(guide.circuits.map(a=>a[0]));
const refs=globalThis.TideInventory.sources;
const referenced=new Set();
for(const ref of Object.values(refs)){
  assert.equal(hash(ref.file),ref.sha256,ref.file);
  assert.ok(fs.existsSync(path.resolve(__dirname,ref.notes)),ref.notes);
  for(const id of ref.items) {
    assert.ok(!referenced.has(id) && !reviews.items[id],id);
    assert.equal(catalog({id}).reference.file,ref.file);
    assert.equal(catalog({id,edition:'joint'}).reference.file,ref.file);
    referenced.add(id);
  }
  if (!ref.study) continue;
  const opts=lightLab.studies[ref.study].plates.map(p=>p.key.slice(ref.study.length+1));
  assert.ok(ref.pair.every(k=>opts.includes(k)),ref.title);
  const proof=Object.values(lightLab.plates).find(p=>'../'+p.href===ref.file);
  if(proof)assert.equal(proof.sha256,ref.sha256);
}
for (const part of [...parts,...joint.parts,...fitted.parts]){
  const circuit=part['Light group'];
  if(circuit && circuit!=='Natural') assert.ok(circuits.has(circuit),circuit);
}
assert.equal(referenced.size,59);
const tested=new Set();
assert.equal(fitted.parts.length,255);
assert.equal(fitted.parts.length,completed.active.objects);
assert.equal(fitted.objects.length,objects.length);
assert.equal(fitted.objects.filter(o=>o['Fitted here']==='yes').length,22);
assert.deepEqual(completed.fitted,fit.carriers);
assert.deepEqual(completed.camera,digest.camera);
assert.equal(completed.source['wick.py'],mantle.source);
assert.equal(completed.source['inventory/mantle.py'],records['reader-source'].added['inventory/mantle.py']);
for(const [k,v] of Object.entries(completed.source)){
  const sha=k.startsWith('inventory/') && fit.study[k.slice(10)];
  if(sha)assert.equal(v,sha,k);
}
assert.equal(Object.keys(completed.paths.targets).length,10);
assert.ok(Object.values(completed.paths.targets).every(t=>!t.blocker));
for(const part of fitted.parts)
  assert.equal(catalog({edition:'fitted',part:part['Blender name']}).entry.ID,part.ID);
for(const row of fitted.objects){
  for(const k of ['Importance','Original detail','Verified detail','Draft detail /5','Target','User visual /10','Independent visual /10'])
    assert.equal(row[k],expected.get(row.ID)[k],row.ID+' '+k);
}
assert.equal(catalog({edition:'fitted',part:'T0 · Fired mantle'}).entry.ID,'reader');
assert.equal(catalog({edition:'fitted',id:'reader'}).parts.length,2);
assert.throws(()=>catalog({edition:'__proto__'}));
assert.equal(parts.length,digest.original.objects);
assert.equal(joint.parts.length,build.active.objects);
assert.deepEqual(build.fitted,require('./instrument.json').carriers);
assert.equal(joint.objects.filter(o=>o['Fitted here']==='yes').length,18);
assert.equal(catalog({edition:'joint',part:'Water · Long eelgrass'}).entry.ID,'eelgrass');
assert.equal(catalog({edition:'joint',id:'clouds'}).parts.length,34);
assert.throws(()=>catalog({edition:'open'}));
for(const [k,frame] of Object.entries(joint.frames)) assert.ok(reviews.images[frame.file],k);
assert.equal(expected.size,objects.length);
assert.equal(catalog().total,objects.length);
assert.equal(catalog({q:'turn',group:'Sight glasses'}).total>0,true);
assert.equal(catalog({id:'wheel'}).parts[0]['Blender name'],'T0 · Hydraulic lines');
assert.equal(catalog({part:'T0 · Polar mounts'}).entry.ID,'pivots');
assert.throws(()=>catalog({id:'missing'}));
assert.throws(()=>catalog({limit:51}));
assert.throws(()=>catalog({q:2}));
for(const row of parts) assert.equal(catalog({part:row['Blender name']}).entry.ID,row.ID);
const queue=objects.filter(o=>+o.Importance>=4&&+o['Verified detail']<+o.Target);
assert.equal(queue.length,catalog({minImportance:4,underTarget:true}).total);
for(const [key,r] of Object.entries(records)){
  if(r.states){
    assert.equal(r.device.backend,'CPU');
    assert.equal(r.threads,1);
    assert.deepEqual(Object.keys(r.states),['control','field']);
    assert.notEqual(r.states.control.sha256,r.states.field.sha256);
    for(const [id,c] of Object.entries(r.states.field.fit.carriers)){
      assert.deepEqual(c,workshop.carriers[id]);
      assert.equal(c.originalFaces,r.states.control.fit.carriers[id].faces);
      tested.add(id);
    }
    for(const [file,s] of Object.entries(r.source)){
      if (file.startsWith('inventory/') && !['inventory/proof.py','inventory/module.py'].includes(file))
        assert.equal(s,workshop.study[file.slice(10)],file);
    }
    for(const state of ['control','field']) {
      const o=r.images['plates/'+key+'-'+state+'.webp'];
      assert.equal(o.input,r.states[state].sha256);
      assert.equal(o.origin,r.states[state].file);
    }
  }else if(r.matched){
    assert.equal(key,'reader-source');
    assert.equal(r.matched,'reader-dawn');
    const source=records[r.matched];
    assert.equal(r.control,source.states.field.sha256);
    assert.deepEqual(r.fit,source.states.field.fit);
    assert.deepEqual(r.observed,mantle.inlet.lamp);
    for(const k of ['mood','light','eye','target','size','device','seed','samples','lens','threads','source','field','version'])
      assert.deepEqual(r[k],source[k],k);
    assert.equal(r.added['wick.py'],mantle.source);
    assert.equal(r.emitter.circuit,'Pilot');
    assert.ok(r.emitter.lit);
    assert.ok(Math.abs(r.emitter.bareAreaStrength-r.emitter.controlArea*r.emitter.controlStrength)<1e-6);
    assert.ok(Math.abs(r.emitter.bareAreaStrength-r.emitter.mantleArea*r.emitter.strength)<1e-6);
    const ref=reviews.studies.reader.views[2];
    assert.equal(ref.control,reviews.studies.reader.views[1].field);
    assert.equal(ref.field,'plates/reader-source.webp');
    assert.equal(Object.keys(r.images).length,1);
    assert.notEqual(r.images[ref.field].input,r.control);
  }else if(key.startsWith('fitted-')){
    assert.equal(r.objects,completed.active.objects);
    assert.equal(fitted.frames[r.mood].file,Object.keys(r.images)[0]);
    for(const f of ['camera','source','fit','fittings','craft'])assert.deepEqual(r[f],completed[f],f);
    for(const f of ['camera','size','device','lights','exposure','samples','seed','version'])
      assert.deepEqual(r[f],records[r.mood][f],f);
    assert.equal(r.wick.lit,r.mood!=='day');
    assert.equal(r.wick.lit,r.lights.Pilot);
    assert.equal(r.wick.circuit,'Pilot');
    const base=mantle.inlet.lamp;
    const seat=r.mood==='day'?{...base,lit:false,pilot:false,mood:'day',strength:0,areaStrength:0}:{...base,mood:r.mood};
    assert.deepEqual(r.wick.seat,seat);
  }else if(key.startsWith('later-')){
    const next=require('./joint/landing.json');
    assert.deepEqual(next.fitted,require('./landing.json').carriers);
    assert.deepEqual(next.observed.cleat,fit.observed.cleat);
    assert.equal(next.restored,true);
    assert.equal(next.paths.sun.open,31);
    assert.equal(next.activeObjects,258);
    for(const f of ['source','camera','fit','fittings','craft'])assert.deepEqual(next[f],r[f]);
    assert.ok(!r.fittings.includes('reader'));
    assert.equal(r.objects,next.activeObjects);
    assert.equal(joint.later[r.mood].file,Object.keys(r.images)[0]);
    if(r.mood===next.mood)assert.equal(r.receipt,next.receipt);
  }else if(key.startsWith('joint-')){
    assert.deepEqual(r.source,build.source);
    assert.deepEqual(r.fittings,build.fittings);
    for(const f of ['camera','size','device','lights','light','exposure','samples','seed'])
      assert.deepEqual(r[f],records[r.mood][f]);
  }else{
    assert.deepEqual(r.camera,digest.camera);
    for(const [f,d] of Object.entries(r.source))assert.equal(d,digest.source[f],f);
    if(r.mood==='day') assert.ok(!Object.values(r.lights).some(Boolean));
  }
  for(const [file,image] of Object.entries(r.images)) {
    assert.equal(hash(file),image.sha256);
    assert.equal(reviews.images[file],image.sha256);
  }
}
assert.deepEqual([...tested].sort(),Object.keys(fit.carriers).sort());
for(const [id,s] of Object.entries(reviews.studies)){
  assert.equal(reviews.items[id].study,id);
  for(const view of s.views){
    for(const key of ['control','field'])assert.ok(reviews.images[view[key]]);
  }
}
console.log(objects.length,'entries,',parts.length,'named parts,',queue.length,'important gaps');
async function browser(dest){
  const {dependency,file,settle}=require('../../../../../../tools/browser.cjs');
  const chrome=[process.env.CHROME_PATH,process.env.CHROME,
    'C:/Program Files/Google/Chrome/Application/chrome.exe',
    'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].find(p=>p&&fs.existsSync(p));
  const engine=await dependency('playwright').chromium.launch({headless:true,executablePath:chrome,
    args:['--disable-gpu','--disable-background-networking','--disable-sync',
          '--disable-component-update','--renderer-process-limit=1']});
  try {
    const page=await engine.newPage({viewport:{width:1440,height:960},offline:true,acceptDownloads:true});
    page.setDefaultTimeout(75000);
    const errors=[];
    page.on('pageerror',err=>errors.push(String(err)));
    page.on('requestfailed',r=>{if(r.failure()?.errorText!=='net::ERR_ABORTED') errors.push(r.url());});
    const url=file(path.join(__dirname,'index.html'));
    const snap=async name=>{
      await settle(page);
      await page.evaluate(()=>Promise.all(Array.from(document.images).filter(img=>img.getAttribute('src')).map(img=>img.decode())));
      if(dest){
        fs.mkdirSync(dest,{recursive:true});
        await page.screenshot({path:path.join(dest,name+'.png')});
      }
      const wide=await page.evaluate(()=>[...document.querySelectorAll('body *')].filter(o=>
        o.getBoundingClientRect().right>innerWidth+1).slice(0,8).map(o=>[o.tagName,o.id,o.className,Math.round(o.getBoundingClientRect().right)]));
      assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),name+' '+JSON.stringify([wide,errors]));
    };
    const home=file(path.resolve(__dirname,'../../../../../../index.html'));
    await page.goto(home);
    const entry=page.locator('section[aria-labelledby="harbour-heading"]');
    assert.ok(await entry.getByRole('link',{name:'Scene objects',exact:true}).isVisible());
    await entry.locator('a[href$="#inventory"]').click();
    assert.equal(page.url().split('#')[0],url);
    assert.ok(await page.locator('#rows tr').count()>0);
    await page.goto(url);
    await snap('harbour');
    assert.equal(await page.locator('#item-name').innerText(),'Steam valve');
    const checkLevels=async id=>{
      const row=expected.get(id);
      const values=[['Original',row['Original detail']===row['Verified detail']?'':row['Original detail']],
        ['Verified',row['Verified detail']],['Draft',row['Draft detail /5']],['Target',row.Target]];
      assert.deepEqual(await page.locator('#metrics .metric').evaluateAll(lines=>lines.map(line=>[
        line.firstChild.textContent,line.lastChild.textContent,line.querySelectorAll('.on').length
      ])),values.filter(([,n])=>n).map(([label,n])=>[label,n+' / 5',Number(n)]));
      assert.equal(await page.locator('#metrics .metric-head b').textContent(),row.Importance+'/5');
      const message=await page.locator('#metrics .detail-gap').textContent();
      const gap=row.Target-row['Verified detail'];
      assert(message.includes(gap>0?gap+' level':'meets the target'),id);
      assert.equal(message.includes('draft is unverified'),!!row['Draft detail /5']);
      assert.equal(await page.locator('#visual-score').isVisible(),!!(row['User visual /10']||row['Independent visual /10']));
    };
    await checkLevels('valve');
    for(const frame of Object.values(reviews.frames)){
      await page.getByRole('button',{name:frame.title,exact:true}).click();
      assert.equal(await page.locator('#scene').getAttribute('src'),frame.file);
      await page.locator('#scene').evaluate(img=>img.decode());
    }
    await page.locator('#three').click();
    assert.equal(await page.locator('#watch img').count(),3);
    await snap('three');
    await page.locator('#watch button').nth(1).click();
    assert.equal(await page.locator('#scene').getAttribute('src'),reviews.frames.day.file);
    await page.locator('#pins').click();
    const box=await page.locator('#image').boundingBox();
    await page.mouse.click(box.x+box.width*.224,box.y+box.height*.326);
    assert.equal(await page.locator('#item-name').innerText(),'Hollow crown');
    await page.locator('#layer').selectOption('through');
    await page.mouse.click(box.x+box.width*.224,box.y+box.height*.326);
    assert.match(await page.locator('#item-name').innerText(),/Compass star|Polar wires/);
    const below=await page.evaluate(()=>{
      const {parts}=window.TideInventory;
      const {width:w, height:h, runs, covers}=window.TidePick;
      function expand(list) {
        const a=[];
        for(let i=0;i<list.length;i+=2) for(let j=0;j<list[i+1];j++)a.push(list[i]);
        return a;
      }
      const core=expand(runs), skin=expand(covers);
      const xy=core.findIndex((k,i)=>parts[k-1]?.ID==='treads' && parts[skin[i]-1]?.ID==='sea' &&
        [-w-1,-w,-w+1,-1,1,w-1,w,w+1].every(d=>core[i+d]===k && skin[i+d]===skin[i]));
      if (xy<0) throw Error('No submerged stair sample');
      return [((xy%w)+.5)/w,(Math.floor(xy/w)+.5)/h];
    });
    const steps=()=>page.mouse.click(box.x+below[0]*box.width,box.y+below[1]*box.height);
    await steps();
    assert.equal(await page.locator('#item-name').innerText(),'Limestone stair');
    await page.locator('#layer').selectOption('hull');
    await steps();
    assert.equal(await page.locator('#item-name').innerText(),'Tidal inlet');
    await page.locator('#layer').selectOption('through');
    await page.locator('#pins').click();
    for(const [key,s] of Object.entries(reviews.studies)){
      await page.locator('.switcher [data-study="'+key+'"]').click();
      assert.equal(await page.locator('#item-name').innerText(),expected.get(key).Object);
      assert.equal(await page.locator('#proof-heading').innerText(),s.title);
      if (s.views.length>1) {
        for(const v of s.views){
          await page.locator('#choices').getByRole('button',{name:v.label,exact:true}).click();
          assert.equal(await page.locator('#after img').getAttribute('src'),v.field);
        }
      }
      await page.locator('#split').click();
      await page.locator('#cut').press('ArrowRight');
      assert.equal(await page.locator('#cut').inputValue(),'51');
      await page.keyboard.press('Escape');
    }
    await page.locator('#query').fill('Hydraulic lines');
    await page.locator('[data-mode=parts]').click();
    assert.equal(await page.locator('#rows tr').count(),1);
    await page.locator('#rows button').first().click();
    await page.locator('#parts-link').click();
    assert.match(await page.locator('#detail-body').innerText(),/T0 · Hydraulic lines/);
    await page.keyboard.press('Escape');
    await page.locator('#row-link').click();
    assert.equal(await page.locator('[data-mode=objects]').getAttribute('aria-pressed'),'true');
    assert.equal(await page.locator('#filter option[value=shared]').isDisabled(),false);
    await page.locator('#reset').click();
    await page.locator('#filter').selectOption('priority');
    assert.match(await page.locator('#filtered').innerText(),new RegExp('^'+queue.length+' of '));
    await page.locator('#columns button').nth(3).click();
    const pending=page.waitForEvent('download');
    await page.locator('#download').click();
    const download=await pending;
    const exported=fs.readFileSync(await download.path(),'utf8').trim().split(/\r?\n/);
    assert.equal(exported.length,queue.length+1);
    await page.locator('#reset').click();
    await page.locator('#next').click();
    await page.locator('#prev').click();
    await page.locator('#scores').click();
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=valve&mood=dawn');
    await page.locator('#full-split').click();
    assert.equal(await page.locator('#right').getAttribute('src'),fitted.frames.dawn.file);
    assert.equal(await page.locator('#after-label').innerText(),'Fitted harbour');
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=valve&mood=day&edition=joint');
    await snap('joint');
    await checkLevels('valve');
    assert.match(await page.locator('#counts').innerText(),/249 named/);
    assert.equal(await page.locator('#scene').getAttribute('src'),joint.frames.day.file);
    await page.locator('#full-split').click();
    assert.equal(await page.locator('#right').getAttribute('src'),joint.frames.day.file);
    await snap('whole');
    await page.keyboard.press('Escape');
    await page.locator('#three').click();
    await page.locator('#light-versions').click();
    assert.equal(await page.locator('#watch img').count(),2);
    await snap('crops');
    await page.locator('#light-hours').click();
    assert.equal(await page.locator('#watch img').count(),3);
    await page.keyboard.press('Escape');
    await page.locator('[data-mode=parts]').click();
    await page.locator('#query').fill('Long eelgrass');
    assert.equal(await page.locator('#rows tr').count(),1);
    await page.locator('#rows button').first().click();
    assert.match(await page.locator('#item-name').innerText(),/Eelgrass/);
    await page.locator('[data-assembly=original]').click();
    assert.match(await page.locator('#counts').innerText(),/230 named/);
    await page.goto(url+'#item=pivots&view=compare');
    await snap('comparison');
    await page.goto(url+'#item=cups&view=measure');
    assert.equal(await page.locator('#sections').evaluate(node=>node.open),true);
    assert.equal(await page.locator('#measure-plot .measure-cell').count(),18);
    await page.locator('.cup-selector').getByRole('button',{name:'Lower cup'}).click();
    assert.match(await page.locator('#measure-plot').innerText(),/10.12/);
    await snap('cups');
    for (const [label,key] of [['Finial','bonnet'],['Marks','ticks'],['Equator','equator'],['Rear rails','gear']]){
      await page.locator('#section-buttons').getByRole('button',{name:label}).click();
      assert.equal(await page.locator('#item-name').innerText(),expected.get(key).Object);
      assert.equal(await page.locator('#sections').evaluate(node=>node.open),true);
      assert.match(page.url(),/view=measure/);
    }
    await page.goto(url+'#item=feed&view=measure');
    assert.match(await page.locator('#measure-plot').innerText(),/0.0001/);
    assert.equal(await page.locator('#reference').isVisible(),false);
    await snap('feed');
    await page.goto(url+'#item=marks&view=compare&plate=1');
    assert.equal(await page.locator('#item-name').innerText(),expected.get('marks').Object);
    assert.equal(await page.locator('#after img').getAttribute('src'),'plates/cap-day-field.webp');
    if(reviews.items.posts){
      await page.goto(url+'#item=posts&view=compare');
      assert.equal(await page.locator('#after img').getAttribute('src'),'plates/posts-day-field.webp');
    }
    await page.goto(url+'#item=reader&edition=joint&mood=night&view=crops');
    assert.equal(await page.locator('#watch img').count(),2);
    assert.deepEqual(await page.locator('#watch img').evaluateAll(imgs=>imgs.map(im=>im.getAttribute('src'))),
      [reviews.frames.night.file,joint.frames.night.file]);
    assert.match(await page.locator('#light-check').innerText(),/original hardware/);
    await page.locator('#light-hours').click();
    assert.deepEqual(await page.locator('#watch img').evaluateAll(imgs=>imgs.map(im=>im.getAttribute('src'))),
      ['dawn','day','night'].map(k=>joint.frames[k].file));
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=reader&view=compare&plate=1');
    assert.equal(await page.locator('#after img').getAttribute('src'),'plates/reader-dawn-field.webp');
    await snap('lamp');
    await page.goto(url+'#item=reader&view=compare&plate=2');
    assert.equal(await page.locator('#before img').getAttribute('src'),'plates/reader-dawn-field.webp');
    assert.equal(await page.locator('#after img').getAttribute('src'),'plates/reader-source.webp');
    await snap('enclosed');
    const inPlace=await page.locator('#in-place').getAttribute('href');
    assert.match(inPlace,/edition=fitted&mood=dawn/);
    await page.locator('#in-place').click();
    assert.equal(await page.locator('#watch img').last().getAttribute('src'),fitted.frames.dawn.file);
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=reader&view=compare&plate=2');
    await page.locator('#split').click();
    assert.equal(await page.locator('#before-label').innerText(),'Emitting opal');
    assert.equal(await page.locator('#after-label').innerText(),'Enclosed mantle');
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=reader&view=measure');
    assert.match(await page.locator('#measure-plot').innerText(),/923.87/);
    assert.equal(await page.locator('#sections').evaluate(node=>node.open),true);
    await snap('mantle');
    for(const [key,ref] of Object.entries(refs)){
      const id=ref.items[0];
      await page.goto(url+'#item='+id+'&view=source&mood=dawn');
      assert.equal(await page.locator('#reference-title').innerText(),ref.title);
      assert.equal(await page.locator('#reference-image').getAttribute('src'),ref.file);
      assert.equal(await page.locator('#reference-crop img').getAttribute('src'),reviews.frames.dawn.file);
      await page.locator('#reference-image').evaluate(img=>img.decode());
      for (const selector of ['#reference-image','#reference-crop .frame-window']){
        const box=await page.locator(selector).boundingBox();
        assert.ok(box?.width>170 && box?.height>70,ref.file+' '+selector+' '+JSON.stringify(box));
      }
      assert.equal(await page.locator('#proof').isVisible(),false);
      if (ref.study) {
        const control=await page.locator('#reference-links a').first().getAttribute('href');
        const q=new URLSearchParams(control.split('#')[1]);
        assert.equal(q.get('study'),ref.study);
        assert.deepEqual([q.get('a'),q.get('b')],ref.pair);
      }
      if(['launch','gauge','air'].includes(key))await snap('source-'+key);
    }
    await page.goto(url+'#item=cabin&edition=joint&mood=night&view=source');
    assert.equal(await page.locator('#reference-crop img').getAttribute('src'),joint.frames.night.file);
    await page.locator('#reference-crop').click();
    assert.equal(await page.locator('#watch img').count(),3);
    const isolate=await page.getByRole('link',{name:/Isolate Cabin/}).getAttribute('href');
    await page.locator('#light-links').getByRole('link',{name:/Source view/}).click();
    assert.ok(!await page.locator('#lights').isVisible());
    await page.goto(url+'#item=oil&view=source');
    const logbook=await page.locator('#reference-links a').first().getAttribute('href');
    await page.goto(url+'#item=cleat&mood=dawn&view=later');
    const laterPhotos=()=>page.locator('#watch img').evaluateAll(imgs=>imgs.map(im=>im.getAttribute('src')));
    const sequence=hour=>[joint.frames[hour].file,joint.later[hour].file,fitted.frames[hour]?.file].filter(Boolean);
    assert.deepEqual(await laterPhotos(),sequence('dawn'));
    await snap('later');
    const widths=await page.locator('#watch a .frame-window').evaluateAll(nodes=>nodes.map(n=>n.getBoundingClientRect().width));
    assert.ok(widths.length===3 && widths[0]>320 && widths.every(w=>Math.abs(widths[0]-w)<1),String(widths));
    if(Object.keys(joint.later).length>1)for(const [hour,record] of Object.entries(joint.later)){
      await page.locator('#later-choice').getByRole('button',{name:record.title}).click();
      assert.deepEqual(await laterPhotos(),sequence(hour));
    }
    await page.locator('#light-versions').click();
    assert.deepEqual(await laterPhotos(),[reviews.frames.dawn.file,fitted.frames.dawn.file]);
    await page.locator('#light-later').click();
    await page.locator('#light-links').getByRole('button',{name:/Compare study/}).click();
    assert.equal(await page.locator('#after img').getAttribute('src'),'plates/cleat-day-field.webp');
    await page.goto(url+'#item=reader&mood=dawn&view=later');
    await page.locator('#light-links').getByRole('button',{name:/Inspect all eight/}).click();
    assert.match(await page.locator('#counts').innerText(),/255 named/);
    assert.equal(await page.locator('[data-assembly=fitted]').getAttribute('aria-pressed'),'true');
    assert.match(page.url(),/edition=fitted/);
    assert.equal(await page.locator('#scene').getAttribute('src'),fitted.frames.dawn.file);
    await snap('fitted');
    await page.locator('#parts-link').click();
    assert.match(await page.locator('#detail-body').innerText(),/Fired mantle/);
    await page.locator('#detail-body').getByRole('button',{name:/Fired mantle/}).click();
    assert.match(page.url(),/part=/);
    await page.locator('#full-split').click();
    assert.equal(await page.locator('#right').getAttribute('src'),fitted.frames.dawn.file);
    assert.equal(await page.locator('#left').getAttribute('src'),reviews.frames.dawn.file);
    await snap('fitted-split');
    await page.keyboard.press('Escape');
    await page.locator('#three').click();
    assert.deepEqual(await laterPhotos(),Object.values(fitted.frames).map(f=>f.file));
    await page.locator('#light-versions').click();
    assert.deepEqual(await laterPhotos(),[reviews.frames.dawn.file,fitted.frames.dawn.file]);
    await snap('fitted-crops');
    await page.keyboard.press('Escape');
    for(const hour of Object.keys(fitted.frames)){
      await page.goto(url+'#item=reader&edition=fitted&mood='+hour);
      assert.equal(await page.locator('#scene').getAttribute('src'),fitted.frames[hour].file);
      assert.ok(await page.locator('a[download][href="fitted/parts.csv"]').count());
    }
    await page.goto(url+'#item=valve&filter=priority&view=table');
    assert.equal(await page.locator('#filter').inputValue(),'priority');
    assert.ok((await page.locator('#filtered').textContent()).startsWith(queue.length+' of '));
    await page.locator('#columns button').nth(6).click();
    assert.equal(await page.locator('#rows tr:first-child [data-label=Draft]').innerText(),'4/5');
    await page.locator('#section').selectOption({label:'Brass frame'});
    await page.reload();
    assert.equal(await page.locator('#section').inputValue(),'Brass frame');
    assert.equal(await page.locator('#columns th[aria-sort]').innerText(),'Draft');
    await snap('queue');
    await page.setViewportSize({width:390,height:844});
    await page.goto(url+'#item=valve&mood=day');
    await page.evaluate(()=>window.scrollTo(0,0));
    await snap('phone');
    await page.locator('#three').click();
    await snap('phone-lights');
    await page.keyboard.press('Escape');
    await page.locator('#row-link').click();
    await snap('phone-table');
    await page.setViewportSize({width:768,height:900});
    await page.locator('#expand').click();
    await snap('tablet');
    await page.keyboard.press('Escape');
    await page.setViewportSize({width:320,height:730});
    await snap('compact');
    await page.goto(url+'#item=reader&edition=fitted&mood=dawn');
    await snap('phone-fitted');
    await page.locator('#full-split').click();
    await snap('phone-fitted-split');
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=reader&edition=joint&mood=dawn');
    await page.evaluate(()=>window.scrollTo(0,0));
    await snap('phone-lamp');
    await page.locator('.switcher [data-study=reader]').click();
    assert.equal(await page.locator('#item-name').innerText(),expected.get('reader').Object);
    await page.goto(url+'#item=arch&view=source');
    await snap('phone-arch');
    const onMobile=await page.locator('#reference-crop .frame-window').boundingBox();
    assert.ok(onMobile.width>250 && onMobile.height>150);
    await page.goto(url+'#item=cups&view=measure');
    await snap('phone-cups');
    await page.goto(url+'#item=reader&view=compare&plate=2');
    await snap('phone-mantle');
    await page.locator('#split').click();
    await snap('phone-source');
    assert.ok(await page.locator('#slide').evaluate(node=>node.scrollWidth<=node.clientWidth+1));
    await page.keyboard.press('Escape');
    await page.goto(url+'#item=gate&mood=dawn&view=later');
    await snap('phone-later');
    const laterMobile=await page.locator('#watch a .frame-window').first().boundingBox();
    assert.ok(laterMobile.width>240);
    await page.keyboard.press('Escape');
    // Exercise live notebook routes only after the standalone inventory.
    await page.goto(new URL(logbook,url).href);
    assert.equal(await page.locator('#left').inputValue(),'off');
    assert.equal(await page.locator('#right').inputValue(),'field');
    await page.goto(new URL(isolate,url).href);
    assert.equal(await page.locator('#count').innerText(),'1 / 8');
    assert.equal(await page.locator('[data-lamp=Cabin]').getAttribute('aria-pressed'),'true');
    assert.equal(await page.locator('#base input').isChecked(),false);
    assert.equal(await page.locator('#isolate').getAttribute('aria-pressed'),'true');
    assert.deepEqual(errors,[]);
    console.log('Offline inspector passed at 1440, 768, 390 and 320 px');
  } finally {await engine.close();}
}
if(process.argv[2]==='--browser') browser(process.argv[3]).catch(e=>{console.error(e);process.exitCode=1;});
