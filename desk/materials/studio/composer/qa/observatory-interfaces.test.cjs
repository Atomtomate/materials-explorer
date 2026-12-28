'use strict';
// A studio that carries this one room can inspect or replay it with no Blender
// process, additional server routes, or changes to its instrument catalog.
const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport}=require('@modelcontextprotocol/client/stdio');
const M=require('../../scenes/model.js');
const api=require('../operations.cjs');
const {model}=M;
let server,origin,client;
before(async()=>{
  server=await require('../server.cjs').listen({port:0});
  origin='http://127.0.0.1:'+server.address().port;
  client=new Client({name:'observatory-test',version:'1.0.0'});
  await client.connect(new StdioClientTransport({command:process.execPath,args:[require.resolve('../mcp.mjs')]}));
});
after(async()=>{
  await client?.close();
  api.shutdown();
  if(server)await new Promise(resolve=>server.close(resolve));
});
function cli(method,p,failed=false){
  const run=spawnSync(process.execPath,[require.resolve('../cli.cjs'),method,...(p?['-']:[])],{
    input:p?JSON.stringify(p):undefined,encoding:'utf8',timeout:30000,windowsHide:true
  });
  assert.equal(run.status,failed?2:0,run.error?.message||run.stderr);
  return failed?JSON.parse(run.stderr).error:JSON.parse(run.stdout);
}
async function parity(method,params,errorCode){
  let expected;
  if(errorCode)assert.throws(()=>api.execute(method,params),e=>{
    expected=api.issue(e);
    return expected.code===errorCode;
  });
  else expected=api.execute(method,params);
  const response=await fetch(origin+'/api/studio',{method:'POST',headers:{'Content-Type':'application/json'},
    body:JSON.stringify({method,params})});
  assert.equal(response.status,errorCode?400:200);
  assert.deepEqual(await response.json(),errorCode?{error:expected}:{result:expected});
  assert.deepEqual(cli(method,params,Boolean(errorCode)),expected);
  const reply=await client.callTool({name:method,arguments:params});
  assert.equal(!!reply.isError,Boolean(errorCode),reply.content?.[0]?.text.slice(0,320));
  assert.deepEqual(JSON.parse(reply.content[0].text),reply.structuredContent);
  assert.deepEqual(reply.structuredContent,errorCode?{error:expected}:method==='sweep'?{specs:expected}:expected);
  return expected;
}

test('one optional room appears in discovery with typed Mood controls',async()=>{
  assert.equal(api.execute('describe').roomModel,model);
  assert.equal(cli('help').roomModel,model);
  const {tools}=await client.listTools();
  assert.equal(tools.length,Object.keys(api.methods).length);
  for(const name of ['new','patch']){
    const props=tools.find(t=>t.name===name).inputSchema.properties;
    const fields=(props.values||props.changes).properties;
    assert.deepEqual(fields['mood.time'].enum,M.entries.map(e=>e.time));
    assert.deepEqual(fields['mood.lamp'].enum,['auto','on','off']);
  }
  const catalog=await parity('catalog',{model});
  assert.deepEqual(catalog.examples,[M.create(),M.create('00:00')]);
  assert.deepEqual((await parity('describe',{model})).paths,['mood.time','mood.lamp']);
  assert.deepEqual((await parity('schema',{model})).properties.mood.properties.time.enum,M.entries.map(e=>e.time));
  assert.equal((await parity('describe',{model,path:'mood.lamp'})).default,'auto');
});

test('same composition across editor, CLI, loopback and MCP',async()=>{
  const dawn=await parity('new',{model});
  const dark=await parity('patch',{spec:dawn,changes:{'mood.time':'00:00'}});
  const off=await parity('patch',{model,changes:{'mood.time':'00:00','mood.lamp':'off'}});
  assert.deepEqual(await parity('validate',{spec:off}),M.create('00:00','off'));
  const night=await parity('resolve',{spec:dark});
  assert.equal(night.preview,'scenes/frames/0000-on.webp');
  assert.equal(night.rig.reading.on,true);
  assert.deepEqual(cli('resolve',dark),night);
  const comparison=await parity('diff',{a:off,b:dark});
  assert.deepEqual(comparison.values,[{path:'mood.lamp',before:'off',after:'auto'}]);
  assert.deepEqual(comparison.lights.map(d=>d.path),['reading.on','reading.source']);
  assert.equal(new URL(comparison.url).hash,'#time=00:00&ref=00:00,off');
  const held=await parity('lock',{spec:dark,locks:['mood.lamp','mood.time']});
  assert.equal(new URL((await parity('link',{spec:held})).url).hash,'#time=00:00&lock=time,lamp');
  const blocked=await parity('patch',{spec:held,changes:{'mood.time':'12:00'}},'LOCKED');
  assert.equal(blocked.path,'/mood/time');
  const auto=M.lock(dark,'mood.lamp',true);
  const inherit=await parity('patch',{spec:auto,changes:{'mood.time':'12:00'}},'LOCKED');
  assert.equal(inherit.path,'/mood/lamp');
  for(const [doc,issue,expected] of [[held,blocked,'00:00'],[auto,inherit,'auto']])
    assert.equal(issue.path.slice(1).split('/').reduce((value,k)=>value[k],doc),expected);
  const variations=await parity('sweep',{spec:dark,axes:['mood.time','mood.lamp']});
  assert.equal(variations.length,54);
  assert.equal(new Set(variations.map(d=>M.resolve(d).frame)).size,36);
  assert.deepEqual(dawn,M.create());
});

test('a room cannot dispatch a placement or a cabinet render',async()=>{
  await parity('render',{spec:M.create()},'COMMAND');
  await parity('export',{spec:M.create()},'COMMAND');
  await parity('describe',{model,path:'scene.view'},'UNKNOWN_FIELD');
  await parity('new',{model,values:{'scene.host':'cuff'}},'UNKNOWN_FIELD');
  await parity('lock',{spec:M.create(),locks:['camera']},'INVALID_VALUE');
  await parity('sweep',{spec:M.create(),axes:{'mood.time':['06:15','06:15']}},'INVALID_VALUE');
  assert.throws(()=>api.execute('patch',{spec:M.create(),model,changes:{}}));
  assert.throws(()=>api.execute('diff',{a:M.create(),b:api.execute('new')}));
  assert.throws(()=>api.execute('validate',{spec:{...M.create(),scene:'unknown'}}));
  assert.throws(()=>api.execute('catalog',{model,concepts:{}}));
  assert.equal(api.execute('new').model,api.models[0]);
});
