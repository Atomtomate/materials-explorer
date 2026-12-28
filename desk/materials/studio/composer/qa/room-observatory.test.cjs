'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {spawnSync}=require('node:child_process');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport}=require('@modelcontextprotocol/client/stdio');
const M=require('../../scenes/model.js');
const {model}=M;
const scenes=path.resolve(__dirname,'../../scenes');
const dirs={atelier:'staged',observatory:'observatory'};
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex');
const digest=o=>hash(JSON.stringify(o));
const fail=(code,path,message,allowed)=>{throw Object.assign(Error(message),{code,path,allowed});};

// Construct optional installations without borrowing a row or image from the other stage.
function publication(edition){
  const sources={edition},geometrySHA256=hash(edition);
  const identity={scene:M.room.id,inputs:digest(sources),stageSHA256:hash(edition+' stage'),geometrySHA256,pieces:1};
  const frames={version:edition==='atelier'?'nocturne.room-print@1':'nocturne.observatory@1',
    ...identity,sources,width:32,height:18,fixed:{geometrySHA256,pieces:1},
    frames:{'0615-off':{webpSHA256:hash(edition+' dawn'),light:{sun:{},sky:{},reading:{on:false,power:0,emission:0}}}}};
  const samples='module.exports='+JSON.stringify({width:32,height:18,patches:[{name:'Window'}],values:{'0615-off':[7]}});
  const group=edition+' group',part=edition+' surface';
  const row={id:'atlas',group,name:edition+' book',role:'A map',source:'print.py#book',evidence:part,parts:[part],
    sharedWith:[],objects:1,status:edition==='atelier'?'Study':'Rebuilt',importance:4,detail:edition==='atelier'?2:4,target:4};
  const table={version:'nocturne.'+edition+'-inventory@1',identity,geometrySHA256,width:16,height:9,
    rows:[row,{...row,id:'plate',objects:0,status:'Shared',parts:[],sharedWith:[part]}],items:[{name:part,owner:'atlas'}]};
  const code='module.exports='+JSON.stringify(table)+';\n';
  const manifest={version:table.version,identity:{...identity},indexSHA256:digest(frames),families:2,objects:1,
    picker:{width:16,height:9},files:{'room.js':hash(code)}};
  return {frames,table,manifest,code,samples};
}
function fixture(t,editions,alter=()=>{}){
  const dir=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'studio-inventories-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  function put(file,bytes){
    const target=path.join(dir,file);
    fs.mkdirSync(path.dirname(target),{recursive:true});
    fs.writeFileSync(target,bytes);
  }
  for(const name of ['model.js','commands.cjs','inventory/query.cjs','inventory/register.js','inventory/objects.json',
    'inventory/staged/query.cjs'])put(name,fs.readFileSync(path.join(scenes,name)));
  put('inventory/reviews.json','{"studies":[]}');
  for(const edition of editions){
    const files=publication(edition);
    alter(edition,files);
    const base='inventory/'+dirs[edition]+'/';
    if(files.code)put(base+'room.js',files.code);
    if(files.manifest)put(base+'manifest.json',JSON.stringify(files.manifest));
    if(files.frames)put(edition+'/index.json',files.indexText??JSON.stringify(files.frames));
    if(files.samples)put(edition+'/samples.js',files.samples);
  }
  const register=require(path.join(dir,'inventory/query.cjs'));
  return {index:register.index(),query:p=>register.query(p,fail),commands:()=>require(path.join(dir,'commands.cjs'))};
}

test('standalone, either optional table and both together have independent fields and scores',t=>{
  for(const editions of [[],['atelier'],['observatory'],Object.keys(dirs)]){
    const {index,query}=fixture(t,editions);
    assert.equal(index.fields.includes('edition'),!!editions.length);
    assert.equal(index.fields.includes('status'),!!editions.length);
    assert.equal(query({id:'atlas'}).status,'Original');
    assert.throws(()=>query({edition:'constructor'}),{path:'/objects/edition',code:editions.length?'INVALID_VALUE':'UNKNOWN_FIELD'});
    for(const id of Object.keys(dirs)){
      const get=p=>query({edition:id,...p});
      if(!editions.includes(id)){
        assert.equal(index[id],undefined);
        assert.throws(()=>get({}),{path:'/objects/edition',code:editions.length?'INVALID_VALUE':'UNKNOWN_FIELD'});
        continue;
      }
      const other=id==='atelier'?'observatory':'atelier';
      assert.equal(index[id].geometrySHA256,hash(id));
      assert.equal(new URL(index[id].url).hash,'#edition='+id);
      assert.equal(get({part:other+' surface'}).total,0);
      assert.equal(get({part:id+' surface'}).total,1);
      const item=get({id:'atlas'});
      assert.equal(new URL(item.url).hash,'#item=atlas&edition='+id);
      assert.deepEqual(item.parts,[id+' surface']);
      assert.deepEqual(get({id:'plate'}).sharedWith,item.parts);
      assert.equal(get({underTarget:true}).total,id==='atelier'?2:0);
      assert.equal(get({limit:1}).nextOffset,1);
      assert.equal(get({offset:1}).items[0].id,'plate');
      assert.throws(()=>get({group:other+' group'}),{path:'/objects/group',code:'INVALID_VALUE'});
      assert.throws(()=>get({status:id==='atelier'?'Rebuilt':'Study'}),{path:'/objects/status',code:'INVALID_VALUE'});
      for(const field of ['guide','reviewed','revisedPart'])assert.throws(()=>get({[field]:true}),{code:'UNKNOWN_FIELD',path:'/objects/'+field});
      for(const field of ['draftDetail','verified','revisedParts','reviewVisual','study','zoom'])assert(!Object.hasOwn(item,field));
    }
  }
});

test('missing files and swapped identities isolate only the stale stage',t=>{
  for(const [id,change] of [
    ['observatory',f=>{delete f.manifest;}],
    ['observatory',f=>{f.code+=' ';}],
    ['observatory',f=>{f.manifest.indexSHA256=hash('stale');}],
    ['observatory',f=>{f.frames.width++;f.manifest.indexSHA256=digest(f.frames);}],
    ['observatory',f=>{f.frames.sources.other=true;f.manifest.indexSHA256=digest(f.frames);}],
    ['observatory',f=>{f.frames.fixed.pieces++;f.manifest.indexSHA256=digest(f.frames);}],
    ['observatory',f=>{f.manifest.identity.geometrySHA256=hash('atelier');}],
    ['observatory',f=>Object.assign(f,publication('atelier'))],
    ['atelier',f=>Object.assign(f,publication('observatory'))],
    ['atelier',f=>{delete f.code;}]
  ]){
    const {index,query}=fixture(t,Object.keys(dirs),(which,f)=>{if(which===id)change(f);});
    const other=id==='atelier'?'observatory':'atelier';
    assert.equal(index[id],undefined);
    assert.equal(index[other].geometrySHA256,hash(other));
    assert.equal(query({edition:other,id:'atlas'}).name,other+' book');
    assert.equal(query({id:'atlas'}).status,'Original');
    assert.throws(()=>query({edition:id,id:'atlas'}),{code:id.toUpperCase()+'_UNAVAILABLE',path:'/objects/edition'});
  }
  const portable=fixture(t,['observatory'],(_,f)=>{delete f.frames;});
  assert.equal(portable.query({edition:'observatory',id:'atlas'}).geometrySHA256,hash('observatory'));
});

test('a missing or damaged optional print leaves the original and the other print usable',t=>{
  for(const [state,change,expectTable,expectPrint] of [
    ['ready',()=>{},true,true],
    ['no prints',f=>{delete f.frames;},true,false],
    ['truncated index',f=>{f.indexText='{';},false,false],
    ['empty index',f=>{f.indexText='{}';},false,false],
    ['truncated readings',f=>{f.samples='module.exports={';},true,false],
    ['missing light',f=>{delete f.frames.frames['0615-off'].light;},false,false],
    ['different stage',f=>{f.frames.stageSHA256=hash('repacked');},false,true]
  ]){
    const api=fixture(t,Object.keys(dirs),(id,f)=>{if(id==='observatory')change(f);});
    const commands=api.commands(),result=commands.resolve(M.create());
    assert.equal(result.preview,'scenes/frames/0615-off.webp',state);
    assert.equal(result.atelier.geometrySHA256,hash('atelier'),state);
    assert.equal(!!result.observatory,expectPrint,state);
    assert.equal(!!commands.execute('catalog',{model},fail).objects.observatory,expectTable,state);
    if(!expectTable)assert.throws(()=>api.query({edition:'observatory'}),{code:'OBSERVATORY_UNAVAILABLE'});
  }
  const broken=fixture(t,['atelier'],(_,f)=>{f.samples='throw new Error("unrelated failure");';});
  assert.throws(broken.commands,/unrelated failure/);
});

test('every page, exact owner and shared surface comes from the requested map',()=>{
  const {query}=require('../../scenes/inventory/query.cjs');
  for(const [edition,folder] of Object.entries(dirs)){
    const file=path.join(scenes,'inventory',folder,'room.js');
    const raw=fs.existsSync(file)&&require(file);
    if(!raw)continue;
    const read=p=>query({edition,...p},fail);
    let offset=0;
    const ids=[];
    do{
      const page=read({offset,limit:50});
      assert.equal(page.geometrySHA256,raw.geometrySHA256);
      assert.equal(page.offset,ids.length);
      ids.push(...page.items.map(r=>r.id));
      offset=page.nextOffset;
      assert(offset===null||offset===ids.length&&page.count>0);
    }while(offset!==null);
    assert.deepEqual(ids,raw.rows.map(r=>r.id));
    for(const row of raw.rows){
      const item=read({id:row.id});
      assert.deepEqual(item.parts,row.parts);
      assert.deepEqual(item.sharedWith,row.sharedWith);
      assert.equal(item.status,row.status);
      assert.equal(item.detail,row.detail);
      assert.equal(item.geometrySHA256,raw.geometrySHA256);
      assert(!('verified' in item||'draftDetail' in item));
    }
    for(const {name,owner} of raw.items){
      const result=read({part:name});
      assert.equal(result.total,1,name);
      assert.equal(result.items[0].id,owner,name);
    }
  }
});

test('printed identities, CLI, loopback and MCP follow each installed object table',async t=>{
  const api=require('../operations.cjs');
  const server=await require('../server.cjs').listen({port:0});
  const origin='http://127.0.0.1:'+server.address().port;
  const client=new Client({name:'observatory-object-tests',version:'1.0.0'});
  t.after(async()=>{
    await client.close();
    api.shutdown();
    await new Promise(resolve=>server.close(resolve));
  });
  await client.connect(new StdioClientTransport({command:process.execPath,args:[require.resolve('../mcp.mjs')]}));
  const {tools}=await client.listTools();
  const schema=tools.find(t=>t.name==='catalog').inputSchema.properties.objects.properties;
  const info=api.execute('catalog',{model}).objects,prints=api.execute('resolve',{spec:M.create()});
  const tables=Object.keys(dirs).filter(id=>fs.existsSync(path.join(scenes,'inventory',dirs[id],'room.js'))&&
    require(path.join(scenes,'inventory',dirs[id],'room.js')));
  assert.deepEqual(Object.keys(schema).sort(),[...info.fields].sort());
  assert.deepEqual(schema.edition?.enum??(schema.edition?[schema.edition.const]:[]),tables);
  const union=key=>[...new Set(tables.flatMap(id=>info[id][key]))];
  assert.deepEqual(schema.status?.enum??[],union('statuses'));
  assert.deepEqual(schema.group.enum,[...new Set([...info.groups,...union('groups')])]);
  const requests=[{id:'atlas'},{edition:'unknown'}];
  for(const edition of tables){
    const pack=info[edition];
    const raw=require(path.join(scenes,'inventory',dirs[edition],'room.js'));
    assert.equal(pack.count.parts,raw.items.length);
    assert.equal(pack.count.rows,raw.rows.length);
    assert.equal(pack.geometrySHA256,raw.geometrySHA256);
    if(prints[edition]){
      const index=require(path.join(scenes,edition,'index.json'));
      assert.equal(pack.geometrySHA256,prints[edition].geometrySHA256);
      assert.equal(pack.stageSHA256,index.stageSHA256);
      if(pack.indexSHA256)assert.equal(pack.indexSHA256,digest(index));
    }
    const row=raw.rows.find(r=>r.parts.length);
    requests.push({edition,id:'atlas'},{edition,part:row.parts[0],group:row.group,status:row.status});
    // The same exact name belongs to a planter here and a light in the other room.
    if(raw.items.some(n=>n.name==='Rim'))requests.push({edition,part:'Rim'});
    t.diagnostic(edition+' · '+pack.count.rows+' rows, '+pack.count.parts+' names · '+pack.geometrySHA256);
  }
  if(tables.includes('observatory'))requests.push({edition:'observatory',id:'atlas',guide:'recipe'});
  for(const objects of requests){
    const params={model,objects};
    let value,error;
    try{value=api.execute('catalog',params);}
    catch(e){error=api.issue(e);}
    if(objects.edition==='unknown'||objects.guide)assert.equal(error?.path,objects.guide?'/objects/guide':'/objects/edition');
    else assert(value&&!error);
    const expected=error?{error}:value;
    const cli=spawnSync(process.execPath,[require.resolve('../cli.cjs'),'catalog','-'],
      {input:JSON.stringify(params),windowsHide:true,encoding:'utf8',timeout:30000});
    assert.equal(cli.status,error?2:0,cli.error?.message||cli.stderr);
    assert.deepEqual(JSON.parse(error?cli.stderr:cli.stdout),expected);
    // The next spawnSync can block this server's event loop past its idle timeout.
    const http=await fetch(origin+'/api/studio',{method:'POST',headers:{'Content-Type':'application/json',Connection:'close'},
      body:JSON.stringify({method:'catalog',params})});
    assert.equal(http.status,error?400:200);
    assert.deepEqual(await http.json(),error?expected:{result:value});
    const reply=await client.callTool({name:'catalog',arguments:params});
    assert.equal(!!reply.isError,!!error);
    assert.deepEqual(reply.structuredContent,expected);
    assert.deepEqual(JSON.parse(reply.content[0].text),expected);
  }
});

test('only the two new Observatory CSV paths can reach the filesystem',async t=>{
  const server=await require('../server.cjs').listen({port:0});
  t.after(()=>new Promise(resolve=>server.close(resolve)));
  const base='http://127.0.0.1:'+server.address().port+'/desk/materials/studio/scenes/inventory/';
  const checked=[],native=fs.realpathSync.native;
  t.mock.method(fs.realpathSync,'native',file=>{
    if(/\.csv$/i.test(file))checked.push(file);
    return native(file);
  });
  for(const name of ['objects.csv','parts.csv']){
    const file=path.join(scenes,'inventory/observatory',name);
    for(const method of ['GET','HEAD']){
      const response=await fetch(base+'observatory/'+name,{method});
      assert.equal(checked.at(-1),file);
      if(!fs.existsSync(file)){assert.equal(response.status,404);continue;}
      assert.equal(response.status,200);
      assert.equal(response.headers.get('content-type'),'text/csv; charset=utf-8');
      assert.match(response.headers.get('content-disposition'),/^attachment/);
      assert.equal(Number(response.headers.get('content-length')),fs.statSync(file).size);
      assert.deepEqual(Buffer.from(await response.arrayBuffer()),method==='GET'?fs.readFileSync(file):Buffer.alloc(0));
    }
  }
  checked.length=0;
  for(const name of ['observatory/private.csv','observatory/revised-parts.csv','observatory/parts.CSV',
    'observatory/else/objects.csv','observatory/.private/parts.csv','staged/revised-parts.csv','other/parts.csv']){
    const response=await fetch(base+name,{method:'HEAD'});
    assert.equal(response.status,404,name);
  }
  assert.deepEqual(checked,[]);
});
