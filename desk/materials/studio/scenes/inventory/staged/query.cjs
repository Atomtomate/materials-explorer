'use strict';
// A matching role ID links rooms. Ownership and ratings come solely from this stage.
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {room}=require('../../model.js');
const page=pathToFileURL(path.resolve(__dirname,'../index.html')).href;
const fields=['edition','id','ids','q','group','part','status','minImportance','maxDetail','underTarget','offset','limit'];

function create(data,frames){
  if(!data)return null;
  const {version,rows,identity,geometrySHA256,items}=data;
  assert.equal(version,'nocturne.atelier-inventory@1');
  assert.equal(identity.scene,room.id);
  assert.match(geometrySHA256,/^[a-f0-9]{64}$/);
  assert.equal(geometrySHA256,identity.geometrySHA256,'Different Atelier picker and table');
  if(frames)assert.deepEqual(identity,{scene:frames.scene,inputs:frames.inputs,stageSHA256:frames.stageSHA256,
    geometrySHA256:frames.fixed.geometrySHA256,pieces:frames.fixed.pieces},'Different Atelier prints and table');

  const byID=new Map(rows.map(r=>[r.id,r]));
  const owners=new Map(items.map(o=>[o.name,o.owner]));
  const names=new Set();
  assert.equal(byID.size,rows.length,'Duplicate Atelier item');
  assert.equal(owners.size,items.length,'Duplicate Atelier part');
  for(const r of rows){
    assert.equal(r.objects,r.parts.length,r.id);
    for(const name of r.parts){
      assert(!names.has(name)&&owners.get(name)===r.id,'Invalid Atelier owner for '+name);
      names.add(name);
    }
    for(const name of r.sharedWith)
      assert(owners.has(name)&&owners.get(name)!==r.id,'Invalid shared Atelier surface '+name);
    if(r.status==='Shared')assert(!r.parts.length&&r.sharedWith.length,r.id);
    if(r.status==='Absent')assert(!r.parts.length&&!r.sharedWith.length,r.id);
    for(const n of [r.importance,r.detail,r.target])
      assert(r.status==='Absent'?n===null:Number.isInteger(n)&&n>=1&&n<=5,r.id);
  }
  assert.equal(names.size,items.length,'Unassigned Atelier part');

  const groups=[...new Set(rows.map(r=>r.group))];
  const statuses=[...new Set(rows.map(r=>r.status))];
  const count=status=>rows.filter(r=>r.status===status).length;
  const base={edition:'atelier',geometrySHA256,provisional:true};
  const url=page+'#edition=atelier';
  const index=()=>({...base,version,stageSHA256:identity.stageSHA256,url,fields:[...fields],
    groups:[...groups],statuses:[...statuses],count:{rows:rows.length,parts:items.length,groups:groups.length,
      effects:count('Effect'),absent:count('Absent'),shared:count('Shared')},
    use:'Pass objects:{edition:"atelier"} to browse this stage. Add id for evidence and exact parts.',
    filters:'part matches the owner. status matches the stage table. Scores are provisional. Absent rows have no scores.'});
  function summary(row,inspect=false){
    const {id,group,name,status,objects,importance,detail,target,role,evidence,source}=row;
    return {id,group,name,status,objects,importance,detail,target,
      url:page+'#item='+encodeURIComponent(id)+'&edition=atelier',
      ...(inspect?{role,evidence,source,parts:[...row.parts],sharedWith:[...row.sharedWith]}:{})};
  }
  return {index,fields,base,url,summary,rows,groups,statuses,get:id=>byID.get(id)};
}

module.exports={create};
