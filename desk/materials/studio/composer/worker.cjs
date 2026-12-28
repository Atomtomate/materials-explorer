'use strict';
const fs=require('node:fs');
const path=require('node:path');
const net=require('node:net');
const {spawn}=require('node:child_process');
const readline=require('node:readline');
const {setTimeout:delay}=require('node:timers/promises');
const {dir,work,sha,nonce,address,fail,runtime,blenderVersion}=require('./store.cjs');
const cycles=require('./cycles.cjs');
const running=new Set();
process.once('exit',()=>{for(const child of running)child.kill()});

// CLI, stdio and HTTP processes share one Cycles slot per cache. Windows
// named pipes and Linux abstract sockets disappear when the owner exits.
// Other platforms, including macOS, use a socket file. After a crash the
// path can remain, so this loop retries EADDRINUSE until cancellation or cleanup.
async function lease(signal){
  const name='nocturne-'+sha(dir).slice(0,32);
  const channel=process.platform==='win32'?'\\\\.\\pipe\\'+name:
    process.platform==='linux'?'\0'+name:path.join(require('node:os').tmpdir(),name+'.socket');
  for(;;){
    signal.throwIfAborted();
    const gate=net.createServer(sock=>sock.destroy());
    try{
      await new Promise((ok,no)=>gate.once('error',no).listen(channel,ok));
      return ()=>gate.close();
    }catch(e){
      if(e.code!=='EADDRINUSE')throw e;
      await delay(250,null,{signal});
    }
  }
}


function environment({base,cwd}){
  fs.mkdirSync(work,{recursive:true});
  const env={...process.env,PYTHONPATH:[cwd,base?path.join(base,'modules'):path.join(work,'blender'),
    !base&&process.env.PYTHONPATH].filter(Boolean).join(path.delimiter),
    PYTHONDONTWRITEBYTECODE:'1',PYTHONIOENCODING:'utf-8',TEMP:work,TMP:work,TMPDIR:work,
    BLENDER_USER_RESOURCES:path.join(work,'user'),CUDA_CACHE_PATH:path.join(work,'cuda'),OPTIX_CACHE_PATH:path.join(work,'optix')};
  if(base){
    delete env.PYTHONHOME;
    delete env.CABINET_CUDA;
    env.PYTHONNOUSERSITE='1';
  }
  return env;
}

async function render(worker,job,signal,notify,installation=runtime(),version=blenderVersion()){
    const {cwd,python}=installation;
    const id=nonce();
    fs.mkdirSync(dir,{recursive:true});
    const output=address(id+'.png');
    const backend=job.backend??(await cycles.resolve({signal,installation})).backend;
    const env=cycles.environment(environment(installation),backend);
    const device=cycles.watch(backend,notify);
    signal.throwIfAborted();
    const flags=worker==='composer/worker.py'?['-B','-u']:cycles.launch;
    const child=spawn(python,[...flags,worker,version],{cwd,env,windowsHide:true});
    const stop=()=>child.kill();
    running.add(child);
    signal.addEventListener('abort',stop,{once:true});
    try{
      let tail='',spawnError;
      child.on('error',e=>{spawnError=e});
      child.stdin.on('error',()=>{});
      child.stderr.setEncoding('utf8').on('data',s=>{tail=(tail+s).slice(-2000)});
      readline.createInterface({input:child.stdout}).on('line',line=>{
        if(device.accept(line)||!line.startsWith('NOCTURNE '))return;
        try{
          const event=JSON.parse(line.slice(9));
          if(event.id===id)notify(Math.min(event.progress,92),event.stage);
        }catch{/* Ignore unrelated diagnostic lines from Cycles. */}
      });
      const closed=new Promise(resolve=>child.once('close',resolve));
      child.stdin.end(JSON.stringify({...job,id,output})+'\n');
      const exit=await closed;
      signal.throwIfAborted();
      const mismatch=tail.match(/^BLENDER_VERSION:.*$/m);
      if(mismatch)fail('BLENDER_VERSION',mismatch[0].slice(16).trim());
      if(spawnError||/No module named ['"]bpy/.test(tail))
        fail('BLENDER_UNAVAILABLE','Open renderer settings to check the installation. See composer/RENDERER.md.');
      if(exit!==0||!fs.existsSync(output))
        fail('RENDER_FAILED','Cycles could not render this view. '+(tail.trim().split('\n').pop()||'Check the Blender environment.'));
      device.finish();
      notify(94,'Encoding WebP');
      const cabinet=worker==='composer/worker.py';
      const {data,info}=await require('sharp')(output).webp({quality:cabinet?92:94,effort:5,smartSubsample:true}).toBuffer({resolveWithObject:true});
      if(info.width!==job.width||info.height!==job.width*(cabinet?0.6:0.5))
        fail('FRAME','Unexpected frame size from Cycles.');
      return data;
    }finally{
      signal.removeEventListener('abort',stop);
      running.delete(child);
      fs.rmSync(output,{force:true});
    }
}
module.exports={lease,render,environment};
