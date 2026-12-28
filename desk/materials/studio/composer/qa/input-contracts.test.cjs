'use strict';
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport,getDefaultEnvironment}=require('@modelcontextprotocol/client/stdio');
const {AjvJsonSchemaValidator}=require('@modelcontextprotocol/server/validators/ajv');

const parent=path.resolve(__dirname,'../.work');
fs.mkdirSync(parent,{recursive:true});
const scratch=fs.mkdtempSync(path.join(parent,'inputs-'));
const cache=process.env.NOCTURNE_CACHE=path.join(scratch,'cache');
process.env.NOCTURNE_PYTHON=path.join(scratch,'no-python');
const api=require('../operations.cjs');
const C=require('../design.js');
const I=require('../../library/scenes/engine.js');
const spec=C.create(),model=spec.model;
const mcp=require.resolve('../mcp.mjs');
after(()=>{
  api.shutdown();
  assert.equal(path.dirname(fs.realpathSync(scratch)),fs.realpathSync(parent));
  assert.ok(path.basename(scratch).startsWith('inputs-'));
  fs.rmSync(scratch,{recursive:true,force:true,maxRetries:3});
});
function cli(args,input,status=0) {
  const run=spawnSync(process.execPath,[require.resolve('../cli.cjs'),...args],{
    cwd:scratch,windowsHide:true,timeout:30000,input,encoding:'utf8'
  });
  assert.equal(run.status,status,run.error?.message||run.stderr);
  assert.equal(status?run.stdout:run.stderr,'');
  return status?JSON.parse(run.stderr).error:JSON.parse(run.stdout);
}
function refusal(method,params) {
  let issue;
  assert.throws(()=>api.execute(method,params),error=>{
    issue=api.issue(error);
    return !!error.issue;
  });
  return issue;
}
async function endpoint(t) {
  const server=await require('../server.cjs').listen({port:0});
  server.maxRequestsPerSocket=1;
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  return async body=>{
    const response=await fetch('http://127.0.0.1:'+server.address().port+'/api/studio',{
      method:'POST',headers:{'Content-Type':'application/json'},body
    });
    assert.equal(response.status,400);
    return (await response.json()).error;
  };
}

test('published schemas accept every numeric stop and reject adjacent off-grid inputs',()=>{
  const validators=new AjvJsonSchemaValidator();
  for(const [engine,file] of [[C,'../schema.json'],[I,'../../library/scenes/schema.json']]) {
    const doc=engine.create(),schema=require(file);
    assert.deepEqual(schema,api.execute('schema',{model:doc.model}));
    const validate=validators.getValidator(schema);
    assert.equal(validate(doc).valid,true,doc.model);
    for(const [key,a] of Object.entries(engine.catalog.axes)) {
      if(!a.step)continue;
      const field=validators.getValidator(schema.properties.values.properties[key]);
      assert.equal(field(null).valid,!!a.inherits,key);
      assert.equal(field(String(a.default)).valid,false,key);
      const count=Math.round((a.max-a.min)/a.step);
      for(let i=0;i<=count;i++) {
        const value=Number((a.min+i*a.step).toFixed(3));
        assert.equal(validate(engine.patch(doc,{[key]:value})).valid,true,key+' = '+value);
        assert.equal(field(value+a.step/2).valid,false,key+' after '+value);
      }
    }
    const key=engine===C?'backing.roughness':'materials.leatherRoughness';
    const accepts=value=>validate({...doc,values:{...doc.values,[key]:value}}).valid;
    assert.equal(accepts(.58),true);
    assert.equal(accepts(.581),false);
  }
});

test('the CLI diagnoses damaged bare designs and preserves parameter envelopes',()=>{
  const {values,...missing}=spec;
  const documents=[missing,{...missing,valeus:values}];
  if(api.room) {
    const {mood,...room}=api.execute('new',{model:api.room.model});
    documents.push(room);
  }
  if(api.placementModel) {
    const {transform,...placement}=api.execute('new',{model:api.placementModel,example:'cuff'});
    documents.push(placement);
  }
  for(const doc of documents) {
    fs.writeFileSync(path.join(scratch,'design.json'),JSON.stringify(doc));
    const expected=refusal('validate',{spec:doc});
    assert.deepEqual(cli(['validate','design.json'],undefined,2),expected);
    assert.deepEqual(cli(['resolve','-'],JSON.stringify(doc),2),refusal('resolve',{spec:doc}));
  }
  const changes={'scene.yawDeg':6};
  assert.deepEqual(cli(['patch',JSON.stringify({model,changes})]),C.patch(spec,changes));
  assert.deepEqual(cli(['validate','-'],JSON.stringify({spec})),spec);
  assert.deepEqual(cli(['recipe',JSON.stringify({model,id:'honey-board'})]),api.execute('recipe',{model,id:'honey-board'}));
});

test('file names take precedence over inline JSON and invalid bytes never change a label',()=>{
  const doc=C.create({'dial.label':'Étoile'});
  const text=JSON.stringify(doc);
  for(const file of ['[v2] design.json','{copy}.json']) {
    fs.writeFileSync(path.join(scratch,file),'\uFEFF'+text);
    assert.deepEqual(cli(['validate',file]),doc);
  }
  const bytes=Buffer.from(text,'latin1');
  fs.writeFileSync(path.join(scratch,'bad.json'),bytes);
  for(const file of ['bad.json','-']) {
    assert.deepEqual(cli(['validate',file],file==='-'?bytes:undefined,2),
      {code:'ENCODING',path:'',message:'Expected UTF-8 JSON text.'});
  }
  assert.equal(cli(['validate','{oops'],undefined,2).code,'INVALID_JSON');
});

test('output folders are checked before jobs and exclusive file creation stays intact',()=>{
  fs.mkdirSync(path.join(scratch,'dir.zip'));
  fs.writeFileSync(path.join(scratch,'existing.webp'),'untouched');
  // Invalid options also prevent any renderer starting if preflight regresses.
  const input=JSON.stringify({spec,options:{width:42}});
  for(const [name,file] of [['render','missing/out.webp'],['export','dir.zip'],['render','existing.webp/out.webp']]) {
    const issue=cli([name,'-','--job-id','--out',file],input,2);
    assert.equal(issue.code,'OUTPUT_PATH');
    assert.equal(issue.path,'/out');
  }
  assert.equal(cli(['render','-','--out','existing.webp'],input,1).code,'EEXIST');
  assert.equal(fs.readFileSync(path.join(scratch,'existing.webp'),'utf8'),'untouched');
  assert.equal(fs.existsSync(cache),false);
});

test('duplicate keys retain object names, array indices and JSON Pointer escapes',async t=>{
  const send=await endpoint(t);
  const raw='{"x~/":[null,"[,]",[{"a/b~":1,"\\u0061/b~":2}]]}';
  const path='/x~0~1/2/0/a~1b~0';
  for(const reader of [I,C])assert.throws(()=>reader.parse(raw),
    e=>e.issue?.code==='DUPLICATE_FIELD'&&e.issue.path===path);
  assert.equal(cli(['validate','-'],raw,2).path,path);
  const issue=await send('{"method":"validate","params":{"spec":'+raw+'}}');
  assert.equal(issue.code,'DUPLICATE_FIELD');
  assert.equal(issue.path,'/params/spec'+path);
  assert.deepEqual(C.parse('[{"k":1},{"k":2}]'),[{k:1},{k:2}]);
});

test('typed MCP refusals match Node, CLI and HTTP, with no job or cancellation side effects',async t=>{
  const send=await endpoint(t);
  const client=new Client({name:'nocturne-input-tests',version:'1'});
  t.after(()=>client.close());
  await client.connect(new StdioClientTransport({command:process.execPath,args:[mcp],
    env:{...getDefaultEnvironment(),NOCTURNE_CACHE:cache,NOCTURNE_PYTHON:process.env.NOCTURNE_PYTHON}}));
  const {tools}=await client.listTools();
  assert.deepEqual(tools.map(x=>x.name).sort(),Object.keys(api.methods).sort());
  const patch=tools.find(tool=>tool.name==='patch').inputSchema;
  assert.equal(patch.additionalProperties,false);
  assert.ok(patch.required.includes('changes'));
  assert.ok(patch.properties.changes.properties['handles.left.alloy']);
  const advertised=new AjvJsonSchemaValidator().getValidator(tools.find(tool=>tool.name==='new').inputSchema);
  for(const model of api.models) {
    const {values}=api.execute('new',{model});
    assert.equal(advertised({model,values}).valid,true,model);
  }
  assert.match(patch.properties.changes.properties['backing.roughness'].description,/Step 0\.01/);
  const prepared=require('../jobs.cjs').prepare('render',spec);
  assert.deepEqual(prepared.spec,spec);
  assert.equal(prepared.id,undefined);
  assert.equal(fs.existsSync(cache),false);
  const cases=[
    ['new',{values:{'scene.colour':'red'}}],
    ['patch',{model,changes:{'scene.yawDeg':40}}],
    ['new',{values:{'backing.roughness':.581}}],
    ['patch',{spec,changes:{'handles.left.wear':2}}],
    ['patch',{spec,changes:{'handles.left.alloy':'silver'}}],
    ['patch',{spec,changes:{'handles.left.wear':'0.5'}}],
    ['describe',{asset:12}],
    ['new',{model:12}],
    ['validate',{spec:{model,locks:[]}}],
    ['render',{spec,options:{views:['cabinet']}}],
    ['render',{spec,options:{quality:false}}],
    ['render',{spec,extra:'unknown'}],
    ['export',{spec,options:{width:'900'}}],
    ['export',{}],
    ['cancel',{id:12}]
  ];
  if(api.room)cases.push(['patch',{model:api.room.model,changes:{'mood.time':'08:00'}}]);
  if(api.placementModel)cases.push(['patch',{spec:api.execute('new',{model:api.placementModel,example:'cuff'}),
    changes:{lateralMm:1.5}}]);
  for(const [name,params] of cases) {
    const expected=refusal(name,params);
    assert.deepEqual(cli([name,'-'],JSON.stringify(params),2),expected);
    assert.deepEqual(await send(JSON.stringify({method:name,params})),expected);
    const reply=await client.callTool({name,arguments:params});
    assert.equal(reply.isError,true);
    assert.deepEqual(reply.structuredContent,{error:expected},name+' '+expected.path);
    assert.deepEqual(JSON.parse(reply.content[0].text),reply.structuredContent);
  }
  await assert.rejects(client.callTool({name:'missing-tool',arguments:{}}),/not found/i);
  assert.deepEqual((await client.callTool({name:'new',arguments:{}})).structuredContent,spec);
  assert.equal(fs.existsSync(cache),false);
});

test('an oversized stdio request reports the SDK transport closure only on stderr',()=>{
  const run=spawnSync(process.execPath,[mcp],{windowsHide:true,timeout:30000,encoding:'utf8',
    input:' '.repeat(10*1024*1024+1)+'\n'});
  assert.ifError(run.error);
  assert.equal(run.stdout,'');
  assert.match(run.stderr,/exceeded maximum size/i);
});
