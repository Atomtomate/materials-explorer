'use strict';
// node scenes/tide_gate/synthesis/influence.cjs PATH_TO_JOINT
// Compare numerical RGB, excluding EXR header/timing metadata.
const {planes,digest}=require('../bench/layers.cjs');
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
function inspect(joint){
  const trials={},first=require('./cards.json');
  for(const n of [3,5,13,14,15,16,17,18,19,20]){
    const folder=path.join(joint,'uniform-'+n);
    const val=name=>fs.readFileSync(path.join(folder,name+'.json'));
    const record=JSON.parse(val('check-1827-80'));
    const sample=trials[n]={procedural:record.procedural,records:{},hashes:{}};
    for(const name of ['linked','water','sealed','inlet','insea']){
      const tag=name+'-1827-80',file=val(tag),r=JSON.parse(file);
      assert.equal(r.sha,record.procedural);
      assert.equal(digest(file),record.review[name].sha);
      if(n===3||n===5)assert.equal(digest(file),first[name][n===3?'excluded':'both']);
      const input={sky:r.skyKind,amber:r.objects,both:r.both,tree:r.tree,backend:r.device.backend,
        resolution:r.size,count:r.samples,seed:r.seed,version:r.version,
        transmission:r.sourceTransmission??null,glossy:r.sourceGlossy??null,factors:r.factor??null};
      if(!sample.input)sample.input=input;
      assert.deepEqual(sample.input,input);
      assert.deepEqual([r.seed,r.samples,r.tree,r.device.backend],[1827,80,true,'CPU']);
      sample.records[name]=digest(file);
      const files=['','-Source','-Natural',...(r.objects?['-Spare']:[])];
      sample.hashes[name]=Object.fromEntries(files.map(key=>{
        const values=planes(folder,tag+key,r);
        const data=Buffer.concat(values.map(a=>Buffer.from(Float32Array.from(a).buffer)));
        return [key.slice(1)||'Combined',digest(data)];
      }));
    }
  }
  const comparisons=[];
  for(const [a,b] of [[3,15],[5,16],[13,14],[17,18],[17,19],[17,20]]){
    const changed=[];
    for(const name of Object.keys(trials[a].hashes)){
      for(const [group,hash] of Object.entries(trials[a].hashes[name]))
        if(hash!==trials[b].hashes[name][group])changed.push([name,group]);
    }
    const metrics=changed.map(([name,group])=>{
      const tag=name+'-1827-80';
      const load=n=>{
        const dir=path.join(joint,'uniform-'+n);
        return planes(dir,tag+(group==='Combined'?'':'-'+group),JSON.parse(fs.readFileSync(path.join(dir,tag+'.json'))));
      };
      const [x,y]=[load(a),load(b)];
      let pixels=0,absolute=0,maximum=0;
      for(let i=0;i<128*64;i++){
        let hit=false;
        for(let j=0;j<3;j++){
          const d=Math.abs(x[j][i]-y[j][i]);
          if(d>0)hit=true;
          absolute+=d;
          maximum=Math.max(maximum,d);
        }
        if(hit)pixels++;
      }
      return {name,group,pixels,meanAbsolute:absolute/(128*64*3),maximum};
    });
    comparisons.push({a,b,changed,metrics});
  }
  return {trials,comparisons};
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect};
