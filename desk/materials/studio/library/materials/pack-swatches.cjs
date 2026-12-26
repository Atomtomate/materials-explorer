// Encode the swatch pair at reduced size for the offline finish picker.
'use strict';
const path = require('node:path');
const sharp = require('../../../../../tools/browser.cjs').dependency('sharp');
async function pack() {
  for (const [source, metal] of [['bench', 'brass'], ['copper', 'copper'], ['nickel', 'nickel']]) {
    const file = path.resolve(__dirname, '../../.work/stock-rig', source + '.png');
    const info = await sharp(file).resize(512, 256).webp({quality: 90})
      .toFile(path.resolve(__dirname, metal + '.webp'));
    console.log(metal, info.size, 'bytes');
  }
}
pack().catch(error => { console.error(error); process.exitCode = 1; });
