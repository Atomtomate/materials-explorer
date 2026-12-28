'use strict';
// node scenes/tide_gate/synthesis/collector.cjs PATH_TO_FLUIDS
// Shift the prediction without looking for a hotspot. No conversion to a new frame.
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {load,match,hash}=require('../fluids/vessel-meter.cjs');
const {lab}=require('../fluids/host-meter.cjs');
const {fold}=require('../fluids/fold-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
async function inspect(dir){
  const foldPath=path.join(dir,'pocket','fold.json');
  const predictions=JSON.parse(fs.readFileSync(foldPath,'utf8'));
  const result={prediction:hash(foldPath),views:{}};
  for(const [view,x,y] of [['front',372,372],['left',361,368]]){
    const read=(folder,t)=>load(path.join(dir,folder),'night-'+view+'-'+t);
    const base=await read('draw1','drawn');
    const {size:[w,h],gate,seed,samples,raw}=base.rec;
    assert.deepEqual([[w,h],gate,seed,samples],[[480,608],[5120,2880],1827,24]);
    const file=path.join(dir,'pocket',view+'-return.u8');
    const mask=fs.readFileSync(file);
    const projected=predictions[view].returnClear;
    const pixels=new Map();
    for(let i=0;i<mask.length;i++) if(mask[i]){
      const k=(x-19+Math.floor(i%304/8))+w*(y-14+Math.floor(i/304/8));
      pixels.set(k,(pixels.get(k)||0)+mask[i]);
    }
    const weight=[...pixels.values()].reduce((s,n)=>s+n,0);
    assert.equal(weight/256,projected.area_px);
    // Translate the same footprint to adjacent 1024-wide sample spacings in this crop.
    const windows=[];
    for(const dy of [-5,0,5]) for(const dx of [-5,0,5]){
      const sample=[...pixels].map(([k,n])=>[k+dx+w*dy,n/weight]);
      for(const [i] of sample)assert(i>=0&&i<w*h&&i%w>0&&i%w<w-1);
      windows.push({dx,dy,sample});
    }
    assert.equal(new Set(windows.flatMap(g=>g.sample.map(p=>p[0]))).size,pixels.size*9);
    const values=frame=>windows.map(g=>g.sample.reduce((s,[k,n])=>s+n*Y(frame.rawPixel(k)),0));
    const off=values(base);
    const controls={mask:hash(file),area:projected.area_px,sampledPixels:pixels.size,raw,off,gate,seed,samples};
    const cuts=[4,8,12,16];
    const trials={};
    for(const [folder,kind] of [['fold1','return_cell'],['split1','splitter'],['polish1','polished']]){
      const f=await read(folder,kind);
      match(base.rec,f.rec);
      const measured=fold(dir,base,f);
      const {fixture,cell,control}=measured;
      const [l,t,r,b]=fixture.box;
      const changes=cuts.map(()=>0);
      for(let j=t;j<b;j++)for(let i=l;i<r;i++){
        const p=lab(base.pixel(j*w+i)),q=lab(f.pixel(j*w+i));
        const diff=Math.hypot(...p.map((v,k)=>q[k]-v));
        cuts.forEach((v,k)=>{if(diff>=v)changes[k]++});
      }
      assert.equal(changes[1],fixture.count);
      const on=values(f);
      assert(Math.abs(on[4]-cell.gateY)<1e-10);
      assert(Math.abs(off[4]-control.gateY)<1e-10);
      const diff=on.map((v,i)=>v-off[i]);
      const near=diff.filter((v,i)=>i!==4);
      const gateL=Object.fromEntries([5120,1600,1024].map(n=>[n,cell.gate[n]-control.gate[n]]));
      trials[kind]={raw:f.rec.raw,on,diff,nearestMax:Math.max(...near),gateL,
        fixture:{box:fixture.box,all:fixture.all,changes}};
    }
    result.views[view]={controls,cuts,trials};
  }
  return result;
}
module.exports={inspect};
if(require.main===module)inspect(process.argv[2]).then(r=>console.log(JSON.stringify(r,null,2)))
  .catch(e=>{console.error(e);process.exitCode=1;});
