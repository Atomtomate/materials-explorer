'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const {bench,byId}=require('../../concepts/library.js');
const {query}=require('../../concepts/agent.cjs');
const pairs=require('../../concepts/comparisons.js');
const {studies,references,future,sections,cases}=require('../../concepts/transport/guide.js');
const evidence=require('../../concepts/transport/evidence.js');
const {sets,repeats,verify}=require('../../concepts/transport/bench/measure.cjs');
const root=path.resolve(__dirname,'../../concepts/transport');
const sha=data=>createHash('sha256').update(data).digest('hex');
const read=f=>fs.readFileSync(path.resolve(root,f));

test('the bench catalogue resolves both sides and its open questions through the same records',()=>{
  const keys=Object.keys(studies);
  assert.deepEqual(keys,Object.keys(bench));
  assert.deepEqual(query({collection:'transport'}).items.map(x=>x.id),keys);
  const seen=new Set(), sources=new Set();
  for(const [id,s] of Object.entries(studies)){
    const c=byId.get(id);
    assert(c);
    assert.equal(c.study[1],'transport/index.html#study='+id);
    const [,subject,left,right,a,b]=bench[id];
    const pair=pairs[id];
    assert.equal(pair.subject,subject);
    assert.deepEqual(pair.labels,[left,right]);
    assert.deepEqual(pair.images,[a,b].map(k=>'transport/plates/'+k+'.webp'));
    assert.notEqual(a,b);
    [a,b,...(s.extra||[]).map(([k])=>k)].forEach(k=>seen.add(k));
    for(const text of ['title','kind','summary','change','held','result','limit','next','watch'])
      assert(s[text]?.length>4,id+' / '+text);
    assert(s.focus?.length===2&&s.focus.every(n=>n>0&&n<1));
    assert(s.links.length>=2&&s.links.every(x=>studies[x]&&x!==id));
    const details=query({id});
    assert.equal(details.study.href,'concepts/'+c.study[1]);
    assert.equal(details.research.result,s.result);
    assert.deepEqual([...new Set(s.cases)],s.cases);
    assert.equal(s.cases[0],s.field);
    if(fs.existsSync(path.join(root,'../../scenes/tide_gate/index.html'))){
      assert.deepEqual(details.research.fieldStudies,s.cases.map(key=>({
        id:key,title:cases[key].title,href:'scenes/tide_gate/index.html#'+cases[key].hash,note:cases[key].note
      })));
      assert.equal(details.research.field,details.research.fieldStudies[0].href);
    }else{
      assert.equal(details.research.fieldStudies,undefined);
      assert.equal(details.research.field,undefined);
    }
    assert.equal(details.research.notes,'concepts/transport/'+sections[s.section].file);
    assert.deepEqual(details.research.references,s.refs.map(k=>references[k]));
    assert.equal(details.research.open?.length||0,future.filter(t=>t.via===id).length);
    assert(read(sections[s.section].file).length>1000);
    for(const k of s.refs) sources.add(k);
  }
  for(const open of future) {
    assert(studies[open.via]&&open.trial.length>30&&open.question.endsWith('?'));
    if(open.application)assert(cases[open.application]);
    open.refs.forEach(k=>sources.add(k));
  }
  for(const k of sources) {
    const source=references[k];
    assert(source.title&&source.note,k);
    assert.equal(new URL(source.url).protocol,'https:');
  }
  assert.deepEqual([...seen].sort(),Object.keys(evidence.outputs).sort());
});

test('the stored readings, selected seeds, reference files and display derivatives agree',()=>{
  assert(verify(evidence));
  assert.deepEqual(Object.keys(evidence.frames).sort(),Object.values(sets).flat().sort());
  assert.deepEqual(Object.keys(evidence.again).sort(),[...repeats].sort());
  assert.notEqual(evidence.seed,evidence.repeatsSeed);
  assert.equal(evidence.size[0]*9,evidence.size[1]*16);
  for(const [name,expected] of Object.entries(evidence.sources)) {
    const bytes=read('bench/'+name);
    assert(sha(bytes)===expected||sha(bytes.toString('utf8').replaceAll('\r\n','\n'))===expected,name);
  }
  for(const [name,{sha256,bytes}] of Object.entries(evidence.outputs)) {
    const data=read('plates/'+name+'.webp');
    assert.equal(bytes,data.length);
    assert.equal(sha(data),sha256,name);
    assert.equal(data.toString('ascii',8,12),'WEBP');
  }
  for(const id of repeats) assert.notEqual(evidence.frames[id].files[id+'.exr'],evidence.second[id][id+'.exr']);
  const f=evidence.frames;
  assert.equal(f.release.parameters.blue,false);
  assert.equal(f.later.parameters.response[2],f.release.parameters.response[2]/8);
  assert(f.motes.parameters.scattering===f.forward.parameters.scattering);
  assert(evidence.spots.every(p=>p.repeat>0));
  for (const id of ['window','lowiron','water','opal','sink','veil']) {
    const p=f[id].parameters;
    const direct=p.pathMm.map(mm=>p.coefficient.map(v=>Math.exp(-mm*.001*v)));
    assert.deepEqual(direct,evidence.readings[id].direct);
  }
});
