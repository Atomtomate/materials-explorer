'use strict';
// Archive-only regression. Does not launch Blender, write files or require D:.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const folder=path.join(__dirname,'assembly');
const held=require('./assembly/aligned/turned.json');
const proof=require('./assembly/aligned/sightlines.json');
const evidence=require('./assembly/smalt/meter.json');
const pairs=[['day-turned','day-smalt'],['shelf-turned','shelf-smalt'],['repeat-stone','repeat-smalt']];
assert.deepEqual(Object.keys(evidence).sort(),pairs.flat().sort());
for(const [a,b] of pairs){
  const first=evidence[a],last=evidence[b];
  for(const key of ['seed','samples','version','clip','camera','commonX','device','natural','lamps','exposure'])
    assert.deepEqual(first[key],last[key],key);
  for(const tag of [a,b]){
    const r=evidence[tag];
    const control=tag.endsWith('turned'),repeated=tag.startsWith('repeat');
    assert.equal(r.image,hash(path.join(folder,control?'aligned':'smalt',tag+'.webp')));
    assert.equal(r.seed,repeated?2899:1827);
    assert.equal(r.samples,24);
    assert.deepEqual(r.device,proof.device);
    assert(!Object.values(r.lamps).some(Boolean));
    if(control){
      assert.deepEqual(r.files,held[tag.split('-')[0]].files);
    }else{
      for(const [name,sha] of Object.entries(r.code))assert.equal(hash(path.join(__dirname,name)),sha);
      assert.equal(r.change.fronts,18);
      assert.equal(r.change.materialsAdded,tag.endsWith('-smalt')?1:0);
      assert.equal(r.change.shape,last.change.shape);
      assert.equal(r.change.tide,last.change.tide);
    }
    const n=tag.startsWith('shelf')?14:10;
    assert.equal(r.blocks,n);
    assert.equal(r.full.length,4);
    for(const f of r.full){
      assert(f.columns>=18*n);
      for(const k of ['display','raw']){
        const {top,face,contrast}=f[k];
        assert(Math.abs(contrast-(top-face)/(top+face))<1.e-5);
      }
      if(repeated)assert(Math.abs(f.gloss+f.trans+f.residual-f.raw.face)<1.e-5);
    }
    for(const x of [r.raw,r.display]){
      assert.equal(x.pair.length,3);
      assert.equal(x.worstByBlock.length,n);
      assert.equal(x.all.above05,x.worstByBlock.filter(v=>v>.05).length);
      assert(x.pair.every(p=>p.above05>=x.all.above05));
    }
  }
  console.log(a,b,first.display.all.above05,last.display.all.above05,'of',last.blocks);
}
assert.equal(evidence['day-turned'].display.all.above05,3);
assert.equal(evidence['day-smalt'].display.all.above05,3);
assert.equal(evidence['shelf-turned'].display.all.above05,9);
assert.equal(evidence['shelf-smalt'].display.all.above05,12);
console.log('Verified the passive return archive and both dock seeds.');
