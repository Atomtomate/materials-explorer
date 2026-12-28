'use strict';
// node scenes/tide_gate/synthesis/sleeves.cjs PATH_TO_FLUIDS
// Decompose T6's display-colour test, retaining the actual horizontal windows.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./groups.cjs');
const {average,linear,lab}=require('../fluids/host-meter.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const original=require('../fluids/host-measurements.json');
const dense=require('../fluids/depth-measurements.json');
const light=require('../fluids/light-measurements.json');
function assess(rec,display,k) {
  const {centre:[x,y],halfWidth,axis}=rec.roi[k],px=(y-axis[1])/10;
  const rows=[];
  for(let i=Math.ceil(x-.75*halfWidth);i<=x+.75*halfWidth;i++){
    const [L,a,b]=lab(display(i+.5,y+10*px,.5,2.2*px));
    const [,u,v]=lab(display(i+.5,y-10*px,.5,2.2*px));
    const h=(Math.atan2(b,a)*180/Math.PI+360)%360;
    const hue=k==='Oil'?h>=15&&h<=100:h>=145&&h<=280;
    const chroma=Math.hypot(a,b),gap=Math.hypot(a-u,b-v);
    rows.push({L,hue,chroma,gap});
  }
  const rejected={},sole={},byL={};
  const pass=(r,l=20)=>({hue:r.hue,level:r.L>=l,chroma:r.chroma>=12,separation:r.gap>=10});
  for(const name of Object.keys(pass(rows[0]))){
    const fail=rows.filter(r=>!pass(r)[name]);
    rejected[name]=fail.length;
    sole[name]=fail.filter(r=>Object.values(pass(r)).filter(v=>!v).length===1).length;
  }
  for(const L of [15,18,20,22,25])byL[L]=rows.filter(r=>Object.values(pass(r,L)).every(Boolean)).length;
  return {n:rows.length,held:byL[20],rejected,sole,byL};
}
async function inspect(dir){
  const results={};
  for(const group of ['night-left','night-front','dawn-front']){
    const controls=[];
    for(const [sub,suffix,archive] of [['arc1','arc',original.frames],['sleeve1','sleeve',dense],['sleeve2','light',light]]){
      const label=group+'-'+suffix;
      if(suffix==='light'&&group==='dawn-front')continue;
      const frame=archive[label];
      const id=group+(suffix==='arc'?'-arc':'-sleeve');
      const pathOf=ext=>path.join(dir,sub,id+'.'+ext);
      const rec=JSON.parse(fs.readFileSync(pathOf('json'),'utf8'));
      assert.equal(rec.png,frame.png);assert.equal(digest(pathOf('png')),rec.png);
      assert.equal(rec.raw,frame.raw);assert.equal(rec.seed,1827);assert.equal(rec.samples,24);
      controls.push(rec);
      for(const key of ['eye','roi','size','sky','workLamp','rotation','origin','hostSources','device'])
        assert.deepEqual(rec[key],controls[0][key]);
      for(const key of ['emitters','readback'])assert.deepEqual(rec.model[key],controls[0].model[key]);
      const {data,info}=await sharp(pathOf('png')).removeAlpha().raw().toBuffer({resolveWithObject:true});
      const [w,h]=rec.size;
      assert.deepEqual([info.width,info.height,info.channels],[w,h,3]);
      const display=average(w,h,i=>[0,1,2].map(c=>linear(data[i*3+c]/255)));
      const entry={png:rec.png};
      for(const k of ['Oil','Aqua']){
        const m=entry[k]=assess(rec,display,k);
        assert(Math.abs(m.held/m.n-frame.meter[k].colourFraction)<1e-7);
      }
      results[label]=entry;
    }
  }
  return results;
}
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect,assess};
