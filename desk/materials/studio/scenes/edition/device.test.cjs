'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const os=require('node:os');
const path=require('node:path');
const test=require('node:test');
const cycles=require('../../composer/cycles.cjs');
const D=require('./device.cjs');
const gpu={backend:'CUDA',name:'Test card',...D.drivers()};
const cpu={...gpu,backend:'CPU',name:'CPU'};
const event='CYCLES_DEVICE {"backend":"CUDA","device":"Test card"}';

test('AUTO pins a real card and launch accepts precisely one matching render event',t=>{
  t.mock.method(cycles,'direct',()=>({backend:'CUDA',device:gpu.name}));
  assert.deepEqual(D.select(),gpu);
  const env={NOCTURNE_DEVICE:'AUTO',CABINET_CUDA:'1'};
  assert.deepEqual(D.flags(env,gpu),cycles.launch);
  assert.deepEqual(env,{NOCTURNE_DEVICE:'CUDA'});
  D.confirm('before\r\n'+event+'\r\nafter',gpu);
  for(const output of ['missing',event+'\n'+event,event.replace('Test card','Other'),
    event.replace('CUDA','OPTIX'),'CYCLES_DEVICE broken'])
    assert.throws(()=>D.confirm(output,gpu));
  D.confirm('CYCLES_DEVICE {"backend":"CPU","device":"CPU"}',cpu);
  assert.throws(()=>D.confirm(event,cpu));
  assert.deepEqual(D.flags({},undefined),['-B','-u']);
});

test('a swallowed device callback failure or an interrupted queue invalidates the image',()=>{
  const trace='Traceback (most recent call last):\r\n  File "C:\\Studio\\cycles_device.py", line 124, in _begin\r\nPermissionError: render.lock';
  assert.throws(()=>D.confirm(event,gpu,trace),/handler failed/);
  assert.throws(()=>D.confirm(event+'\n'+trace,gpu),/handler failed/);
  D.confirm(event,gpu,trace.replace('cycles_device.py','other.py'));
  const waiting=event+'\nCYCLES_SLOT Waiting for another Explorer render\n';
  assert.throws(()=>D.confirm(waiting,gpu),/queue acquisition/);
  D.confirm(waiting+'CYCLES_SLOT Acquired after 6.2 s',gpu);
});

test('preserve hardware evidence, including helper and launcher fingerprints',()=>{
  const body={frame:'0615-off',sourceSHA256:'a'.repeat(64),rgbSHA256:'f'.repeat(64)};
  const tagged=D.seal(body,gpu);
  assert.deepEqual(D.payload(tagged),body);
  D.same(undefined,undefined);
  D.same(gpu,structuredClone(gpu));
  for(const bad of [undefined,null,{},cpu,{...gpu,name:'A different card'},
    {...gpu,helperSHA256:'1'.repeat(64)},{...gpu,launcherSHA256:'2'.repeat(64)}]){
    assert.throws(()=>D.same(gpu,bad));
    assert.throws(()=>D.verifyReport({...tagged,device:bad}));
  }
  assert.throws(()=>D.current({...gpu,helperSHA256:'0'.repeat(64)}));
  assert.throws(()=>D.required({sources:{runner:'0'.repeat(64)}}));
  assert.throws(()=>D.verifyReport({...tagged,frame:'0000-on'}));
});

test('switching hardware preserves every prior artifact before replacing normalized paths',t=>{
  const dir=fs.mkdtempSync(path.join(os.tmpdir(),'edition-history-'));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const prefix=path.join(dir,'0615-off'),files=['.png','.webp','.json'];
  for(const ext of files)fs.writeFileSync(prefix+ext,ext==='.json'?'{"frame":"0615-off"}':ext);
  D.protect(prefix,files,gpu);
  D.protect(prefix,files,gpu);
  const history=path.join(dir,'history'),old=fs.readdirSync(history);
  assert.equal(old.length,files.length);
  for(const name of old)assert.deepEqual(fs.readFileSync(path.join(history,name)),fs.readFileSync(prefix+path.extname(name)));
  fs.writeFileSync(prefix+'.json',JSON.stringify({device:gpu}));
  D.protect(prefix,files,gpu);
  assert.deepEqual(fs.readdirSync(history),old);
  D.protect(prefix,files,cpu);
  assert.equal(fs.readdirSync(history).length,2*files.length);
});
