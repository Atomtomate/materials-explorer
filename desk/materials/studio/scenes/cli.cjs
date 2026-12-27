#!/usr/bin/env node
'use strict';
const fs=require('node:fs');
const M=require('./model.js');
const help=`Run from desk/materials/studio. Use - in place of a JSON file for stdin.

node scenes/cli.cjs list
node scenes/cli.cjs new [HH:MM [auto|on|off]]
node scenes/cli.cjs inspect DESIGN.json
node scenes/cli.cjs edit DESIGN.json [mood.time=HH:MM] [mood.lamp=auto|on|off]
node scenes/cli.cjs lock DESIGN.json mood.time|mood.lamp on|off
node scenes/cli.cjs check DESIGN.json
node scenes/cli.cjs render DESIGN.json [--draft] [--blend]
node scenes/cli.cjs replay REPORT.json [--check] [--blend]

Rendering and geometry checks need the source renderer and prepared stock.
Use bake to build the complete final set, then pack to replace the bundled frames.`;
const read=file=>fs.readFileSync(file==='-'?0:file,'utf8');
const print=value=>console.log(JSON.stringify(value,null,2));
function renderer(){
  if(!fs.existsSync(require('node:path').join(__dirname,'trial/render.cjs')))
    throw Error('Native room generation needs a Materials Explorer source checkout. The bundled room opens offline in Scenes.');
  return require('./trial/render.cjs');
}
async function main([command,...args]){
  const usage=()=>{throw Error('Invalid arguments. Run node scenes/cli.cjs help');};
  if(!command||command==='help'||command==='--help') return console.log(help);
  const insist=(n)=>{if(args.length!==n) usage();};
  if(command==='list'){
    insist(0);
    return print({scene:M.room,model:M.model,choices:{'mood.time':M.entries.map(({time,name,lamp})=>
      ({time,name,automaticLamp:lamp})),'mood.lamp':['auto','on','off']}});
  }
  if(command==='new'){
    if(args.length>2) usage();
    return print(M.create(...args));
  }
  if(command==='inspect'){
    insist(1);
    return print(M.resolve(read(args[0])));
  }
  if(command==='edit'){
    if(args.length<2) usage();
    const edits=Object.create(null);
    for(const entry of args.slice(1)){
      const kv=entry.split('=');
      if(kv.length!==2||Object.hasOwn(edits,kv[0])) usage();
      edits[kv[0]]=kv[1];
    }
    return print(M.patch(read(args[0]),edits));
  }
  if(command==='lock'){
    insist(3);
    if(!['on','off'].includes(args[2])) usage();
    return print(M.lock(read(args[0]),args[1],args[2]==='on'));
  }
  if(['check','render','replay'].includes(command)){
    if(!args.length) usage();
    const file=args.shift();
    const allowed={check:[],render:['--draft','--blend'],replay:['--check','--blend']}[command];
    if(new Set(args).size!==args.length || args.some(s=>!allowed.includes(s))) usage();
    const check=command==='check'||args.includes('--check'),blend=args.includes('--blend');
    if(check&&blend) usage();
    const replay=command==='replay'?JSON.parse(read(file)):null;
    const doc=M.parse(replay?replay.document:read(file));
    const draft=replay?replay.profile==='draft':args.includes('--draft');
    const report=await renderer().render(doc,{draft,check,blend,replay});
    if(report.pixelMatch===false)process.exitCode=1;
    return print({frame:report.frame,backend:report.backend,device:report.adapter,reportFile:report.reportFile,fixed:report.fixed,
      pixelMatch:report.pixelMatch,rgbSHA256:report.rgbSHA256,blendSHA256:report.blendSHA256});
  }
  if(command==='bake'||command==='pack'){
    insist(0);
    return renderer()[command]();
  }
  usage();
}
if(require.main===module) main(process.argv.slice(2)).catch(err=>{console.error(err.message);process.exitCode=1;});
module.exports={main};
