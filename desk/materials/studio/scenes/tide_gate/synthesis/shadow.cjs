'use strict';
// node scenes/tide_gate/synthesis/shadow.cjs PATH_TO_SPIRE
// Compare layouts in repaired shells and the corresponding first-scatter model.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {round}=require('./groups.cjs');
const {hash,json,frame,windows,sharp}=require('../sky/followup/measure.cjs');
const sum=p=>p.reduce((x,v)=>x+v,0);
const weights=[.2126,.7152,.0722];
function average(values,w,x0,y0,box,dx,dy){
  let y=0,n=0;
  for(let i=box[1]+dy;i<box[3]+dy;i++)for(let j=box[0]+dx;j<box[2]+dx;j++){
    y+=values[(i-y0)*w+j-x0];n++;
  }
  assert(Number.isFinite(y));return y/n;
}
async function inspect(dir){
  const base=path.join(dir,'frames'),modelFile=path.join(dir,'analysis','relay.json');
  const model=json(modelFile),src=path.resolve(__dirname,'../sky');
  for(const [name,want] of Object.entries(model.source)){
    const local=path.join(src,'followup',name);
    assert.equal(hash(fs.existsSync(local)?local:path.join(src,name)),want,name);
  }
  const tags=['tight','ledge'].map(n=>'harbour-'+n+'-day-5-1827');
  const [a,b]=tags.map(tag=>frame(base,tag));
  for(const k of Object.keys(a.rec))if(!['field','buildMs','tag','startDelay','renderSeconds','files'].includes(k))
    assert.deepEqual(a.rec[k],b.rec[k],k);
  assert.equal(a.rec.samples,36);assert.equal(a.rec.seed,1827);
  const levels=await Promise.all([a,b].map(async f=>{
    const codes=await sharp(f.png).removeAlpha().raw().toBuffer();
    assert.equal(codes.length,f.w*f.h*3);
    const raw=Float64Array.from(f.passes.combined[0],(_,i)=>sum(weights.map((v,j)=>v*f.passes.combined[j][i])));
    const print=Float64Array.from(raw,(_,i)=>sum(weights.map((v,j)=>v*codes[i*3+j])));
    return {raw,print};
  }));
  const regions={};
  for(const name of ['rim','underside','upperBlue']){
    const box=windows[name],site=regions[name]={box};
    if(name!=='upperBlue'){
      assert.deepEqual(model.boxes[name],box);
      // The density model uses the spire layout. Its tight container trims empty corners.
      for(const depth of ['32','96']){
        const [u,v]=['spire','ledge'].map(k=>model.cases[k][depth].rows.day[name]);
        site[depth]={before:u,after:v};
        if(name==='underside'){
          assert.equal(u.opacity,v.opacity);
          site[depth].recovered=(v.withoutRearShadow-v.visibility)/(u.visibility-v.visibility);
        }
      }
    }
    for(const kind of ['raw','print']){
      const rows=[];
      for(let dx=-3;dx<=3;dx++)for(let dy=-3;dy<=3;dy++){
        const [before,after]=levels.map(v=>average(v[kind],a.w,a.rec.crop[0],a.rec.crop[1],box,dx,dy));
        rows.push({before,after,ratio:after/before});
      }
      const ratio=rows.map(r=>r.ratio);
      site[kind]={...rows[24],bounds:[Math.min(...ratio),Math.max(...ratio)],lower:ratio.filter(n=>n<1).length};
      if(kind==='raw')for(const [k,f] of [['before',a],['after',b]])
        assert(Math.abs(f.readings.combined[name].Y-site[kind][k])<1e-8);
    }
  }
  const output={receipts:tags.map(tag=>hash(path.join(base,tag+'.json'))),model:hash(modelFile),regions};
  return JSON.parse(JSON.stringify(output,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect};
