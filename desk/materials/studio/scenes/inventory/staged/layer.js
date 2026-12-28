// Adapt the optional packed room to the inventory picker. An ID connects two
// roles, never their coordinates, component names, reviews or optical studies.
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory;
  else root.StarGlassAtelierLayer=factory;
})(globalThis,function(room,register,edition){
  'use strict';
  if(edition===undefined)edition='atelier';
  const title=edition==='atelier'?'Atelier':edition==='observatory'?'Observatory':null;
  if(!title||room?.version!=='nocturne.'+edition+'-inventory@1')return null;
  const rows=room.rows.map(row=>{
    const anchor=register.get(row.id)?.study;
    // Keep long component lists in Inspect parts. A Study tag records the
    // origin of a build, never a visual assessment of this room.
    const count=row.objects+(row.objects===1?' native part':' native parts');
    let reason=row.evidence;
    if(row.status==='Study'&&!row.sharedWith.length)reason=count+' from the design packed with '+title+'.';
    else if(row.evidence.length>125&&row.objects)reason=count+' in '+title+'.';
    return {...row,anchor,primary:anchor===row.id,quantity:row.objects,reason};
  });
  const byId=new Map(rows.map(r=>[r.id,r]));
  const byName=new Map(room.items.map(n=>[n.name,n]));
  const shared=new Map(rows.filter(r=>r.sharedWith.length).map(r=>[r.id,{
    parts:[...r.parts,...r.sharedWith],note:r.evidence
  }]));
  const groups=[...new Set(rows.map(r=>r.group))];
  const assemblies=new Map(rows.filter(r=>r.primary).map(r=>[r.id,
    rows.filter(child=>child.anchor===r.id).flatMap(child=>child.parts)]));
  // Use the surface sample of a real member of the role under this camera.
  function marker(id){
    const row=byId.get(id);
    if(!row)return;
    for(const names of [row.parts,assemblies.get(id)||[]]){
      const best=names.map(name=>byName.get(name)).sort((a,b)=>b.visible-a.visible)[0];
      if(best?.sample)return best.sample;
    }
  }
  function csv(mode,entries){
    const parts=mode==='parts';
    const columns=parts?
      'name,id,item,collection,type,phase,light,lightData,splines,materials,parent,componentId,pieceId,partId,jointId,slotId':
      'id,group,name,status,objects,importance,detail,target,role,evidence,sharedWith,source';
    const fields=columns.split(',');
    const cell=x=>'"'+String(Array.isArray(x)?JSON.stringify(x):x??'').replaceAll('"','""')+'"';
    return [fields.map(cell).join(','),...entries.map(({node,row})=>{
      const record=parts?{...node,id:row.id,item:row.name,splines:node.splines||''}:row;
      return fields.map(key=>cell(record[key])).join(',');
    })].join('\r\n')+'\r\n';
  }
  return {
    ...room,rows,groups,marker,csv,revised:false,edition,title,folder:edition==='atelier'?'staged':'observatory',
    get:id=>byId.get(id),node:name=>byName.get(name),
    owning:name=>byId.get(byName.get(name)?.owner),
    parts:row=>row.parts,shared:row=>shared.get(row.id)||null,
    assembly:row=>assemblies.get(row.id)||row.parts,
    pick:(x,y)=>byName.get(room.pick(x,y))
  };
});
