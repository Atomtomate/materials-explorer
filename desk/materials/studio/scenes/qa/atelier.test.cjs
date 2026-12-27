'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {test}=require('node:test');
const {createHash}=require('node:crypto');
const M=require('../model.js');
const A=require('../commands.cjs');
const P=require('../trial/prints.cjs');
const S=require('../trial/stage.cjs');
const {execute}=require('../../composer/operations.cjs');
const hash=b=>createHash('sha256').update(b).digest('hex');
const scene=path.resolve(__dirname,'..');
const read=f=>fs.readFileSync(path.join(scene,f));
const installed=fs.existsSync(path.join(scene,'atelier','index.json'));

test('time, lamp and locks resolve to just one job for each physical state',()=>{
  const ref={dir:scene,record:{fixed:{},inputs:'room',stageSHA256:'subject'},stage:'room.blend'};
  const run=P.config(['bake','north-window','--masters','--device','CUDA']);
  const unique=new Map();
  for(const {time} of M.entries){
    for(const mode of ['auto','on','off']){
      const doc={...M.create(time,mode),locks:['mood.lamp','mood.time']};
      const snapshot=JSON.stringify(doc),job=P.setup(run,ref,doc);
      const frame=M.resolve(doc).frame;
      assert.equal(job.frame,frame);
      assert.equal(job.task.surfaces,frame==='0615-off');
      assert.equal(!!job.task.blend,['0615-off','0000-on'].includes(frame));
      assert.equal(job.task.backend,'CUDA');
      assert.equal(job.task.samples,28);
      assert.equal(job.task.width,1664);
      assert.equal(job.task.rig.reading.on,frame.endsWith('-on'));
      if(unique.has(frame))assert.deepEqual(unique.get(frame),job.task);
      unique.set(frame,job.task);
      assert.equal(JSON.stringify(doc),snapshot);
    }
  }
  assert.equal(unique.size,36);
  const draft=P.config(['proof','room','19:45','on','--draft']);
  assert.equal(P.setup(draft,ref,draft.doc).task.width,960);
});

test('labels, render bounds and lamp settings are validated before using Blender',()=>{
  for(const bad of ['','../folder','a/sub','a\\sub','.',undefined,42]){
    assert.throws(()=>S.pathFor(bad));
  }
  assert.equal(path.dirname(S.pathFor('north-2')),S.base);
  for(const args of [['--device','none'],['--batch','0'],['--threads','61'],['--limit','37'],['--path','a']])
    assert.throws(()=>P.config(['bake','study',...args]));
  assert.throws(()=>P.config(['proof','study','08:20','on']));
  assert.throws(()=>P.config(['print','study','06:15','brighter']));
  assert.throws(()=>P.config(['pack','study','--draft']));
});

test('paintings have independent credit, original hashes and the correct automatic lamp',()=>{
  const manifest=JSON.parse(read('paintings/index.json'));
  assert.equal(manifest.generator,'ImageGen');
  assert.equal(Object.keys(manifest.pictures).length,3);
  const expected=['06:15','19:45','00:00'].map(t=>M.resolve(M.create(t)).frame);
  for(const id of expected){
    const pic=manifest.pictures[id];
    assert.match(pic.originalSHA256,/^[a-f0-9]{64}$/);
    assert.equal(hash(read('paintings/'+id+'.webp')),pic.webpSHA256);
    assert.notEqual(pic.webpSHA256,pic.originalSHA256);
  }
});

test('the published prints and first model use different images and independent readings',{skip:!installed},()=>{
  const index=JSON.parse(read('atelier/index.json'));
  const original=JSON.parse(read('frames/index.json'));
  const live=require('../atelier/samples.js'),control=require('../frames/samples.js');
  assert.notEqual(index.fixed.geometrySHA256,original.fixed.geometrySHA256);
  assert.deepEqual(live.patches,control.patches);
  for(const field of ['eyeMm','lensMm','shiftY','seed','exposureEV','transform','look']){
    assert.deepEqual(index.fixed[field],original.fixed[field]);
  }
  for(const {time} of M.entries){
    for(const lamp of ['on','off','auto']){
      const doc=M.create(time,lamp),now=A.resolve(doc),other=M.resolve(doc);
      assert.equal(now.preview,'scenes/frames/'+now.frame+'.webp');
      assert.deepEqual(now.rig,other.rig);
      const item=now.atelier;
      assert.equal(item.version,index.version);
      assert.equal(item.preview,'scenes/atelier/'+now.frame+'.webp');
      assert.equal(item.geometrySHA256,index.fixed.geometrySHA256);
      assert.equal(item.webpSHA256,hash(read('atelier/'+now.frame+'.webp')));
      assert.notEqual(item.webpSHA256,original.frames[now.frame].webpSHA256);
      assert.deepEqual(Object.values(item.relativeLuminancePercent),live.values[now.frame]);
      assert.deepEqual(Object.values(now.relativeLuminancePercent),control.values[now.frame]);
      assert.equal(item.reading.source,other.rig.reading.source);
      assert.equal(item.reading.on,other.rig.reading.on);
    }
    const a=M.create(time,'off'),b=M.create(time,'on');
    const changed=execute('diff',{a,b});
    assert.deepEqual(changed.frames.map(item=>item.atelier.reading.on),[false,true]);
    assert.deepEqual(changed.frames.map(item=>item.atelier),[A.resolve(a).atelier,A.resolve(b).atelier]);
  }
});

test('the setting sun reflects from the crystal face in both lamp states',{skip:!installed},async()=>{
  // The cut crystal's flat face looks directly at the eye (binary.py).
  // Infer its normal from the camera and measured centre rather than
  // hard-coding the location of the highlight seen in the finished print.
  const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
  const index=JSON.parse(read('atelier/index.json'));
  const {gatePx:[gx,gy],focalPx:f,horizonPx:h}=M.room.camera;
  const {width:w,height:t}=index;
  const [u,v]=index.fixed.framing.glass;
  const q=[(.5-u)*gx/f,(v*gy-h)/f,1];
  const n=q.map(k=>k/Math.hypot(...q));
  const sun=index.frames['1915-off'].light.sun;
  assert(sun.energy>0&&sun.elevation===1);
  const c=sun.direction.reduce((sum,k,i)=>sum+k*n[i],0);
  const r=n.map((k,i)=>2*c*k-sun.direction[i]);
  const x=w*(.5-f*r[0]/(gx*r[2])),y=t*(h+f*r[1]/r[2])/gy;
  // Measure the warm glint without counting the cool white stars. A circle
  // wider than the sun disc includes the diffuse outer edge and bloom.
  const radius=Math.ceil((f*w/gx)*Math.tan(sun.diameter*Math.PI/180)*.86);
  const left=Math.floor(x-radius),top=Math.floor(y-radius),side=2*radius+1;
  async function glint(id){
    const rgb=await sharp(read('atelier/'+id+'.webp')).extract({left,top,width:side,height:side})
      .removeAlpha().toColourspace('srgb').raw().toBuffer();
    let sx=0,sy=0,mass=0;
    for(let i=0;i<side*side;i++){
      const dx=left+i%side+.5-x,dy=top+Math.floor(i/side)+.5-y;
      if(Math.hypot(dx,dy)>radius)continue;
      const red=rgb[3*i],blue=rgb[3*i+2];
      const amber=Math.max(0,red-170)*Math.max(0,Math.min(1,(red-blue)/35));
      sx+=amber*dx;sy+=amber*dy;mass+=amber;
    }
    return {mass,distance:mass?Math.hypot(sx,sy)/mass:Infinity};
  }
  for(const power of ['off','on']){
    const [before,peak,after]=await Promise.all(['1830','1915','1945'].map(time=>glint(time+'-'+power)));
    assert(peak.mass>50000&&peak.mass>10*Math.max(before.mass,after.mass),'Isolate the reflection from adjacent hours');
    assert(peak.distance<2,'Sun reflection misses the predicted point by '+peak.distance+' px');
  }
});
