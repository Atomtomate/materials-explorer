'use strict';
// Context check only. No harbour render or source changes. The parent
// previews use the original arc, with their own scene and sampling settings.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {read}=require('../../trial/surfaces.cjs');
const {average,inspect,linear}=require('./host-meter.cjs');
const {hash,store}=require('./vessel-meter.cjs');
const {positions}=require('./scale-meter.cjs');
const {locate}=require('./locate.cjs');
const ref=require('./host-measurements.json');
const W=1024,H=576;

function cameraROI(frame){
  const [l,b]=frame.origin;
  const top=frame.gate[1]-b-ref.size[1],s=W/frame.gate[0];
  const project=([x,y])=>[(x+l)*s,(y+top)*s];
  const roi={};
  for(const [key,v] of Object.entries(frame.roi)){
    if(key==='Oil'||key==='Aqua'){
      roi[key]={centre:project(v.centre),near:project(v.near),axis:project(v.axis),halfWidth:v.halfWidth*s};
    }else if(key==='exterior')roi[key]=project(v);
    else roi[key]=v.map(project);
  }
  return {gate:[W,H],size:[W,H],roi,origin:[0,0]};
}

async function current(root,rev,mood){
  const folder=path.join(root,'..','joint',rev);
  const rec=JSON.parse(fs.readFileSync(path.join(folder,mood+'.json'),'utf8'));
  const anchor=ref.frames[mood+'-front-arc'];
  assert.equal(rec.fit.fluids,'cartridge');
  assert.equal(rec.source['fluids/candidate.py'],ref.source['candidate.py']);
  assert.equal(rec.source['fluids/module.py'],ref.hostSources['fluids/module.py']);
  assert.deepEqual(rec.camera,[[0,-3.4,1.64],[0,15,1.8608],32]);
  assert.deepEqual(rec.size,[W,H]);
  assert.equal(rec.seed,ref.seed);
  assert.equal(rec.exposure,0);
  assert.equal(rec.parts.frame.readingLamp,mood!=='day');
  assert.equal(rec.parts.fluids.pilot,mood!=='day');
  assert.deepEqual(rec.device,ref.device);
  const hashes={};
  function file(ext){
    const name=mood+ext,p=path.join(folder,name);
    hashes[name]=hash(p);
    assert.equal(hashes[name],rec.files[name]);
    return p;
  }
  const main=read(file('.exr'),W,H),lamp=read(file('-Pilot.exr'),W,H);
  let peak=0;
  for(const k of ['Linear.R','Linear.G','Linear.B'])
    for(const value of lamp[k])peak=Math.max(peak,Math.abs(value));
  assert.equal(peak===0,mood==='day');
  const rawBox=ch=>average(W,H,i=>['R','G','B'].map(k=>ch['Linear.'+k][i]));
  const raw=rawBox(main),pilot=rawBox(lamp);
  const {data:rgb,info}=await sharp(file('.png')).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[W,H,3]);
  const display=average(W,H,i=>[0,1,2].map(c=>linear(rgb[3*i+c]/255)));
  const projection=cameraROI(anchor);
  const scene=inspect(projection,raw,display);
  const group=inspect(projection,pilot,display);
  const tick=positions({rec:projection,raw,display},W);
  const result={revision:rev,mood,hashes,peakPilotRGB:peak,source:rec.source,
    camera:rec.camera,view:rec.view,seed:rec.seed,samples:rec.samples,size:rec.size,groups:rec.lightgroups,
    azimuth:rec.natural.azimuth,device:rec.device,version:rec.version,
    ticks:[tick.fixed.passed,tick.inward.passed],location:locate({...anchor,...projection},display)};
  for(const k of ['Oil','Aqua']){
    const {dE,colourFraction,wetY,dryY,strongestEdge_mm}=scene[k];
    result[k]={dE,colourFraction,wetY,dryY,strongestEdge_mm,
      wetPilotY:group[k].wetY,dryPilotY:group[k].dryY};
  }
  return result;
}

async function main(){
  const [root,opt]=process.argv.slice(2);
  assert(root);
  const out={};
  for(const rev of ['model-4','model-13'])for(const mood of ['night','day','dawn']){
    const key=rev+'-'+mood;
    const r=out[key]=await current(root,rev,mood);
    const summary=p=>[p.dE,p.strongestEdge_mm,p.colourFraction,p.wetY,p.wetPilotY].map(v=>v.toFixed(3)).join('/');
    console.log(key,r.samples,r.azimuth,summary(r.Oil),summary(r.Aqua),r.ticks.join('/'),r.peakPilotRGB.toFixed(3));
  }
  const target=path.join(root,'pocket','harbour.json');
  if(opt==='--save')store(target,out);
  if(opt==='--check'){
    const rounded=JSON.parse(JSON.stringify(out,(k,v)=>typeof v==='number'?Number(v.toPrecision(8)):v));
    assert.deepEqual(rounded,JSON.parse(fs.readFileSync(target,'utf8')));
  }
}
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
