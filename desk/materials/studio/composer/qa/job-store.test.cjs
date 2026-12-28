'use strict';
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {fork,execFileSync,spawnSync}=require('node:child_process');
const {once}=require('node:events');
const {setTimeout:delay}=require('node:timers/promises');
const owner=process.argv[2]==='owner'&&typeof process.send==='function';
const work=path.resolve(__dirname,'../.work');
if(!owner){
  fs.mkdirSync(work,{recursive:true});
  process.env.NOCTURNE_CACHE=fs.mkdtempSync(path.join(work,'jobs-'));
  process.env.NOCTURNE_PYTHON=path.join(process.env.NOCTURNE_CACHE,'no-python');
}
const J=require('../jobs.cjs');
const C=require('../design.js');
const renderer=require('../renderer.cjs');
const store=require('../store.cjs');
assert.equal(store.dir,process.env.NOCTURNE_CACHE);
const spec=C.create(),other=C.create({'scene.yawDeg':13});
const record=id=>store.address('jobs/'+id+'.json');
const terminal=id=>record(id)+'.done';
const steps=id=>record(id)+'.steps';
function latestStep(id){
  if(!fs.existsSync(steps(id)))return record(id);
  const names=fs.readdirSync(steps(id)).filter(name=>/^\d+\.json$/.test(name));
  const newest=Math.max(...names.map(name=>Number.parseInt(name,10)));
  return newest>0?path.join(steps(id),newest+'.json'):record(id);
}
const frame=()=>({receipt:store.save(Buffer.from('job fixture'),'webp')});

// A real owner in a separate process, held at a known step without starting Cycles.
if(owner){
  assert.equal(path.dirname(fs.realpathSync(store.dir)),fs.realpathSync(work));
  assert.ok(path.basename(store.dir).startsWith('jobs-'));
  const victim=process.argv[3];
  if(victim){
    const mkdir=fs.mkdirSync;
    fs.mkdirSync=(file,...args)=>{
      const result=mkdir(file,...args);
      if(file===record(victim)+'.lock')process.exit(23);
      return result;
    };
    J.cancel(victim);
    return;
  }
  const now=Date.now;
  Date.now=()=>now()-60_000;
  renderer.frame=async(_spec,_settings,signal,notify)=>{
    if(_spec.values['scene.yawDeg']===13)return frame();
    notify(10,'First step');
    Date.now=now;
    process.send({running,shared,queued});
    const [action]=await once(process,'message');
    signal.throwIfAborted();
    if(action==='hold'){
      const wait=Atomics.wait;
      let waits=0;
      Atomics.wait=(...args)=>{waits++;return wait(...args)};
      process.once('exit',()=>assert.equal(waits,0,'A reader triggered a synchronous retry'));
      for(const progress of [35,70]){
        notify(progress,'Published '+progress);
        process.send(progress);
        await once(process,'message');
      }
      return frame();
    }
    if(action.id){
      // Stop after preparing the terminal file but before its rename, or
      // just before rejection. The owner timer cannot consume the marker.
      const waitForCancel=()=>{
        fs.writeFileSync(record(running)+'.ready','');
        const pause=new Int32Array(new SharedArrayBuffer(4)),limit=now()+8000;
        while(!fs.existsSync(store.address('jobs/'+action.id+'.cancel'))){
          assert.ok(now()<limit,'Missing cancellation');
          Atomics.wait(pause,0,0,5);
        }
      };
      if(action.mode==='reject'){
        waitForCancel();
        throw Object.assign(Error('Worker failed'),{code:'WORKER_FAILED'});
      }
      const write=fs.writeFileSync,rename=fs.renameSync;
      let held=false;
      fs.writeFileSync=(file,data,...args)=>{
        const result=write(file,data,...args);
        if(file.startsWith(record(running)+'.')&&JSON.parse(data).job.status==='complete'){
          fs.writeFileSync=write;
          waitForCancel();
          held=true;
        }
        return result;
      };
      if(action.mode==='exhaust')fs.renameSync=(from,to)=>{
        if(held&&to===terminal(running))throw Object.assign(Error('held'),{code:'EPERM'});
        return rename(from,to);
      };
      return frame();
    }
    for(let i=11;i<=90;i++)notify(i,'Step '+i);
    return frame();
  };
  const running=J.start('render',spec).id;
  const shared=J.start('render',spec).id;
  const queued=J.start('render',other).id;
  return;
}

const {test,after}=require('node:test');
after(()=>{
  J.shutdown();
  assert.equal(path.dirname(fs.realpathSync(store.dir)),fs.realpathSync(work));
  assert.ok(path.basename(store.dir).startsWith('jobs-'));
  fs.rmSync(store.dir,{recursive:true,force:true,maxRetries:3});
});
async function startOwner(t){
  const child=fork(__filename,['owner'],{windowsHide:true,execArgv:[],timeout:20_000});
  const exit=once(child,'exit');
  t.after(async()=>{
    if(child.exitCode===null&&child.signalCode===null)child.kill();
    await exit;
  });
  const ids=await Promise.race([once(child,'message').then(([msg])=>msg),
    exit.then(()=>{throw Error('Owner exited before its first update')})]);
  return {...ids,child,exit};
}
function readFromPeer(id){
  const data=execFileSync(process.execPath,[require.resolve('../cli.cjs'),'status',JSON.stringify({id})],
    {windowsHide:true,encoding:'utf8',timeout:15_000});
  return JSON.parse(data);
}
async function until(check){
  const limit=Date.now()+8000;
  while(!check()){
    assert.ok(Date.now()<limit,'Timed out waiting for job status');
    await delay(15);
  }
}

test('a second process can poll progress and cancel individual clients during writes',async t=>{
  const {running,shared,queued,child,exit}=await startOwner(t);
  assert.equal(J.status(running).stage,'First step');
  assert.equal(J.status(shared).shared,true);
  assert.equal(J.status(queued).status,'queued');
  assert.equal(J.cancel(shared).status,'canceled');
  assert.equal(J.cancel(queued).status,'canceled');
  await until(()=>[shared,queued].every(id=>store.json(terminal(id))?.job.status==='canceled'));
  assert.equal(J.status(running).progress,10);
  const fd=fs.openSync(record(running),'r');
  try{
    child.send('resume');
    await delay(65);
  }finally{fs.closeSync(fd)}
  let observed=0;
  const limit=Date.now()+10_000;
  for(;;){
    const job=J.status(running);
    if(job.status!=='running'){
      assert.equal(job.status,'complete',job.error?.message);
      break;
    }
    assert.ok(job.progress>=observed);
    observed=job.progress;
    assert.ok(Date.now()<limit);
  }
  assert.equal((await exit)[0],0);
  assert.equal(J.status(running).status,'complete');
  assert.equal(J.status(shared).status,'canceled');
});

test('open status files cannot stall progress or completion for either subscriber',async t=>{
  const {running,shared,queued,child,exit}=await startOwner(t);
  const ids=[running,shared],handles=[];
  try{
    for(const id of ids){
      handles.push(fs.openSync(record(id),'r'),fs.openSync(latestStep(id),'r'));
      assert.equal(J.status(id).progress,10);
    }
    const held=delay(1650);
    for(const progress of [35,70]){
      const next=once(child,'message');
      child.send('hold');
      await Promise.race([next,exit.then(()=>{throw Error('Owner exited before publishing')})]);
      for(const id of ids){
        handles.push(fs.openSync(latestStep(id),'r'));
        assert.equal(J.status(id).progress,progress);
      }
    }
    child.send('resume');
    assert.equal((await exit)[0],0);
    for(const id of [...ids,queued])assert.equal(J.status(id).status,'complete');
    assert.equal(J.status(running).sha256,J.status(shared).sha256);
    await held;
  }finally{for(const fd of handles)fs.closeSync(fd)}
  assert.deepEqual(readFromPeer(running),J.status(running));
});

for(const [mode,which] of [['success','running'],['success','shared'],['reject','shared'],['exhaust','running']]){
  test('acknowledged cancellation stays terminal during '+mode+' for '+which,async t=>{
    const owner=await startOwner(t);
    const id=owner[which],peer=which==='running'?owner.shared:owner.running;
    owner.child.send({mode,id});
    await until(()=>fs.existsSync(record(owner.running)+'.ready'));
    assert.equal(J.cancel(id).status,'canceled');
    assert.equal((await owner.exit)[0],0);
    const canceled=J.status(id);
    assert.equal(canceled.status,'canceled');
    assert.equal(canceled.sha256,undefined);
    assert.equal(canceled.error,undefined);
    assert.equal(J.cancel(id).status,'canceled');
    const sibling=J.status(peer);
    assert.equal(sibling.status,mode==='reject'?'failed':'complete');
    if(mode==='reject'){
      assert.equal(sibling.error.code,'WORKER_FAILED');
      assert.deepEqual(readFromPeer(peer),sibling);
      assert.deepEqual(readFromPeer(id),canceled);
    }
    assert.deepEqual(J.cancel(peer),sibling);
    assert.equal(J.status(owner.queued).status,'complete');
    assert.equal(fs.existsSync(store.address('jobs/'+id+'.cancel')),false);
  });
}

test('a canceling process exiting inside the guard cannot strand the group',async t=>{
  const {running,shared,queued,child,exit}=await startOwner(t);
  const canceler=fork(__filename,['owner',shared],{windowsHide:true,execArgv:[],timeout:10_000});
  assert.equal((await once(canceler,'exit'))[0],23);
  assert.equal(J.status(shared).status,'running');
  const peer=spawnSync(process.execPath,[require.resolve('../cli.cjs'),'cancel',JSON.stringify({id:shared})],
    {windowsHide:true,encoding:'utf8',timeout:15_000});
  assert.ifError(peer.error);
  assert.equal(peer.status,2);
  assert.equal(peer.stdout,'');
  assert.deepEqual(JSON.parse(peer.stderr).error,{code:'EEXIST',path:'',
    message:'Could not request cancellation. Check the Studio cache and retry.'});
  assert.equal(J.status(shared).status,'running');
  child.send('resume');
  assert.equal((await exit)[0],0);
  assert.equal(J.status(shared).status,'failed');
  assert.equal(J.status(running).status,'complete');
  assert.equal(J.status(queued).status,'complete');
});

test('job observers receive structured cache errors and unchanged input diagnostics',t=>{
  const id=store.nonce(),result=store.address('jobs/'+id+'.result');
  const active={id,status:'running',progress:31};
  store.write(record(id),JSON.stringify({pid:process.pid,updatedAt:Date.now(),job:active}));
  const read=fs.readFileSync,write=fs.writeFileSync;
  const denied=file=>Object.assign(Error('access denied '+file),{code:'EACCES',path:file});
  t.mock.method(fs,'readFileSync',(file,...args)=>{
    if(file===result)throw denied(file);
    return read(file,...args);
  });
  t.mock.method(fs,'writeFileSync',(file,...args)=>{
    if(file.startsWith(store.address('jobs/'+id+'.cancel.')))throw denied(file);
    return write(file,...args);
  });
  const issue=action=>e=>{
    assert.deepEqual(e.issue,{code:'EACCES',path:'',
      message:'Could not '+action+'. Check the Studio cache and retry.'});
    return true;
  };
  assert.throws(()=>J.cancel(id),issue('request cancellation'));
  assert.deepEqual(J.status(id),active);
  store.write(result,JSON.stringify({...active,status:'failed'}));
  for(const method of [J.status,J.cancel]){
    assert.throws(()=>method(id),issue('read the job status'));
    assert.throws(()=>method('invalid'),e=>e.issue?.code==='JOB_ID'&&e.issue.path==='/id');
    assert.throws(()=>method(store.nonce()),e=>e.issue?.code==='NOT_FOUND'&&e.issue.path==='/id');
  }
});

test('quiet running and queued jobs refresh, but a dead or reused PID cannot keep them alive',async t=>{
  const {running,queued,child,exit}=await startOwner(t);
  const ids=[running,queued];
  await until(()=>ids.every(id=>store.json(latestStep(id))?.updatedAt>Date.now()-30_000));
  assert.equal(J.status(running).progress,10);
  assert.equal(J.status(queued).status,'queued');
  child.kill();
  await exit;
  for(const id of ids){
    assert.equal(J.status(id).error.code,'INTERRUPTED');
    const file=latestStep(id),entry=store.json(file);
    entry.pid=process.pid;
    entry.updatedAt=Date.now()-600_000;
    store.write(file,JSON.stringify(entry));
    assert.equal(readFromPeer(id).error.code,'INTERRUPTED');
  }
});

test('polling skips unfinished writes and rescans when the newest step retires mid-read',t=>{
  const id=store.nonce(),step=n=>path.join(steps(id),n+'.json');
  const data=progress=>JSON.stringify({pid:process.pid,updatedAt:Date.now(),job:{id,status:'running',progress}});
  store.write(record(id),data(1));
  store.write(step(9),data(9));
  store.write(step(10),data(10));
  fs.writeFileSync(step(11)+'.nonce.tmp','{');
  const read=fs.readFileSync,opened=[];
  t.mock.method(fs,'readFileSync',(file,...args)=>{
    opened.push(file);
    if(file===step(10)){
      store.write(step(11),data(11));
      store.write(step(12),data(12));
      fs.unlinkSync(file);
    }
    return read(file,...args);
  });
  assert.equal(J.status(id).progress,12);
  assert.deepEqual(opened,[step(10),step(12)]);
  assert.equal(J.cancel(id).status,'canceled');
});

test('a fast owner exit during polling cannot hide its completed result',t=>{
  for(const [object,op] of [[fs,'readdirSync'],[fs,'readFileSync'],[process,'kill']]){
    const id=store.nonce(),step=path.join(steps(id),'1.json');
    const data=JSON.stringify({pid:process.pid,updatedAt:Date.now(),job:{id,status:'running'}});
    const job={id,status:'complete',method:'render',...frame().receipt};
    store.write(record(id),data);
    store.write(step,data);
    const original=object[op];
    const hook=t.mock.method(object,op,(file,...args)=>{
      if(file!==steps(id)&&file!==step&&op!=='kill')return original(file,...args);
      hook.mock.restore();
      store.write(terminal(id),JSON.stringify({job}));
      fs.unlinkSync(step);
      fs.rmdirSync(steps(id));
      if(op==='kill')throw Object.assign(Error('Owner exited'),{code:'ESRCH'});
      return original(file,...args);
    });
    assert.deepEqual(J.status(id),job,op);
    assert.deepEqual(J.status(id),job);
    assert.deepEqual(J.cancel(id),job);
  }
});

test('permission failures reading published jobs remain structured for independent observers',t=>{
  const id=store.nonce(),step=path.join(steps(id),'1.json');
  const data=JSON.stringify({pid:process.pid,updatedAt:Date.now(),job:{id,status:'running'}});
  store.write(record(id),data);
  store.write(step,data);
  const read=fs.readFileSync;
  t.mock.method(fs,'readFileSync',(file,...args)=>{
    if(file===step||file===terminal(id))throw Object.assign(Error('Denied '+file),{code:'EACCES',path:file});
    return read(file,...args);
  });
  const denied=e=>e.issue?.code==='EACCES'&&e.issue.path===''&&!e.issue.message.includes(store.dir);
  assert.throws(()=>J.status(id),denied);
  store.write(terminal(id),JSON.stringify({job:{id,status:'canceled'}}));
  assert.throws(()=>J.cancel(id),denied);
});

test('long jobs retire superseded snapshots and remove the progress directory on completion',async t=>{
  const {id}=J.start('render',spec);
  t.mock.method(renderer,'frame',async(_spec,_settings,signal,notify)=>{
    for(let i=2;i<=60;i++)notify(i,'Step '+i);
    assert.equal(fs.readdirSync(steps(id)).length,2);
    assert.equal(store.json(latestStep(id)).job.progress,60);
    return frame();
  });
  assert.equal((await J.wait(id)).status,'complete');
  assert.equal(fs.existsSync(steps(id)),false);
  assert.equal(store.json(terminal(id)).job.status,'complete');
});

test('permission errors do not imply death, and stale pre-heartbeat records still expire',t=>{
  const id=store.nonce(),job={id,status:'running',progress:31};
  store.write(record(id),JSON.stringify({pid:process.pid,job}));
  t.mock.method(process,'kill',()=>{throw Object.assign(Error('protected'),{code:'EPERM'})});
  assert.deepEqual(J.status(id),job);
  const old=new Date(Date.now()-48*60*60_000);
  fs.utimesSync(record(id),old,old);
  assert.equal(J.status(id).error.code,'INTERRUPTED');
  store.write(record(id),JSON.stringify({pid:process.pid,job,updatedAt:Date.now()}));
  assert.deepEqual(J.status(id),job);
});

test('atomic replacement retries Windows sharing errors only and preserves the previous file',t=>{
  const target=store.address('retry.json');
  store.write(target,'old');
  const rename=fs.renameSync;
  const faults=process.platform==='win32'?['EPERM','EBUSY','EACCES']:[];
  let calls=0;
  t.mock.method(fs,'renameSync',(from,to)=>{
    if(to===target){
      calls++;
      if(faults.length)throw Object.assign(Error('fixture'),{code:faults.shift()});
    }
    return rename(from,to);
  });
  store.write(target,'current');
  assert.equal(calls,process.platform==='win32'?4:1);
  calls=0;
  faults.push('ENOSPC');
  assert.throws(()=>store.write(target,'lost'),{code:'ENOSPC'});
  assert.equal(calls,1);
  assert.equal(fs.readFileSync(target,'utf8'),'current');
  assert.ok(!fs.readdirSync(store.dir).some(file=>file.endsWith('.tmp')));
});

test('a permanent record error isolates one subscriber and cannot wedge the queue',async t=>{
  const broken=J.start('render',spec);
  const sibling=J.start('render',spec);
  const queued=J.start('render',other);
  const rename=fs.renameSync;
  let failures=0;
  t.mock.method(fs,'renameSync',(from,to)=>{
    if(path.dirname(to)===steps(broken.id)){
      failures++;
      throw Object.assign(Error('private '+to),{code:'EPERM'});
    }
    return rename(from,to);
  });
  t.mock.method(renderer,'frame',async()=>frame());
  const failed=await J.wait(broken.id);
  assert.equal(failed.status,'failed');
  assert.equal(failed.error.code,'EPERM');
  assert.ok(!failed.error.message.includes(store.dir));
  assert.ok(failures>0&&failures<=50);
  assert.equal((await J.wait(sibling.id)).status,'complete');
  assert.equal((await J.wait(queued.id)).status,'complete');
  assert.deepEqual(readFromPeer(broken.id),failed);
  const retry=J.start('render',spec);
  assert.equal(retry.shared,false);
  assert.equal((await J.wait(retry.id)).status,'complete');
});

test('a failed first write returns a structured error without registering a client',t=>{
  const fault=t.mock.method(fs,'renameSync',()=>{throw Object.assign(Error('private path'),{code:'ENOSPC'})});
  assert.throws(()=>J.start('render',spec),e=>e.issue?.code==='ENOSPC'&&!e.issue.message.includes('private path'));
  fault.mock.restore();
  const job=J.start('render',spec);
  assert.equal(job.shared,false);
  assert.equal(J.cancel(job.id).status,'canceled');
});

test('a render issue survives a second failure saving the terminal state',async t=>{
  const first=J.start('render',spec),peer=J.start('render',spec);
  const issue={code:'FIXTURE',path:'',message:'Failed during exposure.'};
  const rename=fs.renameSync;
  t.mock.method(renderer,'frame',async()=>{
    t.mock.method(fs,'renameSync',(from,to)=>{
      if(to===terminal(first.id))throw Object.assign(Error('disk error'),{code:'EIO'});
      return rename(from,to);
    });
    throw Object.assign(Error(issue.message),{issue});
  });
  const failed=await J.wait(first.id);
  assert.equal(failed.status,'failed');
  assert.deepEqual(failed.error,issue);
  assert.deepEqual(readFromPeer(first.id),failed);
  assert.deepEqual(J.status(peer.id).error,issue);
  assert.deepEqual(readFromPeer(peer.id),J.status(peer.id));
});

test('progress delivered outside the drain promise can lose one mailbox safely',async t=>{
  const first=J.start('render',spec),second=J.start('render',spec);
  const rename=fs.renameSync;
  t.mock.method(renderer,'frame',async(_spec,_settings,signal,notify)=>{
    t.mock.method(fs,'renameSync',(from,to)=>{
      if(path.dirname(to)===steps(first.id))throw Object.assign(Error('disk error'),{code:'EIO'});
      return rename(from,to);
    });
    await new Promise(resolve=>setImmediate(()=>{
      notify(47,'Worker update');
      resolve();
    }));
    signal.throwIfAborted();
    return frame();
  });
  assert.equal((await J.wait(first.id)).error.code,'EIO');
  assert.equal((await J.wait(second.id)).status,'complete');
});

test('a full cache during final notification leaves a local failure and releases the group',async t=>{
  const first=J.start('render',spec);
  const write=fs.writeFileSync;
  const receipt=frame();
  t.mock.method(renderer,'frame',async()=>{
    t.mock.method(fs,'writeFileSync',(file,...args)=>{
      if(file.startsWith(store.address('jobs/'+first.id)))throw Object.assign(Error('full'),{code:'ENOSPC'});
      return write(file,...args);
    });
    return receipt;
  });
  const failed=await J.wait(first.id);
  assert.equal(failed.status,'failed');
  assert.equal(failed.error.code,'ENOSPC');
  const retry=J.start('render',spec);
  assert.equal(retry.shared,false);
  assert.equal(J.cancel(retry.id).status,'canceled');
});

test('timer cancellation survives an unwritable job record and aborts the last subscriber',async t=>{
  const {id}=J.start('render',spec);
  let aborted=false;
  t.mock.method(renderer,'frame',async(_spec,_settings,signal)=>{
    const rename=fs.renameSync;
    t.mock.method(fs,'renameSync',(from,to)=>{
      if(to===terminal(id))throw Object.assign(Error('fixture'),{code:'EIO'});
      return rename(from,to);
    });
    store.write(store.address('jobs/'+id+'.cancel'),'cancel');
    await once(signal,'abort');
    aborted=true;
    signal.throwIfAborted();
  });
  await until(()=>aborted);
  assert.equal(J.status(id).status,'canceled');
  assert.equal(readFromPeer(id).status,'canceled');
});

test('shutdown cancels every pending handle even if cancellation cannot be persisted',t=>{
  const list=[J.start('render',spec),J.start('render',spec),J.start('render',other)];
  t.mock.method(fs,'writeFileSync',()=>{throw Object.assign(Error('full'),{code:'ENOSPC'})});
  J.shutdown();
  for(const {id} of list)assert.equal(J.status(id).status,'canceled');
});

test('scene cache hits leave the verified index alone and a failed miss never publishes it',async t=>{
  const worker=require('../worker.cjs');
  const scene=require('../../library/scenes/engine.js').create();
  const data=fs.readFileSync(path.resolve(store.root,'library',require('../../library/previews.js').plates[0].file));
  // Inject the stock and native boundary before loading the renderer.
  t.mock.method(store,'source',file=>store.sha(file));
  t.mock.method(worker,'lease',async()=>()=>{});
  const render=t.mock.method(worker,'render',async()=>data);
  const R=require('../scene-renderer.cjs');
  t.after(()=>delete require.cache[require.resolve('../scene-renderer.cjs')]);
  const rename=fs.renameSync;
  const writes=[];
  t.mock.method(fs,'renameSync',(from,to)=>{
    if(path.dirname(to)===store.address('cache'))writes.push(to);
    return rename(from,to);
  });
  const run=()=>R.frame(scene,{width:720,quality:'preview'},new AbortController().signal,()=>{},'CPU');
  const first=await run();
  assert.equal(first.receipt.cached,false);
  const {key,sha256}=first.receipt;
  const index=store.address('cache/'+key+'.json');
  assert.deepEqual(store.json(index),{key,sha256});
  assert.equal((await run()).receipt.cached,true);
  assert.deepEqual(writes,[index]);
  assert.equal(render.mock.callCount(),1);
  fs.writeFileSync(index,JSON.stringify({key:'wrong',sha256}));
  assert.equal((await run()).receipt.cached,false);
  assert.deepEqual(store.json(index),{key,sha256});
  assert.deepEqual(writes,[index,index]);
  fs.unlinkSync(index);
  render.mock.mockImplementation(async()=>{throw Error('fixture failure')});
  await assert.rejects(run(),/fixture failure/);
  assert.equal(fs.existsSync(index),false);
});
