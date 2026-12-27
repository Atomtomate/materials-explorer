'use strict';
// A single frozen adaptation of the room and object studies. All proof
// exposures reopen it. Staging never changes its parent or an object study.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const M=require('../model.js');
const S=require('../trial/stage.cjs');
const {digest,hash,pathFor,write}=S;
const worker=(dir,queue)=>S.worker(dir,queue,'scenes.chamber.render');
function local(){
  const files=fs.readdirSync(__dirname).filter(k=>k.endsWith('.py')).sort();
  const inputs=files.map(k=>[k,path.join(__dirname,k)]);
  inputs.push(['cycles_device.py',path.resolve(__dirname,'../../cycles_device.py')]);
  return Object.fromEntries(inputs.map(([key,p])=>[key,hash(fs.readFileSync(p,'utf8').replace(/\r\n/g,'\n'))]));
}
function prepare(label,parent){
  const dir=pathFor(label);
  const base=S.get(parent);
  assert(!base.record.sources.chamber,'Pass the original atelier as the parent');
  const stage=path.join(dir,'Room.blend'),file=path.join(dir,'Room.json');
  assert(!fs.existsSync(file)&&!fs.existsSync(stage),'Choose an unused stage name');
  const revision=require('../edition/runner.cjs').planFor(M.create(),{only:['star-glass']}).sources;
  assert.equal(base.record.sources.material.original,revision.original);
  const sources={...base.record.sources,chamber:{
    parent:base.record.inputs,stageSHA256:base.record.stageSHA256,
    glass:revision.revisions['star-glass'],cinzel:revision.cinzel,files:local()
  }};
  fs.mkdirSync(dir,{recursive:true});
  const copy=S.snapshot(dir,{material:revision});
  const job={stage,inputs:digest(sources),width:1664,samples:36,freeze:true,subjects:copy.subjects,
    parent:{stage:base.stage,inputs:base.record.inputs}};
  function verify(){
    copy.verify();
    assert.deepEqual(local(),sources.chamber.files,'Room code changed during staging');
    assert.equal(hash(fs.readFileSync(base.stage)),sources.chamber.stageSHA256);
  }
  return {dir,stage,file,sources,job,verify};
}
function freeze(label,parent){
  const {dir,stage,file,sources,job,verify}=prepare(label,parent);
  const [report]=worker(dir,[job]);
  verify();
  const record={version:'nocturne.room-stage@1',scene:M.room.id,inputs:job.inputs,sources,
    stageSHA256:hash(fs.readFileSync(stage)),...report};
  write(file,record);
  console.log('Locked chamber',report.fixed.pieces,report.fixed.vertices,report.fixed.geometrySHA256,
    'with',report.packed.length,'packed maps. File size',fs.statSync(stage).size);
}
function get(label){
  const ref=S.get(label);
  assert.deepEqual(local(),ref.record.sources.chamber?.files,'Different chamber code. Freeze a new study.');
  return ref;
}
module.exports={...S,get,prepare,freeze,worker,local};
if(require.main===module){
  const [cmd,label,parent]=process.argv.slice(2);
  if(cmd==='freeze')freeze(label,parent);
  else if(cmd==='inspect')console.log(get(label).record.fixed);
  else throw Error('Choose freeze NAME PARENT or inspect NAME');
}
