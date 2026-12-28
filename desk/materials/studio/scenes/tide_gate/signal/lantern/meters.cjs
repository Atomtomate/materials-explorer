'use strict';
// A single coordinate convention. Pixel (i,j) has its centre at (i+.5,j+.5).
const assert=require('node:assert/strict');
const {mean,quantile,luma,circle,diff}=require('../globe/frames.cjs');
const {appearance}=require('../edge/measure.cjs');
const box=[128,108,320,270],marks=[294,342,402,414];
const R47=circle(229,187,47), R23=circle(118,400,23);
const index=([x,y])=>1024*y+x;
const xy=id=>[id%1024,Math.floor(id/1024)];
const avg=rows=>[0,1,2].map(c=>mean(rows.map(rgb=>rgb[c])));
const nearest=p=>p.map(Math.floor);

function gate(clip) {
  const [x0,y0,x1,y1]=clip;
  return ([x,y])=>{
    assert(x>=x0&&x<x1&&y>=y0&&y<y1,JSON.stringify([x,y,clip]));
    return (y-y0)*(x1-x0)+x-x0;
  };
}
function square([x,y],radius) {
  const ids=[];
  for(let j=y-radius;j<=y+radius;j++)
    for(let i=x-radius;i<=x+radius;i++) ids.push([i,j]);
  return ids;
}
function decode(sites) {
  const masks={};
  for(const [k,runs] of Object.entries(sites.masks)) {
    const ids=runs.flatMap(([p,n])=>Array.from({length:n},(_,i)=>xy(p+i)));
    assert.equal(ids.length,sites.count[k]);
    masks[k]=ids;
  }
  const ivory=new Set(masks.ivory.map(index));
  const edges=masks.engraving.flatMap(p=>[1,-1,1024,-1024].map(d=>index(p)+d)
             .filter(i=>ivory.has(i)).map(i=>[p,xy(i)]));
  const [u,v]=sites.tip;
  const centre=nearest(sites.tip);
  const heart=square(centre,1);
  const ring=circle(u,v,7).filter(([x,y])=>Math.hypot(x+.5-u,y+.5-v)>=3);
  const native={},twice={};
  for (const [k,p] of Object.entries(sites.marks)) {
    native[k]=p.native;
    twice[k]=p.double;
  }
  const edge={stone:masks.stone.map(index),girdle:masks.Girdle.map(index),...native};
  return {masks,edges,centre,heart,ring,tip:sites.tip,native,twice,edge};
}

function scope(ids,rgb) {
  const Y=ids.map(q=>luma(rgb(q)));
  const peak=Math.max(...Y);
  const at=ids[Y.indexOf(peak)];
  let half=null;
  if(peak>0) {
    const level=.5*peak,field=new Map(ids.map((p,i)=>[index(p),Y[i]]));
    const centre=index(at),cluster=new Set([centre]);
    for (const p of cluster) for (const offset of [-1,1,-1024,1024]) {
      if(field.get(p+offset)>=level) cluster.add(p+offset);
    }
    const side=step=>{
      let n=0,v=peak;
      while(field.get(centre+(n+1)*step)>=level) v=field.get(centre+(++n)*step);
      const next=field.get(centre+(n+1)*step);
      return next===undefined?null:n+(v-level)/(v-next);
    };
    const width=step=>{
      const a=side(-step),b=side(step);
      return a===null||b===null?null:a+b;
    };
    half={level,pixels:cluster.size,horizontal:width(1),vertical:width(1024)};
  }
  return {n:Y.length,mean:mean(Y),p99:quantile(Y,.99),p999:quantile(Y,.999),
          peak,at,half,over4:Y.filter(v=>v>4).length,over10:Y.filter(v=>v>10).length};
}

function spot(grid,get) {
  const cells=grid.heart.map(p=>luma(get(p)));
  const [u,v]=grid.centre;
  const origins=square(grid.centre,2).filter(([x,y])=>x<u+2&&y<v+2);
  const blocks=origins.map(([x,y])=>mean([[x,y],[x+1,y],[x,y+1],[x+1,y+1]].map(p=>luma(get(p)))));
  const shoulder=mean(grid.ring.map(p=>luma(get(p))));
  const heart=mean(cells);
  return {cells,heart,shoulder,split:heart-shoulder,block:Math.max(...blocks)};
}

function localMean(grid,get) {
  const result={};
  for(const name of ['Pin','Skirt','Ray','Spine','Heart','Frost','stone','wall','gap','hoop']) {
    const values=grid.masks[name].map(p=>luma(get(p)));
    result[name]={mean:mean(values),p99:quantile(values,.99),max:Math.max(...values)};
  }
  return result;
}
// Compare the projected ridge with its two immediate transverse neighbours.
// The same rays and both flanks are inside the stone for every exposure.
function ribs(grid,get) {
  const stone=new Set(grid.edge.stone);
  const dir=([x,y])=>{
    const u=x+.5-grid.tip[0],v=y+.5-grid.tip[1];
    if(Math.abs(u)>Math.abs(v)) return u>0?'E':'W';
    return v>0?'S':'N';
  };
  const sample=p=>{
    const heading=dir(p);
    const [dx,dy]=['E','W'].includes(heading)?[0,1]:[1,0];
    const [x,y]=p;
    const a=[x-dx,y-dy],b=[x+dx,y+dy];
    assert(stone.has(index(a))&&stone.has(index(b)));
    const left=luma(get(a)),right=luma(get(b)),crest=luma(get(p));
    const flanks=(left+right)/2;
    return {heading,crest,flanks,step:crest-flanks,aboveBoth:crest>Math.max(left,right)};
  };
  const summarise=q=>{
    assert(q.length);
    return {n:q.length,crest:mean(q.map(v=>v.crest)),flanks:mean(q.map(v=>v.flanks)),
      step:mean(q.map(v=>v.step)),aboveBoth:q.filter(v=>v.aboveBoth).length};
  };
  const short=grid.masks.Ray.map(sample),long=grid.masks.Spine.map(sample);
  const all=[...short,...long];
  return {short:summarise(short),long:summarise(long),all:summarise(all),
    byDirection:Object.fromEntries(['N','E','S','W'].map(d=>[d,summarise(all.filter(v=>v.heading===d))]))};
}
function raw(grid,star,combined) {
  const [x,y]=grid.centre;
  const line=Array.from({length:89},(_,i)=>luma(star([x+i-44,y])));
  return {scope:scope(R47,star),spot:spot(grid,star),combined:spot(grid,combined),
          parts:localMean(grid,star),ribs:ribs(grid,star),throughTip:line};
}

function printStats(grid,pixels) {
  const offset=gate(box);
  const rgb=p=>{
    const i=3*offset(p);
    return [pixels[i],pixels[i+1],pixels[i+2]];
  };
  const display=appearance(pixels,grid.edge);
  const levels=grid.edges.map(([a,b])=>Math.abs(luma(rgb(a))-luma(rgb(b))));
  const med=k=>quantile(grid.masks[k].map(p=>luma(rgb(p))),.5);
  const tint={};
  for(const name of ['Pin','Skirt','Ray','Spine','Heart','Frost','Girdle'])
    tint[name]=avg(grid.masks[name].map(rgb));
  const tests={};
  for(const scale of [1,2,4]) {
    const t=grid.tip.map(x=>x/scale),middle=nearest(t);
    const get=([i,j],dx=0,dy=0)=>{
      const v=[];
      for(let x=0;x<scale;x++) for(let y=0;y<scale;y++) v.push(rgb([i*scale+x+dx,j*scale+y+dy]));
      return avg(v);
    };
    const sample=p=>get(p);
    const cells=circle(...t,47/scale).map(sample);
    const core=square(middle,1).map(sample);
    const disk=circle(...t,6/scale).map(sample);
    const mid=get(middle);
    const phase=[];
    for(let dx=0;dx<scale;dx++) for(let dy=0;dy<scale;dy++) {
      const u=t[0]-dx/scale,v=t[1]-dy/scale;
      const ring=circle(u,v,12/scale).filter(([x,y])=>Math.hypot(x+.5-u,y+.5-v)>=6/scale);
      const coreY=luma(get(nearest([u,v]),dx,dy));
      const surround=mean(ring.map(p=>luma(get(p,dx,dy))));
      phase.push({dx,dy,coreY,surround,difference:coreY-surround});
    }
    tests[1024/scale]={edge:display[1024/scale].edge,tips:display[1024/scale].tips,
        centre:mid,centreY:luma(mid),mean3:mean(core.map(luma)),surround:phase[0].surround,phase,
        coreN:disk.length,corePale:disk.filter(p=>Math.min(...p)>=210).length,
        coreWhite:disk.filter(p=>Math.min(...p)>=220&&Math.max(...p)-Math.min(...p)<=25).length,
        pale:cells.filter(p=>Math.min(...p)>=210).length,
        white:cells.filter(p=>Math.min(...p)>=220&&Math.max(...p)-Math.min(...p)<=25).length};
  }
  return {sizes:tests,tint,spot:spot(grid,rgb),parts:localMean(grid,rgb),ribs:ribs(grid,rgb),scaleEdges:levels.length,
          scaleContrast:quantile(levels,.5),contrast:med('Ice')-med('Deep'),
          near:display.near,far:display.far,core:display.core};
}

function pair(on,off) {
  const delta={};
  for(const key of ['near','far']) {
    const a=on.samples[key],b=off.samples[key];
    const change=diff(a.combined,b.combined);
    const rest=diff(change,a.star);
    delta[key]={n:change.length,positive:change.filter(v=>v>0).length,
        change:mean(change),fromStar:mean(a.star),off:mean(b.combined),
        p10:quantile(change,.1),p90:quantile(change,.9),residual:mean(rest)};
  }
  return delta;
}
function change(grid,first,second) {
  const result={};
  for(const key of ['gap','wall','hoop','stone','ivory','engraving']) {
    const values=grid.masks[key].map(p=>luma(first(p))-luma(second(p)));
    const abs=values.map(Math.abs),max=Math.max(...abs);
    result[key]={mean:mean(values),mae:mean(abs),p99Abs:quantile(abs,.99),max,
        at:grid.masks[key][abs.indexOf(max)],over2:abs.filter(x=>x>2).length};
  }
  return result;
}
function printChange(grid,a,b) {
  const addr=gate(box);
  const get=img=>p=>{
    const i=3*addr(p);
    return [img[i],img[i+1],img[i+2]];
  };
  return change(grid,get(a),get(b));
}
module.exports={R47,R23,box,marks,avg,gate,decode,scope,raw,printStats,pair,change,printChange};
