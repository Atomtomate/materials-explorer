'use strict';
// Four crops of the SAME raw exposure. Use Emit to separate the visible
// emitter from Combined, where lower uncharged facets can still reflect it.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {read} = require('../../trial/surfaces.cjs');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');

module.exports = async function timing({source,local,sha,run,archive}) {
  const m = JSON.parse(fs.readFileSync(source('array.json')));
  for (const [file, hash] of Object.entries(m.files)) assert.equal(sha(source(file)),hash,file);
  for (const [file, hash] of Object.entries(m.source)) assert.equal(sha(local(file)),hash,file);
  assert.deepEqual(m.device,run.device);
  assert.equal(m.width,run.width);
  const w = m.width;
  const combined = read(source('array.exr'),2*w,2*w)['Linear.B'];
  const emit = read(source('emit.exr'),2*w,2*w)['Linear.B'];
  const cells = {};
  const v = m.pitch/w;
  for (const [n,[tag, model]] of Object.entries(m.cells).entries()) {
    const left = (n%2)*w, top = Math.floor(n/2)*w;
    let prompt=0, stored=0, masked=0, near=0, count=0;
    for (let j=0;j<w;++j) for (let i=0;i<w;++i) {
      const px = (top+j)*(2*w)+left+i;
      const x = (i+.5-w/2)*v-m.offset, z=(w/2-j-.5)*v;
      if ((x+.174)**2+z*z<.012**2) {
        near += combined[px];
        count++;
        assert(emit[px]===0);
      }
      if (Math.abs(x)<2*v || Math.abs(z)<2*v || Math.hypot(x,z)>.14) continue;
      if (z<0) masked += emit[px];
      else if (x<0) prompt += emit[px];
      else stored += emit[px];
    }
    cells[tag] = {model,emitBlueSum:{prompt,stored,masked},nearBlue:near/count};
    assert(count>30 && masked<1e-6);
    if (archive) {
      const file = 'plates/'+tag+'.webp';
      await sharp(source('array.png')).extract({left,top,width:w,height:w}).removeAlpha()
        .webp({lossless:true}).toFile(local(file));
      run.prints[file]=sha(local(file));
    }
  }
  for (const cell of Object.values(cells)) {
    const ratio = {};
    for (const k of ['prompt','stored']) {
      ratio[k] = cell.emitBlueSum[k]/cells.pump.emitBlueSum[k];
      assert(Math.abs(cell.model[k]-ratio[k])<.015, k+' response');
    }
    cell.relativeToPump = ratio;
  }
  run.array = {samples:m.samples,seed:m.seed,pitch:m.pitch,offset:m.offset,sky:m.sky,
    source:m.source,files:m.files,cells};
};
