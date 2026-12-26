#!/usr/bin/env node
'use strict';
const I=require('../library/scenes/engine.js');
const S=require('../library/runtime.js');
const R=require('./scene-renderer.cjs');
const {casesFor,bakePlates}=require('./bake-plates.cjs');

function collect(add){
  const base=I.create();
  add(base);
  add(I.matrix()[0]);
  add(I.create({'scene.host':'cabinet'}));
  add(I.create({'scene.host':'control'}));
  for(const r of I.catalog.recipes.filter(r=>r.reference))add(I.patch(base,r.changes));
  for(const id of ['gauge','movement'])add(I.create({'scene.view':id}));
  for(const spec of I.matrix())add(spec);
  // All combinations of the three independent dimensions at each default pose.
  for(const host of ['cuff','cabinet']){
    for(const spec of I.matrix())add(I.create({...spec.values,...I.hostChanges(host)}));
  }
  for(const host of ['cuff','control','cabinet']){
    const sample=I.create({'scene.host':host});
    for(const k of ['scene.view','environment.id','materials.alloy','materials.leather','materials.wear','gauge.reading']){
      for(const value of I.samples(sample,k))add(I.patch(sample,{[k]:value}));
    }
    for(const recipe of I.catalog.recipes)add(I.patch(sample,recipe.changes));
    for(const s of I.sweep(sample,['materials.alloy','environment.id']))add(s);
  }
  // Single-axis edits from the initial cuff have immediate local examples.
  for(const k of I.keys)for(const value of I.samples(base,k))add(I.patch(base,{[k]:value}));
  for(const n of [25,50,75])add(I.patch(base,{'gauge.reading':n}));
  for(const azimuth of [-135,-90,-45,0,45,90,135])add(I.patch(base,{'light.azimuthDeg':azimuth}));
  for(const spec of I.sweep(base,['materials.alloy','materials.leather']))add(spec);
}
const config={I,S,R,collect,generator:'bake-instrument.cjs',global:'InstrumentPlates'};
const cases=()=>casesFor(config);
const bake=options=>bakePlates(config,options);
module.exports={cases,bake};
if(require.main===module){
  if(process.argv[2]==='--list')console.log(cases().map(s=>s.changes));
  else bake({cachedOnly:process.argv[2]==='--cached'}).catch(err=>{console.error(err);process.exitCode=1});
}
