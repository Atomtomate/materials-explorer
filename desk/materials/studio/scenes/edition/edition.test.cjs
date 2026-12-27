'use strict';
const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const {fileURLToPath}=require('node:url');
const {createHash}=require('node:crypto');
const M=require('../model.js');
const R=require('../inventory/register.js');
const picker=require('../inventory/revised.js');
const {create}=require('../inventory/edition.cjs');
const digest=text=>createHash('sha256').update(text).digest('hex');

function fixture(t){
  const dir=path.join(__dirname,'in-memory edition'),frames={},values={};
  const patches=['Window','Star glass','Brass','Walnut','Atlas'].map(name=>({name}));
  for(const [i,{time}] of M.entries.entries())for(const lamp of ['on','off']){
    const {frame,spec}=M.resolve(M.create(time,lamp));
    frames[frame]={document:spec};
    values[frame]=[i,2,3,4,lamp==='on'?40.2:15.3];
  }
  const script='(function(data){\n  if(typeof module==="object"&&module.exports) module.exports=data;\n'+
    '  else globalThis.StarGlassStudySamples=data;\n})('+JSON.stringify({patches,values},null,2)+');\n';
  const review={sourceSHA256:digest('study sources'),geometrySHA256:picker.geometrySHA256};
  const register={...R,reviews:{...R.reviews,edition:review}};
  const index={name:M.room.title,edition:'studies',scene:M.room.id,frames,sourceSHA256:review.sourceSHA256,
    fixed:{geometrySHA256:review.geometrySHA256},registrationSHA256:digest('camera'),samplesSHA256:digest(script)};
  const read=fs.readFileSync;
  // All simulated input stays in memory. Never change the live review, pack or register.
  t.mock.method(fs,'readFileSync',function(file,...args){
    if(file===path.join(dir,'frames','index.json'))return JSON.stringify(index);
    if(file===path.join(dir,'frames','samples.js'))return script.replaceAll('\n','\r\n');
    return read.call(fs,file,...args);
  });
  return {register,index,dir,load:()=>create(register,dir)};
}

test('an original-only checkout needs no study directory or revised map',()=>{
  assert.equal(create({reviews:{}},'missing'),null);
});

test('the edition follows every effective image while retaining explicit choices and both locks',t=>{
  const {load,index}=fixture(t),edition=load();
  assert.equal(edition.info.frames,36);
  assert.equal(edition.info.parts,picker.items.length);
  assert.equal(edition.info.sourceSHA256,index.sourceSHA256);
  assert.equal(edition.info.geometrySHA256,index.fixed.geometrySHA256);
  assert.equal(edition.info.registrationSHA256,index.registrationSHA256);
  assert(Object.isFrozen(edition.info));
  for(const [i,{time}] of M.entries.entries())for(const lamp of ['auto','on','off'])
    for(const locks of [[],['mood.time'],['mood.lamp'],['mood.time','mood.lamp']]){
      const current=M.resolve({...M.create(time,lamp),locks});
      const result=edition.resolve(current);
      assert.equal(result.preview,'scenes/edition/frames/'+current.frame+'.webp');
      const u=new URL(result.url);
      assert.equal(u.protocol,'file:');
      assert.equal(fileURLToPath(u),path.resolve(__dirname,'../inventory/index.html'));
      const args=new URLSearchParams(u.hash.slice(1));
      assert.equal(args.get('edition'),'studies');
      const doc=M.create(args.get('time'),args.get('lamp'));
      if(args.get('lock'))doc.locks=args.get('lock').split(',').map(k=>'mood.'+k);
      assert.deepEqual(doc,current.spec);
      assert.deepEqual(result.relativeLuminancePercent,
        {Window:i,'Star glass':2,Brass:3,Walnut:4,Atlas:current.rig.reading.on?40.2:15.3});
    }
  const current=M.resolve(M.create());
  assert.throws(()=>edition.resolve({...current,frame:'../../other'}),/frame/);
  edition.resolve(current).relativeLuminancePercent.Atlas=0;
  assert.equal(edition.resolve(current).relativeLuminancePercent.Atlas,15.3);
});

test('reviewed part names match the actual assignments in both directions',t=>{
  const {load}=fixture(t),edition=load();
  const names=new Set();
  for(const row of R.rows){
    const members=edition.parts(row);
    assert(Object.isFrozen(members));
    for(const name of members){
      assert(!names.has(name));
      assert.equal(edition.owning(name),row);
      names.add(name);
    }
  }
  assert.deepEqual(names,new Set(picker.items.map(item=>item.name)));
  for(const id of ['star-glass','reading-lamp','atlas']){
    const row=R.get(id);
    assert(edition.parts(row).length);
    assert.notDeepEqual(edition.parts(row),row.parts);
  }
  assert.equal(edition.owning('unknown part'),undefined);
});

test('rejects stale reviews, swapped maps and unverified samples',t=>{
  const {load,index,register}=fixture(t);
  index.sourceSHA256=digest('other source');
  assert.throws(load,/sources/);
  index.sourceSHA256=register.reviews.edition.sourceSHA256;
  index.fixed.geometrySHA256=digest('other geometry');
  assert.throws(load,/geometry/);
  register.reviews.edition.geometrySHA256=index.fixed.geometrySHA256;
  assert.throws(load,/object map/);
  index.fixed.geometrySHA256=register.reviews.edition.geometrySHA256=picker.geometrySHA256;
  index.samplesSHA256=digest('stale measurements');
  assert.throws(load,/samples/);
});
