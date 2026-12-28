'use strict';
// node access.cjs /path/to/TideGate/joint
// Read the four-cell table for every sampled site. Never bake or export the charts.
const assert=require('node:assert/strict');
const {round}=require('./groups.cjs');
function tally(counts,samples) {
  assert(samples>0 && counts.length%4===0);
  let sites=0,both=0,straight=0,refracted=0,noStraightSites=0,inaccessible=0;
  let noBentSites=0,straightExcess=0;
  for(let i=0;i<counts.length;i+=4){
    const same=counts[i],bent=same+counts[i+1],direct=same+counts[i+2];
    const total=bent+counts[i+2]+counts[i+3];
    if(total===0)continue;
    assert.equal(total,samples);
    sites++;both+=same;straight+=direct;refracted+=bent;
    if(!direct && bent){noStraightSites++;inaccessible+=bent;}
    if(!bent && direct){noBentSites++;straightExcess+=direct;}
  }
  const rays=sites*samples;
  const ratio=(n,d)=>d?round(n/d):null;
  return {sites,rays,both,straight,refracted,noStraightSites,inaccessible,noBentSites,straightExcess,
    agreement:ratio(rays-straight-refracted+2*both,rays),
    straightCovers:ratio(both,refracted),fractionAtDarkSites:ratio(inaccessible,refracted),
    fractionAtStraightOnlySites:ratio(straightExcess,straight)};
}
function inspect(joint){
  const {rows}=require('../bench/traces.cjs').checks(joint);
  return rows.map(({file,meta,raw,rec,grid})=>{
    const {samples,seed,natural}=rec;
    const stride=4*rec.grid[0]*rec.grid[1];
    const levels=rec.levels.map(({depth,rays},j)=>{
      const result=tally(grid.subarray(j*stride,(j+1)*stride),samples);
      assert.equal(rays,result.rays);
      return {depth,...result};
    });
    return {file,meta,raw,samples,seed,elevation:natural.elevation,levels};
  });
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect,tally};
