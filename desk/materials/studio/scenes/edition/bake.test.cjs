'use strict';
const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const M=require('../model.js');
const E=require('./runner.cjs');
const B=require('./bake.cjs');
const digest=value=>crypto.createHash('sha256').update(value).digest('hex');
const stamp=x=>digest(JSON.stringify(x));
const json=x=>JSON.stringify(x,null,2)+'\n';
const ids=E.selection();
const original=digest('frozen stock');
const sources={original,runner:'153bc31afc274a29e0832fa6827aed409aedf13d8bb088f64960ac473e87a9c5',revisions:Object.fromEntries(ids.map(id=>{
  const files={'study.py':digest('module '+id)};
  return [id,{files,sha256:stamp(files)}];
}))};
const defaults=Object.fromEntries(ids.map(id=>[id,{level:4}]));
const fixed={
  pieces:1844,vertices:276516,geometrySHA256:'b93df1f1992d716afe93c5d373b144f5a9873226e2f69676cc4bf851b4a4e934',
  contacts:Object.fromEntries(['Lamp foot','Left board','Magnifying glass','Right board','Saucer foot','Spun foot']
    .map(name=>[name,{points:4,maxAbsGapMm:2e-7}])),lampSaucerClearanceMm:22.7693,
  framing:{glass:[.241792,.274457],cup:[.863887,.739403],atlas:[.711801,.805337],bulb:[.859347,.432061]},
  seed:23,eyeMm:[0,310,1200],exposureEV:1,transform:'AgX',look:'AgX - Medium High Contrast',
  lensMm:37.679424,shiftY:-.1018242};
const renderer='5.2.6 LTS';

function planFor(doc,{threads}){
  const {spec,room,frame,rig}=M.resolve(doc);
  return {document:spec,room,frame,rig,only:ids,sources,sourceSHA256:stamp(sources),
    profile:'final',width:1664,samples:28,threads,encoder:{options:{quality:93,effort:6,smartSubsample:true}}};
}
function result(doc,opts,bytes,override={}){
  const plan=planFor(doc,opts),key=plan.frame;
  const r={...plan,renderer,buildHash:'fixture',libraries:{numpy:'fixture',Pillow:'fixture'},
    defaults,fixed:{...fixed,pieces:1960,vertices:560000,geometrySHA256:digest('upgraded room')},
    pngSHA256:digest('png '+key),rgbSHA256:digest('pixels '+key),webpSHA256:digest(bytes||key),...override};
  r.reportSHA256=stamp(r);
  return r;
}
const stub={all:E.all,planFor,verify:E.verify,select:()=>undefined};
function quiet(t){
  t.mock.method(console,'log',()=>{});
  t.mock.method(console,'warn',()=>{});
}

// Use the real exclusive section under a fresh directory. The callback
// replaces Blender, so neither the native renderer nor a device probe runs.
function privateSerial(file,home){
  const source=require('node:fs').readFileSync(file,'utf8')+'\nreturn serial;';
  const load=require('node:module').createRequire(file);
  return require('node:vm').compileFunction(source,['require','module','__dirname'])(load,{exports:{}},home);
}
function interruptedFixture(t){
  quiet(t);
  const root=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'edition-resume-'));
  t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  const home=path.join(root,'scenes','edition'),dir=path.join(root,'.work/star-edition');
  fs.mkdirSync(dir,{recursive:true});
  const worker=require.resolve('./runner.cjs'),serial=privateSerial(worker,home);
  const engine={...stub,render:(doc,opts)=>serial(()=>result(doc,opts))};
  const load=name=>name==='./runner.cjs'?engine:require(name);
  load.resolve=require.resolve;
  const mod={exports:{}};
  vm.compileFunction(fs.readFileSync(require.resolve('./bake.cjs'),'utf8'),['require','module','__dirname'])(load,mod,home);
  return {worker,home,serial,lock:path.join(dir,'render.lock'),run:()=>mod.exports.bake({limit:1})};
}

test('a forced exit inside the actual runner lock is recoverable on the next bake',async t=>{
  const {worker,home,serial,lock,run}=interruptedFixture(t);
  const code='('+privateSerial.toString()+')(...process.argv.slice(1))(()=>process.exit(73))';
  const child=require('node:child_process').spawnSync(process.execPath,['-e',code,worker,home],
    {encoding:'utf8',timeout:30000,windowsHide:true});
  assert.equal(child.status,73,child.stderr);
  assert.equal(fs.readFileSync(lock,'utf8'),String(child.pid));
  await assert.rejects(serial(()=>{}),/An edition worker holds/);
  await run();
  assert(!fs.existsSync(lock));
  await run();
});

test('restart leaves a live, malformed, linked or unprobeable owner in place',async t=>{
  const {lock,run}=interruptedFixture(t);
  for(const pid of [String(process.pid),'','0','-1','012','23\n','1e4','2147483648','unknown']){
    fs.writeFileSync(lock,pid);
    await assert.rejects(run(),/lock/);
    assert.equal(fs.readFileSync(lock,'utf8'),pid);
  }
  fs.writeFileSync(lock,'1234');
  // Sandboxes can deny link creation. Exercise the metadata returned for
  // hard links, symbolic links and filesystems with no stable file ID.
  const stat=fs.lstatSync;
  for(const entry of [{nlink:2n},{isFile:()=>false},{ino:0n}]){
    const probe=t.mock.method(fs,'lstatSync',(file,opts)=>{
      const value=stat(file,opts);
      return file===lock?Object.assign(value,entry):value;
    });
    await assert.rejects(run(),/Unverified/);
    probe.mock.restore();
  }
  t.mock.method(process,'kill',()=>{throw Object.assign(Error(),{code:'EPERM'});});
  await assert.rejects(run(),/may hold/);
  assert.equal(fs.readFileSync(lock,'utf8'),'1234');
});

test('competing recovery, PID reuse and a replaced inode all stop the bake',async t=>{
  const {lock,run}=interruptedFixture(t);
  const claim=lock+'.recover-1234';
  fs.writeFileSync(lock,'1234');
  let probes=0,second;
  t.mock.method(process,'kill',(pid,signal)=>{
    assert.equal(pid,1234);
    assert.equal(signal,0);
    if(++probes===2&&second?.())return true;
    throw Object.assign(Error(),{code:'ESRCH'});
  });
  fs.mkdirSync(claim);
  await assert.rejects(run(),{code:'EEXIST'});
  fs.rmdirSync(claim);
  probes=0;
  second=()=>true;
  await assert.rejects(run(),/may hold/);
  assert.equal(fs.readFileSync(lock,'utf8'),'1234');
  probes=0;
  second=()=>{
    fs.renameSync(lock,lock+'.old');
    fs.writeFileSync(lock,'1234',{flag:'wx'});
  };
  await assert.rejects(run(),/changed during recovery/);
  assert.equal(fs.readFileSync(lock,'utf8'),'1234');
  assert(!fs.existsSync(claim));
});

test('room checks compare the recorded builder files even without prepared textures',t=>{
  const home=fs.mkdtempSync(path.join(require('node:os').tmpdir(),'edition-inputs-'));
  t.after(()=>fs.rmSync(home,{recursive:true,force:true}));
  const index={sources:{revisions:{}}};
  for(const id of ids){
    const folder=path.join(home,id.replaceAll('-','_'));
    fs.mkdirSync(folder);
    fs.writeFileSync(path.join(folder,'study.py'),'# '+id+'\r\n');
    index.sources.revisions[id]={files:{'study.py':digest('# '+id+'\n')}};
  }
  const lamp=path.join(home,'reading_lamp','examples','fitting');
  fs.mkdirSync(lamp,{recursive:true});
  const files=index.sources.revisions['reading-lamp'].files;
  const source='examples/fitting/study.py';
  files[source]=digest('fitted\n');
  fs.writeFileSync(path.join(lamp,'study.py'),'fitted\n');
  assert.doesNotThrow(()=>B.checkStudies(index,home));
  fs.writeFileSync(path.join(lamp,'study.py'),'edited\n');
  assert.throws(()=>B.checkStudies(index,home),/Changed study input reading-lamp\/examples\/fitting/);
  fs.writeFileSync(path.join(lamp,'study.py'),'fitted\n');
  files['missing.py']=digest('');
  assert.throws(()=>B.checkStudies(index,home),/Missing study input/);
  delete files['missing.py'];
  files['../atlas/study.py']=index.sources.revisions.atlas.files['study.py'];
  assert.throws(()=>B.checkStudies(index,home),/Invalid study input name/);
  assert.deepEqual(B.parse(['check','--sources']),{command:'check',sources:true});
  assert.throws(()=>B.parse(['check','--sources','--sources']));
  assert.throws(()=>B.parse(['pack','--sources']));
});

test('the CLI bounds work and rejects duplicate or irrelevant controls',()=>{
  assert.deepEqual(B.parse(['bake','--threads','6','--limit','2']),{command:'bake',threads:6,limit:2,fresh:false});
  assert.equal(B.parse(['bake','--fresh']).fresh,true);
  assert.equal(B.parse(['pack']).threads,6);
  assert.equal(B.parse(['check']).command,'check');
  for(const a of [['bake','--limit','0'],['bake','--limit','37'],['bake','--threads','9'],
    ['pack','--fresh'],['bake','--threads','2','--threads','2'],['check','--threads','2']])
    assert.throws(()=>B.parse(a));
});

test('serial bake retries one failing worker, reuses cached frames and can force a new build',async t=>{
  quiet(t);
  const attempts=[],waits=[];
  let active=0;
  const engine={...stub,render:async(doc,opts)=>{
    assert.equal(active,0);
    active++;
    attempts.push([M.resolve(doc).frame,opts.cache]);
    await Promise.resolve();
    active--;
    if(attempts.length===1)throw Error('Could not render 0615-off\nprocess terminated');
    return result(doc,opts);
  }};
  await B.bake({limit:3},engine,async ms=>waits.push(ms));
  await B.bake({limit:1,fresh:true},engine);
  assert.deepEqual(waits,[5000]);
  assert.deepEqual(attempts,[['0615-off',true],['0615-off',true],['0000-on',true],['0000-off',true],['0615-off',false]]);
});

test('one hardware selection is reused and a changed card halts the series',async t=>{
  quiet(t);
  let probes=0;
  const device={backend:'CUDA',name:'Fixture',...require('./device.cjs').drivers()};
  const engine={...stub,select(){probes++;return device;},render:async(doc,opts)=>{
    assert.deepEqual(opts.device,device);
    return result(doc,opts,null,{device});
  }};
  await B.bake({limit:3},engine);
  assert.equal(probes,1);
  engine.render=async(doc,opts)=>result(doc,opts,null,{device:{...device,name:'Other'}});
  await assert.rejects(B.bake({limit:1},engine),/Mixed Cycles/);
});

test('abort on a second crash, permanent failure, changed source or mixed geometry',async t=>{
  quiet(t);
  let attempts=0;
  const engine={...stub,render:async()=>{attempts++;throw Error('Could not render frame');}};
  await assert.rejects(B.bake({limit:1},engine,async()=>{}),/Could not render/);
  assert.equal(attempts,2);
  engine.render=async()=>{attempts++;throw Error('Could not render frame\nTraceback\nValueError: joint');};
  await assert.rejects(B.bake({limit:1},engine,async()=>{}),/ValueError/);
  assert.equal(attempts,3);
  engine.render=async(doc,opts)=>result(doc,opts,null,M.resolve(doc).frame==='0000-on'?
    {fixed:{...fixed,geometrySHA256:digest('newer revision')}}:{});
  await assert.rejects(B.bake({limit:2},engine),/Mixed fixed/);
  let reads=0;
  engine.planFor=(doc,opts)=>({...planFor(doc,opts),...(++reads===3?{sourceSHA256:digest('changed')}: {})});
  await assert.rejects(B.bake({limit:1},engine),/changed during/);
});

// Synthetic, single-colour observations exercise the real display dimensions,
// Sharp decoder and luminance sampler without invoking Blender or shipping files.
async function fixture(t){
  const scratch=path.resolve(__dirname,'../../.work/star-edition');
  fs.mkdirSync(scratch,{recursive:true});
  const dir=fs.mkdtempSync(path.join(scratch,'bake-test-'));
  const baseDir=path.join(dir,'reference'),stage=path.join(dir,'studies');
  for(const name of [baseDir,stage])fs.mkdirSync(name);
  t.after(()=>{
    for(const name of [baseDir,stage]){
      for(const file of fs.readdirSync(name))fs.unlinkSync(path.join(name,file));
      fs.rmdirSync(name);
    }
    fs.rmdirSync(dir);
  });
  const canvas=i=>sharp({create:{width:1664,height:936,channels:3,
    background:{r:i*3,g:100,b:200-i}}}).webp({lossless:true,effort:0}).toBuffer();
  const frames={},reports=new Map(),initial=new Map();
  for(const [i,doc] of E.all().entries()){
    const {rig,frame}=M.resolve(doc);
    const raw=await canvas(i+1),revised=await canvas(i+37);
    frames[frame]={document:doc,rigSHA256:digest(json(rig)),rgbSHA256:digest('baseline '+i),webpSHA256:digest(raw)};
    initial.set(frame,raw);
    fs.writeFileSync(path.join(baseDir,frame+'.webp'),raw);
    fs.writeFileSync(path.join(stage,frame+'.webp'),revised);
    reports.set(frame,result(doc,{threads:6},revised));
  }
  const base={version:'nocturne.room-frames@1',scene:M.room.id,sourceSHA256:original,
    renderer,width:1664,height:936,samples:28,fixed,frames};
  fs.writeFileSync(path.join(baseDir,'index.json'),json(base));
  fs.writeFileSync(path.join(baseDir,'samples.js'),await B.sampleScript(initial,false));
  const engine={...stub,stem:doc=>path.join(stage,M.resolve(doc).frame),
    readCache:async(prefix,plan)=>{
      const r=reports.get(plan.frame);
      if(!r)throw Error('Missing '+plan.frame);
      E.verify(r,plan);
      return r;
    }};
  return {baseDir,stage,base,engine,reports};
}

test('the portable set verifies all 36 paired frames and both sample-script interfaces',async t=>{
  const {baseDir,stage,base,engine,reports}=await fixture(t);
  const input=await B.inspect(baseDir);
  assert.deepEqual(input,base);
  const {index,packed,script}=await B.prepare(input,6,engine);
  assert.equal(packed.size,36);
  fs.writeFileSync(path.join(stage,'index.json'),json(index));
  fs.writeFileSync(path.join(stage,'samples.js'),script);
  assert.deepEqual(await B.inspect(stage,input),index);
  const browser={},common={module:{exports:{}}};
  vm.runInNewContext(script,browser);
  vm.runInNewContext(script,common);
  const data=browser.StarGlassStudySamples;
  assert.equal(json(data),json(common.module.exports));
  assert.equal(Object.keys(data.values).length,36);
  assert.equal(data.patches.length,5);
  assert.equal(data.values['0000-on'].length,5);
  assert.equal(browser.StarGlassSamples,undefined);
  assert.equal(B.registration(base),index.registrationSHA256);
  const tagged=structuredClone(index);
  tagged.device={backend:'CUDA',name:'Fixture',...require('./device.cjs').drivers()};
  for(const [frame,{reportSHA256,...body}] of reports){
    const data=Object.entries(body).flatMap(pair=>pair[0]==='encoder'?[pair,['device',tagged.device]]:[pair]);
    tagged.frames[frame].reportSHA256=stamp(Object.fromEntries(data));
  }
  B.verifyIndex(tagged,input);
  tagged.device.name='Other';
  assert.throws(()=>B.verifyIndex(tagged,input));
  delete tagged.device;
  assert.throws(()=>B.verifyIndex(tagged,input));
  for(const mutate of [
    i=>{delete i.frames['0000-on'];},i=>{i.frames['0000-on'].rigSHA256=digest('other lamp');},
    i=>{i.fixed.framing.atlas[0]+=.001;},i=>{i.sources.original=digest('stale');},
    i=>{i.defaults.atlas.level=2;},i=>{i.original.indexSHA256=digest('unrelated');},
    i=>{i.frames['0000-on'].reportSHA256=digest('changed');}
  ]){
    const altered=structuredClone(index);
    mutate(altered);
    assert.throws(()=>B.verifyIndex(altered,input));
  }
  fs.writeFileSync(path.join(stage,'samples.js'),script.replace('StarGlassStudySamples','OtherSamples'));
  await assert.rejects(B.inspect(stage,input),/Display samples/);
  const baselineWrong={...input,sourceSHA256:digest('other baseline')};
  await assert.rejects(B.prepare(baselineWrong,6,engine),/Original frame set is stale/);
  await assert.rejects(B.prepare(input,4,engine),/threads/);
  const night=M.create('00:00');
  reports.set('0000-on',result(night,{threads:6},null,{buildHash:'new build'}));
  await assert.rejects(B.prepare(input,6,engine),/Mixed buildHash/);
  reports.delete('0000-on');
  await assert.rejects(B.prepare(input,6,engine),/Missing 0000-on/);
  fs.writeFileSync(path.join(stage,'0615-off.webp'),'wrong');
  await assert.rejects(B.inspect(stage,input),/Wrong WebP/);
});
