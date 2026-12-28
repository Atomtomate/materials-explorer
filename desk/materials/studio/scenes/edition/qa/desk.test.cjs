'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const inspections=require('../inspection/schema.cjs');
const {check,images,history,appearance}=require('./desk.cjs');
const index=require('../../inventory/proofs/desk-review.json');
const reviews=require('../../inventory/reviews.json');

// Exercise the prepublication cases even after the live studies are accepted.
const drafts=()=>({studies:reviews.studies.map(({id,history})=>({id,status:'Review',history:structuredClone(history)}))});

test('seven published desk proofs reproduce the two pages, window and both bulb readings',async()=>{
  const {off,on,bulb,fitting}=await check();
  assert.deepEqual(off,{right:12.2831,left:8.3801,window:1.6804});
  assert.deepEqual(on,{right:33.8137,left:13.1773,window:1.6822});
  assert.deepEqual(bulb,{box:[839,987,120,90],meanY:254.9087,atLeast254:10800,pixels:10800});
  assert.deepEqual(fitting,{box:[845,982,108,100],meanY:254.9112,atLeast254:10800,pixels:10800});
});

const proof=name=>fs.readFileSync(path.resolve(__dirname,'../../inventory/proofs',name));

test('appearance reads display levels and local ink gaps from the original desk WebPs and PNG pixels',async()=>{
  const off=proof('desk-dark.webp'),on=proof('desk-light.webp');
  const result=await appearance(off,on),{native,ink}=result;
  assert.deepEqual([result.width,result.height],[1664,936]);
  assert.deepEqual(Object.keys(native),['lantern','shelf','bulb','enamel','shade','below','farther','rightPage','leftPage','sky']);
  assert.deepEqual(native.bulb,{box:[1417,410,21,10],off:44.2,on:254.84,change:210.64,peak:255,y254:208,pixels:210});
  assert.deepEqual(native.below,{box:[1428,440,21,12],off:6.68,on:34.39,change:27.71,peak:47.16,y254:0,pixels:252});
  assert.equal(native.shade.change,83.97); // Subtract before rounding.
  assert.deepEqual(ink.left,{markBox:[991,709,2,8],paperBoxes:[[981,709,5,8]],off:88.49,on:98.81,change:10.32});
  assert.deepEqual(ink.right,{markBox:[1228,671,6,4],paperBoxes:[[1228,660,6,4],[1228,682,6,4]],off:74.02,on:103.32,change:29.3});
  assert.deepEqual(await appearance(off,await sharp(on).png().toBuffer()),result);
});

test('appearance identifies the invalid input and rejects wrong formats and other camera sizes',async()=>{
  const off=proof('desk-dark.webp');
  await assert.rejects(appearance(Buffer.alloc(0),off),/OFF .*PNG or WebP/);
  await assert.rejects(appearance(off,Buffer.from('bad image')),/ON .*PNG or WebP/);
  await assert.rejects(appearance(await sharp(off).jpeg().toBuffer(),off),/OFF .*PNG or WebP/);
  await assert.rejects(appearance(off,proof('lamp-bulb-18.webp')),/ON .*1664 × 936/);
});

test('substituted backend, geometry, gate, encoded file and decoded RGB all fail',async()=>{
  for(const [change,reason] of [
    [r=>{r.backend='CPU';},/CUDA/],
    [r=>{r.geometrySHA256=r.sourceSHA256;},/desk receipt/],
    [r=>{r.images['globe-field-2.webp'].rect[0]++;},/Moved rectangle/],
    [r=>{r.images['lamp-lining-6.webp'].webpSHA256=r.images['desk-dawn.webp'].webpSHA256;},/Changed WebP/],
    [r=>{r.images['lamp-bulb-18.webp'].rgbSHA256=r.images['lamp-lining-6.webp'].rgbSHA256;},/Changed RGB/]
  ]){
    const copy=structuredClone(index);
    change(copy);
    await assert.rejects(images(copy),reason);
  }
});

test('a same-day acceptance without a draft image still requires both historical lamp proofs',()=>{
  const copy=drafts(),lamp=copy.studies.find(s=>s.id==='reading-lamp');
  lamp.status='Accepted';
  lamp.reviewVisual={date:'2026-12-28',score:9,outOf:10};
  lamp.history.push({date:'2026-12-28',event:'Accepted',note:'See the macro comparison.'});
  history(copy);
  delete lamp.reviewVisual;
  history(copy);
  lamp.history.find(h=>h.event==='Midnight light').proof='proofs/lamp-lining-6.webp';
  assert.throws(()=>history(copy),/historical proof for Midnight light/);
});

test('a later same-day proof can replace the live image without reassigning another study’s draft',()=>{
  const copy=drafts(),lamp=copy.studies.find(s=>s.id==='reading-lamp');
  lamp.reviewVisual={date:'2026-12-28',score:8,outOf:10,proof:'proofs/lamp-pivot.png'};
  history(copy);
  lamp.history.push({date:'2026-12-28',event:'Pivot check',note:'Inspect the back.',proof:lamp.reviewVisual.proof});
  history(copy);
  lamp.reviewVisual.proof='proofs/atlas-volume-2.webp';
  assert.throws(()=>history(copy),/Misassigned draft proof/);
});

test('a published rating needs its own registered inspection from the approved room',t=>{
  const copy=drafts(),lamp=copy.studies.find(s=>s.id==='reading-lamp');
  const stem='reading-lamp/0615-off-6',proof='../edition/inspection/frames/'+stem+'.webp';
  lamp.reviewVisual={date:'2026-12-28',score:9,outOf:10,proof};
  assert.throws(()=>history(copy)); // A draft cannot use the inspection route.
  lamp.status='Accepted';
  assert.throws(()=>history(copy),/Missing approved room/);
  const sourceSHA256=inspections.hash('sources'),geometrySHA256=inspections.hash('geometry');
  copy.edition={sourceSHA256,geometrySHA256};
  const room={sourceSHA256,fixed:{geometrySHA256}},bytes=Buffer.from('selected inspection');
  const zoom={images:{[stem]:{webpSHA256:inspections.hash(bytes)}}};
  const root=path.resolve(__dirname,'..'),read=fs.readFileSync;
  const files=new Map([
    [path.join(root,'frames/index.json'),JSON.stringify(room)],
    [path.join(root,'inspection/frames/index.json'),JSON.stringify(zoom)],
    [path.join(root,'inspection/frames',stem+'.webp'),bytes]
  ]);
  t.mock.method(fs,'readFileSync',(p,...args)=>files.has(p)?files.get(p):read(p,...args));
  const verify=t.mock.method(inspections,'verify',(index,base)=>{
    assert.deepEqual([index,base],[zoom,room]);
    return index;
  });
  history(copy);
  assert.equal(verify.mock.callCount(),1);
  for(const other of [undefined,'proofs/lamp-lining-6.webp',inspections.url('atlas','0615-off',6),
    inspections.url(lamp.id,'0615-off',1),inspections.url(lamp.id,'0000-off',6),proof+'?copy']){
    lamp.reviewVisual.proof=other;
    assert.throws(()=>history(copy),/registered inspection for reading-lamp/);
  }
  lamp.reviewVisual.proof=proof;
  for(const key of ['sourceSHA256','geometrySHA256'])
    assert.throws(()=>history({...copy,edition:{...copy.edition,[key]:inspections.hash('old')}}),/Different reviewed/);
  bytes[0]^=1;
  assert.throws(()=>history(copy),/Changed inspection for reading-lamp/);
});
