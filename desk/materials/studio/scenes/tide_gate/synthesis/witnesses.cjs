'use strict';
// node witnesses.cjs .../globe-3/frames night-old-1 night-prism-1 ...
// Use the original smooth-wall predictions. The per-facet study uses its own masks.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {planes,digest,sourceSet,round}=require('./groups.cjs');
const parent=[2048,1152];
const positions={near:[.173783964,.329881834],far:[.159187998,.329006411],
                 blank:[710/2048,105/1152]};
const radii=[.0019,.0026,.0032];
function matched(record){
  const {tag,gain,files,wallIncludingQueue,parts:{signal,...parts},lights:{Star,...lights},...rest}=record;
  const {active,rearStrength,...body}=signal;
  assert.equal(Star,active);
  assert.equal(active,Object.values(gain).some(v=>v>0));
  if(!active)assert(Object.values(gain).every(v=>v===0));
  return {body,parts,lights,...rest};
}
function pair(dir,caseId){
  const [mood,cut,take]=caseId.split('-');
  assert.match(caseId,/^(night|dawn)-(prism|old)-[12]$/);
  const input=state=>{
    const tag=[mood,cut,state,take].join('-');
    const file=path.join(dir,tag+'.json'),rec=JSON.parse(fs.readFileSync(file,'utf8'));
    assert.equal(rec.tag,tag);
    assert.equal(rec.mood,mood);
    assert.equal(rec.lights.Star,state==='on');
    return {file,rec,tag};
  };
  const on=input('on'),off=input('off'),a=on.rec;
  assert.deepEqual(matched(a),matched(off.rec));
  assert.deepEqual(a.sensor.parent,parent);
  assert.deepEqual(a.sensor.box,[168,88,576,576]);
  assert.deepEqual(a.camera,[[0,-3.4,1.64],[0,15,1.8608],32]);
  const host=sourceSet(a.source);
  assert.equal(host,require('./harbour.json')[0].sourceSet);
  const [x0,y0,w,h]=a.sensor.box;
  const blue=({file,rec,tag},suffix='')=>planes(file,{files:rec.files,size:[w,h]},tag+suffix)[2];
  const A=blue(on),B=blue(off),S=blue(on,'-Star');
  assert(blue(off,'-Star').every(v=>v===0));
  const probes={};
  for(const [name,[u,v]] of Object.entries(positions)){
    const x=u*parent[0]-x0,y=v*parent[1]-y0;
    probes[name]=radii.map(r=>{
      const radius=parent[0]*r;
      assert(x>radius && y>radius && w-x>radius && h-y>radius);
      let delta=0,isolated=0,count=0;
      for(let j=Math.floor(y-radius);j<=y+radius;j++)
        for(let i=Math.floor(x-radius);i<=x+radius;i++){
          if((i+.5-x)**2+(j+.5-y)**2>radius**2)continue;
          const k=j*w+i;
          delta+=A[k]-B[k];isolated+=S[k];count++;
        }
      assert(count>0 && Number.isFinite(delta+isolated));
      return {count,changeB:round(delta/count),groupB:round(isolated/count)};
    });
  }
  return {caseId,host,worker:sourceSet(a.worker),seed:a.seed,samples:a.samples,
    off:digest(off.file),on:digest(on.file),probes};
}
function inspect(dir,cases){
  assert(cases.length && new Set(cases).size===cases.length);
  return {parent,positions,radii,results:cases.map(id=>pair(dir,id))};
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2],process.argv.slice(3)),null,2));
module.exports={inspect,positions,radii};
