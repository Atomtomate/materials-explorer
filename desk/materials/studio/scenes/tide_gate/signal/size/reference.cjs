'use strict';
// Check agreement with the coordinator's original, native 1024 px full previews.
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {digest,json,sharp,mean,round}=require('../globe/frames.cjs');
const {read}=require('../../../trial/surfaces.cjs');
const lock=require('./lock.json');
const root=resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/joint/model-4');
const dest=process.argv.includes('--archive')?__dirname:resolve(process.argv[3]||
    'D:/Constellate-render-cache/TideGate/signal/globe-4');
async function run() {
  const {held,moods,frames,prism}=json(join(dest,'readings.json'));
  const reference={};
  for(const mood of ['day','dawn','night']) {
    const tag=mood+'-prism-'+(mood==='day'?'day':'on')+'-1';
    const base=frames[tag];
    const file=join(root,mood+'.json'),rec=json(file);
    assert.equal(rec.seed,base.seed);
    for(const k of ['version','camera','fit','fittings','objects','faces','samples','exposure',
                     'device','volumeBounces','clampIndirect','lightgroups']) assert.deepEqual(rec[k],held[k],k);
    assert.deepEqual(rec.natural,moods[mood]);
    assert.deepEqual(rec.size,held.sensor.parent);
    assert.deepEqual(rec.lights,base.mode);
    for(const [key,h] of Object.entries(lock))
        if(key.startsWith('scenes/')) assert.equal(rec.source[key.slice(17)],h,key);
    for(const [name,h] of Object.entries(rec.files)) assert.equal(digest(join(root,name)),h);
    const rgb=await sharp(join(root,mood+'.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
    const [W,H]=rec.size;
    assert.equal(rgb.length,W*H*3);
    const fields={},marks=prism.view.marks;
    for(const [site,t] of Object.entries(marks)) {
      const printed=mean(t.ids.map(([x,y])=>rgb[3*(x+W*y)+2]-rgb[3*(x+W*y)]));
      fields[site]={printed};
    }
    const zero=[];
    for(const group of ['Combined',...rec.lightgroups]) {
      const name=mood+(group==='Combined'?'':'-'+group)+'.exr';
      const image=read(join(root,name),W,H);
      if(mood==='day'&&!['Natural','Combined'].includes(group)) {
        for(const c of ['R','G','B']) assert(image['Linear.'+c].every(x=>x===0));
        zero.push(group);
      }
      for(const [site,t] of Object.entries(marks))
          fields[site][group]=mean(t.ids.map(([x,y])=>image['Linear.B'][x+W*y]));
    }
    for(const [site,values] of Object.entries(fields)) {
      const sum=rec.lightgroups.reduce((x,k)=>x+values[k],0);
      assert(Math.abs(sum-values.Combined)<.00001);
      values.fullMinusWindow=values.Star-base.meters[site].star[2];
    }
    reference[mood]={size:rec.size,receipt:digest(file),files:rec.files,zero,fields};
    console.log(mood,fields.near.fullMinusWindow,fields.far.fullMinusWindow);
  }
  fs.writeFileSync(join(dest,'reference.json'),JSON.stringify(reference,round,2)+'\n');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
