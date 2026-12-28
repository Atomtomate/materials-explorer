// Independent job handles share identical work. Stopping one observer must not
// interrupt another one's frame. A tiny on-disk mailbox also works across CLI runs.
'use strict';
const fs=require('node:fs');
const path=require('node:path');
const {setTimeout:delay}=require('node:timers/promises');
const C=require('./design.js');
const Studio=require('./runtime.js');
const {nonce,digest,address,write,json,artifact,fail}=require('./store.cjs');

const groups=new Map(),clients=new Map();
const record=id=>address('jobs/'+id+'.json');
const steps=id=>record(id)+'.steps';
const revision=(id,n)=>path.join(steps(id),n+'.json');
const terminal=id=>record(id)+'.done';
const marker=id=>address('jobs/'+id+'.cancel');
const fallback=id=>address('jobs/'+id+'.result');
const localResults=new Map();
const active=job=>['queued','running'].includes(job.status);
const canceled={status:'canceled',stage:'Canceled'};
const heartbeat=15_000,expiry=5*60_000;
let processing=false;
let poll=null;
// Serialize only the final rename attempt and remote cancellation for one id.
// Status never waits, and the guard is released during Windows rename retries.
const pause=new Int32Array(new SharedArrayBuffer(4));
function decide(id,commit){
  const guard=record(id)+'.lock';
  for(let n=1;;n++){
    try{fs.mkdirSync(guard);break}
    catch(e){
      if(e.code!=='EEXIST'||n===40)throw e;
      Atomics.wait(pause,0,0,10);
    }
  }
  try{return commit()}
  finally{try{fs.rmdirSync(guard)}catch{/* A committed result is still authoritative. */}}
}
function storageIssue(e,action='save the job status'){
  return {code:e?.code||'JOB_STORE',path:'',message:'Could not '+action+'. Check the Studio cache and retry.'};
}
function storageFailure(e,action){
  if(e?.issue)throw e;
  const {code,message}=storageIssue(e,action);
  fail(code,message);
}
function persist(client,state){
  const job={...client.job,...state},updatedAt=Date.now();
  // One owner per handle. Each atomic publication gets a fresh name, so
  // even a suspended reader cannot block any subsequent progress or result.
  const n=client.job?client.sequence+1:0;
  const file=!n?record(job.id):active(job)?revision(job.id,n):terminal(job.id);
  const replace=active(job)?undefined:(from,to)=>decide(job.id,()=>{
    if(job.status!=='canceled'&&fs.existsSync(marker(job.id)))throw canceled;
    fs.renameSync(from,to);
  });
  write(file,JSON.stringify({pid:process.pid,updatedAt,job}),replace);
  client.job=job;
  client.sequence=n;
  client.updatedAt=updatedAt;
  // Keep the previous step for readers already opening it. Reclaim only
  // superseded files, after the new state is visible. Cleanup is best effort.
  if(n>2)discard(revision(job.id,n-2));
  if(!active(job)&&n>1){
    discard(revision(job.id,n-1));
    try{fs.rmdirSync(steps(job.id))}catch{/* An old snapshot may still be open. */}
  }
}
function discard(file){
  try{fs.unlinkSync(file)}catch{/* A held file can remain without hiding a newer state. */}
}
// Called from the drain, worker progress events and the cancellation timer.
// Losing one mailbox must never tear down a shared render or stop the queue.
function publish(client,state){
  const {group,job:{id}}=client;
  try{persist(client,state)}
  catch(e){
    if(e===canceled)return publish(client,canceled);
    const outcome=['failed','canceled'].includes(state.status)?state:
      {status:'failed',stage:'Failed',error:storageIssue(e)};
    // Keep a failure or cancellation observable across processes when the
    // normal atomic publication path is unavailable.
    function backup(){
      client.job={...client.job,...(fs.existsSync(marker(id))?canceled:outcome)};
      try{fs.writeFileSync(fallback(id),JSON.stringify(client.job),{flag:'wx'})}
      catch{
        // Even if the disk is full, wait() must finish. Retain only recent results.
        if(localResults.size>=128)localResults.delete(localResults.keys().next().value);
        localResults.set(id,client.job);
      }
    }
    // A caller that exited inside decide() must not strand this job.
    try{decide(id,backup)}catch{backup()}
  }
  if(active(client.job))return;
  clients.delete(id);
  group.members.delete(client);
  // Keep the cancel marker if no terminal record could be saved.
  if(!localResults.has(id)){
    try{fs.rmSync(marker(id),{force:true})}catch{/* A terminal record takes precedence. */}
  }
  if(!group.members.size){
    groups.delete(group.key);
    if(client.job.status!=='complete')group.controller.abort();
  }
  if(!clients.size){clearInterval(poll);poll=null}
}
function checkClients(){
  const now=Date.now();
  for(const [id,client] of clients){
    if(fs.existsSync(marker(id)))publish(client,canceled);
    // Waiting for another worker or a long exposure need not advance progress.
    else if(now-client.updatedAt>=heartbeat||now<client.updatedAt)publish(client,{});
  }
}
function update(group,progress,stage){
  group.progress=Math.max(group.progress,Math.min(99,Math.round(progress)));
  group.stage=stage;
  for(const client of group.members)publish(client,{status:'running',progress:group.progress,stage});
}
async function drain(){
  if(processing)return;
  processing=true;
  try{
    while(groups.size){
      const group=groups.values().next().value;
      const {method,spec,settings,controller:{signal}}=group;
      const notify=(p,label)=>update(group,p,label);
      try{
        checkClients();
        if(!group.members.size)continue;
        notify(1,'Checking the library');
        if(!group.members.size)continue;
        const {R,E}=pipeline(spec);
        const result=method==='render'?
          (await R.frame(spec,settings,signal,notify)).receipt:
          await E.bundle(spec,settings,signal,notify);
        checkClients();
        for(const client of group.members)publish(client,{...result,status:'complete',stage:'Ready',progress:100});
      }catch(e){
        const error=e?.issue||{code:e?.code||'RENDER_FAILED',path:'',message:e?.message||'Could not finish the job.'};
        for(const client of group.members)publish(client,{status:'failed',stage:'Failed',error});
      }
    }
  }finally{processing=false}
}
function pipeline(spec){
  if(spec?.model==='nocturne.placement@1'){
    const R=require('./placement-renderer.cjs');
    return {I:require('../library/placement/engine.js'),S:R,R};
  }
  if(spec?.model==='nocturne.station@1')return require('./station.cjs');
  if(spec?.model==='nocturne.scene@1')return {
    I:require('../library/scenes/engine.js'),S:require('../library/runtime.js'),
    R:require('./scene-renderer.cjs'),E:require('./scene-export.cjs')
  };
  return {I:C,S:Studio,R:require('./renderer.cjs'),E:require('./export.cjs')};
}
// Validate a request without allocating a job, publishing a record or starting work.
function prepare(method,spec,options={}){
  if(!['render','export'].includes(method))fail('COMMAND','Choose render or export.','/method');
  if(spec?.model==='nocturne.placement@1'&&method!=='render')
    fail('COMMAND','Save the placement JSON and render the image separately.','/method');
  const {I:model,S:runtime}=pipeline(spec);
  spec=model.canonical(spec);
  const settings=runtime.settings(options,spec);
  // The editor names the current view. An omitted export list is the same job.
  if(method==='export')settings.views??=[spec.values['scene.view']];
  if(settings.views){
    if(method==='render')fail('VIEWS','Use export to request several views.','/options/views');
    for(const view of settings.views)if(spec.values['scene.view']!==view)model.patch(spec,{'scene.view':view});
  }
  return {model,spec,settings};
}
function start(method,document,options){
  const {model,spec,settings}=prepare(method,document,options);
  if(clients.size>=128)fail('QUEUE_FULL','Wait for the current jobs to finish.');
  // Distinct supports, poses or scene cameras must not share a render receipt.
  const sharePixels=method==='render'&&spec.model!=='nocturne.placement@1';
  const key=digest([method,spec.model,sharePixels?model.resolve(spec).values:spec,settings]);
  const duplicate=groups.has(key);
  const group=groups.get(key)||{key,method,spec,settings,controller:new AbortController(),
    members:new Set(),progress:0,stage:'Queued'};
  const id=nonce();
  const client={group};
  try{
    persist(client,{id,method,status:group.progress?'running':'queued',progress:group.progress,
      stage:group.stage,shared:duplicate});
  }catch(e){storageFailure(e)}
  clients.set(id,client);
  group.members.add(client);
  groups.set(key,group);
  if(!poll)poll=setInterval(checkClients,150).unref();
  if(!processing)setImmediate(drain);
  return client.job;
}
function interrupted({pid,job,updatedAt}){
  if(!Number.isSafeInteger(pid)||pid<=0)return true;
  try{process.kill(pid,0)}
  catch(e){if(e.code==='ESRCH')return true}
  // A reused PID (including an inaccessible one) is not proof of ownership.
  if(Number.isFinite(updatedAt))return Date.now()-updatedAt>expiry;
  // Older processes only wrote progress. Give their quiet jobs a longer grace period.
  const modified=fs.statSync(record(job.id),{throwIfNoEntry:false})?.mtimeMs;
  return !modified||Date.now()-modified>24*60*60_000;
}
function latest(id){
  const final=terminal(id);
  let previous,error;
  // Readers skip temporary files and open just the newest revision. If it
  // was retired between listing and opening, rescan without blocking.
  for(let attempt=0;attempt<4;attempt++){
    if(fs.existsSync(final))return json(final);
    let newest=0;
    try{
      for(const name of fs.readdirSync(steps(id))){
        if(/^\d+\.json$/.test(name))newest=Math.max(newest,Number(name.slice(0,-5)));
      }
    }catch(e){if(e.code!=='ENOENT'&&!fs.existsSync(final))throw e}
    // The owner may have removed the progress directory after finishing.
    // Older single-file jobs and fresh queued jobs have no revisions.
    if(!newest)return json(final)||json(record(id));
    if(newest===previous)break;
    previous=newest;
    try{
      const entry=json(revision(id,newest));
      if(entry)return entry;
    }catch(e){
      if(process.platform!=='win32'||!['EPERM','EACCES','EBUSY'].includes(e.code))throw e;
      error=e;
    }
  }
  if(fs.existsSync(final))return json(final);
  storageFailure(error,'read the job status');
}
function stored(id,recheck=true){
  const requested=fs.existsSync(marker(id));
  if(fs.existsSync(fallback(id))){
    const result=json(fallback(id));
    if(result?.id===id&&['failed','canceled'].includes(result.status))return result;
  }
  const entry=latest(id);
  if(!entry||entry.job?.id!==id)fail('NOT_FOUND','No local job with this id.','/id');
  const {job}=entry;
  if(active(job)){
    if(requested)return {...job,...canceled};
    if(interrupted(entry)){
      // The owner may have published a final result just before exiting.
      if(recheck)return stored(id,false);
      return {...job,status:'failed',stage:'Interrupted',
        error:{code:'INTERRUPTED',path:'',message:'The renderer closed before this job finished. Request it again.'}};
    }
  }
  if(job.status==='complete'&&(!artifact(job.sha256+(job.method==='render'?'.webp':'.zip'))||
    (job.rawSha256&&!artifact(job.rawSha256+'.webp'))))
    return {id,status:'failed',stage:'Missing file',progress:0,error:{
      code:'DAMAGED_OUTPUT',path:'',message:'The output is missing or damaged. Request the job again to rebuild it.'}};
  return job;
}
function status(id){
  if(typeof id!=='string'||!/^[a-f0-9]{32}$/.test(id))fail('JOB_ID','Expected a 32-character job id.','/id');
  try{
    const live=clients.get(id)?.job;
    if(live)return fs.existsSync(marker(id))?{...live,...canceled}:live;
    return localResults.get(id)||stored(id);
  }catch(e){storageFailure(e,'read the job status')}
}
function cancel(id){
  const current=status(id);
  if(!active(current))return current;
  const client=clients.get(id);
  if(client)publish(client,canceled);
  else{
    try{
      decide(id,()=>{
        if(active(status(id)))write(marker(id),'cancel');
      });
    }catch(e){storageFailure(e,'request cancellation')}
  }
  return status(id);
}
async function wait(id){
  for(;;){
    const job=status(id);
    if(!active(job))return job;
    await delay(120);
  }
}
function shutdown(){
  for(const client of clients.values())publish(client,canceled);
}
module.exports={prepare,start,status,cancel,wait,shutdown};
