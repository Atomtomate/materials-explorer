'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {execFileSync}=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const {I,S,R}=require('../station.cjs');
const views=['full','gauge','movement','lamp'];
const omitted=['../../../assets/games/wow/fonts/Cinzel.ttf','.work/rub-data.png',
  '.work/leatherwork.png','.work/timber.png','.work/timber-maps.png'];

test('a fresh three-model copy exports the exact four station views without working maps or Python',async t=>{
  const model=I.catalog.model;
  const plates=views.map(view=>S.bundled(I.create({'scene.view':view})));
  if(plates.some(p=>!p))return t.skip('The initial four station previews are still baking.');

  fs.mkdirSync(path.join(__dirname,'../.work'),{recursive:true});
  const parent=fs.realpathSync(path.join(__dirname,'../.work'));
  const project=fs.mkdtempSync(path.join(parent,'station-copy-'));
  t.after(()=>{
    const actual=fs.realpathSync(project);
    assert.equal(path.dirname(actual),parent);
    assert.ok(path.basename(actual).startsWith('station-copy-'));
    fs.rmSync(actual,{recursive:true,force:true,maxRetries:3});
  });

  // Preserve all public renderer and verifier sources. Only four WebPs
  // accompany the index, so accidental fallback to another image must fail.
  const studio=path.join(project,'desk/materials/studio');
  const files=new Set([...R.inputs.filter(file=>!omitted.includes(file)),
    'composer/pnpm-lock.yaml','patterns/engine.js','patterns/references.json',
    'catalog/manifest.json','library/dimensions/catalog.json',
    'library/runtime.js','library/previews.js',...plates.map(p=>'library/'+p.file)]);
  for(const dir of ['composer','library/scenes','library/station']){
    for(const entry of fs.readdirSync(path.join(root,dir),{withFileTypes:true}))
      if(entry.isFile()&&/\.(?:js|cjs|json)$/.test(entry.name)&&!/(?:\.test\.|-mesh\.)/.test(entry.name))
        files.add(dir+'/'+entry.name);
  }
  for(const file of files){
    const target=path.resolve(studio,file);
    assert.ok(target.startsWith(studio+path.sep));
    fs.mkdirSync(path.dirname(target),{recursive:true});
    fs.copyFileSync(path.resolve(root,file),target);
  }
  for(const file of omitted)assert.equal(fs.existsSync(path.resolve(studio,file)),false);

  const python=path.join(project,'no-python','python.exe');
  assert.equal(fs.existsSync(python),false);
  function run(cwd,args,params){
    const env={...process.env,NOCTURNE_PYTHON:python,
      NOCTURNE_CACHE:path.join(project,cwd===root?'original-cache':'empty-cache')};
    delete env.CABINET_CUDA;
    return JSON.parse(execFileSync(process.execPath,args,{cwd,env,windowsHide:true,encoding:'utf8',
      input:JSON.stringify(params),timeout:30000}));
  }
  const cli=(method,params,cwd=studio)=>run(cwd,['composer/cli.cjs',method,'-'],params);
  const discovery=cli('describe',{model});
  assert.ok(!Object.hasOwn(discovery,'concepts'));
  assert.deepEqual(discovery.models,['nocturne.cabinet@1','nocturne.scene@1',model]);
  assert.deepEqual(discovery.hosts,['station']);
  assert.ok(discovery.components.includes('lamp'));
  assert.equal(discovery.methods.length,17);
  for(const id of discovery.models)assert.equal(cli('new',{model:id}).model,id);
  const spec=cli('new',{model});
  assert.deepEqual(spec,I.create());
  assert.equal(fs.existsSync(path.join(project,'empty-cache')),false);

  const params={spec,options:{quality:'preview',width:900,views}};
  const exported=cli('export',params);
  const original=cli('export',params,root);
  assert.ok(exported.cached&&original.cached);
  assert.equal(exported.sha256,original.sha256);
  assert.equal(exported.key,original.key);
  assert.deepEqual(exported.views.map(v=>v.view),views);
  assert.deepEqual(exported.views.map(v=>v.sha256),plates.map(p=>p.sha256));
  const bytes=fs.readFileSync(exported.file);
  assert.ok(bytes.equals(fs.readFileSync(original.file)));
  const importer=require(path.join(studio,'library/station/runtime.js'));
  assert.deepEqual(await importer.importFile(new Blob([bytes])),spec);
  const report=run(studio,['composer/verify.cjs',exported.file]);
  assert.ok(report.ok);
  assert.equal(report.sha256,exported.sha256);
  assert.deepEqual(report.rawVerified,views);
  assert.deepEqual(report.local,{changed:[],missing:omitted,skipped:[]});
  assert.equal(fs.existsSync(path.join(studio,'.work')),false);
});
