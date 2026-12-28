'use strict';
// A caller should be able to find a bad argument in the submitted request.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport,getDefaultEnvironment}=require('@modelcontextprotocol/client/stdio');
const cache=process.env.NOCTURNE_CACHE=path.resolve(__dirname,'../.work/request-paths-'+process.pid);
process.env.NOCTURNE_PYTHON=path.join(cache,'no-python');
const api=require('../operations.cjs');
const cabinet=api.models[0],lamp='nocturne.lamp@1';
const key='unknown/~part',escaped='unknown~1~0part';
function refusal(method,params,code,location){
  let issue;
  assert.throws(()=>api.execute(method,params),error=>{
    assert.ok(error.issue);
    issue=api.issue(error);
    assert.equal(issue.code,code);
    assert.equal(issue.path,location,method+' '+location);
    assert.ok(issue.message);
    return true;
  });
  return issue;
}

for(const model of api.models){
  const e=api.engine(model),spec=e.create();
  const bad={...spec,values:{...spec.values,[key]:1}};
  test(model+' diff identifies the operand and escapes the member once',()=>{
    for(const side of ['a','b']){
      const check=(doc,code,tail)=>refusal('diff',{a:spec,b:spec,[side]:doc},code,'/'+side+tail);
      const issue=check(bad,'UNKNOWN_FIELD','/values/'+escaped);
      assert.deepEqual(issue.allowed,e.keys);
      check(null,'EXPECTED_OBJECT','');
      check({...spec,['values/'+key]:1},'UNKNOWN_FIELD','/values~1'+escaped);
      check({...spec,locks:[key]},'UNKNOWN_FIELD','/locks/0');
      check({...spec,model:'other'},'WRONG_MODEL','/model');
      check({...spec,values:null},'EXPECTED_OBJECT','/values');
      if(spec.instances){
        const copy=structuredClone(spec);
        copy.instances[1].bindings[key]='bad';
        check(copy,'UNKNOWN_FIELD','/instances/1/bindings/'+escaped);
      }
    }
    assert.deepEqual(api.execute('diff',{a:spec,b:spec}),e.diff(spec,spec));
  });
  test(model+' sweep locates axes separately from locks and design errors',()=>{
    const check=(axes,code,tail)=>refusal('sweep',{spec,axes},code,'/axes'+tail);
    check({},'EMPTY_SWEEP','');
    check([],'EMPTY_SWEEP','');
    check(null,'EXPECTED_OBJECT','');
    check([key],'UNKNOWN_FIELD','/0');
    check({[key]:[1]},'UNKNOWN_FIELD','/'+escaped);
    check(['scene.view','scene.view'],'DUPLICATE_FIELD','/1');
    check({'scene.view':[spec.values['scene.view'],'bad']},'INVALID_VALUE','/scene.view/1');
    const axes=['scene.view'];
    refusal('sweep',{spec:e.locks(spec,axes),axes},'LOCKED','/values/scene.view');
    refusal('sweep',{spec:{...spec,values:null},axes},'EXPECTED_OBJECT','/values');
    refusal('sweep',{spec:{...spec,vary:1},axes},'UNKNOWN_FIELD','/vary');
    assert.deepEqual(api.execute('sweep',{spec,axes}),e.sweep(spec,axes));
    assert.throws(()=>e.sweep(spec,{}),err=>err.issue.path==='/vary');
  });
}

test('library search, item and design errors reference the submitted keys',()=>{
  const check=(library,code,tail)=>refusal('catalog',{library},code,'/library'+tail);
  check({model:'other'},'INVALID_VALUE','/model');
  check({[key]:true},'UNKNOWN_FIELD','/'+escaped);
  check({id:lamp,[key]:true},'UNKNOWN_FIELD','/'+escaped);
  check({id:lamp,design:{[key]:true}},'UNKNOWN_FIELD','/design/'+escaped);
  check({id:lamp,design:{id:'other'}},'UNKNOWN_FIELD','/design/id');
  check({id:lamp,design:{values:{}}},'UNKNOWN_FIELD','/design/values');
  check({id:'missing',design:{}},'UNKNOWN_ID','/id');
  check({id:lamp,design:{preset:'missing'}},'UNKNOWN_ID','/design/preset');
  check({id:lamp,design:{changes:[]}},'EXPECTED_OBJECT','/design/changes');
  for(const id of [cabinet,'nocturne.gauge@1',lamp]){
    check({id,design:{changes:{[key]:1}}},'UNKNOWN_FIELD','/design/changes/'+escaped);
  }
  refusal('describe',{model:'unknown'},'WRONG_MODEL','/model');
  refusal('catalog',{[key]:true},'UNKNOWN_FIELD','/'+escaped);
});

test('CLI, HTTP and MCP preserve the dispatcher’s error path, code, message and choices',async t=>{
  const server=await require('../server.cjs').listen({port:0});
  server.maxRequestsPerSocket=1;
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  const client=new Client({name:'nocturne-path-tests',version:'1.0.0'});
  t.after(()=>client.close());
  await client.connect(new StdioClientTransport({command:process.execPath,args:[require.resolve('../mcp.mjs')],
    env:{...getDefaultEnvironment(),NOCTURNE_CACHE:cache,NOCTURNE_PYTHON:process.env.NOCTURNE_PYTHON}}));
  const cases=[
    ['diff',{a:api.engine(cabinet).create(),b:null},'EXPECTED_OBJECT','/b'],
    ['catalog',{library:{[key]:true}},'UNKNOWN_FIELD','/library/'+escaped],
    ['catalog',{library:{model:'other'}},'INVALID_VALUE','/library/model'],
    ['catalog',{library:{id:lamp,design:{changes:{[key]:2}}}},'UNKNOWN_FIELD','/library/design/changes/'+escaped]
  ];
  for(const model of api.models){
    const spec=api.engine(model).create(),bad={...spec,values:{...spec.values,[key]:1}};
    cases.push(['diff',{a:bad,b:spec},'UNKNOWN_FIELD','/a/values/'+escaped],
      ['diff',{a:spec,b:bad},'UNKNOWN_FIELD','/b/values/'+escaped],
      ['sweep',{spec,axes:{'scene.view':['bad']}},'INVALID_VALUE','/axes/scene.view/0']);
  }
  for(const [method,params,code,location] of cases){
    const expected={error:refusal(method,params,code,location)};
    const cli=spawnSync(process.execPath,[require.resolve('../cli.cjs'),method,'-'],{
      input:JSON.stringify(params),windowsHide:true,encoding:'utf8',timeout:30000
    });
    assert.equal(cli.status,2,cli.error?.message||cli.stderr);
    assert.deepEqual(JSON.parse(cli.stderr),expected);
    const response=await fetch('http://127.0.0.1:'+server.address().port+'/api/studio',{
      method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({method,params})
    });
    assert.equal(response.status,400);
    assert.deepEqual(await response.json(),expected);
    const reply=await client.callTool({name:method,arguments:params});
    assert.equal(reply.isError,true);
    assert.deepEqual(reply.structuredContent,expected);
    assert.deepEqual(JSON.parse(reply.content[0].text),expected);
  }
});
