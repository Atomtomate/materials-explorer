'use strict';
// node --test library/station/mesh.test.cjs
const assert=require('node:assert/strict');
const {test}=require('node:test');
const fs=require('node:fs');
const vm=require('node:vm');
const panel=require('./panel-mesh.js'), lamp=require('./lamp-mesh.js');
const host=require('./host.json'), spec=require('./lamp.json');

function measure({positions:p,normals:n,indices:t}){
  assert(p instanceof Float32Array && n instanceof Float32Array && t instanceof Uint16Array);
  assert.equal(p.length,n.length);
  assert(p.every(Number.isFinite) && p.length%3===0 && p.length/3<=65535);
  assert(t.length%3===0 && t.length>0 && t.every(i=>i<p.length/3));
  assert.equal(new Set(t).size,p.length/3);
  const min=[Infinity,Infinity,Infinity], max=[-Infinity,-Infinity,-Infinity];
  for(let i=0;i<p.length;i+=3){
    assert(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<1e-6);
    for(let k=0;k<3;k++){
      min[k]=Math.min(p[i+k],min[k]);
      max[k]=Math.max(p[i+k],max[k]);
    }
  }
  let volume=0;
  for(let i=0;i<t.length;i+=3){
    const a=3*t[i],b=3*t[i+1],c=3*t[i+2];
    const ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2];
    const vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2];
    const x=uy*vz-uz*vy, y=uz*vx-ux*vz, z=ux*vy-uy*vx;
    assert(x*x+y*y+z*z>0,'Collapsed triangle');
    const dot=j=>n[j]*x+n[j+1]*y+n[j+2]*z;
    assert(dot(a)+dot(b)+dot(c)>=0,'Reversed winding');
    volume+=(x*p[a]+y*p[a+1]+z*p[a+2])/6;
  }
  return {min,max,volume};
}

test('Classic scripts use the shared mesh decoder and match CommonJS positions, normals and indices',()=>{
  const context=vm.createContext({atob});
  const run=path=>vm.runInContext(fs.readFileSync(require.resolve(path),'utf8'),context);
  run('../mechanism/mesh.js');
  assert.equal(context.InstrumentMesh.id,'nocturne.gauge@1');
  for(const [name,pack] of [['lamp',lamp],['panel',panel]]){
    run('./'+name+'-mesh.js');
    const actual=context.InstrumentHosts[pack.id];
    assert.equal(pack.component,actual.component);
    assert.equal(pack.pieces.length,actual.pieces.length);
    pack.pieces.forEach((piece,i)=>{
      assert.equal(piece.slot,actual.pieces[i].slot);
      for(const field of ['positions','normals','indices'])
        assert(Buffer.from(piece[field].buffer).equals(Buffer.from(actual.pieces[i][field].buffer)));
    });
  }
  assert.deepEqual(Object.keys(context.InstrumentHosts),['lamp','station']);
});

test('Local seats, aperture, glass volume, burner clearance and all fourteen typed slots survive quantization',()=>{
  assert.equal(panel.component,host.component);
  assert.equal(lamp.component,spec.id);
  const metrics={};
  for(const [pack,source] of [[panel,host],[lamp,spec]]){
    assert.equal(pack.units,'mm');
    assert.deepEqual(pack.slots,source.slots.map(slot=>slot.id));
    assert.deepEqual(new Set(pack.pieces.map(p=>p.slot)),new Set(pack.slots));
    metrics[pack.id]=Object.fromEntries(pack.pieces.map(p=>[p.slot,measure(p)]));
  }
  const {station, lamp:signal}=metrics;
  assert.equal(station.leather.max[2],0);
  assert.equal(signal.shadow.min[2],0);
  assert.deepEqual(station.ground.min,[-520,-520,-10]);
  assert.deepEqual(station.ground.max,[520,520,-10]);
  assert.deepEqual(station.wood.max.slice(0,2),[73.5,35]);
  assert.equal(signal.lampLens.min[2],spec.attachments.find(f=>f.id==='optic.seat').originMm[2]);
  assert(Math.abs(signal.lampLens.max[0]-12.35)<.002);
  assert(Math.abs(signal.lampLens.max[2]-15.8)<.002);
  assert(signal.lampCore.max[2]<signal.lampLens.min[2]);
  // Measured on the closed Cycles solid before optical vertex quantization, in mm³.
  assert(Math.abs(signal.lampLens.volume-1215.0152)<.03);
  for(const m of Object.values(signal))for(let k=0;k<3;k++){
    assert(m.min[k]>=spec.boundsMm.min[k] && m.max[k]<=spec.boundsMm.max[k]);
  }
});
