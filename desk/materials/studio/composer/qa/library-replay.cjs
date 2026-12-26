'use strict';
// node composer/qa/library-replay.cjs [--live]
// Traverse the real controls, then replay each displayed request outside Chromium.
const assert = require('node:assert/strict');
const path = require('node:path');
const {launch, file} = require('../../../../../tools/browser.cjs');
const api = require('../operations.cjs');
const L = require('../../library/collection.js');
const runtimes = {
  'nocturne.cabinet@1':require('../runtime.js'),
  'nocturne.scene@1':require('../../library/runtime.js'),
  'nocturne.station@1':require('../../library/station/runtime.js')
};
const route = '/desk/materials/studio/library/browse.html';
const local = file(path.resolve(__dirname, '../../library/browse.html'));

function plan() {
  const groups = L.kinds.map(kind => ({
    kind, where:'', items:L.items.filter(i => i.kind === kind).map(i => ({
      id:i.id, name:i.name, hosts:i.selectableHosts.map(host => ({
        host, presets:i.presets.filter(id => L.get(id).hosts.includes(host))
      }))
    }))
  }));
  assert.deepEqual(Object.fromEntries(groups.map(g => [g.kind,g.items.length])),
    {component:10, assembly:5, preset:54, material:30, environment:7});
  // A stock can be selectable in one assembly and fixed in another (wood).
  for (const where of Object.keys(L.hostNames)) {
    const fixed = L.items.filter(i => i.kind === 'material' && i.hosts.includes(where) && !i.selectableHosts.includes(where));
    if (fixed.length) groups.push({kind:'material', where, items:fixed.map(i => ({id:i.id, name:i.name, hosts:[]}))});
  }
  return groups;
}

// Runs in page context. Each change replaces the inspector, so always read it anew.
function traverse({kind, where, items}) {
  const $ = selector => document.querySelector(selector);
  const rows = [], images = new Set();
  let context = kind + ' ' + where;
  function check(condition, message) {
    if (!condition) throw Error(context + ' · ' + message);
  }
  function same(actual, expected, label) {
    check(JSON.stringify([...actual].sort()) === JSON.stringify([...expected].sort()),
      label + ' got [' + actual + '], expected [' + expected + ']');
  }
  function choose(selector, value) {
    const select = $(selector);
    check(select && !select.disabled, 'missing or disabled ' + selector);
    if (select.value !== value) {
      select.value = value;
      select.dispatchEvent(new Event('change', {bubbles:true}));
    }
    check($(selector)?.value === value, 'failed to select ' + selector + ' ' + value);
  }
  function options(selector, values) {
    const select = $(selector);
    if (!values.length) return check(!select, 'unexpected ' + selector);
    check(select && !select.disabled, 'expected ' + selector);
    same([...select.options].filter(o => !o.disabled).map(o => o.value), values, selector);
    check(select.options.length === values.length, 'unexpected disabled options in ' + selector);
  }
  function capture(id, host, preset) {
    context = [where, id, host, preset].filter(Boolean).join(' / ');
    const edit = $('#edit'), download = $('#download'), payload = $('#payload');
    check(payload?.textContent.trim(), 'missing agent request');
    const request = JSON.parse(payload.textContent);
    const photo = $('#detail .photo .art');
    check(photo && (photo.querySelector('img') || photo.textContent.trim()), 'empty preview');
    for (const img of photo.querySelectorAll('img')) images.add(img.src);
    if (!host) {
      check($('#detail .locked') && !edit && !download && !$('#host') && !$('#preset'), 'expected inspection only');
      rows.push({id,request});
      return;
    }
    check(edit?.href && download?.href && download.download.endsWith('.json'), 'missing editor or JSON download');
    check(!$('#detail .locked'), 'unexpected fixed entry');
    rows.push({id,host,preset,request,link:edit.href,download:download.href,photo:photo.querySelector('img')?.src});
  }

  choose('#where', where);
  const filter = $('#kinds button[data-filter="' + kind + '"]');
  check(filter && !filter.disabled, 'missing kind filter');
  filter.click();
  check($('#kinds button[aria-pressed=true]')?.dataset.filter === kind, 'kind selection did not stick');
  const buttons = [...document.querySelectorAll('#list button[data-id]')];
  if (!where) same(buttons.map(b => b.dataset.id), items.map(i => i.id), 'result buttons');
  for (const img of document.images) images.add(img.src);
  for (const {id,name,hosts} of items) {
    context = id + ' ' + where;
    const button = buttons.find(b => b.dataset.id === id);
    check(button?.isConnected && !button.disabled, 'missing result');
    button.click();
    check(button.getAttribute('aria-pressed') === 'true' && $('#item-title')?.textContent === name, 'wrong inspector');
    if (!hosts.length) {
      capture(id);
      continue;
    }
    options('#host', hosts.length === 1 ? [] : hosts.map(x => x.host));
    for (const {host,presets} of hosts) {
      context = id + ' / ' + host;
      if (hosts.length > 1) choose('#host', host);
      options('#preset', presets.length ? ['', ...presets] : []);
      for (const preset of ['', ...presets]) {
        if (presets.length) choose('#preset', preset);
        capture(id,host,preset);
      }
    }
  }
  return {rows, images:[...images]};
}

function replay(row, base) {
  const {id,host,preset,request} = row;
  const label = [id,host,preset].filter(Boolean).join(' / ');
  const design = host && {host, ...(preset ? {preset} : {})};
  assert.deepEqual(request, {library:{id, ...(design ? {design} : {})}}, label + ' agent request');
  const result = api.execute('catalog', request);
  if (!host) {
    assert.deepEqual(result, L.get(id), label + ' inspection');
    return;
  }
  assert.equal(result.id,id);
  assert.equal(result.host,host);
  const link = new URL(row.link);
  // Editor focus is a UI hint independent of the canonical specification.
  link.search = '';
  assert.equal(link.href, new URL(L.link(result.spec), base).href, label + ' editor URL');
  const image = runtimes[result.spec.model].preview(result.spec);
  assert.ok(image, label + ' has no matching offline render');
  assert.equal(row.photo, new URL(image,link).href, label + ' rendered image');
  assert.deepEqual(api.engine(result.spec.model).fromHash(link.hash), result.spec, label + ' editor document');
  assert.match(row.download, /^data:application\/json(?:;charset=utf-8)?,/i, label + ' download type');
  const json = decodeURIComponent(row.download.slice(row.download.indexOf(',') + 1));
  assert.deepEqual(JSON.parse(json), result.spec, label + ' downloaded document');
}

async function main() {
  let browser, server;
  try {
    if (process.argv.includes('--live')) server = await require('../server.cjs').listen({port:0});
    const url = server ? 'http://127.0.0.1:' + server.address().port + route : local;
    browser = await launch();
    const page = await browser.newPage({viewport:{width:1440,height:900}});
    const faults = [], images = new Set(), ids = new Set(), designs = new Set();
    const counts = {items:0, fixed:0, hosts:0, presets:0, scopedFixed:0};
    page.on('pageerror', e => faults.push(e.message));
    page.on('console', m => { if (m.type() === 'error') faults.push(m.text()); });
    page.on('request', r => {
      if (new URL(r.url()).origin !== new URL(url).origin) faults.push('Unexpected request ' + r.url());
    });
    page.on('response', r => { if (r.status() >= 400) faults.push([r.status(),r.url()]); });
    page.on('requestfailed', r => {
      // Changing selections can cancel an in-flight image. Decode every URL separately below.
      if (r.resourceType() !== 'image' || r.failure().errorText !== 'net::ERR_ABORTED')
        faults.push([r.url(),r.failure()]);
    });
    await page.goto(url);
    assert.deepEqual(faults, []);
    for (const group of plan()) {
      const result = await page.evaluate(traverse, group);
      for (const image of result.images) images.add(image);
      for (const row of result.rows) {
        replay(row,url);
        ids.add(row.id);
        if (!row.host) {
          counts[group.where ? 'scopedFixed' : 'fixed']++;
          continue;
        }
        const key = JSON.stringify([row.id,row.host,row.preset]);
        assert(!designs.has(key), 'duplicate design ' + key);
        designs.add(key);
        counts[row.preset ? 'presets' : 'hosts']++;
      }
    }
    counts.items = ids.size;
    assert.deepEqual(counts, {items:106, fixed:13, hosts:200, presets:313, scopedFixed:45});
    assert.equal(designs.size,513);
    assert(images.size > 20, 'expected gallery and inspector images');
    await page.evaluate(async urls => {
      await document.fonts.ready;
      await Promise.all(urls.map(async src => {
        const image = new Image();
        image.src = src;
        try { await image.decode(); } catch { throw Error('Cannot decode ' + src); }
        if (!image.naturalWidth || !image.naturalHeight) throw Error('Empty image ' + src);
      }));
    }, [...images]);
    assert.deepEqual(faults, []);
    console.log(server ? 'HTTP' : 'file', {...counts, designs:designs.size, images:images.size, faults:faults.length});
  } finally {
    await browser?.close();
    server?.closeAllConnections();
    server?.close();
  }
}
main().catch(e => { console.error(e); process.exitCode = 1; });
