// Generated from library/scenes/hosts.py by mechanism/extract_hosts.py.
// Requires the shared mesh.js decoder. One batch per slot or 16-bit index budget.
(function(root,data){
  'use strict';
  const common=typeof module==='object'&&module.exports;
  const mesh=common?require('./mesh.js'):root.InstrumentMesh;
  if(!mesh)throw new Error('Load mesh.js before the host geometry');
  const pieces=data.pieces.map(piece=>{
    const {slot,originMm,scale}=piece;
    const {positions,normals,indices}=mesh.decode(piece);
    // Recover the quantised integers before converting from the local packing
    // resolution to world mm. This buffer belongs exclusively to this pack.
    for(let i=0;i<positions.length;i++)
      positions[i]=Math.round(positions[i]*800)/scale+originMm[i%3];
    return Object.freeze({slot,positions,normals,indices});
  });
  const pack=Object.freeze({...data,pieces:Object.freeze(pieces)});
  if(common)module.exports=pack;
  else (root.InstrumentHosts??=Object.create(null))[pack.id]=pack;
})(globalThis,{"id":"control","component":"nocturne.control@1","units":"mm","boundsMm":{"min":[-520.0,-520.0,0.0],"max":[520.0,520.0,0.0]},"bodyBoundsMm":null,"slots":["ground"],"decorations":{},"pieces":[{"slot":"ground","scale":32,"originMm":[0,0,0],"count":4,"length":6,"bytes":36,"data":"Df+DAoCIBAD/hwT/gwIAgAsAAACKAQACAwEA"}]});
