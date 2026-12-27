'use strict';
// A placement must be portable between the browser script and every transport.
const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const {setTimeout:delay}=require('node:timers/promises');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport,getDefaultEnvironment}=require('@modelcontextprotocol/client/stdio');
const sharp=require('sharp');
const work=path.resolve(__dirname,'../.work');
fs.mkdirSync(work,{recursive:true});
const parent=fs.realpathSync(work);
const scratch=fs.mkdtempSync(path.join(parent,'placed-api-'));
process.env.NOCTURNE_CACHE=scratch;
process.env.NOCTURNE_PYTHON=path.join(scratch,'no-blender');
const api=require('../operations.cjs');
const jobs=require('../jobs.cjs');
const P=require('../../library/placement/engine.js');
const {model}=P;
const {sha}=require('../store.cjs');
const fixture=P.create(P.example('cuff'));
let server,origin,client;
before(async()=>{
  server=await require('../server.cjs').listen({port:0});
  // Synchronous CLI runs can block both ends of a reused socket past its idle timeout.
  server.maxRequestsPerSocket=1;
  origin='http://127.0.0.1:'+server.address().port;
  client=new Client({name:'placement-acceptance',version:'1.0.0'});
  await client.connect(new StdioClientTransport({
    command:process.execPath,args:[require.resolve('../mcp.mjs')],
    env:{...getDefaultEnvironment(),NOCTURNE_CACHE:scratch,NOCTURNE_PYTHON:process.env.NOCTURNE_PYTHON}
  }));
});
after(async()=>{
  await client?.close();
  api.shutdown();
  if(server)await new Promise(resolve=>server.close(resolve));
  const folder=fs.realpathSync(scratch);
  assert.equal(path.dirname(folder),parent);
  assert(path.basename(folder).startsWith('placed-api-'));
  fs.rmSync(folder,{recursive:true,force:true,maxRetries:3});
});
function cli(method,input,failed=false,args=['-']){
  const r=spawnSync(process.execPath,[require.resolve('../cli.cjs'),method,...args],{
    input:input===undefined?undefined:JSON.stringify(input),encoding:'utf8',timeout:30000,windowsHide:true
  });
  assert.equal(r.status,failed?2:0,r.error?.message||r.stderr.slice(0,350));
  const result=JSON.parse(failed?r.stderr:r.stdout);
  return failed?result.error:result;
}
async function rpc(method,params,failed=false){
  const res=await fetch(origin+'/api/studio',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({method,params})});
  const body=await res.json();
  assert.equal(res.status,failed?400:200,JSON.stringify(body.error));
  return body[failed?'error':'result'];
}
async function mcp(name,params,failed=false){
  const res=await client.callTool({name,arguments:params});
  assert.equal(!!res.isError,failed,JSON.stringify(res.content).slice(0,320));
  assert.deepEqual(JSON.parse(res.content[0].text),res.structuredContent);
  return failed?res.structuredContent.error:res.structuredContent;
}
async function compare(method,params,code,field){
  let expected;
  if(code)assert.throws(()=>api.execute(method,params),e=>{
    expected=api.issue(e);
    return expected.code===code&&expected.path===field;
  });
  else expected=api.execute(method,params);
  assert.deepEqual(cli(method,params,!!code),expected);
  assert.deepEqual(await rpc(method,params,!!code),expected);
  assert.deepEqual(await mcp(method,params,!!code),expected);
  return expected;
}

test('discovery and creation share the same safe choices, examples and schemas',async()=>{
  assert.equal(cli('help',undefined,false,[]).placementModel,model);
  assert.equal(api.execute('describe').placementModel,model);
  const {tools}=await client.listTools();
  for(const name of ['new','patch']){
    const fields=tools.find(t=>t.name===name).inputSchema.properties;
    for(const k of ['support','camera','light','lateralMm'])assert((fields.values||fields.changes).properties[k]);
  }
  assert.deepEqual((await compare('catalog',{model})).choices,P.list());
  assert.deepEqual((await compare('catalog',{model,design:fixture.design})).choices,P.list(fixture.design));
  assert.deepEqual(await compare('schema',{model}),P.schema);
  const info=await compare('describe',{model});
  assert(info.methods.includes('render'));
  const support=await compare('describe',{model,path:'support'});
  assert.deepEqual(support.choices.map(c=>c.options),P.list().map(c=>[c.support]));
  assert.throws(()=>api.execute('describe',{model}).paths.push('scale'),TypeError);
  for(const {host,support} of P.list()){
    const spec=await compare('new',{model,example:host,values:{support}});
    assert.deepEqual(spec,P.create(P.example(host),{support}));
    assert.deepEqual(await compare('resolve',{spec}),P.resolve(spec));
    const {url}=await compare('link',{spec});
    assert.deepEqual(P.fromHash(new URL(url).hash),spec);
    assert(new URL(url).pathname.endsWith('/library/index.html'));
    const img=await fetch(origin+'/output/nocturne/'+P.preview(spec));
    assert.equal(img.status,200);
    assert.equal(img.headers.get('content-type'),'image/png');
    await img.body.cancel();
  }
});

test('custom designs survive file, CLI, HTTP and MCP replay with distinct scene and subject cameras',async()=>{
  const I=api.engine(fixture.design.model);
  const design=I.patch(fixture.design,{'gauge.reading':28,'scene.yawDeg':21});
  const original=JSON.stringify(design);
  const spec=await compare('new',{model,design,values:{support:'bench',light:'right',camera:'low',lateralMm:5}});
  assert.deepEqual(spec.design,design);
  const saved=path.join(scratch,'placement.json');
  fs.writeFileSync(saved,JSON.stringify(spec,null,2));
  assert.deepEqual(cli('validate',undefined,false,[saved]),spec);
  const changes={camera:'high',lateralMm:-3,'gauge.reading':47};
  const moved=await compare('patch',{spec,changes});
  assert.deepEqual(cli('patch',changes,false,[saved,'-']),moved);
  const replay=await compare('resolve',{spec:moved});
  assert.deepEqual(replay.assembly.camera,I.resolve(design).camera);
  assert.equal(replay.camera,'high');
  assert.equal(replay.lateralMm,-3);
  assert.equal(replay.light,'right');
  assert.equal(replay.assembly.values['gauge.reading'],47);
  assert.equal(replay.preview,null);
  assert.equal(JSON.stringify(design),original);
  const diff=await compare('diff',{a:spec,b:moved});
  assert.deepEqual(diff.placement.map(c=>c.path),['camera','lateralMm']);
  assert.deepEqual(diff.design.values.map(c=>c.path),['gauge.reading']);
  const locked=await compare('lock',{spec:moved,locks:[...design.locks,'gauge.reading']});
  assert(locked.design.locks.includes('gauge.reading'));
  assert.deepEqual((await compare('validate',{spec:locked})),locked);
});

test('a saved instrument becomes a placement without splicing JSON or replacing a file',()=>{
  const design=path.join(scratch,'wrist instrument.json');
  const scene=path.join(scratch,'scene.json');
  const changed=path.join(scratch,'low.json');
  fs.writeFileSync(design,JSON.stringify(fixture.design));
  assert.deepEqual(cli('catalog',undefined,false,['--design',design]).choices,P.list(fixture.design));
  const spec=cli('new',{support:'bench',light:'right'},false,['--design',design,'-','--out',scene]);
  assert.deepEqual(spec,P.parse(fs.readFileSync(scene,'utf8')));
  const edited=cli('patch',{camera:'low'},false,[scene,'-','--out',changed]);
  assert.deepEqual(P.parse(fs.readFileSync(changed,'utf8')),P.patch(spec,{camera:'low'}));
  assert.equal(edited.camera,'low');
  const retry=spawnSync(process.execPath,[require.resolve('../cli.cjs'),'new','--design',design,'--out',scene],
    {windowsHide:true,encoding:'utf8'});
  assert.equal(JSON.parse(retry.stderr).error.code,'EEXIST');
  assert.deepEqual(JSON.parse(fs.readFileSync(scene,'utf8')),spec);
  assert.deepEqual(JSON.parse(fs.readFileSync(design,'utf8')),fixture.design);
  assert.equal(cli('new',{},true,['--design','-','-']).code,'STDIN_REUSED');
});

test('all transports reject a cuff on the rail, invalid transforms and mixed locked edits',async()=>{
  const spec=fixture;
  await compare('new',{model,design:spec.design,values:{support:'rail'}},'UNSUPPORTED_PLACEMENT','/support');
  await compare('patch',{spec,changes:{support:'rail'}},'UNSUPPORTED_PLACEMENT','/support');
  await compare('patch',{spec,changes:{camera:'raised'}},'INVALID_VALUE','/camera');
  await compare('patch',{spec,changes:{light:'platform'}},'INVALID_VALUE','/light');
  await compare('patch',{spec,changes:{lateralMm:9}},'INVALID_VALUE','/lateralMm');
  await compare('patch',{spec,changes:{camera:'low','materials.alloy':'nickel'}},'LOCKED','/design/values/materials.alloy');
  const corrupt={...spec,transform:{...spec.transform,translationMm:[0,-5,0]}};
  await compare('validate',{spec:corrupt},'INVALID_TRANSFORM','/transform/translationMm/1');
  await compare('new',{model,example:'station',design:spec.design},'ARGUMENTS','');
  await compare('new',{model},'ARGUMENTS','');
  const panel=P.create(P.example('station'),{support:'rail'});
  await compare('patch',{spec:panel,changes:{lateralMm:1}},'INVALID_VALUE','/lateralMm');
  assert.deepEqual(spec,P.create(P.example('cuff')));
});

test('queue separates placements and cancels just one observer of a shared frame',async()=>{
  const panel=P.create(P.example('station'));
  const opts={width:720};
  const first=jobs.start('render',panel,opts);
  const duplicate=jobs.start('render',panel,opts);
  const rail=jobs.start('render',P.patch(panel,{support:'rail'}),opts);
  assert.equal(first.shared,false);
  assert.equal(duplicate.shared,true);
  assert.equal(rail.shared,false);
  assert.equal(jobs.cancel(first.id).status,'canceled');
  const [a,b]=await Promise.all([jobs.wait(duplicate.id),jobs.wait(rail.id)]);
  assert.equal(a.status,'complete',a.error?.message);
  assert.equal(b.status,'complete',b.error?.message);
  assert.equal(a.report.contacts.length,2);
  assert.equal(b.report.contacts.length,4);
  assert.notEqual(a.key,b.key);
  assert.notEqual(a.sha256,b.sha256);
});

test('three supported pairs deliver identical WebP and fit measurements without installed Blender',async()=>{
  for(const {host,support} of P.list()){
    const spec=P.create(P.example(host),{support});
    const params={spec,options:{width:720,quality:'preview'}};
    const local=cli('render',params);
    const others=await Promise.all([rpc,mcp].map(async call=>{
      let job=await call('render',params);
      for(let n=0;n<150&&['queued','running'].includes(job.status);n++){
        await delay(50);
        job=await call('status',{id:job.id});
      }
      return job;
    }));
    for(const job of [local,...others]){
      assert.equal(job.status,'complete',job.error?.message);
      assert.equal(job.report.source,'bundled');
      assert.deepEqual(job.report.transform,spec.transform);
      assert.equal(job.sha256,local.sha256);
      assert.deepEqual(job.report,local.report);
      assert.deepEqual(job.report.assemblyCamera,P.resolve(spec).assembly.camera);
    }
    const result=await fetch(origin+local.url);
    const data=Buffer.from(await result.arrayBuffer());
    assert.equal(sha(data),local.sha256);
    const {width,height,format}=await sharp(data).metadata();
    assert.deepEqual([width,height,format],[720,480,'webp']);
  }
});
