'use strict';
const assert = require('node:assert/strict');
const {test} = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const {concepts, groups, examples, sources, byId, find, hasStudy} = require('../../concepts/library.js');
const pairs = require('../../concepts/comparisons.js');
const gallery = require('../../../../../examples/constellate/gallery.js')(
  require('../../composer/design.js'), require('../scenes/engine.js'), require('../../patterns/engine.js'));

test('every concept has a need, a usable direction, a comparison and paths to other ideas', () => {
  assert.equal(byId.size, concepts.length);
  assert.deepEqual(new Set(Object.keys(pairs)), new Set(byId.keys()));
  assert.deepEqual(new Set(concepts.map(c => c.group)), new Set(Object.keys(groups)));
  const file = href => path.resolve(__dirname, '../../concepts', href.split(/[?#]/)[0]);
  for (const c of concepts) {
    for (const key of ['title','need','apply','verify','prompt','check','description']) assert.ok(c[key]?.trim(), c.id + '.' + key);
    assert.ok(c.cues.length && c.cues.every(label => label.trim()), c.id);
    assert.ok(c.related.length > 0);
    for (const id of c.related) assert.ok(byId.has(id) && id !== c.id, id);
    if (c.study) assert.ok(fs.statSync(file(c.study[1])).isFile(), c.study[1]);
    const pair = pairs[c.id];
    assert.equal(new Set(pair.labels).size, 2);
    if (pair.images) {
      assert.ok(hasStudy(c), c.id);
      assert.equal(new Set(pair.images).size, 2);
      for (const image of pair.images) assert.ok(fs.statSync(file(image)).isFile(), image);
    }
  }
});

test('the amber burl counterexample has an entirely white occlusion channel', async () => {
  const sharp = require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
  const file = path.resolve(__dirname, '../../catalog/library/T_wood-burl-figured-swirl-grain-polished-amber_ORM.png');
  const {channels} = await sharp(file).stats();
  assert.equal(channels[0].min, 255);
});

test('both caption sequences retain the original terms and share a particle concept', () => {
  for (const [id, length] of [['rally', 12], ['jet', 11]]) {
    const {terms} = sources[id];
    assert.equal(Object.keys(terms).length, length);
    assert.deepEqual(find('', id).map(c => c.id), Object.keys(terms));
    for (const [key, name] of Object.entries(terms)) assert.ok(find(name, id).includes(byId.get(key)), name);
  }
  assert.deepEqual(find('particles', 'rally'), find('particle simulation', 'jet'));
  assert.equal(find('particles', 'jet')[0].id, 'particles');
});

test('plain language, control paths, names and acronyms lead to the relevant concepts', () => {
  for (const [query, id] of [['floating', 'contact'], ['sharp glint', 'roughness'], ['gauge.roughness', 'roughness'],
    ['glass', 'specular'], ['SSR', 'ssr'], ['normal GL', 'normals'], ['music cabinet', 'lighting']]) {
    assert.ok(find(query).includes(byId.get(id)), query);
  }
  assert.deepEqual(find('', 'studies'), concepts.filter(hasStudy));
  assert.deepEqual(find('ocean', 'studies'), []);
});

test('the gallery and concept links agree about all three worked pairs', () => {
  assert.deepEqual(Object.keys(examples), gallery.map(row => row.id));
  for (const row of gallery) {
    const entry = examples[row.id];
    assert.equal(entry.title, row.title);
    assert.ok(entry.concepts.length > 0);
    for (const id of entry.concepts) assert.ok(byId.has(id), id);
  }
});
