'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const {execute} = require('../operations.cjs');
const {concepts, groups, sources, byId, find, hasStudy} = require('../../concepts/library.js');
const {interactions, order} = require('../../concepts/plan.cjs');
const library = require('../../library/collection.js');
const query = p => execute('catalog', {concepts:p});
const ids = result => result.items.map(c => c.id);
const finishes = require('./concepts-finishes.json');

test('named finishes and material layers open the reviewed pairs and their investigation sections', () => {
  const {studies} = require('../../scenes/inventory/reviews.json');
  const methods = {'reading-lamp':'pbr','star-glass':'roughness'};
  for (const {task,subjects,trial='roughness'} of finishes) {
    for (const p of [{task},{q:task}]) {
      const {items,checks} = query(p);
      assert.deepEqual(checks.map(check=>check.id),subjects,task);
      assert.deepEqual(items.slice(0,subjects.length).map(c=>c.id),subjects.map(id=>methods[id]));
      for (const {id,href,comparison,evidence,methods:chosen} of checks) {
        const study = studies.find(s=>s.id===id);
        assert.deepEqual(chosen,[methods[id]]);
        assert(study.methods.some(m=>m.id===methods[id]));
        assert.equal(href,'scenes/inventory/index.html#item='+id+'&method='+trial);
        assert.equal(comparison.id,trial);
        const {left,right} = study.comparisons.find(p=>p.id===comparison.id);
        assert.deepEqual(comparison.labels,[left.label,right.label]);
        assert.deepEqual(comparison.images,[left,right].map(side=>path.posix.join('scenes/inventory',side.src)));
        const report = execute('catalog',evidence);
        assert(report.available && report.guide==='section' && report.study===id,task);
        for (const file of comparison.images) {
          assert(fs.existsSync(path.resolve(__dirname,'../..',file)));
          // The lamp roughness control is linked via the two-up viewer in the section.
          if (id==='reading-lamp' && trial==='roughness' && file===comparison.images[0]) continue;
          const relative = path.posix.relative('scenes/'+path.posix.dirname(report.path),file);
          assert(report.text.includes('('+relative+')'),task+' → '+file);
        }
      }
    }
  }
  const concepts = {task:finishes[2].task};
  const cli = require('node:child_process').execFileSync(process.execPath,[require.resolve('../cli.cjs'),'catalog','-'],
    {input:JSON.stringify({concepts}),windowsHide:true,encoding:'utf8'});
  assert.deepEqual(JSON.parse(cli),query(concepts));
});

test('material comparisons require the layer relationship and respect exclusions and filters', () => {
  for (const key of ['task','q']) {
    const trials = (phrase,filters) => (query({[key]:phrase,...filters}).checks || [])
      .map(c=>c.comparison?.id).filter(Boolean).sort();
    const dial = 'machined silver beneath blue enamel', band = 'the star band has blue glass';
    const both = dial+'. '+band;
    assert.deepEqual(trials(both),['silver','tint']);
    assert.deepEqual(trials(both,{group:'world'}),[]);
    assert.deepEqual(trials(both,{collection:'rally'}),['silver']);
    assert.deepEqual(trials(both,{collection:'jet'}),['tint']);
    assert.deepEqual(trials('Keep '+dial+' fixed. Compare tint on a glass surface.'),['tint']);
    assert.deepEqual(trials('Skip tint on a glass surface. Compare '+dial),['silver']);
    for (const phrase of ['glass','blue glass','tinted glass','engraved silver','glare hides the stars behind the glass',
      'glass beside engraved silver','enamel over brass','blue glass on a watch band','tint on a brass surface',
      'This is not cobalt glass over machined silver.', 'Not blue glass on the star band.',
      'No enamel over engraved silver.','Keep the tint on a glass surface fixed.','blue glass on the star band, no PBR'])
      assert.deepEqual(trials(phrase),[],phrase);
  }
});

test('flat finish trials respect the named feature, exclusions, limits and collection', () => {
  const [lamp,globe,both] = finishes;
  for (const task of ['The lamp looks flat.', 'A flat lamp next to the globe’s numbered scale.',
    'The lamp’s blue star band does not look flat.', 'The book looks flat near a globe.',
    'Not a flat blue star band.', 'My lamp does not have a flat blue star band.',
    'The chart scale looks artificial beside the globe.', 'The numbered scale on my chart looks flat.',
    'The watch’s blue star band looks flat.', 'The blue band on my watch looks flat beside the lamp.',
    'The lamp’s star band is visible. The table looks flat.', 'The globe’s scale. It does not look flat.',
    'The lamp is on but the paper stays dark.', 'Glare hides the numbers on the globe.',
    lamp.task+', no roughness changes.', globe.task+'. Keep roughness fixed.']) {
    for (const result of [query({task}),query({q:task})]) assert(!result.checks?.some(c=>c.comparison),task);
  }
  for (const input of [{task:both.task},{q:both.task}]) {
    assert.equal(query({...input,group:'world'}).checks,undefined);
    for (const [filters,expected] of [[{limit:1},lamp],[{collection:'jet'},lamp],[{collection:'rally'},globe]])
      assert.deepEqual(query({...input,...filters}).checks.map(c=>c.id),expected.subjects);
  }
  assert.deepEqual(query({task:'Leave the lamp’s blue star band alone. '+globe.task}).checks.map(c=>c.id),globe.subjects);
});

test('agent discovery follows the browser groups, search, credited sequences and examples', () => {
  const overview = execute('describe').concepts;
  assert.equal(overview.count, concepts.length);
  assert.deepEqual(overview.groups, groups);
  assert.equal(overview.uri, 'materials://concepts/index');
  const index = query({});
  assert.deepEqual(ids(index), Array.from(byId.keys()));
  assert.deepEqual(ids(query({collection:'studies'})), concepts.filter(hasStudy).map(c => c.id));
  for (const [collection,source] of Object.entries(sources)) {
    assert.deepEqual(ids(query({collection})), Object.keys(source.terms));
  }
  for (const group of Object.keys(groups)) {
    assert.deepEqual(ids(query({group})), concepts.filter(c => c.group === group).map(c => c.id));
  }
  for (const q of ['floating','screen-space reflections','gauge.roughness','UV','🧵']) {
    assert.deepEqual(ids(query({q})), find(q).map(c => c.id));
  }
  assert.equal(query({limit:2}).count, concepts.length);
  assert.equal(query({limit:2}).items.length, 2);
  assert.deepEqual(query({id:'particles'}).sources.map(s => [s.collection,s.term,s.position]),
    [['rally','Particles',9],['jet','Particle simulation',4]]);
  const exists = href => assert.ok(fs.statSync(path.resolve(__dirname,'../..',href.split(/[?#]/)[0])).isFile(), href);
  for (const {id,uri,comparisonKind,hasStudy} of index.items) {
    const c = query({id});
    assert.equal(uri, 'materials://concepts/' + id);
    assert.equal(c.uri,uri);
    assert.equal(c.apply,byId.get(id).apply);
    assert.equal(comparisonKind,c.comparison.images ? 'assets':'illustration');
    assert.equal(hasStudy,Boolean(c.study || c.examples.length));
    exists(c.href);
    if (c.study) exists(c.study.href);
    for (const example of c.examples) exists(example.href);
    for (const image of c.comparison.images || []) exists(image);
  }
  assert.equal(query({id:'occlusion'}).hasStudy,true);
  assert.equal(query({id:'occlusion'}).comparisonKind,'illustration');
  index.items[0].title = 'mutated';
  index.groups.surface = '';
  assert.notDeepEqual(query({}),index);
  assert.ok(groups.surface);
});

test('offline MCP comparison sheets match their labels, source images and illustration code',async () => {
  const manifest = require('../../concepts/previews/manifest.json');
  const {inputs,digest} = require('../bake-concepts.cjs');
  const sharp = require('sharp');
  assert.deepEqual(Object.keys(manifest),Array.from(byId.keys()));
  for (const c of concepts) {
    const record = manifest[c.id];
    assert.equal(record.input,inputs(c),'Rebuild ' + c.id + ' with node composer/bake-concepts.cjs');
    const image = fs.readFileSync(path.resolve(__dirname,'../..',query({id:c.id}).comparison.href));
    assert.equal(record.sha256,digest(image),c.id);
    const {format,width,height} = await sharp(image).metadata();
    assert.equal(format,'webp');
    assert.ok(width <= 900 && height <= 1120,c.id);
  }
});

test('short briefs find effects without naming techniques and preserve simple exclusions', () => {
  const cases = [
    ['The watch looks like shiny plastic, and glare makes the gauge unreadable at 48px.',
      ['hierarchy','roughness','pbr','specular']],
    ['Ground this floating drawer pull and soften the cast shadows.', ['contact','shadows']],
    ['The handle looks detached and the shadows are too harsh.', ['contact','shadows']],
    ['Make the wood less repetitive and show its pores.', ['textures','noise','normals']],
    ['Make this tiny dial readable without glare. Keep the camera unchanged.', ['hierarchy','specular']],
    ['Show steam without losing a small reading.', ['volume','hierarchy']],
    ['Storm clouds, god rays, waves and no motion blur.', ['clouds','rays','ocean']],
    ['Use PBR and normal maps, no god rays or particles.', ['pbr','normals']],
    ['Add speed without motion blur. Show spray.', ['particles']],
    ['Light the subject with HDRI and avoid exaggerated lens flare.', ['lighting','hdri']],
    ['A small volume control', ['hierarchy']]
  ];
  for (const [task,expected] of cases) {
    const result = query({task});
    assert.deepEqual(ids(result).sort(),expected.sort(),task);
    assert.deepEqual(result,query({task}));
    assert.equal(result.count,result.items.length);
    assert.ok(result.items.every(item => item.matched.length && item.verify));
    assert.deepEqual([...result.sequence].sort(),expected);
    assert.ok(result.related.every(c => !expected.includes(c.id) && c.via.every(id => expected.includes(id))));
  }
  assert.ok(!query({task:'Rain spray without motion blur'}).related.some(c => c.id==='blur'));
  assert.ok(!query({task:'Rain spray without motion blur',collection:'jet'}).related.some(c => c.id==='blur'));
  assert.deepEqual(ids(query({task:'Steam, fog and soft shadows',group:'air'})),['volume']);
  assert.deepEqual(ids(query({task:'Steam, fog and soft shadows',limit:1})),['shadows']);
  assert.deepEqual(ids(query({task:'Steam, fog and soft shadows',collection:'jet'})),[]);
  const miss=query({task:'Organize an appointment'});
  assert.equal(miss.count,0);
  assert.ok(miss.hint);
  assert.deepEqual(miss.groups,groups);
  assert.ok(!miss.brief);
  for (const c of concepts) {
    for (const task of [c.title,c.need,c.id]) assert.equal(ids(query({task}))[0],c.id,task);
  }
});

test('zoom briefs find a camera check and a surface to inspect', () => {
  for(const [brief,id] of [
    ['Zoom in to inspect engraved lines', 'height'],
    ['Check contact shadows at three magnifications', 'contact'],
    ['Inspect roughness in a close-up', 'roughness'],
    ['Look for wear at macro scale', 'wear']
  ]) {
    const result=query({task:brief});
    assert.ok(ids(result).includes('camera')&&ids(result).includes(id),brief);
    assert.ok(result.together.some(pair=>pair.ids.includes('camera')&&pair.ids.includes(id)),brief);
  }
});

test('book leaves, page curl and through-light stay distinct from plant leaves', () => {
  const task = 'A book looks like a video game slab. The cut page edges appear flat and painted. ' +
    'Show individual thin paper leaves curling, overlapping, scattering light and casting contact shadows at the scale of a desk.';
  const result = query({task});
  assert.deepEqual(ids(result),['contact','shadows','textures','scattering']);
  assert.deepEqual(query({task}),result);
  const cases = [
    ['Paper leaves', ['textures']],
    ['Page curl', ['shadows']],
    ['Overlapping sheets of paper', ['contact','textures']],
    ['Overlapping paper sheets', ['contact','textures']],
    ['Light passes through thin pages', ['scattering']],
    ['A fern with leaves by an open book', ['foliage']],
    ['Paper leaves and fern leaves', ['textures','foliage']],
    ['Keep the book leaves unchanged. Show fern leaves.', ['foliage']],
    ['Scattering light through fog above paper sheets', ['volume','textures']],
    ['Scattering light through thin paper', ['scattering']]
  ];
  for (const [brief,expected] of cases)
    assert.deepEqual(ids(query({task:brief})).sort(),expected.sort(),brief);
  assert.deepEqual(ids(query({task:'Paper leaves',collection:'jet'})),[]);
});

test('selected combinations keep exact membership and order, sequence the work and explain interactions', () => {
  assert.deepEqual([...order].sort(),Array.from(byId.keys()).sort());
  const pairs = new Set();
  for (const [a,b,advice] of interactions) {
    assert.ok(a!==b && byId.has(a) && byId.has(b) && advice.trim());
    const key=[a,b].sort().join('/');
    assert.ok(!pairs.has(key),key);
    pairs.add(key);
    assert.deepEqual(query({ids:[b,a]}).together,[{ids:[a,b],advice}]);
  }
  const picked = ['roughness','specular','pbr','hierarchy'];
  const plan = query({ids:picked});
  assert.deepEqual(ids(plan),picked);
  assert.deepEqual(plan.sequence,['hierarchy','pbr','specular','roughness']);
  assert.equal(plan.brief,plan.sequence.map(id => byId.get(id).apply).join(' '));
  assert.doesNotMatch(plan.brief,/nickel|buckles|brass|signal panel/i);
  assert.ok(plan.together.some(t => t.ids.includes('specular') && t.ids.includes('hierarchy')));
  assert.deepEqual(query({ids:['city','pbr']}).together,[]);
  assert.ok(query({ids:['planar','ssr']}).together[0].advice.includes('Choose'));
  assert.deepEqual(ids(query({ids:['grade']})),['grade']);
});

test('host controls come from the selected model and respect explicit and inherited locks', () => {
  for (const host of Object.keys(library.hostNames)) {
    const spec = library.base(host);
    const result = query({host});
    assert.deepEqual(result,query({spec}));
    assert.equal(result.design.host,host);
    assert.equal(result.design.model,spec.model);
    assert.ok(Object.keys(result.design.controls).length);
    const {values} = execute('resolve',{spec});
    for (const c of result.items) {
      assert.equal(!!c.guidanceOnly,!c.testWith.length,c.id);
      for (const key of c.testWith) {
        assert.ok(Object.hasOwn(values,key));
        assert.equal(result.design.controls[key].value,values[key]);
        if (host === 'control') assert.ok(!key.startsWith('materials.leather'));
      }
    }
  }
  const spec = execute('new',{model:'nocturne.station@1',locks:['gauge.roughness','light.kelvin']});
  const original = structuredClone(spec);
  const {items,design} = query({spec,ids:['roughness','lighting','ssr']});
  assert.deepEqual(spec,original);
  assert.deepEqual(design.locks,spec.locks);
  const controls = design.controls;
  assert.equal(controls['gauge.roughness'].locked,true);
  assert.equal(controls['gauge.roughness'].source,'materials.roughness');
  assert.deepEqual(controls['materials.roughness'].protects,['gauge.roughness']);
  assert.deepEqual(controls['environment.id'].protects,['light.kelvin']);
  assert.ok(!items.flatMap(i=>i.testWith).some(p => controls[p].locked || controls[p].protects));
  assert.deepEqual(items[2].testWith,[]);
  assert.equal(items[2].guidanceOnly,'no mapped control');
  assert.ok(items[0].testWith.includes('lamp.roughness'));
  const b = execute('patch',{spec,changes:{'lamp.roughness':0.65}});
  assert.deepEqual(execute('diff',{a:spec,b}).effective.map(c => c.path),['lamp.roughness']);
  assert.throws(()=>execute('patch',{spec,changes:{'materials.roughness':0.65}}),e=>e.issue.code==='LOCKED');
  assert.deepEqual(spec,original);
  const locked = execute('new',{locks:['scene.lighting']});
  assert.equal(query({spec:locked,id:'lighting'}).guidanceOnly,'protected');
  const review = query({spec:locked,ids:['roughness','lighting']});
  assert.ok(review.brief.includes(byId.get('lighting').verify));
  assert.ok(!review.brief.includes(byId.get('lighting').apply));
  assert.ok(review.brief.includes(byId.get('roughness').apply));
  assert.deepEqual(review.together,[]);
  const local = execute('new',{values:{'handles.left.roughness':0.5},locks:['handles.left.roughness']});
  assert.ok(query({spec:local,id:'roughness'}).testWith.includes('materials.hardware.roughness'));
});

test('invalid selectors, IDs, filters, contexts and edits fail before returning a partial plan', () => {
  assert.equal(query({limit:byId.size}).items.length,byId.size);
  for (const [concepts,code,at] of [
    [null,'EXPECTED_OBJECT',''],[[],'EXPECTED_OBJECT',''],
    [{task:' '},'INVALID_VALUE','/task'],[{q:'x'.repeat(241)},'INVALID_VALUE','/q'],
    [{task:'x'.repeat(4097)},'INVALID_VALUE','/task'],[{limit:0},'INVALID_VALUE','/limit'],
    [{limit:byId.size + 1},'INVALID_VALUE','/limit'],[{limit:0.5},'INVALID_VALUE','/limit'],
    [{ids:[]},'INVALID_VALUE','/ids'],[{ids:'pbr'},'INVALID_VALUE','/ids'],
    [{ids:['pbr','pbr']},'DUPLICATE_ID','/ids'],[{id:'missing'},'UNKNOWN_ID','/id'],
    [{ids:['pbr','missing']},'UNKNOWN_ID','/ids/1'],[{id:'pbr',limit:1},'ARGUMENTS',''],
    [{id:'pbr',q:'metal'},'ARGUMENTS',''],[{task:'dust',ids:['blur']},'ARGUMENTS',''],
    [{group:'constructor'},'INVALID_VALUE','/group'],[{collection:'foo'},'INVALID_VALUE','/collection'],
    [{host:'cuff',spec:{}},'ARGUMENTS','/host'],[{host:'missing'},'INVALID_VALUE','/host'],
    [{host:['cuff']},'INVALID_VALUE','/host'],[{spec:null},'EXPECTED_OBJECT','/spec'],
    [{spec:{}},'WRONG_MODEL','/spec/model'],[{spec:{model:'nocturne.station@1'}},'MISSING_FIELD','/spec/values'],
    [{changes:{}},'UNKNOWN_FIELD','/changes'],[{'a~/b':1},'UNKNOWN_FIELD','/a~0~1b']
  ]) assert.throws(() => query(concepts),e => e.issue?.code===code && e.issue.path==='/concepts'+at,JSON.stringify(concepts));
  for (const extra of [{model:'nocturne.scene@1'},{library:{}}])
    assert.throws(()=>execute('catalog',{concepts:{},...extra}),e=>e.issue?.code==='ARGUMENTS');
});
