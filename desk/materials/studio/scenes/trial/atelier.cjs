#!/usr/bin/env node
'use strict';
// Render a saved Mood study through the art-directed model. An installed
// colour frame is shared by automatic and manual settings with the same light.
const fs=require('node:fs');
const path=require('node:path');
const M=require('../model.js');
const S=require('./stage.cjs');
const P=require('./prints.cjs');
async function run(args){
  const [label,input,...opts]=args;
  if(!label||label==='help'||label==='--help'){
    console.log(`Run from desk/materials/studio with a frozen study and a saved design.
  node scenes/trial/stage.cjs freeze NAME
  node scenes/trial/atelier.cjs NAME DESIGN.json [--device AUTO] [--threads 1..8] [--draft] [--masters]
  node scenes/trial/prints.cjs bake NAME [--device AUTO] [--threads 1..8] [--masters]
  node scenes/trial/prints.cjs pack NAME [--threads 1..8] [--masters]
  node scenes/trial/prints.cjs check

Devices: AUTO (default), GPU, CPU, CUDA, OPTIX, HIP, METAL, ONEAPI.
Resuming a matched series keeps its original backend.
Use the same thread count for proofs and baking within a profile.
Repeat the bake's --threads value when resuming or packing. The default is 6.`);
    return;
  }
  if(!input)throw Error('Choose a room design or - for stdin');
  const spec=M.parse(fs.readFileSync(input==='-'?0:input,'utf8'));
  const {frame}=M.resolve(spec);
  const config=P.config(['proof',label,spec.mood.time,spec.mood.lamp,...opts]);
  await P.bake(config);
  const stem=path.join(S.pathFor(label),config.profile,frame);
  const record=S.json(stem+'.json');
  console.log(JSON.stringify({spec,frame,backend:record.plan.backend,device:record.pass.device,geometry:record.pass.fixed.geometrySHA256,
    raw:stem+'.png',print:stem+'-paint.png',preview:stem+'.webp',report:stem+'.json',
    ...(record.blendSHA256?{blend:stem+'.blend'}:{})},null,2));
}
if(require.main===module)run(process.argv.slice(2)).catch(err=>{console.error(err.message);process.exitCode=1;});
