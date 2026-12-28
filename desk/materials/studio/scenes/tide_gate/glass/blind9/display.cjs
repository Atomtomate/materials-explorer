'use strict';
// Preserve the low byte of the rendered PNG for numerical display comparisons.
const assert = require('node:assert/strict');
const sharp = require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const [file, width, height] = process.argv.slice(2);
(async () => {
  const {data, info} = await sharp(file).removeAlpha().toColourspace('rgb16')
    .raw({depth: 'ushort'}).toBuffer({resolveWithObject: true});
  assert.equal(info.width, +width);
  assert.equal(info.height, +height);
  assert.equal(info.channels, 3);
  assert.equal(data.length, +width * +height * 6);
  process.stdout.write(data);
})().catch(err => { console.error(err); process.exitCode = 1; });
