'use strict';
const assert=require('node:assert/strict');
const {test}=require('node:test');
const I=require('../scenes/engine.js');
const P=require('../mechanism/preview.js');
const GLB=require('../mechanism/glb.js');
const vec=(v,w)=>v.map((n,i)=>n+w[i]);
const close=(a,b)=>assert.ok(Math.abs(a-b)<1e-4,a+' expected '+b);
const get=(scene,id)=>scene.parts.find(p=>p.id===id);
const spec=I.create();

test('dragging the projected hand maps to every authored position in each camera',()=>{
  for(const [yawDeg,tiltDeg,rollDeg,aspect,explode] of [[0,0,0,1.1,0],[-17,-19,0,1.85,0],[-45,-31,0,1.8,1],[124,23,17,1.56,.35]]){
    const s=P.state(spec,{yawDeg,tiltDeg,rollDeg,aspect,explode});
    const origin=get(s,'hand').originMm;
    for(let n=0;n<=100;n++){
      const angle=(2.7*n-135)*Math.PI/180;
      const tip=vec(origin,[12*Math.sin(angle),12*Math.cos(angle),0]);
      const [x,y]=P.project(tip,s);
      assert.equal(P.readingAt(x,y,s),n);
    }
    assert.equal(P.readingAt(...P.project(origin,s),s),null);
  }
  assert.equal(P.readingAt(.44,.55,P.state(spec,{yawDeg:90})),null);
  assert.throws(()=>P.state(spec,{aspect:0}),RangeError);
  assert.throws(()=>P.state(spec,{explode:1.1}),RangeError);
});

test('drawing an exploded stack keeps the gear carriage and decorated surfaces together',()=>{
  const base=P.state(spec);
  assert.equal(P.drawState(base),base);
  const bytes=GLB.encode(spec);
  for(const explode of [.1,.5,1]){
    const s=P.state(spec,{explode,selected:'engraving',yawDeg:-45,tiltDeg:-31});
    const frame=P.drawState(s),shifts={};
    for(const p of s.parts)shifts[p.id]=p.originMm[2]-get(base,p.id).originMm[2];
    close(shifts['movement.driver'],shifts['movement.pinion']);
    close(shifts['movement.bridge'],shifts['movement.driver']);
    close(shifts['plates.engraving'],shifts.plates);
    close(shifts['bezel.hardware'],shifts.bezel);
    assert.ok(shifts.case<shifts.dial&&shifts.dial<shifts.hand&&shifts.hand<shifts.bezel&&shifts.bezel<shifts.crystal);
    const inlays=frame.parts.filter(p=>p.id==='engraving');
    assert.equal(inlays.length,2);
    const pieces=inlays.flatMap(p=>p.pieces);
    assert.equal(pieces.length,get(base,'engraving').pieces.length);
    for(const p of inlays)for(const piece of p.pieces){
      const onRim=piece.positions[2]>10;
      close(p.model[14],onRim?shifts.bezel:shifts.dial);
    }
    assert.equal(s.parts.length,base.parts.length);
    assert.equal(frame.selected,'engraving');
  }
  assert.deepEqual(GLB.encode(spec),bytes);
});

test('the inspection scene uses inherited materials and preserves authored locks and camera',()=>{
  const s=I.create({'scene.host':'cabinet','materials.alloy':'copper','gauge.roughness':.4,'gauge.wear':.75},['gauge.reading','gauge.roughness']);
  const storage=I.link(s);
  for(const level of [1,2,3,4,5]){
    const view=P.state(I.patch(s,{'gauge.construction':level}),{yawDeg:30,tiltDeg:13,explode:.4});
    assert.equal(view.materials.housing.id,'copper');
    close(view.materials.housing.roughness,.4);
    close(view.materials.housing.wear,.75);
    assert.equal(get(view,'hand').rotationDeg,-40.5);
    assert.equal(!!get(view,'movement.pinion'),level===5);
  }
  assert.equal(I.link(s),storage);
});
