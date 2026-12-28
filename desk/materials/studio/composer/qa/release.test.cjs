'use strict';
const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
process.env.NOCTURNE_CACHE=path.resolve(__dirname,'../.work/release-'+process.pid);
process.env.NOCTURNE_PYTHON=path.join(process.env.NOCTURNE_CACHE,'no-python');
const {root}=require('../store.cjs');
const {listen}=require('../server.cjs');
const {checkPreviews}=require('../open.cjs');
const {isStudyViewer}=require('../public-assets.cjs');
const studio='desk/materials/studio/';
let server,origin;
before(async()=>{
  server=await listen({port:0});
  origin='http://127.0.0.1:'+server.address().port;
});
after(()=>new Promise(resolve=>server.close(resolve)));

test('release checks the dial manifest and rejects a damaged preview',t=>{
  checkPreviews();
  const last=Object.values(require('../../patterns/manifest.json').plates).at(-1);
  const target=path.join(root,'patterns',last.file),read=fs.readFileSync;
  // Simulate damage on read. Leave the packaged images and manifest intact.
  t.mock.method(fs,'readFileSync',(file,...args)=>file===target?Buffer.from('damaged'):read(file,...args));
  assert.throws(checkPreviews,{message:'Damaged preview '+last.file});
});

test('inventory downloads expose the original CSV bytes with or without JavaScript',async()=>{
  const files=['objects.csv','parts.csv','staged/objects.csv','staged/parts.csv'];
  const dir='scenes/inventory/';
  if(fs.existsSync(path.join(root,dir,'revised-parts.csv')))files.push('revised-parts.csv');
  for(const file of files){
    const url=origin+'/'+studio+dir+file;
    const data=fs.readFileSync(path.join(root,dir,file));
    for(const method of ['GET','HEAD']){
      const res=await fetch(url,{method});
      assert.equal(res.status,200,file);
      assert.equal(res.headers.get('content-type'),'text/csv; charset=utf-8');
      assert.match(res.headers.get('content-disposition'),/^attachment/);
      assert.equal(Number(res.headers.get('content-length')),data.length);
      assert.deepEqual(Buffer.from(await res.arrayBuffer()),method==='HEAD'?Buffer.alloc(0):data);
    }
  }
});

test('the public Star Glass page resolves only at its published spelling',async()=>{
  const folder=origin+'/'+studio+'scenes/studies/star_glass/';
  for(const [name,status] of [['index.html',200],['Index.html',404]]){
    const page=await fetch(folder+name,{method:'HEAD',redirect:'error'});
    assert.equal(page.status,status,name);
  }
});

test('Star Glass publishes the comparison pages, without shipping the study scripts',async()=>{
  const study='scenes/studies/star_glass/',viewer=study+'examples/vitreous/qa/';
  const html=fs.readFileSync(path.join(root,study,'index.html'),'utf8');
  const notes=html.match(/id="stock"\s+href="([^"]+)"/)[1];
  assert.ok(!notes.includes('trial/'));
  const paths=['index.html','bench.css','bench.js','README.md','plates/vault-patch.webp',
    'midnight/precision-dial.webp','joint/index.html','joint/joint.css','joint/joint.js',
    'joint/joint-data.js','joint/joint-rays.js','joint/plates/reading-seated.webp'];
  for(const file of paths){
    assert.ok(isStudyViewer(studio+viewer+file),file);
    if(file.startsWith('joint/')&&!fs.existsSync(path.join(root,viewer,'joint/index.html')))continue;
    const response=await fetch(origin+'/'+studio+viewer+file,{method:'HEAD'});
    assert.equal(response.status,200,file);
  }
  for(const file of ['compare.py','check-page.cjs','test.js','joint/geometry.py','joint/private.js','plates/.work/a.webp'])
    assert.equal(isStudyViewer(studio+viewer+file),false,file);
  const target=new URL(notes,origin+'/'+studio+study+'index.html');
  assert.equal((await fetch(target,{method:'HEAD'})).status,200);
});

test('HTTP JSON preserves UTF-8 labels and rejects malformed bytes before parsing',async()=>{
  const post=body=>fetch(origin+'/api/studio',{method:'POST',headers:{'content-type':'application/json'},body});
  const bytes=Buffer.from(JSON.stringify({method:'new',params:{values:{'dial.label':'Café'}}}));
  const ok=await post(bytes);
  assert.equal(ok.status,200);
  assert.equal((await ok.json()).result.values['dial.label'],'Café');
  bytes[bytes.indexOf('é')]=0xff;
  const invalid=await post(bytes);
  assert.equal(invalid.status,400);
  assert.deepEqual((await invalid.json()).error,{code:'ENCODING',path:'',message:'Expected UTF-8 JSON text.'});
});
