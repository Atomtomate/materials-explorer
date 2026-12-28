'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const sharp = require('sharp');
const {maps} = require('../prepare.cjs');
const {settings} = require('../runtime.js');

test('seed renders resume safely and stale frames cannot be published', async t => {
  // Use real planner, encoder and build hashes, with a private studio and tiny inputs.
  const work = path.resolve(__dirname, '../.work');
  fs.mkdirSync(work, {recursive: true});
  const root = fs.mkdtempSync(path.join(work, 'bake-'));
  t.after(() => {
    if (path.dirname(root) === work && path.basename(root).startsWith('bake-'))
      fs.rmSync(root, {recursive: true, force: true, maxRetries: 3});
  });
  const dir = path.join(root, 'composer');
  fs.mkdirSync(dir);
  fs.mkdirSync(path.join(root, '.work'));
  for (const file of ['bake.cjs', 'prepare.cjs', 'store.cjs', 'cycles.cjs'])
    fs.copyFileSync(path.resolve(__dirname, '..', file), path.join(dir, file));
  fs.writeFileSync(path.join(dir, 'design.js'),
    'module.exports = require(' + JSON.stringify(require.resolve('../design.js')) + ');');
  for (const file of [...maps, 'composer/model.py', 'studio.py', 'cabinet.py',
                      'hardware.py', 'alloy.py', 'chasing.py', 'dial.py'])
    fs.writeFileSync(path.join(root, file), 'fixture');

  const {plan: makePlan, pack, jobsFor} = require(path.join(dir, 'bake.cjs'));
  const plan = () => makePlan('requests.jsonl', 'CPU');
  const {build} = require(path.join(dir, 'store.cjs'));
  const manifest = path.join(root, '.work/composer-seed/inputs.json');
  const queue = () => fs.readFileSync(path.join(path.dirname(manifest), 'requests.jsonl'),
    'utf8').trim().split('\n').filter(Boolean).map(line => JSON.parse(line));
  const original = jobsFor(build())[0];
  assert.notEqual(original.key, jobsFor(build(null, 'CUDA'))[0].key);
  assert.equal(jobsFor(build(null, 'CUDA'))[0].backend, 'CUDA');
  assert.equal(original.key, jobsFor(build(), settings())[0].key);
  assert.notEqual(original.key, jobsFor(build(), {...settings(), samples: 9})[0].key);

  await plan();
  const initial = queue(), first = initial[0];
  await sharp({create: {width: 900, height: 540, channels: 3, background: '#81542a'}})
    .png().toFile(first.output);
  await plan();
  assert.equal(queue().length, initial.length - 1);
  await assert.rejects(pack(), /Missing frame/);
  await pack(true);
  const script = path.join(dir, 'previews.js'), previous = fs.readFileSync(script, 'utf8');
  assert.equal(require(script).plates.length, 1);
  assert.deepEqual(require(script).defaults,require('../design.js').create().values);

  // A changed camera or renderer cannot silently re-stamp old WebPs.
  const valid = fs.readFileSync(manifest, 'utf8'), altered = JSON.parse(valid);
  altered[0].camera.center[0] += 1;
  fs.writeFileSync(manifest, JSON.stringify(altered));
  await assert.rejects(pack(true), /outdated render plan/);
  fs.writeFileSync(manifest, valid);
  fs.writeFileSync(path.join(root, maps[0]), 'changed stock');
  await assert.rejects(pack(true), /outdated render plan/);
  await plan();
  assert.equal(queue().length, initial.length);
  assert.equal(queue()[0].id, first.id);
  assert.notEqual(queue()[0].output, first.output);
  await assert.rejects(pack(), /Missing frame/);

  fs.writeFileSync(path.join(root, maps[0]), 'fixture');
  fs.writeFileSync(manifest, valid);
  fs.writeFileSync(first.output, 'damaged frame');
  await assert.rejects(pack(true), /Changed PNG/);
  await plan();
  assert.notEqual(queue()[0].output, first.output);
  assert.equal(fs.readFileSync(script, 'utf8'), previous);
});
