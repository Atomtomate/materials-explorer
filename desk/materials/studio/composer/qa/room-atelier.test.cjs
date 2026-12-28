'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport}=require('@modelcontextprotocol/client/stdio');
const {create}=require('../../scenes/inventory/staged/query.cjs');
const {index,query}=require('../../scenes/inventory/query.cjs');
const {model,room}=require('../../scenes/model.js');

const identity={scene:room.id,inputs:'a'.repeat(64),stageSHA256:'b'.repeat(64),geometrySHA256:'c'.repeat(64),pieces:2};
const row=(id,status,parts=[],sharedWith=[],scores={})=>({
  id,status,name:id,group:'Plate shop',parts,sharedWith,objects:parts.length,
  role:'Printed relief',evidence:'Visible on paper',source:'print.py#build',
  importance:3,detail:3,target:3,...scores
});
const rows=[
  row('atlas','Study',['Leaf.001'],[],{importance:5,target:5,verified:5,study:'atlas',reviewVisual:'Accepted'}),
  row('atlas-edges','Study',['Fibre'],['Leaf.001']),
  row('plate','Shared',[],['Leaf.001']),
  row('stand','Absent',[],[],{importance:null,detail:null,target:null})
];
const items=rows.flatMap(r=>r.parts.map(name=>({name,owner:r.id})));
const data={version:'nocturne.atelier-inventory@1',identity,geometrySHA256:identity.geometrySHA256,rows,items};
const stage=create(data);
const fail=(code,path,message)=>{throw Object.assign(Error(message),{code,path})};
const lookup=p=>query({edition:'atelier',...p},fail,stage);
const ids=p=>lookup(p).items.map(r=>r.id);

test('Atelier has independent discovery, geometry, provisional detail and stable pages',()=>{
  const base=index(null),info=index(stage);
  assert.deepEqual(info.count,base.count);
  assert.deepEqual(info.groups,base.groups);
  assert.deepEqual(query({},fail,stage),query({},fail,null));
  assert.equal(base.atelier,undefined);
  assert.deepEqual(info.atelier.count,{rows:4,parts:2,groups:1,effects:0,absent:1,shared:1});
  assert.equal(info.atelier.geometrySHA256,identity.geometrySHA256);
  assert.equal(info.atelier.stageSHA256,identity.stageSHA256);
  assert.equal(info.atelier.provisional,true);
  assert.deepEqual(info.atelier.statuses,['Study','Shared','Absent']);
  const page=lookup({limit:2});
  assert.equal(page.edition,'atelier');
  assert.equal(page.provisional,true);
  assert.equal(page.nextOffset,2);
  assert(!page.items.some(r=>'parts' in r||'verified' in r));
  assert.deepEqual(ids({offset:page.nextOffset}),['plate','stand']);
  assert.deepEqual(ids({ids:['plate','atlas'],group:'Plate shop',q:'PRINTED'}),['atlas','plate']);
  assert.deepEqual(ids({minImportance:4,underTarget:true}),['atlas']);
  assert.deepEqual(ids({underTarget:false}),['atlas-edges','plate']);
  assert.deepEqual(ids({maxDetail:5}),['atlas','atlas-edges','plate']);
  assert.deepEqual(ids({status:'Absent'}),['stand']);
  assert.equal(lookup({id:'stand'}).detail,null);
});

test('native names select their owners. Shared carriers and original reviews stay separate',()=>{
  assert.deepEqual(ids({part:'Leaf.001'}),['atlas']);
  assert.deepEqual(ids({part:'leaf.001'}),[]);
  assert.deepEqual(ids({q:'leaf'}),['atlas']);
  const atlas=lookup({id:'atlas'});
  assert.equal(new URL(atlas.url).hash,'#item=atlas&edition=atelier');
  assert.equal(atlas.geometrySHA256,identity.geometrySHA256);
  for(const key of ['verified','reviewVisual','study','revisedParts','methods','zoom'])assert(!(key in atlas));
  assert.deepEqual(lookup({id:'plate'}).parts,[]);
  const edge=lookup({id:'atlas-edges'});
  assert.deepEqual(edge.parts,['Fibre']);
  assert.deepEqual(edge.sharedWith,['Leaf.001']);
  edge.sharedWith.length=0;
  atlas.parts.length=0;
  assert.deepEqual(lookup({id:'atlas-edges'}).sharedWith,['Leaf.001']);
  assert.deepEqual(lookup({id:'atlas'}).parts,['Leaf.001']);
});

test('Atelier rejects stale prints, invalid ownership, mixed selectors and guide lookups',()=>{
  assert.equal(create(null),null);
  const frames={...identity,fixed:{geometrySHA256:identity.geometrySHA256,pieces:identity.pieces}};
  assert(create(data,frames));
  assert.throws(()=>create(data,{...frames,inputs:'d'.repeat(64)}),/prints and table/);
  assert.throws(()=>create({...data,items:[{name:'Leaf.001',owner:'plate'},items[1]]}),/owner/);
  assert.throws(()=>query({edition:'atelier'},fail,null),{path:'/objects/edition',code:'UNKNOWN_FIELD'});
  for(const k of ['reviewed','revisedPart','guide','section','bad~/key'])
    assert.throws(()=>lookup({id:'atlas',[k]:'recipe'}),{code:'UNKNOWN_FIELD',path:'/objects/'+k.replace('~/','~0~1')});
  for(const [k,v] of [['group','missing'],['edition','../../'],['status','Accepted'],['limit',51],['offset',-1],['part',' ']])
    assert.throws(()=>lookup({[k]:v}),{path:'/objects/'+k,code:'INVALID_VALUE'});
  assert.throws(()=>lookup({ids:['plate','missing']}),{path:'/objects/ids/1',code:'UNKNOWN_ID'});
  assert.throws(()=>lookup({id:'atlas',limit:1}),{path:'/objects/id',code:'ARGUMENTS'});
});

test('a repacked Atelier isolates its stale table from cabinet edits and original lookups',t=>{
  if(!require('node:fs').existsSync(require('node:path').resolve(__dirname,'../../scenes/atelier/index.json')))
    return t.skip('No optional Atelier prints in this copy.');
  // Change only the manifest and staged table in a fresh process, before Studio starts.
  const script=`
    const assert=require('node:assert/strict');
    const stage=require.resolve('../../scenes/inventory/staged/room.js');
    require(stage);
    require.cache[stage].exports=${JSON.stringify(data)};
    const prints=require('../../scenes/atelier/index.json');
    const {scene,inputs,geometrySHA256,pieces}=require(stage).identity;
    Object.assign(prints,{scene,inputs,stageSHA256:'f'.repeat(64),fixed:{geometrySHA256,pieces}});
    const {execute}=require('../operations.cjs'),model='nocturne.room@1';
    const cabinet='nocturne.cabinet@1';
    assert.equal(execute('patch',{model:cabinet,changes:{'handles.left.angleDeg':35}}).model,cabinet);
    const {objects}=execute('catalog',{model});
    assert.equal(objects.atelier,undefined);
    assert.equal(objects.fields.includes('edition'),!!objects.observatory);
    if(objects.observatory)assert.equal(execute('catalog',{model,objects:{edition:'observatory'}}).geometrySHA256,
      objects.observatory.geometrySHA256);
    assert.throws(()=>execute('catalog',{model,objects:{edition:'atelier'}}),
      e=>e.issue?.code==='ATELIER_UNAVAILABLE'&&e.issue.path==='/objects/edition');
    assert.equal(execute('catalog',{model,objects:{id:'atlas'}}).id,'atlas');
  `;
  require('node:child_process').execFileSync(process.execPath,['-e',script],{cwd:__dirname,windowsHide:true});
});

test('MCP can dispatch a portable Atelier table without prints or a manifest',async t=>{
  // Simulate the earlier table-only distribution in this isolated stdio process.
  const preload=`import {createRequire} from 'node:module';
    const load=createRequire(${JSON.stringify(__filename)});
    const target=load.resolve('../../scenes/inventory/staged/room.js');
    load(target);
    load.cache[target].exports=${JSON.stringify(data)};
    const fs=load('node:fs'),path=load('node:path'),exists=fs.existsSync;
    const omitted=['manifest.json','../../atelier/index.json'].map(f=>path.resolve(path.dirname(target),f));
    fs.existsSync=file=>!omitted.includes(file)&&exists(file);`;
  const client=new Client({name:'room-atelier-tests',version:'1.0.0'});
  t.after(()=>client.close());
  await client.connect(new StdioClientTransport({command:process.execPath,
    args:['--import','data:text/javascript,'+encodeURIComponent(preload),require.resolve('../mcp.mjs')]}));
  const {tools}=await client.listTools();
  const schema=tools.find(t=>t.name==='catalog').inputSchema.properties.objects;
  assert.deepEqual(Object.keys(schema.properties).sort(),index(stage).fields.sort());
  const call=p=>client.callTool({name:'catalog',arguments:{model,objects:{edition:'atelier',...p}}});
  const p={group:'Plate shop',status:'Study',part:'Fibre'};
  assert.deepEqual((await call(p)).structuredContent,lookup(p));
  const bad=await call({id:'atlas',guide:'recipe'});
  assert.equal(bad.isError,true);
  assert.equal(bad.structuredContent.error.path,'/objects/guide');
  assert.equal((await call({edition:'other'})).isError,true);
});
