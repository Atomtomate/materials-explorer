'use strict';
// A display measurement over the registered front of the metal. Read only.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const studio=process.cwd();
const sharp=require('node:module').createRequire(path.join(studio,'composer/package.json'))('sharp');
sharp.concurrency(1);
const base=path.join(studio,'.work/study-reading_lamp');
const fitter=path.join(base,'spring/plates');
const plate=path.join(base,'reflector/plates');

const add=(a,b)=>a.map((v,i)=>v+b[i]);
const multiply=(a,k)=>a.map(v=>v*k);
const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
const unit=a=>multiply(a,1/Math.hypot(...a));
const cross=([a,b,c],[e,f,g])=>[b*g-c*f,c*e-a*g,a*f-b*e];
const axis=unit([.28,.95,-.14]),eye=[0,310,1200],L=[440,230,-70];
const view=add(eye,multiply(L,-1));
const front=unit(add(view,multiply(axis,-dot(view,axis))));
const across=unit(cross(axis,front));
const yval=([r,g,b])=>.2126*r+.7152*g+.0722*b;
const mean=a=>a.reduce((s,t)=>s+t,0)/a.length;
const sd=a=>{ const m=mean(a);return Math.sqrt(mean(a.map(v=>(v-m)**2))); };
const rms=a=>Math.sqrt(mean(a.map(v=>v*v)));
const round=x=>Number(x.toFixed(3));
const body=[[7.5,46.6],[11,45.21],[15,43.98],[19,42.38],[22.5,40.44],[25.5,38.04]];
const rad=Math.PI/180;


function point(h,r,t,gate=[1336,266,6]) {
  const [x0,y0,f]=gate;
  const radial=add(multiply(front,r*Math.cos(t)),multiply(across,r*Math.sin(t)));
  const [x,y,z]=add(add(L,multiply(axis,h)),radial);
  const lens=1750/(1200-z);
  return [((836+lens*x)*1664/1672-x0)*f,((300+lens*(310-y))*1664/1672-y0)*f];
}


async function image(file,width) {
  let src=sharp(file);
  if(width)src=src.resize(width);
  let {data,info}=await src.removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  const {width:w,height:h}=info;
  const k=w/1608;
  function sample(x,y){
    x=x*k-.5;y=y*k-.5;
    const a=Math.floor(x),b=Math.floor(y),t=x-a,u=y-b;
    assert(a>=0&&b>=0&&a<w-1&&b<h-1);
    const i=3*(b*w+a);
    return [0,1,2].map(j=>(data[i+j]*(1-t)+data[i+j+3]*t)*(1-u)+
                        (data[i+3*w+j]*(1-t)+data[i+3*w+j+3]*t)*u);
  }
  return {w,h,sample};
}


function response(trace,frequency) {
  // Eight cycles of a 24-fold rib across the same 120-degree arc.
  // Remove a linear ramp and use a raised-cosine window.
  const n=trace.length;
  const u=trace.map((_,k)=>(k+.5)/n-.5);
  const m=mean(trace),s=dot(trace,u)/dot(u,u);
  const weights=u.map(r=>.5+.5*Math.cos(2*Math.PI*r));
  let a=0,b=0;
  trace.forEach((v,i)=>{
    const phase=u[i]*120*rad*frequency;
    const q=(v-m-s*u[i])*weights[i];
    a+=q*Math.cos(phase);b+=q*Math.sin(phase);
  });
  return 2*Math.hypot(a,b)/(mean(weights)*n);
}


function read(im) {
  const count=600;
  const traces=[],points=[],strokes=[],colour=[];
  for(const [h,r] of body){
    const row=[];
    for(let i=0;i<count;i++){
      const t=((i+.5)/count*120-60)*rad;
      const [x,y]=point(h,r,t);
      const q=im.sample(x,y);
      const v=yval(q);
      row.push(v);colour.push(q);
      for(const lift of [-2,0,2]) {
        const [u,w]=point(h+lift*.003*r,r,t);
        points.push(yval(im.sample(u,w)));
      }
      const dx=1.0*1608/im.w;
      strokes.push([Math.abs(yval(im.sample(x+dx,y))-v),Math.abs(yval(im.sample(x,y+dx))-v)]);
    }
    traces.push(row);
  }
  const metrics={};
  for(const k of [24,48])metrics['order'+k]=round(rms(traces.map(row=>response(row,k))));
  metrics.deltaX=round(mean(strokes.map(x=>x[0])));
  metrics.deltaY=round(mean(strokes.map(x=>x[1])));
  metrics.mean=round(mean(points));
  metrics.sd=round(sd(points));
  metrics.chroma=round(mean(colour.map(([r,g,b])=>r-b)));
  metrics.nearWhite=round(points.filter(y=>y>250).length/points.length);
  return {traces,points,metrics};
}


function compare(oa,ob) {
  const diff=oa.points.map((x,i)=>Math.abs(x-ob.points[i]));
  assert.equal(diff.length,10800);
  const sorted=diff.sort((x,y)=>x-y);
  return {mad:round(mean(diff)),p95:round(sorted[Math.floor(.95*sorted.length)]),
          ...ob.metrics};
}


function resolve(stem,saved=false){
  const first=stem.endsWith('-revised');
  if(saved){
    const directory=path.join(studio,'scenes/studies/reading_lamp');
    return path.join(directory,first?'evidence/fitting':'examples/reflector/evidence',stem+'.webp');
  }
  return path.join(first?fitter:plate,stem+'.png');
}


async function pair(a,b,width=0,saved=false){
  const [left,right]=[resolve(a,saved),resolve(b,saved)];
  return compare(read(await image(left,width)),read(await image(right,width)));
}


async function main(){
  const args=process.argv.slice(2);
  const names=args.filter(s=>!s.startsWith('--'));
  const all=args.includes('--sizes'),saved=args.includes('--saved');
  assert(names.length>=1);
  for(const width of (all?[0,894,390]:[0])){
    const ctrl=read(await image(resolve(names[0],saved),width));
    for(const name of names){
      console.log(width||1608,name,JSON.stringify(compare(ctrl,read(await image(resolve(name,saved),width)))));
    }
  }
}
module.exports={point,image,read,pair,resolve};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
