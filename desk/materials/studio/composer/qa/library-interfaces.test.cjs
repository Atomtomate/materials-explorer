'use strict';
// A single catalog request should work unchanged over every agent transport.
const {test,before,after}=require('node:test');
const assert=require('node:assert/strict');
const {spawnSync}=require('node:child_process');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport}=require('@modelcontextprotocol/client/stdio');
const api=require('../operations.cjs');
const {execute}=api;
const L=require('../../library/collection.js');
const lamp='nocturne.lamp@1',gauge='nocturne.gauge@1';
let server,client;
before(async()=>{
  server=await require('../server.cjs').listen({port:0});
  client=new Client({name:'nocturne-library-tests',version:'1.0.0'});
  await client.connect(new StdioClientTransport({command:process.execPath,args:[require.resolve('../mcp.mjs')]}));
});
after(async()=>{
  await client?.close();
  if(server)await new Promise(resolve=>server.close(resolve));
  api.shutdown();
});
function cli(params,failed=false) {
  const cmd=params?['catalog','-']:['help'];
  const run=spawnSync(process.execPath,[require.resolve('../cli.cjs'),...cmd],{
    windowsHide:true,encoding:'utf8',timeout:30000,input:JSON.stringify(params)
  });
  assert.equal(run.status,failed?2:0,run.error?.message||run.stderr);
  assert.equal(failed?run.stdout:run.stderr,'');
  return failed?JSON.parse(run.stderr).error:JSON.parse(run.stdout);
}
async function parity(library,code,path) {
  const params={library},failed=!!code;
  let expected;
  if(failed)assert.throws(()=>execute('catalog',params),error=>{
    expected=api.issue(error);
    return expected.code===code&&expected.path===path;
  });
  else expected=execute('catalog',params);
  assert.deepEqual(cli(params,failed),expected);
  const response=await fetch('http://127.0.0.1:'+server.address().port+'/api/studio',{
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({method:'catalog',params})
  });
  assert.equal(response.status,failed?400:200);
  assert.deepEqual(await response.json(),failed?{error:expected}:{result:expected});
  const mcp=await client.callTool({name:'catalog',arguments:params});
  assert.equal(!!mcp.isError,failed,JSON.stringify(mcp.content).slice(0,200));
  assert.deepEqual(JSON.parse(mcp.content[0].text),mcp.structuredContent);
  assert.deepEqual(mcp.structuredContent,failed?{error:expected}:expected);
  return expected;
}

test('library search and inspection stay inside the 17-command interface',async()=>{
  const {tools}=await client.listTools(),help=cli();
  assert.equal(tools.length,17);
  assert.deepEqual(tools.map(t=>t.name).sort(),Object.keys(help.methods).sort());
  assert.equal(help.methods.catalog.params.library,false);
  const fields=tools.find(t=>t.name==='catalog').inputSchema.properties.library.properties;
  for(const key of ['q','kind','host','model','tag','uses','usedBy','id','design'])assert.ok(fields[key],key);
  assert.equal(execute('catalog').model,'nocturne.cabinet@1');
  const all=await parity({});
  assert.equal(all.count,L.items.length);
  assert.deepEqual(all.kinds,L.kinds);
  assert.deepEqual(all.hosts,L.hostNames);
  assert.deepEqual(all.models,api.models);
  const hits=await parity({q:'lamp'});
  assert.ok(hits.items.some(i=>i.id===lamp&&i.editable));
  assert.deepEqual(hits.items.map(i=>i.id),L.search({q:'lamp'}).map(i=>i.id));
  const item=await parity({id:lamp});
  assert.deepEqual(item,L.get(lamp));
  assert.ok(item.controls.some(c=>c.path==='lamp.power'));
  assert.ok(item.presets.includes('preset.ruby'));
  assert.deepEqual(await parity({id:'material.copper'}),L.get('material.copper'));
  for(const filter of [{uses:lamp},{usedBy:item.usedBy[0]},{kind:item.kind,host:'station',model:item.models[0]}]) {
    const {items}=execute('catalog',{library:filter});
    assert.ok(items.length);
    assert.deepEqual(items.map(i=>i.id),L.search(filter).map(i=>i.id));
  }
});

test('search editability respects the selected host or model while preserving all destinations',async()=>{
  const wood='material.wood';
  for(const [filters,editable] of [
    [{},true],[{host:'station'},false],[{host:'cabinet'},false],[{host:'cabinet-editor'},true],
    [{model:'nocturne.scene@1'},false],[{model:'nocturne.station@1'},false],[{model:'nocturne.cabinet@1'},true]
  ]) {
    const {items}=await parity({kind:'material',q:wood,...filters});
    const row=items.find(i=>i.id===wood);
    assert.deepEqual(row.hosts,L.get(wood).hosts);
    assert.deepEqual(row.selectableHosts,['cabinet-editor']);
    assert.equal(row.editable,editable);
  }
  await parity({id:wood,design:{host:'station'}},'INVALID_VALUE','/host');
  const result=await parity({id:wood,design:{host:'cabinet-editor'}});
  assert.equal(result.spec.values['frame.wood'],'table');
});

test('all inspected items are JSON-safe and every selectable host can replay the reported patch',()=>{
  for(const {id,selectableHosts} of L.items) {
    const item=execute('catalog',{library:{id}});
    assert.deepEqual(JSON.parse(JSON.stringify(item)),item,id);
    for(const host of selectableHosts) {
      const {spec,changes,url}=execute('catalog',{library:{id,design:{host}}});
      assert.deepEqual(execute('patch',{spec:L.base(host),changes}),spec,id+' '+host);
      assert.deepEqual(api.engine(spec.model).fromHash(new URL(url).hash),spec,id+' '+host);
    }
  }
});

test('a fresh design replays from host defaults and reopens with its exact authored and effective changes',async()=>{
  const examples=[
    {id:lamp,design:{preset:'preset.ruby',changes:{'lamp.power':0.4}}},
    {id:gauge,design:{host:'control',changes:{'gauge.label':'3A'}}},
    {id:'nocturne.cabinet@1',design:{changes:{'scene.yawDeg':10}}},
    {id:'material.copper',design:{host:'station'}},
    {id:'environment.platform',design:{host:'cuff'}}
  ];
  for(const query of examples) {
    const {id,host,spec,changes,diff,url}=await parity(query);
    assert.equal(id,query.id);
    assert.deepEqual(spec,L.design(query.id,query.design));
    assert.deepEqual(execute('validate',{spec}),spec);
    assert.deepEqual(execute('diff',{a:L.base(host),b:spec}),diff);
    assert.deepEqual(execute('patch',{spec:L.base(host),changes}),spec);
    assert.deepEqual(execute('link',{spec}),{url});
    assert.deepEqual(api.engine(spec.model).fromHash(new URL(url).hash),spec);
    if(id===lamp) {
      assert.equal(changes['lamp.lens'],'ruby');
      assert.equal(changes['lamp.power'],0.4);
      assert.equal(changes['lamp.alloy'],'nickel');
    }
    if(id==='material.copper') {
      assert.equal(changes['materials.alloy'],'copper');
      for(const path of ['lamp.alloy','gauge.alloy'])assert.ok(diff.effective.some(d=>d.path===path&&d.after==='copper'));
    }
  }
  const {spec}=await parity({id:lamp,design:{}});
  const locked=execute('lock',{spec,locks:['lamp.alloy']});
  assert.throws(()=>execute('patch',{spec:locked,changes:{'materials.alloy':'copper','lamp.power':0}}),
    e=>e.issue.code==='LOCKED'&&e.issue.path==='/values/lamp.alloy');
  assert.deepEqual(locked.values,spec.values);
});

test('unknown, incompatible, invalid and fixed choices fail without any partial result',async()=>{
  const fixed=L.items.find(i=>i.kind==='material'&&!i.editable);
  assert.ok(fixed);
  await parity({id:fixed.id,design:{}},'NOT_EDITABLE','/id');
  await parity({id:'missing'},'UNKNOWN_ID','/id');
  await parity({host:'nowhere'},'INVALID_VALUE','/host');
  await parity({id:lamp,design:{changes:{'lamp.power':2}}},'INVALID_VALUE','/values/lamp.power');
  await parity({id:gauge,design:{host:'control',preset:'preset.ruby'}},'INCOMPATIBLE_PRESET','/preset');
  await parity({design:{}},'MISSING_FIELD','/library/id');
  await parity({id:lamp,q:'test'},'UNKNOWN_FIELD','/library/q');
  await parity({id:lamp,design:{changes:{'lamp.flash':2}}},'UNKNOWN_FIELD','/values/lamp.flash');
  for(const library of [{editable:true},{id:lamp,extra:''},{id:lamp,design:{locks:[]}}]) {
    assert.throws(()=>execute('catalog',{library}),e=>e.issue.code==='UNKNOWN_FIELD');
  }
  for(const [params,code] of [[{library:null},'EXPECTED_OBJECT'],[{library:{id:lamp,design:[]}},'EXPECTED_OBJECT'],
    [{model:api.models[0],library:{}},'ARGUMENTS']]) {
    assert.throws(()=>execute('catalog',params),e=>e.issue.code===code);
  }
});
