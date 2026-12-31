'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {figures, byId} = require('../../concepts/library.js');
const pairs = require('../../concepts/comparisons.js');
const {query} = require('../../concepts/agent.cjs');
const {studies, sources, status, distances, rejected, references, notes, recipe} = require('../../concepts/figures/guide.js');
const root = path.resolve(__dirname, '../../concepts/figures');
const read = file => fs.readFileSync(path.join(root, file));

test('the figure page, library and agent share the same studies, notes and sources', () => {
  const ids = Object.keys(figures);
  assert.deepEqual(Object.keys(studies), ids);
  assert.deepEqual(query({collection:'figures'}).items.map(c => c.id), ids);
  for (const [id, s] of Object.entries(studies)) {
    const [title, subject, left, right, a, b] = figures[id];
    assert.equal(s.title, title);
    assert.deepEqual(pairs[id], {subject, labels:[left, right], images:[a, b].map(n => 'figures/plates/' + n + '.webp')});
    assert.equal(byId.get(id).study[1], 'figures/index.html#' + id);
    assert.equal(byId.get(id).group, 'living');
    for (const key of ['kind', 'change', 'held', 'result', 'limit', 'next']) assert(s[key]?.length > 5, id + ' / ' + key);
    assert(s.how.length >= 3 && read(notes[s.note]).length > 1000);
    if (s.also) assert(s.also.alt && s.also.caption && fs.existsSync(path.join(root, 'plates', s.also.plate + '.webp')), id);
    const {research} = query({id});
    assert.equal(research.result, s.result);
    assert.deepEqual(research.steps, s.how);
    assert.equal(research.agentGuide, 'concepts/figures/' + recipe);
    assert(read(recipe).length > 1000);
    assert.deepEqual(research.references, s.refs.map(k => references[k]));
  }
  const used = new Set([...Object.values(studies), ...sources].flatMap(s => s.refs));
  assert.deepEqual([...used].sort(), Object.keys(references).sort());
  for (const {title, url, note} of Object.values(references)) {
    assert.equal(new URL(url).protocol, 'https:');
    assert(title && note);
  }
  assert(rejected.every(([name, why]) => name && why));
});

test('an agent learns which model to use, what it may share and what was really tested', () => {
  for (const [id, kind] of [['figure', 'people'], ['animal', 'animals']]) {
    const {choices} = query({id}).research;
    const rows = sources.filter(s => s.kind === kind);
    assert.deepEqual(choices.map(c => c.name), rows.map(s => s.name));
    assert.deepEqual([...new Set(choices.map(c => c.distance))], Object.values(distances));
    for (const [i, choice] of choices.entries()) {
      assert.equal(choice.evidence, status[rows[i].status]);
      assert(choice.share && choice.care && choice.links.length);
    }
  }
  assert.equal(query({id:'hair'}).research.choices, undefined);
  // A model that was only read about must never be presented as tested.
  const metahuman = query({id:'figure'}).research.choices.find(c => c.name === 'MetaHuman');
  assert.equal(metahuman.evidence, 'Not tested here');
  assert.match(metahuman.share, /Pictures only/);
});

test('each pair changes one thing and its plates match the recorded renders', async () => {
  const sharp = require('sharp');
  const settings = JSON.parse(read('plates/settings.json'));
  const files = fs.readdirSync(path.join(root, 'plates')).filter(f => f.endsWith('.webp')).map(f => f.slice(0, -5));
  assert.deepEqual(files.sort(), Object.keys(settings).sort());
  for (const [name, record] of Object.entries(settings)) {
    const image = read('plates/' + name + '.webp');
    assert.equal(createHash('sha256').update(image).digest('hex'), record.sha256, name);
    const {width, height} = await sharp(image).metadata();
    assert.deepEqual([width, height], record.size, name);
    assert.equal(record.samples, 64, name);
  }
  for (const [id, [, , , , a, b]] of Object.entries(figures))
    for (const key of ['size', 'seed', 'samples', 'device', 'blender'])
      assert.deepEqual(settings[a][key], settings[b][key], id + ' / ' + key);
});

test('the clothing check never makes a figure worse and leaves it standing on the ground', () => {
  const rows = JSON.parse(read('checks.json'));
  assert.equal(rows.length, 32);
  for (const row of rows.filter(r => r.tidy)) {
    const before = rows.find(r => r.figure === row.figure && !r.tidy);
    assert(row.poke <= before.poke, row.figure);
    assert.equal(row.height, before.height);
    assert(Math.abs(row.sole_mm) < 1 && row.height > 1.4 && row.height < 2.1);
    assert.deepEqual(row.skin_mm, [3.67, 1.37, .68]);
  }
  for (const figure of ['1', 'keeper']) {
    const [before, after] = rows.filter(r => r.figure === figure);
    assert(studies.garment.result.includes(before.poke + ' of ' + before.rays.toLocaleString('en-US')));
    assert.equal(after.poke, 0);
  }
});

test('downloads are pinned, open and kept out of the repository', () => {
  const pinned = JSON.parse(read('bench/sources.json'));
  assert.match(JSON.stringify(pinned), /894957c40086d0751655c05fd75554014d186503/);
  const files = [...Object.values(pinned).flat().filter(f => f?.sha256)];
  assert.equal(files.length, 25);
  for (const {url, sha256, bytes, licence, credit} of files) {
    assert.match(licence, /^(?:CC(?:0| BY)|Apache-2\.0$)/);
    // CC BY asks for the maker’s name.
    if (!licence.startsWith('CC0')) assert(credit);
    assert.equal(new URL(url).protocol, 'https:');
    assert.match(sha256, /^[0-9a-f]{64}$/);
    assert(bytes > 1000);
  }
  // The map between the two head meshes is our own. It must stay small and free of the downloaded shapes.
  assert(fs.statSync(path.join(root, 'bench/heads.npz')).size < 1e6);
  const walk = dir => fs.readdirSync(dir, {withFileTypes:true}).flatMap(e =>
    e.isDirectory() ? walk(path.join(dir, e.name)) : [e.name]);
  assert(!walk(root).some(f => /\.(?:glb|gltf|fbx|blend|zip|dna|obj|mhclo|bvh)$/i.test(f)));
});
