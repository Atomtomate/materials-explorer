'use strict';
// A display-space check on a frozen 18× camera. A bright local excursion
// need not be a defect. It can be a groove, a highlight or residual noise.
const {resolve}=require('./brass.cjs');
const {hash}=require('./source.cjs');
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const sharp=require('node:module').createRequire(path.join(process.cwd(),'composer/package.json'))('sharp');
sharp.concurrency(1);
const saved=process.argv.includes('--saved');
const dayOnly=process.argv.includes('--day');
const fields={middle:[397,468,279,280],rim:[1015,672,152,244]};
const limit=16;
const fmt=x=>+x.toFixed(3);
const percent=(n,N)=>fmt(100*n/N);

async function read(id){
  const filename=resolve(id,saved),bytes=fs.readFileSync(filename);
  if(!saved){
    const log=JSON.parse(fs.readFileSync(filename.slice(0,-4)+'.json','utf8'));
    assert.equal(hash(bytes),log.pngSHA256);
    assert.deepEqual(log.rect,[1433,351,80,60]);
    assert(log.seed===23&&log.samples===56&&log.factor===18);
  }
  const {data,info:{width,height,channels}}=await sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([width,height,channels],[1440,1080,3]);
  const Y=(x,y)=>{
    const i=3*(y*width+x);
    return .2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
  };
  return (x,y)=>Y(x,y)-.25*(Y(x-3,y)+Y(x+3,y)+Y(x,y-3)+Y(x,y+3));
}

function patch(at,[L,T,W,H]){
  const values=[],bright=[];
  for(let y=T;y<T+H;y++)for(let x=L;x<L+W;x++){
    const r=at(x,y);
    values.push(Math.abs(r));
    if(r>limit)bright.push([x,y]);
  }
  values.sort((a,b)=>a-b);
  const p=q=>fmt(values[Math.floor(q*values.length)]);
  // Include neighbours outside the test rectangle so the crop does not
  // split a convincing streak into isolated edge pixels.
  const isolated=bright.filter(([x,y])=>{
    for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++){
      if((i||j)&&at(x+i,y+j)>limit)return false;
    }
    return true;
  });
  return {bright,summary:{p95:p(.95),p99:p(.99),bright:bright.length,n:values.length,
          single:isolated.length,percent:percent(bright.length,values.length)}};
}

function correspondence(from,to){
  if(!from.length)return null;
  function nearby(x,y){
    for(let i=-1;i<=1;i++)for(let j=-1;j<=1;j++)if(to(x+i,y+j)>limit)return true;
    return false;
  }
  const compare=dx=>percent(from.filter(([x,y])=>nearby(x+dx,y)).length,from.length);
  const neighbours=[-18,-12,12,18].map(compare);
  return {same:compare(0),meanShifted:fmt(neighbours.reduce((p,x)=>p+x,0)/4)};
}

async function main(){
  console.log(saved?'Saved WebPs':'Native PNGs','· positive local residual >',limit,'Y′');
  for(const name of ['fitting','dressed']){
    const day=await read('dawn-flare-'+name);
    const night=dayOnly?null:await read('night-flare-'+name);
    for(const [field,rect] of Object.entries(fields)){
      const am=patch(day,rect);
      const result={dawn:am.summary};
      if(night){
        result.night=patch(night,rect).summary;
        result.repeated=correspondence(am.bright,night);
      }
      console.log(name,field,JSON.stringify(result));
    }
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
