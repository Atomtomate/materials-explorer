'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const R=require('../../scenes/inventory/register.js');
const bind=require('../../scenes/inventory/map.js');
const original=bind(R,require('../../scenes/inventory/picking.js'));
const revised=bind(R,require('../../scenes/inventory/revised.js'),require('../../scenes/inventory/assignments.json'));

test('a separate reflector owns the lining while rolled beads still share their carriers',()=>{
  const owned=id=>revised.parts(R.get(id)).map(name=>revised.node(name).partId).sort();
  const shared=id=>revised.shared(R.get(id))?.parts.map(name=>
    [revised.node(name).partId,revised.owning(name).id]).sort()??null;
  for(const id of ['lamp-lining','lamp-beads','lamp-bulb']){
    const row=R.get(id);
    assert.deepEqual(original.parts(row).toSorted(),row.parts.toSorted());
    assert.equal(original.shared(row),null);
  }
  // Inspect native IDs first. A missing shade.liner rule falls through to shade.
  const dressed=revised.items.some(n=>n.study==='reading-lamp'&&
    ['shade.liner','globe.envelope','globe.keeper'].includes(n.partId));
  assert.deepEqual(owned('lamp-lining'),dressed?['shade.liner']:[]);
  assert.deepEqual(shared('lamp-lining'),dressed?null:[['shade','reading-lamp']]);
  assert.deepEqual(owned('lamp-bulb'),dressed?['bulb','globe.envelope','globe.keeper','globe.neck']:['bulb','globe.neck']);
  assert.deepEqual(owned('lamp-beads'),[]);
  assert.deepEqual(shared('lamp-beads'),[['shade','reading-lamp'],['socket','lamp-socket']]);
});

test('the glass, primary stars, clips, transit and chart lights map to their own rows',()=>{
  const stars=revised.items.filter(n=>n.study==='star-glass'&&n.partId==='stars');
  const almanac=stars.some(n=>n.pieceId==='stars.vault');
  const families={
    'star-glass':almanac?'bed blind hem horizon strip vault':'chart figure galaxy margin point',
    'binary-stars':almanac?'binary coupling eclipse foil foot footrim lead mantle mirror neck reticle shadeFoot shoulder source stem':'binary reticle',
    'star-rays':'ray',
    'transit-path':almanac?'ephemeris ferrule lock':'ephemeris',
    'minute-marks':almanac?'division minute':'minute',
    'glass-inclusions':almanac?'cloud fibre guide hand link node ports tip':'dust'
  };
  const expected=new Map(Object.entries(families).flatMap(([id,keys])=>keys.split(' ').map(k=>[k,id])));
  const seen=new Set();
  for(const node of stars){
    const family=/^stars\.([a-zA-Z]+)[\d.-]*$/.exec(node.pieceId)?.[1];
    assert.equal(revised.owning(node.name).id,expected.get(family),node.pieceId);
    seen.add(family);
  }
  assert.deepEqual(seen,new Set(expected.keys()));
});
