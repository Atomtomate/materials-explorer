'use strict';
// node --test composer/qa/bench-readings.test.cjs checks the delivered PNGs.
// During a bake use node composer/qa/bench-readings.test.cjs --draft or --local.
const {test,before} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const R = require('./bench-readings.cjs');
const fixture = require('../../library/trial/bench.json');
const draft = process.argv.includes('--draft');
const dir = draft || process.argv.includes('--local')
  ? path.resolve(__dirname,'../../.work/bench',draft?'draft':'')
  : path.resolve(__dirname,'../../../../../output/nocturne/bench-study');
const read = file => fs.readFileSync(path.join(dir,file));
const images = {};
const shots = ['high-left','high-right','low-left','low-right'];
const bare = ['high-left-bare','high-right-bare'];
let report;

before(async()=>{
  report = JSON.parse(read('readings.json'));
  assert.equal(report.draft,draft);
  assert.deepEqual(Object.keys(report.shots).sort(),shots);
  assert.deepEqual(Object.keys(report.bare).sort(),bare);
  for(const key of [...shots,...bare]) images[key] = await R.decode(read(key+'.png'));
});

test('four cuff pictures and two bare oak controls retain their exact RGB pixels',()=>{
  for(const [key,item] of Object.entries({...report.shots,...report.bare})) {
    const image = images[key];
    assert.deepEqual([image.width,image.height],item.size,key);
    assert.equal(image.width,fixture[draft?'draft':'final'].width);
    assert.equal(image.rgbSHA256,item.rgbSHA256,key);
  }
  assert.equal(new Set(Object.values(images).map(x=>x.rgbSHA256)).size,6);
  for(const view of ['high','low']) {
    const left=report.shots[view+'-left'], right=report.shots[view+'-right'];
    for(const k of ['size','crop','pivot','tip','dial','marks']) assert.deepEqual(left[k],right[k],view+' '+k);
    // The target and horizontal span come from the independent camera plan.
    const matrix = report.matrices[view];
    const {targetMm:[cx,cy,cz],yawDeg,spanAtTargetMm} = fixture.views[view];
    const yaw = yawDeg*Math.PI/180;
    for(const f of [-.5,0,.5]) {
      const d = f*spanAtTargetMm;
      const [x,y] = R.project(matrix,cx+d*Math.cos(yaw),cy,cz-d*Math.sin(yaw));
      assert(Math.abs(x-left.size[0]*(.5+f))<.01 && Math.abs(y-left.size[1]/2)<.01);
    }
    // Reproject the saved 65% hand and scale using their independent heights.
    function check(pixel,angle,radius,depth) {
      const theta = angle*Math.PI/180;
      const [x,y]=R.project(matrix,radius*Math.sin(theta),depth-6,-radius*Math.cos(theta));
      assert(Math.hypot(x-pixel[0],y-pixel[1])<.01);
    }
    check(left.pivot,0,0,9);
    check(left.tip,40.5,14.42,9.48);
    for(const value of [0,25,50,65,75,100]) check(left.marks[value],2.7*value-135,14.74,8.14);
  }
  assert.notDeepEqual(report.matrices.high,report.matrices.low);
});

test('the raised cuff darkens opposite oak patches under the two lights, with a clear control',()=>{
  const {high} = report.matrices;
  const result = R.shadows(images,high);
  assert.deepEqual(result,report.shadow);
  const {left,right,control} = result.patches;
  assert(left.right.dropPct > left.left.dropPct+15,'Right key should darken the left patch');
  assert(right.left.dropPct > right.right.dropPct+15,'Left key should darken the right patch');
  for(const light of ['left','right']) {
    assert(Math.abs(control[light].dropPct)<5,'Control drift under '+light);
    for(const patch of Object.values(result.inner)) assert(patch[light].dropPct>25,'Missing shared shadow');
  }
  const empty = {...images,'high-left':images['high-left-bare'],'high-right':images['high-right-bare']};
  for(const p of Object.values(R.shadows(empty,high).patches)) assert.deepEqual([p.left.dropPct,p.right.dropPct],[0,0]);
});

test('each camera records a light-dependent change across the optical path and metal rim',()=>{
  for(const view of ['high','low']) {
    const a=images[view+'-left'], b=images[view+'-right'];
    const matrix=report.matrices[view], {dial}=report.shots[view+'-left'];
    const result=R.reflections(a,b,matrix,dial);
    assert.deepEqual(result,report.reflection[view]);
    assert(result.bezel.mae>8 && result.glass.mae>1,view);
    const [west,east] = result.bezel.halfDeltas;
    assert(west>5 && east< -5,view+' metal highlights should swap sides');
    for(const part of Object.values(R.reflections(a,a,matrix,dial))) assert.equal(part.mae,0);
  }
  const {high,low}=report.reflection;
  assert(low.glass.left.p95>high.glass.left.p95+10,'Low view should catch the left key');
  assert(low.glass.right.p95<high.glass.right.p95-10,'Glare should recede under the right key');
});

// Recompute the angular result on the actual distributed pixels. Only the
// independent check against the local version of Lanczos needs a tolerance.
async function proof(id,record,crop,width) {
  const {file,fileSHA256,rgbSHA256}=record;
  const bytes=read(file), image=await R.decode(bytes);
  assert.equal(R.hash(bytes),fileSHA256);
  assert.equal(image.rgbSHA256,rgbSHA256);
  const fresh=await R.decode(await R.sample(images[id],crop,width));
  assert.deepEqual([image.width,image.height],[fresh.width,fresh.height]);
  let sum=0;
  for(let i=0;i<image.data.length;i++) sum+=Math.abs(image.data[i]-fresh.data[i]);
  assert(sum/image.data.length<.5,file+' crop differs');
  return R.pointer(image,report.matrices[id.split('-')[0]],{...report.shots[id],crop});
}

test('all twelve size proofs come from the full assembly crops and reproduce the ray measurements',async()=>{
  assert.deepEqual(report.widths,[560,360,240]);
  assert.equal(report.reading,require('../../library/scenes/examples/cuff.json').values['gauge.reading']);
  assert.equal(report.expectedAngleDeg,40.5);
  for(const [id,shot] of Object.entries(report.shots)) {
    assert.deepEqual(shot.samples.map(s=>s.width),report.widths);
    for(const sample of shot.samples) {
      const {file,fileSHA256,rgbSHA256,...measurements}=sample;
      assert.equal(file,'samples/'+id+'-'+sample.width+'.png');
      assert.deepEqual(await proof(id,sample,shot.crop,sample.width),measurements);
      assert(Math.abs(sample.angleDeg-report.expectedAngleDeg)<10,file+' pointer direction');
      assert(sample.contrast>30,file+' pointer contrast');
    }
    if(id==='low-left')continue;
    const trial=await R.sensitivity(images[id],report.matrices[id.split('-')[0]],shot);
    for(const edge of ['top','bottom']) {
      const saved=shot.sensitivity[edge];
      assert(Math.abs(saved.angleDeg-report.expectedAngleDeg)<10,id+' '+edge);
      assert(Math.abs(saved.angleDeg-trial[edge].angleDeg)<5 && Math.abs(saved.margin-trial[edge].margin)<5);
    }
  }
});

test('a single added source row exposes the competing reflection in the low-left 240 px proof',async()=>{
  const id='low-left', shot=report.shots[id], {width,top,bottom}=shot.sensitivity;
  const [x,y,w,h]=shot.crop;
  assert.equal(width,240);
  for(const [edge,record] of [['top',top],['bottom',bottom]]) {
    assert.equal(record.file,'samples/'+id+'-240-'+edge+'.png');
    const crop=[x,y-(edge==='top'?1:0),w,h+1];
    const values=await proof(id,record,crop,width);
    for(const key of ['height','angleDeg','margin']) assert.equal(values[key],record[key]);
  }
  // The draft uses a different sampling grid. Only the final reverses the peak.
  if(!draft) {
    const original=shot.samples.find(s=>s.width===width);
    assert.deepEqual([top.height,bottom.height],[original.height,original.height]);
    assert(original.margin>0 && original.margin<3);
    assert(top.margin>0 && bottom.margin<0);
    assert(Math.abs(top.angleDeg-bottom.angleDeg)>100);
    assert(Math.abs(bottom.angleDeg-original.rivalAngleDeg)<10);
  }
});
