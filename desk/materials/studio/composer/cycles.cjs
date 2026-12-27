'use strict';
// A device is a property of a newly rendered image, never of the user's design.
// Resolve it before computing cache keys. Browsing published plates and verifying
// archives must still work without Python, a driver or any device probe.
const {spawnSync,execFile}=require('node:child_process');
const {promisify}=require('node:util');
const exec=promisify(execFile);
const labels=['CPU','CUDA','OPTIX','HIP','METAL','ONEAPI'];
const modes=['AUTO','GPU',...labels];
const prefix='CYCLES_DEVICE ';
const launch=['-B','-u','-m','cycles_device'];
const ready=new Map();
function preference(value){
  const wanted=String(value??(process.env.NOCTURNE_DEVICE||(process.env.CABINET_CUDA?'CUDA':'AUTO'))).trim().toUpperCase();
  if(!modes.includes(wanted))throw Error('Choose a Cycles device from '+modes.join(', ')+'.');
  return wanted;
}
function allowed(backend,mode=preference()){
  return labels.includes(backend)&&(mode==='AUTO'||backend===mode||(mode==='GPU'&&backend!=='CPU'));
}
function pinned(result,wanted){
  if(!allowed(result?.backend,wanted)||typeof result.device!=='string'||!result.device.trim())
    throw Error('Cycles did not confirm the requested device '+wanted);
  return result;
}
function recorded(output,wanted){
  const line=output.split(/\r?\n/).find(s=>s.startsWith(prefix));
  if(!line)throw Error('No Cycles device record. Check the renderer setup.');
  return pinned(JSON.parse(line.slice(prefix.length)),wanted);
}
function options(installation,mode,signal){
  const {cwd,python}=installation;
  const env=require('./worker.cjs').environment(installation);
  env.NOCTURNE_DEVICE=mode;
  const key=JSON.stringify([cwd,python,env.PYTHONPATH,env.CUDA_VISIBLE_DEVICES,env.HIP_VISIBLE_DEVICES,mode]);
  const opts={env,cwd,signal,encoding:'utf8',windowsHide:true,maxBuffer:1024*1024,timeout:120000};
  return {python,args:[...launch,'--probe'],opts,key};
}
function error(e){
  if(e?.name==='AbortError'||e?.code==='ABORT_ERR')throw e;
  const message=(e?.stderr||'').trim().split('\n').pop();
  const fail=require('./store.cjs').fail;
  if(e?.code==='ENOENT'||/No module named ['"](?:bpy|cycles_device)/.test(message))
    fail('BLENDER_UNAVAILABLE','Check the local renderer installation and selected Python.');
  fail('RENDER_FAILED','Cycles device selection failed. '+(message||e?.message||'Check the local renderer.'));
}
async function resolve({signal,mode,installation=require('./store.cjs').runtime()}={}){
  signal?.throwIfAborted();
  const wanted=preference(mode);
  if(wanted==='CPU')return {backend:'CPU',device:'CPU'};
  const {python,args,opts,key}=options(installation,wanted,signal);
  if(ready.has(key))return ready.get(key);
  try{
    const {stdout}=await exec(python,args,opts);
    const result=recorded(stdout,wanted);
    ready.set(key,result);
    return result;
  }catch(e){return error(e)}
}
// Synchronous for one-shot command line studies only. Never used on the Studio
// HTTP request path. Reuse the same result for every member of a batch.
function direct(mode,installation=require('./store.cjs').runtime()){
  const wanted=preference(mode);
  if(wanted==='CPU')return {backend:'CPU',device:'CPU'};
  const {python,args,opts,key}=options(installation,wanted);
  if(ready.has(key))return ready.get(key);
  const r=spawnSync(python,args,opts);
  if(r.error||r.status!==0)return error(r.error||r);
  const result=recorded(r.stdout,wanted);
  ready.set(key,result);
  return result;
}
function environment(env,backend){
  if(!labels.includes(backend))throw Error('Choose an actual backend before starting Cycles.');
  delete env.CABINET_CUDA;
  env.NOCTURNE_DEVICE=backend;
  return env;
}
function watch(backend,notify){
  let seen;
  return {
    accept(line){
      if(line.startsWith('CYCLES_SLOT ')){
        if(seen&&!seen.invalid){
          if(line.startsWith('CYCLES_SLOT Waiting'))notify?.(36,'Waiting for the shared GPU · '+seen.device);
          if(line.startsWith('CYCLES_SLOT Acquired'))notify?.(37,'Rendering with '+seen.backend+' · '+seen.device);
        }
        return true;
      }
      if(!line.startsWith(prefix))return false;
      if(seen?.invalid)return true;
      try{
        const result=pinned(JSON.parse(line.slice(prefix.length)),backend);
        if(seen&&seen.device!==result.device)throw Error('Cycles changed device within one job.');
        seen=result;
        notify?.(36,'Rendering with '+result.backend+' · '+result.device);
      }catch{seen={invalid:true}}
      return true;
    },
    finish(){
      if(!seen||seen.invalid)require('./store.cjs').fail('RENDER_FAILED','No matching Cycles device confirmation. Image not cached.');
      return seen;
    }
  };
}
module.exports={labels,modes,launch,prefix,preference,allowed,pinned,recorded,resolve,direct,environment,watch};
if(require.main===module){
  const args=process.argv.slice(2);
  if(args.length>1)throw Error('Usage: node composer/cycles.cjs [AUTO|GPU|CPU|CUDA|OPTIX|HIP|METAL|ONEAPI]');
  const wanted=preference(args[0]);
  const result=direct(wanted);
  console.log(JSON.stringify({requested:wanted,...result},null,2));
}
