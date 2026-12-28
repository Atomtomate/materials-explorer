#!/usr/bin/env node
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const C=require('./design.js');
const {execute,issue,methods,models,placementModel,room,shutdown}=require('./operations.cjs');
const [command='help',...args]=process.argv.slice(2);
const fail=(code,message)=>{throw new C.InputError(code,'',message);};

function read(input) {
  if(/^\s*[\[{]/.test(input)&&!fs.existsSync(input)) return C.parse(input);
  return C.parse(fs.readFileSync(input==='-'?0:input));
}
function parameters(inputs) {
  if(!inputs.length) return {};
  const data=read(inputs[0]);
  if(inputs.length===1) {
    // Let the model diagnose a damaged document, even when values, mood or
    // transform is missing. Patch and recipe also accept model parameters.
    const {params}=methods[command];
    if(Object.hasOwn(params,'spec')&&data&&!Object.hasOwn(data,'spec')) {
      const has=key=>Object.hasOwn(data,key);
      const bareModel=has('model')&&!Object.hasOwn(params,'model');
      const document=has('values')||has('model')&&['locks','mood','transform','design'].some(has);
      const commandArgs=Object.keys(params).some(key=>key!=='model'&&key!=='locks'&&has(key));
      if((bareModel||document)&&!commandArgs)return {spec:data};
    }
    return data;
  }
  const second={patch:'changes',lock:'locks',sweep:'axes',diff:'b',render:'options',export:'options'}[command];
  if(inputs.length!==2||!second) fail('ARGUMENTS','Expected one JSON argument. Run help for usage.');
  if(inputs.every(arg=>arg==='-')) fail('STDIN_REUSED','Only one argument may use stdin.');
  return {[command==='diff'?'a':'spec']:data,[second]:read(inputs[1])};
}

async function serve() {
  if(args.length&&!(args.length===2&&args[0]==='--port'&&/^\d+$/.test(args[1])&&Number(args[1])<=65535))
    fail('ARGUMENTS','Use serve [--port 0..65535].');
  const {listen,entrance}=require('./server.cjs');
  const server=await listen({port:args.length?Number(args[1]):47321});
  const stop=()=>{server.close();shutdown();};
  process.once('SIGINT',stop);
  process.once('SIGTERM',stop);
  const {port}=server.address();
  const url='http://127.0.0.1:'+port+entrance;
  return {port,url,...(models.length>1?{instrumentUrl:new URL('library/index.html',url).href}:{})};
}

async function main() {
  if(command==='help'||command==='--help') {
    if(args.length) fail('ARGUMENTS','Use help without arguments.');
    return {usage:'node cli.cjs METHOD [PARAMS] [--job-id] [--out FILE] or node cli.cjs serve [--port N]',
      inputs:'Use an inline JSON object, a file or - for stdin. True marks a required parameter. Include model for new designs. Saved specifications already identify their model.',
      models,...(placementModel?{placementModel,
        placementUsage:'catalog --design FILE.json or new --design FILE.json [VALUES] [--out SCENE.json]. Use patch SCENE.json CHANGES to adjust the scene or instrument.'}:{}),defaultModel:C.catalog.model,
      ...(room?{roomModel:room.model}:{}),
      guides:['AGENT-API.md',...(room?['../scenes/README.md']:[]),...(models.length>1?['../library/AGENTS-API.md']:[]),
        ...(models.includes('nocturne.station@1')?['../library/station/AGENTS-API.md']:[])],methods};
  }
  if(command==='serve') return serve();
  if(!Object.hasOwn(methods,command)) fail('COMMAND','Unknown command. Run help for usage.');
  const producesFile=command==='render'||command==='export';
  const savesRecord=(placementModel||room)&&['new','patch','lock','validate'].includes(command);
  const reportId=producesFile&&args.includes('--job-id');
  if(reportId) args.splice(args.indexOf('--job-id'),1);
  let output;
  const index=args.indexOf('--out');
  if(index!==-1) {
    if((!producesFile&&!savesRecord)||index!==args.length-2||!args[index+1])
      fail('ARGUMENTS','Use a final --out FILE with render, export, a room or a placement record.');
    output=path.resolve(args[index+1]);
    args.splice(index);
    const extension=command==='render'?'.webp':command==='export'?'.zip':'.json';
    if(path.extname(output).toLowerCase()!==extension)
      throw new C.InputError('OUTPUT_FORMAT','/out','Choose a new '+extension+' file.');
    let parent;
    try {parent=fs.statSync(path.dirname(output),{throwIfNoEntry:false});}
    catch(error) {if(error.code!=='ENOTDIR') throw error;}
    if(!parent?.isDirectory()) throw new C.InputError('OUTPUT_PATH','/out','Choose an existing output folder.');
    const target=fs.lstatSync(output,{throwIfNoEntry:false});
    if(target?.isDirectory()) throw new C.InputError('OUTPUT_PATH','/out','Choose a file instead of a directory.');
    if(target) throw Object.assign(new Error('Output already exists.'),{code:'EEXIST',path:output});
  }
  const fromDesign=placementModel&&args[0]==='--design';
  if(fromDesign)args.shift();
  if(args.some(arg=>arg.startsWith('--'))) fail('ARGUMENTS','Unknown option. Run help for usage.');
  if(fromDesign&&!(command==='catalog'&&args.length===1||command==='new'&&[1,2].includes(args.length)))
    fail('ARGUMENTS','Use catalog --design FILE or new --design FILE [VALUES].');
  if(fromDesign&&args.length===2&&args.every(arg=>arg==='-'))fail('STDIN_REUSED','Only one argument may use stdin.');
  const params=fromDesign?{model:placementModel,design:read(args[0]),...(args.length===2?{values:read(args[1])}:{})}:parameters(args);
  const result=await execute(command,params);
  if(!producesFile) {
    if(output){
      if(result.model!==placementModel&&result.model!==room?.model)fail('ARGUMENTS','JSON output requires a placement or room record.');
      fs.writeFileSync(output,JSON.stringify(result,null,2)+'\n',{flag:'wx'});
    }
    return result;
  }
  if(reportId) process.stderr.write(JSON.stringify({id:result.id,status:result.status})+'\n');
  const jobs=require('./jobs.cjs');
  const stop=()=>jobs.cancel(result.id);
  process.once('SIGINT',stop);
  process.once('SIGTERM',stop);
  const final=await jobs.wait(result.id);
  if(final.status!=='complete') {
    const error=final.error||{code:'CANCELED',message:'Job canceled.'};
    throw Object.assign(new Error(error.message),error);
  }
  if(!output) return final;
  fs.copyFileSync(final.file,output,fs.constants.COPYFILE_EXCL);
  return {...final,output};
}
main().then(result=>{
  process.stdout.write(JSON.stringify(result)+'\n');
}).catch(error=>{
  process.stderr.write(JSON.stringify({error:issue(error)})+'\n');
  process.exitCode=error.issue?2:1;
});
