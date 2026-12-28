'use strict';
// A one-kilobyte index for the offline viewer. Never read sidecars through
// fetch() from a file URL. The unabridged measurement remains beside each clip.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {selected}=require('./data.js');
const {hash}=require('./source.cjs');
const dir=path.join(__dirname,'evidence');
const file=path.join(dir,'passes.js');
const load=id=>JSON.parse(fs.readFileSync(path.join(dir,'signal',id+'.json'),'utf8'));
const round=v=>Number(v.toFixed(2));
const [op]=process.argv.slice(2);
assert([undefined,'--publish'].includes(op));
const rows={};
for(const when of ['dawn','night']){
  for(const name of ['fitting',selected]){
    const id=when+'-flare-'+name;
    const record=load(id);
    assert.deepEqual(record.box,{left:123,top:423,width:966,height:417});
    assert(record.samples===56&&record.seed===23);
    assert.equal(record.key,id);
    const local={};
    for(const [label,stage] of Object.entries(record.clips)){
      const filename=path.join(dir,'signal',id+'-'+label.toLowerCase()+'.webp');
      assert.equal(hash(fs.readFileSync(filename)),stage.webp);
      local[label.toLowerCase()]=round(stage.structure);
    }
    const {denoising,bloom,control}=record.metrics;
    assert(control<1);
    rows[id]={local,denoising:round(denoising),bloom:round(bloom)};
    if(!op){
      const journal=JSON.parse(fs.readFileSync(path.join(dir,'measurements.json'),'utf8'));
      assert.equal(record.source,journal.plates[id].pngSHA256,id);
      for(const [stage,k] of Object.entries(record.clips))
        assert.equal(k.linear,journal.plates[id].floatFiles[stage]);
    }
  }
}
const code="'use strict';\nglobalThis.lampPasses="+JSON.stringify(rows)+";\n";
if(op==='--publish'&&!fs.existsSync(file))fs.writeFileSync(file,code,{flag:'wx'});
assert.equal(fs.readFileSync(file,'utf8'),code);
console.log('Checked twelve aligned 18× clips in both lights.');
