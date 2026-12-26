'use strict';
// node --test library/mechanism/extract.test.cjs
const assert = require('node:assert/strict');
const fs = require('node:fs');
const {test} = require('node:test');
const vm = require('node:vm');
const M = require('./mesh.js');
const I = require('../scenes/engine.js');
const definition = require('../components/gauge.json');
const frames = new Map(definition.attachments.map(f => [f.id, f.originMm]));
const specs = new Map(definition.parts.map(p => [p.id, p]));
const joints = new Map(definition.joints.map(j => [j.part, j]));
const radians = angle => angle * Math.PI / 180;
const near = (a,b,eps=1e-4) => assert.ok(Math.abs(a-b) < eps, a + ' expected ' + b);

function checkPart(part) {
  const spec = specs.get(part.id);
  assert(spec);
  assert.equal(part.jointId, joints.get(part.id)?.id || null);
  assert.deepEqual(part.originMm, frames.get(spec.attachment || 'mount.back'));
  const min = [Infinity,Infinity,Infinity], max = [-Infinity,-Infinity,-Infinity];
  for (const piece of part.pieces) {
    assert(spec.slots.includes(piece.slot));
    const {positions:p, normals:n, indices:i} = M.decode(piece);
    assert(p instanceof Float32Array && n instanceof Float32Array && i instanceof Uint16Array);
    assert.equal(p.length, n.length);
    assert.equal(p.length, piece.count*3);
    assert.equal(i.length, piece.length);
    assert(i.length > 0 && i.length%3 === 0 && piece.count <= 65535);
    assert(i.every(k => k < piece.count));
    assert.equal(new Set(i).size, piece.count);
    for (let j = 0; j < p.length; j += 3) {
      near(Math.hypot(n[j],n[j+1],n[j+2]), 1);
      for (let k = 0; k < 3; k++) {
        min[k] = Math.min(min[k],p[j+k]);
        max[k] = Math.max(max[k],p[j+k]);
      }
    }
    let area = 0, reversed = 0;
    for (let j = 0; j < i.length; j+=3) {
      const a=i[j]*3, b=i[j+1]*3, c=i[j+2]*3;
      const ux=p[b]-p[a], uy=p[b+1]-p[a+1], uz=p[b+2]-p[a+2];
      const vx=p[c]-p[a], vy=p[c+1]-p[a+1], vz=p[c+2]-p[a+2];
      const x=uy*vz-uz*vy, y=uz*vx-ux*vz, z=ux*vy-uy*vx;
      const surface = Math.hypot(x,y,z);
      assert(surface > 0);
      area += surface;
      const dot = x*(n[a]+n[b]+n[c])+y*(n[a+1]+n[b+1]+n[c+1])+z*(n[a+2]+n[b+2]+n[c+2]);
      if (dot < 0) reversed += surface;
    }
    assert(reversed/area < .005, part.id + '/' + piece.slot + ' winding ' + reversed/area);
  }
  for (let k=0; k<3; k++) {
    near(min[k],part.boundsMm.min[k]);
    near(max[k],part.boundsMm.max[k]);
    assert(min[k]+part.originMm[k] >= M.boundsMm.min[k]-.0001);
    assert(max[k]+part.originMm[k] <= M.boundsMm.max[k]+.0001);
  }
}

test('Classic browser script and Node share a compact indexed mesh library', () => {
  const source = fs.readFileSync(require.resolve('./mesh.js'), 'utf8');
  assert(Buffer.byteLength(source) < 4_000_000);
  const scope = {atob};
  vm.runInNewContext(source, scope);
  const browser = scope.InstrumentMesh;
  assert.equal(M.id, definition.id);
  assert.equal(M.units, 'mm');
  assert.deepEqual(M.boundsMm, definition.boundsMm);
  assert.deepEqual(M.slots, definition.slots.map(s => s.id));
  assert.equal(browser.id,M.id);
  const example = browser.getParts(5,'dense').find(p => p.jointId === 'driver').pieces[0];
  const comparison = M.getParts(5,'dense').find(p => p.jointId === 'driver').pieces[0];
  assert.deepEqual(Array.from(browser.decode(example).positions), Array.from(M.decode(comparison).positions));
});

test('All ten geometry variants match the resolver, including reused parts and slots', () => {
  assert.equal(Object.keys(M.variants).length, 10);
  const used = new Set(), pieces = new Set();
  for (const doc of I.matrix()) {
    const {values:v,mechanism:m} = I.resolve(doc);
    const parts = M.getParts(v['gauge.construction'], v['gauge.ornament']);
    assert.deepEqual(parts.map(p => p.id), m.parts);
    for (const part of parts) {
      assert(!part.jointId || Object.hasOwn(m.rotationDeg,part.jointId));
      used.add(part);
      for (const piece of part.pieces) pieces.add(piece.slot);
    }
  }
  for (let n=1; n<=5; n++) {
    const dense = M.getParts(n,'dense');
    for (const part of M.getParts(n,'sparse')) assert(dense.includes(part));
  }
  assert.equal(used.size + 1, Object.keys(M.parts).length);
  assert.deepEqual(pieces, new Set(M.slots));
  assert.throws(() => M.getParts(6,'dense'), RangeError);
  for (const p of Object.values(M.parts)) checkPart(p);
});

test('The neutral blade points up and the 30 and 20 tooth tips start at +X', () => {
  const parts = M.getParts(5,'dense');
  const hand = parts.find(p => p.jointId === 'reading');
  const crystal = parts.find(p => p.id === 'crystal');
  const stops = parts.find(p => p.id === 'scale.stops');
  assert(hand.boundsMm.min[2] + hand.originMm[2] - stops.boundsMm.max[2] >= .7);
  assert(crystal.originMm[2] + crystal.boundsMm.min[2] - hand.originMm[2] - hand.boundsMm.max[2] >= .5);
  const tips = [];
  for (const piece of hand.pieces) {
    const p = M.decode(piece).positions;
    for (let i=0; i<p.length; i+=3) {
      assert(Math.hypot(p[i],p[i+1]) < 15);
      if (p[i+1] >= hand.boundsMm.max[1]-.001) tips.push(p[i]);
    }
  }
  near(tips.reduce((a,b)=>a+b)/tips.length, 0, .01);
  assert(hand.boundsMm.max[1] > 13);
  for (const part of parts.filter(p => p.jointId && p !== hand)) {
    const n = joints.get(part.id).teeth;
    const pitch = definition.gearPair.moduleMm*n/2;
    const teeth = new Set();
    for (const piece of part.pieces) {
      const p = M.decode(piece).positions;
      for (let i=0; i<p.length; i+=3) {
        const r = Math.hypot(p[i],p[i+1]);
        if (r < pitch + .31) continue;
        const t = Math.atan2(p[i+1],p[i])*n/(2*Math.PI);
        near(t, Math.round(t), .19);
        teeth.add((Math.round(t)+n)%n);
      }
    }
    assert.equal(teeth.size,n);
  }
  for (let reading=0; reading<=100; reading++) {
    const {rotationDeg:a} = I.resolve(I.create({'gauge.reading':reading})).mechanism;
    const theta = radians(a.reading);
    const y = hand.boundsMm.max[1];
    const direction = Math.atan2(-y*Math.sin(theta), y*Math.cos(theta));
    near(direction,radians(-135+2.7*reading));
    near(a.driver-joints.get('movement.driver').phaseDeg,a.reading);
    near(a.pinion-joints.get('movement.pinion').phaseDeg,-1.5*a.reading);
  }
});

test('Exact VOLUME and 3A plus printable label layout and unsupported characters', () => {
  const caption = text => M.getParts(5,'dense',text).find(p => p.id === 'scale.label');
  assert.equal(caption('VOLUME'), caption(undefined));
  assert.equal(caption('3A'), M.parts['scale.label@3A']);
  for (const text of ['', '   ', '12\n3', 'あ', 'MORE THAN TWELVE']) assert.equal(caption(text),undefined);
  assert(M.supportsLabel(''));
  assert(!M.supportsLabel('é'));
  assert(!M.supportsLabel('MORE THAN TWELVE'));
  for (let i=33; i<127; i++) {
    const text = String.fromCharCode(i).repeat(12);
    assert(M.supportsLabel(text));
    const part = caption(text);
    assert(part && part.pieces[0].count <= 65535);
    assert(part.boundsMm.min[0] > -8 && part.boundsMm.max[0] < 8);
    assert(part.boundsMm.min[1] > -9 && part.boundsMm.max[1] < -6);
    assert(part.boundsMm.min[2] > 8 && part.boundsMm.max[2] < 8.15);
  }
  checkPart(caption('OPUS 7'));
});
