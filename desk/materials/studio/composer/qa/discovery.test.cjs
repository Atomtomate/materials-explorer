'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const briefs = require('./discovery.json');
const {execute} = require('../operations.cjs');
const {find} = require('../../concepts/library.js');
const {search} = require('../../concepts/matcher.js');
const {studies} = require('../../scenes/inventory/reviews.json');
const query = concepts => execute('catalog',{concepts});
const ids = result => result.items.map(item => item.id);

test('complaints and paraphrases reach useful methods without reversing exclusions', () => {
  assert.equal(new Set(briefs.map(row=>row.case)).size,briefs.length);
  for (const {task,want,avoid=[],object,first} of briefs) {
    const plan = query({task});
    const lookup = query({q:task});
    for (const result of [plan,lookup]) {
      const got = ids(result);
      for (const id of want) assert.ok(got.includes(id),task+' needs '+id+' in '+got);
      for (const id of avoid) assert.ok(!got.includes(id),task+' should omit '+id);
      if (first) assert.equal(got[0],first,task);
      if (object) assert.ok(result.checks?.some(check=>check.id===object &&
        (!first || check.methods.includes(first))),task);
      for (const {id,methods,href,check} of result.checks || []) {
        assert.ok(check && methods.length && methods.every(method=>got.includes(method)));
        const [file,fragment] = href.split('#');
        assert.ok(fs.existsSync(path.resolve(__dirname,'../..',file)),file);
        if(id==='pull') continue;
        const study = studies.find(study=>study.id===id);
        assert.ok(study && methods.every(method=>study.methods.some(m=>m.id===method)),task);
        const params = new URLSearchParams(fragment);
        if (params.has('method')) {
          assert.equal(params.get('item'),id);
          assert.ok(study.comparisons.some(c=>c.id===params.get('method')),href);
        }
      }
    }
    assert.deepEqual(ids(lookup), search(task).rows.map(c=>c.id),task);
    if (!find(task).length) assert.deepEqual(ids(plan),ids(lookup),task);
  }
});

test('one change of intent reverses the recommendation across different subjects', () => {
  for (const q of ['No shadows','Leave no shadows','No shadows please','Omit the cast shadow']) {
    assert.deepEqual(ids(query({task:q})),[],q);
    assert.deepEqual(ids(query({q})),[],q);
  }
  for (const part of ['key','lever','candlestick','wheel','drawer handle']) {
    for (const verb of ['casts','throws','leaves','produces']) {
      const task = 'The '+part+' '+verb+' no shadow on the table.';
      const result = query({task});
      assert.ok(ids(result).includes('shadows'),task);
      assert.ok(!ids(result).includes('foliage'),task);
    }
    for (const task of ['Show the '+part+' without shadows.', 'Remove the shadow below the '+part+'.']) {
      assert.ok(!ids(query({task})).includes('shadows'),task);
    }
  }
});

test('named exclusions own their shared words without cancelling a different request', () => {
  for (const [task,omit,want] of [
    ['Show motion without motion blur','blur'],
    ['Show waves without the ocean wave spectrum','ocean'],
    ['Show clouds without volumetric clouds','clouds'],
    ['Show rays of light without god rays','rays','lighting'],
    ['Soft shadows, no contact shadows','contact','shadows'],
    ['Soften the cast shadows, no contact shadows','contact','shadows'],
    ['Specular reflection, no planar reflection','planar','specular'],
    ['Planar reflection, no screen-space reflections','ssr','planar'],
    ['Show spray without motion blur or god rays','blur','particles'],
    ['Show motion without motion blur, but keep the glare down','blur','specular']
  ]) {
    for (const result of [query({task}),query({q:task})]) {
      assert(!ids(result).includes(omit),task);
      assert(!result.related?.some(c=>c.id===omit),task);
      if (want) assert(ids(result).includes(want),task);
    }
  }
});

test('inferred searches count every match and can show more than the default shortlist', () => {
  const q = 'glare, plastic, floating pull, steam, storm clouds, rolling terrain';
  const all = ids(query({task:q,limit:10}));
  assert.equal(all.length,6);
  for (const limit of [undefined,1,4,5,10]) {
    const result = query(limit ? {q,limit} : {q});
    assert.equal(result.suggested,true);
    assert.equal(result.count,all.length);
    assert.deepEqual(ids(result),all.slice(0,limit??4));
    for (const check of result.checks||[]) assert(check.methods.every(id=>ids(result).includes(id)));
  }
  assert.equal(query({task:q}).count,4);
  assert.equal(query({q,group:'surface',limit:1}).count,query({q,group:'surface'}).items.length);
});

test('new combinations transfer to other light sources and transparent covers', () => {
  for (const source of ['lamp','torch','spotlight','bulb']) {
    for (const surface of ['workbench','staircase','drawing','dial']) {
      for (const task of [
        'The '+source+' is bright but the '+surface+' stays unlit.',
        'The '+source+' is on but no light reaches the '+surface+'.'
      ]) {
        assert.ok(ids(query({task})).includes('lighting'),task);
        assert.ok(ids(query({q:task})).includes('lighting'),task);
      }
    }
  }
  for (const cover of ['crystal','window','transparent cover','lens']) {
    for (const detail of ['hands','maker’s mark','numerals']) {
      const task = 'I can barely make out the '+detail+' through the '+cover+'.';
      const all = ids(query({task}));
      assert.ok(all.includes('specular') && all.includes('hierarchy'),task);
    }
  }
});

test('literal terms, collections, filters and request limits still govern discovery', () => {
  for (const q of ['UV','gauge.roughness','screen-space reflections','roughness','floating']) {
    assert.deepEqual(ids(query({q})),find(q).map(c=>c.id));
    assert.equal(query({q}).suggested,undefined);
  }
  const task='The book looks like a solid block.';
  assert.equal(query({q:task}).suggested,true);
  for(const request of [{task},{q:task}]) {
    const single=query({...request,limit:1});
    assert.equal(single.items.length,1);
    assert.deepEqual(single.checks[0].methods,ids(single));
    const none=query({...request,group:'world'});
    assert.deepEqual(none.items,[]);
    assert.equal(none.checks,undefined);
    assert.deepEqual(query({...request,collection:'jet'}).items,[]);
  }
  const pair=query({task:'The handle casts no shadow. The open book looks like a slab.'});
  assert.deepEqual(pair.checks.map(check=>check.id),['pull','atlas']);
  assert.ok(!JSON.stringify(query({task:'The private-example-999 handle casts no shadow'})).includes('private-example-999'));
});
