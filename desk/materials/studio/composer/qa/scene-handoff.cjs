'use strict';
// node composer/qa/scene-handoff.cjs [--data-only]
// The Station 3A trial contains a brief and two pairs of original files.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {dependency,launch,file}=require('../../../../../tools/browser.cjs');
const {execute:run}=require('../operations.cjs');
const E=require('../../library/station/engine.js');
const S=require('../../library/station/runtime.js');
const root=path.resolve(__dirname,'../..');
const archive=path.resolve(root,'../../../output/nocturne/Station-3A-handoff.zip');
const sha=bytes=>createHash('sha256').update(bytes).digest('hex');
const originals={
  window:{
    json:'51b3464adcc492d5bb566ea92adf1f941d4d9d3201108c0ca5edd4aa454a7514',
    webp:'41ddcc57f3f2e60e090d5b3ec90c99a03952a2e36a5b9b61423ce209e46d31b2',
    rig:['parlour',162,29,1.15,115,8200,0.42,0]
  },
  platform:{
    json:'41ab093c07488c5155e57ccf51051cc75b2a18d3bf808aac0b10eb0f2165bc22',
    webp:'83b5c763490bb01209754370810db07fecace2b2497746383dc4fc91e2f9ecb2',
    rig:['platform',130,-18,1.85,55,2700,0.29,0.45]
  }
};
const free=['environment.id','light.azimuthDeg','light.elevationDeg','light.power','light.sizeMm','light.kelvin','light.fill','medium.density'];
const locks=E.keys.filter(k=>!free.includes(k));
const patch=(spec,changes)=>run('patch',{spec,changes});
const power={'light.power':1.25};

function edits(spec) {
  // Probe all 22 locks, including a valid light change in each mixed patch.
  const snapshot=structuredClone(spec);
  for(const k of locks) {
    const alternative=k==='gauge.label'?'ALT':E.samples(spec,k).find(v=>v!==spec.values[k]);
    const edit=k==='scene.host'?()=>E.toInstrument(spec,'cuff'):()=>patch(spec,{...power,[k]:alternative});
    assert.throws(edit,e=>e.issue?.code==='LOCKED' && e.issue.path==='/values/'+k,k);
    assert.deepEqual(spec,snapshot,k+' left a partial change');
  }
  for(const k of free) {
    const v=E.samples(spec,k).find(x=>x!==null && x!==E.resolve(spec).values[k]);
    const next=patch(spec,{[k]:v});
    assert.deepEqual(next.values,{...spec.values,[k]:v});
    for(const field of ['model','locks','camera','instances','materials','output','seed'])assert.deepEqual(next[field],spec[field]);
    assert.deepEqual(patch(next,{[k]:spec.values[k]}),snapshot);
  }
  const changed=patch(spec,power);
  assert.deepEqual(changed,patch(snapshot,power));
  const diff=run('diff',{a:spec,b:changed});
  assert.deepEqual(diff.values,[{path:'light.power',before:null,after:1.25}]);
  assert.deepEqual(diff.effective.map(x=>x.path),['light.power']);
  assert.deepEqual(patch(changed,{'light.power':null}),snapshot);
  return changed;
}

async function master(zip,name) {
  const {json,webp,rig}=originals[name];
  const bytes=await zip.file(name+'.json').async('nodebuffer');
  const image=await zip.file(name+'.webp').async('nodebuffer');
  const source=path.join(path.dirname(archive),'scene-trial',name);
  assert(bytes.equals(fs.readFileSync(source+'.json')),name+' published JSON');
  assert(image.equals(fs.readFileSync(source+'.webp')),name+' published WebP');
  assert.equal(sha(bytes),json,name+' JSON');
  assert.equal(sha(image),webp,name+' WebP');
  const spec=run('validate',{spec:E.parse(bytes.toString('utf8'))});
  const expected=run('new',{model:'nocturne.station@1',values:{'environment.id':rig[0]},locks});
  assert.deepEqual(spec,expected);
  assert.equal(JSON.stringify(spec,null,2)+'\n',bytes.toString('utf8'));
  const scene=run('resolve',{spec});
  assert.deepEqual(free.map(k=>scene.values[k]),rig);
  assert.deepEqual(scene.camera,{view:'full',yawDeg:0,tiltDeg:0,projection:'orthographic',centerMm:[0,0,0],spanMm:170,rollDeg:0});
  assert.equal(scene.mechanism.pointerClockwiseDeg,40.5);
  assert.deepEqual(['gauge.reading','gauge.label','lamp.lens','lamp.power','gauge.alloy','lamp.alloy']
    .map(k=>scene.values[k]),[65,'VOLUME','amber',0.75,'brass','brass']);
  const mounts=scene.instances.slice(1).map(i=>[i.id,i.socket,i.transform.translationMm]);
  assert.deepEqual(mounts,[['gauge','instrument',[-24,3,0]],['lamp','signal',[39,3,0]]]);
  // Socket origins in the orthographic frame, measured from its top left.
  const centers=mounts.map(([,,[x,y]])=>[450+x*900/scene.camera.spanMm,225-y*900/scene.camera.spanMm]);
  const preview=S.preview(spec,{quality:'preview',width:900});
  assert(preview && image.equals(fs.readFileSync(path.join(root,'library',preview))),name+' bundled preview');
  const frame=dependency('sharp')(image,{failOn:'warning',limitInputPixels:900*450});
  const info=await frame.metadata();
  assert.deepEqual([info.format,info.width,info.height,info.hasAlpha],['webp',900,450,false]);
  await frame.raw().toBuffer();
  const changed=edits(spec);
  console.log(name,{json,webp,preview,centers,rig});
  return {name,spec,bytes,changed,preview,centers};
}

async function editor(browser,{name,spec,bytes,changed,preview,centers},other) {
  const page=await browser.newPage({offline:true,viewport:{width:1440,height:900},reducedMotion:'reduce'});
  page.setDefaultTimeout(7500);
  const errors=[];
  page.on('pageerror',err=>errors.push(err.message));
  page.on('request',req=>{if(/^https?:/.test(req.url()))errors.push(req.url());});
  page.on('requestfailed',req=>{if(req.failure().errorText!=='net::ERR_ABORTED')errors.push(req.url());});
  const expect=doc=>assert.deepEqual(E.fromHash(new URL(page.url()).hash),doc);
  async function checkPlate(doc,src) {
    expect(doc);
    const plate=page.locator('#current img');
    assert.equal(await plate.getAttribute('src'),src);
    const hits=await plate.evaluate(async (img,points)=>{
      await img.decode();
      const r=img.getBoundingClientRect();
      return [img.naturalWidth,img.naturalHeight,...points.map(([x,y])=>
        document.elementFromPoint(r.left+x*r.width/900,r.top+y*r.height/450)?.closest('[data-tool]')?.dataset.tool)];
    },centers);
    assert.deepEqual(hits,[900,450,'dial','signal']);
  }
  await page.goto(file(path.join(root,'library/index.html')));
  await page.getByRole('button',{name:'Open design'}).click();
  await page.locator('#file').setInputFiles({name:name+'.json',mimeType:'application/json',buffer:bytes});
  await page.locator('#panel').waitFor({state:'hidden'});
  await checkPlate(spec,preview);
  const found=new Map();
  for(const tool of ['finish','build','dial','signal','camera','light']) {
    await page.click('#tab-'+tool);
    const controls=await page.evaluate(()=>[...document.querySelectorAll('button[data-action=lock]')].map(b=>{
      const key=b.dataset.key;
      const fields=[...document.querySelectorAll('input[data-key],button[data-action=choice]')].filter(el=>el.dataset.key===key);
      if(!fields.length)throw Error('Missing input for '+key);
      return [key,b.getAttribute('aria-pressed')==='true',fields.map(el=>el.disabled)];
    }));
    for(const [key,locked,disabled] of controls) {
      assert.equal(locked,spec.locks.includes(key),key);
      assert(disabled.every(v=>v===locked),key+' lock state');
      found.set(key,locked);
    }
  }
  assert.deepEqual([...found.keys()].sort(),[...E.keys].sort());
  const light=page.locator('input[type=number][data-key="light.power"]');
  await light.fill('1.25');
  await light.press('Tab');
  expect(changed);
  await page.click('button[data-action=undo]');
  await checkPlate(spec,preview);
  await page.click('button[data-action=redo]');
  expect(changed);
  await page.click('button[data-action=inherit][data-key="light.power"]');
  await checkPlate(spec,preview);
  await page.click('#pin');
  await page.click('#environments button[data-value="'+other.spec.values['environment.id']+'"]');
  expect(other.spec);
  assert.equal(await page.locator('#current img').getAttribute('src'),other.preview);
  assert.equal(await page.locator('#difference .diff-rows > div').count(),8);
  await page.click('button[data-action=restore]');
  await page.click('#pin');
  await checkPlate(spec,preview);
  await page.click('button[data-action=export]');
  const [download]=await Promise.all([page.waitForEvent('download'),page.click('#panel button[data-action=download]')]);
  assert(fs.readFileSync(await download.path()).equals(bytes),name+' restored JSON bytes');
  assert.deepEqual(errors,[]);
  await page.close();
  console.log(name+' passed offline import, all 30 fields, light edit, undo/redo, inheritance, rig switch, pinned restore and byte-identical download.');
}

async function main() {
  const args=process.argv.slice(2);
  assert(!args.length || args.length===1 && args[0]==='--data-only','Usage: node composer/qa/scene-handoff.cjs [--data-only]');
  const data=await require('../handoff.cjs').handoff();
  console.log('Station 3A ZIP SHA-256',sha(data));
  const zip=await dependency('jszip').loadAsync(data,{checkCRC32:true});
  assert.deepEqual(Object.keys(zip.files).sort(),['BRIEF.md','platform.json','platform.webp','window.json','window.webp']);
  assert.equal(locks.length,22);
  const a=await master(zip,'window'),b=await master(zip,'platform');
  const diff=run('diff',{a:a.spec,b:b.spec});
  assert.deepEqual(diff.values,[{path:'environment.id',before:'parlour',after:'platform'}]);
  assert.deepEqual(diff.locks,[]);
  assert.deepEqual(diff.effective.map(x=>x.path),free);
  assert.deepEqual(diff.sources.map(x=>x.path),free.slice(1));
  assert.deepEqual(patch(a.spec,{'environment.id':'platform'}),b.spec);
  assert.deepEqual(patch(b.spec,{'environment.id':'parlour'}),a.spec);
  console.log('Both masters passed. 22 locked fields, 8 editable, 1 authored difference and 7 inherited changes.');
  if(args.length)return;
  const browser=await launch();
  try {
    await editor(browser,a,b);
    await editor(browser,b,a);
  } finally {await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
