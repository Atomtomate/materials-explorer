'use strict';
// node --test library/mechanism/host-view.test.cjs
const assert=require('node:assert/strict');
const {test}=require('node:test');
const fs=require('node:fs');
const vm=require('node:vm');
const I=require('../scenes/engine.js');
const P=require('./preview.js');
const H=require('./host-view.js');
const hosts=I.catalog.hosts.map(h=>h.id);
const part=(s,id)=>s.parts.find(p=>p.id===id);
const near=(a,b)=>assert(Math.abs(a-b)<.0001,'Expected '+b+', got '+a);

// Blender worker.frame rotates the roll about local Z, then applies the
// object's XYZ Euler transform. These rotations are independent of P.camera.
function workerRotation([x,y,z],{yawDeg,tiltDeg,rollDeg}){
  const turn=(u,v,degrees)=>{
    const a=degrees*Math.PI/180;
    return [u*Math.cos(a)-v*Math.sin(a),u*Math.sin(a)+v*Math.cos(a)];
  };
  [x,y]=turn(x,y,rollDeg);
  [y,z]=turn(y,z,-tiltDeg);
  [z,x]=turn(z,x,yawDeg);
  return [x,y,z];
}
test('every host uses the worker camera and full-size lighting across frames',()=>{
  for(const id of hosts)for(const view of ['full','gauge','movement'])for(const level of [1,5]){
    const spec=I.create({'scene.host':id,'scene.view':view,'gauge.construction':level,
                         'scene.yawDeg':23,'scene.tiltDeg':-29});
    const {camera}=I.resolve(spec);
    const full=I.catalog.hosts.find(h=>h.id===id).full;
    const s=H.state(spec);
    assert.deepEqual(s.stage.centerMm,full.centerMm);
    assert.equal(s.stage.spanMm,full.spanMm);
    assert.equal(s.spanMm,camera.spanMm);
    assert.equal(s.aspect,2);
    assert.deepEqual(s.centerMm,camera.centerMm);
    const eye=workerRotation([0,0,580],camera);
    const right=workerRotation([1,0,0],camera);
    const up=workerRotation([0,1,0],camera);
    for(let k=0;k<3;k++){
      near(s.cameraPosition[k],camera.centerMm[k]+eye[k]);
      near(s.view[k*4],right[k]);
      near(s.view[k*4+1],up[k]);
      near(s.view[k*4+2],eye[k]/580);
    }
    near(s.projection[0],2/camera.spanMm);
    near(s.projection[5],4/camera.spanMm);
    near(s.projection[10],-2/1999);
    near(s.projection[14],-2001/1999);
  }
});
test('authored slots, inherited finishes and local overrides are kept separate',()=>{
  for(const id of hosts){
    const base=I.create({'scene.host':id,'materials.alloy':'nickel',
      'materials.roughness':.335,'materials.wear':.71,'materials.leather':'forest',
      'materials.leatherRoughness':.69});
    const inherited=H.state(base);
    assert.equal(inherited.materials.housing.id,'nickel');
    assert.equal(inherited.materials.housing.roughness,.335);
    const override=I.patch(base,{'gauge.alloy':'copper','gauge.roughness':.16,'gauge.wear':.08});
    const s=H.state(override),m=s.materials;
    assert.equal(m.housing.id,'copper');
    assert.equal(m.housing.roughness,.16);
    assert.equal(m.housing.wear,.08);
    assert.equal(m.movement.wear,.08);
    assert.equal(m.steel.wear,.24);
    for(const row of I.resolve(override).instances){
      for(const [slot,ref] of Object.entries(row.bindings)){
        assert.equal(m[slot].id,ref.id);
        assert.equal(m[slot].version,ref.version);
      }
    }
    if(id!=='control'){
      assert.equal(m.hardware.id,'nickel');
      assert.equal(m.hardware.roughness,.335);
      assert.equal(m.hardware.wear,.71);
      assert.equal(m.leather.id,'forest');
      assert.equal(m.leather.roughness,.69);
      assert.equal(m.leather.wear,.71);
      assert.deepEqual(m.leatherEdge.napRGB,m.leather.napRGB);
    }
    const pack=require('./host-mesh-'+id+'.js');
    for(const [slot,record] of Object.entries(pack.decorations))assert.deepEqual(m[slot],record);
    for(const p of s.parts)for(const piece of p.pieces){
      const f=m[piece.slot];
      assert(f,piece.slot);
      assert.equal(f.linearRGB.length,3);
      assert([...f.linearRGB,f.roughness,f.metallic,f.wear].every(Number.isFinite));
    }
    const host=part(s,'host');
    assert.equal(host.pieces.at(-1).slot,'ground');
    assert.deepEqual([...host.model],[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]);
  }
});
test('gestures keep GPU cache keys stable and pose only the mechanical joints',()=>{
  for(const id of hosts){
    const base=I.create({'scene.host':id,'gauge.label':'3A'});
    const a=H.state(base),b=H.state(I.patch(base,{
      'light.azimuthDeg':-47,'gauge.reading':9,'scene.tiltDeg':12,'materials.wear':.91}));
    for(const first of a.parts){
      const other=part(b,first.id);
      if(first.jointId)assert.notDeepEqual(first.model,other.model);
      else assert.deepEqual(first.model,other.model);
      first.pieces.forEach((piece,j)=>assert.equal(other.pieces[j],piece));
    }
    assert.equal(a.stage.tooling,b.stage.tooling);
    if(id==='cabinet'){
      const {pixels,width,height}=a.stage.tooling;
      assert.equal(pixels.length,width*height);
      assert(pixels.some(v=>v>128));
    }else assert.equal(a.stage.tooling,undefined);
    assert.deepEqual(P.state(base).parts.map(p=>p.id),a.parts.slice(0,-1).map(p=>p.id));
  }
});
test('browser global resolves a host loaded later and rejects a different pack',()=>{
  const context={Instrument:I,GaugePreview:P};
  vm.runInNewContext(fs.readFileSync(require.resolve('./host-view.js'),'utf8'),context);
  const scene=I.create({'scene.host':'cuff'});
  assert.throws(()=>context.HostView.state(scene),/matching cuff geometry/);
  context.InstrumentHosts={cuff:require('./host-mesh-control.js')};
  assert.throws(()=>context.HostView.state(scene),/matching cuff geometry/);
  context.InstrumentHosts.cuff=require('./host-mesh-cuff.js');
  assert.equal(context.HostView.state(scene).stage.id,'cuff');
});
