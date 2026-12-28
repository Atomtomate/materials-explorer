'use strict';
// A scale check on the viewed object. All offsets are measured on the
// *nominal* bell, then projected into the same places on both pictures.
// Do not interpret these values as BRDF or laboratory roughness readings.
const path=require('node:path');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(path.join(process.cwd(),'composer/package.json'))('sharp');
const {point,resolve}=require('./brass.cjs');
sharp.concurrency(1);
const toRad=a=>a*Math.PI/180;
const median=a=>a.sort((x,y)=>x-y)[Math.floor(a.length/2)];
const round=x=>Number(x.toFixed(3));
const gauge=[[7.5,46.6],[11,45.21],[15,43.98],[19,42.38],[22.5,40.44],[25.5,38.04]];

function read(data,w,h,x,y){
  const u=Math.floor(x-.5),v=Math.floor(y-.5);
  assert(u>=0&&v>=0&&u+1<w&&v+1<h);
  const a=x-u-.5,b=y-v-.5;
  const L=i=>.2126*data[i]+.7152*data[i+1]+.0722*data[i+2];
  const k=3*(u+w*v),p=k+3*w;
  return (1-b)*((1-a)*L(k)+a*L(k+3))+b*((1-a)*L(p)+a*L(p+3));
}

function patch(sample,halfStep){
  // The straight part of each chord lies well inside its own station.
  // The zero-second-difference response removes any constant or linear
  // slope in the sampled signal. Report the median magnitude, in Y′.
  const along=[],across=[];
  const samples=197;
  for(let i=1;i<=3;i++){
    const [z,r]=gauge[i], [Z,R]=gauge[i+1];
    const ds=Math.hypot(Z-z,R-r);
    const dz=(Z-z)*halfStep/ds, dr=(R-r)*halfStep/ds;
    for(let j=0;j<20;j++){
      const t=.23+(j+.5)*.54/20;
      const h=z+(Z-z)*t, radius=r+(R-r)*t;
      for(let k=0;k<samples;k++){
        const a=toRad(1+(k+.5)*52/samples);
        const mid=sample(h,radius,a);
        const delta=(x,y)=>Math.abs(mid-.5*(x+y));
        along.push(delta(sample(h,radius,a-halfStep/radius),sample(h,radius,a+halfStep/radius)));
        across.push(delta(sample(h-dz,radius-dr,a),sample(h+dz,radius+dr,a)));
      }
    }
  }
  const u=median(along),v=median(across);
  return {mm:halfStep,n:along.length,along:round(u),across:round(v),ratio:round(v/u)};
}

async function measure(name,width=0,saved=false){
  assert(/^[a-z0-9-]+-(part|flare)-[a-z]+$/.test(name));
  const large=name.includes('-flare-');
  const gate=large?[1433,351,18]:[1336,266,6];
  const [W,H]=large?[1440,1080]:[1608,1140];
  const file=resolve(name,saved);
  const bytes=fs.readFileSync(file);
  if(!saved){
    const record=JSON.parse(fs.readFileSync(file.slice(0,-4)+'.json','utf8'));
    assert.equal(record.pngSHA256,createHash('sha256').update(bytes).digest('hex'));
    assert.deepEqual([...record.rect.slice(0,2),record.factor],gate);
  }
  let im=sharp(bytes);
  const md=await im.metadata();
  assert.equal(md.width,W); assert.equal(md.height,H);
  if(width)im=im.resize(width);
  const {data,info:{width:w,height:h,channels}}=await im.removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(channels,3);
  const projected=(z,r,a)=>{
    const [x,y]=point(z,r,a,gate);
    return read(data,w,h,x*w/W,y*h/H);
  };
  return [large ? .095 : .21,.46,.78].map(s=>patch(projected,s));
}

module.exports={measure};
if(require.main===module)(async()=>{
  const flags=process.argv.slice(2);
  const names=flags.filter(n=>!n.startsWith('--'));
  const saved=flags.includes('--saved');
  if(!names.length)names.push('dawn-part-opal','dawn-part-plain','dawn-part-cut');
  console.log(saved?'Published WebPs':'Native PNGs','· along, across, ratio · displayed Y′');
  for(const name of names)for(const w of flags.includes('--sizes')?[0,894,390]:[0]){
    const results=await measure(name,w,saved);
    console.log(w||'native',name,...results.map(r=>r.mm+'mm '+[r.along,r.across,r.ratio].join('/')));
  }
})().catch(err=>{console.error(err);process.exitCode=1;});
