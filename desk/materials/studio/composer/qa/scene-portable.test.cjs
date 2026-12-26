'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const I=require('../../library/scenes/engine.js');
const Studio=require('../../library/runtime.js');
const control=require('../../library/scenes/examples/control.json');

test('a fresh command-line copy replays public inputs without Blender, working maps or a previous cache',async t=>{
  const work=path.join(__dirname,'../.work');
  fs.mkdirSync(work,{recursive:true});
  const parent=fs.realpathSync(work);
  const project=fs.mkdtempSync(path.join(parent,'scene-copy-'));
  t.after(()=>{
    const actual=fs.realpathSync(project);
    assert.equal(path.dirname(actual),parent);
    assert.ok(path.basename(actual).startsWith('scene-copy-'));
    fs.rmSync(actual,{recursive:true,force:true,maxRetries:3});
  });
  const studio=path.join(project,'desk/materials/studio');
  function copy(rel) {
    const target=path.resolve(studio,rel);
    assert.ok(target.startsWith(studio+path.sep));
    fs.mkdirSync(path.dirname(target),{recursive:true});
    fs.copyFileSync(path.resolve(root,rel),target);
  }
  for(const name of ['composer','library','library/scenes','library/scenes/examples',
    'library/components','library/dimensions','library/environments','library/materials']) {
    for(const entry of fs.readdirSync(path.join(root,name),{withFileTypes:true}))
      if(entry.isFile()&&/\.(?:js|cjs|json)$/.test(entry.name))copy(name+'/'+entry.name);
  }
  for(const file of ['patterns/engine.js','patterns/references.json','catalog/manifest.json','composer/pnpm-lock.yaml',
    'library/'+Studio.bundled(control).file])copy(file);
  const env={...process.env,NOCTURNE_CACHE:path.join(project,'cache'),NOCTURNE_PYTHON:path.join(project,'no-python')};
  delete env.CABINET_CUDA;
  function cli(method,params,failure=false) {
    const result=spawnSync(process.execPath,['composer/cli.cjs',method,'-'],{
      cwd:studio,windowsHide:true,env,encoding:'utf8',timeout:30000,input:JSON.stringify(params)
    });
    assert.equal(result.status===0,!failure,result.error?.message||result.stderr);
    return failure?JSON.parse(result.stderr).error:JSON.parse(result.stdout);
  }

  const model='nocturne.scene@1';
  const {matrix,models}=cli('describe',{model});
  assert.deepEqual(models,[require('../design.js').catalog.model,model]);
  const unavailable=cli('describe',{model:'nocturne.station@1'},true);
  assert.equal(unavailable.code,'WRONG_MODEL');
  assert.deepEqual(unavailable.allowed,models);
  assert.deepEqual(cli('new',{}),require('../design.js').create());
  const spec=cli('new',{model,values:matrix.values,locks:matrix.locks});
  const cases=cli('sweep',{spec,axes:matrix.axes});
  assert.deepEqual(cases,I.matrix());
  const mounted=cli('patch',{spec:control,changes:{'scene.host':'cabinet'}});
  assert.deepEqual(mounted.instances[1],control.instances[1]);
  const rig=cli('recipe',{spec:mounted,id:'platform'});
  assert.deepEqual(cli('resolve',rig),I.resolve(rig));

  const preview=cli('render',{spec:control,options:{width:96}});
  assert.equal(preview.status,'complete');
  assert.equal(preview.cached,true);
  const archive=cli('export',{spec:control,options:{width:96}});
  assert.ok(archive.cached);
  assert.equal(archive.views[0].sha256,preview.sha256);
  assert.deepEqual(await Studio.importFile(new Blob([fs.readFileSync(archive.file)])),control);
  const check=spawnSync(process.execPath,['composer/verify.cjs',archive.file],{
    cwd:studio,windowsHide:true,env,encoding:'utf8',timeout:30000
  });
  assert.equal(check.status,0,check.stderr);
  const verified=JSON.parse(check.stdout);
  assert.equal(verified.sha256,archive.sha256);
  assert.ok(verified.local.missing.includes('.work/rub-data.png'));
  assert.deepEqual(verified.local.changed,[]);
  const missing=cli('render',{spec:rig},true);
  assert.equal(missing.code,'MISSING_STOCK');
  assert.equal(fs.existsSync(path.join(studio,'.work')),false);
});
