'use strict';
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const JSZip=require('jszip');
const sharp=require('sharp');
const folder=path.join(__dirname,'../.work');
fs.mkdirSync(folder,{recursive:true});
const temp=fs.mkdtempSync(path.join(folder,'integrity-'));
process.env.NOCTURNE_CACHE=temp;
after(()=>fs.rmSync(temp,{recursive:true,force:true,maxRetries:3}));

const I=require('../../library/scenes/engine.js');
const S=require('../../library/runtime.js');
const R=require('../scene-renderer.cjs');
const {bundle}=require('../scene-export.cjs');
const {verify}=require('../verify.cjs');
const {sha}=require('../store.cjs');
const J=require('../jobs.cjs');
const control=require('../../library/scenes/examples/control.json');
const cuff=require('../../library/scenes/examples/cuff.json');
const {signal}=new AbortController();

test('presentation, effective stock, light direction and pose have distinct image identities',()=>{
  const base=I.create();
  const id=S.identity(base);
  assert.equal(S.identity(cuff),id,'locks leave the pixels unchanged');
  assert.equal(S.identity(I.patch(base,{'gauge.alloy':'brass'})),id,'an identical local override shares the pixels');
  assert.equal(S.identity(I.patch(base,{'light.azimuthDeg':137})),id);
  for(const key of I.keys){
    const value=I.samples(base,key).find(v=>v!==null&&v!==I.resolve(base).values[key]);
    const next=I.patch(base,{[key]:key==='gauge.label'?'PRESSURE':value});
    assert.notEqual(S.identity(next),id,key);
  }
  const bare=I.locks(control,[]);
  assert.equal(S.identity(I.patch(bare,{'materials.leather':'forest'})),S.identity(bare));
  assert.notEqual(S.identity(I.patch(bare,{'materials.alloy':'copper'})),S.identity(bare));
  assert.deepEqual(S.settings({quality:'final'},control),{quality:'final',width:96,height:48,samples:24,seed:23});
  assert.equal(S.settings({quality:'final'},base).width,1200);
  assert.equal(S.settings({},control).width,900);
  assert.equal(S.preview(control,{quality:'final'}),null);
  for(const [opts,code] of [[null,'OPTIONS'],[{width:1120},'WIDTH'],[{width:'96'},'WIDTH'],
    [{quality:'low'},'QUALITY'],[{views:['full','full']},'VIEWS'],[{views:['../a']},'VIEWS'],[{path:'a'},'UNKNOWN_FIELD']]){
    assert.throws(()=>S.settings(opts),e=>e.issue?.code===code);
  }
  assert.throws(()=>J.start('render',cuff,{views:['full']}),e=>e.issue?.code==='VIEWS');
  const fixed=I.locks(cuff,['scene.view']);
  assert.throws(()=>J.start('export',fixed,{views:['full','movement']}),e=>e.issue?.code==='LOCKED');
});

test('one shared scene can lose an observer, detect corrupt output and recover from a bundled plate',async()=>{
  const a=J.start('render',control,{width:96}),b=J.start('render',control,{width:96});
  assert.ok(b.shared);
  assert.equal(J.cancel(a.id).status,'canceled');
  const second=await J.wait(b.id);
  assert.ok(second.cached);
  assert.equal(second.status,'complete');
  const bytes=fs.readFileSync(second.file);
  const info=await sharp(bytes).metadata();
  assert.deepEqual([info.width,info.height],[96,48]);
  assert.equal(sha(bytes),second.sha256);
  fs.writeFileSync(second.file,Buffer.from('damaged preview'));
  assert.equal(J.status(second.id).error.code,'DAMAGED_OUTPUT');
  const repaired=await R.frame(control,{width:96,quality:'preview'},signal);
  assert.ok(repaired.data.equals(bytes));
  assert.equal(J.status(second.id).status,'complete');
});

test('a scene ZIP rejects changed poses, lights, material records, image bytes, entries and damaged CRCs',async()=>{
  const receipt=await bundle(cuff,S.settings({views:['full','movement']}),signal);
  const original=fs.readFileSync(receipt.file);
  const checked=await verify(receipt.file);
  assert.equal(checked.key,receipt.key);
  // Only the instrument's generated maps can be absent on a clean checkout.
  const missing=Object.keys(require('../../library/previews.js').build.files)
    .filter(file=>file.startsWith('.work/')&&!fs.existsSync(path.resolve(__dirname,'../..',file)));
  assert.deepEqual(checked.local,{changed:[],missing,skipped:[]});
  const bad=path.join(temp,'changed.zip');
  async function alter(edit,expected){
    const zip=await JSZip.loadAsync(original);
    const m=I.parse(await zip.file('manifest.json').async('string'));
    await edit(m,zip);
    zip.file('manifest.json',JSON.stringify(m));
    fs.writeFileSync(bad,await zip.generateAsync({type:'nodebuffer',compression:'STORE'}));
    await assert.rejects(verify(bad),e=>e.issue?.code===expected);
  }
  await alter(m=>m.mechanism.pointerClockwiseDeg=5,'MANIFEST');
  await alter(m=>m.environment.values['light.azimuthDeg']=12,'MANIFEST');
  await alter(m=>m.views[1].camera.centerMm=[3,2,1],'MANIFEST');
  await alter(m=>m.provenance.materials[0].name='Unknown','MANIFEST');
  await alter(m=>m.renderer.files['../different']=m.renderer.files['studio.py'],'MANIFEST');
  await alter(m=>m.views[0].renderKey='0'.repeat(64),'MANIFEST');
  await alter((m,zip)=>zip.file(m.views[0].file,'not a frame',{createFolders:false}),'DIGEST');
  await alter((m,zip)=>zip.file('other.txt','extra'),'ENTRY');
  const damaged=Buffer.from(original);
  damaged[51]^=1;
  fs.writeFileSync(bad,damaged);
  await assert.rejects(verify(bad),e=>e.issue?.code==='CRC');
  await assert.rejects(S.importFile(new Blob([damaged])),e=>e.issue?.code==='CORRUPT');
  assert.deepEqual(await S.importFile(new Blob([original])),cuff);
  const repeat=await bundle(cuff,S.settings({views:['full','movement']}),signal);
  assert.equal(receipt.sha256,repeat.sha256);
});
