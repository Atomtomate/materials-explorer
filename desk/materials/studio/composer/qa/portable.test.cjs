'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const root=path.resolve(__dirname,'../..');
const {plates}=require('../previews.js');

test('a fresh editor can export a packaged design without Blender or private maps',t=>{
  const scratch=path.join(__dirname,'../.work');
  fs.mkdirSync(scratch,{recursive:true});
  const project=fs.mkdtempSync(path.join(scratch,'copy-'));
  t.after(()=>{
    const actual=fs.realpathSync(project);
    assert.equal(path.dirname(actual),fs.realpathSync(scratch));
    assert.ok(path.basename(actual).startsWith('copy-'));
    fs.rmSync(actual,{recursive:true,force:true,maxRetries:3});
  });
  const studio=path.join(project,'desk/materials/studio');
  const composer=path.join(studio,'composer');
  function copy(rel){
    const target=path.resolve(studio,rel);
    assert.ok(target.startsWith(project+path.sep));
    fs.mkdirSync(path.dirname(target),{recursive:true});
    fs.copyFileSync(path.resolve(root,rel),target);
  }
  for(const entry of fs.readdirSync(path.join(root,'composer'),{withFileTypes:true}))
    if(entry.isFile())copy('composer/'+entry.name);
  for(const entry of fs.readdirSync(root))if(entry.endsWith('.py'))copy(entry);
  for(const file of ['../../../assets/fonts/eb-garamond-latin-wght-normal.woff2',
    'patterns/engine.js','patterns/references.json','catalog/manifest.json',plates[0].file])copy(file);
  assert.equal(fs.existsSync(path.join(studio,'.work')),false);
  function run(method,doc){
    const env={...process.env,NOCTURNE_CACHE:path.join(project,'cache'),
      NOCTURNE_PYTHON:path.join(project,'no-python')};
    delete env.CABINET_CUDA;
    const r=spawnSync(process.execPath,['cli.cjs',method,'-'],{
      cwd:composer,windowsHide:true,env,encoding:'utf8',timeout:30000,input:JSON.stringify(doc)
    });
    if(r.error)throw r.error;
    return r.status===0?JSON.parse(r.stdout):JSON.parse(r.stderr);
  }
  const C=require('../design.js');
  assert.deepEqual(run('describe',{}).models,[C.catalog.model]);
  assert.deepEqual(run('new',{}),C.create());
  for(const model of ['nocturne.scene@1','nocturne.station@1']){
    const error=run('describe',{model}).error;
    assert.equal(error.code,'WRONG_MODEL');
    assert.deepEqual(error.allowed,[C.catalog.model]);
  }
  const result=run('export',C.create());
  assert.equal(result.status,'complete',result.error?.message);
  assert.equal(result.cached,true);
  assert.equal(result.views[0].rawSha256,plates[0].sha256);
  const missing=run('render',C.create({'scene.yawDeg':13}));
  assert.equal(missing.error.code,'MISSING_STOCK');
  assert.match(missing.error.message,/RENDERER\.md/);
  assert.equal(fs.existsSync(path.join(studio,'.work')),false);
});
