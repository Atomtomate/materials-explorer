'use strict';
// Consume uncompressed float RGBA without the print's denoiser or AgX view.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');
const {read}=require('../../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const lock=require('./lock.json');
const defaultRoot='D:/Constellate-render-cache/TideGate/signal/globe-3';
const digest=file=>crypto.createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const diff=(a,b)=>a.map((v,k)=>v-b[k]);
const luma=([r,g,b])=>.2126*r+.7152*g+.0722*b;
const round=(_,v)=>typeof v==='number'? +v.toFixed(7):v;
function quantile(a,p) {
  const b=a.slice().sort((x,y)=>x-y);
  return b[Math.floor((b.length-1)*p)];
}
function circle(x,y,r) {
  const a=[];
  for(let i=Math.floor(x-r);i<=x+r;i++) for(let j=Math.floor(y-r);j<=y+r;j++) {
    if((i+.5-x)**2+(j+.5-y)**2<r*r) a.push([i,j]);
  }
  return a;
}
function isInside(box,[i,j]) {
  const [x,y,w,h]=box;
  return i>=x&&j>=y&&i<x+w&&j<y+h;
}

async function open(folder,tag,fixture={name:'hatch-3',objects:230,lock,parent:[2048,1152]}) {
  const name=s=>path.join(folder,tag+s);
  const rec=json(name('.json'));
  assert.equal(rec.tag,tag);
  assert.equal(rec.fixture,fixture.name);
  assert.equal(rec.objects,fixture.objects);
  assert.equal(rec.exposure,0);
  assert.equal(rec.volumeBounces,5);
  assert.equal(rec.view,'inlet');
  for(const [key,h] of Object.entries(fixture.lock)) {
    if(key.startsWith('scenes/tide_gate/')) assert.equal(rec.source[key.slice(17)],h,key);
  }
  for(const [key,h] of Object.entries(rec.files)) assert.equal(digest(path.join(folder,key)),h,key);
  const box=rec.sensor.box;
  const [x,y,w,h]=box;
  const [W,H]=fixture.parent;
  assert.deepEqual(rec.sensor.parent,fixture.parent);
  assert(Math.abs(rec.sensor.lens*w-32*W)<.001);
  assert(Math.abs(rec.sensor.shift[0]*w - x-w/2+W/2)<.001);
  assert(Math.abs(rec.sensor.shift[1]*w + y+h/2-H/2)<.001);
  const offset=p=>{
    assert(isInside(box,p),[tag,p,box].join(' '));
    return (p[1]-y)*w+p[0]-x;
  };
  function load(pass) {
    const data=read(name(pass+'.exr'),w,h);
    const channels=['R','G','B'].map(k=>data['Linear.'+k]);
    assert(channels.every(a=>a&&a.length===w*h&&a.every(Number.isFinite)));
    return channels;
  }
  const combined=load(''),star=load('-Star'),sky=load('-Natural');
  const buf=await sharp(name('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer();
  assert.equal(buf.length,w*h*3);
  const linear=(key,p)=>{
    const i=offset(p);
    return ({combined,star,sky})[key].map(c=>c[i]);
  };
  const average=(key,ids)=>{
    assert(ids.length>0);
    const indices=ids.map(offset);
    return ({combined,star,sky})[key].map(plane=>mean(indices.map(i=>plane[i])));
  };
  const print=p=>{
    const i=3*offset(p);
    return [buf[i],buf[i+1],buf[i+2]];
  };
  const peak=Math.max(...star.map(ch=>ch.reduce((v,k)=>Math.max(v,Math.abs(k)),0)));
  const on=tag.split('-')[2]==='on';
  assert.equal(rec.parts.signal.active,on);
  assert.equal(peak>0,on);
  if(!on) assert.equal(Math.max(...Object.values(rec.gain)),0);
  if(rec.mood==='day') assert(!Object.values(rec.lights).some(Boolean));
  let naturalResidual;
  if(!Object.values(rec.lights).some(Boolean)) {
    naturalResidual=combined.map((plane,k)=>{
      let sum=0,peak=0,n=0;
      for(let i=0;i<plane.length;i++) {
        const error=Math.abs(plane[i]-sky[k][i]);
        sum+=error;
        if(error>0) n++;
        if(error>peak) peak=error;
      }
      return {peak,n,meanTimes1e9:sum*1e9/plane.length};
    });
  }
  return {folder,tag,rec,box,linear,average,print,peak,naturalResidual};
}
module.exports={open,defaultRoot,digest,json,mean,diff,luma,round,quantile,circle,isInside,sharp};
if(require.main===module) (async()=>{
  for (const tag of process.argv.slice(2)) {
    const f=await open(path.join(defaultRoot,'frames'),tag);
    const rows={};
    for (const [k,p] of Object.entries({near:[355.925,380.024],far:[326.017,379.015],
      control:[710,105],white:[457.5,375.5]})) {
      if(!isInside(f.box,p)) continue;
      const ids=circle(...p,6);
      rows[k]=['combined','star','sky'].map(key=>f.average(key,ids));
    }
    console.log(tag,JSON.stringify(rows,round));
  }
})().catch(err=>{console.error(err);process.exitCode=1;});
