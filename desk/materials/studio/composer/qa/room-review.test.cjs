'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const os=require('node:os');
const {spawnSync}=require('node:child_process');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport}=require('@modelcontextprotocol/client/stdio');
const M=require('../../scenes/model.js');
const {model}=M;
const scenes=path.resolve(__dirname,'../../scenes');

function claims(geometrySHA256){
  return {edition:{sourceSHA256:'e'.repeat(64),geometrySHA256},
    studies:['star-glass','reading-lamp','atlas'].map(id=>({
      id,status:'Accepted',score:5,path:id,assessment:'New construction.',takeaway:'Review only.',
      ...(id==='star-glass'?{experiment:{title:'Review only',path:'examples/fixture'}}:{}),
      findings:id==='atlas'?{'atlas-cords':{score:5,assessment:'Fitted cords.',
        revisedIdentity:{name:'Review only',role:'New function'}}}:{}
    }))};
}

// The model, reader, picker and ownership checks are real. Isolate the
// inspection registration fixture from its own detailed camera tests.
function fixture(t,state){
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'room-review-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const file=name=>path.join(dir,name);
  const write=(name,value)=>fs.writeFileSync(file(name),typeof value==='string'?value:JSON.stringify(value));
  for(const name of ['inventory','edition/frames','edition/inspection/frames'])fs.mkdirSync(file(name),{recursive:true});
  for(const name of ['model.js','inventory/register.js','inventory/objects.json','inventory/query.cjs',
    'inventory/edition.cjs','inventory/map.js','inventory/assignments.json','inventory/revised.js'])
    if(name!=='inventory/revised.js'||state!=='missing picker')fs.copyFileSync(path.join(scenes,name),file(name));
  const review=claims(state==='wrong picker'?'a'.repeat(64):require('../../scenes/inventory/revised.js').geometrySHA256);
  write('inventory/reviews.json',state==='bad review'?'invalid JSON':review);
  let samples=fs.readFileSync(path.join(scenes,'frames/samples.js'),'utf8').replace(/\r\n/g,'\n');
  if(state==='missing reading')samples=samples.replace('"0615-off"','"other"');
  const frames=Object.fromEntries(Object.keys(require('../../scenes/frames/samples.js').values).map(k=>[k,{}]));
  const index={scene:M.room.id,edition:'studies',frames,sourceSHA256:review.edition.sourceSHA256,
    fixed:{geometrySHA256:review.edition.geometrySHA256},
    samplesSHA256:require('node:crypto').createHash('sha256').update(samples).digest('hex')};
  if(state==='wrong source')index.sourceSHA256='f'.repeat(64);
  if(state!=='missing index')write('edition/frames/index.json',state==='bad index'?'{':index);
  write('edition/frames/samples.js',samples);
  write('edition/inspection/schema.cjs',`exports.verify=(v,r)=>{
    if(v.sourceSHA256!==r.sourceSHA256)throw Error('Different inspection');
    return v;
  }`);
  if(state!=='missing inspection')write('edition/inspection/frames/index.json',
    {sourceSHA256:state==='wrong inspection'?'x':index.sourceSHA256});
  return require(file('inventory/query.cjs'));
}

test('only an intact review adds scores, identities and revised parts to the original register',t=>{
  const id='atlas-cords',valid=fixture(t,'ready');
  const accepted=valid.query({id});
  assert.equal(accepted.status,'Accepted');
  assert.equal(accepted.verified,5);
  assert.equal(accepted.revisedIdentity.name,'Review only');
  assert(accepted.revisedParts.length&&valid.index().revised);
  for(const state of ['bad review','missing index','bad index','wrong source','missing picker','wrong picker',
    'missing inspection','wrong inspection','missing reading']){
    const api=fixture(t,state),info=api.index(),original=api.query({id});
    assert.equal(api.edition,null,state);
    assert.equal(info.revised,undefined);
    assert.equal(info.count.accepted,0);
    assert.match(info.filters,/review is unavailable/);
    assert.equal(original.status,'Original');
    assert.equal(original.verified,original.detail);
    assert.equal(original.reason,original.evidence);
    assert.deepEqual(original.parts,accepted.parts);
    assert.equal(api.query({q:'Review only'}).total,0);
    assert(!('experiment' in api.query({id:'star-glass'})),state);
    for(const key of ['studyPath','revisedIdentity','takeaway','reviewVisual','comparisons','zoom','revisedParts'])
      assert(!(key in original)&&!(key in api.query({id:'atlas'})),state+' '+key);
  }
});

test('a stale review leaves unrelated commands, Mood and Atelier available across transports',async t=>{
  // Install the same mismatched claim in each isolated process without touching published files.
  function replace(load,review){
    const file=load.resolve('../../scenes/inventory/reviews.json');
    load(file);
    load.cache[file].exports=review;
  }
  const review=claims('a'.repeat(64));
  replace(require,review);
  const preload=`import {createRequire} from 'node:module';
    (${replace})(createRequire(${JSON.stringify(__filename)}),${JSON.stringify(review)});`;
  const args=['--import','data:text/javascript,'+encodeURIComponent(preload)];
  const api=require('../operations.cjs');
  const server=await require('../server.cjs').listen({port:0});
  const client=new Client({name:'room-review-tests',version:'1.0.0'});
  t.after(async()=>{
    await client.close();
    api.shutdown();
    await new Promise(resolve=>server.close(resolve));
  });
  await client.connect(new StdioClientTransport({command:process.execPath,args:[...args,require.resolve('../mcp.mjs')]}));
  const {tools}=await client.listTools();
  const schema=tools.find(tool=>tool.name==='catalog').inputSchema.properties.objects.properties;
  assert(!('revisedPart' in schema));
  const info=api.execute('catalog',{model}).objects;
  assert.deepEqual(Object.keys(schema).sort(),info.fields.slice().sort());
  assert.equal(info.count.accepted,0);
  assert.equal(api.execute('resolve',{spec:M.create()}).revised,undefined);
  const cabinet=api.execute('patch',{model:'nocturne.cabinet@1',changes:{'handles.left.angleDeg':35}});
  assert.equal(cabinet.model,'nocturne.cabinet@1');
  const requests=[{id:'atlas'},{revisedPart:'unpublished'},{reviewed:true},{maxDetail:3},{underTarget:true},
    {id:'atlas',guide:'recipe'}];
  if(require('../../scenes/inventory/staged/room.js')){
    assert(info.atelier);
    requests.push({edition:'atelier',id:'atlas'});
  }
  for(const objects of requests){
    const params={model,objects};
    const field=Object.keys(objects).find(k=>k!=='id'&&k!=='edition');
    let result,error;
    if(field)assert.throws(()=>api.execute('catalog',params),e=>{
      error=api.issue(e);
      return error.code==='REVIEW_UNAVAILABLE'&&error.path==='/objects/'+field;
    });
    else result=api.execute('catalog',params);
    const expected=error?{error}:result;
    const cli=spawnSync(process.execPath,[...args,require.resolve('../cli.cjs'),'catalog','-'],
      {input:JSON.stringify(params),windowsHide:true,encoding:'utf8',timeout:30000});
    assert.equal(cli.status,error?2:0,cli.error?.message||cli.stderr);
    assert.deepEqual(JSON.parse(error?cli.stderr:cli.stdout),expected);
    const response=await fetch('http://127.0.0.1:'+server.address().port+'/api/studio',{
      method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({method:'catalog',params})});
    assert.equal(response.status,error?400:200);
    assert.deepEqual(await response.json(),error?expected:{result});
    const reply=await client.callTool({name:'catalog',arguments:params});
    assert.equal(!!reply.isError,!!error);
    assert.deepEqual(reply.structuredContent,expected);
  }
});
