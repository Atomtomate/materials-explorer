'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const api=require('../../composer/operations.cjs');
const M=require('../model.js');
const {model}=M;
const spec=M.create('00:00');

function refused(method,params,code,path){
  assert.throws(()=>api.execute(method,params),error=>{
    const issue=api.issue(error);
    assert.equal(issue.code,code);
    assert.equal(issue.path,path);
    assert.ok(issue.message);
    return true;
  });
}

test('room documents use nested pointers while edits keep their literal field IDs',()=>{
  const {locks,...noLocks}=spec;
  const missing={...spec,mood:{time:'00:00'}};
  const invalid={...spec,mood:{time:'25:00',lamp:'auto'}};
  refused('validate',{spec:noLocks},'MISSING_FIELD','/locks');
  refused('validate',{spec:missing},'MISSING_FIELD','/mood/lamp');
  refused('validate',{spec:invalid},'INVALID_VALUE','/mood/time');
  refused('resolve',{spec:{...spec,mood:null}},'EXPECTED_OBJECT','/mood');
  refused('diff',{a:missing,b:spec},'MISSING_FIELD','/a/mood/lamp');
  refused('diff',{a:spec,b:invalid},'INVALID_VALUE','/b/mood/time');
  refused('patch',{spec:invalid,changes:{'mood.time':'12:00'}},'INVALID_VALUE','/mood/time');
  refused('patch',{model,changes:5},'EXPECTED_OBJECT','/changes');
  refused('new',{model,values:[]},'EXPECTED_OBJECT','/values');
  refused('new',{model,values:{'mood.lamp':'dim'}},'INVALID_VALUE','/values/mood.lamp');
  refused('patch',{spec,changes:{'mood.time':'08:00'}},'INVALID_VALUE','/changes/mood.time');
  const extra={'bad.name/~':1};
  refused('patch',{spec,changes:extra},'UNKNOWN_FIELD','/changes/bad.name~1~0');
  refused('validate',{spec:{...spec,...extra}},'UNKNOWN_FIELD','/bad.name~1~0');
  refused('validate',{spec:{...spec,mood:{...spec.mood,...extra}}},'UNKNOWN_FIELD','/mood/bad.name~1~0');
});

test('sweep orders both forms by catalog, preserves explicit list order and respects inherited locks',()=>{
  const sweep=axes=>api.execute('sweep',{spec,axes});
  const times=['12:00','00:00'],lamps=['off','on'];
  const expected=times.flatMap(time=>lamps.map(lamp=>M.create(time,lamp)));
  assert.deepEqual(sweep({'mood.time':times,'mood.lamp':lamps}),expected);
  assert.deepEqual(sweep({'mood.lamp':lamps,'mood.time':times}),expected);
  const all=sweep(['mood.lamp','mood.time']);
  assert.deepEqual(all,sweep(['mood.time','mood.lamp']));
  assert.equal(all.length,54);
  assert.equal(new Set(all.map(doc=>M.resolve(doc).frame)).size,36);
  refused('sweep',{spec:M.lock(spec,'mood.lamp',true),axes:['mood.time']},'LOCKED','/mood/lamp');
  refused('sweep',{spec,axes:['mood.lamp','mood.lamp']},'ARGUMENTS','/axes');
  refused('sweep',{spec,axes:{'mood.time':[]}},'INVALID_VALUE','/axes/mood.time');
  refused('sweep',{spec,axes:new Array(1)},'ARGUMENTS','/axes');
  refused('sweep',{spec,axes:{'mood.time':new Array(1)}},'INVALID_VALUE','/axes/mood.time');
});

test('the room and Studio CLIs agree on BOM files and repeated JSON keys',async t=>{
  const base=path.resolve(__dirname,'../../.work');
  fs.mkdirSync(base,{recursive:true});
  const dir=fs.mkdtempSync(path.join(base,'room-cli-'));
  t.after(()=>{
    assert.equal(path.dirname(dir),base);
    fs.rmSync(dir,{recursive:true,force:true});
  });
  const file=path.join(dir,'design.json');
  const studio=require.resolve('../../composer/cli.cjs'),room=require.resolve('../cli.cjs');
  const run=(cmd,args,input)=>spawnSync(process.execPath,[cmd,...args],{
    encoding:'utf8',input,windowsHide:true,timeout:30000,
    env:{...process.env,NOCTURNE_CACHE:path.join(dir,'cache'),NOCTURNE_PYTHON:path.join(dir,'disabled')}
  });
  const json=JSON.stringify(spec);
  const bom='\uFEFF'+json+'\r\n';
  fs.writeFileSync(file,bom);
  assert.deepEqual(JSON.parse(run(studio,['validate',file]).stdout),spec);
  assert.deepEqual(JSON.parse(run(room,['inspect',file]).stdout).spec,spec);
  assert.deepEqual(JSON.parse(run(room,['edit','-','mood.time=12:00'],bom).stdout),M.create('12:00'));
  const duplicate=json.replace('"auto"','"off","l\\u0061mp":"on"');
  fs.writeFileSync(file,duplicate);
  assert.equal(JSON.parse(run(studio,['validate',file]).stderr).error.code,'DUPLICATE_FIELD');
  for(const [args,input] of [[['inspect',file]],[['edit','-','mood.time=12:00'],duplicate],
                            [['lock','-','mood.time','on'],duplicate]]){
    const result=run(room,args,input);
    assert.equal(result.status,1);
    assert.match(result.stderr,/Duplicate JSON key lamp/);
  }
  assert.match(run(room,['inspect','-'],json.padEnd(4097)).stderr,/too large/);
  assert.match(run(room,['inspect','-'],JSON.stringify(duplicate)).stderr,/expected a record/);

  // Keep the native runner unavailable even if a future regression accepts these files.
  const {main}=require('../cli.cjs');
  const native=require.resolve('../trial/render.cjs'),exists=fs.existsSync;
  t.mock.method(fs,'existsSync',p=>p===native?false:exists(p));
  for(const command of ['check','render'])
    await assert.rejects(main([command,file]),e=>e.issue?.code==='DUPLICATE_FIELD');
  fs.writeFileSync(file,'{"document":'+duplicate+'}');
  await assert.rejects(main(['replay',file]),e=>e.issue?.code==='DUPLICATE_FIELD');
  fs.writeFileSync(file,'\uFEFF'+JSON.stringify({document:spec,evidence:'x'.repeat(4096)}));
  await assert.rejects(main(['replay',file]),/source checkout/);
});
