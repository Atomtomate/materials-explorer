// Originals stay immutable. Only an independently accepted review can change the
// verified detail shown in the register, agent responses or exported tables.
(function(root,factory){
  if(typeof module==='object'&&module.exports)
    module.exports=factory(require('./objects.json'),require('./reviews.json'));
  else root.StarGlassRegister=factory(root.StarGlassData.rows,root.StarGlassData.reviews);
})(globalThis,(original,reviews)=>{
  'use strict';
  function freeze(o){
    if(o&&typeof o==='object'&&!Object.isFrozen(o)) {
      Object.values(o).forEach(freeze);
      Object.freeze(o);
    }
    return o;
  }
  const studies=new Map(reviews.studies.map(s=>[s.id,s]));
  const assignments=new Map();
  for(const study of studies.values()){
    const root=original.find(row=>row.id===study.id);
    if(!root)throw Error('Missing study subject '+study.id);
    for(const row of original){
      const inScope=study.id==='reading-lamp' ? row.source===root.source : row.group===root.group;
      if(inScope){
        if(assignments.has(row.id))throw Error('Duplicate study assignment '+row.id);
        assignments.set(row.id,study);
      }
    }
    for(const id of Object.keys(study.findings||{})){
      if(assignments.get(id)!==study||id===study.id)throw Error('Outside the review scope '+id);
    }
  }
  const rows=original.map(row=>{
    const s=assignments.get(row.id);
    const primary=s?.id===row.id;
    const inspected=primary?s:s?.findings?.[row.id];
    const accepted=s?.status==='Accepted';
    const proof=accepted&&inspected;
    // Reviewing the lamp head need not send a sound pivot back for revision.
    const status=!inspected?'Original':!primary&&s.status==='Revise'&&!inspected.revise?'Review':s.status;
    const draftDetail=accepted?undefined:inspected?.score;
    if(draftDetail!==undefined&&(!Number.isInteger(draftDetail)||draftDetail<1||draftDetail>5))
      throw Error('Invalid draft detail for '+row.id);
    const verified=proof?proof.score:row.detail;
    if(!Number.isInteger(verified)||verified<1||verified>5)throw Error('Invalid score for '+row.id);
    const revisedIdentity=proof&&!primary?proof.revisedIdentity:undefined;
    if(revisedIdentity!==undefined&&(!revisedIdentity||Object.keys(revisedIdentity).length!==2||
        ['name','role'].some(k=>typeof revisedIdentity[k]!=='string'||!revisedIdentity[k].trim())))
      throw Error('Invalid revised identity for '+row.id);
    return {...row,verified,primary,status,...(draftDetail===undefined?{}:{draftDetail}),
      ...(revisedIdentity?{revisedIdentity}:{}),
      userVisual:primary?s.userVisual??null:null,reviewVisual:primary?s.reviewVisual??null:null,
      study:s?.id||null,studyPath:accepted?'studies/'+s.path+'/index.html':null,
      reason:inspected?.assessment||row.evidence};
  });
  const byID=new Map(rows.map(r=>[r.id,r]));
  const parts=new Map();
  for(const r of rows)for(const name of r.parts){
    if(parts.has(name))throw Error('Part counted twice '+name);
    parts.set(name,r);
  }
  const groups=[...new Set(rows.map(r=>r.group))];
  const count={rows:rows.length,parts:parts.size,groups:groups.length,
    effects:rows.filter(r=>!r.parts.length).length,accepted:reviews.studies.filter(s=>s.status==='Accepted').length};
  const get=id=>byID.get(id);
  const owning=name=>parts.get(name);
  const identity=(row,source)=>source?.revised&&row.revisedIdentity||row;
  function csv(headers,entries){
    const escape=value=>{
      const s=String(value??'');
      return '"'+(/^[\t\r=+@-]/.test(s)?"'":'')+s.replaceAll('"','""')+'"';
    };
    return [headers,...entries].map(row=>row.map(escape).join(',')).join('\r\n')+'\r\n';
  }
  function exportRows(data){
    return csv(['ID','Group','Object','Original quantity','Importance','Original detail','Verified detail','Target',
      'Review','Role','Original construction','Latest assessment','Original source','Original native objects',
      'User visual score /10','Approximate','Feedback date','Independent visual review /10','Design methods','Draft detail /5'],
      data.map(r=>[r.id,r.group,r.name,r.quantity,r.importance,r.detail,r.verified,r.target,
        r.status,r.role,r.evidence,r.reason,r.source,r.parts.length,
        r.userVisual?.score,r.userVisual?.approximate,r.userVisual?.date,r.reviewVisual?.score,
        r.primary?studies.get(r.id).methods?.map(m=>m.id).join(' '):'',r.draftDetail]));
  }
  function exportParts(items,source){
    const revised=source?.revised;
    return csv(['Blender name','Type','Material','ID','Object','Group','Importance','Original detail','Verified detail of item',
      'Target','Front samples in '+(revised?'reviewed room':'original'),'Original source',
      ...(revised?['Study','Component','Part','Piece','Joint','Slot','Parent']:[])],
      items.map(n=>{
        const r=source?source.owning(n.name):owning(n.name);
        return [n.name,n.type,n.material,r.id,identity(r,source).name,r.group,r.importance,r.detail,r.verified,
          r.target,n.visible,r.source,...(revised?[n.study,n.componentId,n.partId,n.pieceId,n.jointId,n.slotId,n.parent]:[])];
      }));
  }
  return freeze({rows,groups,reviews,count,get,owning,identity,study:id=>studies.get(id),exportRows,exportParts});
});
