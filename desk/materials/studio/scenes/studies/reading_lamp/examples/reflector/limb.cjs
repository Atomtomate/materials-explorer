'use strict';
// A display contrast check across the actual apparent edge of the opal.
// Tangency of a perspective ray to the elliptical dome, in millimetres.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const {createHash}=require('node:crypto');
const brass=require('./brass.cjs');
const normal=[.28,.95,-.14].map(x=>x/Math.hypot(.28,.95,.14));
const eye=[0,310,1200];
const center=[435,233,-67].map((x,i)=>x-3.68*normal[i]);
const offset=eye.map((x,i)=>x-center[i]);
const dot=(u,v)=>u.reduce((s,x,i)=>s+x*v[i],0);
const quadrature=(u,v)=>dot(u,v)/12.4**2+(1/10.12**2-1/12.4**2)*dot(u,normal)*dot(v,normal);
const A=quadrature(offset,offset)-1;
const product=(u,v)=>quadrature(offset,u)*quadrature(offset,v)-A*quadrature(u,v);
const f=1750*1664*6/1672;
const cx=(1664/2-1336)*6,cy=(300*1664/1672-266)*6;

function edge(x){
  const u=[(x-cx)/f,0,-1],v=[0,-1/f,0];
  const a=product(v,v),b=product(u,v),c=product(u,u);
  const d=b*b-a*c;
  assert(d>0);
  const y=cy+Math.max((-b+Math.sqrt(d))/a,(-b-Math.sqrt(d))/a);
  const dir=[u[0],(cy-y)/f,-1];
  const t=-quadrature(offset,dir)/quadrature(dir,dir);
  const point=offset.map((z,i)=>z+t*dir[i]);
  assert(Math.abs(quadrature(point,point)-1)<1e-8);
  assert(dot(normal,point)-3.68<-5.41); // below keeper
  return y;
}

const mean=a=>a.reduce((s,x)=>x+s,0)/a.length;
const median=a=>a.slice().sort((x,y)=>x-y)[Math.floor(a.length/2)];
const round=x=>Number(x.toFixed(3));
const yval=([r,g,b])=>.2126*r+.7152*g+.0722*b;
const columns=Array.from({length:25},(_,i)=>470.5+i*5);

function inspect(im){
  const data=columns.map(x=>{
    const y=edge(x);
    function Y(v){
      return mean([-1.5,0,1.5].map(k=>yval(im.sample(x,y+v+k))));
    }
    const a=Y(-8),b=Y(8);
    const line=Array.from({length:17},(_,i)=>Y(i-8));
    return {delta:a-b,span:Math.max(...line)-Math.min(...line)};
  });
  return {signed:round(median(data.map(s=>s.delta))),separation:round(median(data.map(s=>Math.abs(s.delta)))),
    span:round(median(data.map(s=>s.span)))};
}

async function main(){
  const names=process.argv.slice(2).filter(s=>!s.startsWith('--'));
  const saved=process.argv.includes('--saved');
  const widths=process.argv.includes('--sizes')?[0,894,390]:[0];
  if(!names.length)names.push('dawn-part-opal','night-part-opal');
  console.log('Displayed Y′ at lower limb, inside minus outside, absolute gap, peak-to-trough');
  for(const name of names){
    assert(/^[a-z0-9-]+-part-[a-z]+$/.test(name)&&!name.endsWith('revised')&&!name.endsWith('fitting'));
    const file=brass.resolve(name,saved);
    if(!saved){
      const record=JSON.parse(fs.readFileSync(file.slice(0,-4)+'.json','utf8'));
      assert.deepEqual(record.rect,[1336,266,268,190]);
      assert.equal(record.angle,0);
      assert.equal(record.pngSHA256,createHash('sha256').update(fs.readFileSync(file)).digest('hex'));
    }
    for(const w of widths)console.log(name,w||1608,inspect(await brass.image(file,w)));
  }
}

module.exports={columns,edge,inspect};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
