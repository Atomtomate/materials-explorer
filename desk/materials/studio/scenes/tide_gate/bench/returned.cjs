'use strict';
// Compare three true shadow states. Measurements come from the raw passes,
// the display image and a fixed mask independent of brightness.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,masks,stats}=require('./mosaic.cjs');
const {opens,fixed}=require('./landing.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const cases=['native','mapped','blocked'];
const rgb=[[32,55,75],[242,126,49],[14,171,122],[198,160,20],[40,119,231],[210,54,151]];
function mask(rec){
  if(!rec.clip)return masks(rec);
  const [l,t,r,b]=rec.clip,[w,h]=rec.size;
  assert.equal(w,r-l);assert.equal(h,b-t);
  const all=masks({...rec,size:rec.fullSize,clip:null});
  const rows=all.rows.map(row=>({...row,indices:[]}));
  const used=new Uint8Array(w*h);
  for(let j=t;j<b;j++)for(let i=l;i<r;i++){
    const p=(j-t)*w+i-l;
    const label=all.used[j*rec.fullSize[0]+i];
    used[p]=label;
    if(label>0)rows[label-1].indices.push(p);
  }
  assert(rows.length===5&&rows.every(r=>r.indices.length>250));
  return {rows,used};
}
function measurements(area,data){
  const n=area.indices.length,channels={};
  for(const name of ['pixels','display','natural','local','red','green','blue']){
    const vs=data.map(frame=>area.indices.map(i=>frame[name][i]));
    const out=channels[name]={};
    for(const [j,key] of cases.entries())out[key]=stats(vs[j]);
    for(const [label,a,b] of [['ordinary',0,2],['return',1,2],['change',1,0]]){
      const diff=vs[a].map((x,i)=>x-vs[b][i]);
      out[label]={difference:stats(diff),absolute:stats(diff.map(Math.abs)),
        positive:diff.filter(x=>x>0).length,lower:diff.filter(x=>x<0).length};
    }
  }
  return {name:area.name,depth:area.depth,n,channels};
}
function checked(frames,packed) {
  const ref=frames[0].rec;
  const settings=ref.parts.incident;
  assert.equal(ref.parts.focusing.mode,'ripple');
  for(const [i,t] of frames.entries()){
    const r=t.rec,v=r.parts.incident;
    for(const key of [...fixed,'craft','source','mood','vertices','objects','faces','materials'])
      assert.deepEqual(r[key],ref[key],key);
    for(const k of Object.keys(r.parts))if(k!=='incident')assert.deepEqual(r.parts[k],ref.parts[k],k);
    for(const k of Object.keys(settings))if(!['excluded','mode'].includes(k))
      assert.deepEqual(settings[k],v[k],k);
    assert.equal(v.mode,cases[i]);assert.equal(v.excluded,i!==0);assert.equal(v.newLights,0);
    for(const target of v.receivers)assert(Math.abs(target.areaResidual)<1e-5);
    assert.equal(packed.input,v.measured);
    assert.equal(packed.materials,v.materials);
    assert(packed.maxAbs<1e-6);
  }
  return ref;
}
async function run(dir,base){
  const frames=[];
  for(const key of cases){
    const t=await load(dir,base+'-'+key);
    const natural=opens(dir,t.name,t.rec,'Natural');
    const local=Float32Array.from(t.pixels,(x,i)=>x-natural[i]);
    const convert=k=>Float32Array.from(natural,(_,i)=>t.codes[i*3+k]);
    frames.push({...t,natural,local,red:convert(0),green:convert(1),blue:convert(2)});
  }
  const packed=JSON.parse(fs.readFileSync(path.join(dir,base+'-mapped.returned.json')));
  const ref=checked(frames,packed);
  const {rows,used}=mask(ref);
  const measured=rows.map(row=>measurements(row,frames));
  const result={base,mode:cases,size:ref.size,clip:ref.clip,fullSize:ref.fullSize,camera:ref.camera,
    seed:ref.seed,samples:ref.samples,device:ref.device,modeInput:packed.input,reopened:packed.sha,
    measured,checks:frames.map(t=>({name:t.name,meta:digest(fs.readFileSync(path.join(dir,t.name+'.json'))),
      raw:t.rec.files[t.name+'.exr'],png:t.rec.files[t.name+'.png']}))};
  const text=path.join(dir,base+'-return');
  const [width,height]=ref.size;
  const overlay=Buffer.from(frames[1].codes);
  for(let i=0;i<used.length;i++)if(used[i]){
    for(let k=0;k<3;k++)overlay[3*i+k]=Math.round(overlay[3*i+k]*.53+.47*rgb[used[i]][k]);
  }
  await sharp(overlay,{raw:{width,height,channels:3}}).png().toFile(text+'.png');
  fs.writeFileSync(text+'.json',JSON.stringify(result,null,2)+'\n');
  console.log('Mean raw native, map, blocked, signed vs cut, mean abs code changes, mean signed map change, RGB, local light difference');
  for(const {name,n,channels:t} of measured)console.log(name,n,
    ...cases.map(key=>t.pixels[key].mean.toFixed(5)),
    ...['ordinary','return'].map(k=>t.pixels[k].difference.mean.toFixed(5)),
    ...['ordinary','return','change'].map(k=>t.display[k].absolute.mean.toFixed(2)),
    t.display.change.difference.mean.toFixed(2),...['red','green','blue'].map(k=>t[k].change.difference.mean.toFixed(2)),
    t.local.change.absolute.mean.toPrecision(3));
}
module.exports={checked,run,mask};
if(require.main===module)run(process.argv[2],process.argv[3])
  .catch(e=>{console.error(e);process.exitCode=1;});
