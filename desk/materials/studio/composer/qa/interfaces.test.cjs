'use strict';
const {test,after}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const {setTimeout:delay}=require('node:timers/promises');
const JSZip=require('jszip');
const {Client}=require('@modelcontextprotocol/client');
const {StdioClientTransport,getDefaultEnvironment}=require('@modelcontextprotocol/client/stdio');

// Short, private paths keep long content-addressed filenames below Windows path limits.
const work=path.resolve(__dirname,'..','.work');
fs.mkdirSync(work,{recursive:true});
const temp=fs.realpathSync(work);
const scratch=fs.mkdtempSync(path.join(temp,'nocturne-interfaces-'));
process.env.NOCTURNE_CACHE=scratch;
const C=require('../design.js');
const Studio=require('../runtime.js');
const {execute,issue,methods,shutdown}=require('../operations.cjs');
const {bundle}=require('../export.cjs');
const {verify}=require('../verify.cjs');
const {sha,digest,root,build}=require('../store.cjs');
const base=C.create(),model=base.model;
const changes={'handles.left.angleDeg':35,'materials.hardware.alloy':'copper'};
after(()=>{
  shutdown();
  const actual=fs.realpathSync(scratch);
  assert.equal(path.dirname(actual),temp);
  assert.ok(path.basename(actual).startsWith('nocturne-interfaces-'));
  fs.rmSync(actual,{recursive:true,force:true});
});

function invalid(code,fn) {
  assert.throws(fn,error=>issue(error).code===code);
}
function command(args,input,expected=0) {
  const result=spawnSync(process.execPath,[require.resolve('../cli.cjs'),...args],{
    encoding:'utf8',input,windowsHide:true,timeout:30000
  });
  assert.equal(result.status,expected,result.error?.message||result.stderr);
  if(expected) {
    assert.equal(result.stdout,'');
    return JSON.parse(result.stderr).error;
  }
  const value=JSON.parse(result.stdout);
  if(args.includes('--job-id')) assert.equal(JSON.parse(result.stderr).id,value.id);
  else assert.equal(result.stderr,'');
  return value;
}
// Use verified, published preview fixtures only. A stale pack must never start
// Blender as an accidental side effect of testing the command interfaces.
function fixture(spec) {
  const pack=require('../previews.js'),plate=Studio.bundled(spec);
  assert.ok(plate,'Expected a bundled view');
  assert.equal(digest(build(pack.build)),digest(pack.build),'Preview sources have changed');
  assert.equal(sha(fs.readFileSync(path.join(root,plate.file))),plate.sha256);
  return plate;
}

test('discovery exposes explicit material mappings, provenance and seven indexed references',()=>{
  const catalog=execute('catalog',{model}),summary=execute('describe');
  assert.equal(catalog.assets.length,42);
  assert.deepEqual(summary.paths,C.keys);
  assert.deepEqual(execute('schema'),C.schema);
  assert.deepEqual(execute('describe',{path:'handles.left.wear'}).samples,[null,0,.5,1]);
  assert.deepEqual(Object.keys(execute('describe',{component:'dial'}).axes),['dial.alloy','dial.label']);
  for(const entry of catalog.assets) {
    const full=execute('describe',{asset:entry.id});
    assert.ok(full.title&&full.status&&full.source&&full.license);
    assert.ok(full.maps.every(m=>/^[0-9a-f]{64}$/.test(m.sha256)));
    assert.equal(entry.selectable,summary.selectableAssets.includes(entry.id));
    if(entry.selectable) assert.deepEqual(C.patch(base,entry.changes),C.create(C.catalog.assetChanges[entry.id]));
    else assert.deepEqual(entry.paths,[]);
  }
  const refs=execute('references');
  assert.equal(refs.length,7);
  for(const ref of refs) assert.ok(fs.statSync(path.join(root,ref.file)).size);
  refs[0].facets.length=0;
  assert.ok(execute('references')[0].facets.length);
  execute('describe',{asset:'service'}).maps.length=0;
  assert.ok(execute('describe',{asset:'service'}).maps.length);
});

test('operations share the same validation, recipes, locks and deterministic variants',()=>{
  const spec=execute('patch',{model,changes});
  assert.deepEqual(spec,execute('patch',{spec:base,changes}));
  assert.deepEqual(spec,execute('new',{values:changes}));
  assert.deepEqual(spec,execute('validate',{spec}));
  assert.deepEqual(C.fromHash(new URL(execute('link',{spec}).url).hash),spec);
  assert.deepEqual(execute('resolve',{spec}),C.resolve(spec));
  assert.deepEqual(execute('diff',{a:base,b:spec}),C.diff(base,spec));
  const axes={'scene.yawDeg':[-24,0,24]};
  assert.deepEqual(execute('sweep',{spec,axes}),C.sweep(spec,axes));
  const custom=execute('recipe',{name:'My test',changes});
  assert.equal(custom.id,'my-test');
  assert.deepEqual(execute('recipe',{spec:base,name:custom.name,changes}),spec);
  const preset=execute('recipe',{id:'honey-board'});
  assert.deepEqual(execute('recipe',{spec,id:preset.id}),C.patch(spec,preset.changes));
  const locked=execute('lock',{spec,locks:['handles.left.alloy']});
  invalid('LOCKED',()=>execute('recipe',{id:'clean-brass',spec:locked}));
  assert.deepEqual(execute('lock',{spec:locked,locks:[]}),spec);
});

test('every built-in recipe honors direct and inherited locks, even on a no-op direct write',()=>{
  for(const {id,changes} of C.catalog.recipes) {
    const changed=C.create(changes);
    for(const key of Object.keys(changes)) {
      const spec=C.locks(changed,[key]);
      invalid('LOCKED',()=>execute('recipe',{id,spec}));
    }
    for(const key of C.keys) {
      const source=C.catalog.axes[key].inherits;
      if(!Object.hasOwn(changes,source)) continue;
      const other=C.samples(base,source).find(value=>value!==changes[source]);
      const spec=C.create({[source]:other},[key]);
      invalid('LOCKED',()=>execute('recipe',{id,spec}));
      const shadow=C.create({[source]:other,[key]:other},[key]);
      assert.equal(C.resolve(execute('recipe',{id,spec:shadow})).values[key],other);
    }
  }
});

test('all calls reject unexpected names, missing arguments and invalid combinations',()=>{
  for(const [name,method] of Object.entries(methods)) {
    invalid('UNKNOWN_FIELD',()=>execute(name,{unexpected:1}));
    if(Object.values(method.params).includes(true)) invalid('MISSING_FIELD',()=>execute(name));
  }
  invalid('COMMAND',()=>execute('constructor'));
  invalid('EXPECTED_OBJECT',()=>execute('new',null));
  invalid('ARGUMENTS',()=>execute('patch',{model,spec:base,changes}));
  invalid('ARGUMENTS',()=>execute('patch',{changes}));
  invalid('WRONG_MODEL',()=>execute('patch',{model:'nocturne.volume@1',changes}));
  invalid('ARGUMENTS',()=>execute('describe',{asset:'plain',component:'dial'}));
  invalid('UNKNOWN_ID',()=>execute('describe',{asset:'unknown'}));
  invalid('ARGUMENTS',()=>execute('recipe',{id:'clean-brass',changes}));
  invalid('UNKNOWN_ID',()=>execute('recipe',{id:'unknown'}));
  invalid('VIEWS',()=>execute('render',{spec:base,options:{views:['dial']}}));
  invalid('WIDTH',()=>execute('export',{spec:base,options:{width:42}}));
  invalid('LOCKED',()=>execute('export',{spec:C.locks(base,['scene.view']),options:{views:['dial']}}));
  invalid('JOB_ID',()=>execute('status',{id:'not-a-job'}));
  const {id}=execute('render',{spec:base});
  assert.equal(execute('cancel',{id}).status,'canceled');
  assert.equal(execute('status',{id}).status,'canceled');
});

test('CLI pipes, files, inline parameters, canonical output and JSON errors',()=>{
  const file=path.join(scratch,'input.json');
  fs.writeFileSync(file,JSON.stringify(base));
  assert.deepEqual(command(['new']),base);
  assert.deepEqual(command(['validate',file]),base);
  assert.deepEqual(command(['resolve','-'],JSON.stringify(base)),C.resolve(base));
  const spec=C.patch(base,changes);
  assert.deepEqual(command(['patch',JSON.stringify({model,changes})]),spec);
  assert.deepEqual(command(['patch',file,JSON.stringify(changes)]),spec);
  assert.equal(command(['validate','-'],'{"model":1,"model":2}',2).code,'DUPLICATE_FIELD');
  assert.equal(command(['serve','--port','99999'],undefined,2).code,'ARGUMENTS');
  assert.equal(command(['new','--out','test.json'],undefined,2).code,'ARGUMENTS');
  assert.equal(command(['render',file,'--out','x.zip'],undefined,2).code,'OUTPUT_FORMAT');
});

test('CLI waits for renders and exports, preserves existing output and exposes cross-process status',()=>{
  fixture(base);
  const input=JSON.stringify(base);
  for(const [name,extension] of [['render','webp'],['export','zip']]) {
    const file=path.join(scratch,'out.'+extension);
    const args=[name,'-','--out',file];
    const job=command([...args,'--job-id'],input);
    assert.ok(job.cached);
    assert.equal(job.status,'complete');
    assert.equal(job.output,file);
    assert.equal(sha(fs.readFileSync(file)),job.sha256);
    assert.equal(command(['status',JSON.stringify({id:job.id})]).sha256,job.sha256);
    assert.equal(command(args,input,1).code,'EEXIST');
    assert.equal(sha(fs.readFileSync(file)),job.sha256);
  }
});

test('official MCP client discovers typed tools, edits a spec and polls a nonblocking render',async()=>{
  fixture(base);
  const client=new Client({name:'nocturne-tests',version:'1.0.0'});
  const transport=new StdioClientTransport({
    command:process.execPath,args:[require.resolve('../mcp.mjs')],
    env:{...getDefaultEnvironment(),NOCTURNE_CACHE:scratch}
  });
  async function call(name,args={},failure=false) {
    const response=await client.callTool({name,arguments:args});
    assert.equal(!!response.isError,failure,JSON.stringify(response.content).slice(0,350));
    assert.deepEqual(JSON.parse(response.content[0].text),response.structuredContent);
    return response.structuredContent;
  }
  try {
    await client.connect(transport);
    const {tools}=await client.listTools();
    assert.deepEqual(tools.map(t=>t.name).sort(),Object.keys(methods).sort());
    const schema=tools.find(t=>t.name==='patch').inputSchema;
    assert.ok(schema.properties.changes.properties['handles.left.alloy']);
    assert.ok(schema.required.includes('changes'));
    assert.equal(schema.additionalProperties,false);
    assert.deepEqual(await call('new'),base);
    const spec=await call('patch',{model,changes});
    assert.deepEqual(spec,C.patch(base,changes));
    const locked=await call('lock',{spec,locks:['handles.right.alloy']});
    const result=await call('patch',{spec:locked,changes:{'materials.hardware.alloy':'nickel'}},true);
    assert.equal(result.error.code,'LOCKED');
    assert.equal((await call('sweep',{spec,axes:['scene.lighting']})).specs.length,4);
    assert.equal((await call('references')).references.length,7);
    let job=await call('render',{spec:base});
    assert.equal(job.status,'queued');
    for(let i=0;i<200&&['queued','running'].includes(job.status);i++) {
      await delay(100);
      job=await call('status',{id:job.id});
    }
    assert.equal(job.status,'complete',job.error?.message);
    assert.equal(sha(fs.readFileSync(job.file)),job.sha256);
    assert.equal(execute('status',{id:job.id}).sha256,job.sha256);
  } finally {await client.close();}
});

test('repeat ZIP exports keep ordered views, fixed dates, source hashes and importable design',async t=>{
  // Both local overrides make the shared alloy irrelevant to the underlying render.
  const spec=C.create({'dial.label':'Flügel & Co.','plaque.label':'Tea < 3',
    'materials.hardware.alloy':'copper','handles.left.alloy':'brass','handles.right.alloy':'brass'},['dial.label']);
  assert.equal(Studio.rawIdentity(spec),Studio.rawIdentity(base));
  const settings=Studio.settings({views:['plaque','cabinet']});
  const fixtures=settings.views.map(view=>fixture(C.patch(spec,{'scene.view':view})));
  const progress=[],signal=new AbortController().signal;
  const first=await bundle(spec,settings,signal,p=>progress.push(p));
  assert.equal(first.cached,true);
  assert.ok(progress.every((p,i)=>p>=0&&p<=99&&(!i||p>=progress[i-1])));
  const bytes=fs.readFileSync(first.file);
  const second=await bundle(spec,settings,signal);
  assert.equal(first.sha256,second.sha256);
  assert.equal(first.sha256,sha(bytes));
  assert.ok(fs.readFileSync(second.file).equals(bytes));
  assert.deepEqual(await Studio.importFile(new Blob([bytes])),spec);
  const zip=await JSZip.loadAsync(bytes,{checkCRC32:true});
  assert.deepEqual(Object.keys(zip.files),['design.json','recipe.json','views/plaque.webp',
    'views/cabinet.webp','manifest.json','README.md']);
  assert.ok(Object.values(zip.files).every(entry=>entry.date.toISOString()==='2000-01-01T00:00:00.000Z'));
  const manifest=JSON.parse(await zip.file('manifest.json').async('string'));
  assert.equal(digest(manifest),first.key);
  assert.equal(manifest.settings.width,900);
  assert.deepEqual(manifest.values,C.resolve(spec).values);
  assert.deepEqual(manifest.views.map(entry=>entry.view),settings.views);
  assert.ok(!JSON.stringify(manifest).includes(JSON.stringify(root).slice(1,-1)));
  for(const entry of [manifest.design,manifest.recipe,...manifest.views]) {
    assert.equal(sha(await zip.file(entry.file).async('nodebuffer')),entry.sha256);
  }
  const {provenance}=manifest;
  for(const {file,sha256} of [provenance.catalog,provenance.schema,provenance.materials,provenance.font]) {
    assert.equal(sha(fs.readFileSync(path.join(root,file))),sha256);
  }
  for(const file of ['composer/lettering.cjs','composer/pnpm-lock.yaml','composer/worker.py']) {
    assert.equal(sha(fs.readFileSync(path.join(root,file))),provenance.code[file]);
  }
  for(const [i,entry] of manifest.views.entries()) {
    assert.equal(entry.rawSha256,fixtures[i].sha256);
    assert.equal(entry.camera.center[1],C.catalog.views[entry.view].center[1]);
    assert.ok(entry.labels.length);
  }
  assert.ok(manifest.renderer.files['composer/model.py']);
  assert.ok(manifest.renderer.files['.work/leather.png']);
  const recipe=JSON.parse(await zip.file('recipe.json').async('string'));
  assert.deepEqual(recipe,C.recipe(recipe.name,recipe.changes));
  assert.deepEqual(Object.keys(recipe.changes),C.keys.filter(k=>C.catalog.axes[k].group==='Surface'));
  assert.equal(recipe.changes['handles.left.wear'],null);
  const damaged=Buffer.from(bytes);
  const offset=30+damaged.readUInt16LE(26)+damaged.readUInt16LE(28);
  damaged[offset]^=1;
  await assert.rejects(Studio.importFile(new Blob([damaged])),e=>e.issue?.code==='CORRUPT');
  await assert.rejects(bundle(spec,settings,AbortSignal.abort()),e=>e.name==='AbortError');
  await assert.rejects(bundle(spec,{...settings,views:['../bad']},signal),e=>e.issue?.code==='VIEWS');
  await checkVerifier(t,first,bytes,damaged);
});

async function checkVerifier(t,receipt,bytes,damaged) {
  const target=path.join(scratch,'verification.zip');
  const zeros='0'.repeat(64);
  async function altered(change) {
    // Repack so that every mutation also has a correct ZIP CRC.
    const zip=await JSZip.loadAsync(bytes);
    const manifest=JSON.parse(await zip.file('manifest.json').async('string'));
    change(manifest,zip);
    zip.file('manifest.json',JSON.stringify(manifest));
    fs.writeFileSync(target,await zip.generateAsync({type:'nodebuffer',compression:'STORE'}));
    return verify(target);
  }

  await t.test('standalone verifier checks the artifact without writing any files',async()=>{
    const initial=fs.readdirSync(scratch);
    const run=spawnSync(process.execPath,[require.resolve('../verify.cjs'),receipt.file],{encoding:'utf8',windowsHide:true});
    assert.equal(run.status,0,run.stderr);
    const result=JSON.parse(run.stdout);
    assert.ok(result.ok);
    assert.equal(result.key,receipt.key);
    assert.equal(result.sha256,receipt.sha256);
    assert.deepEqual(result.views,receipt.settings.views);
    assert.deepEqual(result.rawVerified,result.views);
    // A checkout can verify a baked preview before generating the Cycles maps.
    const missing=require('../prepare.cjs').maps.filter(file=>!fs.existsSync(path.resolve(root,file)));
    assert.deepEqual(result.local,{changed:[],missing,skipped:[]});
    assert.deepEqual(fs.readdirSync(scratch),initial);
    assert.equal(sha(fs.readFileSync(receipt.file)),receipt.sha256);
  });
  await t.test('verifier rejects malformed ZIP records, compression and unexpected members',async()=>{
    fs.writeFileSync(target,damaged);
    await assert.rejects(verify(target),e=>e.issue?.code==='CRC');
    const compressed=Buffer.from(bytes);
    const start=compressed.readUInt32LE(compressed.length-6);
    compressed.writeUInt16LE(8,8);
    compressed.writeUInt16LE(8,start+10);
    fs.writeFileSync(target,compressed);
    await assert.rejects(verify(target),e=>e.issue?.code==='ZIP');
    await assert.rejects(altered((m,zip)=>zip.file('../unexpected','data',{createFolders:false})),
      e=>e.issue?.code==='ENTRY');
    await assert.rejects(altered(m=>m.settings.views.reverse()),e=>e.issue?.code==='ENTRY');
  });
  await t.test('verifier catches inconsistent image, recipe, geometry, keys and provenance',async()=>{
    for(const mutate of [
      m=>{m.design.sha256=zeros;},
      m=>{m.values['frame.wood']='plain';},
      m=>{m.settings.seed++;},
      m=>{m.views[0].camera.center[0]++;},
      m=>{m.views[0].labels[0].x+=.1;},
      m=>{m.views[0].rawSha256=zeros;},
      m=>{m.views[0].renderKey=zeros;},
      m=>{m.views[0].key=zeros;},
      m=>{m.provenance.materials.records[0].license='changed';},
      m=>{m.provenance.font.file='../../other';},
      (m,zip)=>{zip.file('recipe.json','{}');m.recipe.sha256=sha('{}');}
    ]) await assert.rejects(altered(mutate),e=>['MANIFEST','DIGEST'].includes(e.issue?.code));
    const wrongSize=fs.readFileSync(path.join(root,'plates','coupon-touch.webp'));
    for(const image of [wrongSize,Buffer.from('invalid')]) {
      await assert.rejects(altered((m,zip)=>{
        zip.file(m.views[0].file,image,{createFolders:false});
        m.views[0].sha256=sha(image);
      }),e=>e.issue?.code==='IMAGE');
    }
  });
  await t.test('local source drift stays separate from archive integrity',async()=>{
    const result=await altered(m=>{m.provenance.code['composer/worker.py']=zeros;});
    assert.ok(result.ok);
    assert.deepEqual(result.local.changed,['composer/worker.py']);
    assert.deepEqual(result.local.skipped,[]);
    const different=await altered(m=>{m.provenance.code['composer/runtime.js']=zeros;});
    assert.ok(different.local.skipped.includes('render and label keys'));
    await assert.rejects(altered(m=>{
      m.provenance.code['composer/runtime.js']=zeros;
      m.views[0].sha256=zeros;
    }),e=>e.issue?.code==='DIGEST');
  });
}
