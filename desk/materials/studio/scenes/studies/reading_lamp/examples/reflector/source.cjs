'use strict';
// Stable input manifests for the successive generations of native tests.
// Normalize line endings as pathlib.Path.read_text does on all systems.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const parts=path.join(__dirname,'parts');
const hash=v=>createHash('sha256').update(v).digest('hex');
const core='study bowl bulb finish turn'.split(' ');
const cap=[...core,...'__init__ dome tooling source outer models'.split(' ')];
const continued=[...cap,...'ablation blank meridian scoop milk hand planish spin'.split(' ')];
const turned=[...continued,...'aperture drawn sheet glaze turning'.split(' ')];
const convex=[...turned,...'camber edge press'.split(' ')];
const polished=[...convex,'pearl','polish'];
const treated=[...polished,'cloth','dressed'];
const sets={opal:core,cap,continued,turned,convex,polished,treated};
const known={
  treated:'9843be82aea5172f8d362a851d75f467446c24810a83b3dbb0adf5e8e2cda34d',
  polished:'3096257bedd76873bb873c379d411ea8a6d60295ada5ad9f7784a9b1f2542e7f',
  convex:'a848bb2bff333f9cfc352d43517f031ebd45aa093848eaa885f49e2979fcdf00',
  turned:'8e72f14951e84d2b6cd9f72a5ef9a78f8a13eaefb126af6a5bdbca70ef860683',
  continued:'b74afab727feb829de13a187dfc51d377240cf05037e58b8780098d8c7108f50',
  opal:'af87aba45e4cc37f00463b8816f3c231f16bbb76771f9bfa5bfb94c72d774bb5',
  cap:'deaf8c562c0337ee2e911cbde947e9a44f6d3fb16d5021cdd34db342fc6a51a4'
};
const names=input=>input.map(f=>f+'.py').sort();

function manifest(dir,input){
  const files={};
  for(const name of input.slice().sort()){
    assert(/^[a-z_]+\.py$/.test(name),name);
    files[name]=hash(fs.readFileSync(path.join(dir,name),'utf8').replace(/\r\n?/g,'\n'));
  }
  const lines=Object.entries(files).map(([k,v])=>v+'  '+k+'\n').join('');
  return {files,sha256:hash(lines)};
}

function check(record){
  const inputs=Object.keys(record.files).sort();
  const id=Object.keys(sets).find(k=>JSON.stringify(names(sets[k]))===JSON.stringify(inputs));
  assert(id,inputs.join(', '));
  const signature=manifest(parts,inputs);
  assert.deepEqual(signature.files,record.files);
  assert.equal(signature.sha256,record.sha256);
  if(id in known)assert.equal(signature.sha256,known[id]);
  return id;
}

function report(){
  for(const [id,f] of Object.entries(sets)){
    if(!fs.existsSync(path.join(parts,f.at(-1)+'.py'))&&!(id in known))continue;
    const record=manifest(parts,names(f));
    check(record);
    console.log(id,f.length,record.sha256);
  }
}
module.exports={hash,manifest,names,sets,check};
if(require.main===module)report();
