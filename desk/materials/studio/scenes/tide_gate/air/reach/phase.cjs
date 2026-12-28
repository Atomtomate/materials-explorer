'use strict';
// A separate real-geometry control for the original phase question.
// node scenes/tide_gate/air/reach/phase.cjs CACHE [--save | --cases]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const {load,inspect,display}=require('./meter.cjs');
const digest=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const change=['Skimming drift','Windward strand','Sounding strand'];
const cases=require('./cases.cjs').filter(s=>s.includes('-wind-') &&
  (s.startsWith('day-')||s.startsWith('dawn-')) && !s.startsWith('dawn-wind-inlet-off') &&
  !s.includes('-float-'));

async function compare(cache,save){
  const source=digest(path.join(__dirname,'broad.py'));
  const rays=read(path.join(cache,'rays.json'));
  const archive={source,changed:change,frames:{},geometry:require('./angles.cjs')(rays),
    calculator:digest(path.join(__dirname,'angles.cjs'))};
  const index={};
  const out=path.join(__dirname,'angles');
  if(save)fs.mkdirSync(out,{recursive:true});
  for(const name of cases) {
    // All custom modules use the driver's --wind slot. Retain the raw
    // receipt and explicitly distinguish the broad control in the archive.
    const variant=name.replace('-wind-','-broad-'),reference=name.replace('-wind-','-original-');
    const before=path.join(cache,'broad'),after=path.join(cache,'final');
    const f=load(before,name+'-24'),g=load(after,reference+'-24');
    assert.equal(f.key,variant);
    assert.equal(f.meta.variant,source);
    assert.equal(g.meta.variant,rays.integrals.original.source);
    assert.equal(f.meta.sunAngle,archive.geometry.hull[f.meta.mood].diameter);
    for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                    'neighbours','device','version','objects','airObjects','gate','indirectClamp'])
      assert.deepEqual(f.meta[k],g.meta[k],k);
    const a=read(path.join(before,f.meta.id+'.json')).parts.air;
    const b=read(path.join(after,g.meta.id+'.json')).parts.air;
    assert.equal(a.variant,'broad');
    assert.deepEqual(a.changed,change);
    assert.deepEqual(a.banks,b.banks.map(q=>change.includes(q.name)?{...q,g:.68}:q));
    assert(b.banks.filter(q=>change.includes(q.name)).every(q=>q.g===.87));
    const q=inspect(f,rays.mask,rays.receiverMasks),r=inspect(g,rays.mask,rays.receiverMasks);
    q.pair=reference;
    q.display=await display(f,f.png);
    archive.frames[variant]=q;
    const far=q.stripes.far;
    index[variant]={rect:f.meta.rect,hull:q.hull?.both,edge:q.rockEdge?.weber,opening:q.areas.opening?.mean,
      far:[far.mean,far.blocks,far.white.box,far.blue.box],code:q.display.far.mean};
    console.log(variant,'→',reference,'far mean and blocks',q.stripes.far.mean,q.stripes.far.blocks,
      '→',r.stripes.far.mean,r.stripes.far.blocks,'hull',q.hull?.both,'→',r.hull?.both);
    if(save) {
      const file=path.join(out,variant+'.webp');
      await sharp(f.png).webp({lossless:true,effort:4}).toFile(file);
      assert.deepEqual(await display(f,file),q.display);
      q.plateHash=digest(file);
    }
  }
  if(save){
    const round=(_,v)=>typeof v==='number'?+v.toPrecision(8):v;
    fs.writeFileSync(path.join(out,'readings.js'),'const angular = '+JSON.stringify(index,round)+';\n');
    archive.index=digest(path.join(out,'readings.js'));
    fs.writeFileSync(path.join(out,'metrics.json'),JSON.stringify(archive,round,2)+'\n');
  }
}
if(require.main===module) {
  if(process.argv.includes('--cases'))console.log(cases.join('\n'));
  else compare(process.argv[2],process.argv.includes('--save')).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports=cases;
