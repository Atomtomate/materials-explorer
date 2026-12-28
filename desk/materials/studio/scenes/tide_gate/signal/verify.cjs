'use strict';
// A portable check on the packed evidence. No Blender, raw cache or GPU required.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {join} = require('node:path');
const {createHash} = require('node:crypto');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const load = name => fs.readFileSync(join(__dirname,name));
const sha = data => createHash('sha256').update(data).digest('hex');
const report = JSON.parse(load('report.json'));
const log = JSON.parse(load('measurements.json'));

async function validate() {
  assert.equal(report.id,'signal');
  assert.equal(report.ready,true);
  assert.equal(report.status,'verified');
  for (const key of ['title','control','field','held','result','limits','next']) {
    assert.equal(typeof report[key],'string');
    assert(report[key].trim().length>=8);
  }
  assert(report.sources.length>=3);
  for (const ref of report.sources) {
    assert(ref.title && ref.use);
    assert.equal(new URL(ref.url).protocol,'https:');
  }
  assert.equal(log.source.module,sha(load('module.py')));
  assert.equal(log.source.study,sha(load('study.py')));
  const {field,control,day}=log.frames;
  assert(field.active && field.rearStrength===10);
  assert(!control.active && control.rearStrength===0);
  assert(!day.active && day.state==='field' && day.rearStrength===0);
  for (const key of ['sky','key','seed','samples','mood','lens','shift']) {
    assert.deepEqual(field[key],control[key]);
  }
  for (const [file, hash] of Object.entries(log.array.source)) {
    assert.equal(sha(load(file)),hash,file);
  }
  const labels = new Set(), hashes = new Set();
  const fitted = report.plates.some(p=>p.file.startsWith('plates/globe-'))
      ? JSON.parse(load('globe/readings.json')).plates : {};
  const sheets = report.plates.some(p=>p.file.startsWith('plates/size-'))
      ? JSON.parse(load('size/readings.json')).sheets : {};
  const lantern = report.plates.some(p=>p.file==='plates/lantern-night.webp')
      ? JSON.parse(load('lantern/sheet.json')) : {};
  for (const {file,label} of report.plates) {
    assert(/^plates\/[a-z0-9-]+\.webp$/.test(file));
    assert(!labels.has(label) && label.length>1);
    const data = load(file);
    const meta = await sharp(data).metadata();
    assert.equal(meta.format,'webp');
    assert.equal(meta.width,log.width);
    assert.equal(meta.height,log.width);
    assert.equal(sha(data),log.prints[file] ?? fitted[file] ?? sheets[file]?.sha256 ??
        (file===lantern.file ? lantern.sha256 : undefined));
    assert(!hashes.has(sha(data)),file);
    hashes.add(sha(data));
    labels.add(label);
  }
  assert(report.plates.length>=2);
  for (const key of ['control','field','day','bloom-fine','bloom-wide','pump','cut','five','minute']) {
    assert(log.prints['plates/'+key+'.webp']);
  }
  const {near,far,sky,gap} = log.dawn.rows;
  for (const a of [near,far]) {
    assert(a.pixels>100 && a.delta[2]>.01 && a.deltaY>0);
    assert(Math.abs(a.delta[2]-(a.on[2]-a.off[2]))<1e-6);
  }
  assert(near.delta[2]>far.delta[2]);
  assert([...sky.delta,...gap.delta].every(x=>Math.abs(x)<.00001));
  for (const row of log.rearSweep) for (const key of ['near','far']) {
    assert(Math.abs(row[key].integral-row[key].F)<.00001);
  }
  assert.equal(log.bloom.input,log.frames.field.raw);
  const [clean,low,high] = log.bloom.results.map(r=>r.skyPixelsAboveFiveCodes);
  assert(clean===0 && high>low && low>=0);
  const{pump,cut,five,minute}=log.array.cells;
  assert.equal(pump.relativeToPump.prompt,1);
  assert.equal(cut.relativeToPump.prompt,0);
  assert(five.relativeToPump.stored<cut.relativeToPump.stored);
  assert(minute.relativeToPump.stored<five.relativeToPump.stored);
  for (const cell of [pump,cut,five,minute]) {
    assert.equal(cell.emitBlueSum.masked,0);
    assert(Math.abs(cell.relativeToPump.stored-cell.model.stored)<.015);
  }
  console.log('Verified',labels.size,'distinct plates at',log.width,'px, switches, raw deltas, projected angle, bloom and timing.');
}
validate().catch(e=>{console.error(e);process.exitCode=1;});
