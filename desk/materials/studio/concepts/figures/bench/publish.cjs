'use strict';
// Turn finished renders into the study's plates, with one record of their settings.
// node concepts/figures/bench/publish.cjs [SOURCE]
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {createRequire} = require('node:module');
const {figures} = require('../../library.js');
const {studies} = require('../guide.js');

const studio = path.resolve(__dirname, '../../..');
const sharp = createRequire(path.join(studio, 'composer/package.json'))('sharp');
const source = path.resolve(process.argv[2] || path.join(studio, '.work/figures/plates'));
const output = path.resolve(__dirname, '../plates');
// Plates that the notes use although no divider on the page shows them.
// The other cast renders show the face of a real person and stay out of the repository.
const single = ['people', 'cast-far', 'einar-portrait', 'einar-platform'];
const pairs = [...Object.values(figures).map(([, , , , a, b]) => [a, b]), ['pores-map', 'pores-detail'], ['light-dusk', 'light-window']];
const names = [...new Set([...single, ...pairs.flat(), ...Object.values(studies).flatMap(s => s.also ? [s.also.plate] : [])])];
const SAMPLES = 64;

(async () => {
  const records = names.map(name => {
    const file = path.join(source, name + '.json');
    if (!fs.existsSync(file)) throw Error('Render ' + name + ' first.');
    const settings = JSON.parse(fs.readFileSync(file, 'utf8'));
    if (settings.samples !== SAMPLES) throw Error(name + ' has ' + settings.samples + ' samples. Expected ' + SAMPLES + '.');
    return [name, settings];
  });
  for (const [a, b] of pairs) {
    const [left, right] = [a, b].map(name => records.find(([key]) => key === name)[1]);
    for (const key of ['size', 'seed', 'bounces', 'height', 'device', 'blender'])
      if (JSON.stringify(left[key]) !== JSON.stringify(right[key])) throw Error(a + ' and ' + b + ' differ in ' + key + '.');
  }
  fs.mkdirSync(output, {recursive:true});
  const record = {};
  for (const [name, {build_seconds, render_seconds, ...settings}] of records) {
    const image = await sharp(path.join(source, name + '.png')).webp({quality:88, effort:6, smartSubsample:true}).toBuffer();
    fs.writeFileSync(path.join(output, name + '.webp'), image);
    record[name] = {...settings, bytes:image.length, sha256:createHash('sha256').update(image).digest('hex')};
  }
  fs.writeFileSync(path.join(output, 'settings.json'), JSON.stringify(record, null, 1) + '\n');
  console.log('Published ' + names.length + ' plates (' + Object.values(record).reduce((n, r) => n + r.bytes, 0) + ' bytes).');
})().catch(error => { console.error(error.message); process.exitCode = 1; });
