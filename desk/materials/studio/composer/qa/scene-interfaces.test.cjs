'use strict';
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
const scratch=fs.mkdtempSync(path.join(parent,'scene-api-'));
process.env.NOCTURNE_CACHE=scratch;
const api=require('../operations.cjs');
const C=require('../design.js');
const I=require('../../library/scenes/engine.js');
const Studio=require('../../library/runtime.js');
const pack=require('../../library/previews.js');
const {root,sha,digest}=require('../store.cjs');
const model=I.catalog.model;
const hosts=['control','cuff','cabinet'];
const examples=hosts.map(id=>require('../../library/scenes/examples/'+id+'.json'));
const control=examples[0], cuff=examples[1];
const {execute}=api;
let server, origin, client;

function checkStudies(refs,engine,studio) {
  assert.equal(refs.length,7);
  for(const ref of refs) {
    assert.deepEqual(ref.recipes,[ref.id]);
    const recipe=engine.catalog.recipes.find(r=>r.reference===ref.id);
    const plate=studio.bundled(engine.patch(engine.create(),recipe.changes));
    assert.equal(ref.file,'library/'+plate.file);
    assert.equal(sha(fs.readFileSync(path.join(root,ref.file))),plate.sha256);
  }
}

function command(args,input,failed=false) {
  const result=spawnSync(process.execPath,[require.resolve('../cli.cjs'),...args],{
    encoding:'utf8',input:input===undefined?undefined:JSON.stringify(input),
    windowsHide:true,timeout:30000,maxBuffer:2*1024*1024
  });
  assert.equal(result.status,failed?2:0,result.error?.message||result.stderr);
  assert.equal(failed?result.stdout:result.stderr,'');
  return failed?JSON.parse(result.stderr).error:JSON.parse(result.stdout);
}
async function rpc(method,params,failed=false) {
  const response=await fetch(origin+'/api/studio',{
    method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({method,params})
  });
  const result=await response.json();
  assert.equal(response.status,failed?400:200,result.error?.message);
  return failed?result.error:result.result;
}
async function mcp(name,params,failed=false) {
  const response=await client.callTool({name,arguments:params});
  assert.equal(!!response.isError,failed,JSON.stringify(response.content).slice(0,400));
  const result=response.structuredContent;
  assert.deepEqual(JSON.parse(response.content[0].text),result);
  if(failed)return result.error;
  if(name==='references')return result.references;
  if(name==='sweep')return result.specs;
  return result;
}
async function parity(name,params,expected) {
  assert.deepEqual(execute(name,params),expected);
  assert.deepEqual(await mcp(name,params),expected);
  assert.deepEqual(await rpc(name,params),expected);
  assert.deepEqual(command([name,'-'],params),expected);
}
async function rejected(name,params,code,path) {
  let failure;
  assert.throws(()=>execute(name,params),error=>{
    failure=api.issue(error);
    return failure.code===code&&failure.path===path;
  });
  assert.deepEqual(await mcp(name,params,true),failure);
  assert.deepEqual(await rpc(name,params,true),failure);
  assert.deepEqual(command([name,'-'],params,true),failure);
}
before(async()=>{
  server=await require('../server.cjs').listen({port:0});
  // Synchronous CLI runs can block both ends of a reused socket past its idle timeout.
  server.maxRequestsPerSocket=1;
  origin='http://127.0.0.1:'+server.address().port;
  client=new Client({name:'nocturne-instrument-tests',version:'1.0.0'});
  const transport=new StdioClientTransport({
    command:process.execPath,args:[require.resolve('../mcp.mjs')],
    env:{...getDefaultEnvironment(),NOCTURNE_CACHE:scratch,NOCTURNE_PYTHON:path.join(scratch,'no-python')}
  });
  await client.connect(transport);
});
after(async()=>{
  await client?.close();
  api.shutdown();
  if(server)await new Promise(resolve=>server.close(resolve));
  const actual=fs.realpathSync(scratch);
  assert.equal(path.dirname(actual),parent);
  assert.ok(path.basename(actual).startsWith('scene-api-'));
  fs.rmSync(actual,{recursive:true,force:true,maxRetries:3});
});

test('installed models publish one set of 17 commands with distinct fields, host data and references',async()=>{
  const {tools}=await client.listTools();
  assert.equal(tools.length,17);
  assert.deepEqual(tools.map(t=>t.name).sort(),Object.keys(api.methods).sort());
  const fields=tools.find(t=>t.name==='patch').inputSchema.properties.changes.properties;
  for(const key of [...C.keys,...I.keys])assert.ok(fields[key],key);
  const models=[C.catalog.model,model];
  if(fs.existsSync(path.resolve(__dirname,'../../library/station/engine.js')))models.push('nocturne.station@1');
  assert.deepEqual(command(['help']).models,models);
  assert.deepEqual(execute('new'),C.create());
  const description=execute('describe',{model});
  assert.deepEqual(description.paths,I.keys);
  assert.deepEqual(description.matrix,I.catalog.matrix);
  await parity('describe',{model},description);
  await parity('schema',{model},I.schema);
  const catalog=execute('catalog',{model});
  assert.deepEqual(catalog.component,I.catalog.component);
  assert.deepEqual(catalog.environments,I.catalog.environments);
  await parity('catalog',{model},catalog);
  const refs=execute('references',{model});
  checkStudies(refs,I,Studio);
  await parity('references',{model},refs);
  assert.equal(execute('describe',{model,component:'gauge'}).definition.id,I.catalog.component.id);
  for(const asset of catalog.assets) {
    const details=execute('describe',{model,asset:asset.id});
    assert.equal(details.version,1);
    assert.equal(details.selectable,description.selectableAssets.includes(asset.id));
    if(asset.selectable)assert.deepEqual(details.changes,I.catalog.assetChanges[asset.id]);
  }
  assert.equal(execute('describe',{model,asset:'brass'}).inputs[0].id,'service');
  const response=await fetch(origin+'/desk/materials/studio/library/scenes/data.js');
  assert.equal(response.status,200);
  assert.equal(await response.text(),fs.readFileSync(require.resolve('../../library/scenes/data.js'),'utf8'));
});

test('Node, CLI, HTTP and MCP resolve the three saved fixtures and link to the instrument editor',async()=>{
  await parity('new',{model},I.create());
  for(const spec of examples) {
    await parity('validate',{spec},I.canonical(spec));
    await parity('resolve',{spec},I.resolve(spec));
    const changes={'scene.tiltDeg':12,'gauge.reading':28,'environment.id':'parlour'};
    const after=I.patch(spec,changes);
    await parity('patch',{spec,changes},after);
    await parity('diff',{a:spec,b:after},I.diff(spec,after));
    const {url}=execute('link',{spec});
    assert.ok(new URL(url).pathname.endsWith('/studio/library/index.html'));
    assert.deepEqual(I.fromHash(new URL(url).hash),spec);
    await parity('link',{spec},{url});
  }
  const file=require.resolve('../../library/scenes/examples/control.json');
  assert.deepEqual(command(['resolve',file]),I.resolve(control));
  assert.deepEqual(command(['patch',file,'-'],{'gauge.reading':3}),I.patch(control,{'gauge.reading':3}));
});

test('recipes survive JSON import and linked environments retain only explicitly overridden settings',async()=>{
  for(const preset of I.catalog.recipes) {
    const found=execute('recipe',{model,id:preset.id});
    assert.deepEqual(found,preset);
    const input=I.create();
    const expected=I.patch(input,preset.changes);
    assert.deepEqual(Studio.readDesign(JSON.parse(JSON.stringify(found)),input),expected);
    assert.deepEqual(execute('recipe',{spec:input,id:preset.id}),expected);
    if(preset.reference) {
      await parity('recipe',{model,id:preset.id},found);
      const applied=await mcp('recipe',{spec:input,id:preset.id});
      assert.deepEqual(applied,expected);
      assert.deepEqual(await rpc('diff',{a:input,b:applied}),I.diff(input,expected));
      const key=Object.keys(found.changes)[0];
      const locked=I.locks(input,[key]);
      const failed=await mcp('recipe',{spec:locked,id:preset.id},true);
      assert.equal(failed.code,'LOCKED');
      assert.equal(failed.path,'/values/'+key);
      assert.deepEqual(locked.values,input.values);
    }
  }
  const platform=I.catalog.recipes.find(r=>r.id==='platform');
  const changes={'light.power':1.35,'gauge.wear':.21,'gauge.roughness':.335,'scene.yawDeg':30};
  const spec=I.patch(cuff,changes);
  await parity('patch',{spec:cuff,changes},spec);
  const next=I.patch(spec,platform.changes);
  await parity('recipe',{spec,id:'platform'},next);
  await parity('diff',{a:spec,b:next},I.diff(spec,next));
  assert.equal(I.resolve(next).values['light.power'],1.35);
  const custom=I.recipe('Rim study',changes);
  await parity('recipe',{model,name:custom.name,changes},custom);
  assert.deepEqual(Studio.readDesign(custom,cuff),spec);
});

test('all transports replay the ordered study, inherited locks and graph rejections',async()=>{
  const {values,locks,axes}=I.catalog.matrix, input=I.create(values), spec=I.create(values,locks);
  await parity('lock',{spec:input,locks},spec);
  await parity('sweep',{spec,axes:[...axes].reverse()},I.matrix());
  const inherited=I.create({},['gauge.alloy']);
  await rejected('patch',{spec:inherited,changes:{'gauge.reading':7,'materials.alloy':'nickel'}},'LOCKED','/values/gauge.alloy');
  await rejected('recipe',{spec,id:'parlour'},'LOCKED','/values/environment.id');
  await rejected('diff',{a:cuff,b:C.create()},'WRONG_MODEL','/b/model');
  const cyclic=structuredClone(cuff);
  cyclic.instances[0].parent='gauge';
  await rejected('resolve',{spec:cyclic},'CYCLE','/instances/1/parent');
  const wrong=structuredClone(control);
  wrong.instances[1].bindings.housing.version=2;
  await rejected('validate',{spec:wrong},'UNKNOWN_VERSION','/instances/1/bindings/housing/version');
});

test('the queue accepts all scene sizes and three views with isolated status and cancellation',async()=>{
  for(const width of [96,720,900,1200,1600,2320]) {
    const job=execute('export',{spec:cuff,options:{width,views:['full','gauge','movement']}});
    assert.equal(job.status,'queued');
    assert.equal(execute('cancel',{id:job.id}).status,'canceled');
    assert.equal(execute('status',{id:job.id}).status,'canceled');
  }
  await rejected('render',{spec:cuff,options:{width:1120}},'WIDTH','/options/width');
  await rejected('export',{spec:cuff,options:{views:['dial']}},'VIEWS','/options/views');
  await rejected('export',{spec:I.locks(cuff,['scene.view']),options:{views:['full','movement']}},'LOCKED','/values/scene.view');
});

// Only published images may be used. Stop before a stale fixture could launch a
// renderer. The MCP process also has no Blender executable available to it.
test('a 96 × 48 control travels from MCP to HTTP and CLI with a verified image digest',async()=>{
  const entry=Studio.bundled(control);
  assert.ok(entry,'Missing published control proof');
  const {build}=require('../scene-renderer.cjs');
  assert.equal(digest(build(pack.build)),digest(pack.build),'Stale instrument render inputs');
  const source=fs.readFileSync(path.join(root,'library',entry.file));
  assert.equal(sha(source),entry.sha256);
  const initial=await mcp('render',{spec:control,options:{quality:'preview',width:96}});
  assert.equal(initial.status,'queued');
  let job=initial;
  for(let i=0;i<150&&['queued','running'].includes(job.status);i++) {
    await delay(80);
    job=await mcp('status',{id:job.id});
  }
  assert.equal(job.status,'complete',job.error?.message);
  assert.ok(job.cached);
  assert.equal(job.model,model);
  assert.equal(job.settings.width,96);
  assert.equal(job.settings.height,48);
  const id={id:job.id};
  assert.deepEqual(await rpc('status',id),job);
  assert.deepEqual(command(['status','-'],id),job);
  assert.deepEqual(await mcp('cancel',id),job);
  const result=await fetch(origin+job.url);
  assert.equal(result.status,200);
  const bytes=Buffer.from(await result.arrayBuffer());
  assert.equal(sha(bytes),job.sha256);
  const {width,height}=await sharp(bytes).metadata();
  assert.deepEqual([width,height],[96,48]);
  const cli=command(['render','-'],{spec:control,options:{width:96}});
  assert.equal(cli.sha256,job.sha256);
});

test('agent exports of the three cuff views match the CLI, reopen in the editor and verify offline',async()=>{
  const {verify}=require('../verify.cjs');
  const {build}=require('../scene-renderer.cjs');
  const JSZip=require('jszip');
  const views=['full','gauge','movement'];
  const params={spec:cuff,options:{views,width:900,quality:'preview'}};
  const resolved=I.resolve(cuff);
  assert.equal(digest(build(pack.build)),digest(pack.build),'Stale instrument render inputs');
  const plates=views.map(view=>{
    const plate=Studio.bundled(I.patch(cuff,{'scene.view':view}));
    assert.ok(plate,'Missing published cuff view '+view);
    assert.equal(sha(fs.readFileSync(path.join(root,'library',plate.file))),plate.sha256);
    return plate;
  });
  const cli=command(['export','-'],params);
  assert.ok(cli.cached);
  assert.deepEqual(cli.views.map(x=>x.view),views);
  assert.deepEqual(cli.views.map(x=>x.sha256),plates.map(p=>p.sha256));
  for(const send of [rpc,mcp]) {
    let job=await send('export',params);
    for(let i=0;i<150&&['queued','running'].includes(job.status);i++) {
      await delay(80);
      job=await send('status',{id:job.id});
    }
    assert.equal(job.status,'complete',job.error?.message);
    assert.equal(job.sha256,cli.sha256);
    assert.equal(job.key,cli.key);
    assert.deepEqual(job.views,cli.views);
  }
  const response=await fetch(origin+cli.url);
  assert.equal(response.status,200);
  assert.equal(response.headers.get('content-type'),'application/zip');
  const bytes=Buffer.from(await response.arrayBuffer());
  assert.equal(sha(bytes),cli.sha256);
  assert.deepEqual(await Studio.importFile(new Blob([bytes])),cuff);
  const receipt=await verify(cli.file);
  assert.ok(receipt.ok);
  assert.deepEqual(receipt.rawVerified,views);
  assert.equal(receipt.sha256,cli.sha256);
  assert.equal(receipt.key,cli.key);
  const archive=await JSZip.loadAsync(bytes);
  const member=async file=>I.parse(await archive.file(file).async('string'));
  const manifest=await member('manifest.json');
  for(const key of ['values','sources','mechanism','environment'])
    assert.deepEqual(manifest[key],resolved[key]);
  assert.deepEqual((await member('design.json')).instances,cuff.instances);
  const recipe=await member('recipe.json');
  assert.deepEqual(Studio.readDesign(recipe,I.create()),I.create());
  assert.throws(()=>Studio.readDesign(recipe,cuff),e=>e.issue.code==='LOCKED');
  for(const entry of manifest.views) {
    assert.deepEqual(entry.camera,I.patch(cuff,{'scene.view':entry.view}).camera);
    assert.equal(sha(await archive.file(entry.file).async('nodebuffer')),entry.sha256);
  }

  // The comparison plate records the default example. The actual light values
  // come from the selected rig and the current design's overrides.
  for(const id of ['parlour','platform']) {
    const spec=await mcp('recipe',{spec:cuff,id});
    const plate=Studio.bundled(spec);
    assert.ok(plate,'Missing reference lighting proof '+id);
    assert.equal(sha(fs.readFileSync(path.join(root,'library',plate.file))),plate.sha256);
    const job=command(['export','-'],{spec});
    assert.equal(job.views[0].sha256,plate.sha256);
    const verified=await verify(job.file);
    assert.equal(verified.sha256,job.sha256);
    const pkg=await JSZip.loadAsync(fs.readFileSync(job.file));
    const doc=I.parse(await pkg.file('manifest.json').async('string'));
    assert.equal(doc.provenance.reference.id,id);
    assert.equal(doc.provenance.reference.file,'library/'+Studio.preview(I.create({'environment.id':id})));
    assert.deepEqual(doc.environment,I.resolve(spec).environment);
    assert.deepEqual(doc.environment.values,doc.provenance.lamp.values);
    assert.deepEqual(doc.provenance.materials,manifest.provenance.materials);
    assert.deepEqual(doc.views[0].camera,cuff.camera);
  }
});

if(fs.existsSync(path.resolve(__dirname,'../../library/station/engine.js'))){
  const Station=require('../../library/station/engine.js');
  const StationStudio=require('../../library/station/runtime.js');
  const station=Station.catalog.model;
  const panel=Station.create();
  const views=['full','gauge','movement','lamp'];

  test('station metadata, overrides, locks and all seven references agree across four adapters',async()=>{
    const {tools}=await client.listTools();
    const params=tools.find(t=>t.name==='new').inputSchema.properties;
    for(const key of Station.keys)assert.ok(params.values.properties[key],key);
    const description=execute('describe',{model:station});
    assert.equal(description.paths.length,30);
    assert.deepEqual(description.hosts,['station']);
    await parity('describe',{model:station},description);
    const lamp=execute('describe',{model:station,component:'lamp'});
    assert.deepEqual(lamp.definition,Station.catalog.lamp);
    await parity('describe',{model:station,component:'lamp'},lamp);
    const catalog=execute('catalog',{model:station});
    assert.ok(catalog.assets.find(a=>a.id==='ruby').selectable);
    assert.equal(execute('describe',{model:station,asset:'ruby'}).base,'library/station/');
    assert.equal(execute('describe',{model:station,asset:'brass'}).base,'library/materials/');
    await parity('catalog',{model:station},catalog);
    await parity('schema',{model:station},Station.schema);
    const refs=execute('references',{model:station});
    checkStudies(refs,Station,StationStudio);
    await parity('references',{model:station},refs);
    await parity('new',{model:station},panel);
    for(const id of ['station','ruby','green']){
      const spec=require('../../library/station/examples/'+id+'.json');
      await parity('validate',{spec},spec);
      await parity('resolve',{spec},Station.resolve(spec));
    }
    const changes={'materials.alloy':'copper','lamp.lens':'green','lamp.power':.36};
    const copper=Station.patch(panel,changes);
    await parity('patch',{spec:panel,changes},copper);
    assert.deepEqual(copper.instances.map((p,i)=>p.bindings[['hardware','housing','lampHousing'][i]].id),
      ['copper','copper','copper']);
    const ruby=Station.patch(copper,Station.catalog.recipes.find(r=>r.id==='ruby').changes);
    await parity('recipe',{spec:copper,id:'ruby'},ruby);
    const locks=['lamp.alloy','lamp.power','lamp.lens'],locked=Station.locks(ruby,locks);
    await parity('lock',{spec:ruby,locks},locked);
    const shared={'materials.alloy':'brass','scene.view':'lamp','environment.id':'platform'};
    const updated=Station.patch(locked,shared);
    await parity('patch',{spec:locked,changes:shared},updated);
    await parity('diff',{a:locked,b:updated},Station.diff(locked,updated));
    assert.deepEqual(updated.instances[2],locked.instances[2]);
    assert.equal(updated.instances[2].bindings.lampHousing.id,'nickel');
    assert.equal(updated.instances[2].bindings.lampLens.id,'ruby');
    assert.equal(updated.values['lamp.power'],.9);
    const axes={'lamp.lens':['amber','green','ruby'],'lamp.power':[0,.75,1]};
    await parity('sweep',{spec:panel,axes},Station.sweep(panel,axes));
    const {url}=execute('link',{spec:updated});
    assert.ok(new URL(url).pathname.endsWith('/studio/library/index.html'));
    assert.deepEqual(Station.fromHash(new URL(url).hash),updated);
    await parity('link',{spec:updated},{url});
    await rejected('patch',{spec:locked,changes:{'lamp.power':0}},'LOCKED','/values/lamp.power');
    const inherited=Station.locks(panel,['lamp.alloy']);
    await rejected('patch',{spec:inherited,changes:{'materials.alloy':'nickel','lamp.power':1}},'LOCKED','/values/lamp.alloy');
    const other=structuredClone(panel);
    other.instances[2].socket='instrument';
    await rejected('validate',{spec:other},'UNKNOWN_SOCKET','/instances/2/socket');
    await rejected('diff',{a:panel,b:cuff},'WRONG_MODEL','/b/model');
  });

  test('station render and four-view export preserve scene locks and support queue cancellation',async()=>{
    for(const method of ['render','export']){
      const options=method==='export'?{width:900,views}:{width:900};
      const job=execute(method,{spec:panel,options});
      assert.equal(job.status,'queued');
      const stopped=execute('cancel',{id:job.id});
      assert.equal(stopped.status,'canceled');
      await parity('status',{id:job.id},stopped);
      await parity('cancel',{id:job.id},stopped);
    }
    const spec=Station.locks(panel,['scene.view']);
    await rejected('export',{spec,options:{views}},'LOCKED','/values/scene.view');
    const damaged=structuredClone(panel);
    damaged.instances[2].bindings.lampLens.id='green';
    await rejected('render',{spec:damaged},'INVALID_BINDING','/instances/2/bindings/lampLens/id');
    assert.deepEqual(StationStudio.settings({views},panel).views,views);
  });

  test('the published station package is identical through every adapter and recovers all three instances',async t=>{
    const pending=views.filter(view=>!StationStudio.bundled(Station.patch(panel,{'scene.view':view})));
    if(pending.length)return t.skip('Station previews pending for '+pending.join(', '));
    const JSZip=require('jszip');
    const {R}=require('../station.cjs');
    const {verify}=require('../verify.cjs');
    const pack=require('../../library/station/previews.js');
    assert.equal(digest(R.build(pack.build)),digest(pack.build),'Stale station render inputs');
    const published=spec=>{
      const plate=StationStudio.bundled(spec);
      assert.ok(plate,'Missing station view '+spec.values['scene.view']);
      const bytes=fs.readFileSync(path.join(root,'library',plate.file));
      assert.equal(sha(bytes),plate.sha256);
      return plate;
    };
    const plates=views.map(view=>published(Station.patch(panel,{'scene.view':view})));
    const closeup=Station.patch(panel,{'scene.view':'lamp'});
    const render={spec:closeup,options:{width:900}};
    let frame=await mcp('render',render);
    for(let i=0;i<150&&['queued','running'].includes(frame.status);i++){
      await delay(80);
      frame=await rpc('status',{id:frame.id});
    }
    assert.equal(frame.status,'complete',frame.error?.message);
    assert.equal(frame.sha256,plates[views.indexOf('lamp')].sha256);
    assert.equal(command(['render','-'],render).sha256,frame.sha256);
    const params={spec:panel,options:{width:900,quality:'preview',views}};
    const cli=command(['export','-'],params);
    assert.ok(cli.cached);
    assert.equal(cli.model,station);
    assert.deepEqual(cli.views.map(v=>v.sha256),plates.map(p=>p.sha256));
    for(const send of [rpc,mcp]){
      let job=await send('export',params);
      for(let i=0;i<150&&['queued','running'].includes(job.status);i++){
        await delay(80);
        job=await send('status',{id:job.id});
      }
      assert.equal(job.status,'complete',job.error?.message);
      assert.equal(job.sha256,cli.sha256);
      assert.deepEqual(job.views,cli.views);
    }
    const job=execute('export',params);
    const node=await require('../jobs.cjs').wait(job.id);
    assert.equal(node.sha256,cli.sha256);
    const response=await fetch(origin+cli.url);
    assert.equal(response.status,200);
    const bytes=Buffer.from(await response.arrayBuffer());
    assert.equal(sha(bytes),cli.sha256);
    assert.deepEqual(await StationStudio.importFile(new Blob([bytes])),panel);
    assert.deepEqual((await verify(cli.file)).rawVerified,views);
    const zip=await JSZip.loadAsync(bytes);
    const member=async name=>Station.parse(await zip.file(name).async('string'));
    const manifest=await member('manifest.json');
    assert.equal(manifest.format,'nocturne.station-package@1');
    assert.deepEqual(manifest.instances,panel.instances);
    assert.deepEqual(manifest.values,Station.resolve(panel).values);
    assert.deepEqual(manifest.sources,Station.resolve(panel).sources);
    assert.deepEqual(await member('design.json'),panel);
    const recipe=await member('recipe.json');
    assert.equal(recipe.changes['lamp.lens'],'amber');
    assert.equal(Object.hasOwn(recipe.changes,'lamp.power'),false);
    assert.deepEqual(StationStudio.readDesign(recipe,panel),panel);
    for(const entry of manifest.views){
      const spec=Station.patch(panel,{'scene.view':entry.view});
      assert.deepEqual(entry.camera,spec.camera);
      assert.equal(sha(await zip.file(entry.file).async('nodebuffer')),entry.sha256);
    }
  });

  for(const id of ['station','ruby','green'])test('station example replay preserves '+id+' lamp and locks',async t=>{
    const spec=require('../../library/station/examples/'+id+'.json');
    const plate=StationStudio.bundled(spec);
    if(!plate)return t.skip('Exact preview pending for '+id);
    const pack=require('../../library/station/previews.js');
    const {R}=require('../station.cjs');
    assert.equal(digest(R.build(pack.build)),digest(pack.build),'Stale station render inputs');
    assert.equal(sha(fs.readFileSync(path.join(root,'library',plate.file))),plate.sha256);
    const exported=command(['export','-'],{spec});
    assert.ok(exported.cached);
    assert.equal(exported.views[0].sha256,plate.sha256);
    const data=fs.readFileSync(exported.file);
    assert.deepEqual(await StationStudio.importFile(new Blob([data])),spec);
    const archive=await require('jszip').loadAsync(data);
    const info=Station.parse(await archive.file('manifest.json').async('string'));
    const lens=spec.values['lamp.lens'];
    assert.deepEqual(info.instances[2],spec.instances[2]);
    assert.equal(info.instances[2].bindings.lampLens.id,lens);
    assert.equal(info.values['lamp.power'],spec.values['lamp.power']);
    assert.ok(info.provenance.materials.some(material=>material.id===lens));
    assert.equal((await require('../verify.cjs').verify(exported.file)).sha256,exported.sha256);
  });
}
