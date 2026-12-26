#!/usr/bin/env node
'use strict';
// Run from the Studio with node composer/qa/scene-plates.cjs. During a bake,
// --partial allows unpublished cases only. Never render, fill a cache or write.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('sharp');
const {root,sha,digest}=require('../store.cjs');
const sources=require('../../patterns/references.json');

async function inspectImage(plate,host,settings){
  const {file,sha256}=plate;
  assert.match(sha256,/^[a-f0-9]{64}$/);
  const folder=host==='station'?'station/plates/':'plates/';
  assert.equal(file,folder+host+'-'+sha256.slice(0,20)+'.webp','Unexpected plate path for '+file);
  const bytes=fs.readFileSync(path.join(root,'library',file));
  assert.equal(sha(bytes),sha256,'Damaged plate '+file);
  assert.equal(bytes.readUInt32LE(4)+8,bytes.length,'Incorrect WebP length in '+file);
  const image=sharp(bytes,{failOn:'warning',limitInputPixels:settings.width*settings.height});
  const {format,width,height,pages}=await image.metadata();
  assert.deepEqual([format,width,height,pages??1],['webp',settings.width,settings.height,1],file);
  // A valid header alone is insufficient if the compressed frame is truncated.
  await image.raw().toBuffer();
}

// Independently replay the comparison, reference shelf and editor entry points.
// Some samples intentionally share an image (inherited and explicit stock).
function coverage(planned,seen,I,S,station){
  const base=I.create();
  const matrix=station?I.matrix():['control','cuff','cabinet'].flatMap(host=>
    I.matrix().map(spec=>I.patch(spec,I.hostChanges(host))));
  const recipes=I.catalog.recipes.filter(r=>r.reference);
  const references=recipes.map(r=>I.patch(base,r.changes));
  assert.equal(matrix.length,station?20:60);
  assert.equal(new Set(matrix.map(S.identity)).size,matrix.length);
  assert.equal(recipes.length,7);
  assert.deepEqual(recipes.map(r=>r.reference).sort(),sources.map(r=>r.id).sort(),'Unmatched source references');
  assert.equal(new Set(references.map(S.identity)).size,7);
  function covered(spec){
    const id=S.identity(spec);
    assert.ok(planned.has(id),'Baker omitted '+JSON.stringify(spec.values));
    const plate=seen.get(id);
    assert.equal(S.bundled(spec),plate??null,'Wrong runtime mapping for '+id);
    assert.equal(S.preview(spec),plate?.file??null,'Wrong preview for '+id);
    return Boolean(plate);
  }
  const axes=I.keys.map(key=>{
    const choices=I.samples(base,key);
    assert.ok(choices.length,'No samples for '+key);
    return choices.map(value=>covered(I.patch(base,{[key]:value})));
  });
  const count=items=>items.filter(Boolean).length+'/'+items.length;
  const prefix=station?'station':'cuff';
  return {comparisons:count(matrix.map(covered)),references:count(references.map(covered)),
    [prefix+'Controls']:count(axes.map(choices=>choices.every(Boolean))),[prefix+'Samples']:count(axes.flat()),
    ...(station?{examples:count(['station','ruby','green'].map(name=>covered(require('../../library/station/examples/'+name+'.json'))))}:{})};
}

async function verify({partial=false,station=false}={}){
  const {cases}=station?require('../bake-station.cjs'):require('../bake-instrument.cjs');
  const {I,S,R}=station?require('../station.cjs'):{
    I:require('../../library/scenes/engine.js'),S:require('../../library/runtime.js'),R:require('../scene-renderer.cjs')
  };
  const pack=station?require('../../library/station/previews.js'):require('../../library/previews.js');
  const {plates,build,model,...settings}=pack;
  assert.equal(model,I.catalog.model);
  assert.deepEqual(settings,S.settings(),'Unexpected preview settings');
  // Hash source, lettering, stock maps and encoder versions from the local build.
  const current=R.build();
  assert.deepEqual(build,current,'Stale renderer inputs');
  assert.equal(digest(build),digest(current),'Renderer fingerprint changed');
  const list=cases(),planned=new Map(list.map(c=>[S.identity(c.spec),c]));
  assert.equal(planned.size,list.length,'Repeated identity in the bake plan');
  assert.ok(plates.length,'Empty preview registry');
  const seen=new Map(),keys=new Set(),images=new Map();
  for(const plate of plates){
    const {changes,renderKey,sha256,file}=plate;
    const spec=I.create(changes),id=S.identity(spec),expected=planned.get(id);
    assert.ok(expected,'Unplanned plate '+file);
    assert.deepEqual(changes,expected.changes,'Unexpected replay inputs for '+file);
    assert.ok(!seen.has(id),'Repeated plate identity for '+file);
    assert.ok(!keys.has(renderKey),'Repeated render key for '+file);
    assert.equal(renderKey,R.renderKey(expected.spec,settings,current),'Stale render key for '+file);
    assert.equal(S.bundled(expected.spec),plate,'Wrong bundled entry for '+file);
    assert.equal(S.preview(expected.spec),file,'Wrong preview path for '+file);
    // Opposite endpoints of the azimuth slider describe the same light direction.
    const direction=spec.values['light.azimuthDeg']===-180
      ?S.identity(I.patch(spec,{'light.azimuthDeg':180})):id;
    if(images.has(sha256))assert.equal(images.get(sha256),direction,'Reused image for a different scene '+file);
    await inspectImage(plate,changes['scene.host'],settings);
    seen.set(id,plate);
    keys.add(renderKey);
    images.set(sha256,direction);
  }
  const report={plates:seen.size+'/'+planned.size,images:images.size,build:digest(current),...coverage(planned,seen,I,S,station)};
  if(!partial&&seen.size!==planned.size){
    const missing=list.filter(c=>!seen.has(S.identity(c.spec)));
    assert.fail('Incomplete offline pack '+JSON.stringify(report)+'\nFirst missing cases '+
      JSON.stringify(missing.slice(0,3).map(c=>c.changes)));
  }
  return report;
}

module.exports={verify};
if(require.main===module){
  const args=process.argv.slice(2);
  assert.ok(args.every(a=>['--partial','--station'].includes(a)),'Usage: node composer/qa/scene-plates.cjs [--station] [--partial]');
  verify({partial:args.includes('--partial'),station:args.includes('--station')}).then(report=>console.log(JSON.stringify(report,null,2)))
    .catch(error=>{console.error(error);process.exitCode=1});
}
