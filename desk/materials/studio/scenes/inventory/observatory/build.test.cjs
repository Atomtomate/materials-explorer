'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const build=require('./build.cjs');
const surface=require('./surface.cjs');
const index=require('../../observatory/index.json');
const room=require('./room.js');
const manifest=require('./manifest.json');
const code=fs.readFileSync(path.join(__dirname,'room.js'),'utf8');

// Reconstruct the public samples without Blender. The native publish check
// compares these spans to an independent grid supplied by the packed room.
function fixture(){
  const {width,height,items}=room;
  const grid=Buffer.alloc(width*height*2);
  items.forEach((item,id)=>room.segments(item.name,(x,y,n)=>{
    for(let i=0;i<n;i++)grid.writeUInt16LE(id+1,2*(y*width+x+i));
  }));
  return {identity:room.identity,rig:structuredClone(index.frames['0615-off'].light),
    items:items.map(item=>({...item,afterStage:item.phase==='Rig'})),
    picker:{...manifest.picker,grid:grid.toString('base64')}};
}

test('the 36 installed prints, inventory and public readers describe one Observatory',async()=>{
  assert.deepEqual(build.verify(__dirname,await build.installed()),manifest);
  assert.deepEqual(room.identity,build.identity(index));
  assert.equal(manifest.captureSHA256,'0117a2e6131c59e0b60f87ac70436577f15fa93be092e57b50980029faf949f3');
  assert.deepEqual([manifest.objects,manifest.packed,manifest.rig],[3710,3651,59]);
  assert.equal(manifest.picker.gridSHA256,'83b1028aa91af44b5dbb93f6336c5a2a9347defec158ad46ce061b0c05cc26f6');
  assert.deepEqual([manifest.picker.surfaces,manifest.picker.cells,manifest.picker.compared],[2154,746496,651]);
});

test('owned ink, shared lining and absent details retain distinct meanings',()=>{
  const rows=new Map(room.rows.map(r=>[r.id,r]));
  assert.deepEqual([rows.size,new Set(room.rows.map(r=>r.group)).size],[382,18]);
  assert.equal(room.rows.filter(r=>r.parts.length).length,337);
  assert.equal(room.rows.flatMap(r=>r.sharedWith).length,56);
  assert.deepEqual(room.rows.filter(r=>r.status==='Absent').map(r=>r.id).sort(),['strip-ticks','wall-rails']);
  const ink=rows.get('atlas-triangulation'),lining=rows.get('lamp-lining');
  assert.deepEqual(ink.parts,['The linked stars']);
  assert.deepEqual(ink.sharedWith,['Atlas · Verso']);
  assert.deepEqual(lining.parts,[]);
  assert.deepEqual(lining.sharedWith,['Spun shade']);
});

test('reject the parent stage, a moved chamber lamp or a duplicate light identifier',()=>{
  const raw=fixture();
  build.validate(raw,index);
  const parent={...room.identity,stageSHA256:index.sources.chamber.stageSHA256};
  assert.throws(()=>build.validate({...raw,identity:parent},index),/Different Observatory room/);
  raw.rig.reading.lights['Reading lamp'].position[0]++;
  assert.throws(()=>build.validate(raw,index),/Different installed light rig/);
  raw.rig=index.frames['0615-off'].light;
  const [a,b]=raw.items.filter(i=>i.type==='LIGHT');
  a.lightData=b.lightData;
  assert.throws(()=>build.validate(raw,index),{code:'ERR_ASSERTION'});
});

test('reject an altered native sample and detect a collision with another room’s browser export',()=>{
  const raw=fixture(),grid=Buffer.from(raw.picker.grid,'base64');
  grid[0]^=1;
  raw.picker.grid=grid.toString('base64');
  assert.throws(()=>surface.verify(code,manifest,raw),/Spans differ from the native grid/);
  assert.throws(()=>surface.verify(code.replace('root.StarGlassObservatoryRoom','root.StarGlassAtelierRoom'),manifest),
    {code:'ERR_ASSERTION'});
});
