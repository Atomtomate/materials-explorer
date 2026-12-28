'use strict';
// A and C keep their original print file names inside isolated folders.
// Expose them in the viewer only with the labels of their own trials.
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const file=p=>path.join(__dirname,p);
const digest=p=>createHash('sha256').update(fs.readFileSync(file(p))).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(file(f),'utf8'));

function build(){
  const index={},locals={};
  for(const name of ['A','C']){
    const folder='trials/'+name+'/';
    const trial=read(folder+'receipt.json');
    assert.equal(trial.attempt,name);
    assert.equal(digest(folder+(trial.component??'wind.py')),trial.variant);
    for(const [key,f] of Object.entries(trial.frames)){
      const m=f.meta,print=folder+key+'.webp';
      const id=[m.mood,name,m.crop,m.lights.Beam?'on':'off',m.seed].join('-');
      assert.equal(m.variant,trial.variant);
      assert.equal(m.samples,24);
      assert.equal(m.seed,1827);
      assert.equal(m.crop,'inlet');
      assert.equal(digest(print),f.plateHash);
      index[id]={rect:m.rect,file:print,hull:f.hull.both,opening:f.areas.opening.mean,
        edge:f.edge?.weber,shaft:f.areas.shaft.mean,water:f.areas.waterHit.mean};
    }
  }
  const main=vm.runInNewContext(fs.readFileSync(file('shore/readings.js'),'utf8')+'\nshoreline');
  for(const name of fs.readdirSync(file('shore')).filter(q=>/^[E-G]$/.test(q))){
    const folder='shore/'+name+'/',result=read(folder+'metrics.json');
    assert.equal(result.source,digest(folder+'drift.py'));
    if(name===main.variant)continue;
    for(const seed of result.seeds){
      // A variant-only extra print can be compared with the main folder's
      // D and open prints only if both are from those exact exposures.
      const set=result.sets[seed];
      if(!main.seeds.includes(seed))continue;
      for(const k of ['D','open'])
        assert.equal(digest(main.index['shore-'+k+'-'+seed].file),set[k].hash);
      const q=set[name];
      assert.equal(digest(folder+q.file),q.hash);
      index['shore-'+name+'-'+seed]={rect:q.meta.rect,file:folder+q.file,
        lower:q.outer.lower,peak:q.outer.peak,spread:q.outer.sd};
      (locals[name]??=[]).push(seed);
    }
  }
  return {index,locals};
}

function writer(){
  const records=build();
  const script='const earlier = '+JSON.stringify(records)+';\n';
  const target=file('trials/readings.js');
  if(process.argv.includes('--save'))fs.writeFileSync(target,script);
  else assert.equal(fs.readFileSync(target,'utf8'),script);
  console.log(Object.keys(records.index).length,'additional paired prints checked');
}
if(require.main===module)writer();
module.exports=build;
