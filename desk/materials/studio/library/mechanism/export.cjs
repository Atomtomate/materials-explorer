#!/usr/bin/env node
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const I=require('../scenes/engine.js');

const usage='node library/mechanism/export.cjs [SCENE.json | -] --out FILE.glb [--static]';
function main(args){
  if(args.length===1&&args[0]==='--help')return {usage};
  let input,output,animation=true;
  const invalid=()=>{throw new I.InputError('ARGUMENTS','',usage);};
  for(let i=0;i<args.length;i++){
    const arg=args[i];
    if(arg==='--out'){
      if(output||!args[i+1]||args[i+1].startsWith('--'))invalid();
      output=path.resolve(args[++i]);
    }else if(arg==='--static'&&animation)animation=false;
    else if(arg&&(!arg.startsWith('-')||arg==='-')&&!input)input=arg;
    else invalid();
  }
  if(!output||path.extname(output).toLowerCase()!=='.glb')invalid();
  let parent;
  try {parent=fs.statSync(path.dirname(output),{throwIfNoEntry:false});}
  catch(error) {if(error.code!=='ENOTDIR')throw error;}
  if(!parent?.isDirectory())throw new I.InputError('OUTPUT_PATH','/out','Choose an existing output folder.');
  const target=fs.lstatSync(output,{throwIfNoEntry:false});
  if(target?.isDirectory())throw new I.InputError('OUTPUT_PATH','/out','Choose a file instead of a directory.');
  if(target)
    throw new I.InputError('EEXIST','/out','Output already exists. Choose a new .glb filename.');
  const design=I.parse(fs.readFileSync(!input||input==='-'?0:input));
  // The GLB is always a single gauge, even from a locked station assembly.
  const spec=design?.model==='nocturne.station@1'
    ?require('../station/engine.js').projectGauge(design):I.canonical(design);
  const glb=require('./glb.js');
  const bytes=glb.encode(spec,{animation});
  fs.writeFileSync(output,bytes,{flag:'wx'});
  return {
    file:output,bytes:bytes.length,sha256:crypto.createHash('sha256').update(bytes).digest('hex'),
    component:I.catalog.component.id,reading:spec.values['gauge.reading'],
    animationSeconds:animation&&!spec.locks.includes('gauge.reading')?glb.duration:0
  };
}
try{
  console.log(JSON.stringify(main(process.argv.slice(2))));
}catch(error){
  console.error(JSON.stringify({error:error.issue||{code:error.code||'EXPORT',path:error.path||'',message:error.message}}));
  process.exitCode=error.issue?2:1;
}
