'use strict';
// Reuse one locked model across the clock. Full daylight, all lamp pairs and
// every crop use the same camera rays and the same guide for the brushwork.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const {withoutRunData}=require('../../composer/scene-trial.cjs');
const M=require('../model.js');
const {all}=require('./render.cjs');

function suite({
  S=require('./stage.cjs'),render=require('./brush.cjs').render,
  files=['brush.cjs','surfaces.cjs'],version='nocturne.room-print@1',
  destination='atelier',symbol='StarGlassAtelier',controls=null,
  lampSources=['Reading lamp','Lamp return'],
  profiles={draft:{width:960,samples:10},final:{width:1664,samples:28}}
}={}){
  const final=profiles.final;
  const meter=require('./sample.cjs').meter(final.width);
  const {hash,digest,json,write}=S;
  const read=f=>fs.readFileSync(f);
  const sourceHash=f=>hash(read(path.join(__dirname,f)).toString('utf8').replace(/\r\n/g,'\n'));
  const encoder={quality:95,effort:5,smartSubsample:true};
  const ink=()=>({files:Object.fromEntries(files.map(s=>[s,sourceHash(s)])),
     sharp:sharp.versions.sharp,vips:sharp.versions.vips,webp:sharp.versions.webp,encoder});
  const loadedInk=ink();
  const folder=(ref,profile)=>path.join(ref.dir,profile);
  const cycles=require('../../composer/cycles.cjs');
  function config(argv){
    const [cmd,label,...args]=argv;
    assert(['bake','pack','proof','print','check'].includes(cmd));
    if(cmd==='check')return {cmd};
    const run={cmd,label,profile:'final',threads:6,backend:cycles.preference(),limit:36,batch:2,masters:false};
    if(cmd==='proof'||cmd==='print')run.doc=M.create(args.shift(),args.shift()||'auto');
    while(args.length){
      const arg=args.shift();
      switch(arg){
        case '--draft':run.profile='draft';break;
        case '--device':assert(args.length,'Missing device');run.backend=cycles.preference(args.shift());break;
        case '--threads':run.threads=Number(args.shift());break;
        case '--limit':run.limit=Number(args.shift());break;
        case '--batch':run.batch=Number(args.shift());break;
        case '--masters':run.masters=true;break;
        default:throw Error('Unknown option: '+arg);
      }
    }
    for(const [key,upper] of [['threads',8],['limit',36],['batch',6]])
      assert(Number.isInteger(run[key])&&run[key]>0&&run[key]<=upper,key+' outside range');
    if(cmd==='pack')assert.equal(run.profile,'final');
    return run;
  }
  const canonical=new Map(all().map(doc=>[M.resolve(doc).frame,doc]));
  function setup(run,ref,doc){
    // Locks and the source of the lamp switch do not affect pixels. Keep one
    // report per physical state even if the request used a manual override.
    const {spec,frame,rig,room}=M.resolve(canonical.get(M.resolve(doc).frame));
    const {profile,threads,backend}=run;
    const dir=folder(ref,profile),where=path.join(dir,frame);
    const guide=path.join(dir,'0615-off-surfaces.exr');
    const fixed=ref.record.fixed;
    const inputs=ref.record.inputs;
    const plan={version,profile,frame,document:spec,room,rig,threads,backend,...profiles[profile],
      inputs,stageSHA256:ref.record.stageSHA256,sourceSHA256:inputs};
    const png=where+'.png',evidence=where+'.worker.json',report=where+'.json';
    const keep=['0615-off','0000-on'].includes(frame)&&run.masters;
    const task={...plan,stage:ref.stage,output:png,evidence,surfaces:frame==='0615-off',
      ...(controls?{controls:true}:{}),...(keep?{blend:where+'.blend'}:{})};
    return {dir,where,ref,plan,task,guide,png,report,evidence,fixed,frame};
  }
  function verifyModel(job,record){
    const saved=record.plan?.threads;
    if(Number.isInteger(saved)&&saved>=1&&saved<=8)
      assert.equal(job.plan.threads,saved,'Different thread count in '+job.frame+'. Use --threads '+saved+' to match the saved render.');
    assert.deepEqual(record.plan,job.plan,'Different profile or scene in '+job.frame);
    assert.deepEqual(record.pass.fixed,job.fixed,'A subject moved at '+job.frame);
    assert.deepEqual(record.pass.studyDefaults,job.ref.record.studyDefaults);
    assert.equal(record.pass.renderer,job.ref.record.renderer);
    assert.equal(record.pass.buildHash,job.ref.record.buildHash);
    assert.equal(record.pass.rig.reading.on,job.plan.rig.reading.on);
    assert.equal(record.pass.rig.sun.kelvin,job.plan.rig.sun.kelvin);
    assert.equal(record.pass.rig.sun.elevation,job.plan.rig.sun.elevation);
    assert.equal(record.pass.rig.sun.azimuth,job.plan.rig.sun.azimuth);
    assert.equal(hash(read(job.png)),record.pngSHA256,'Different input frame');
    assert.equal(record.guideSHA256,hash(read(job.guide)),'Different depth/normal guide');
    if(job.task.blend)assert.equal(hash(read(job.task.blend)),record.blendSHA256);
    controls?.verifyInput(job,record);
  }
  async function impression(job,record){
    const out=job.where+'-paint.png';
    await render(job.png,job.guide,out,record.pass.rig.sky);
    const img=sharp(out),{width,height}=await img.metadata();
    assert.equal(width,job.plan.width);
    assert.equal(height,job.plan.width*9/16);
    const bytes=await img.webp(encoder).toBuffer();
    fs.writeFileSync(job.where+'.webp',bytes);
    record.printSHA256=hash(read(out));
    record.webpSHA256=hash(bytes);
    if(controls)await controls.print(job,record,render,encoder);
    assert.deepEqual(ink(),loadedInk,'Brush code changed during printing. Restart the print job.');
    record.ink=loadedInk;
    write(job.report,record);
    console.log('Verified',job.frame,record.pass.device,record.webpSHA256.slice(0,14));
  }
  async function accept(job){
    const pass=json(job.evidence);
    const png=withoutRunData(read(job.png));
    fs.writeFileSync(job.png,png);
    const record={plan:job.plan,pass,guideSHA256:hash(read(job.guide)),pngSHA256:hash(png),
      ...(job.task.blend?{blendSHA256:hash(read(job.task.blend))}:{})};
    controls?.accept(job,record,withoutRunData);
    verifyModel(job,record);
    await impression(job,record);
  }
  async function cached(job,reprint=false){
    if(!fs.existsSync(job.report))return false;
    const record=json(job.report);
    if(job.task.blend&&!record.blendSHA256){
      verifyModel({...job,task:{...job.task,blend:null}},record);
      // Retain the verified depth/normal guide when adding a packed master.
      // Rewriting the EXR would replace its metadata for every other frame.
      job.task.surfaces=false;
      return false;
    }
    verifyModel(job,record);
    if(reprint||digest(ink())!==digest(record.ink))await impression(job,record);
    else{
      assert.equal(hash(read(job.where+'.webp')),record.webpSHA256);
      assert.equal(hash(read(job.where+'-paint.png')),record.printSHA256);
      controls?.verifyOutput(job,record);
      console.log('Reusing',job.frame);
    }
    return true;
  }
  function forBatch(run,dir){
    // Restoring an existing study keeps its measurements comparable. A new
    // study uses the fastest available default. Printing never starts Python.
    const first=path.join(dir,'0615-off.json');
    const previous=fs.existsSync(first)?json(first).plan.backend:null;
    if(previous){
      assert(cycles.allowed(previous,run.backend),'Existing study uses '+previous+'. Start a new stage for a different device.');
      return {...run,backend:previous};
    }
    if(run.cmd==='print'||run.cmd==='pack')throw Error('Missing first-light render.');
    const selection=cycles.direct(run.backend);
    console.log('Selected',selection.backend,selection.device);
    return {...run,backend:selection.backend};
  }
  async function bake(run){
    const ref=S.get(run.label),dir=folder(ref,run.profile);
    fs.mkdirSync(dir,{recursive:true});
    run=forBatch(run,dir);
    const docs=run.doc?[run.doc]:all().slice(0,run.limit),start=Date.now();
    if(run.doc&&!fs.existsSync(path.join(dir,'0615-off-surfaces.exr'))&&M.resolve(run.doc).frame!=='0615-off')
      docs.unshift(M.create('06:15'));
    let queue=[];
    async function flush(){
      if(!queue.length)return;
      const ids=queue.map(q=>q.frame);
      console.log(new Date().toISOString(),ids.join(' '),'started',run.profile,run.backend);
      S.worker(dir,queue.map(q=>q.task));
      if(ref.record.sources.chamber)
        assert.deepEqual(S.local(),ref.record.sources.chamber.files,'Room code changed during exposure.');
      for(const job of queue)await accept(job);
      queue=[];
      console.log('Elapsed',Math.round((Date.now()-start)/1000),'s');
    }
    for(const doc of docs){
      const job=setup(run,ref,doc);
      if(await cached(job,run.cmd==='print'))continue;
      if(run.cmd==='print')throw Error('No matching physical render for '+job.frame);
      queue.push(job);
      if(queue.length===run.batch)await flush();
    }
    await flush();
  }

  function script(list){
    return meter.script(list).then(code=>code
      .replace('node scenes/cli.cjs pack','the Star Glass print renderer')
      .replace('StarGlassSamples',symbol));
  }
  const release=path.resolve(__dirname,'..',destination);
  async function collect(run){
    const ref=S.get(run.label);
    run=forBatch(run,folder(ref,run.profile));
    const records=new Map(),index={
      version,scene:M.room.id,renderer:ref.record.renderer,buildHash:ref.record.buildHash,
      backend:run.backend,threads:run.threads,width:final.width,height:final.width*9/16,samples:final.samples,
      studyDefaults:ref.record.studyDefaults,inputs:ref.record.inputs,sources:ref.record.sources,
      stageSHA256:ref.record.stageSHA256,fixed:ref.record.fixed,ink:ink(),frames:{}
    };
    for(const doc of all()){
      const job=setup(run,ref,doc),record=json(job.report);
      verifyModel(job,record);
      assert.deepEqual(record.ink,index.ink);
      if(controls){
        index.fields??=record.pass.fields;
        assert.deepEqual(record.pass.fields,index.fields);
      }
      index.device??=record.pass.device;
      assert.equal(record.pass.device,index.device);
      index.guideSHA256??=record.guideSHA256;
      assert.equal(record.guideSHA256,index.guideSHA256);
      const bytes=read(job.where+'.webp');
      assert.equal(hash(bytes),record.webpSHA256);
      assert.equal(hash(read(job.where+'-paint.png')),record.printSHA256);
      controls?.verifyOutput(job,record);
      records.set(job.frame,bytes);
      index.frames[job.frame]={document:doc,light:record.pass.rig,webpSHA256:record.webpSHA256,
        rgbSourceSHA256:record.pngSHA256,printSHA256:record.printSHA256,
        ...(controls?{controls:record.controls}:{})};
    }
    return {index,records};
  }
  async function check(index,records){
    assert.equal(index.scene,M.room.id);
    assert.equal(index.version,version);
    assert.equal(index.inputs,digest(index.sources));
    assert.equal(index.width,final.width);
    assert.equal(index.height,final.width*9/16);
    assert.equal(index.samples,final.samples);
    assert.match(index.fixed.geometrySHA256,/^[a-f0-9]{64}$/);
    assert.deepEqual(index.fixed.eyeMm,M.room.camera.eyeMm);
    assert.equal(index.fixed.exposureEV,1);
    assert.equal(index.fixed.seed,23);
    assert.equal(Object.keys(index.fixed.contacts).length,6);
    assert(Object.values(index.fixed.contacts).every(x=>x.points>0&&x.maxAbsGapMm<.005));
    assert(index.fixed.lampSaucerClearanceMm>0);
    assert.equal(records.size,36);
    assert.equal(new Set([...records.values()].map(hash)).size,36);
    assert.equal(Object.keys(index.frames).length,36);
    assert.deepEqual(index.ink.files,ink().files,'These prints were made with another brush renderer');
    const meters=new Map();
    for(const doc of all()){
      const {rig,frame}=M.resolve(doc);
      const record=index.frames[frame];
      assert.deepEqual(record.document,doc);
      assert.equal(hash(records.get(frame)),record.webpSHA256);
      assert(record.light.ambientLights['Day star']&&record.light.ambientLights['Niche']);
      assert.equal(record.light.reading.on,rig.reading.on);
      assert.equal(record.light.sun.elevation,rig.sun.elevation);
      assert.equal(record.light.sun.kelvin,rig.sun.kelvin);
      meters.set(frame,await meter.sample(records.get(frame)));
    }
    const pairs=M.entries.map(({time})=>{
      const t=time.replace(':','');
      const off=meters.get(t+'-off'),on=meters.get(t+'-on');
      const {reading:a,...unlit}=index.frames[t+'-off'].light;
      const {reading:b,...lit}=index.frames[t+'-on'].light;
      assert.deepEqual(unlit,lit,'A second light changed at '+time);
      assert(a.power===0&&b.power>0);
      assert(a.dust===0&&b.dust===1);
      assert.deepEqual(Object.keys(a.lights),lampSources);
      assert.deepEqual(Object.keys(b.lights),lampSources);
      for(const name of Object.keys(a.lights)){
        const {power:dark,...first}=a.lights[name],{power:bright,...second}=b.lights[name];
        assert(dark===0&&bright>0);
        assert.deepEqual(first,second,'Changed lamp position, shape or colour');
      }
      const paper=on[4]-off[4],sky=Math.abs(on[0]-off[0]);
      assert(sky<.3,'Unexpected shift in window brightness at '+time);
      assert(paper>1,'Expected a brighter page at '+time);
      return {paper,sky};
    });
    assert(meters.get('0000-on')[4]>2*meters.get('0000-off')[4]);
    assert(meters.get('1200-off')[0]>meters.get('0000-off')[0]);
    console.log('Verified 36 distinct prints with one geometry, camera and exposure.',
      'Largest window change',Math.max(...pairs.map(p=>p.sky)).toFixed(4),
      'smallest atlas gain',Math.min(...pairs.map(p=>p.paper)).toFixed(4));
  }
  async function pack(run){
    const {index,records}=await collect(run);
    await check(index,records);
    const text=await script(records);
    if(controls)await controls.pack(index,meter,folder(S.get(run.label),run.profile),release);
    fs.mkdirSync(release,{recursive:true});
    for(const [key,val] of records)fs.writeFileSync(path.join(release,key+'.webp'),val);
    write(path.join(release,'index.json'),index);
    fs.writeFileSync(path.join(release,'samples.js'),text);
  }
  async function verify(){
    const index=json(path.join(release,'index.json'));
    const records=new Map(all().map(doc=>{
      const {frame}=M.resolve(doc);
      return [frame,read(path.join(release,frame+'.webp'))];
    }));
    await check(index,records);
    if(controls)await controls.verify(index,meter,release);
    assert.equal((await script(records)).trimEnd(),read(path.join(release,'samples.js')).toString('utf8').replace(/\r/g,'').trimEnd());
  }
  async function run(args){
    const options=config(args);
    if(options.cmd==='pack')return pack(options);
    if(options.cmd==='check')return verify();
    return bake(options);
  }
  return {setup,config,check,verify,bake,script,collect,forBatch,run,ink,pack};
}
module.exports={suite,...suite()};
if(require.main===module)module.exports.run(process.argv.slice(2)).catch(err=>{console.error(err);process.exitCode=1;});
