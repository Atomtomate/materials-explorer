'use strict';
// A matching role ID links rooms. Ownership and ratings come solely from this stage.
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {room}=require('../../model.js');
const page=pathToFileURL(path.resolve(__dirname,'../index.html')).href;
const fields=['edition','id','ids','q','group','part','status','minImportance','maxDetail','underTarget','offset','limit'];

const versions={atelier:'nocturne.room-print@1',observatory:'nocturne.observatory@1'};
const hash=s=>createHash('sha256').update(s).digest('hex');
function create(data,frames,edition='atelier',manifest){
  if(!data)return null;
  assert(Object.hasOwn(versions,edition));
  const name=edition==='atelier'?'Atelier':'Observatory';
  const {version,rows,identity,geometrySHA256,items}=data;
  assert.equal(version,'nocturne.'+edition+'-inventory@1');
  assert.equal(identity.scene,room.id);
  for(const key of [geometrySHA256,identity.inputs,identity.stageSHA256])assert.match(key,/^[a-f0-9]{64}$/);
  assert(Number.isSafeInteger(identity.pieces)&&identity.pieces>0);
  assert.equal(geometrySHA256,identity.geometrySHA256,'Different '+name+' picker and table');
  if(frames)assert.deepEqual(identity,{scene:frames.scene,inputs:frames.inputs,stageSHA256:frames.stageSHA256,
    geometrySHA256:frames.fixed.geometrySHA256,pieces:frames.fixed.pieces},'Different '+name+' prints and table');
  if(manifest){
    assert.equal(manifest.version,version);
    assert.deepEqual(manifest.identity,identity);
    assert.deepEqual([manifest.families,manifest.objects],[rows.length,items.length]);
    assert.deepEqual([manifest.picker.width,manifest.picker.height],[data.width,data.height]);
    if(manifest.print){
      assert.equal(manifest.print.version,versions[edition]);
      assert.deepEqual([manifest.print.width,manifest.print.height],[2*data.width,2*data.height]);
    }
    if(frames){
      assert.equal(frames.version,versions[edition]);
      assert.deepEqual([frames.width,frames.height],[2*data.width,2*data.height]);
      assert.equal(hash(JSON.stringify(frames.sources)),identity.inputs);
      assert.equal(hash(JSON.stringify(frames)),manifest.indexSHA256,'Different '+name+' print index');
    }
  }

  const byID=new Map(rows.map(r=>[r.id,r]));
  const owners=new Map(items.map(o=>[o.name,o.owner]));
  const names=new Set();
  assert(rows.length&&items.length);
  assert.equal(byID.size,rows.length,'Duplicate '+name+' item');
  assert.equal(owners.size,items.length,'Duplicate '+name+' part');
  for(const r of rows){
    assert.equal(r.objects,r.parts.length,r.id);
    for(const name of r.parts){
      assert(!names.has(name)&&owners.get(name)===r.id,'Invalid owner for '+name);
      names.add(name);
    }
    for(const name of r.sharedWith)
      assert(owners.has(name)&&owners.get(name)!==r.id,'Invalid shared surface '+name);
    if(r.status==='Shared')assert(!r.parts.length&&r.sharedWith.length,r.id);
    if(r.status==='Absent')assert(!r.parts.length&&!r.sharedWith.length,r.id);
    for(const n of [r.importance,r.detail,r.target])
      assert(r.status==='Absent'?n===null:Number.isInteger(n)&&n>=1&&n<=5,r.id);
  }
  assert.equal(names.size,items.length,'Unassigned '+name+' part');

  const groups=[...new Set(rows.map(r=>r.group))];
  const statuses=[...new Set(rows.map(r=>r.status))];
  const count=status=>rows.filter(r=>r.status===status).length;
  const base={edition,geometrySHA256,provisional:true};
  const url=page+'#edition='+edition;
  const index=()=>({...base,version,stageSHA256:identity.stageSHA256,inputs:identity.inputs,pieces:identity.pieces,
    ...(manifest?.indexSHA256?{indexSHA256:manifest.indexSHA256}:{}),url,fields:[...fields],
    groups:[...groups],statuses:[...statuses],count:{rows:rows.length,parts:items.length,groups:groups.length,
      effects:count('Effect'),absent:count('Absent'),shared:count('Shared')},
    use:'Pass objects:{edition:"'+edition+'"} to browse this stage. Add id for evidence and exact parts.',
    filters:'part matches the owner. status matches the stage table. Scores are provisional. Absent rows have no scores.'});
  function summary(row,inspect=false){
    const {id,group,name,status,objects,importance,detail,target,role,evidence,source}=row;
    return {id,group,name,status,objects,importance,detail,target,
      url:page+'#item='+encodeURIComponent(id)+'&edition='+edition,
      ...(inspect?{role,evidence,source,parts:[...row.parts],sharedWith:[...row.sharedWith]}:{})};
  }
  return {index,fields,base,url,summary,rows,groups,statuses,get:id=>byID.get(id)};
}

module.exports={create};
