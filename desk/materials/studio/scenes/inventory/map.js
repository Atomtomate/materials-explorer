// Connect a native surface to a design entry. A study can rename and rebuild
// a part. Its stable piece identity survives Blender's numeric name suffixes.
(function(root,factory){
  if(typeof module==='object'&&module.exports)module.exports=factory;
  else root.StarGlassMap=factory;
})(globalThis,function map(register,picker,assignments){
  'use strict';
  const revised=!!assignments;
  const byName=new Map(),members=new Map(),byItem=new Map();
  const indexed=Object.fromEntries(Object.entries(assignments||{}).map(([study,paths])=>[study,
    [...paths].sort((a,b)=>b.prefix.length-a.prefix.length)]));
  const links=new Set();
  for(const row of register.rows)members.set(row.id,[]);
  for(const item of picker.items){
    if(byName.has(item.name))throw Error('Repeated object name '+item.name);
    byName.set(item.name,item);
    let row;
    if(item.study){
      const key=item.pieceId||item.partId||item.jointId||item.componentId;
      const link=indexed[item.study]?.find(match=>match.prefix&&key?.startsWith(match.prefix));
      if(!link)throw Error('Missing association for '+item.study+' / '+key);
      if(links.has(item.study+'/'+key))throw Error('Repeated study identity '+key);
      links.add(item.study+'/'+key);
      row=register.get(link.id);
      if(row?.study!==item.study)throw Error('Incorrect study for '+item.name);
    }else{
      row=register.owning(revised?item.originalName:item.name);
    }
    if(!row||row.group!==item.group)throw Error('Missing item in '+item.group+' / '+item.name);
    members.get(row.id).push(item.name);
    byItem.set(item.name,row);
  }
  for(const [id,parts] of members)members.set(id,Object.freeze(parts));
  // A shared engraving or lining stays individually inspectable. The carrier
  // belongs to its own row and still appears just once in the parts table.
  const surfaces=new Map();
  function onSurface(id,ids,note,includeOwn=false){
    if(!revised||(!includeOwn&&members.get(id)?.length))return;
    const row=register.get(id);
    if(!row)return;
    const names=picker.items.filter(n=>n.study===row.study&&ids.includes(n.partId)).map(n=>n.name);
    if(names.length!==ids.length)throw Error('Missing or ambiguous surface for '+id);
    if(includeOwn)names.push(...members.get(id));
    surfaces.set(id,Object.freeze({parts:Object.freeze(names),note}));
  }
  onSurface('lamp-lining',['shade'],'The enamel shares the spun shade’s inner surface.');
  onSurface('lamp-beads',['shade','socket'],'The rolled beads are part of the shade and socket profiles.');
  // The earlier atlas had only one page block per side. In the later binding
  // the lifted leaves have their own rims, separate from the lower block.
  const lifted=picker.items.some(n=>n.study==='atlas'&&n.partId?.startsWith('leaves.'));
  const blocks=['edges.left','edges.right'];
  if(lifted)blocks.push('leaves.left','leaves.right');
  // The cut now has its own tiny fibre meshes as well as the visible page
  // surfaces. Include both for highlighting, with one owner per native part.
  const fibres=picker.items.some(n=>n.study==='atlas'&&n.partId?.startsWith('fibres.'));
  onSurface('atlas-edges',blocks,fibres?'The page blocks carry the cut edges. Two separate meshes form the paper fibres on the printed leaves.':
    lifted?'The lower gatherings and the lifted leaves each carry their own cut edges.':
    'The cut edges are part of the gathered pages.',fibres);
  onSurface('atlas-stipple',['sheet.left','sheet.right'],'The revised engravings print background stars on both leaves.');
  onSurface('atlas-rules',['sheet.left','sheet.right'],'The borders are printed on both pages of the revised atlas.');
  for(const id of ['atlas-grid','atlas-triangulation','atlas-stars'])
    onSurface(id,['sheet.left'],'This detail is printed on the left page of the revised atlas. It shares the paper surface.');
  for(const id of ['atlas-galaxy','atlas-plate','atlas-notes'])
    onSurface(id,['sheet.right'],'This detail is printed on the right page of the revised atlas. It shares the paper surface.');
  const studyNames=new Map(register.reviews.studies.map(s=>[s.id,Object.freeze(
    register.rows.filter(row=>row.study===s.id).flatMap(row=>members.get(row.id)))]));
  return Object.freeze({
    revised,items:picker.items,geometrySHA256:picker.geometrySHA256,
    node:name=>byName.get(name),owning:name=>byItem.get(name),
    parts:row=>members.get(row.id),shared:row=>surfaces.get(row.id)||null,
    assembly:row=>studyNames.get(row.id)||members.get(row.id),
    pick:(x,y)=>byName.get(picker.pick(x,y)),
    segments:(names,callback)=>picker.segments(names,callback)
  });
});
