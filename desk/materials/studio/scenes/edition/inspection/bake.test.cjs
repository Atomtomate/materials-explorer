'use strict';
// This suite exercises the packer's evidence checks. It never launches Blender.
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const M=require('../../model.js');
const E=require('../runner.cjs');
const S=require('./schema.cjs');
const B=require('./bake.cjs');
const digest=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const fingerprint=name=>digest(fs.readFileSync(path.join(__dirname,name),'utf8').replace(/\r\n/g,'\n'));
const inputs=()=>({targetsSHA256:fingerprint('targets.json'),workerSHA256:fingerprint('render.py')});
const tasks=S.jobs();
const ids=['star-glass','reading-lamp','atlas'];
const frames={'0615-off':'06:15','0000-on':'00:00'};
const factors=[2,6,18];
const fixed={eyeMm:[0,310,1200],shiftY:-.1018242,lensMm:37.679424,exposureEV:1,seed:23,
  transform:'AgX',look:'AgX - Medium High Contrast',geometrySHA256:digest('revised geometry')};
const settings={engine:'CYCLES',threads:6,samples:28,denoise:true,adaptive:false,maxBounces:6,
  glossyBounces:3,diffuseBounces:2,transmissionBounces:5,clampIndirect:7,skySize:[1536,1536],
  transform:fixed.transform,look:fixed.look,exposureEV:fixed.exposureEV,seed:fixed.seed,
  eyeMm:[...fixed.eyeMm],lensMm:fixed.lensMm};

// Calculate the sub-gate from millimetres on the 36 mm film, independently
// of the validator. Include a small, measurable reprojection residual.
function camera({rect:[x,y,w,h],factor:f},padding){
  const [W,H]=[1664,936], pitch=36/W;
  const [l,t,r,b]=padding||[x,y,W-x-w,H-y-h].map(space=>Math.min(32,space*f));
  const width=w*f, height=h*f, rw=width+l+r, rh=height+t+b;
  const cx=x+(w+(r-l)/f)/2, cy=y+(h+(b-t)/f)/2;
  const sensor=rw*pitch/f, shiftY=Math.fround((300-940.5/2)/1672);
  const pts=[];
  for(const u of [0,width/2,width])for(const v of [0,height/2,height])pts.push([u,v]);
  pts.push([.5,.5],[width-.5,height-.5]);
  return {
    fullCamera:{resolution:[W,H],sensorWidthMm:36,shiftX:0,shiftY},
    cropCamera:{resolution:[rw,rh],sensorWidthMm:Math.fround(sensor),
      shiftX:Math.fround((cx-W/2)*pitch/sensor),shiftY:Math.fround(((H/2-cy)*pitch+36*shiftY)/sensor)},
    paddingLTRB:[l,t,r,b],maxErrorPx:1/512,
    probes:pts.map(([u,v])=>({targetPx:[u,v],mappedFullPx:[u+1/1024,v],cropPx:[u-1/1024,v],errorPx:1/512}))
  };
}

function fixture(){
  const sourceSHA256=digest('study inputs');
  const build={renderer:'5.2.0',buildHash:'fixture',libraries:{numpy:'fixture',Pillow:'fixture'}};
  const room={edition:'studies',sourceSHA256,...structuredClone(build),fixed:structuredClone(fixed),samples:28,frames:{}};
  const cameras={},images={};
  for(const [frame,time] of Object.entries(frames)){
    const document=M.create(time), {rig}=M.resolve(document);
    room.frames[frame]={document,rigSHA256:digest(JSON.stringify(rig,null,2)+'\n'),webpSHA256:digest('room '+frame)};
  }
  for(const task of tasks){
    const {frame,subject,factor,width,height}=task,key=S.file(task),base=room.frames[frame];
    cameras[subject+'/'+factor]??=camera(task);
    images[key]={width,height,roomSHA256:base.webpSHA256,rigSHA256:base.rigSHA256,
      pngSHA256:digest('png '+key),webpSHA256:digest('webp '+key),rgbSHA256:digest('rgb '+key)};
  }
  const scale=Object.fromEntries(ids.map(id=>{
    const [x,y,w,h]=S.targets.views[id].at(-1).rect;
    return [id,{point:[x+w/2,y+h/2],depthMm:1000,mmPerPixel:36000/(1664*fixed.lensMm),surface:id,label:id}];
  }));
  return {room,index:{version:'nocturne.inspections@1',...inputs(),sourceSHA256,...build,
    geometrySHA256:fixed.geometrySHA256,settings:structuredClone(settings),images,cameras,scale}};
}

test('published inspections must use the exact same device as the room',()=>{
  const {room,index}=fixture();
  room.device={backend:'CUDA',name:'Fixture',...require('../device.cjs').drivers()};
  assert.throws(()=>S.verify(index,room));
  index.device={...room.device};
  S.verify(index,room);
  index.device.helperSHA256='0'.repeat(64);
  assert.throws(()=>S.verify(index,room));
  delete room.device;
  assert.throws(()=>S.verify(index,room));
});

test('the reference scale belongs to the macro view and matches the optical depth',()=>{
  for(const patch of [{point:[0,0]},{depthMm:-1},{mmPerPixel:1},{surface:''}]){
    const {room,index}=fixture();
    Object.assign(index.scale.atlas,patch);
    assert.throws(()=>S.verify(index,room));
  }
});

test('inspection CLI bounds the serial batch and excludes render flags from read-only checks',()=>{
  for(const args of [[],['help'],['--help']])assert.deepEqual(B.parse(args),{command:'help'});
  assert.deepEqual(B.parse(['bake']),{command:'bake',threads:6,samples:28,limit:18,fresh:false});
  assert.deepEqual(B.parse(['bake','--samples','4096','--threads','8','--fresh','--limit','1']),
    {command:'bake',threads:8,samples:4096,limit:1,fresh:true});
  assert.equal(B.parse(['pack','--threads','1']).threads,1);
  assert.equal(B.parse(['check']).command,'check');
  for(const args of [['other'],['bake','--threads'],['bake','--fresh','--fresh'],
    ['bake','--limit','2','--limit','1'],['pack','--samples','28'],['pack','--fresh'],
    ['pack','--limit','1'],['check','--threads','1'],['bake','--output','here']])
    assert.throws(()=>B.parse(args),args.join(' '));
  for(const [flag,max] of [['--limit',18],['--threads',8],['--samples',4096]])
    for(const n of ['0','-1','1.5','2e1',String(max+1)])assert.throws(()=>B.parse(['bake',flag,n]),flag+' '+n);
});

test('three studies, two resolved lights and three nested gates have distinct native paths',()=>{
  assert.deepEqual(S.inputs(),inputs());
  assert.deepEqual(S.targets,JSON.parse(fs.readFileSync(path.join(__dirname,'targets.json'),'utf8')));
  assert.deepEqual(S.jobs(),tasks);
  assert.deepEqual([S.subjects,S.lights,S.factors],[ids,frames,factors]);
  const order=Object.keys(frames).flatMap(frame=>[18,6,2].flatMap(f=>ids.map(id=>id+'/'+frame+'-'+f)));
  assert.deepEqual(tasks.map(S.file),order);
  assert.equal(new Set(order).size,18);
  for(const task of tasks){
    const {subject,frame,factor,rect:[,,w,h],document}=task;
    assert.deepEqual(document,M.create(frames[frame]));
    assert.equal(M.resolve(document).frame,frame);
    assert.deepEqual([task.width,task.height],[w*factor,h*factor]);
    assert.equal(S.url(subject,frame,1),'../edition/frames/'+frame+'.webp');
    assert.equal(S.url(subject,frame,factor),'../edition/inspection/frames/'+S.file(task)+'.webp');
    const r=camera(task);
    S.registration(task,r,fixed);
    if(factor===2){
      const clipped={'star-glass':1,'reading-lamp':2,atlas:3}[subject];
      assert.equal(r.paddingLTRB[clipped],0);
      if(subject==='reading-lamp')assert(task.height>task.width);
    }
  }
});

test('a later crop must fit its immediate parent, including integer pixel edges',()=>{
  for(const mutate of [
    c=>c.height--,c=>delete c.views.atlas,c=>c.views.extra=[],c=>c.views.atlas.reverse(),
    c=>c.views.atlas[1].subject='reading-lamp',c=>c.views.atlas[1].frame='wrong',
    c=>c.views.atlas[1].document=M.create('00:00'),c=>c.views.atlas[1].factor=2,c=>c.views.atlas[2].check=' ',c=>c.views.atlas[0].name='',
    c=>c.views['star-glass'][0].rect[1]=-1,c=>c.views['reading-lamp'][0].rect[2]++,
    c=>c.views.atlas[0].rect[3]++,c=>c.views.atlas[2].rect[2]=0,c=>c.views.atlas[2].rect[1]+=.5,
    c=>c.views.atlas[1].rect.pop(),c=>c.views.atlas[2].rect[0]=c.views.atlas[1].rect[0]-1,
    c=>c.views.atlas[2].rect[1]=c.views.atlas[1].rect[1]-1,
    c=>c.views.atlas[2].rect[0]=c.views.atlas[1].rect[0]+c.views.atlas[1].rect[2]-c.views.atlas[2].rect[2]+1
  ]){
    const data=structuredClone(S.targets);
    mutate(data);
    assert.throws(()=>S.jobs(data),String(mutate));
  }
});

test('reject shifted film gates, incorrect margins and falsely reported probe errors',()=>{
  const task=tasks.find(t=>t.subject==='reading-lamp'&&t.factor===2);
  // A mathematically consistent gate with no compositor padding is not this worker's output.
  assert.throws(()=>S.registration(task,camera(task,[0,0,0,0]),fixed));
  // An extremely narrow field needs more horizontal margin to meet Blender's 1 mm sensor limit.
  const narrow={factor:18,rect:[0,0,10,20],width:180,height:360};
  S.registration(narrow,camera(narrow,[0,0,652,32]),fixed);
  assert.throws(()=>S.registration(narrow,camera(narrow,[0,0,32,32]),fixed));
  for(const mutate of [
    c=>c.fullCamera.resolution.reverse(),c=>c.fullCamera.sensorWidthMm=35,
    c=>c.fullCamera.shiftX=.01,c=>c.fullCamera.shiftY+=.02,
    c=>c.fullCamera.shiftY=String(c.fullCamera.shiftY),c=>c.cropCamera.shiftX=String(c.cropCamera.shiftX),
    c=>c.cropCamera.sensorWidthMm=36,c=>c.cropCamera.resolution.reverse(),
    c=>c.cropCamera.shiftX+=.001,c=>c.cropCamera.shiftY+=.001,
    c=>c.paddingLTRB[0]=-1,c=>c.paddingLTRB[1]=.5,c=>c.paddingLTRB[2]=1,c=>c.paddingLTRB.pop(),
    c=>c.probes.pop(),c=>c.probes.reverse(),c=>c.probes[9].targetPx=[0,0],
    c=>c.probes[0].mappedFullPx[0]++,c=>c.probes[4].cropPx[1]++,
    c=>c.probes[0].mappedFullPx[1]=null,c=>c.probes[1].cropPx=c.probes[1].cropPx.map(String),
    c=>c.probes[3].cropPx.push(0),c=>c.probes[4].errorPx=String(c.probes[4].errorPx),
    c=>c.probes[5].errorPx=0,c=>c.maxErrorPx=0,
    c=>{ // Each projection is close to the target, but they disagree by more than 0.1 px.
      const p=c.probes[0]; p.cropPx=[.0625,0]; p.mappedFullPx=[-.0625,0]; p.errorPx=c.maxErrorPx=.125;
    }
  ]){
    const r=camera(task);
    mutate(r);
    assert.throws(()=>S.registration(task,r,fixed),String(mutate));
  }
});

test('the published index binds all views to the revised room, worker, camera, settings and light',()=>{
  const data=fixture();
  const day='atlas/0615-off-6',night='atlas/0000-on-6';
  assert.equal(S.verify(data.index,data.room),data.index);
  for(const change of [
    i=>i.version='old',i=>i.targetsSHA256=digest('old crops'),i=>i.workerSHA256=digest('old worker'),
    i=>i.sourceSHA256=digest('old study'),i=>i.geometrySHA256=digest('other geometry'),
    i=>i.renderer='5.1',i=>i.buildHash='stale',i=>i.libraries.Pillow='older',
    i=>i.settings.lensMm=String(fixed.lensMm),
    (_,r)=>r.edition='original',(_,r)=>r.frames['0615-off'].document=M.create('00:00'),
    i=>delete i.cameras['atlas/6'],i=>i.cameras.extra={},i=>i.cameras['atlas/6']=i.cameras['star-glass/6'],
    i=>delete i.images[day],i=>i.images.extra=i.images[day],i=>i.images[day].height++,
    i=>i.images[day].rigSHA256=i.images[night].rigSHA256,
    i=>i.images[day].roomSHA256=i.images[night].roomSHA256,
    i=>{[i.images[day],i.images[night]]=[i.images[night],i.images[day]];},
    ...['pngSHA256','rgbSHA256','webpSHA256'].map(key=>i=>i.images[day][key]='bad'),
    ...['rgbSHA256','webpSHA256'].map(key=>i=>i.images[day][key]=i.images[night][key]),
    ...Object.entries({threads:9,samples:6,seed:24,lensMm:35,eyeMm:[1,310,1200],exposureEV:1.05,
      transform:'Standard',look:'None',engine:'EEVEE',skySize:[768,768],adaptive:true,denoise:false,
      transmissionBounces:3,maxBounces:12,glossyBounces:5,diffuseBounces:3,clampIndirect:3})
      .map(([key,v])=>i=>i.settings[key]=v)
  ]){
    const {index,room}=structuredClone(data);
    change(index,room);
    assert.throws(()=>S.verify(index,room),String(change));
  }
});

test('native RGB survives PNG to lossless WebP, wrong bytes and wrong decoded pixels fail independently',async()=>{
  const width=7,height=5;
  const raw={width,height,channels:3};
  const rgb=Buffer.from(Array.from({length:width*height*3},(_,i)=>(i*47+29)%256));
  const png=await sharp(rgb,{raw}).png().toBuffer();
  const webp=await sharp(png).webp({lossless:true,effort:5}).toBuffer();
  const record={width,height,pngSHA256:digest(png),webpSHA256:digest(webp),rgbSHA256:digest(rgb)};
  await B.pixels(png,record,'png');
  await B.pixels(webp,record,'webp');
  assert.deepEqual(await sharp(webp).raw().toBuffer(),rgb);
  await assert.rejects(B.pixels(webp,{...record,webpSHA256:digest(png)},'webp'),/Changed webp file/);
  await assert.rejects(B.pixels(png,{...record,width:height,height:width},'png'));
  const other=Buffer.from(rgb);
  other[other.length-1]^=1;
  const replaced=await sharp(other,{raw}).png().toBuffer();
  await assert.rejects(B.pixels(replaced,{...record,pngSHA256:digest(replaced)},'png'),/Changed RGB values/);
  const alpha=await sharp(png).ensureAlpha().png().toBuffer();
  await assert.rejects(B.pixels(alpha,{...record,pngSHA256:digest(alpha)},'png'));
  const marked=await sharp(png).withExif({IFD0:{Artist:'fixture'}}).webp({lossless:true}).toBuffer();
  assert((await sharp(marked).metadata()).exif);
  await assert.rejects(B.pixels(marked,{...record,webpSHA256:digest(marked)},'webp'));
  await assert.rejects(B.pixels(png,{...record,webpSHA256:digest(png)},'webp'));
});

test('cache reads compare current study inputs and the resolved rig before reusing a native image',async t=>{
  // Intercept just the two reads. No worker, prepared stock or cache directory is required.
  const task=tasks.find(t=>t.subject==='atlas'&&t.factor===2);
  const opts={threads:6,samples:28};
  const sources={original:digest('reference'),runner:'153bc31afc274a29e0832fa6827aed409aedf13d8bb088f64960ac473e87a9c5',revisions:{atlas:digest('leaf edges')}};
  const plan={...M.resolve(task.document),sources,sourceSHA256:digest(JSON.stringify(sources))};
  const guard={...inputs(),sourceSHA256:plan.sourceSHA256};
  const png=await sharp({create:{width:task.width,height:task.height,channels:3,background:'#395478'}}).png().toBuffer();
  const good={...task,...guard,...opts,checkOnly:false,sources,room:plan.room,rig:plan.rig,fixed,settings,
    registration:camera(task),pngSHA256:digest(png),rgbSHA256:digest(await sharp(png).raw().toBuffer())};
  let report=good,reads=0;
  t.mock.method(E,'planFor',(doc,options)=>{
    assert.deepEqual(doc,task.document);
    assert.deepEqual(options,{threads:opts.threads});
    return plan;
  });
  const read=fs.readFileSync;
  const prefix=path.resolve(__dirname,'../../../.work/observatory-supervision/zoom',S.file(task));
  t.mock.method(fs,'readFileSync',(p,...args)=>{
    if(p===prefix+'.json')return JSON.stringify(report);
    if(p===prefix+'.png'){reads++;return png;}
    return read(p,...args);
  });
  assert.deepEqual(await B.load(task,opts,guard),{r:good,png});
  assert.equal(reads,1);
  for(const [key,value] of Object.entries({checkOnly:true,frame:'0000-on',document:M.create('00:00'),
    threads:4,samples:6,sourceSHA256:digest('other room'),sources:{},rig:{},room:{},
    subject:'star-glass',factor:6,rect:[0,0,10,10],workerSHA256:digest('stale worker'),
    targetsSHA256:digest('stale targets')})){
    report={...good,[key]:value};
    await assert.rejects(B.load(task,opts,guard),new RegExp('Mismatched '+key));
  }
  report=good;
  plan.sourceSHA256=digest('input changed mid-batch');
  await assert.rejects(B.load(task,opts,guard),/room changed/);
  assert.equal(reads,1,'bad metadata must be rejected before the image is read');
  plan.sourceSHA256=guard.sourceSHA256;
  const D=require('../device.cjs');
  const device={backend:'CUDA',name:'Fixture',...D.drivers()};
  report=D.seal(good,device);
  assert.deepEqual(await B.load(task,opts,{...guard,device}),{r:report,png});
  await assert.rejects(B.load(task,opts,{...guard,device:{...device,name:'Other'}}),/device/);
  report.reportSHA256='0'.repeat(64);
  await assert.rejects(B.load(task,opts,{...guard,device}),/digest/);
});

test('inspection directory rejects incomplete sets, unrelated entries and swapped light files',async t=>{
  const {room,index}=fixture();
  const dir=path.join(__dirname,'in-memory');
  const files=['index.json',...ids,...tasks.map(task=>S.file(task)+'.webp')];
  const list=files.map(name=>({
    name:path.basename(name), parentPath:path.dirname(path.join(dir,name)),
    isFile:()=>!ids.includes(name),isDirectory:()=>ids.includes(name)
  }));
  let entries=list,readImages=0;
  const read=fs.readFileSync,scan=fs.readdirSync;
  t.mock.method(fs,'readdirSync',(base,...args)=>base===dir?entries:scan(base,...args));
  t.mock.method(fs,'readFileSync',(p,...args)=>{
    if(p===path.join(dir,'index.json'))return JSON.stringify(index);
    if(typeof p!=='string'||!p.startsWith(dir+path.sep))return read(p,...args);
    readImages++;
    // Same subject, factor and dimensions. Only the light differs.
    const key=S.file(tasks[0]).replace('0615-off','0000-on');
    const other=Buffer.from('webp '+key);
    assert.equal(digest(other),index.images[key].webpSHA256);
    return other;
  });
  for(entries of [list.slice(0,-1),[...list,{...list[0],name:'notes.txt'}],
    list.map((e,i)=>i===0?{...e,isFile:()=>false}:e)]){
    await assert.rejects(B.inspect(dir,room),{code:'ERR_ASSERTION'});
  }
  assert.equal(readImages,0);
  entries=list;
  await assert.rejects(B.inspect(dir,room),/Changed webp file/);
  assert.equal(readImages,1);
});

test('six earlier 6× and 18× studies preserve the actual rendered pixels and field of view',async()=>{
  const dir=path.resolve(__dirname,'../../inventory/proofs');
  const archive=require(path.join(dir,'early.json'));
  const history=require('../../inventory/reviews.json').studies;
  assert.deepEqual([archive.frame,archive.settings.seed,archive.settings.samples],['0615-off',23,12]);
  assert.equal(Object.keys(archive.images).length,6);
  for(const id of ids){
    const series=Object.entries(archive.images).filter(([,v])=>v.subject===id);
    assert.deepEqual(series.map(([,v])=>v.factor).sort((a,b)=>a-b),[6,18]);
    for(const [name,v] of series){
      assert.match(name,/^[a-z-]+-early\.webp$/);
      assert(history.find(s=>s.id===id).history.some(h=>h.proof==='proofs/'+name));
      const {rect}=tasks.find(t=>t.subject===id&&t.factor===v.factor);
      const [x,y,w,h]=rect;
      const shift=id==='reading-lamp'&&v.factor===6?10:0;
      assert.deepEqual(v.rect,[x-shift,y,w,h]);
      assert(v.maxErrorPx>=0&&v.maxErrorPx<.003);
      const bytes=fs.readFileSync(path.join(dir,name)),image=sharp(bytes);
      assert.equal(digest(bytes),v.webpSHA256);
      const {data,info}=await image.raw().toBuffer({resolveWithObject:true});
      assert.deepEqual([info.width,info.height,info.channels],[w*v.factor,h*v.factor,3]);
      assert.deepEqual([v.width,v.height],[info.width,info.height]);
      assert.equal(digest(data),v.rgbSHA256);
    }
  }
});

const directory=path.join(__dirname,'frames');
test('published inspections decode and match the registered room', {
  skip:fs.existsSync(directory)?false:'Inspection frames have not been published'
},async()=>{
  const room=await require('../bake.cjs').check();
  const index=await B.inspect(directory,room);
  assert.equal(Object.keys(index.images).length,18);
});
