'use strict';
// node scenes/tide_gate/synthesis/strand.cjs PATH_TO_STRAND [PATH_TO_REPEAT]
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {digest}=require('./groups.cjs');
function inspect(folder,repeat){
  const read=(dir,f)=>JSON.parse(fs.readFileSync(path.join(dir,f+'.json')));
  const records=['verified','gleam'].map(k=>{
    const ref=read(folder,k),{seconds,...result}=ref;
    if(repeat){
      const {seconds:elapsed,...other}=read(repeat,k);
      assert.deepEqual(result,other);
    }
    assert.equal(result.source,digest(path.resolve(__dirname,'../strand.py')));
    return result;
  });
  const [v,g]=records;
  assert.equal(v.quick,false);
  const variants={};
  for(const [name,q] of Object.entries(v.variants)){
    const inlet=q.view['1024'],loss=q.incidentLost[0];
    const low=loss.lowStraight||0,gate=loss.gateStraight||0;
    variants[name]={area:inlet.areaPx,covered:inlet.blocked.tread,over:inlet.blocked.reflectedOverTread||0,
      straight:[low,gate],firstShare:[low/v.incident[0].lowStraight,gate/v.incident[0].gateStraight],
      snell:loss.lowSnell||0,visible:[loss.lowStraightVisible||0,loss.gateStraightVisible||0]};
  }
  const {before,covered,reflected}=g.paths;
  assert(!covered.mantle&&!reflected.mantle);
  for(const r of Object.values(v.variants.slip.powerLost))
    assert.equal(r.totalPct,0);
  const waves=Object.fromEntries(Object.entries(v.power).map(([k,p])=>[k,p.sites.reduce((s,n)=>s+n,0)]));
  const grades=v.support.discBounds;
  return {source:v.source,receipts:['verified','gleam'].map(k=>digest(path.join(folder,k+'.json'))),
    variants,waves,cutoff:Math.min(...Object.values(grades)),rise:v.support.riseBound,
    before:{treads:v.frames.inlet.reference.tread,returns:v.frames.inlet.reference.reflectedOverTread,
      buoy:before.float1,mantles:before.mantle},
    lost:{body:covered.float1,reflection:reflected.float1,
      share:(covered.float1+reflected.float1)/before.float1,
      fromAllFloats:v.variants.slip.view['1024'].previousReturnArea['T0 · Mooring lights']}};
}
if(require.main===module)console.log(JSON.stringify(inspect(...process.argv.slice(2)),null,2));
module.exports={inspect};
