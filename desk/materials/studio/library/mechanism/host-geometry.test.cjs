'use strict';
// node --test library/mechanism/host-geometry.test.cjs
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {test}=require('node:test');
const vm=require('node:vm');
const crypto=require('node:crypto');
const {hosts}=require('../scenes/hosts.json');
const pack=id=>require('./host-mesh-'+id+'.js');
const near=(a,b,tolerance=.005)=>assert(Math.abs(a-b)<tolerance,a+' expected '+b);

// Measured separately on the original evaluated hosts, before preview reduction.
// Surface areas are in square millimetres. They detect missing fittings, dropped
// faces, material-index errors and drawing-unit scale applied more than once.
const reference={
  control:{z:0,body:null,areas:{}},
  cuff:{
    z:-29,body:[[-90,-26.8,-29],[116,26.8,.94]],
    areas:{hardware:1834.542,leather:12168.402,leatherEdge:16670.172,
      thread:816.756,steel:411.737,shadow:199.819}
  },
  cabinet:{
    z:-13,body:[[-110,-73.5,-11],[110,49.5,8.32]],
    areas:{hardware:13973.871,leather:28424.785,leatherEdge:323.621,thread:40.255,
      steel:161.281,shadow:70852.117,wood:40072.645,'decor.bronze':9038.372,
      'decor.gold':5404.97,'decor.ruby':211.732,'decor.copper':306.598,
      'decor.enamel':575.281,'decor.celadon':416.683,'decor.peacock':598.268,'decor.ivory':60.423}
  }
};

function digest(pieces){
  const hash=crypto.createHash('sha256');
  for(const p of pieces)hash.update(p.slot).update(p.positions).update(p.normals).update(p.indices);
  return hash.digest('hex');
}

test('independent lazy scripts decode identical geometry in browsers and CommonJS',()=>{
  const context=vm.createContext({atob});
  const script=name=>fs.readFileSync(require.resolve('./'+name+'.js'),'utf8');
  vm.runInContext(script('mesh'),context);
  assert.equal(context.InstrumentHosts,undefined);
  const loaded=[];
  for(const id of ['control','cabinet','cuff']){
    const source=script('host-mesh-'+id);
    assert.ok(Buffer.byteLength(source)<{control:3000,cuff:500000,cabinet:4000000}[id]);
    vm.runInContext(source,context);
    loaded.push(id);
    assert.deepEqual(Object.keys(context.InstrumentHosts),loaded);
    const actual=context.InstrumentHosts[id];
    assert.equal(actual.id,id);
    assert.equal(digest(actual.pieces),digest(pack(id).pieces));
    assert.equal(pack(id),pack(id));
    assert.equal(context.InstrumentMesh.id,'nocturne.gauge@1');
  }
});

function measure(piece,bounds){
  const {positions:p,normals:n,indices:idx}=piece;
  assert.ok(p instanceof Float32Array&&n instanceof Float32Array&&idx instanceof Uint16Array);
  assert.equal(p.length,n.length);
  assert.ok(p.length>0&&p.length%3===0&&p.length/3<=65535);
  assert.ok(idx.length>0&&idx.length%3===0&&idx.every(v=>v<p.length/3));
  assert.equal(new Set(idx).size,p.length/3);
  assert.ok(p.every(Number.isFinite));
  for(let i=0;i<p.length;i+=3){
    assert.ok(Math.abs(Math.hypot(n[i],n[i+1],n[i+2])-1)<1e-6);
    for(let k=0;k<3;k++){
      bounds.min[k]=Math.min(bounds.min[k],p[i+k]);
      bounds.max[k]=Math.max(bounds.max[k],p[i+k]);
    }
  }
  let area=0,reversed=0;
  for(let i=0;i<idx.length;i+=3){
    const a=3*idx[i],b=3*idx[i+1],c=3*idx[i+2];
    const ux=p[b]-p[a],uy=p[b+1]-p[a+1],uz=p[b+2]-p[a+2];
    const vx=p[c]-p[a],vy=p[c+1]-p[a+1],vz=p[c+2]-p[a+2];
    const x=uy*vz-uz*vy,y=uz*vx-ux*vz,z=ux*vy-uy*vx;
    const face=Math.hypot(x,y,z)/2;
    assert.ok(face>0,'Collapsed '+piece.slot+' triangle');
    const dot=x*(n[a]+n[b]+n[c])+y*(n[a+1]+n[b+1]+n[c+1])+z*(n[a+2]+n[b+2]+n[c+2]);
    if(dot<0)reversed+=face;
    area+=face;
  }
  // Weighted smooth normals at very narrow bevels can disagree with the
  // geometric face. A reflected object with uncorrected winding fails here.
  assert.ok(reversed/area<.005,piece.slot+' orientation');
  return area;
}

for(const host of hosts)test(host.id+' preserves world bounds and material surfaces',()=>{
  const result=pack(host.id),source=reference[host.id];
  assert.equal(result.component,host.component);
  assert.equal(result.units,'mm');
  assert.deepEqual(result.slots,host.slots.map(slot=>slot.id));
  const decorative=Object.keys(result.decorations);
  assert.deepEqual(decorative.sort(),Object.keys(source.areas).filter(key=>key.startsWith('decor.')).sort());
  for(const [key,d] of Object.entries(result.decorations)){
    assert.equal(d.id,key);
    assert.equal(d.version,1);
    assert.ok(d.name&&['enamel','metal','gemstone'].includes(d.type));
    assert.equal(d.linearRGB.length,3);
    assert.ok([...d.linearRGB,d.wear,d.roughness,d.metallic].every(x=>x>=0&&x<=1));
  }
  assert.deepEqual(new Set(result.pieces.map(p=>p.slot)),new Set([...result.slots,...decorative]));
  const floor=result.pieces.filter(p=>p.slot==='ground');
  assert.equal(floor.length,1);
  assert.equal(floor[0].indices.length,6);
  assert.equal(floor[0].positions.length,12);
  for(let i=0;i<12;i+=3){
    assert.equal(Math.abs(floor[0].positions[i]),520);
    assert.equal(Math.abs(floor[0].positions[i+1]),520);
    assert.equal(floor[0].positions[i+2],source.z);
    assert.equal(floor[0].normals[i+2],1);
  }
  const empty=()=>({min:[Infinity,Infinity,Infinity],max:[-Infinity,-Infinity,-Infinity]});
  const ranges=empty(),ground=empty(),areas={};
  for(const piece of result.pieces){
    const a=measure(piece,piece.slot==='ground'?ground:ranges);
    areas[piece.slot]=(areas[piece.slot]??0)+a;
  }
  assert.deepEqual(result.bodyBoundsMm,source.body?ranges:null);
  assert.equal(areas.ground,1040*1040);
  for(const [slot,area] of Object.entries(source.areas))
    near(areas[slot],area,area*(slot==='thread' ? .025 : .005));
  for(let k=0;k<3;k++){
    assert.equal(result.boundsMm.min[k],Math.min(ground.min[k],ranges.min[k]));
    assert.equal(result.boundsMm.max[k],Math.max(ground.max[k],ranges.max[k]));
    if(source.body){
      near(ranges.min[k],source.body[0][k]);
      near(ranges.max[k],source.body[1][k]);
    }
  }
});

// Cast from +Z, recording the first real surface rather than its projected bounds.
function frontAt(host,x,y){
  let top=-Infinity,slot;
  for(const {positions:p,indices:idx,slot:key} of host.pieces){
    for(let i=0;i<idx.length;i+=3){
      const a=3*idx[i],b=3*idx[i+1],c=3*idx[i+2];
      const ux=p[b]-p[a],uy=p[b+1]-p[a+1],vx=p[c]-p[a],vy=p[c+1]-p[a+1];
      const det=ux*vy-uy*vx;
      if(Math.abs(det)<1e-10)continue;
      const dx=x-p[a],dy=y-p[a+1],u=(dx*vy-dy*vx)/det,v=(ux*dy-uy*dx)/det;
      if(u<0||v<0||u+v>1)continue;
      const z=(1-u-v)*p[a+2]+u*p[b+2]+v*p[c+2];
      if(z>top){top=z;slot=key;}
    }
  }
  return {top,slot};
}

test('the socket stays flush and the cuff has twelve through-holes, buckles and seated screws',()=>{
  for(const host of hosts){
    const hit=frontAt(pack(host.id),.15,.37);
    near(hit.top,0);
    assert.equal(hit.slot,host.id==='control'?'ground':'leather');
  }
  const cuff=pack('cuff');
  for(const y of [-10.4,10.4]){
    for(let x=57;x<=107;x+=10){
      assert.equal(frontAt(cuff,x,y).slot,'ground');
      assert.equal(frontAt(cuff,x,y+2.6).slot,'leather');
    }
    assert.equal(frontAt(cuff,-66,y).slot,'steel');
    assert.equal(frontAt(cuff,-65,y+7.65).slot,'hardware');
    assert.equal(frontAt(cuff,44.6,y).slot,'shadow');
  }
});

test('both cabinet enamel colours remain paired across the original axis',()=>{
  const cabinet=pack('cabinet');
  for(const slot of ['decor.celadon','decor.peacock']){
    const vertices=new Set();
    for(const piece of cabinet.pieces.filter(p=>p.slot===slot)){
      const p=piece.positions;
      for(let i=0;i<p.length;i+=3){
        const key=[Math.abs(p[i]),p[i+1],p[i+2]].join(',');
        if(p[i]<0)vertices.add(key);
      }
    }
    assert.ok(vertices.size>1000);
    for(const piece of cabinet.pieces.filter(p=>p.slot===slot)){
      const p=piece.positions;
      for(let i=0;i<p.length;i+=3)
        if(p[i]>0)vertices.delete([p[i],p[i+1],p[i+2]].join(','));
    }
    assert.equal(vertices.size,0);
  }
  assert.equal(frontAt(cabinet,0,43).slot,'wood');
  assert.equal(frontAt(cabinet,0,45).slot,'shadow');
  assert.equal(frontAt(cabinet,18,-54).slot,'hardware');
});
