'use strict';
// Preserve the original point on each stroke. Also show why a single
// coarse image cell can miss the mark when its immediate neighbour sees it.
const assert=require('node:assert/strict');
const path=require('node:path');
const {inspect}=require('./host-meter.cjs');
const {load,match}=require('./vessel-meter.cjs');

function positions(frame,width){
  const {rec,raw,display}=frame;
  const s=rec.gate[0]/width;
  assert(s>=1);
  function at(offset){
    const roi={...rec.roi};
    for(const n of [7,9,10,13,15,16])roi[n]=rec.roi[n].map(([x,y])=>[x+offset*s,y]);
    return inspect({...rec,roi},raw,display)['gate'+width];
  }
  return {fixed:at(0),inward:at(-1)};
}

function compareScale(a,b,width){
  match(a.rec,b.rec);
  assert.deepEqual(a.rec.model.fixedMeshes,b.rec.model.fixedMeshes);
  const control=positions(a,width),inlay=positions(b,width);
  return {width,control,inlay};
}

// Move only the display sampling grid. The points on the instrument, camera
// and high-resolution inputs remain fixed. A 1024 px cell is exactly 5 by 5
// source pixels, so this covers every integer shift through one cell.
function phase(frame,width=1024){
  const {rec,raw,display}=frame;
  assert.equal(rec.gate[0],5120);
  const s=rec.gate[0]/width;
  const grid=[],each={7:0,9:0,10:0,13:0,15:0,16:0};
  for(let y=0;y<5;y++){
    const row=[];
    for(let x=0;x<5;x++){
      const origin=[rec.origin[0]+x*s/5,rec.origin[1]-y*s/5];
      const score=inspect({...rec,origin},raw,display)['gate'+width];
      row.push(score.passed);
      for(const [j,test] of Object.entries(score.ticks))each[j]+=Number(test.distinct);
    }
    grid.push(row);
  }
  const total=grid.flat().reduce((a,b)=>a+b,0);
  assert.equal(total,Object.values(each).reduce((a,b)=>a+b,0));
  return {width,grid,each,total,complete:grid.flat().filter(n=>n===6).length};
}

module.exports={positions,compareScale,phase};
if(require.main===module){
  const [root,dirA,dirB,variantA,variantB,view='left',W='1024']=process.argv.slice(2);
  const read=(dir,tag)=>load(path.join(root,dir),'night-'+view+'-'+tag);
  (async()=>{
    const r=compareScale(await read(dirA,variantA),await read(dirB,variantB),Number(W));
    for(const k of ['control','inlay'])for(const q of ['fixed','inward']){
      const row=r[k][q];
      const tiny=Object.values(row.ticks).map(m=>m.C.toFixed(2)+'/'+m.dL.toFixed(1));
      console.log(k,q,row.passed,row.C.toFixed(3),row.dL.toFixed(2),tiny.join(' '));
    }
  })().catch(e=>{console.error(e);process.exitCode=1;});
}
