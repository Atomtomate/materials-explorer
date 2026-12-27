'use strict';
const {test}=require('node:test');
const assert=require('node:assert/strict');
const path=require('node:path');
const {spawnSync}=require('node:child_process');
const M=require('../../scenes/model.js');

test('the two anchor designs and the controlled lamp pair reproduce their intended settings',()=>{
  assert.deepEqual(require('../../scenes/examples/first-light.json'),M.create());
  assert.deepEqual(require('../../scenes/examples/midnight.json'),M.create('00:00'));
  const off=M.parse(require('../../scenes/examples/lamp-off.json'));
  const on=M.parse(require('../../scenes/examples/lamp-on.json'));
  assert.deepEqual(M.patch(off,{'mood.lamp':'on'}),on);
  assert.deepEqual(M.patch(on,{'mood.lamp':'off'}),off);
  assert.deepEqual(off.locks,['mood.time']);
  assert.throws(()=>M.patch(off,{'mood.time':'12:00'}));
  assert.equal(M.resolve(off).frame,'0000-off');
  assert.equal(M.resolve(on).frame,'0000-on');
});

test('18 time choices produce 36 distinct lighting states in one fixed room',()=>{
  const keys=new Set(),states=new Set();
  assert.equal(M.entries.length,18);
  assert.deepEqual(M.entries.map(e=>e.time),M.entries.map(e=>e.time).sort());
  assert(Object.isFrozen(M.entries[0])&&Object.isFrozen(M.room.camera.eyeMm));
  assert.equal(M.model,'nocturne.room@1');
  assert.equal(M.room.id,'nocturne.star-glass@1');
  for(const entry of M.entries){
    const time=entry.time;
    const automatic=M.resolve(M.create(time));
    assert.equal(automatic.rig.reading.on,time<'06:15'||time>='19:15');
    assert.equal(automatic.rig.reading.source,'mood.time');
    assert.deepEqual(automatic.room,M.room);
    assert.deepEqual(M.read(M.format(automatic.spec)),automatic.spec);
    const {sun}=automatic.rig;
    assert.equal(sun.energy>0,sun.elevation>0);
    assert.equal(sun.kelvin>0,sun.energy>0);
    assert(Math.abs(Math.hypot(...sun.direction)-1)<1e-6);
    for(const setting of ['off','on']){
      const doc=M.create(time,setting),locked=M.lock(M.lock(doc,'mood.lamp',true),'mood.time',true);
      assert.deepEqual(M.read(M.format(locked)),locked);
      const now=M.resolve(doc);
      assert.equal(now.rig.reading.on,setting==='on');
      assert.equal(now.rig.reading.source,'mood.lamp');
      assert.equal(now.frame,time.replace(':','')+'-'+setting);
      assert.equal(automatic.frame===now.frame,automatic.rig.reading.on===now.rig.reading.on);
      const {reading,...lit}=now.rig;
      assert.deepEqual(lit,(({reading,...other})=>other)(automatic.rig));
      assert.equal(reading.power>0,reading.on);
      assert.equal(reading.emission>0,reading.on);
      keys.add(now.frame);
      states.add(JSON.stringify(now.rig));
    }
  }
  assert.equal(keys.size,36);
  assert.equal(states.size,36);
});

test('unsupported models, fields, clocks, files and lock records are rejected',()=>{
  const d=M.create();
  const invalid=[
    {model:'nocturne.scene@1'},{model:'nocturne.room@2'},{scene:'window'},
    {extra:false},{mood:{...d.mood,wall:1}},{mood:{time:'06:15'}},{mood:null},
    {locks:null},{locks:['mood.lamp','mood.lamp']},{locks:['time']},{locks:new Array(1)}
  ];
  for(const fields of invalid)assert.throws(()=>M.parse({...d,...fields}));
  for(const input of ['{}','{',' '.repeat(4097),'null',12,[],null])assert.throws(()=>M.parse(input));
  for(const time of ['6:15','24:00','12:15','../0000','06:15 ',615,null])
    assert.throws(()=>M.create(time),e=>e.field==='mood.time');
  for(const lamp of ['ON','dim',false,'auto ',null])
    assert.throws(()=>M.create('00:00',lamp),e=>e.field==='mood.lamp');
  assert.throws(()=>M.patch(d,JSON.parse('{"__proto__":{}}')));
  assert.throws(()=>M.patch(d,{camera:[1,2,3]}));
  assert.throws(()=>M.patch(d,Object.create({time:'06:15'})));
  assert.throws(()=>M.lock(d,'time',true));
  assert.throws(()=>M.lock(d,'mood.time',1));
  assert.deepEqual(d,M.create());
});

test('locks reject direct and inherited changes atomically and leave the input alone',()=>{
  const original=M.create('00:00');
  const held=M.lock(original,'mood.lamp',true);
  assert.equal(M.patch(held,{'mood.time':'05:45'}).mood.time,'05:45');
  const failsLamp=e=>e.field==='mood.lamp'&&/locked/.test(e.message);
  assert.throws(()=>M.patch(held,{'mood.time':'06:15'}),failsLamp);
  assert.throws(()=>M.patch(held,{'mood.time':'19:45','mood.lamp':'on'}),failsLamp);
  const explicit=M.lock(M.create('00:00','on'),'mood.lamp',true);
  assert.equal(M.resolve(M.patch(explicit,{'mood.time':'12:00'})).frame,'1200-on');
  assert.deepEqual(M.lock(held,'mood.lamp',false),original);
  const frozen=M.lock(original,'mood.time',true);
  assert.throws(()=>M.patch(frozen,{'mood.lamp':'off','mood.time':'05:45'}),e=>e.field==='mood.time');
  assert.deepEqual(M.patch(frozen,{}),frozen);
  assert.equal(M.resolve(M.patch(frozen,{'mood.lamp':'off'})).frame,'0000-off');
  assert.deepEqual(original,M.create('00:00'));
  assert.deepEqual(held,M.lock(original,'mood.lamp',true));
  assert.deepEqual(M.patch(original,{'mood.lamp':'off','mood.time':'12:00'}),
                   M.patch(original,{'mood.time':'12:00','mood.lamp':'off'}));
});

test('standalone scene commands can inspect, edit, protect and pipe the same design',()=>{
  function cli(args,doc,failed=false){
    const r=spawnSync(process.execPath,[path.resolve(__dirname,'../../scenes/cli.cjs'),...args],{
      input:doc?JSON.stringify(doc):undefined,encoding:'utf8',timeout:30000,windowsHide:true
    });
    assert.equal(r.status,failed?1:0,r.error?.message||r.stderr);
    return failed?r.stderr:JSON.parse(r.stdout);
  }
  assert.equal(cli(['list']).choices['mood.time'].length,18);
  const dawn=cli(['new']);
  assert.deepEqual(dawn,M.create());
  const night=cli(['edit','-','mood.time=00:00'],dawn);
  assert.deepEqual(night,M.create('00:00'));
  const detail=cli(['inspect','-'],night);
  assert.deepEqual(detail,M.resolve(night));
  const held=cli(['lock','-','mood.lamp','on'],night);
  assert.match(cli(['edit','-','mood.time=12:00'],held,true),/mood.lamp/);
  assert.match(cli(['edit','-','mood.time=12:00','mood.time=06:15'],night,true),/Invalid arguments/);
  assert.match(cli(['new','02:00'],null,true),/mood.time/);
});
