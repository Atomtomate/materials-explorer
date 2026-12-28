'use strict';
// A field photograph here is always a render of the whole frozen model with
// a border. Exclude every other component only for the path-depth and meter rigs.
const assert=require('node:assert/strict');
const path=require('node:path');
const {source,hash,json}=require('./measure.cjs');
const survey='91b87fd463d956eeea1a0d82162417179e11dfdda375803793dc5efebc7665e0';
const root=process.env.T2_HATCH || 'D:/Constellate-render-cache/TideGate/joint/hatch-3';
const fixtures={
  harbour:[36,[384,0,1024,252]], west:[32,[0,0,448,144]],
  depth:[96,[720,24,944,216]], ripple:[64,[700,344,984,468]], meter:[128,[0,0,384,192]],
  chord:[384,[848,8,944,72]],watch:[36,[748,0,1004,152]]
};
const keys={dawn:[22.5,8.2,6.35,.65], day:[38,37,10.4,.59], night:[119,29,1.75,1.56]};
function reference(){
  const file=path.join(root,'survey.json');
  assert.equal(hash(file),survey);
  const manifest=json(file).source;
  for(const [name,sha] of Object.entries(manifest))
    assert.equal(hash(path.join(root,'code/scenes/tide_gate',name)),sha,name);
  assert.equal(hash(source('module.py')),manifest['sky/module.py']);
  return manifest;
}
function current(map){
  for(const [k,v] of Object.entries(map)) assert.equal(hash(source(k)),v,k);
}
function check(rec,manifest,device){
  if(rec.panel==='watch')return require('./accept.cjs').check(rec,device);
  const [panel,variant,mood='dawn',depth='0',seed='1827']=rec.tag.split('-');
  assert.equal(rec.survey,survey);
  assert.equal(rec.panel,panel);
  assert.equal(rec.mood,mood);
  assert.equal(rec.field.mood,mood);
  assert.equal(rec.seed,+seed);
  assert.equal(rec.volumeBounces,+depth);
  assert.equal(rec.biased,false);
  assert.deepEqual(rec.device,device);
  assert.equal(rec.exposure,0);
  assert.equal(rec.clampIndirect,36);
  assert.deepEqual([rec.samples,rec.crop],fixtures[panel]);
  const s=rec.natural;
  if(panel==='chord'){
    assert.equal(s.energy,0);
    assert.equal(rec.maxBounces,0);
    assert.equal(rec.backdrop,'unscattered paths only');
  }else assert.deepEqual([s.azimuth,s.elevation,s.energy,s.angle],keys[mood]);
  assert.equal(rec.field.emitters,0);
  assert.equal(rec.field.state,variant==='clear'?'control':'field');
  assert.equal(rec.field.volumes,({clear:0,base:23,plug:24,layout:34,crown:34,towers:42,spire:42,tight:42,ledge:42})[variant]);
  if(variant!=='clear'){
    assert.equal(rec.field.phase,'HG');
    assert.equal(rec.field.g,.56);
    assert.equal(rec.field.peakPerMetre,.13);
  }
  if(['layout','crown','towers','spire'].includes(variant)){
    assert.equal(rec.field.treatment,variant);
    assert(rec.studySource['cumulus.py']);
  }
  if(['towers','spire'].includes(variant))assert(rec.studySource['spire.py']);
  if(variant==='tight'||variant==='ledge'){
    assert.equal(rec.field.treatment,variant==='tight'?'spire':'ledge');
    assert.equal(rec.field.boundaryFaces,50);
    assert(rec.studySource['tight.py'] && rec.studySource['spire.py']);
  }
  if(variant==='plug'){
    assert.deepEqual(rec.field.plug,[165,398,63,23,21,17]);
    assert.equal(rec.field.plugBoundary,50);
    assert.equal(rec.field.newFacePairs,0);
    assert(rec.studySource['slot.py']&&rec.studySource['tight.py']);
  }
  assert(rec.renderSeconds>0 && rec.startDelay>=0);
  assert(Object.values(rec.lights).every(v=>v===(mood!=='day')));
  if(panel==='meter'){
    assert.equal(rec.backdrop,'black');
    assert.equal(rec.maxBounces,0);
    assert.deepEqual(rec.size,[384,192]);
    assert.deepEqual(rec.camera,{at:[0,5,6],direction:[0,0,-1],span:32});
  }else{
    assert.deepEqual(rec.size,[1024,576]);
    assert.deepEqual(rec.camera,[[0,-3.4,1.64],[0,15,1.8608],32]);
  }
  for(const [k,v] of Object.entries(rec.source)) assert.equal(v,manifest[k],k);
  // Some modules can already be imported in a multi-image Blender process.
  // Check parts actually built, separately from all imported file hashes.
  const scene=['air','water','glass','signal','fluids','dust','city','ferry','cascade','port','frame','quay','gardens'];
  const field=['harbour','ripple','west'].includes(panel);
  assert.deepEqual(Object.keys(rec.parts).sort(),field ? [...scene].sort():[]);
  if(field)for(const k of Object.keys(manifest))
    if(k!=='sky/module.py' && !k.startsWith('bench/')) assert.equal(rec.source[k],manifest[k],k);
  current(rec.studySource);
}
function held(a,b,allowed=[]){
  for(const key of ['mood','view','camera','device','version','lights','size','seed','samples',
                    'volumeBounces','exposure','clampIndirect','natural','parts','objects',
                    'materials','vertices','faces','lightgroups','panel','crop','biased','field',
                    'survey','maxBounces','backdrop']){
    if(!allowed.includes(key)) assert.deepEqual(a[key],b[key],a.tag+' ~ '+b.tag+' '+key);
  }
}
module.exports={survey,fixtures,keys,reference,current,check,held};
