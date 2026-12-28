'use strict';
// Preserve an earlier trial separately from the retained matched series.
// node scenes/tide_gate/air/reach/attempt.cjs D:/.../reach/attempts/A [--save]
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const {load,inspect,display,wallProfiles,difference}=require('./meter.cjs');
const digest=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');

async function run(folder,save) {
  const name=path.basename(folder),out=path.join(__dirname,'trials',name);
  assert(/^[A-Z]$/.test(name));
  const wall=fs.existsSync(path.join(folder,'wall.py'));
  const component=wall?'wall.py':'wind.py',source=path.join(folder,component);
  const rays=JSON.parse(fs.readFileSync(path.join(folder,'rays.json'),'utf8'));
  const record={attempt:name,component,variant:digest(source),frames:{}};
  assert.equal(record.variant,rays.integrals[wall?'wall':'wind'].source);
  if(save)fs.mkdirSync(out,{recursive:true});
  if(wall){
    record.source={};
    for (const tag of ['wind.py','map.json','rays.json']){
      const file=path.join(folder,tag);
      record.source[tag]=digest(file);
      if(save)fs.copyFileSync(file,path.join(out,tag));
    }
    assert.equal(record.source['wind.py'],rays.integrals.wind.source);
  }
  const frames={},top=path.resolve(folder,'../../final');
  const tags=wall?require('./cases.cjs').filter(s=>s.includes('-wind-inlet-')):
                  ['day-wind-inlet-off-1827','dawn-wind-inlet-on-1827'];
  for(const raw of tags){
    const f=load(path.join(folder,'frames'),raw+'-24');
    assert.equal(record.variant,f.meta.variant);
    const key=f.key;
    frames[key]=f;
    const q=inspect(f,rays.mask,rays.receiverMasks);
    const entry=record.frames[key]={
      meta:q.meta,hull:q.hull,areas:q.areas,display:await display(f,f.png),
      pairedWith:wall?raw:key.replace('-wind-','-original-')
    };
    if(wall){
      entry.edge=q.rockEdge;
      entry.stripes=q.stripes;
      entry.circuit=q.circuit;
      if(q.meta.mood==='day'||q.meta.lights.Beam){
        const open=load(top,raw.replace('-wind-','-open-')+'-24');
        assert.equal(q.meta.neighbours,open.meta.neighbours);
        entry.walls=wallProfiles(f,open,rays.integrals.wall);
      }
    }
    console.log(name,key,'hull',entry.hull.both,'opening',entry.areas.opening.mean,
                'lee',entry.areas.lee.mean,'windward',entry.areas.windward.mean);
    if(save) {
      const file=path.join(out,key+'.webp');
      await sharp(f.png).webp({lossless:true,effort:4}).toFile(file);
      assert.deepEqual(await display(f,file),entry.display);
      entry.plateHash=digest(file);
    }
  }
  if(wall)for(const [key,f] of Object.entries(frames)){
    if(!f.meta.lights.Beam)continue;
    const off=frames[key.replace('-on-','-off-')];
    record.frames[key].switch=difference(f,off,['shaft','waterHit','nearBlue','darkAir',
                        'lowerHook','windward'],rays.receiverMasks);
  }
  if(save) {
    fs.copyFileSync(source,path.join(out,component));
    fs.writeFileSync(path.join(out,'receipt.json'),JSON.stringify(record,
      (_,v)=>typeof v==='number'?+v.toPrecision(8):v,2)+'\n');
  }
}
run(process.argv[2],process.argv.includes('--save')).catch(e=>{console.error(e);process.exitCode=1;});
