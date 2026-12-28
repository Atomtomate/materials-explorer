'use strict';
// A test against sub-pixel coverage traced ahead of the actual captures.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {load,match,median,quantile}=require('./vessel-meter.cjs');
const {masks}=require('./pocket-meter.cjs');
const {lab}=require('./host-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];

function windows(root,a,b){
  match(a.rec,b.rec);
  const rec=b.rec,view=rec.view;
  assert.deepEqual(a.rec.model.fixedMeshes,b.rec.model.fixedMeshes);
  const copy={...b.rec.model.fitting};
  delete copy.louvres;
  copy.crownFaces={...copy.crownFaces,Oil:5780};
  assert.deepEqual(copy,a.rec.model.fitting);
  const close=rec.gate[0]===40960;
  assert.deepEqual(rec.size,close?[304,224]:[480,608]);
  const [x,y]=view==='left'?[361,368]:[372,372];
  const n=304*224;
  const coverage=fs.readFileSync(path.join(root,'pocket',view+'-louvre-fine.u8'));
  const model=JSON.parse(fs.readFileSync(path.join(root,'pocket','louvre.json'),'utf8'))[view].fine;
  const {impact}=masks(root,view);
  assert.equal(coverage.length,n*3);
  const totals={};
  function sum(key,count,L0,L1,Y0,Y1){
    const t=totals[key]??={area_px:0,L0:0,L1:0,Y0:0,Y1:0};
    t.area_px+=count/4096;
    t.L0+=count*L0;t.L1+=count*L1;
    t.Y0+=count*Y0;t.Y1+=count*Y1;
  }
  for(let k=0;k<n;k++){
    const u=Math.floor((k%304)/8),v=Math.floor(k/304/8);
    const i=close?k:x-19+u+(y-14+v)*480;
    const weights=[coverage[k],coverage[k+n],coverage[k+2*n]];
    const [blocked,left,right]=weights;
    const inOil=impact[k]>=1.12 && impact[k]<1.26;
    if(!inOil && impact[k]>=1 && !(blocked+left+right))continue;
    const values=[lab(a.pixel(i))[0],lab(b.pixel(i))[0],Y(a.rawPixel(i)),Y(b.rawPixel(i))];
    for(const [j,key] of ['blocked','left','right'].entries())
      if(weights[j])sum(key,weights[j],...values);
    if(left+right)sum('through',left+right,...values);
    if(inOil)sum('oil',64,...values);
    if(impact[k]>=1/1.46945 && impact[k]<.90)sum('band',64,...values);
    if(impact[k]<.35)sum('centre',64,...values);
  }
  for(const [key,t] of Object.entries(totals)){
    if(key in model)assert(Math.abs(t.area_px-model[key].area_px)<1.e-6);
    for(const k of ['L0','L1','Y0','Y1'])t[k]/=4096*t.area_px;
    t.dL=t.L1-t.L0;t.dY=t.Y1-t.Y0;
  }
  if(!close){
    // Check an 80 mm length around the ports through the central 80% of
    // the bore. Include the small bubbles, leave out the scale and the heel.
    const {centre:[cx,cy],axis,halfWidth}=rec.roi.Oil;
    const delta=[];
    for(let i=0;i<80;i++){
      const row=[];
      for(let j=Math.ceil(-.8*halfWidth);j<=.8*halfWidth;j++){
        const id=Math.floor(cx+j)+480*Math.floor(cy+(32+i)*(cy-axis[1])/10);
        row.push(Math.abs(lab(a.pixel(id))[0]-lab(b.pixel(id))[0]));
      }
      delta.push(row);
    }
    const all=delta.flat();
    totals.background={samples:all.length,median:median(all),p95:quantile(all,.95),
      atLeast5:all.filter(v=>v>=5).length,
      largestRowShare:Math.max(...delta.map(r=>r.filter(d=>d>=5).length/r.length))};
  }
  return totals;
}
module.exports={windows};
if(require.main===module){
  const [root,dirA,dirB,view='front',mode]=process.argv.slice(2);
  const read=(dir,tag)=>load(path.join(root,dir),'night-'+view+'-'+tag+(mode==='--close'?'-close':''));
  (async()=>{
    const r=windows(root,await read(dirA,'vessel'),await read(dirB,'louvre'));
    for(const [k,v] of Object.entries(r))
      console.log(k,...Object.values(v).map(s=>s.toFixed(3)));
  })().catch(e=>{console.error(e);process.exitCode=1;});
}
