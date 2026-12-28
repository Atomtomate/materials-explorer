'use strict';
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {test}=require('node:test');
const {createHash}=require('node:crypto');
const M=require('../model.js');
const commands=require('../commands.cjs');
const {execute}=require('../../composer/operations.cjs');
const root=path.resolve(__dirname,'..');
const bytes=name=>fs.readFileSync(path.resolve(root,name));
const sha=name=>createHash('sha256').update(bytes(name)).digest('hex');
const installed=fs.existsSync(path.join(root,'observatory/index.json'));

test('the observatory, unpainted room and shading bypass use the same camera exposure',{skip:!installed},()=>{
  const sets=['observatory','unpainted','no-occlusion'];
  const [ink,native,ao]=sets.map(group=>JSON.parse(bytes(group+'/index.json')));
  const readings=sets.map(group=>require('../'+group+'/samples.js'));
  assert.equal(ink.inputs,native.inputs);
  assert.equal(ink.inputs,ao.inputs);
  assert.equal(ink.width*9,ink.height*16);
  assert.equal(ink.fields.length,2);
  assert(ink.fields[0].distanceMm<ink.fields[1].distanceMm);
  assert.equal(sha('no-occlusion/shelter.webp'),ao.mask.webpSHA256);
  const exposures=new Set();
  for(const {time} of M.entries){
    for(const mode of ['off','on','auto']){
      const doc=M.create(time,mode);
      const {frame,observatory:v,atelier,relativeLuminancePercent}=commands.resolve(doc);
      const plate=ink.frames[frame];
      assert.equal(v.reading.on,M.resolve(doc).rig.reading.on);
      assert.equal(v.reading.source,M.resolve(doc).rig.reading.source);
      assert.deepEqual(v.size,[ink.width,ink.height]);
      assert.equal(v.backend,ink.backend);
      assert.equal(v.version,ink.version);
      assert.equal(v.geometrySHA256,ink.fixed.geometrySHA256);
      assert.notEqual(v.webpSHA256,atelier?.webpSHA256);
      assert.notDeepEqual(v.relativeLuminancePercent,relativeLuminancePercent);
      assert.equal(v.ambientOcclusion.map.webpSHA256,ao.mask.webpSHA256);
      assert.deepEqual(v.ambientOcclusion.fields,ink.fields);
      if(exposures.has(frame))continue;
      exposures.add(frame);
      assert.equal(plate.rgbSourceSHA256,native.frames[frame].rgbSourceSHA256);
      assert.equal(plate.controls.webpSHA256,ao.frames[frame].webpSHA256);
      const variants=[v,v.unpainted,v.ambientOcclusion.without];
      assert.equal(new Set(variants.map(r=>r.webpSHA256)).size,3);
      for(const [i,p] of variants.entries()){
        const file=sets[i]+'/'+frame+'.webp';
        assert.equal(p.preview,'scenes/'+file);
        assert.equal(p.webpSHA256,sha(file));
        assert.deepEqual(Object.values(p.relativeLuminancePercent),readings[i].values[frame]);
      }
    }
  }
  assert.equal(exposures.size,M.entries.length*2);
});

test('the lamp reaches the atlas without moving the observatory sky',{skip:!installed},()=>{
  for(const {time} of M.entries){
    const changed=execute('diff',{a:M.create(time,'off'),b:M.create(time,'on')});
    const [off,on]=changed.frames.map(item=>item.observatory);
    assert.deepEqual(off.sky,on.sky);
    assert.deepEqual(off.sun,on.sun);
    assert.equal(off.reading.on,false);
    assert.equal(on.reading.on,true);
    const a=off.relativeLuminancePercent,b=on.relativeLuminancePercent;
    assert(Math.abs(a.Window-b.Window)<.3,time);
    assert(b.Atlas-a.Atlas>1,time);
    const copy=commands.resolve(M.create(time,'off')).observatory;
    copy.ambientOcclusion.fields[0].weight=-1;
    assert(commands.resolve(M.create(time,'off')).observatory.ambientOcclusion.fields[0].weight>0);
  }
});
