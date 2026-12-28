'use strict';
// Exercise the source checks in memory, without changing the saved study.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {root}=require('../store.cjs');
const {sources,verifySources}=require('./scene-review.cjs');
const read=file=>fs.readFileSync(path.resolve(root,'../../../output/nocturne/scene-trial',file));
const bytes=data=>Buffer.from(JSON.stringify(data,null,2)+'\n');
const native=read('native.json'),inputs=read('inputs.json'),live=sources();
const recorded=JSON.parse(inputs);
const changed=hash=>(hash[0]==='0'?'1':'0')+hash.slice(1);

test('the published trial matches its own source generation and the installed checkout',()=>{
  const original={trial:recorded.trial,runner:recorded.runner};
  const {historical,reports}=verifySources(native,inputs,live);
  assert.equal(verifySources(native,inputs,original).historical,historical);
  assert.equal(Object.keys(reports).length,6);
  if(historical){
    assert.throws(()=>verifySources(native,null,live),/read-only/);
    for(const report of Object.values(reports))assert(!Object.hasOwn(report,'backend'));
    // On a migrated checkout, neither half of the change is sufficient.
    if(live.runner!==original.runner){
      assert.throws(()=>verifySources(native,inputs,{...original,runner:live.runner}),/Unrecognized/);
      assert.throws(()=>verifySources(native,inputs,{...original,trial:live.trial}),/Unrecognized/);
    }
    assert.throws(()=>verifySources(Buffer.concat([native,Buffer.from(' ')]),inputs,live));
    assert.throws(()=>verifySources(native,Buffer.concat([inputs,Buffer.from(' ')]),live));
  }
});

test('changing any one source or mixing the two evidence records fails verification',()=>{
  for(const [name,hash] of Object.entries(live.trial)){
    const trial={...live.trial,[name]:changed(hash)};
    assert.throws(()=>verifySources(native,inputs,{...live,trial}),assert.AssertionError,name);
  }
  assert.throws(()=>verifySources(native,inputs,{...live,runner:changed(live.runner)}),assert.AssertionError);
  const mixed=structuredClone(recorded);
  mixed.trial['render.py']=changed(mixed.trial['render.py']);
  assert.throws(()=>verifySources(native,bytes(mixed),live),assert.AssertionError);
  const altered=JSON.parse(native);
  altered.records['window.py']=changed(altered.records['window.py']);
  assert.throws(()=>verifySources(bytes(altered),inputs,live),assert.AssertionError);
});

test('a current source record requires the same concrete backend and runner throughout',()=>{
  // Synthetic source metadata only. No historical image or report is relabelled.
  const expected=bytes(live);
  const sample=(first,second)=>bytes({records:live.trial,reports:{
    'native-window':{backend:first},'native-platform':{backend:second}
  }});
  for(const backend of ['CPU','CUDA']){
    const data=sample(backend,backend);
    assert.equal(verifySources(data,expected,live).historical,false);
    assert.equal(verifySources(data,null,live).historical,false);
    const mixed=bytes({...live,runner:changed(live.runner)});
    assert.throws(()=>verifySources(data,mixed,live),/runner changed/);
  }
  assert.throws(()=>verifySources(sample('AUTO','AUTO'),expected,live),/recorded Cycles backend/);
  assert.throws(()=>verifySources(sample(),expected,live),/recorded Cycles backend/);
  assert.throws(()=>verifySources(sample('CUDA','CPU'),expected,live),/changed backend/);
});
