'use strict';
// node scenes/tide_gate/synthesis/tiles.cjs PATH_TO_SPIRE
// Validate the six targeted patches against an area sample of the same plane.
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {round}=require('./groups.cjs');
const {hash,frame,json,windows}=require('../sky/followup/measure.cjs');
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const luma=rgb=>rgb[0]*.2126+rgb[1]*.7152+rgb[2]*.0722;
const names=['clear','base','ledge','plug'];
const toPair=fn=>Object.fromEntries(names.map(k=>[k,fn(k)]));
function inspect(dir){
  const folder=path.join(dir,'frames'),model=path.join(dir,'analysis','optics.json');
  const shots=toPair(k=>frame(folder,'meter-'+k));
  const held=shots.clear.rec;
  assert.deepEqual(held.camera,{at:[0,5,6],direction:[0,0,-1],span:32});
  assert.deepEqual(held.size,[384,192]);
  assert.deepEqual([held.samples,held.maxBounces,held.volumeBounces,held.backdrop,held.natural.azimuth],[128,0,0,'black',22.5]);
  assert.deepEqual(names.map(k=>shots[k].rec.field.volumes),[0,23,42,24]);
  for(const {rec} of Object.values(shots)){
    for(const key of Object.keys(held)){
      if(!['field','tag','studySource','files','startDelay','renderSeconds'].includes(key))assert.deepEqual(rec[key],held[key],key);
    }
    for(const [file,expected] of Object.entries(rec.studySource)){
      const local=path.resolve(__dirname,'../sky/followup',file);
      assert.equal(hash(fs.existsSync(local)?local:path.resolve(__dirname,'../sky',file)),expected,file);
    }
  }
  const natural=held.natural;
  const expected=natural.energy*luma(natural.colour)*Math.sin(natural.elevation*Math.PI/180)/Math.PI;
  const raw=toPair(k=>{
    const planes=shots[k].passes.combined;
    return Float64Array.from(planes[0],(_,index)=>luma(planes.map(p=>p[index])));
  });
  const val=(k,box)=>{
    let sum=0;
    for(let i=box[1];i<box[3];i++)for(let j=box[0];j<box[2];j++)sum+=raw[k][384*i+j];
    return sum/((box[3]-box[1])*(box[2]-box[0]));
  };
  const measure=box=>{
    const clearY=val('clear',box);
    assert(clearY>0);
    return {clearY,base:val('base',box)/clearY,plug:val('plug',box)/clearY,ledge:val('ledge',box)/clearY};
  };
  const sites={};
  for(const [key,{mean:prediction,xyz}] of Object.entries(json(model).validation)){
    const [x,y,z]=xyz,b=windows[key];
    // Projection of the reported centre back into the overhead sensor.
    assert(Math.abs(192+12*x-(b[0]+b[2])/2)<1e-6);
    assert(Math.abs(156-12*y-(b[1]+b[3])/2)<1e-6);
    assert.equal(z,key==='slot'?1.02:0);
    sites[key]={xyz,prediction,...measure(b)};
    for(const k of names)assert(Math.abs(val(k,b)-shots[k].readings.combined[key].Y)<1e-8);
  }
  const cover=[];
  function area(cell,dx=0,dy=0){
    // Whole 32 × 16 m field. Trim one cell next to the elevated square
    // and the frame edge to exclude reconstruction across their boundaries.
    const cells=[];
    for(let y=cell+dy;y+cell<=192-cell;y+=cell)for(let x=cell+dx;x+cell<=384-cell;x+=cell){
      if(x+cell>177-cell&&x<183+cell&&y+cell>159-cell&&y<165+cell)continue;
      cells.push(measure([x,y,x+cell,y+cell]));
    }
    const avg=k=>mean(cells.map(c=>c[k]));
    const summarize=k=>({mean:avg(k),underHalf:cells.filter(c=>c[k]<.5).length,over99:cells.filter(c=>c[k]>.99).length});
    const clearError=Math.max(...cells.map(c=>Math.abs(c.clearY/expected-1)));
    const half=key=>cells.filter(c=>c.base>=.5&&c[key]<.5).length;
    return {cell,dx,dy,count:cells.length,clearError,base:summarize('base'),ledge:summarize('ledge'),plug:summarize('plug'),
      belowHalfOnFilling:half('plug'),drop:1-avg('plug')/avg('base')};
  }
  for(const width of [6,12]){
    for(const dx of [0,width/2])for(const dy of [0,width/2])cover.push(area(width,dx,dy));
  }
  const output={receipts:toPair(k=>hash(path.join(folder,shots[k].rec.tag+'.json'))),model:hash(model),expected,sites,cover};
  return JSON.parse(JSON.stringify(output,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect};
