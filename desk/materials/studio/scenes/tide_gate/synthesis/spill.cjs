'use strict';
// node scenes/tide_gate/synthesis/spill.cjs PATH_TO_JOINT
// Account for light arriving from outside a ring before the display transform.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {digest,planes}=require('../bench/layers.cjs');
const {model,spread,annuli,selfCheck}=require('../bench/glow.cjs');
const {boxes}=require('./glint.cjs');
const {round}=require('./groups.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const bytes=(d,f)=>fs.readFileSync(path.join(d,f));
const y=(a,b,c)=>.2126*a+.7152*b+.0722*c;
function radial(ring,w,h,lenses){
  const mask=new Float64Array(w*h),pixel=1/ring.positions.length;
  for(const id of ring.positions)mask[id]=pixel;
  // Reflection about the half-pixel makes each 1-D box symmetric. The
  // transpose of the separable mixture is the same operation on a mask.
  const weights=spread(mask,w,h,lenses);
  assert(Math.abs(weights.reduce((a,b)=>a+b,0)-1)<1e-10);
  return {...ring,mask,weights};
}
function account(values,ring,w){
  const [x0,y0,x1,y1]=boxes.main;
  let before=0,after=0,inside=0,imported=0,streak=0;
  for(let i=0;i<values.length;i++){
    const v=values[i], t=v*ring.weights[i];
    before+=v*ring.mask[i];after+=t;
    if(ring.mask[i])inside+=t;
    else {
      imported+=t;
      if(i%w>=x0&&i%w<x1&&i>=w*y0&&i<w*y1)streak+=t;
    }
  }
  assert(Math.abs(inside+imported-after)<1e-9);
  return {before,after,imported,exported:before-inside,streak};
}
async function inspect(joint){
  selfCheck();
  const dir=path.join(joint,'model-10'),folder=path.join(joint,'lens-10');
  const reports=require('./inlet-10.json'),results={};
  let circles,lenses;
  for(const {tag,receipt} of reports){
    const body=bytes(dir,tag+'.json'),rec=JSON.parse(body);
    assert.equal(digest(body),receipt);
    const record=bytes(folder,tag+'-scattered.json'),proof=JSON.parse(record);
    assert.equal(proof.label,'model-10');
    assert.equal(proof.origin,tag+'-print');
    assert.equal(proof.sha,rec.files[proof.origin+'.exr']);
    const [w,h]=rec.size;
    if(!circles){
      lenses=model(w,rec.camera[2]);
      circles=annuli(w,h).filter(p=>['Nearest buoy','Near the lamp','Round the star'].includes(p.name))
        .map(p=>radial(p,w,h,lenses));
    }
    assert.deepEqual(rec.size,[1024,576]);
    assert.deepEqual(lenses,proof.lenses);
    const channels=(label,positive=false)=>{
      const [r,g,b]=planes(dir,label,rec);
      return Float64Array.from(r,(_,i)=>positive ?
        y(Math.max(0,r[i]),Math.max(0,g[i]),Math.max(0,b[i])):y(r[i],g[i],b[i]));
    };
    const full=channels(tag),print=channels(proof.origin,true);
    const direct=spread(print,w,h,lenses);
    const rings={};
    for(const c of circles){
      const raw=account(full,c,w),reconstructed=account(print,c,w);
      const forward=c.positions.reduce((s,j)=>s+direct[j],0)/c.positions.length;
      assert(Math.abs(forward-reconstructed.after)<1e-9);
      rings[c.name]={count:c.positions.length,raw,reconstructed,groups:{},display:{}};
    }
    for(const group of rec.lightgroups){
      const part=channels(tag+'-'+group);
      for(const c of circles){
        const {imported}=account(part,c,w);
        rings[c.name].groups[group]=imported;
        if(tag==='day'&&group!=='Natural')assert.equal(imported,0);
      }
    }
    for(const r of Object.values(rings)){
      const sum=Object.values(r.groups).reduce((a,b)=>a+b,0);
      assert(Math.abs(sum-r.raw.imported)<1e-6);
    }
    const sorted=xs=>[...xs].sort((a,b)=>a-b);
    const median=xs=>{const a=sorted(xs);return (a[(a.length-1)>>1]+a[a.length>>1])/2;};
    const day=c=>c.name==='Nearest buoy'&&tag==='day';
    const clearCode={};
    for(const state of Object.values(proof.states).sort((a,b)=>a.f-b.f)){
      const img=bytes(folder,state.name);
      assert.equal(digest(img),state.sha);
      const rgb=await sharp(img).removeAlpha().raw().toBuffer();
      assert.equal(rgb.length,3*w*h);
      for(const c of circles){
        const ref=state.readings.find(k=>k.name===c.name);
        const row=rings[c.name],v=row.reconstructed;
        const code=c.positions.reduce((s,i)=>s+y(rgb[3*i],rgb[3*i+1],rgb[3*i+2]),0)/c.positions.length;
        assert(Math.abs(ref.display.mean-code)<1e-5);
        assert(Math.abs(ref.linear.mean-(v.before+state.f*(v.imported-v.exported)))<1e-6);
        row.display[String(state.f)]=code;
        if(!day(c))continue;
        const codes=c.positions.map(i=>y(rgb[3*i],rgb[3*i+1],rgb[3*i+2]));
        if(!state.f)clearCode.start=codes;
        if(state.f===.12){
          const flux=c.positions.map(i=>print[i]),after=c.positions.map(i=>print[i]+state.f*(direct[i]-print[i]));
          const rank=Array.from(flux.keys()).sort((i,j)=>flux[j]-flux[i]);
          const count=Math.ceil(.01*rank.length),top=rank.slice(0,count);
          const change=a=>a.reduce((s,j)=>s+after[j]-flux[j],0)/rank.length;
          row.daylight={count,linearBefore:v.before,linearAfter:v.before+state.f*(v.imported-v.exported),
            medianBefore:median(flux),medianAfter:median(after),topChange:change(top),
            restChange:change(rank.slice(count)),peakBefore:Math.max(...flux),peakAfter:Math.max(...after),
            above:after.filter((p,j)=>p>flux[j]).length,aboveDisplay:codes.filter((p,j)=>p>clearCode.start[j]).length};
        }
      }
    }
    results[tag]={receipt,proof:digest(record),rings};
  }
  return JSON.parse(JSON.stringify({lenses,results},(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
module.exports={inspect};
