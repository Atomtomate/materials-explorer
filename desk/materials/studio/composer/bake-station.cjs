#!/usr/bin/env node
'use strict';
const {I,S,R}=require('./station.cjs');
const {casesFor,bakePlates}=require('./bake-plates.cjs');

// The first four proofs cover all default views. Follow with the two
// controlled studies, saved examples, reference shelf and editor stops.
function collect(add){
  const base=I.create();
  const vary=changes=>add(I.patch(base,changes));
  for(const view of I.samples(base,'scene.view'))vary({'scene.view':view});
  for(const doc of I.sweep(base,['materials.alloy','environment.id']))add(doc);
  for(const doc of I.sweep(base,['materials.alloy','lamp.alloy']))add(doc);
  for(const id of ['station','ruby','green'])add(require('../library/station/examples/'+id+'.json'));
  for(const recipe of I.catalog.recipes)vary(recipe.changes);
  for(const doc of I.sweep(base,['lamp.lens','lamp.power']))add(doc);
  for(const lens of I.samples(base,'lamp.lens')){
    for(const power of [0,0.25,0.5,0.75,1]){
      vary({'lamp.lens':lens,'lamp.power':power});
      vary({'scene.view':'lamp','lamp.lens':lens,'lamp.power':power});
    }
  }
  for(const spec of I.matrix())add(spec);
  for(const key of I.keys)for(const value of I.samples(base,key))vary({[key]:value});
  for(const n of [25,50,75])vary({'gauge.reading':n});
  for(const azimuth of [-90,0,90])vary({'light.azimuthDeg':azimuth});
}
const config={I,S,R,collect,folder:'station/',generator:'bake-station.cjs',global:'StationPlates',checkpoint:10};
const cases=()=>casesFor(config);
const bake=options=>bakePlates(config,options);
module.exports={cases,bake};
if(require.main===module){
  if(process.argv[2]==='--list')console.log(cases().map(s=>s.changes));
  else bake({cachedOnly:process.argv[2]==='--cached'}).catch(err=>{console.error(err);process.exitCode=1});
}
