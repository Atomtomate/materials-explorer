'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const C=require('../design.js');
const dial=require('../../patterns/engine.js');
const base=C.create(),{axes,components,facets,recipes}=C.catalog;
const shared='materials.hardware.alloy',left='handles.left.alloy',right='handles.right.alloy';
function invalid(code,fn,path) {
  assert.throws(fn,error=>{
    assert.ok(error instanceof C.InputError);
    assert.equal(error.issue.code,code);
    assert.ok(error.issue.message);
    if(path!==undefined) assert.equal(error.issue.path,path);
    return true;
  });
}

test('published catalog, schema, component tree and 13 facets agree with the live contract',()=>{
  assert.deepEqual(require('../catalog.json'),C.catalog);
  assert.deepEqual(require('../schema.json'),C.schema);
  const fields=C.schema.properties.values;
  assert.equal(base.model,'nocturne.cabinet@1');
  assert.equal(C.schema.properties.model.const,base.model);
  assert.deepEqual(fields.required,C.keys);
  assert.equal(C.keys.length,27);
  const parent=new Map(components.map(c=>[c.id,c.parent]));
  assert.equal(parent.size,9);
  assert.deepEqual(components.filter(c=>c.parent===null).map(c=>c.id),['scene']);
  for(const id of parent.keys()) {
    const seen=new Set();
    for(let k=id;k!==null;k=parent.get(k)) {
      assert.ok(parent.has(k) && !seen.has(k));
      seen.add(k);
    }
  }
  assert.equal(new Set(facets.map(f=>f.id)).size,13);
  assert.deepEqual(facets.flatMap(f=>f.paths||[]).sort(),[...C.keys].sort());
  for(const k of C.keys) {
    const axis=axes[k], schema=fields.properties[k];
    assert.ok(parent.has(axis.component));
    assert.equal(facets.find(f=>f.paths?.includes(k)).id,axis.facet);
    assert.equal(schema.default,base.values[k]);
    assert.deepEqual(schema.type,axis.inherits?[axis.type,'null']:axis.type);
    if(axis.options) assert.deepEqual(schema.enum,C.samples(base,k));
    if(axis.step) {
      assert.deepEqual([schema.minimum,schema.maximum],[axis.min,axis.max]);
      if(Number.isInteger(axis.step)) assert.equal(schema.multipleOf,axis.step);
      else {
        const stops=Array.from({length:Math.round((axis.max-axis.min)/axis.step)+1},
          (_,i)=>Number((axis.min+i*axis.step).toFixed(3)));
        assert.deepEqual(schema.enum,axis.inherits?[null,...stops]:stops);
      }
    }
  }
});

test('defaults separate authored choices from inherited values and remain immutable',()=>{
  const {spec,values,sources,camera}=C.resolve(base);
  assert.deepEqual(spec,base);
  assert.deepEqual(camera,{center:[600,360,0],size:[1200,720],slope:[0,0]});
  assert.deepEqual(values,{
    'scene.lighting':'window','scene.yawDeg':0,'scene.view':'cabinet',
    'frame.wood':'table','backing.hide':'forest','backing.roughness':.58,
    'materials.hardware.alloy':'brass','materials.hardware.wear':.5,'materials.hardware.roughness':.225,
    'handles.left.alloy':'brass','handles.left.wear':.5,'handles.left.roughness':.225,'handles.left.angleDeg':0,
    'handles.right.alloy':'brass','handles.right.wear':.5,'handles.right.roughness':.225,'handles.right.angleDeg':0,
    'plaque.alloy':'brass','plaque.wear':.5,'plaque.roughness':.31,'plaque.label':'Music',
    'dial.alloy':'brass','dial.label':'Halden Row','ornaments.alloy':'brass','ornaments.enamel':'teal',
    'ornaments.jewel':'ruby','ornaments.relief':'raised'
  });
  assert.equal(Object.values(spec.values).filter(v=>v===null).length,6);
  for(const k of C.keys) {
    assert.equal(sources[k],axes[k].inherits||k);
    assert.equal(spec.values[k],axes[k].inherits?null:values[k]);
    assert.equal(values[k],spec.values[sources[k]]);
  }
  assert.throws(()=>{camera.center[0]=0;},TypeError);
  assert.throws(()=>{spec.values[left]='nickel';},TypeError);
  assert.throws(()=>axes[shared].options.pop(),TypeError);
});

test('all views resolve a fixed 5:3 camera and yaw in degrees',()=>{
  assert.deepEqual(C.samples(base,'scene.view'),Object.keys(C.catalog.views));
  for(const [name,view] of Object.entries(C.catalog.views)) {
    assert.equal(view.size[0]*3,view.size[1]*5);
    for(const angle of [-24,0,24]) {
      const {camera}=C.resolve(C.create({'scene.view':name,'scene.yawDeg':angle}));
      assert.deepEqual(camera,{...view,slope:[Math.tan(angle*Math.PI/180),0]});
    }
  }
});

test('overrides survive shared changes and null restores inheritance',()=>{
  const initial=C.create({[left]:'nickel','handles.right.wear':0});
  const changes={[shared]:'copper','materials.hardware.wear':.75,'materials.hardware.roughness':.235};
  const next=C.patch(initial,changes);
  const {values,sources}=C.resolve(next);
  assert.equal(values[left],'nickel');
  assert.equal(values[right],'copper');
  assert.equal(values['handles.left.wear'],.75);
  assert.equal(values['handles.right.wear'],0);
  assert.equal(values['handles.left.roughness'],.235);
  assert.equal(values['handles.right.roughness'],.235);
  assert.equal(sources[left],left);
  assert.equal(sources[right],shared);
  assert.deepEqual(C.patch(next,{[left]:null,'handles.right.wear':null}),C.create(changes));
  const pinned=C.locks(C.patch(base,{[left]:'brass'}),[right,left]);
  assert.deepEqual(C.diff(base,pinned),{
    values:[{path:left,before:null,after:'brass'}],
    locks:[{path:left,locked:true},{path:right,locked:true}],effective:[]
  });
  const delta=C.diff(base,C.patch(base,{[shared]:'copper'}));
  assert.deepEqual(delta.values.map(d=>d.path),[shared]);
  assert.deepEqual(delta.effective.map(d=>d.path),[shared,left,right]);
});

test('locks reject direct writes and indirect changes atomically, respecting local overrides',()=>{
  for(const key of C.keys) {
    const locked=C.locks(base,[key]);
    invalid('LOCKED',()=>C.patch(locked,{[key]:base.values[key]}),'/values/'+key);
    invalid('LOCKED',()=>C.sweep(locked,[key]),'/values/'+key);
    assert.deepEqual(C.locks(locked,[]),base);

    const source=axes[key].inherits;
    if(!source) continue;
    const value=C.samples(base,source).find(v=>v!==base.values[source]);
    const changes={'scene.lighting':'lamp',[source]:value};
    invalid('LOCKED',()=>C.patch(locked,changes),'/values/'+key);
    invalid('LOCKED',()=>C.sweep(locked,[source]),'/values/'+key);
    assert.deepEqual(locked.values,base.values);
    const overridden=C.create({[key]:base.values[source]},[key]);
    assert.equal(C.resolve(C.patch(overridden,changes)).values[key],base.values[source]);
  }
  assert.equal(C.patch(C.locks(base,[shared]),{[left]:'nickel'}).values[left],'nickel');
});

test('recipes are deterministic, scoped patches and cannot bypass locks',()=>{
  assert.equal(new Set(recipes.map(r=>r.id)).size,recipes.length);
  for(const item of recipes) {
    assert.deepEqual(C.recipe(item.name,item.changes),item);
    const applied=C.patch(base,item.changes);
    assert.deepEqual(applied,C.create(item.changes));
    assert.deepEqual(C.patch(applied,item.changes),applied);
  }
  const changes={[left]:null,'scene.lighting':'lamp',[shared]:'copper'};
  const r=C.recipe('  Copper & light  ',changes);
  assert.equal(r.name,'Copper & light');
  assert.equal(r.id,'copper-light');
  assert.deepEqual(Object.keys(r.changes),['scene.lighting',shared,left]);
  changes[left]='nickel';
  assert.equal(r.changes[left],null);
  const old=C.create({[left]:'nickel','plaque.label':'Entry'},[right]);
  invalid('LOCKED',()=>C.patch(old,r.changes),'/values/'+right);
  assert.equal(C.patch(C.locks(old,[]),r.changes).values['plaque.label'],'Entry');
  for(const name of [null,'','  ','---','a'.repeat(65)]) invalid('INVALID_NAME',()=>C.recipe(name,changes));
  invalid('EMPTY_RECIPE',()=>C.recipe('Zero',{}));
  invalid('UNKNOWN_FIELD',()=>C.recipe('Invalid',{path:true}));
  invalid('INVALID_VALUE',()=>C.recipe('Invalid',{[left]:'iron'}),'/changes/'+left);
});

test('sweeps use catalog axis order, explicit value order and bounded products',()=>{
  const rig='scene.lighting';
  assert.deepEqual(C.samples(base,'handles.left.angleDeg'),[0,35,80]);
  assert.deepEqual(C.samples(base,'materials.hardware.roughness'),[.05,.225,.95]);
  assert.deepEqual(C.samples(C.create({'handles.left.roughness':.31}),'handles.left.roughness'),[null,.05,.225,.31,.95]);
  assert.deepEqual(C.samples(base,left),[null,'brass','copper','nickel']);
  const list=C.sweep(base,[rig,shared]);
  assert.equal(list.length,12);
  assert.deepEqual(list,C.sweep(base,[shared,rig]));
  const variants=C.sweep(base,{[shared]:['nickel','brass'],[rig]:['flat','lamp']});
  assert.deepEqual(variants.map(s=>[s.values[rig],s.values[shared]]),[
    ['flat','nickel'],['flat','brass'],['lamp','nickel'],['lamp','brass']
  ]);
  assert.equal(C.sweep(base,[rig,left,right]).length,C.catalog.sweepLimit);
  invalid('SWEEP_LIMIT',()=>C.sweep(base,[rig,left,right,shared]));
  invalid('EMPTY_SWEEP',()=>C.sweep(base,[]));
  invalid('EMPTY_SWEEP',()=>C.sweep(base,{}));
  invalid('EMPTY_SWEEP',()=>C.sweep(base,{[left]:[]}));
  invalid('EXPECTED_LIST',()=>C.sweep(base,{[left]:'brass'}));
  invalid('DUPLICATE_FIELD',()=>C.sweep(base,[left,left]));
  invalid('DUPLICATE_VALUE',()=>C.sweep(base,{[left]:[null,null]}));
  invalid('UNKNOWN_FIELD',()=>C.sweep(base,['hinge']));
  invalid('INVALID_VALUE',()=>C.sweep(base,{[left]:['nickel','iron']}),'/vary/'+left+'/1');
});

test('all numeric stops obey their exact step and every single-axis sweep is reproducible',()=>{
  for(const k of C.keys) {
    const a=axes[k];
    const variants=C.sweep(base,[k]);
    assert.deepEqual(variants.map(s=>s.values[k]),C.samples(base,k));
    for(const s of variants) {
      assert.deepEqual(s,C.patch(base,{[k]:s.values[k]}));
      assert.ok(C.diff(base,s).values.every(d=>d.path===k));
      assert.deepEqual(C.fromHash(C.link(s).slice(10)),s);
      assert.ok(C.samples(s,k).includes(s.values[k]));
    }
    if(!a.step) continue;
    for(let n=Math.round(a.min*1000);n<=a.max*1000;n+=Math.round(a.step*1000)) {
      assert.equal(C.create({[k]:n/1000}).values[k],n/1000);
    }
    for(const v of [a.min-.001,a.max+.001,a.min+a.step/2,NaN,Infinity,'0',true,{},[]]) {
      invalid('INVALID_VALUE',()=>C.create({[k]:v}),'/values/'+k);
    }
  }
  assert.equal(C.create({'scene.yawDeg':-0}).values['scene.yawDeg'],0);
});

test('canonical JSON and links round trip Unicode lettering, order and locks',()=>{
  const key='dial.label',pattern=new RegExp(C.schema.properties.values.properties[key].pattern,'u');
  const label='🎵'.repeat(18), spec=C.create({[key]:label,'plaque.label':'A&B / #? “é”'},[right,left]);
  assert.ok(pattern.test(label));
  assert.deepEqual(C.fromHash(C.link(spec).slice(10)),spec);
  const reversed=Object.fromEntries(Object.entries(spec.values).reverse());
  assert.equal(C.link({...spec,values:reversed,locks:[left,right]}),C.link(spec));
  assert.deepEqual(C.canonical(C.parse('\uFEFF'+JSON.stringify(spec))),spec);
  assert.equal(C.create({[key]:''}).values[key],'');
  for(const value of [label+'x','bad\n','\u0000','abc\u2028','\ud800',null,42]) {
    invalid('INVALID_VALUE',()=>C.create({[key]:value}));
  }
});

test('strict errors reject unknown, malformed, missing and duplicate inputs',()=>{
  invalid('EXPECTED_OBJECT',()=>C.create(null));
  invalid('UNKNOWN_FIELD',()=>C.create({style:'mystical'}),'/values/style');
  invalid('UNKNOWN_FIELD',()=>C.patch(base,C.parse('{"__proto__":{}}')));
  invalid('UNKNOWN_FIELD',()=>C.canonical({...base,other:0}),'/other');
  invalid('MISSING_FIELD',()=>C.canonical({...base,values:{}}),'/values/scene.lighting');
  invalid('MISSING_FIELD',()=>C.canonical({model:base.model,values:base.values}),'/locks');
  invalid('EXPECTED_LIST',()=>C.locks(base,left),'/locks');
  invalid('UNKNOWN_FIELD',()=>C.locks(base,['missing']),'/locks/0');
  invalid('DUPLICATE_FIELD',()=>C.locks(base,[left,left]),'/locks/1');
  invalid('INVALID_VALUE',()=>C.create({[shared]:null}));
  invalid('INVALID_VALUE',()=>C.patch(base,{[shared]:'gold'}));
  invalid('INVALID_JSON',()=>C.parse('{"bad":1,}'));
  invalid('DUPLICATE_FIELD',()=>C.parse('{"values":{"a":1,"\\u0061":2}}'));
  invalid('INVALID_LINK',()=>C.fromHash('#spec=xxx%y'));
  invalid('INVALID_LINK',()=>C.fromHash('#other=abc'));
});

test('classic scripts and Node agree and existing dial links retain their original contract',()=>{
  const context=vm.createContext({});
  for(const script of ['../../patterns/engine.js','../design.js']) {
    vm.runInContext(fs.readFileSync(require.resolve(script),'utf8'),context);
  }
  const resolved=vm.runInContext("JSON.stringify(Cabinet.resolve(Cabinet.create({'scene.yawDeg':17})))",context);
  assert.deepEqual(JSON.parse(resolved),C.resolve(C.create({'scene.yawDeg':17})));
  const old=require('../../patterns/examples/dial.json');
  assert.deepEqual(old,dial.create());
  const hash=dial.link(old).slice(10);
  assert.deepEqual(dial.fromHash(hash),old);
  context.hash=hash;
  const browserDial=vm.runInContext('JSON.stringify(Nocturne.fromHash(hash))',context);
  assert.deepEqual(JSON.parse(browserDial),old);
  invalid('WRONG_MODEL',()=>C.fromHash(hash),'/model');
  invalid('WRONG_MODEL',()=>dial.canonical(base),'/model');
});
