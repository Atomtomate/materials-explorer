'use strict';
const {test,after,before}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const fs=require('node:fs');
const http=require('node:http');
const {setTimeout:delay}=require('node:timers/promises');
const scratch=path.resolve(__dirname,'../.work');
fs.mkdirSync(scratch,{recursive:true});
const temp=fs.mkdtempSync(path.join(scratch,'service-'));
process.env.NOCTURNE_CACHE=temp;
const C=require('../design.js');
const S=require('../runtime.js');
const jobs=require('../jobs.cjs');
const {openStudio}=require('../open.cjs');
const {sha}=require('../store.cjs');

let server,origin;
before(async()=>{
  const first=await openStudio({port:0,launch:false});
  origin=new URL(first.url).origin;
  server=first.server;
});
after(async()=>{
  jobs.shutdown();
  if(server)await new Promise(resolve=>server.close(resolve));
  fs.rmSync(temp,{recursive:true,force:true});
});
const send=(text,extra={})=>fetch(origin+'/api/studio',{method:'POST',
  headers:{'content-type':'application/json',...extra},body:text});
async function rpc(method,params){
  const res=await send(JSON.stringify({method,params}));
  const body=await res.json();
  if(body.error)throw Object.assign(Error(body.error.message),body.error);
  return body.result;
}
async function request(method,params){
  let j=await rpc(method,params);
  while(['queued','running'].includes(j.status)){
    await delay(100);
    j=await rpc('status',{id:j.id});
  }
  assert.equal(j.status,'complete',j.error?.message);
  return j;
}
test('entry point, existing instance, study links, public records and fonts',async()=>{
  assert.equal(server.address().address,'127.0.0.1');
  const second=await openStudio({port:server.address().port,launch:false});
  assert.equal(second.server,undefined);
  assert.equal(second.url,origin+'/desk/materials/studio/index.html');
  const home=await fetch(origin);
  assert.equal(home.status,200);
  assert.match(await home.text(),/composer\/app\.js/);
  const routes=['studies.html','studio.css','viewer.js','catalog/index.html','catalog/manifest.json',
    'composer/design.js','composer/runtime.js','composer/schema.json','patterns/index.html',
    'patterns/engine.js',S.preview(C.create())];
  for(const name of routes){
    const res=await fetch(origin+'/desk/materials/studio/'+name,{method:'HEAD'});
    assert.equal(res.status,200,name);
    assert.ok(+res.headers.get('content-length')>0);
  }
  assert.equal((await fetch(origin+'/assets/fonts/eb-garamond.css')).status,200);
  for(const entry of require('../../catalog/manifest.json')){
    if(!entry.url?.startsWith('../'))continue;
    const url=new URL(entry.url,origin+'/desk/materials/studio/catalog/index.html');
    const res=await fetch(url,{method:'HEAD'});
    assert.equal(res.status,200,entry.id);
    assert.match(res.headers.get('content-type'),/^text\/plain/);
  }
});
test('private paths, unknown inputs, off-origin calls and malformed JSON',async()=>{
  for(const part of ['.work/composer-seed/inputs.json','composer/node_modules/sharp/package.json',
    'composer/qa/service.test.cjs','composer/server.cjs','composer/%2Ework/TEAM.md','..%2f..%2f..%2fREADME.md','composer%5C.work%5CTEAM.md']){
    const res=await fetch(origin+'/desk/materials/studio/'+part);
    assert.equal(res.status,404,part);
  }
  const badHost=await new Promise((resolve,reject)=>{
    http.get(origin+'/',{headers:{host:'unrelated.invalid'}},r=>{r.resume();resolve(r.statusCode)}).on('error',reject);
  });
  assert.equal(badHost,403);
  assert.equal((await send('{}',{origin:'https://example.org'})).status,403);
  assert.equal((await send('{}',{'content-type':'text/plain'})).status,415);
  assert.equal((await send(' '.repeat(100000))).status,413);
  for(const data of ['null','{','{"method":"new","method":"catalog"}','{"method":"__proto__"}','{"method":"new","extra":1}']){
    const res=await send(data);
    assert.equal(res.status,400);
    assert.equal(typeof (await res.json()).error.message,'string');
  }
  assert.equal((await fetch(origin+'/artifact/nope.zip')).status,404);
  await assert.rejects(rpc('render',{spec:C.create(),options:{output:'../test.png'}}),{code:'UNKNOWN_FIELD'});
  await assert.rejects(rpc('export',{spec:C.create({},['scene.view']),options:{views:['left']}}),{code:'LOCKED'});
});
test('agent patch and browser-facing render receipts agree on the design and both image digests',async()=>{
  const spec=await rpc('patch',{model:C.catalog.model,changes:{'materials.hardware.alloy':'copper','handles.left.wear':.75}});
  const r=await rpc('resolve',{spec});
  assert.equal(r.values['handles.right.alloy'],'copper');
  assert.equal(r.values['handles.right.wear'],.5);
  assert.equal(r.values['handles.left.wear'],.75);
  const job=await request('render',{spec});
  assert.ok(job.cached);
  assert.equal(job.rawSha256,S.bundled(spec).sha256);
  for(const [url,key] of [[job.url,'rawSha256'],[job.labelledUrl,'sha256']]){
    const res=await fetch(origin+url);
    assert.equal(res.headers.get('content-type'),'image/webp');
    assert.equal(sha(Buffer.from(await res.arrayBuffer())),job[key]);
  }
});
test('multi-view export served as a download can be imported without extracting files',async()=>{
  const spec=C.create({'dial.label':'Grâce'},['scene.lighting']);
  const job=await request('export',{spec,options:{views:['cabinet','left','plaque']}});
  const res=await fetch(origin+job.url);
  assert.equal(res.headers.get('content-type'),'application/zip');
  assert.match(res.headers.get('content-disposition'),/^attachment;/);
  const bytes=Buffer.from(await res.arrayBuffer());
  assert.equal(sha(bytes),job.sha256);
  assert.deepEqual(await S.importFile(new Blob([bytes])),spec);
  bytes[80]^=1;
  await assert.rejects(S.importFile(new Blob([bytes])),error=>error.issue?.code==='CORRUPT');
});
