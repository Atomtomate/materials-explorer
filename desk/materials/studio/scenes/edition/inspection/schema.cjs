'use strict';
// A single registration record per view is shared by the two lighting states.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const M=require('../../model.js');
const targets=require('./targets.json');
const subjects=['star-glass','reading-lamp','atlas'];
const lights={'0615-off':'06:15','0000-on':'00:00'};
const factors=[2,6,18];
const hash=bytes=>crypto.createHash('sha256').update(bytes).digest('hex');
const source=file=>hash(fs.readFileSync(path.join(__dirname,file),'utf8').replace(/\r\n/g,'\n'));
const inputs=()=>({targetsSHA256:source('targets.json'),workerSHA256:source('render.py')});
const file=({subject,frame,factor})=>subject+'/'+frame+'-'+factor;
const url=(id,frame,factor)=>factor===1?'../edition/frames/'+frame+'.webp':
  '../edition/inspection/frames/'+file({subject:id,frame,factor})+'.webp';

function jobs(config=targets){
  const {width,height,views}=config;
  assert.deepEqual([width,height],[1664,936]);
  assert.deepEqual(Object.keys(views),subjects);
  for(const series of Object.values(views)){
    assert.deepEqual(series.map(v=>v.factor),factors);
    let bounds=[0,0,width,height];
    for(const item of series){
      assert.deepEqual(Object.keys(item).sort(),['check','factor','name','rect']);
      const {rect,name,check}=item;
      assert([name,check].every(s=>typeof s==='string'&&s.trim()));
      assert(Array.isArray(rect)&&rect.length===4&&rect.every(Number.isInteger));
      const [x,y,w,h]=rect, [i,j,a,b]=bounds;
      assert(x>=i&&y>=j&&w>0&&h>0&&x+w<=i+a&&y+h<=j+b,'Each target must lie inside the previous view.');
      bounds=rect;
    }
  }
  // Start with the hardest surfaces in daylight for early reviews.
  return Object.entries(lights).flatMap(([frame,time])=>[...factors].reverse().flatMap(factor=>
    subjects.map(subject=>{
      const view=views[subject].find(v=>v.factor===factor);
      return {subject,frame,document:M.create(time),...view,width:view.rect[2]*factor,height:view.rect[3]*factor};
    })));
}

function registration({rect:[x,y],width:w,height:h,factor:f},r,fixed){
  const {width:W,height:H}=targets;
  const {fullCamera:full,cropCamera:crop,paddingLTRB:pad,probes}=r;
  const [l,t,a,b]=pad;
  const side=Math.max(32,Math.ceil(W*f/36)-w);
  assert.deepEqual(pad,[Math.min(side,x*f),Math.min(32,y*f),Math.min(side,(W-x)*f-w),Math.min(32,(H-y)*f-h)]);
  const X=x*f-l,Y=y*f-t, W2=w+l+a,H2=h+t+b;
  assert(X>=0&&Y>=0&&X+W2<=W*f&&Y+H2<=H*f);
  assert.deepEqual(full.resolution,[W,H]);
  assert.deepEqual(crop.resolution,[W2,H2]);
  assert.equal(full.sensorWidthMm,36);
  assert.equal(full.shiftX,0);
  assert([full.shiftY,crop.sensorWidthMm,crop.shiftX,crop.shiftY].every(Number.isFinite));
  assert(Math.abs(full.shiftY-fixed.shiftY)<=1e-7);
  assert(Math.abs(crop.sensorWidthMm-36*W2/(W*f))<1e-5);
  assert(Math.abs(crop.shiftX*W2-(X+W2/2-W*f/2))<.01);
  assert(Math.abs(crop.shiftY*W2-((H/2+W*full.shiftY)*f-Y-H2/2))<.01);
  const pts=[0,w/2,w].flatMap(u=>[0,h/2,h].map(v=>[u,v])).concat([[.5,.5],[w-.5,h-.5]]);
  assert.deepEqual(probes.map(p=>p.targetPx),pts);
  const dist=([u,v],[p,q])=>Math.hypot(u-p,v-q);
  const errors=probes.map(({targetPx:p,mappedFullPx:q,cropPx:s,errorPx:e})=>{
    for(const pt of [q,s])assert(Array.isArray(pt)&&pt.length===2&&pt.every(Number.isFinite));
    assert(Number.isFinite(e)&&e>=0);
    const d=Math.max(dist(p,q),dist(p,s),dist(q,s));
    assert(Math.abs(d-e)<1e-7&&d<.1,'View moved relative to the full room');
    return e;
  });
  assert.equal(r.maxErrorPx,Math.max(...errors));
}

function settings(s,fixed,threads,samples){
  assert(Number.isInteger(threads)&&threads>0&&threads<=8);
  assert(Number.isInteger(samples)&&samples>=1);
  assert(Number.isFinite(s.lensMm)&&Math.abs(s.lensMm-fixed.lensMm)<1e-6);
  assert.deepEqual(s,{engine:'CYCLES',threads,samples,seed:fixed.seed,denoise:true,adaptive:false,
    maxBounces:6,glossyBounces:3,diffuseBounces:2,transmissionBounces:5,clampIndirect:7,
    skySize:[1536,1536],transform:fixed.transform,look:fixed.look,exposureEV:fixed.exposureEV,
    eyeMm:fixed.eyeMm,lensMm:s.lensMm});
}
function verify(index,room){
  assert.equal(index.version,'nocturne.inspections@1');
  for(const [key,value] of Object.entries(inputs()))assert.equal(index[key],value,'Stale '+key);
  assert.equal(room.edition,'studies');
  require('../device.cjs').same(index.device,room.device);
  assert.equal(index.sourceSHA256,room.sourceSHA256);
  assert.equal(index.geometrySHA256,room.fixed.geometrySHA256);
  assert.equal(index.renderer,room.renderer);
  assert.equal(index.buildHash,room.buildHash);
  assert.deepEqual(index.libraries,room.libraries);
  assert.equal(index.settings.samples,room.samples);
  settings(index.settings,room.fixed,index.settings.threads,index.settings.samples);
  assert.deepEqual(Object.keys(index.scale),subjects);
  for(const id of subjects){
    const {point,depthMm,mmPerPixel,surface,label}=index.scale[id];
    const [x,y,w,h]=targets.views[id].at(-1).rect;
    assert(Array.isArray(point)&&point.length===2&&point.every(Number.isFinite));
    assert(point[0]>=x&&point[0]<x+w&&point[1]>=y&&point[1]<y+h,'Reference outside inspection');
    assert(Number.isFinite(depthMm)&&depthMm>0&&Number.isFinite(mmPerPixel)&&mmPerPixel>0);
    assert(Math.abs(depthMm*36/(targets.width*index.settings.lensMm)-mmPerPixel)<1e-7,'Inconsistent scale');
    assert([label,surface].every(s=>typeof s==='string'&&s.trim()));
  }
  const list=jobs();
  assert.deepEqual(Object.keys(index.images).sort(),list.map(file).sort());
  assert.equal(Object.keys(index.cameras).length,subjects.length*factors.length);
  for(const task of list){
    const {frame,subject,factor,document}=task;
    const base=room.frames[frame], record=index.images[file(task)];
    assert.deepEqual(document,base.document);
    assert.equal(record.rigSHA256,base.rigSHA256);
    assert.equal(record.roomSHA256,base.webpSHA256);
    assert.deepEqual([record.width,record.height],[task.width,task.height]);
    for(const key of ['pngSHA256','rgbSHA256','webpSHA256'])assert.match(record[key],/^[a-f0-9]{64}$/);
    registration(task,index.cameras[subject+'/'+factor],room.fixed);
  }
  for(const key of ['rgbSHA256','webpSHA256'])
    assert.equal(new Set(Object.values(index.images).map(r=>r[key])).size,list.length,'Repeated view');
  return index;
}
module.exports={targets,subjects,lights,factors,hash,inputs,jobs,file,url,settings,registration,verify};
