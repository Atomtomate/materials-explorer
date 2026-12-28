'use strict';
// Compare optical masks from pocket.py against actual EXRs, in the same gate.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {lab}=require('./host-meter.cjs');
const {load,match,mean,median,spread,quantile,archive}=require('./vessel-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];

function masks(root,view){
  const read=(name,ext)=>fs.readFileSync(path.join(root,'pocket',view+'-'+name+'.'+ext));
  const floats=name=>{
    const f=read(name,'f32');
    assert.equal(f.length,304*224*4);
    return new Float32Array(f.buffer,f.byteOffset,f.length/4);
  };
  return {impact:floats('impact'),direct:read('direct','u8'),reflect:read('reflect','u8'),
          theta:floats('theta'),z:floats('z')};
}

function measure(root,frame){
  const {rec,rawPixel,pixel}=frame;
  const {impact,direct,reflect,theta,z}=masks(root,rec.view);
  const close=rec.gate[0]===40960;
  const [w,h]=rec.size;
  assert.deepEqual([w,h],close?[304,224]:[480,608]);
  const [x,y]=rec.view==='left'?[361,368]:[372,372];
  const bins={};
  const add=(name,i)=>{
    const dst=(bins[name]??={light:[],Y:[]});
    dst.light.push(lab(pixel(i))[0]);
    dst.Y.push(Y(rawPixel(i)));
  };
  for(let k=0;k<impact.length;k++){
    // The usual border contains one sample cell for every 8x8 optical grid.
    // Fractionally weight its image by the count of rays falling in each bin.
    const u=k%304,v=Math.floor(k/304);
    const i=close?k:x-19+Math.floor(u/8)+(y-14+Math.floor(v/8))*w;
    const b=impact[k],crit=1/1.46945;
    if(b>=1){
      if(b>=1.12 && b<=1.26)add('surround',i);
      continue;
    }
    const group=b<.35?'centre':b<crit?'shoulder':b<.9?'dark':'outside';
    add(group,i);
    if(b>=crit)add(reflect[k]?'reflectedPanel':'reflectedElsewhere',i);
    if(b<crit)add(direct[k]?'throughPanel':'throughElsewhere',i);
    if(!direct[k])continue;
    // Predicted image of the right-hand recess without filter refraction.
    const q=(z[k]-1278)/213;
    const d=((theta[k]-18)/7.5)**2+((q-1/3)/.047)**2;
    if(d<.3)add('recess',i);
    if(d>=1.2 && d<=3)add('neighbour',i);
  }
  const out={};
  for(const [name,v] of Object.entries(bins))out[name]={area_px:v.Y.length/(close?1:64),
    Y:mean(v.Y),medianY:median(v.Y),L:mean(v.light),p95:quantile(v.light,.95),median:median(v.light),
    spread:spread(v.light)};
  out.recessLift=out.recess.L-out.neighbour.L;
  return out;
}

async function probe(root,dir,variant,view,close,save=false){
  const tag='night-'+view+'-'+variant+(close?'-close':'');
  const a=await load(path.join(root,dir),tag);
  const b=await load(path.join(root,'arc1'),'night-'+view+'-arc');
  const {rec}=a;
  if(close){
    const [x,y]=view==='left'?[361,368]:[372,372];
    const [l,h]=b.rec.origin;
    assert.deepEqual(rec.origin,[(l+x)*8-152,(h+608-y)*8-112]);
    assert.deepEqual(rec.size,[304,224]);
    assert.deepEqual(rec.gate,[40960,23040]);
    assert.equal(rec.samples,64);
    assert.deepEqual(rec.roi,{aim:[x,y],relativeScale:8});
    const same={...rec};
    for(const k of ['origin','size','gate','samples','roi'])same[k]=b.rec[k];
    match(b.rec,same);
  }else match(b.rec,rec);
  const summary=measure(root,a);
  const brief=k=>summary[k].L.toFixed(1)+'/'+summary[k].Y.toFixed(3);
  console.log(tag,...['centre','shoulder','dark','outside','surround','reflectedPanel',
    'reflectedElsewhere','recess','neighbour'].map(brief),summary.recessLift.toFixed(1));
  const out={tag,summary,raw:rec.raw,png:rec.png,source:rec.source,model:rec.model};
  if(save && close)out.plate=await archive(a.png,tag);
  return out;
}

module.exports={probe,measure,masks};
if(require.main===module){
  const [root,dir,variant,...args]=process.argv.slice(2);
  (async()=>{for(const view of args.filter(v=>v!=='--close'))
      await probe(root,dir,variant,view,args.includes('--close'));})()
      .catch(e=>{console.error(e);process.exitCode=1;});
}
