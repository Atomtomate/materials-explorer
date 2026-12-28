'use strict';
// A registered change at the predicted end-face and side-reflector regions.
// This estimates visible impact. It cannot isolate arbitrary secondary paths.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {lab}=require('./host-meter.cjs');
const {load,match,mean,quantile}=require('./vessel-meter.cjs');
const {masks}=require('./pocket-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];

function rim(root,a,b){
  match(a.rec,b.rec);
  const rec=b.rec;
  assert.deepEqual(a.rec.model.fixedMeshes,b.rec.model.fixedMeshes);
  const view=rec.view;
  assert(['front','left'].includes(view));
  assert.deepEqual(rec.size,[480,608]);
  assert.deepEqual(rec.gate,[5120,2880]);
  const {impact}=masks(root,view);
  const read=k=>fs.readFileSync(path.join(root,'pocket',view+'-'+k+'.u8'));
  const heel=read('heel'),wing=read('wing'),formed=read('wing-dense');
  assert.equal(formed.length,impact.length);
  assert.equal(heel.length,impact.length);
  assert.equal(wing.length,impact.length);
  const [x,y]=view==='left'?[361,368]:[372,372];
  const bins={};
  function add(name,v){(bins[name]??=[]).push(v);}
  for(let k=0;k<impact.length;k++){
    const u=Math.floor((k%304)/8),v=Math.floor(k/304/8);
    const i=x-19+u+(y-14+v)*480;
    const value=frame=>[Y(frame.rawPixel(i)),lab(frame.pixel(i))[0]];
    const [ya,la]=value(a),[yb,lb]=value(b);
    const row={ya,la,yb,lb,dY:yb-ya,dL:lb-la};
    const t=impact[k];
    if(t>=1.12 && t<1.26)add('surround',row);
    if(t<1/1.46945 || t>=.90)continue;
    add('band',row);
    if(heel[k]){
      add('seal',row);
      add(heel[k]===1?'direct':'guided',row);
    }
    if(wing[k]){
      add('wing',row);
      add(wing[k]===1?'ruleSide':'staySide',row);
    }
    if(formed[k])add('formed',row);
    if(!wing[k] && !heel[k])add('unassigned',row);
  }
  const out={};
  for(const [name,v] of Object.entries(bins)){
    const row=out[name]={area_px:v.length/64};
    for(const k of ['ya','la','yb','lb','dY','dL'])row[k]=mean(v.map(r=>r[k]));
    row.p90=quantile(v.map(r=>r.dL),.9);
  }
  return out;
}

// Count pixels in a small print that still show local fill. A pixel belongs
// to the pocket if at least half of its area is covered by the ideal image of
// the gas. Use all 25 offsets of the scale test and preserve the original.
function support(root,a,b,width){
  match(a.rec,b.rec);
  const {view,gate,origin,size}=a.rec;
  assert.equal(gate[0],5120);
  const s=gate[0]/width;
  const {impact}=masks(root,view);
  const [x,y]=view==='left'?[361,368]:[372,372];
  const left=origin[0],top=gate[1]-origin[1]-size[1];
  const pixels=[];
  for(let k=0;k<impact.length;k++)if(impact[k]<1){
    pixels.push([x-19+(k%304+.5)/8,y-14+(Math.floor(k/304)+.5)/8]);
  }
  const records=[];
  for(let j=0;j<5;j++)for(let i=0;i<5;i++){
    const ox=left+i*s/5,oy=top+j*s/5;
    const bins=new Map();
    for(const [u,v] of pixels){
      const code=Math.floor((u+ox)/s)+width*Math.floor((v+oy)/s);
      bins.set(code,(bins.get(code)||0)+1);
    }
    let up=0,n=0,delta=0,peak=-Infinity;
    for(const [code,amount] of bins){
      if(amount<32*s*s)continue;
      const px=(code%width+.5)*s-ox,py=(Math.floor(code/width)+.5)*s-oy;
      const L=f=>lab(f.display(px,py,s/2,s/2))[0];
      const d=L(b)-L(a);
      delta+=d;
      up+=Number(d>=5);
      peak=Math.max(d,peak);
      n++;
    }
    assert(n>0);
    records.push({up,n,peak,mean:delta/n});
  }
  const counts=records.map(t=>t.up);
  return {width,original:records[0],counts,median:quantile(counts,.5),
          medianPeak:quantile(records.map(t=>t.peak),.5)};
}

module.exports={rim,support};
if(require.main===module){
  const [root,dirA,dirB,variantA,variantB,view='front']=process.argv.slice(2);
  const read=(dir,tag)=>load(path.join(root,dir),'night-'+view+'-'+tag);
  (async()=>{
    const r=rim(root,await read(dirA,variantA),await read(dirB,variantB));
    for(const [k,v] of Object.entries(r))console.log(k,...[v.area_px,v.ya,v.yb,v.la,v.lb,v.dL,v.p90].map(t=>t.toFixed(3)));
  })().catch(e=>{console.error(e);process.exitCode=1;});
}
