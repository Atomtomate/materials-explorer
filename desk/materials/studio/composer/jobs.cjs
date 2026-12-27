// Independent job handles share identical work. Stopping one observer must not
// interrupt another one's frame. A tiny on-disk mailbox also works across CLI runs.
'use strict';
const fs=require('node:fs');
const {setTimeout:delay}=require('node:timers/promises');
const C=require('./design.js');
const Studio=require('./runtime.js');
const {nonce,digest,address,write,json,artifact,fail}=require('./store.cjs');

const groups=new Map(),clients=new Map();
const record=id=>address('jobs/'+id+'.json');
const marker=id=>address('jobs/'+id+'.cancel');
const active=job=>['queued','running'].includes(job.status);
let processing=false;
let poll=null;
function persist(client,state){
  client.job={...client.job,...state};
  write(record(client.job.id),JSON.stringify({pid:process.pid,job:client.job}));
}
function finish(client,state){
  const {group,job:{id}}=client;
  persist(client,state);
  clients.delete(id);
  group.members.delete(client);
  fs.rmSync(marker(id),{force:true});
  if(!group.members.size){
    groups.delete(group.key);
    if(state.status==='canceled')group.controller.abort();
  }
  if(!clients.size){clearInterval(poll);poll=null}
}
function checkCancel(){
  for(const [id,client] of clients)if(fs.existsSync(marker(id)))finish(client,{status:'canceled',stage:'Canceled'});
}
function update(group,progress,stage){
  group.progress=Math.max(group.progress,Math.min(99,Math.round(progress)));
  group.stage=stage;
  for(const client of group.members)persist(client,{status:'running',progress:group.progress,stage});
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
        checkCancel();
        if(!group.members.size)continue;
        notify(1,'Checking the library');
        const {R,E}=pipeline(spec);
        const result=method==='render'?
          (await R.frame(spec,settings,signal,notify)).receipt:
          await E.bundle(spec,settings,signal,notify);
        checkCancel();
        for(const client of group.members)finish(client,{...result,status:'complete',stage:'Ready',progress:100});
      }catch(e){
        const error=e.issue||{code:e.code||'RENDER_FAILED',path:'',message:e.message||'Could not finish the job.'};
        for(const client of group.members)finish(client,{status:'failed',stage:'Failed',error});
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
function start(method,spec,options={}){
  if(!['render','export'].includes(method))fail('COMMAND','Choose render or export.','/method');
  if(spec?.model==='nocturne.placement@1'&&method!=='render')
    fail('COMMAND','Save the placement JSON and render the image separately.','/method');
  const {I:model,S:runtime}=pipeline(spec);
  spec=model.canonical(spec);
  const settings=runtime.settings(options,spec);
  if(settings.views){
    if(method==='render')fail('VIEWS','Use export to request several views.','/options/views');
    for(const view of settings.views)if(spec.values['scene.view']!==view)model.patch(spec,{'scene.view':view});
  }
  if(clients.size>=128)fail('QUEUE_FULL','Wait for the current jobs to finish.');
  // Distinct supports, poses or scene cameras must not share a render receipt.
  const sharePixels=method==='render'&&spec.model!=='nocturne.placement@1';
  const key=digest([method,spec.model,sharePixels?model.resolve(spec).values:spec,settings]);
  const duplicate=groups.has(key);
  const group=groups.get(key)||{key,method,spec,settings,controller:new AbortController(),
    members:new Set(),progress:0,stage:'Queued'};
  const id=nonce();
  const client={group};
  persist(client,{id,method,status:group.progress?'running':'queued',progress:group.progress,
    stage:group.stage,shared:duplicate});
  clients.set(id,client);
  group.members.add(client);
  groups.set(key,group);
  if(!poll)poll=setInterval(checkCancel,150).unref();
  if(!processing)setImmediate(drain);
  return client.job;
}
function status(id){
  if(typeof id!=='string'||!/^[a-f0-9]{32}$/.test(id))fail('JOB_ID','Expected a 32-character job id.','/id');
  const live=clients.get(id);
  if(live)return live.job;
  const entry=json(record(id));
  if(!entry||entry.job?.id!==id)fail('NOT_FOUND','No local job with this id.','/id');
  const {pid,job}=entry;
  if(active(job)){
    try{process.kill(pid,0)}
    catch(e){
      if(e.code==='ESRCH')return {...job,status:'failed',stage:'Interrupted',
        error:{code:'INTERRUPTED',path:'',message:'The renderer closed before this job finished. Request it again.'}};
    }
    if(fs.existsSync(marker(id)))return {...job,status:'canceled',stage:'Canceled'};
  }
  if(job.status==='complete'&&(!artifact(job.sha256+(job.method==='render'?'.webp':'.zip'))||
    (job.rawSha256&&!artifact(job.rawSha256+'.webp'))))
    return {id,status:'failed',stage:'Missing file',progress:0,error:{
      code:'DAMAGED_OUTPUT',path:'',message:'The output is missing or damaged. Request the job again to rebuild it.'}};
  return job;
}
function cancel(id){
  const current=status(id);
  if(!active(current))return current;
  const client=clients.get(id);
  if(client)finish(client,{status:'canceled',stage:'Canceled'});
  else write(marker(id),'cancel');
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
  for(const client of clients.values())finish(client,{status:'canceled',stage:'Canceled'});
}
module.exports={start,status,cancel,wait,shutdown};
