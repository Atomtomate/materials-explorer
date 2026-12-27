'use strict';
// A single, offline study. Verify the projection and measurements before publishing.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {createHash} = require('node:crypto');
const I = require('../../library/scenes/engine.js');
const plan = require('../../library/trial/bench.json');
const studio = path.resolve(__dirname, '../..');
const output = path.resolve(studio,'../../../output/nocturne/bench-study');
const source = fs.readFileSync(path.resolve(studio,plan.source));
const design = I.resolve(I.parse(source.toString('utf8')));
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const views = ['high','low'], lights = ['left','right'];
const figures = views.flatMap(v => lights.map(k => v+'-'+k));
const ids = [...figures,...lights.map(k => 'high-'+k+'-bare')];
const sizes = {
  560:'Follow the hand and the scale marks. To inspect the lettering, open the dial detail above.',
  360:'The high view keeps the scale marks separate. The lower angle makes the gap beneath the leather easier to see.',
  240:'The hand is easiest to follow from above. In the low view, a reflection can compete with the hand. Use the saved value for an exact reading.'
};

function evidence(dir, draft=false) {
  const files = new Map();
  function include(name) {
    const bytes = fs.readFileSync(path.join(dir,name));
    files.set(name,bytes);
    if (name.endsWith('.json')) {
      const text = bytes.toString('utf8');
      assert(!/(?:[A-Za-z]:[\\/]|[\\/](?:Users|home|AppData|\.work)[\\/])/i.test(text),name+' has a local path');
      return JSON.parse(text);
    }
    assert.equal(bytes.toString('ascii',1,4),'PNG',name);
    assert(!bytes.includes(Buffer.from('tEXtFile\0')),name+' includes Blender metadata');
    return bytes;
  }
  const metrics = include('readings.json');
  assert.equal(metrics.draft,draft);
  assert.deepEqual(metrics.widths,[560,360,240]);
  const all = Object.fromEntries(ids.map(id=>[id,include(id+'.json')]));
  const first = all['high-left'];
  const station = require('../../../../../output/nocturne/scene-trial/native.json');
  assert.equal(hash(fs.readFileSync(path.join(studio,'library/trial/window.py'))), station.records['window.py']);
  assert.deepEqual(station.reports['native-window'].supports,[first.support.name]);
  assert(Math.abs(first.support.topMm+35) <= first.support.toleranceMm);
  assert(first.assembly.clearanceMm >= -first.support.toleranceMm);
  assert.equal(first.assembly.gaugeContacts,453);
  assert.equal(first.contacts.length,4);
  assert.equal(new Set(first.contacts.map(p=>p.part)).size,4);
  const gap = Math.max(...first.contacts.flatMap(c=>[c.strapDistanceMm,c.seatDistanceMm]));
  assert(gap <= first.support.toleranceMm && first.support.toleranceMm <= .005);
  const config = draft ? plan.draft : plan.final;
  assert.equal(first.reading,65);
  assert.equal(design.spec.locks.length,3);
  assert.equal(metrics.reading,first.reading);
  for (const id of ids) {
    const r = all[id], [view, light, bare] = id.split('-');
    assert.deepEqual([r.view,r.light,r.source,r.setting,r.quality],[view,light,plan.source,plan.setting,draft?'draft':'final']);
    assert.deepEqual(r.document,JSON.parse(source.toString('utf8')),id+' saved instrument');
    assert.deepEqual([r.id,r.bare,r.width,r.samples,r.seed,r.reading],
      [id,!!bare,config.width,config.samples,design.seed,design.values['gauge.reading']]);
    assert.equal(r.sourceSHA256,hash(source),id+' design bytes');
    assert.deepEqual(r.assemblyCamera,design.camera);
    assert.deepEqual(r.placement,plan.placement);
    for(const field of ['support','assembly','contacts','renderer']) assert.deepEqual(r[field],first[field],id+' '+field);
    const match = all[view+'-left'];
    assert.deepEqual(r.contextCamera,match.contextCamera);
    assert.deepEqual(r.projection,match.projection);
    assert.deepEqual(r.projection.worldToPixel,metrics.matrices[view]);
    assert.deepEqual(r.lighting,all['high-'+light].lighting);
    assert.equal(r.lighting.id,light);
    assert(r.projection.visibilityRays>0);
    for(const [key,value] of Object.entries(plan.views[view]))assert.deepEqual(r.contextCamera[key],value);
    const png = include(id+'.png');
    assert.equal(hash(png),r.imageSHA256,id+' PNG');
    const measurements = (bare ? metrics.bare : metrics.shots)[id];
    assert.deepEqual(measurements.size,[r.width,r.height]);
    if (bare) continue;
    assert.deepEqual(measurements.samples.map(s=>s.width),metrics.widths);
    for(const item of measurements.samples) {
      assert(metrics.widths.includes(item.width));
      assert.equal(item.file,'samples/'+id+'-'+item.width+'.png');
      assert.equal(hash(include(item.file)),item.fileSHA256,item.file);
    }
    if (id==='low-left') {
      for (const edge of ['top','bottom']) {
        const item = measurements.sensitivity[edge];
        assert.equal(item.file,'samples/low-left-240-'+edge+'.png');
        assert.equal(hash(include(item.file)),item.fileSHA256,item.file);
      }
    }
  }
  const light=Object.fromEntries(lights.map(k=>[k,all['high-'+k].lighting]));
  for(const field of ['fillLights','ambient','reflectors','sizeMm','kelvin','exposureEV','nominalPowerW','targetMm'])
    assert.deepEqual(light.left[field],light.right[field],field);
  assert(light.left.positionMm[0]<0 && light.right.positionMm[0]>0);
  assert.deepEqual(light.left.positionMm.slice(1),light.right.positionMm.slice(1));
  assert(Math.abs(light.left.greyCard.Y/light.right.greyCard.Y-1)<.01,'Grey cards differ by over 1%');
  const link=I.link(design.spec);
  assert.deepEqual(I.fromHash(link.slice(link.indexOf('#'))),design.spec);
  // Chrome can navigate to a file:// JSON target despite a download attribute.
  // Retain the exact source text so an offline download needs no fetch or server.
  const downloads={'cuff.json':source.toString('utf8')};
  for (const [file,bytes] of files) if (file.endsWith('.json')) downloads[file]=bytes.toString('utf8');
  const data = {
    draft, downloads,
    editor:'../../../desk/materials/studio/library/'+link,
    views:plan.views, light, sizes,
    settings:[
      ['Gauge reading', first.reading+'% · '+design.spec.locks.length+' locked fields'],
      ['Source camera',design.camera.yawDeg+'° yaw, '+design.camera.tiltDeg+'° tilt, '+design.camera.rollDeg+'° roll'],
      ['Placement',plan.placement.rotationDeg[0]+'° about X · '+plan.placement.scale+'× scale'],
      ['Support',first.contacts.length+' strap ends · '+Math.round(first.support.topMm)+' mm elevation'],
      ['Largest contact error',gap.toFixed(6)+' mm'],
      ['Exposure and seed',first.lighting.exposureEV+' EV · '+first.seed],
      ['Frame',first.width+' × '+first.height+' px · '+first.samples+' samples']
    ]
  };
  files.set('evidence.js',Buffer.from('window.benchStudy='+JSON.stringify(data)+';\n'));
  return files;
}

function publish(draft) {
  const dir = path.join(studio,'.work/bench', draft ? 'draft' : '');
  const files = evidence(dir,draft);
  const target = draft ? path.resolve(studio,'../../../.qa/nocturne/bench-study') : output;
  if (draft) {
    for (const f of ['bench.css','bench.js']) files.set(f,fs.readFileSync(path.join(output,f)));
    const preview = fs.readFileSync(path.join(output,'index.html'),'utf8')
      .replaceAll('../scene-trial/', '../../../output/nocturne/scene-trial/')
      .replace('Placement study','Draft · Placement study');
    files.set('index.html',preview);
  }
  for(const [name,bytes] of files) {
    const file=path.join(target,name);
    fs.mkdirSync(path.dirname(file),{recursive:true});
    fs.writeFileSync(file,bytes);
  }
  console.log('Prepared',files.size,'files in',target);
}
function verify() {
  const files = evidence(output);
  assert.deepEqual(fs.readFileSync(path.join(output,'evidence.js')),files.get('evidence.js'),
    'Browser data differs from measured evidence. Rebuild the study.');
  console.log('Verified the Station 3A bench, six frames, twelve size crops, two glare checks and the offline viewer data.');
}
if (require.main===module) {
  const args=process.argv.slice(2);
  if (!args.length) verify();
  else if (args.length===1 && ['--publish','--draft'].includes(args[0])) publish(args[0]==='--draft');
  else throw Error('Use node composer/qa/bench-study.cjs [--publish | --draft]');
}
module.exports = {verify};
