'use strict';
// Recover every tied longest path under the archived channel.cjs rule.
const assert = require('node:assert/strict');
const path = require('node:path');
const {load} = require('../scenes/tide_gate/bench/mosaic.cjs');
const {continuous} = require('../scenes/tide_gate/bench/channel.cjs');

function trace(pixels, threshold, top, bottom) {
  const lengths = new Map();
  const offsets = [-2, -1, 0, 1].map(dx => dx - 1024);
  let rows = 0;
  for (let y = top; y <= bottom; y++) {
    for (let x = 407; x < 500; x++) {
      const i = y * 1024 + x;
      if (pixels[i-1] + 2*pixels[i] + pixels[i+1] < 4*threshold) continue;
      const length = 1 + Math.max(...offsets.map(d => lengths.get(i+d) || 0));
      lengths.set(i, length);
      rows = Math.max(rows, length);
    }
  }
  if (!rows) return {rows};
  const paths = new Set();
  for (const [i, length] of lengths) if (length === rows) paths.add(i);
  // Set iteration includes predecessors as they are added.
  for (const i of paths) {
    for (const d of offsets) if (lengths.get(i+d) === lengths.get(i)-1) paths.add(i+d);
  }
  const range = values => [Math.min(...values), Math.max(...values)];
  const at294 = Array.from(paths).filter(i => Math.floor(i/1024) === 294).map(i => i%1024);
  return {rows, x: range(Array.from(paths, i => i%1024)), y: range(Array.from(paths, i => Math.floor(i/1024))),
    xAt294: at294.length ? range(at294) : null};
}

async function replay(root) {
  const {results} = require(path.resolve(root, 'channel.json'));
  for (const hour of ['day', 'dawn', 'night']) {
    const {rec, pixels} = await load(root, hour);
    const {reference, receipts} = results[hour];
    assert.deepEqual(rec.size, [1024, 576]);
    assert.equal(rec.files[hour+'.exr'], receipts[2].raw);
    for (const [index, fraction] of [.7, .8, .9].entries()) {
      const threshold = fraction * reference;
      const original = trace(pixels, threshold, 214, 319);
      assert.equal(original.rows, continuous(pixels, threshold));
      assert.equal(original.rows, receipts[2].streak[index]);
      console.log(hour, fraction, {original, lower: trace(pixels, threshold, 249, 324)});
    }
  }
}

if (require.main === module) replay(process.argv[2]).catch(error => {
  console.error(error);
  process.exitCode = 1;
});
module.exports = {trace};
