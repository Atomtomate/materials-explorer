'use strict';
// node --test reflections/evidence.test.cjs — published data only, no renderer.
const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../composer/package.json'))('sharp');
const rigs=require('./rooms.json'),measurements=require('./measurements.json');
const rules=require('./junctions.json'),contact=require('./contact-readings.json'),proof=require('./shadow.json');
const read=file=>fs.readFileSync(path.join(__dirname,file));
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
const Y=(r,g,b)=>.2126*r+.7152*g+.0722*b;

function mirror(file,name){
  const prefix='window.'+name+'=',text=read(file).toString().trim();
  assert.ok(text.startsWith(prefix)&&text.endsWith(';'),file);
  return JSON.parse(text.slice(prefix.length,-1));
}
function card(meter){
  const target=measurements.rooms.control.card.Y;
  assert.ok(Math.abs(Y(...meter.rgb)-meter.Y)<1e-10);
  assert.ok(Math.abs(meter.gain*meter.rawY-target)<1e-10);
  assert.ok(Math.abs(meter.Y/target-1)<=.005,'Grey card drift exceeds 0.5%');
}
async function plate(file,record){
  const bytes=read(file);
  assert.equal(hash(bytes),record.sha256,file);
  const {format,width,height}=await sharp(bytes).metadata();
  assert.deepEqual([format,width,height],['webp',record.width,record.height],file);
}

test('room definitions, calibrated cards, panoramas and five views per room agree with the browser',async()=>{
  assert.deepEqual(mirror('measurements.js','testRooms'),measurements);
  assert.deepEqual(Object.keys(measurements.rooms).sort(),Object.keys(rigs).sort());
  for(const [id,{card:meter,views,sourceHash,...config}] of Object.entries(measurements.rooms)){
    assert.deepEqual(config,rigs[id]);
    card(meter);
    if(config.map)assert.equal(hash(read('rigs/'+config.map)),sourceHash,config.map);
    assert.deepEqual(Object.keys(views).sort(),['angle','balls','case','handle','lift']);
    for(const [view,record] of Object.entries(views))await plate('views/'+id+'-'+view+'.webp',record);
  }
});

test('joint profiles, lighting and contact plates match the source records and the PNG readings mirror',async()=>{
  assert.deepEqual(contact.junctions,rules);
  assert.deepEqual(contact.lights.alcove,measurements.rooms.alcove);
  for(const name of ['lamp','rake']){
    const base=rigs.alcove,meter=contact.lights[name];
    assert.deepEqual(meter.config,{...base,name,cards:name==='lamp'?base.cards.slice(1):base.cards,
      lights:[...base.lights,...rules.lighting[name]]});
    card(meter);
  }
  assert.equal(Object.keys(contact.plates).length,23);
  for(const [key,record] of Object.entries(contact.plates))await plate('seats/'+key+'.webp',record);
  const markers=Object.fromEntries(Object.keys(contact.lights).map(id=>{
    const {betweenPoses,upperMoulding}=proof[id].samples;
    return [id,[betweenPoses.meanY,upperMoulding.meanY]];
  }));
  assert.deepEqual(mirror('patches.js','drawerPatches'),markers);
});

// shadow.json stores pre-encoding PNG means. Remeasure the same pixel boxes in
// the delivered WebPs and check the effect, allowing for lossy compression.
const linear=Array.from({length:256},(_,i)=>i<=10?i/3294.6:((i/255+.055)/1.055)**2.4);
async function sample(key,samples){
  const {data,info}=await sharp(read('seats/'+key+'.webp')).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  return ['betweenPoses','upperMoulding','clearControl'].map(name=>{
    const {pixelBox:[x0,y0,x1,y1],count}=samples[name];
    assert.equal((x1-x0)*(y1-y0),count);
    let sum=0;
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){
      const i=3*(y*info.width+x);
      sum+=Y(linear[data[i]],linear[data[i+1]],linear[data[i+2]]);
    }
    return sum/count;
  });
}
// Apply the lamp and control tolerances from pack-contact.cjs to both sets.
function motion(id,label,[grip,trim,control]){
  assert.ok(id==='lamp'?grip>=2&&trim<1:grip<1,label+' shadow direction');
  assert.ok(Math.abs(control-1)<=.05,label+' control drift');
}
test('lifting the grip moves the lamp shadow onto the trim and leaves the control stable',async()=>{
  for(const [id,{samples}] of Object.entries(proof))for(const layer of ['','-open']){
    const key=id+'-pull'+(id==='alcove'?'':'-set')+layer;
    const source=[samples.betweenPoses,samples.upperMoulding,samples.clearControl];
    motion(id,key+' PNG readings',source.map(s=>s.upOverDown[layer?'cameraInvisible':'visible']));
    const down=await sample(key,samples),up=await sample(key+'-up',samples);
    motion(id,key+' WebP',up.map((v,i)=>v/down[i]));
  }
});
