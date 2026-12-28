'use strict';
// A single frame's high-frequency power mixes image and Monte Carlo noise.
// Compare independent seeds within each representation and within the
// paired difference. Preserve signed estimates when no signal is resolved.
const assert=require('node:assert/strict');
const {array,all,w,h,N,coords,index,mean,median}=require('./read.cjs');
const names=['interior','retained','deep6','deep15','tuft','outline','entire','clear'];
const scales=[.8,2,5];
const bands=['fine','coarse'];
const sub=(a,b)=>array(i=>a[i]-b[i]);

function gaussian(src,sigma){
  const r=Math.ceil(3*sigma);
  const a=Array.from({length:2*r+1},(_,i)=>Math.exp(-.5*((i-r)/sigma)**2));
  const sum=a.reduce((s,v)=>s+v,0);
  const k=a.map(v=>v/sum);
  const horizontal=new Float64Array(N),out=new Float64Array(N);
  // Extend the edge for completeness. No scored pixel uses the extension.
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    let s=0;
    for(let d=-r;d<=r;d++)s+=k[d+r]*src[w*y+Math.min(w-1,Math.max(0,x+d))];
    horizontal[w*y+x]=s;
  }
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    let s=0;
    for(let d=-r;d<=r;d++)s+=k[d+r]*horizontal[w*Math.min(h-1,Math.max(0,y+d))+x];
    out[w*y+x]=s;
  }
  return out;
}

function filter(maps){
  const out={};
  for(const name of ['raw','print']){
    const [a,b,c]=scales.map(s=>gaussian(maps[name],s));
    out[name]={fine:sub(a,b),coarse:sub(b,c)};
  }
  return out;
}

function power(x,y,ids){
  let s=0,n=0;
  for(const i of ids){
    s+=x[i]*y[i];
    n+=(x[i]-y[i])**2;
  }
  const signal=s/ids.length,noise=n/(2*ids.length);
  return {signal,noise,resolvedRms:signal>0?Math.sqrt(signal):null,noiseRms:Math.sqrt(noise)};
}

function corr(a,b,ids){
  const u=mean(ids.map(i=>a[i])),v=mean(ids.map(i=>b[i]));
  let sum=0,x=0,y=0;
  for(const i of ids){
    const l=a[i]-u,r=b[i]-v;
    sum+=l*r;
    x+=l*l;
    y+=r*r;
  }
  return x*y>0?sum/Math.sqrt(x*y):null;
}

function tiles(ids){
  const cells=new Map();
  for(const i of ids){
    const [x,y]=coords(i);
    const id=Math.floor(y/8)*128+Math.floor(x/8);
    if(!cells.has(id))cells.set(id,[]);
    cells.get(id).push(i);
  }
  return Array.from(cells.values()).filter(v=>v.length>=32);
}

function paired(frames,masks){
  const f={};
  for(const bank of ['ledge','fold']){
    f[bank]=[1827,7319].map(seed=>filter(frames[bank+'-day-'+seed].maps));
  }
  const out={};
  for(const name of names){
    const ids=masks[name],cells=tiles(ids);
    assert(cells.length>0);
    const region=out[name]={pixels:ids.length,tiles:cells.length};
    for(const band of bands){
      const row=region[band]={};
      const delta={};
      const signals={};
      for(const kind of ['raw','print']){
        const select=k=>f[k].map(a=>a[kind][band]);
        const a=select('ledge'),b=select('fold');
        const diff=delta[kind]=b.map((plane,j)=>sub(plane,a[j]));
        const tileGains=cells.map(t=>power(...b,t).signal-power(...a,t).signal);
        const first=power(...a,ids),second=power(...b,ids);
        const gains=row[kind]={ledge:first,fold:second,delta:power(...diff,ids),
          rmsRatio:first.signal>0&&second.signal>0?Math.sqrt(second.signal/first.signal):null,
          medianTileEnergyChange:median(tileGains),positiveTiles:tileGains.filter(x=>x>0).length};
        if(kind==='raw')gains.meanY=['ledge','fold'].map(bank=>mean([1827,7319].map(seed=>{
          const a=frames[bank+'-day-'+seed].maps.raw;
          return mean(ids.map(i=>a[i]));
        })));
        signals[kind]={ledge:a,fold:b,delta:diff};
      }
      row.oppositeSeed={};
      for(const key of ['ledge','fold','delta']){
        const raw=signals.raw[key],print=signals.print[key];
        const values=[corr(print[0],raw[1],ids),corr(print[1],raw[0],ids)];
        row.oppositeSeed[key]={values,mean:values.includes(null)?null:mean(values)};
      }
    }
  }
  return out;
}

function patches(plane,ids){
  // Fraction of bright, low-variation patches in the original cloud mask.
  const s=[];
  for(const i of ids){
    let u=0,v=0;
    for(let dy=-4;dy<=4;dy++)for(let dx=-4;dx<=4;dx++){
      const p=plane[i+dx+dy*w];
      u+=p;v+=p*p;
    }
    const a=u/81;
    s.push([a,Math.sqrt(Math.max(0,v/81-a*a))]);
  }
  const fraction=limit=>s.filter(([a,b])=>a>=205&&b<limit).length/ids.length;
  return {medianSd:median(s.map(v=>v[1])),flat3:fraction(3),flat5:fraction(5),flat8:fraction(8)};
}

function rows(plane){
  const values=(y,x=872,n=46)=>Array.from({length:n},(_,i)=>plane[index(x+i,y)]);
  const a=values(39),b=[37,38,40,41].map(v=>values(v));
  let run=0,longest=0;
  const dark=a.map((v,i)=>1-v/mean(b.map(q=>q[i])));
  for(const d of dark){run=d>.2?run+1:0;longest=Math.max(longest,run);}
  const p=values(58,951,7),q=values(56,951,7),r=values(60,951,7);
  const dip=p.map((v,i)=>1-v/Math.min(q[i],r[i]));
  return {row39:1-median(a)/mean(b.map(median)),longest,
          row58six:mean(dip.slice(0,6)),row58seven:mean(dip)};
}

// On fixed regions, compare predicted extra transmission with the actual
// colour and linear-light changes. The incoming background is not uniform.
function colour(a,b,probe){
  const t=sub(probe.arrays.ledge,probe.arrays.fold);
  const blue=sub(b.blueRed,a.blueRed),raw=sub(b.raw,a.raw);
  const result={};
  for(const name of ['interior','tuft','shelf','retained','deep6','recess']){
    const ids=probe.masks[name];
    result[name]={n:ids.length,meanExtraT:mean(ids.map(i=>t[i])),
      blueRedChange:mean(ids.map(i=>blue[i])),medianBlueChange:median(ids.map(i=>blue[i])),
      blueRise:ids.filter(i=>blue[i]>0).length,
      correlationWithBlueChange:corr(t,blue,ids),correlationWithRawChange:corr(t,raw,ids)};
  }
  return result;
}

function single(maps,masks){
  const result={};
  for(const [key,ids] of Object.entries(masks)){
    const row=result[key]={n:ids.length};
    for(const name of ['raw','print','codes','blueRed']){
      const a=ids.map(i=>maps[name][i]),m=mean(a);
      row[name]={mean:m,median:median(a),sd:Math.sqrt(mean(a.map(v=>(v-m)**2)))};
    }
    if(['interior','retained','deep6','deep15','tuft'].includes(key))row.smooth=patches(maps.codes,ids);
  }
  return {regions:result,runs:{raw:rows(maps.raw),codes:rows(maps.codes)}};
}

function test(){
  const v=array(i=>Math.sin(i*.25)),c=array(()=>.8),z=array(()=>0);
  for(const s of scales)assert(gaussian(c,s).every(x=>Math.abs(x-.8)<1e-12));
  assert.equal(power(v,v,all).noise,0);
  assert(power(v,sub(z,v),all).signal<0);
  assert.equal(power(v,sub(z,v),all).resolvedRms,null);
  assert.equal(power(z,z,all).signal,0);
  assert(Math.abs(corr(v,v,all)-1)<1e-12);
  assert.equal(corr(z,v,all),null);
  const impulse=array(i=>Number(i===index(864,60)));
  assert(Math.abs(gaussian(impulse,2).reduce((a,b)=>a+b,0)-1)<1e-10);
}

module.exports={gaussian,filter,paired,power,single,colour,names,bands,scales,test};
if(require.main===module){
  test();
  console.log('PASS Gaussian normalization, paired signal, null, noise and unresolved cases');
}
