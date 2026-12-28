'use strict';
// A separate test of a *reflected* work-lamp image on the oil-air boundary.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {lab}=require('./host-meter.cjs');
const {load,match}=require('./vessel-meter.cjs');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];

function fold(root,a,b){
  match(a.rec,b.rec);
  const rec=b.rec;
  assert.deepEqual(a.rec.model.fixedMeshes,b.rec.model.fixedMeshes);
  const view=rec.view;
  const folder=path.join(root,'pocket');
  const weights=fs.readFileSync(path.join(folder,view+'-return.u8'));
  const {centroid_px:[cx,cy],area_px}=JSON.parse(fs.readFileSync(path.join(folder,'fold.json'),'utf8'))[view].returnClear;
  const [x,y]=view==='left'?[361,368]:[372,372];
  const [w,h]=rec.size;
  const scale=rec.gate[0]/5120;
  assert.equal(weights.length,304*224);
  assert.deepEqual([w,h],scale===8?[304,224]:[480,608]);
  assert(Math.abs(weights.reduce((s,n)=>s+n,0)/256-area_px)<1e-8);
  const px=i=>scale===8?i:Math.floor(i%304/8)+x-19+(Math.floor(i/304/8)+y-14)*w;
  function one(f){
    let gateY=0,gateL=0,peakY=0;
    for(let i=0;i<weights.length;i++){
      if(!weights[i])continue;
      const weight=weights[i]/(256*area_px);
      const value=Y(f.rawPixel(px(i)));
      gateY+=weight*value;
      gateL+=weight*lab(f.pixel(px(i)))[0];
      peakY=Math.max(peakY,value);
    }
    const X=scale===8?(cx-x)*8+w/2:cx,Y0=scale===8?(cy-y)*8+h/2:cy;
    const window=[X,Y0,2.25*scale,2.75*scale];
    const gate={};
    const [l,bottom]=rec.origin,top=rec.gate[1]-bottom-h;
    for(const width of [5120,1600,1024]){
      const s=rec.gate[0]/width;
      const u=(Math.floor((X+l)/s)+.5)*s-l;
      const v=(Math.floor((Y0+top)/s)+.5)*s-top;
      gate[width]=lab(f.display(u,v,s/2,s/2))[0];
    }
    return {gateY,gateL,peakY,windowY:Y(f.raw(...window)),windowL:lab(f.display(...window))[0],gate};
  }
  const control=one(a),cell=one(b);
  let fixture;
  if(scale===1){
    // Fixed patch from the scale edge to just short of the oil axis, around
    // the mirror height. The main pocket and its glint lie outside the box.
    const {centre:[x,y],halfWidth,axis}=rec.roi.Oil;
    const py=(y-axis[1])/10;
    const box=[Math.round(rec.roi['7'][1][0]),Math.round(y+72*py),
               Math.round(x-.20*halfWidth),Math.round(y+98*py)];
    let count=0,all=0,dL=0;
    for(let i=box[0];i<box[2];i++)for(let j=box[1];j<box[3];j++){
      const base=lab(a.pixel(j*w+i)),test=lab(b.pixel(j*w+i));
      const diff=base.map((v,k)=>v-test[k]);
      if(Math.hypot(...diff)>=8)count++;
      dL+=Math.abs(diff[0]);
      all++;
    }
    fixture={box,count,all,changedFraction:count/all,meanAbsL:dL/all};
  }
  // Search a fixed small neighbourhood independently of the ideal mask.
  // A pair of bright pixels elsewhere in the bubble cannot count.
  const found=[];
  for(let i=0;i<w*h;i++){
    const u=(i%w+.5)/scale+(scale===8?x-19:0),v=(Math.floor(i/w)+.5)/scale+(scale===8?y-14:0);
    if(Math.abs(u-cx)>2.25 || Math.abs(v-cy)>2.75)continue;
    const dL=lab(b.pixel(i))[0]-lab(a.pixel(i))[0];
    const dY=Y(b.rawPixel(i))-Y(a.rawPixel(i));
    if(dL>=10 && dY>=.1)found.push({u,v,dL});
  }
  const detected={area_px:found.length/scale**2};
  if(found.length){
    const total=found.reduce((s,p)=>s+p.dL,0);
    const at=k=>found.reduce((s,p)=>s+p[k]*p.dL,0)/total;
    const u=at('u'),v=at('v');
    detected.centroid=[u,v];
    detected.error_px=Math.hypot(u-cx,v-cy);
    detected.span_px=['u','v'].map(k=>Math.max(...found.map(p=>p[k]))-
      Math.min(...found.map(p=>p[k]))+1/scale);
  }
  return {control,cell,detected,fixture,windowLift:cell.windowL-control.windowL,
          gateLift:cell.gateL-control.gateL,gateYRatio:cell.gateY/control.gateY};
}

module.exports={fold};
if(require.main===module){
  const [root,dirA,dirB,view,...opts]=process.argv.slice(2);
  const read=(dir,tag)=>load(path.join(root,dir),'night-'+view+'-'+tag+(opts.includes('--close')?'-close':''));
  const variant=opts.includes('--polished')?'polished':opts.includes('--splitter')?'splitter':'return_cell';
  (async()=>console.log(JSON.stringify(fold(root,await read(dirA,'drawn'),
      await read(dirB,variant)),null,2)))()
      .catch(e=>{console.error(e);process.exitCode=1;});
}
