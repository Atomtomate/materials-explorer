'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const {spawnSync}=require('node:child_process');
const JSZip=require('jszip');
const C=require('../design.js');
const I=require('../../library/scenes/engine.js');
const station=require('../../library/station/engine.js');
const cabinet=require('../runtime.js');
const {studio:instrument}=require('../../library/editor.js');

const encoding={code:'ENCODING',path:'',message:'Expected UTF-8 JSON text.'};
const rejects=code=>error=>error.issue?.code===code;
async function archive(bytes,options={}){
  const zip=new JSZip();
  zip.file('design.json',bytes);
  return zip.generateAsync({type:'nodebuffer',compression:'STORE',...options});
}

for(const [model,editor,field] of [
  [C,cabinet,'plaque.label'],[I,instrument,'gauge.label'],[station,instrument,'gauge.label']
]){
  test(model.catalog.model+' keeps UTF-8 labels and locks in JSON and stored ZIP imports',async()=>{
    const doc=model.create({[field]:'Étoile'},[field]);
    const json=JSON.stringify(doc),bad=Buffer.from(json,'latin1');
    const utf8=Buffer.from('\uFEFF'+json);
    const read=data=>editor.importFile(new Blob([data]));
    const named=await archive(utf8);
    // A stored member may carry the UTF-8 filename flag in both headers.
    named.writeUInt16LE(0x800,6);
    named.writeUInt16LE(0x800,named.readUInt32LE(named.length-6)+8);
    for(const bytes of [utf8,await archive(utf8),named])assert.deepEqual(await read(bytes),doc);
    for(const bytes of [bad,await archive(bad)])await assert.rejects(read(bytes),{issue:encoding});
    const corrupt=await archive(bad);
    corrupt[corrupt.readUInt16LE(26)+30]^=1;
    await assert.rejects(read(corrupt),rejects('CORRUPT'));
    await assert.rejects(read(await archive(utf8,{streamFiles:true})),rejects('PACKAGE'));
    const max=Buffer.alloc(65536,0x20);
    utf8.copy(max);
    assert.deepEqual(await read(max),doc);
    await assert.rejects(read(Buffer.concat([max,Buffer.from(' ')])),rejects('SIZE'));
  });
}

test('text and byte inputs report the same nested duplicate field',()=>{
  const json='{"a/b":[{"x":1,"x":2}]}';
  for(const engine of [C,I]){
    for(const input of [json,Buffer.from(json),new TextEncoder().encode(json).buffer]){
      assert.throws(()=>engine.parse(input),error=>
        error.issue?.code==='DUPLICATE_FIELD'&&error.issue.path==='/a~1b/0/x');
    }
    assert.throws(()=>engine.parse(Buffer.alloc(0)),rejects('INVALID_JSON'));
    assert.throws(()=>engine.parse({}),rejects('INVALID_JSON'));
    assert.throws(()=>engine.parse(Buffer.from([0xc3])),{issue:encoding});
  }
});

test('GLB validates the output directory before reading a design, then reads strict UTF-8',t=>{
  const parent=path.resolve(__dirname,'../.work');
  fs.mkdirSync(parent,{recursive:true});
  const dir=fs.mkdtempSync(path.join(parent,'glb-input-'));
  t.after(()=>{
    assert.equal(path.dirname(fs.realpathSync(dir)),fs.realpathSync(parent));
    fs.rmSync(dir,{recursive:true,force:true,maxRetries:3});
  });
  const cli=(input,out,stdin)=>{
    const result=spawnSync(process.execPath,[require.resolve('../../library/mechanism/export.cjs'),
      input,'--out',out],{cwd:dir,input:stdin,encoding:'utf8',windowsHide:true,timeout:30000});
    assert.equal(result.status,2,result.error?.message||result.stderr);
    assert.equal(result.stdout,'');
    return JSON.parse(result.stderr).error;
  };
  const bad=Buffer.from(JSON.stringify(I.create({'gauge.label':'Étoile'})),'latin1');
  fs.writeFileSync(path.join(dir,'bad.json'),bad);
  fs.mkdirSync(path.join(dir,'dir.glb'));
  for(const out of ['missing/out.glb','bad.json/out.glb','dir.glb']){
    const issue=cli('missing.json',out);
    assert.equal(issue.code,'OUTPUT_PATH');
    assert.equal(issue.path,'/out');
  }
  assert.deepEqual(cli('bad.json','out.glb'),encoding);
  assert.deepEqual(cli('-','out.glb',bad),encoding);
  assert.deepEqual(fs.readdirSync(dir).sort(),['bad.json','dir.glb']);
});

test('loopback navigation keeps local frames working and isolates HTML windows',async t=>{
  const {listen,entrance}=require('../server.cjs');
  const server=await listen({port:0});
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  const origin='http://127.0.0.1:'+server.address().port;
  const get=(url,dest,site)=>new Promise((resolve,reject)=>{
    const headers={'sec-fetch-mode':'navigate','sec-fetch-dest':dest,'sec-fetch-site':site};
    http.get(origin+url,{headers,agent:false},response=>{
      response.on('end',()=>resolve(response));
      response.resume();
    }).on('error',reject);
  });
  const top=await get(entrance,'document','cross-site');
  assert.equal(top.statusCode,200);
  assert.equal(top.headers['cross-origin-opener-policy'],'same-origin');
  assert.equal((await get(entrance,'iframe','cross-site')).statusCode,403);
  assert.equal((await get(entrance,'iframe','same-origin')).statusCode,200);
  const script=await fetch(origin+'/desk/materials/studio/composer/design.js');
  assert.equal(script.status,200);
  assert.equal(script.headers.get('cross-origin-opener-policy'),null);
  await script.arrayBuffer();
});
