'use strict';
// A placement screen, no rendering. CPU path table from approach_probe.py.
const fs=require('node:fs'),path=require('node:path');
const {inspect,dock,shelf,short}=require('./approach.cjs');
const s=require('./assembly/aligned/turned.json').day.variant;
const folder=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water/approach');
const bytes=fs.readFileSync(path.join(folder,'paths.f32'));
const rays=new Float32Array(bytes.buffer,bytes.byteOffset,bytes.byteLength/4);
const rows=s.stairs.map(([q,d],j)=>[q,d,s.depthBelow[j],...s.ends[j],s.back[j]]);
const run=a=>{let n=0,max=0;for(const x of a){n=x?n+1:0;max=Math.max(n,max);}return max;};
const count=a=>a.reduce((s,n)=>s+(n?1:0),0);

function wave(dx,dy,staff){
  const W=480,F=[0,1,2,3].map(()=>new Uint16Array(W)),T=F.map(()=>new Uint16Array(W));
  let hits=0;
  for(let i=0;i<rays.length;i+=5){
    const u=i/5%W,ax=rays[i+3],ay=rays[i+4];
    if(ay<=0||Math.abs(544.5+u-staff[0])<10)continue;
    const x=rays[i]-dx,y=rays[i+1]-dy,z=rays[i+2];
    const q0=y-s.skew*(x-.9),rate=ay-s.skew*ax;
    for(let j=0;j<4;j++){
      const row=rows[j],t=row[1]+z;
      const X=x+ax*t,Q=q0+rate*t;
      if(Q>=row[0]+.003&&Q<row[5]-.003&&X>=row[3]&&X<=row[4]){
        if(Q>row[0]+.408&&Q<row[5]-.028)T[j][u]++;
        break;
      }
      const delta=(row[0]+.003-Q)/rate;
      if(delta>.014&&delta<row[2]-row[1]-.014){
        const xx=X+ax*delta;
        if(xx>=row[3]+.004&&xx<=row[4]-.004){
          F[j][u]++;hits++;
          break;
        }
      }
    }
  }
  const cover=(k,t)=>Array.from({length:W},(_,u)=>F.every((r,j)=>r[u]>=k&&T[j][u]>=t));
  const ok=cover(2,3),strong=cover(3,5);
  return {hits,areas:F.map(a=>a.reduce((s,v)=>s+v,0)),both:count(ok),longest:run(ok),
    strong:count(strong),strongRun:run(strong),minFaceColumns:Math.min(...F.map(a=>count(a)))};
}

function report(x,y){
  const r=inspect(x,y,dock,1600);
  return {dx:x,dy:y,staff:[s.staff[0]+x,s.staff[1]+y],plan:[[.96+x,5+x],[2.4656+y,7.4644+y]],
    dock:r,shelf:inspect(x,y,shelf,1600),wave:wave(x,y,r.staff)};
}
const fmt=r=>[...short(r.dock).slice(0,9),r.wave.hits,r.wave.both,r.wave.longest,r.wave.strong,r.wave.strongRun];
const near=[];
let countAll=0,staffPass=0;
for(let ix=0;ix<=150;ix++){
  for(let iy=0;iy<=280;iy++){
    const dx=-ix/200,dy=-iy/200;
    countAll++;
    const p=dock(s.staff[0]+dx,s.staff[1]+dy,0);
    if(p.u<988||p.u>994)continue;
    staffPass++;
    const r=inspect(dx,dy,dock,100);
    // Keep at least 8 blocks of 18 columns and four full-height blocks.
    if(r.commonMid>=139&&r.common>=67)near.push(r);
  }
}
const held=report(0,0),suggestion=report(-.74,-1.38);
const admitted=near.map(r=>report(r.dx,r.dy)).filter(r=>r.dock.commonMid>=144&&r.dock.common>=72);
const inward=admitted.filter(r=>r.dy<=-.10&&r.dx<0);
for(const [title,group] of [['all',admitted],['near',inward]]){
  for(const key of ['hits','both','strong','longest','strongRun']){
    group.sort((a,b)=>b.wave[key]-a.wave[key]||b.dock.common-a.dock.common);
    console.log(title,key,JSON.stringify(fmt(group[0])));
  }
}
const candidate=inward[0];
const search={countAll,staffPass,admitted:admitted.length,inward:inward.length,
  guard:'988 <= post x <= 994, >=144 shared midface, >=72 shared full-height, 3 px crop and board edge',
  maximum:Object.fromEntries(['hits','both','strong','longest','strongRun'].map(k=>[k,Math.max(...inward.map(r=>r.wave[k]))])),
  held,suggestion,candidate};
console.log('grid',countAll,staffPass,admitted.length,inward.length);
for(const r of [held,suggestion,candidate])console.log(JSON.stringify(fmt(r)),JSON.stringify(short(r.shelf)));
if(process.argv.includes('--save'))fs.writeFileSync(path.join(__dirname,'assembly','aligned','approach.json'),
  JSON.stringify(search,(_,v)=>typeof v==='number'?Number(v.toPrecision(7)):v,2)+'\n');
