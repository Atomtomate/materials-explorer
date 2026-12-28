'use strict';
// Run from Studio. No rendering, comparison by eye or Blender setup required.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const root = path.resolve('scenes/studies/atlas');
const at = name => path.join(root,'evidence',name);
const read = name => JSON.parse(fs.readFileSync(at(name),'utf8'));
const hash = data => createHash('sha256').update(data).digest('hex');
const edge = read('edge-measures.json');

test('archived corner images still match their native proofs', () => {
  const corner = read('corner-trials.json');
  assert.equal(corner.length,8);
  for (const shot of corner) assert.equal(hash(fs.readFileSync(at(shot.image))),shot.sha256,shot.image);
  const old = read('edge-trials.json');
  assert.equal(old.length,4);
  for (const shot of old) {
    const record = edge.images.find(row => row.image === shot.image);
    for (const key of ['sha256','sourcePngSHA256','sharedJobSourceSHA256','frame','samples','seed','tile'])
      assert.equal(record[key],shot[key],shot.image+' '+key);
    assert.deepEqual(edge.sources[record.variant],shot.variantSourceSHA256);
  }
});

test('each cut comparison has matching light, camera, sample count, seed and shared scene', () => {
  assert.equal(new Set(edge.images.map(s=>s.image)).size,19);
  assert.equal(new Set(edge.images.map(s=>s.sharedJobSourceSHA256)).size,1);
  const groups = new Map();
  for (const {variant,image,sha256,sourcePngSHA256,...render} of edge.images) {
    assert.equal(hash(fs.readFileSync(at(image))),sha256,image);
    assert.match(sourcePngSHA256,/^[a-f0-9]{64}$/);
    const {factor,rect} = render.view;
    assert.equal(render.width,rect[2]*factor);
    assert.equal(render.height,rect[3]*factor);
    assert.equal(render.samples,factor===1 ? 12 : 28);
    if(factor!==1) assert.ok(render.maxMappingErrorPx>=0 && render.maxMappingErrorPx<0.004);
    const key = render.frame+'-'+factor;
    if (!groups.has(key)) groups.set(key,{render,versions:[]});
    const group = groups.get(key);
    assert.deepEqual(render,group.render,image);
    group.versions.push(variant);
  }
  assert.equal(groups.size,5);
  for (const {render,versions} of groups.values())
    assert.equal(versions.sort().join(''),render.view.factor===42 ? 'rtu' : 'rstu');
  assert.equal(edge.sources.u['leaves.py'],edge.sources.t['leaves.py']);
  assert.notEqual(edge.sources.u['fringe.py'],edge.sources.t['fringe.py']);
  assert.deepEqual(['r','s','t'].map(v=>edge.shape[v].tip.jumpsOverHalfMm),[56,0,3]);
  assert.deepEqual(['r','t','u'].map(v=>edge.fibreEnds[v].thresholds['30'].pixels),[0,55,1]);
  const replay = read('u-replay.json');
  const cut = edge.images.find(row=>row.image===replay.archived);
  assert.equal(replay.archivedPngSHA256,cut.sourcePngSHA256);
  assert.equal(replay.archivedRoomSHA256,cut.sharedJobSourceSHA256);
  assert.equal(replay.pixelCount,cut.width*cut.height);
  for (const [threshold,count] of Object.entries(replay.brightPixels))
    assert.equal(count,edge.fibreEnds.u.thresholds[threshold].pixels);
});

test('the installed edge sources and ten offline views match the selected trial', () => {
  const selected = read('u-views.json');
  assert.deepEqual(selected.builder,edge.sources.u);
  for(const [name,sum] of Object.entries(selected.sourceSHA256LF)) {
    const source=fs.readFileSync(path.join(root,name),'utf8').replace(/\r\n/g,'\n');
    assert.equal(hash(source),sum,name);
  }
  assert.deepEqual(Object.keys(selected.sourceSHA256LF).sort(),Object.keys(selected.builder).sort());
  const views=selected.captures;
  assert.equal(Object.keys(views).length,10);
  for (const [image,record] of Object.entries(views))
    assert.equal(hash(fs.readFileSync(path.join(root,image))),record.sha256,image);
  for (const [a,b,flag] of [['room','control','--control'],['lift','coarse','--coarse']]) {
    const left=views[a+'.webp'], right=views[b+'.webp'];
    assert.ok(right.arguments.includes(flag));
    assert.deepEqual(right.arguments.filter(arg=>arg!==flag),left.arguments);
    for (const key of ['frame','size','settings']) assert.deepEqual(left[key],right[key]);
  }
});
