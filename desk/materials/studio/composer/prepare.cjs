#!/usr/bin/env node
// Rebuild the Cycles input maps without running the original recipes in the live studio.
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {execFileSync} = require('node:child_process');

const root = path.dirname(__dirname);
const work = path.join(root, '.work');
const dimensions = {
  wood: [3600, 2160], woodwork: [3600, 2160],
  timber: [2560, 1536], 'timber-maps': [2560, 1536],
  'grain-joiner': [2048, 1229], 'grain-joiner-maps': [2048, 1229],
  leather: [3240, 1374], leatherwork: [3240, 1374], oxide: [1792, 1152],
  'rub-data': [1344, 503], 'rub-color': [1344, 503]
};
const maps = Object.freeze(Object.keys(dimensions).map(name => '.work/' + name + '.png'));
const inputs = [
  ...['walnut', 'oak', 'grip', 'hide'].map(name => '../../../art/' + name + '.webp'),
  ...[
    'wood_table_worn_Diffuse_4k.jpg', 'wood_table_worn_Displacement_4k.jpg',
    'wood_table_worn_Rough_4k.jpg', 'fine_grained_wood_Diffuse_4k.jpg',
    'fine_grained_wood_Rough_4k.jpg',
    ...['Wood092', 'Wood066'].flatMap(id =>
      ['Color', 'Displacement', 'Roughness'].map(key => id + '_2K-JPG_' + key + '.jpg')),
    // inlay.cjs also prepares two trial boards in the temporary directory.
    'T_wood-burl-figured-swirl-grain-polished-amber_BaseColor.png', 'mapleA.png',
    'cup.png', 'knocker.png', 'patina.png', 'satin.png'
  ].map(file => 'library/' + file)
];

function stageInputs(cwd) {
  const reviewed = require('../catalog/reviewed.json');
  for (const file of inputs) {
    const data = fs.readFileSync(path.join(root, 'catalog', file));
    if (crypto.createHash('sha256').update(data).digest('hex') !== reviewed[file])
      throw Error('Source differs from catalog/reviewed.json for ' + file);
    if (cwd) {
      const target = path.join(cwd, 'catalog', file);
      fs.mkdirSync(path.dirname(target), {recursive: true});
      fs.writeFileSync(target, data, {flag: 'wx'});
    }
  }
}

async function checkMap(sharp, base, file) {
  const [width, height] = dimensions[path.basename(file, '.png')];
  const input = sharp(path.join(base, file), {failOn: 'warning', limitInputPixels: width * height});
  const meta = await input.metadata();
  if (meta.format !== 'png' || meta.width !== width || meta.height !== height || meta.channels !== 3)
    throw Error('Wrong map format or dimensions for ' + file);
  await input.raw().toBuffer(); // Catch incomplete files even when the PNG header is intact.
}

async function prepare(force = false) {
  let sharp;
  try { sharp = require('sharp'); }
  catch { sharp = require('../../../../tools/browser.cjs').dependency('sharp'); }
  fs.mkdirSync(work, {recursive: true});
  if (!fs.lstatSync(work).isDirectory()) throw Error('Expected a local studio/.work directory');
  const pending = [];
  for (const file of maps) {
    const existing = fs.lstatSync(path.join(root, file), {throwIfNoEntry: false});
    if (existing && !existing.isFile()) throw Error('Expected a regular file at ' + file);
    if (!existing || force) pending.push(file);
    else {
      try { await checkMap(sharp, root, file); }
      catch (e) { throw Error(file + ' failed validation. Use --force to rebuild all maps. ' + e.message); }
    }
  }
  if (!pending.length) {
    stageInputs(null);
    console.log('Verified all source assets and ' + maps.length + ' existing working maps.');
    return;
  }
  const scratch = fs.mkdtempSync(path.join(work, 'prepare-'));
  try {
    const cwd = path.join(scratch, 'desk', 'materials', 'studio');
    for (const dir of ['.work', 'plates']) fs.mkdirSync(path.join(cwd, dir), {recursive: true});
    stageInputs(cwd);
    const modules = [path.join(__dirname, 'node_modules'), process.env.NODE_PATH].filter(Boolean);
    const env = {...process.env, NODE_PATH: modules.join(path.delimiter)};
    for (const [file, ...args] of [['stock.cjs'], ['blend.cjs', 'veneer'], ['inlay.cjs'], ['handled.cjs']]) {
      console.log('Running ' + file);
      execFileSync(process.execPath, [path.join(root, file), ...args],
        {cwd, env, windowsHide: true, stdio: 'inherit'});
    }
    for (const file of maps) await checkMap(sharp, cwd, file);
    for (const file of pending) {
      const src = path.join(cwd, file), dest = path.join(root, file);
      if (force) fs.renameSync(src, dest);
      else fs.copyFileSync(src, dest, fs.constants.COPYFILE_EXCL);
    }
    console.log('Prepared ' + pending.length + ' working maps in ' + work);
  } finally {
    if (path.dirname(scratch) === work && path.basename(scratch).startsWith('prepare-'))
      fs.rmSync(scratch, {recursive: true, force: true, maxRetries: 3});
  }
}

module.exports = {maps, prepare};
if (require.main === module) {
  const args = process.argv.slice(2);
  if (args.length > 1 || (args.length && args[0] !== '--force')) {
    console.error('Usage: node composer/prepare.cjs [--force]');
    process.exitCode = 2;
  } else prepare(args.length === 1).catch(e => {
    console.error(e.message);
    process.exitCode = 1;
  });
}
