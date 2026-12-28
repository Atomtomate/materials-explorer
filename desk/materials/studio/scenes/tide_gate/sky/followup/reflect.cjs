'use strict';
// Preserve hot samples in reported means. Show sensitivity to them separately.
const assert=require('node:assert/strict');
const path=require('node:path');
const {read}=require('../../../trial/surfaces.cjs');
const {mean,median}=require('./inspect.cjs');
const {json,hash,sharp,windows}=require('./measure.cjs');
const {crosscheck}=require('./host.cjs');
const signatures={
  day:'0294cb04a27c0f67d3821f91e9e10edc0d41917bef47839456e9ddebc0276c3b',
  dawn:'3d4ccde24a341480a8a8cc01df16252ecff42f5786798518e28b6c437acd767c',
  night:'6522795a166e45edb66ed4ab32ef08fff15451c86acb218c386f9a04d3fe0633'
};
const names=['streak','glint','channel','band'];
const Y=(r,g,b)=>.2126*r+.7152*g+.0722*b;

function indices(name,w,l=0,t=0){
  const [x0,y0,x1,y1]=windows[name],ids=[];
  for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++)ids.push((y-t)*w+x-l);
  return ids;
}

function linear(values){
  const q=values.slice().sort((a,b)=>a-b);
  const a=mean(q),n=Math.ceil(q.length*.01),top=q.slice(-n);
  return {mean:a,median:median(q),max:q.at(-1),p90:q[Math.floor(.9*q.length)],
    topCount:n,topFraction:a===0?0:mean(top)*top.length/(a*q.length),
    aboveTen:mean(q.map(v=>Number(v>10))),logMean:Math.expm1(mean(q.map(v=>Math.log1p(Math.max(0,v)))))};
}

async function distribution(f){
  const {data,info}=await sharp(f.png).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(info.channels,3);
  assert.equal(info.width,f.w);
  const output={};
  for(const name of names){
    const ids=indices(name,f.w,...f.rec.crop.slice(0,2));
    const set=output[name]={pixels:ids.length};
    for(const [key,[r,g,b]] of Object.entries(f.passes)){
      set[key]=linear(ids.map(i=>Y(r[i],g[i],b[i])));
      assert(Math.abs(set[key].mean-f.readings[key][name].Y)<1e-5);
    }
    const rgb=ids.map(i=>[data[3*i],data[3*i+1],data[3*i+2]]);
    set.print={meanCode:mean(rgb.map(v=>Y(...v))),nearWhite:mean(rgb.map(v=>Number(Math.min(...v)>=240)))};
  }
  return output;
}

function reference(dir){
  const root=process.env.T2_MODEL3||'D:/Constellate-render-cache/TideGate/joint/model-3';
  const clips={};
  for(const [mood,digest] of Object.entries(signatures)){
    assert.equal(hash(path.join(root,mood+'.json')),digest);
    clips[mood]=crosscheck(dir,root,mood);
  }
  const data=json(path.join(root,'dawn.json'));
  const anchor={};
  for(const k of ['Combined','Natural','Buoys']){
    const name='dawn'+(k==='Combined'?'':'-'+k)+'.exr';
    const file=path.join(root,name);
    assert.equal(hash(file),data.files[name]);
    const p=read(file,...data.size);
    anchor[k]={file:data.files[name]};
    for(const area of names){
      anchor[k][area]=mean(indices(area,data.size[0]).map(i=>Y(p['Linear.R'][i],p['Linear.G'][i],p['Linear.B'][i])));
    }
  }
  return {signatures,clips,anchor};
}
module.exports={signatures,distribution,reference};
