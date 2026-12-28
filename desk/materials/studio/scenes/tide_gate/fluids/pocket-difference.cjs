'use strict';
// A registered optical change, evaluated on original pixel centres before
// any reduction. Compare an insert with its recesses filled to the actual insert.
const path=require('node:path');
const assert=require('node:assert/strict');
const {lab}=require('./host-meter.cjs');
const {load,match,mean,quantile}=require('./vessel-meter.cjs');
const {masks}=require('./pocket-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];

function difference(root,a,b){
  match(a.rec,b.rec);
  const rec=b.rec;
  assert.equal(rec.gate[0],40960);
  assert.deepEqual(a.rec.model.fixedMeshes,b.rec.model.fixedMeshes);
  const [w,h]=rec.size;
  const {theta,direct,z}=masks(root,rec.view);
  const change=[],points=[];
  let total=0,x=0,y=0;
  for(let i=0;i<w*h;i++){
    if(!direct[i])continue;
    const d=((theta[i]-18)/7.5)**2+(((z[i]-1278)/213-1/3)/.047)**2;
    if(d>1.5)continue;
    const delta=lab(b.pixel(i))[0]-lab(a.pixel(i))[0];
    const dY=Y(b.rawPixel(i))-Y(a.rawPixel(i));
    if(d<.3)change.push([delta,dY]);
    // Moment ellipse of the difference above a fixed 5 L* threshold.
    if(delta>=5){
      const u=i%w+.5,v=Math.floor(i/w)+.5;
      x+=u*delta;y+=v*delta;total+=delta;
      points.push([u,v,delta]);
    }
  }
  assert(change.length>0);
  const core={dL:mean(change.map(q=>q[0])),dY:mean(change.map(q=>q[1])),
    dLp95:quantile(change.map(q=>q[0]),.95)};
  if(!total)return {core,changed:0};
  x/=total;y/=total;
  let xx=0,yy=0,xy=0;
  for(const [u,v,delta] of points){
    xx+=delta*(u-x)**2;yy+=delta*(v-y)**2;xy+=delta*(u-x)*(v-y);
  }
  const d=Math.hypot(xx-yy,2*xy),ratio=Math.sqrt((xx+yy+d)/(xx+yy-d));
  const [cx,cy]=rec.roi.aim;
  const centre=[cx+(x-w/2)/8,cy+(y-h/2)/8];
  // Measure the exact gate pixel that contains the optical centroid, in
  // display-linear RGB, accounting for the frozen image origin and phase.
  const atGate={};
  for(const width of [40960,5120,1600,1024]){
    const [l,bottom]=rec.origin,top=rec.gate[1]-bottom-h;
    const s=rec.gate[0]/width;
    const u=(Math.floor((x+l)/s)+.5)*s-l;
    const v=(Math.floor((y+top)/s)+.5)*s-top;
    const sample=frame=>lab(frame.display(u,v,s/2,s/2))[0];
    atGate[width]=sample(b)-sample(a);
  }
  return {core,centroidIn5120Crop:centre,changed:points.length,
    area_px5120:points.length/64,axisRatio:ratio,atGate};
}

module.exports={difference};
if(require.main===module){
  const [root,dirA,dirB,variantA,variantB,view='front']=process.argv.slice(2);
  const read=(dir,tag)=>load(path.join(root,dir),'night-'+view+'-'+tag+'-close');
  (async()=>console.log(JSON.stringify(difference(root,await read(dirA,variantA),
      await read(dirB,variantB)),null,2)))().catch(e=>{console.error(e);process.exitCode=1;});
}
