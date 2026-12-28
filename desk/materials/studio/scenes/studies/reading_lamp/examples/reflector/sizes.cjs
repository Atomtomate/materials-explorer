'use strict';
// A single registration for room, whole lamp and head. Compare real
// rendered gates independently. Never derive them by upscaling one plate.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(path.join(process.cwd(),'composer/package.json'))('sharp');
const {hash}=require('./source.cjs');
const {read,resolve}=require('./brass.cjs');
const pages=require('./data.js');
const scratch=path.resolve(__dirname,'../../../../../.work/study-reading_lamp/reflector/sizes');
sharp.concurrency(1);
const fix=x=>+x.toFixed(2);
const gates={
  part:[[1336,266,6],[894,560,390,360,240]],
  whole:[[1234,222,2],[560,390,360,240]],
  reading:[[0,0,1],[894,560,390,360,240]],
  flare:[null,[894,390]],bulb:[null,[894,390]],under:[null,[560,360]]
};

// Measure the same physical areas on the 18× glass as in readings.cjs.
// The centre follows the separate 108 × 100 native sensor in parts/meter.py.
// A reduced width still integrates over those areas. Only a native plate
// has an unambiguous threshold count. Keep it separate from interpolated data.
function cover({data,info:{width:w,height:h}}){
  const sx=w/1476,sy=h/1080;
  const pixel=(x,y)=>{
    const i=3*(y*w+x);
    return .2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
  };
  const cell=(x,y,W,H)=>{
    let sum=0;
    for(let i=0;i<W;i++)for(let j=0;j<H;j++){
      const tx=(x+i+.5)*sx-.5,ty=(y+j+.5)*sy-.5;
      const p=Math.floor(tx),q=Math.floor(ty);
      assert(p>=0&&q>=0&&p<w-1&&q<h-1);
      const u=tx-p,v=ty-q;
      sum+=(1-v)*((1-u)*pixel(p,q)+u*pixel(p+1,q))
               +v*((1-u)*pixel(p,q+1)+u*pixel(p+1,q+1));
    }
    return sum/(W*H);
  };
  const areas=(x,y,W,H)=>cell(3*x-432,3*y-2106,3*W,3*H);
  const span=s=>fix(Math.max(...s)-Math.min(...s));
  const result={centre:fix(cell(1169,496,108,100)),
    down:span([858,869,883,897,911,925].map(y=>areas(532,y,24,8))),
    across:span([487,517,547,577,607].map(x=>areas(x-8,880,16,10)))};
  return result;
}

function limits({data,info:{width:w}},view){
  const box={whole:[382,377,12,11],part:[534,867,36,34],bulb:[1169,496,108,100]}[view];
  if(!box||w!==pages.views[view][1])return {};
  const [left,top,W,H]=box,counts=[0,0,0];
  let at254=0;
  for(let y=top;y<top+H;y++)for(let x=left;x<left+W;x++){
    const i=3*(y*w+x);
    if(.2126*data[i]+.7152*data[i+1]+.0722*data[i+2]>=254)at254++;
    for(let c=0;c<3;c++)if(data[i+c]===255)counts[c]++;
  }
  return {at254,red255:counts[0],green255:counts[1],blue255:counts[2]};
}

function sample(pixels,view){
  if(view==='bulb')return cover(pixels);
  const offset=view==='flare'?[1433,351,18]:gates[view][0];
  if(!offset)return {};
  const {data,info:{width:w,height:h}}=pixels;
  const [x0,y0,factor]=offset;
  const [,W,H]=pages.views[view];
  const sx=w*factor/(W*6),sy=h*factor/(H*6);
  function rgb(x,y){
    x=x*sx+(1336-x0)*sx*6-.5;
    y=y*sy+(266-y0)*sy*6-.5;
    const i=Math.floor(x),j=Math.floor(y);
    assert(i>=0&&j>=0&&i<w-1&&j<h-1);
    const a=3*(j*w+i),b=a+w*3;
    const u=x-i,v=y-j;
    return [0,1,2].map(n=>(1-v)*(data[a+n]*(1-u)+data[a+n+3]*u)
        +v*(data[b+n]*(1-u)+data[b+n+3]*u));
  }
  // The area is fixed in the original head crop, including at a reduced
  // width. Values have already been filtered to that width by sharp.
  const patch=(x,y)=>{
    let sum=0;
    for(let i=0;i<36;i++)for(let j=0;j<20;j++){
      const [r,g,b]=rgb(x+i-17.5,y+j-9.5);
      sum+=.2126*r+.7152*g+.0722*b;
    }
    return sum/(36*20);
  };
  // Check for a dark interruption between two bright areas on the same
  // window. Sixteen consecutive tiles from the independent room review.
  const window=Array.from({length:16},(_,i)=>{
    let sum=0;
    for(let j=0;j<8;j++)for(let k=0;k<12;k++){
      const [r,g,b]=rgb(824.5+k,684.5+8*i+j);
      sum+=.2126*r+.7152*g+.0722*b;
    }
    return sum/96;
  });
  const drops=window.map((value,i)=>{
    const earlier=Math.max(...window.slice(0,i+1));
    const later=Math.max(...window.slice(i));
    return Math.min(earlier,later)-value;
  });
  const valley=fix(Math.max(...drops));
  if(view==='flare')return {valley};
  const arc=read({sample:rgb,w:sx*1608});
  const gap=patch(544,890)-.5*(patch(371,860)+patch(720,940));
  const result={glassVsLiner:fix(gap),mean:fix(arc.metrics.mean)};
  // Avoid estimating eight periods if the metal is very small.
  if(900*sx>=64)result.ripple=fix(arc.metrics.order24);
  if(8*sy>=1)result.valley=valley;
  return result;
}

async function make(stem,view,width,native){
  assert(/^[a-z0-9-]+$/.test(stem));
  const src=resolve(stem,!native);
  const bytes=fs.readFileSync(src);
  const [,w,h]=pages.views[view];
  let gateHash;
  if(native){
    const log=JSON.parse(fs.readFileSync(src.slice(0,-4)+'.json','utf8'));
    assert.equal(hash(bytes),log.pngSHA256);
    assert.equal(log.width,w);assert.equal(log.height,h);
    const offset=gates[view][0];
    if(offset&&log.rect)assert.deepEqual([...log.rect.slice(0,2),log.factor],offset);
    if(offset&&!log.rect)assert(stem.endsWith('-revised'));
    assert(log.registration.maxErrorPx<=.01);
    gateHash=hash(JSON.stringify([log.registration,log.fixture,log.settings,log.seed,log.samples]));
  }
  let source=sharp(bytes);
  const md=await source.metadata();
  assert.equal(md.width,w);assert.equal(md.height,h);
  if(width)source=source.resize(width);
  const pixels=await source.removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(pixels.info.channels,3);
  return {pixels,stats:{...sample(pixels,view),...limits(pixels,view)},gateHash};
}

async function pair(a,b,native,dump){
  const view=a.split('-').at(-2);
  assert.equal(view,b.split('-').at(-2));
  assert(Object.hasOwn(gates,view));
  const sizes=gates[view][1];
  for(const size of [0,...sizes]){
    const x=await make(a,view,size,native);
    const y=await make(b,view,size,native);
    assert.equal(x.gateHash,y.gateHash,'Mismatched gates, settings or light');
    const {width:w,height:h}=x.pixels.info;
    if(Object.keys(x.stats).length){
      const names=Object.keys(x.stats);
      const values=names.map(k=>k+' '+x.stats[k]+' → '+y.stats[k]);
      console.log(a,b,w,values.join(', '));
    }
    if(!size||!dump)continue;
    const gap=5;
    const options={width:w,height:h,channels:3};
    const side=(frame,left)=>({input:frame.pixels.data,raw:options,top:0,left});
    const label=a+'-to-'+b.split('-').at(-1)+'-'+w+(native?'-native':'');
    const dest=path.join(scratch,label+'.png');
    await sharp({create:{width:w*2+gap,height:h,channels:3,background:'#131921'}})
      .composite([side(x,0),side(y,w+gap)]).png().toFile(dest);
  }
}

async function main(){
  const flags=process.argv.slice(2);
  const ids=flags.filter(n=>!n.startsWith('--'));
  const native=flags.includes('--png');
  const write=flags.includes('--write');
  const comparisons=pages.tests.find(t=>t.id==='result');
  if(write)fs.mkdirSync(scratch,{recursive:true});
  console.log(native?'Original PNGs':'Saved WebPs','· displayed Y′ at each complete frame width');
  if(ids.length){
    assert.equal(ids.length,2,'Use two stems from one view');
    await pair(ids[0],ids[1],native,write);
  }else{
    assert(comparisons,'Select two plates');
    for(const entry of comparisons.records)await pair(entry.left,entry.right,native,write);
  }
  if(write)console.log('Size comparisons saved under .work/study-reading_lamp/reflector/sizes.');
}
module.exports={make,gates};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
