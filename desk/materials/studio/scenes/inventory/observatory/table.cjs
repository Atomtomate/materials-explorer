'use strict';
const assert=require('node:assert/strict');
const assignments=require('../assignments.json');
const {groups,shared,effects,absent}=require('./catalog.cjs');

// The packed atlas, lamp and transit have their own identities. The current
// review state and scores of the standalone studies do not describe this room.
const rules=new Map(Object.entries(assignments).map(([study,paths])=>[study,
  [...paths].sort((a,b)=>b.prefix.length-a.prefix.length)]));
const identity=o=>o.pieceId||o.partId||o.jointId||o.componentId;
const family=name=>name.replace(/\.\d{3,}$/,'');
const key=(group,name)=>group+'/'+name;
function localName(o){
  // The three pilot lights have distinct light data names. In other groups
  // a Blender number distinguishes copies of a family, not a different role.
  if(o.type==='LIGHT')return o.lightData;
  const name=family(o.name);
  if(o.group==='Cobalt press'&&name==='Throat')return name+' · '+o.materials[0];
  return name;
}
function describe(nodes){
  const kinds=new Map();
  for(const item of nodes){
    const name=item.study?item.name:localName(item)+(item.light?' ('+item.light+')':'');
    const info=kinds.get(name)||{count:0,splines:0};
    info.count++;
    info.splines+=item.splines||0;
    kinds.set(name,info);
  }
  return [...kinds].map(([name,{count,splines}])=>
    name+(count>1?' × '+count:'')+(splines>count?' ('+splines+' splines)':'')).join(' · ');
}

function tables(items){
  const rows=new Map(),aliases=new Map(),native=new Map(),studyParts=new Map();
  const owners=new Map(),used=new Set();
  function add(id,group,name,status,scores,role,source,evidence='',links=[]){
    assert(!rows.has(id),'Duplicate Observatory role '+id);
    assert(name&&role&&group&&(source||status==='Absent'),id);
    if(status!=='Absent')assert(scores.length===3&&scores.every(n=>Number.isInteger(n)&&n>=1&&n<=5),id);
    rows.set(id,{id,group,name,status,scores,role,source,evidence,links,nodes:[]});
  }
  for(const [group,source,status,entries] of groups){
    for(const [names,id,name,scores,role] of entries){
      const [links,note]=shared[id]||[];
      add(id,group,name,status,scores,role,source,note,links);
      if(names)for(const alias of names.split('|')){
        const k=key(group,alias);
        assert(alias&&!aliases.has(k),'Repeated family '+k);
        aliases.set(k,id);
      }
    }
  }
  for(const id of Object.keys(shared))assert(rows.has(id),'Unknown shared role '+id);
  for(const [group,id,name,scores,role,source,note,links] of effects)
    add(id,group,name,'Effect',scores,role,source,note,links);
  for(const [group,id,name,role,note] of absent)
    add(id,group,name,'Absent',['','',''],role,'',note);

  for(const o of items){
    assert(o.name&&!native.has(o.name),'Repeated or blank native name '+o.name);
    native.set(o.name,o);
    let id;
    if(o.study){
      const tag=identity(o),ref=o.study+':'+tag;
      assert(tag&&!studyParts.has(ref),'Invalid or duplicate study identity '+ref);
      const rule=rules.get(o.study)?.find(r=>r.prefix&&tag.startsWith(r.prefix));
      assert(rule,'Unmapped study identity '+ref);
      id=rule.id;
      studyParts.set(ref,o.name);
    }else{
      const k=key(o.group,localName(o));
      id=aliases.get(k);
      assert(id,'Unmapped Observatory part '+o.collection+' / '+o.name);
      used.add(k);
    }
    const row=rows.get(id);
    assert(row&&row.group===o.group,'Wrong owner for '+o.name+' in '+o.collection);
    row.nodes.push(o);
    owners.set(o.name,id);
  }
  for(const k of aliases.keys())assert(used.has(k),'Missing native family '+k);

  const families=[...rows.values()].map(row=>{
    const {id,group,name,status,scores,role,source,nodes,links}=row;
    const [importance,detail,target]=scores;
    const carriers=links.map(ref=>{
      const part=studyParts.get(ref)||ref;
      assert(native.has(part)&&owners.get(part)!==id,'Invalid carrier for '+id+' / '+ref);
      return part;
    });
    assert.equal(new Set(carriers).size,carriers.length,'Repeated carrier for '+id);
    if(status==='Shared')assert(carriers.length,'Missing surface for '+id);
    if(status==='Absent')assert(!carriers.length,id);
    if(['Shared','Effect','Absent'].includes(status))assert.equal(nodes.length,0,id);
    else assert(nodes.length,'Missing Observatory role '+id);
    const evidence=[describe(nodes),row.evidence].filter(Boolean).join('. ');
    assert(evidence,'Unsubstantiated Observatory role '+id);
    return {id,group,name,status,objects:nodes.length,importance,detail,target,role,evidence,
      sharedWith:JSON.stringify(carriers),source};
  });
  assert.equal(families.reduce((sum,row)=>sum+row.objects,0),items.length);

  // The component lives on the root and a joint on its intermediate control.
  // Keep the native order because the captured ray map indexes these objects.
  const parts=items.map(o=>{
    const id=owners.get(o.name);
    let root=o,joint=o.jointId;
    const visited=new Set();
    while(root.parent){
      assert(!visited.has(root.name),'Parent cycle at '+root.name);
      visited.add(root.name);
      root=native.get(root.parent);
      assert(root&&root.study===o.study,'Broken hierarchy for '+o.name);
      joint ||= root.jointId;
    }
    if(o.study)assert.equal(owners.get(root.name),o.study,'Wrong assembly for '+o.name);
    return {name:o.name,id,item:rows.get(id).name,collection:o.collection,type:o.type,
      phase:o.afterStage?'Rig':'Packed',light:o.light||'',lightData:o.lightData||'',
      splines:o.splines||'',materials:JSON.stringify(o.materials),
      parent:o.parent||'',componentId:root.componentId||'',pieceId:o.pieceId||'',partId:o.partId||'',
      jointId:joint||'',slotId:o.slotId||''};
  });
  return {families,parts};
}
module.exports=tables;
