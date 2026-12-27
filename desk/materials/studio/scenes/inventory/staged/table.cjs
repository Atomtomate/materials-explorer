'use strict';
const assert=require('node:assert/strict');
const canonical=require('../objects.json');
const register=require('../register.js');
const map=require('../map.js');
const assignments=require('../assignments.json');
const {groups,secondThrow,effects}=require('./catalog.cjs');

const family=name=>name.replace(/\.\d{3,}$/,'');
const key=(group,name)=>group+'/'+family(name);
const extra=(group,id,name,[importance,detail,target],role,source,evidence='')=>
  ({group,id:'atelier-'+id,name,importance,detail,target,role,source,evidence});

// Resolve the same semantic feature across differently built rooms. Only the
// two imported studies have part IDs. The crystal is the Atelier construction.
function classify(items){
  const parts=items.filter(o=>o.study);
  assert.deepEqual([...new Set(parts.map(o=>o.study))].sort(),['atlas','reading-lamp']);
  const studies=map(register,{items:parts},assignments);
  const owners=new Map(),additions=[];
  const names=new Set(items.map(o=>o.name));
  assert.equal(names.size,items.length,'Repeated Blender name');
  for(const row of canonical)for(const name of row.parts){
    const k=key(row.group,name);
    if(!owners.has(k))owners.set(k,row.id);
    else if(owners.get(k)!==row.id)owners.set(k,null);
  }
  function bind(group,names,id){
    for(const n of names.split('|'))owners.set(key(group,n),id);
  }
  bind('Cobalt press','Die lock|Locking bolt','print-fasteners');
  bind('Cobalt press','Print rule','strip-charts');
  bind('Cobalt press','Guiding print','strip-glyphs');
  bind('Cobalt press','Fine gold dust','strip-speckles');
  bind('Star glass','Telescope crystal','star-glass');
  bind('Star glass','Filament','transit-path');
  bind('Star glass','Transit point','minute-marks');
  bind('Star glass','Pin lights','glass-inclusions');
  bind('Star glass','Crown ferrule','pole-cap');
  bind('Writing table','Handle button','magnifier-handle');
  // The replacement transfer is added later, in the traces collection.
  bind('Traces of use','Delphinium transfer','cup-transfer');
  for(const [n,id] of [
    ['Night wall','port-wall'],['Port return','port-corner'],['Gable','alcove'],
    ['West moulding|Fillet','roof-arches'],['Bed curtains','curtains'],['Rumpled linen','duvet']
  ])bind('Observatory',n,id);
  const twin=names.has('Throw')&&names.has('Travel rug');
  if(!twin){
    bind('Armchair','Travel rug','chair-throw');
    bind('Armchair','Gilt braid|Tassels','throw-trim');
    bind('Armchair','Star in silk','throw-embroidery');
  }
  for(const [group,source,rows] of twin?[...groups,secondThrow]:groups){
    for(const [aliases,...fields] of rows){
      const row=extra(group,...fields,source);
      bind(group,aliases,row.id);
      additions.push(row);
    }
  }
  function owner(o){
    if(o.study)return studies.owning(o.name).id;
    const k=key(o.group,o.name);
    if(k==='Star glass/Armilla')return o.name==='Armilla'?'graduated-armilla':'inner-armilla';
    if(k==='Cobalt press/Throat')
      return {'Vitreous cobalt':'press-throat','Hardened iron':'print-slot'}[o.materials[0]];
    // These three lamps are created in a fixed order in lighting.build.
    if(k==='Lighting/Pilot light')return register.owning(o.name)?.id;
    if(k==='Armchair/Fringe'&&twin&&o.splines===36)return 'atelier-rug-trim';
    return owners.get(k);
  }
  const byId=new Map(),byName=new Map();
  for(const o of items){
    const id=owner(o);
    assert(id,'Unmapped or ambiguous family '+o.collection+' / '+o.name);
    if(!byId.has(id))byId.set(id,[]);
    byId.get(id).push(o);
    byName.set(o.name,id);
  }
  const get=id=>byId.get(id)||[];
  assert.equal(get('graduated-armilla').length,1);
  assert.equal(get('inner-armilla').length,3,'Check the dial roles in binary.mount');
  for(const id of ['bedside-pilot','shelf-pilot','niche-pilot','sky-plane','room-camera'])assert.equal(get(id).length,1,id);
  return {get,byName,studies,twin,additions:additions.filter(row=>byId.has(row.id))};
}

const labels={
  'star-glass':'Table-cut crystal and gimbal','magnifier-handle':'Loupe handle, collars and button',
  'magnifier-retainer':'Retaining rings','print-fasteners':'Die locks, bolts and clamps',
  'port-wall':'Night wall','port-corner':'Port return','alcove':'Rear gable','duvet':'Rumpled blanket',
  'roof-arches':'West mouldings and fillets','atlas-cords':'Headband cores',
  'atlas-headband':'Headbands and stitching','lamp-hinge':'Adjustable pivot',
  'lamp-upright':'Lamp stem','ivy-leaves':'Ivy leaves'
};
function presentation(row,c){
  const {id}=row;
  if(c.get('atelier-cup-bands').length){
    if(id==='cup-transfer')return {name:'Blue delphinium transfer',role:'Wrap three sprigs of flowers around the porcelain bowl.'};
    if(id==='cup-lip')return {name:'Gilt cup rim',role:'Trace the cup opening above the two blue bands.'};
  }
  if(id==='chair-throw'&&c.get(id).some(n=>n.name==='Travel rug'))
    return {name:'Travel rug on the chair',role:'Drape a second soft surface over the leather arm.'};
  if(id==='pole-cap'&&c.get(id).some(n=>n.name==='Crown ferrule'))
    return {name:'North cap, ferrules and finial',role:row.role};
  return {name:labels[id]||row.name,role:row.role};
}
function sourceOf(row,twin,ivy){
  const {id,group,source}=row;
  const study=register.get(id)?.study;
  if(id.startsWith('atelier-'))return source;
  if(study==='atlas'||study==='reading-lamp')return 'studies/'+study.replace('-','_')+'/study.py#build';
  if(group==='Star glass')return source.endsWith('#glass')?'binary.py#chamber':
    source.endsWith('#dial')?source:'binary.py#mount';
  if(source.endsWith('#tape'))return 'almanac.py#tape';
  if(source.endsWith('#optics'))return 'lens.py#optics';
  if(source.endsWith('#alcove'))return 'nook.py#alcove';
  if(source.endsWith('#plant')&&ivy)return 'nook.py#ivy';
  if(!twin&&['chair-throw','throw-trim','throw-embroidery'].includes(id))return 'nook.py#shawl';
  if(source==='sky.py#strip')return 'air.py#strip';
  if(id==='optical-bloom')return 'atelier.py#direct';
  return source;
}
function describe(nodes){
  const groups=new Map();
  for(const o of nodes){
    const name=family(o.name)+(o.light?' ('+o.light+')':'');
    if(!groups.has(name))groups.set(name,{n:0,strokes:0});
    const group=groups.get(name);
    group.n++;
    group.strokes+=o.splines||0;
  }
  return [...groups].map(([s,{n,strokes}])=>s+(n>1?' × '+n:'')+(strokes>n?' ('+strokes+' splines)':'')).join(' · ');
}

const fields={
  'sky-gradient':'The sky shader blends the horizon and upper atmosphere.',
  'stellar-dust':'A faint luminous band crosses the high sky.',
  'star-field':'A seeded star catalogue feeds the panorama.',
  planet:'The planet is drawn into the same image as the sky.',
  'planet-belts':'The belts follow the surface of the planet.',
  'planet-rings':'Two inclined ring planes pass behind the planet.',
  'high-cloud':'Fine cirrus is drawn into the sky image.',
  'cloud-banks':'Layered banks share the backdrop.',
  ridge:'The distant ridge is part of the outpost drawing.',
  'distant-observatory':'The outpost is offset within the panorama.',
  'sun-disc':'The sun is drawn only when the rig places it in view.',
  'world-light':'A world shader supplies the background light.',
  'optical-bloom':'The compositor softens highlights after shading.'
};
const absent=new Set(['crossing-armilla','strip-ticks','door-head','wall-rails',
  'arch-columns','arch-bands','bedside-table']);
const shared={
  'strip-charts':['strip-speckles','The dotted paths share the curve used for the fine gold print.'],
  'transit-path':['minute-marks','The points trace the transit without a separate filament.']
};
function tables(items){
  const c=classify(items),ivy=!!c.get('atelier-ivy-ribs').length;
  const rows=[...canonical,...c.additions,...effects.map(args=>extra(...args))];
  const families=rows.map(row=>{
    const {id,group}=row,added=id.startsWith('atelier-'),owned=c.get(id);
    const {name,role}=presentation(row,c);
    const transfer=id==='cup-transfer'&&owned.some(n=>n.name==='Delphinium transfer');
    const source=transfer?'nook.py#porcelain':sourceOf(row,c.twin,ivy);
    const procedural=fields[id]||(added&&row.evidence);
    const carrier=!added&&c.studies.shared(row);
    let links=carrier?carrier.parts.filter(name=>c.byName.get(name)!==id):[];
    let note=carrier?.note||'';
    if(!owned.length&&shared[id]){
      const [host,text]=shared[id];
      links=c.get(host).map(o=>o.name);
      note=text;
    }
    const status=procedural?'Effect':!owned.length?links.length?'Shared':'Absent':
      added?'Added':owned[0].study?'Study':owned[0].afterStage?'Relit':
      source!==row.source||group==='Star glass'||id==='bedside-lantern'?'Rebuilt':
      ['Armchair','Books and plants','Cobalt press'].includes(group)?'Restaged':'Base';
    if(status==='Absent')assert(absent.has(id),'Unexpected missing feature '+id);
    assert(owned.every(n=>n.group===group||(transfer&&n.group==='Traces of use')),id);
    const evidence=procedural||[describe(owned),note].filter(Boolean).join('. ')||'No counterpart in this stage.';
    const ratings=status==='Absent'?{importance:'',detail:'',target:''}:
      {importance:row.importance,detail:row.detail,target:row.target};
    if(status!=='Absent')for(const v of Object.values(ratings))assert(Number.isInteger(v)&&v>=1&&v<=5,id);
    return {id,group,name,status,objects:owned.length,...ratings,role,evidence,
      sharedWith:JSON.stringify(links),source:status==='Absent'?'':source};
  });
  const ids=new Map(families.map(o=>[o.id,o]));
  assert.equal(ids.size,families.length);
  assert.equal(families.reduce((n,r)=>n+r.objects,0),items.length);
  const native=new Map(items.map(o=>[o.name,o]));
  const parts=items.map(o=>{
    const row=ids.get(c.byName.get(o.name));
    // The builder stores the component on the assembly and the joint on
    // its pivot. Use the same inherited IDs for the CSV and the browser.
    let root=o,joint=o.jointId;
    while(root.parent){
      root=native.get(root.parent);
      assert(root,'Missing parent for '+o.name);
      joint ||=root.jointId;
    }
    return {name:o.name,id:row.id,item:row.name,collection:o.collection,type:o.type,
      phase:o.afterStage?'Rig':'Packed',light:o.light||'',lightData:o.lightData||'',
      splines:o.splines||'',materials:JSON.stringify(o.materials),
      parent:o.parent||'',componentId:root.componentId||'',pieceId:o.pieceId||'',partId:o.partId||'',
      jointId:joint||'',slotId:o.slotId||''};
  });
  return {families,parts};
}
module.exports=tables;
