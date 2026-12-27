'use strict';
// node composer/qa/cycles-native.cjs · requires the prepared local renderer.
// Isolate all images from the normal user cache. Repeat each request to verify
// the stored result remains associated with the same backend.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('sharp');
const folder=path.resolve(__dirname,'../../.work');
fs.mkdirSync(folder,{recursive:true});
process.env.NOCTURNE_CACHE=fs.mkdtempSync(path.join(folder,'cycles-smoke-'));
const cycles=require('../cycles.cjs');
const I=require('../../library/scenes/engine.js');
const P=require('../../library/placement/engine.js');
const station=require('../station.cjs');
const cabinet=require('../design.js');
const settings=require('../runtime.js');
const option={quality:'preview',width:720};
const examples=[
  ['cabinet',require('../renderer.cjs'),cabinet.create(),settings.settings(option)],
  ['instrument',require('../scene-renderer.cjs'),I.create({'gauge.reading':38}),option],
  ['station',station.R,station.I.create({'gauge.reading':42}),option],
  ['placement',require('../placement-renderer.cjs'),P.create(I.create({'gauge.reading':62}),
    {camera:'low',support:'bench',light:'left',lateralMm:7}),option]
];
async function main(names){
  const selected=await cycles.resolve();
  console.log('Selected',selected);
  const signal=new AbortController().signal;
  assert(names.every(n=>examples.some(([name])=>name===n)),'Choose cabinet, instrument, station or placement.');
  const results=[];
  for(const [name,R,spec,opts] of examples){
    if(names.length&&!names.includes(name))continue;
    const confirmations=[];
    const frame=await R.frame(spec,opts,signal,(_,stage)=>{
      if(stage.includes(' · ')&&stage.includes(selected.backend))confirmations.push(stage);
    });
    assert.equal(frame.receipt.cached,false);
    assert.equal(frame.renderer.device,selected.backend);
    assert.equal(frame.receipt.device,selected.backend);
    assert(confirmations.some(s=>s.includes(selected.device)),name+' missing device confirmation');
    if(name==='placement'){
      const measured=await R.check(spec,opts,signal);
      assert.deepEqual(frame.receipt.report,measured);
      assert.equal(measured.renderer.device,selected.backend);
    }
    const meta=await sharp(frame.data).metadata();
    assert.equal(meta.width,720);
    const replay=await R.frame(spec,opts,signal,()=>{});
    assert(replay.receipt.cached&&replay.data.equals(frame.data));
    assert.deepEqual(replay.renderer,frame.renderer);
    const record={name,...selected,width:meta.width,height:meta.height,sha256:frame.receipt.sha256};
    results.push(record);
    fs.writeFileSync(path.join(process.env.NOCTURNE_CACHE,'results.json'),JSON.stringify(results,null,2));
    console.log('Verified',name,confirmations[0],record.sha256);
  }
  console.log('Reports in',process.env.NOCTURNE_CACHE);
}
main(process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
