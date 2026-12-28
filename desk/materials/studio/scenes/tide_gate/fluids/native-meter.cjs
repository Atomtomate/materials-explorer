'use strict';
// A true small render is a separate control for denoising and pixel phase.
const path=require('node:path');
const assert=require('node:assert/strict');
const {load,match,archive,meter,mean}=require('./vessel-meter.cjs');
const {masks}=require('./pocket-meter.cjs');
const {inspect,lab}=require('./host-meter.cjs');
const {positions}=require('./scale-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];

function bubble(root,ref,small){
  // Integrate over *native pixels* with fractional area weights from the
  // optical prediction. No interpolation or high-resolution image enters.
  const {impact}=masks(root,ref.view);
  const [x,y]=ref.view==='left'?[361,368]:[372,372];
  const {rec}=small;
  const s=rec.gate[0]/ref.gate[0];
  const left=ref.origin[0]+x-19;
  const top=ref.gate[1]-ref.origin[1]-ref.size[1]+y-14;
  const bins={};
  for(let k=0;k<impact.length;k++){
    const b=impact[k];
    const group=b<.35?'centre':b<1/1.46945?'shoulder':b<.9?'dark':b<1?'outer':
      b>=1.12 && b<=1.26?'surround':null;
    if(!group)continue;
    const i=Math.floor((left+(k%304+.5)/8)*s)-rec.origin[0];
    const j=Math.floor((top+(Math.floor(k/304)+.5)/8)*s)-rec.gate[1]+rec.origin[1]+rec.size[1];
    assert(i>=0 && i<rec.size[0] && j>=0 && j<rec.size[1]);
    const index=j*rec.size[0]+i;
    const v=bins[group]??={L:[],Y:[]};
    v.L.push(lab(small.pixel(index))[0]);
    v.Y.push(Y(small.rawPixel(index)));
  }
  const out={};
  for(const [key,v] of Object.entries(bins))
    out[key]={L:mean(v.L),Y:mean(v.Y),area_px:v.L.length*s*s/64};
  out.middleLift=out.centre.L-out.dark.L;
  out.ringDepth=out.surround.L-out.dark.L;
  return out;
}

async function native(root,dir,variant,shot,save=false){
  const tag=shot+'-'+variant;
  const a=await load(path.join(root,'arc1'),shot+'-arc');
  const b=await load(path.join(root,dir),tag);
  const rec=b.rec;
  const W=rec.gate[0];
  assert([1600,1024].includes(W));
  assert.deepEqual(rec.gate,[W,W*9/16]);
  assert.equal(rec.samples,W===1024?36:24);
  const same={...rec,samples:a.rec.samples};
  for(const key of ['origin','size','gate','roi'])same[key]=a.rec[key];
  match(a.rec,same);
  const p=(r,[x,y])=>[(r.origin[0]+x)/r.gate[0],(r.origin[1]+r.size[1]-y)/r.gate[1]];
  for(const j of [7,9,10,13,15,16]){
    const target=p(rec,rec.roi[j][1]),old=p(a.rec,a.rec.roi[j][1]);
    assert(Math.hypot(target[0]-old[0],target[1]-old[1])<1e-8);
  }
  const m=inspect(rec,b.raw,b.display),shape=meter(b);
  const id='native-'+W+'-'+tag;
  const result={tag:id,source:rec.source,model:rec.model,raw:rec.raw,png:rec.png,samples:rec.samples,
    gate:rec.gate,size:rec.size,origin:rec.origin,roi:rec.roi,Oil:m.Oil,Aqua:m.Aqua,
    ticks:m['gate'+W],location:shape.location,shape:{},exteriorY:m.exteriorY};
  for(const k of ['Oil','Aqua']){
    const {headMedian,bodySweep,heelPeakOverBody}=shape[k];
    result.shape[k]={headMedian,bodySweep,heelPeakOverBody};
  }
  if(rec.view!=='right')result.bubble=bubble(root,a.rec,b);
  const test=positions(b,W);
  assert.deepEqual(result.ticks,test.fixed);
  result.inward=test.inward;
  if(save)result.plate=await archive(b.png,id);
  console.log(id,...['Oil','Aqua'].map(k=>[m[k].dE,m[k].colourFraction,m[k].strongestEdge_mm]
       .map(t=>t.toFixed(2)).join('/')),result.ticks.passed,result.inward.passed,
       result.ticks.dL.toFixed(2),result.inward.dL.toFixed(2));
  return result;
}

module.exports={native};
if(require.main===module){
  const [root,dir,variant,...shots]=process.argv.slice(2);
  (async()=>{for(const shot of shots)await native(root,dir,variant,shot);})()
    .catch(e=>{console.error(e);process.exitCode=1;});
}
