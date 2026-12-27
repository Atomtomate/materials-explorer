'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const http=require('node:http');
const {once}=require('node:events');
const {download,manager}=require('../setup.cjs');
const {sha}=require('../store.cjs');
const {openStudio}=require('../open.cjs');

test('pack transfers enforce the embedded size, digest and cancellation',async t=>{
  const dir=path.resolve(__dirname,'../.work');
  fs.mkdirSync(dir,{recursive:true});
  const temp=fs.mkdtempSync(path.join(dir,'download-'));
  t.after(()=>fs.rmSync(temp,{recursive:true,force:true}));
  const pack={url:'https://example.invalid/runtime',bytes:3,sha256:sha('abc')};
  const get=(body,signal=new AbortController().signal)=>download(pack,path.join(temp,body),signal,
    value=>assert.ok(value>=0&&value<=75),async url=>{assert.equal(url,pack.url);return new Response(body)});
  await get('abc');
  assert.equal(fs.readFileSync(path.join(temp,'abc'),'utf8'),'abc');
  await assert.rejects(get('ab'),/incomplete/);
  await assert.rejects(get('abd'),/damaged/);
  await assert.rejects(get('abcd'),/size/);
  await assert.rejects(get('stop',AbortSignal.abort()),{name:'AbortError'});
});

test('the source checkout never installs or removes a managed runtime',()=>{
  const setup=manager();
  for(const action of ['install','remove','cancel','anything'])assert.throws(()=>setup.start(action),/unavailable/);
});

test('launcher chooses another port, serves application pages and restricts setup',async t=>{
  const other=http.createServer((req,res)=>res.end('unrelated'));
  other.listen(0,'127.0.0.1');
  await once(other,'listening');
  t.after(()=>other.close());
  const first=await openStudio({editor:'home',port:other.address().port,launch:false});
  t.after(()=>first.server.close());
  const origin=new URL(first.url).origin;
  assert.notEqual(first.server.address().port,other.address().port);
  assert.equal(first.url,origin+'/index.html');
  for(const url of ['/index.html','/home.css','/docs/getting-started.html','/examples/constellate/index.html',
    '/output/nocturne/scene-trial/native-window.png','/desk/materials/studio/composer/rendering.js']){
    const res=await fetch(origin+url,{method:'HEAD'});
    assert.equal(res.status,200,url);
  }
  for(const url of ['/docs/../tools/package.cjs','/.work/release/dist/renderer.tar.gz','/output/nocturne/reference-review.html'])
    assert.equal((await fetch(origin+url)).status,404);
  const post=(body,from=origin)=>fetch(origin+'/api/studio/renderer',{method:'POST',
    headers:{origin:from,'content-type':'application/json'},body:JSON.stringify(body)});
  assert.equal((await post({action:'check'},'https://example.org')).status,403);
  assert.equal((await post({action:'install',url:'https://example.org'})).status,400);
  assert.equal((await post({action:'remove'})).status,400);
  assert.equal((await post({action:'check'})).status,202);
  const state=await (await fetch(origin+'/api/studio/health')).json();
  assert.ok(['check','ready','error'].includes(state.renderer.stage));
  assert.equal(state.renderer.managed,false);
  const again=await openStudio({editor:'home',port:first.server.address().port,launch:false});
  assert.equal(again.server,undefined);
  assert.equal(again.url,first.url);
});
