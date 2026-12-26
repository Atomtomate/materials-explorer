#!/usr/bin/env node
// Manual integration test. Requires the working stock and Blender environment.
'use strict';
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const {spawn, execFileSync} = require('node:child_process');
const {createInterface} = require('node:readline');
const {setTimeout: delay} = require('node:timers/promises');
const sharp = require('sharp');
const C = require('../design.js');

const cwd = path.resolve(__dirname, '..');
const options = {width: 720};
const design = C.create({'scene.yawDeg': 7, 'handles.left.angleDeg': 13,
  'materials.hardware.alloy': 'nickel', 'ornaments.jewel': 'amber'});

// Two distinct requests in one worker give us a genuinely queued job. Both
// status and cancellation come from other processes through the public CLI.
async function worker() {
  const jobs = require('../jobs.cjs');
  const a = jobs.start('render', C.patch(design, {'scene.yawDeg': 11}), options);
  const b = jobs.start('render', C.patch(design, {'scene.yawDeg': 12}), options);
  console.error(JSON.stringify({id: a.id, queued: b.id}));
  console.log(JSON.stringify(await Promise.all([jobs.wait(a.id), jobs.wait(b.id)])));
}

async function check() {
  const work = path.join(cwd, '.work');
  fs.mkdirSync(work, {recursive: true});
  const cache = fs.mkdtempSync(path.join(work, 'live-'));
  const env = {...process.env, NOCTURNE_CACHE: cache};
  const active = new Set();
  function command(method, id) {
    const data = execFileSync(process.execPath, ['cli.cjs', method, JSON.stringify({id})],
      {cwd, env, windowsHide: true, timeout: 10000, encoding: 'utf8'});
    return JSON.parse(data);
  }
  async function until(observe, accepts, description, ms = 30000) {
    const deadline = Date.now() + ms;
    let last;
    while (Date.now() < deadline) {
      last = observe();
      if (accepts(last)) return last;
      if (['complete', 'failed', 'canceled'].includes(last?.status)) break;
      await delay(80);
    }
    throw Error(description + ' was not observed. Last response ' + JSON.stringify(last));
  }
  async function launch(args) {
    const child = spawn(process.execPath, args, {cwd, env, windowsHide: true,
      stdio: ['ignore', 'pipe', 'pipe'], timeout: 90000, killSignal: 'SIGKILL'});
    const task = {child, messages: [], stdout: ''};
    active.add(task);
    child.stdout.setEncoding('utf8').on('data', data => { task.stdout += data; });
    child.on('error', e => task.messages.push(e.message));
    createInterface({input: child.stderr}).on('line', line => {
      try { task.messages.push(JSON.parse(line)); }
      catch { task.messages.push(line); }
    });
    task.closed = new Promise(resolve => child.once('close', (code, signal) => {
      active.delete(task);
      task.exit = {code, signal};
      resolve(task.exit);
    }));
    const ids = await until(() => {
      const event = task.messages.find(m => m.id);
      if (!event && task.exit) throw Error('Worker exited early ' + JSON.stringify(task.messages));
      return event;
    }, Boolean, 'Job ID', 10000);
    return Object.assign(task, ids);
  }
  const render = spec => launch(['cli.cjs', 'render', JSON.stringify({spec, options}), '--job-id']);
  const state = (task, predicate, name) =>
    until(() => command('status', task.id), predicate, name);
  const cancel = id => assert.equal(command('cancel', id).status, 'canceled');
  async function finish(task, expect = 0) {
    const exit = await task.closed;
    assert.deepEqual(exit, {code: expect, signal: null}, JSON.stringify(task.messages));
    if (expect === 0) return JSON.parse(task.stdout);
    assert.ok(task.messages.some(m => m.error?.code === 'CANCELED'));
  }
  function verify(sha) {
    const file = path.join(cache, 'artifacts', sha + '.webp');
    const bytes = fs.readFileSync(file);
    assert.equal(createHash('sha256').update(bytes).digest('hex'), sha);
    return bytes;
  }
  try {
    const pair = await launch([__filename, '--worker']);
    assert.equal(command('status', pair.queued).status, 'queued');
    cancel(pair.queued);
    await state(pair, j => j.progress >= 5 && j.progress <= 35, 'Running Blender job');
    cancel(pair.id);
    const results = await finish(pair);
    assert.deepEqual(results.map(j => j.status), ['canceled', 'canceled']);
    assert.equal(results[1].progress, 0);
    for (const id of [pair.id, pair.queued]) assert.equal(command('status', id).status, 'canceled');
    assert.ok(!fs.existsSync(path.join(cache, 'artifacts')));
    console.log('Passed external cancellation of a queued job and a running Blender worker.');

    const first = await render(design);
    await state(first, j => j.progress >= 3 && j.progress <= 35, 'Cycles slot acquisition');
    const second = await render(design);
    assert.notEqual(first.id, second.id);
    await state(second, j => j.stage === 'Waiting for Cycles', 'Shared slot contention');
    const waiting = await render(C.patch(design, {'handles.right.angleDeg': 26}));
    await state(waiting, j => j.stage === 'Waiting for Cycles', 'Pending slot reservation');
    cancel(waiting.id);
    await finish(waiting, 1);
    assert.equal(command('status', waiting.id).status, 'canceled');
    const [a, b] = await Promise.all([finish(first), finish(second)]);
    assert.deepEqual([a.cached, b.cached], [false, true]);
    for (const key of ['rawSha256', 'sha256', 'renderKey', 'key']) assert.equal(a[key], b[key]);
    assert.equal(command('status', second.id).status, 'complete');
    const image = await sharp(verify(a.rawSha256)).metadata();
    assert.deepEqual([image.width, image.height], [720, 432]);
    verify(a.sha256);
    console.log('Passed independent CLI deduplication, waiting cancellation and artifact checks.');

    const renamed = C.patch(design, {'plaque.label': 'Archive', 'dial.label': 'Meridian'});
    const c = await finish(await render(renamed));
    assert.equal(c.cached, true);
    assert.equal(c.renderKey, a.renderKey);
    assert.equal(c.rawSha256, a.rawSha256);
    assert.notEqual(c.sha256, a.sha256);
    assert.notEqual(c.key, a.key);
    verify(c.sha256);
    assert.equal(fs.readdirSync(path.join(cache, 'cache')).length, 1);
    assert.ok(!fs.readdirSync(cache).some(file => file.endsWith('.png')));
    assert.equal(active.size, 0);
    console.log('Passed label-only reuse and clean process exit.');
  } finally {
    for (const task of active) {
      for (const id of [task.id, task.queued].filter(Boolean)) {
        try { command('cancel', id); } catch { /* The process may already be closing. */ }
      }
    }
    await Promise.all([...active].map(task => task.closed));
    if (path.dirname(cache) === work && path.basename(cache).startsWith('live-'))
      fs.rmSync(cache, {recursive: true, force: true, maxRetries: 3});
  }
}

(process.argv[2] === '--worker' ? worker() : check()).catch(e => {
  console.error(e);
  process.exitCode = 1;
});
