#!/usr/bin/env node
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const engine = require('./engine.js');
const [command='help',...args] = process.argv.slice(2);
const usage = {
  catalog:'catalog',schema:'schema',references:'references',new:'new [VALUES [LOCKS]]',validate:'validate SPEC',
  resolve:'resolve SPEC',link:'link SPEC',patch:'patch SPEC CHANGES',locks:'locks SPEC LOCKS',
  sweep:'sweep SPEC AXES',diff:'diff SPEC OTHER_SPEC',render:'render SPEC OUTPUT.webp'
};
function issue(code,message,where='') {throw new engine.InputError(code,where,message)}
let usedStdin=false;
function read(input) {
  let raw;
  if (input==='-') {
    if (usedStdin)issue('STDIN_REUSED','Only one argument may use stdin.');
    usedStdin=true;
    raw=fs.readFileSync(0,'utf8');
  } else if (/^\s*[\[{]/.test(input)) raw=input;
  else raw=fs.readFileSync(input,'utf8');
  return engine.parse(raw);
}
function render(input,out){
  const r=engine.resolve(input);
  if(!out.toLowerCase().endsWith('.webp'))issue('OUTPUT_FORMAT','Choose a new .webp file.');
  const index=JSON.parse(fs.readFileSync(path.join(__dirname,'manifest.json'),'utf8'));
  const entry=index.plates[r.id];
  if(index.model!==r.spec.model||!entry||entry.file!==r.plate)
    issue('MANIFEST_MISMATCH','The reference image is absent from this model version.');
  const bytes=fs.readFileSync(path.join(__dirname,r.plate));
  const sha256=crypto.createHash('sha256').update(bytes).digest('hex');
  if(sha256!==entry.sha256) issue('PLATE_MISMATCH','The stored preview differs from the versioned manifest.');
  fs.writeFileSync(out,bytes,{flag:'wx'});
  return {id:r.id,sha256,output:out};
}
function run() {
  if(command==='help'||command==='--help')return {usage,inputs:'JSON files, inline JSON objects and arrays, or - for stdin. render creates a new file. All other commands write JSON only.'};
  if(!Object.hasOwn(usage,command))issue('COMMAND','Unknown command. Run help.');
  const count=usage[command].split(' ').length-1;
  if ((command!=='new'&&args.length!==count)||args.length>count)
    issue('ARGUMENTS','Expected '+usage[command]+'.');
  if(command==='schema'||command==='catalog')return engine[command];
  if(command==='references')return require('./references.js');
  if(command==='new')return engine.create(...args.map(read));
  const src=read(args[0]);
  switch(command) {
    case 'validate':return engine.canonical(src);
    case 'resolve':return engine.resolve(src);
    case 'link':return {url:new URL(engine.link(src),require('node:url').pathToFileURL(__filename)).href};
    case 'render':return render(src,args[1]);
    case 'sweep':return engine.sweep(src,read(args[1])).map(spec=>{
      const {id,plate,href}=engine.resolve(spec);
      return {id,plate,href,spec};
    });
    default:return engine[command](src,read(args[1]));
  }
}
try {
  process.stdout.write(JSON.stringify(run(),null,2)+'\n');
} catch (e) {
  const err=e.issue||{code:e.code||'IO',path:e.path||'',message:e.message};
  process.stderr.write(JSON.stringify({error:err})+'\n');
  process.exitCode=e.issue?2:1;
}
