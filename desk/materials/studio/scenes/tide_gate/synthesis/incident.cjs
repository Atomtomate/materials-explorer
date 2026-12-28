'use strict';
// node incident.cjs /path/to/TideGate/joint
// Direct flux at the four horizontal planes. Do not compare a normalised map as radiance.
const path=require('node:path');
const assert=require('node:assert/strict');
const {round}=require('./groups.cjs');
const source=require('../bench/direct.cjs');
function sample(joint,file){
  const row=source.load(path.join(joint,'sunbed-1'),file);
  const scene=require(path.resolve(joint,'model-7c',row.rec.hour+'.json'));
  const check=source.verify(row,scene);
  const {rec,grid,raw,meta}=row;
  const {seed,sub,offset,pitch,natural}=rec;
  const Y0=natural.energy*Math.sin(natural.elevation*Math.PI/180)*
    natural.colour.reduce((s,n,i)=>s+n*[.2126,.7152,.0722][i],0);
  assert(Math.abs(Y0-rec.verticalIrradianceY)<1e-8);
  const N=512*640;
  assert.equal(grid.length,N*4*7);
  const steps=check.tests.map(({count,depth,means},j)=>{
    assert(Math.abs(means[4]*Y0-rec.levels[j].irradianceY)<1e-7);
    const [surface,crest,air,solid,transmitted]=means;
    const losses=[surface-crest,crest-air,air-solid,solid-transmitted];
    assert(losses.every(d=>d>=-1e-8));
    // Sum over the full footprint as a separate edge-sensitivity check.
    const all=rec.levels[j].energyByArea;
    const full=natural.colour.reduce((s,n,i)=>s+n*[.2126,.7152,.0722][i]*all[i+4],0)
      *natural.energy*Math.sin(natural.elevation*Math.PI/180);
    return {depth,count,means,losses,incident:Y0*transmitted,full};
  });
  return {file,raw,meta,seed,sub,offset,pitch,Y0,steps};
}
function inspect(joint){
  const result={};
  for(const [key,file] of Object.entries(source.series))result[key]=sample(joint,file);
  return JSON.parse(JSON.stringify(result,(_,v)=>typeof v==='number'?round(v):v));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={sample,inspect};
