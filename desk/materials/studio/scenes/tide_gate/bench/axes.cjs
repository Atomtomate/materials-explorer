'use strict';
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {read}=require('../../trial/surfaces.cjs');
const {digest}=require('./layers.cjs');
const [root,tag='axes-0']=process.argv.slice(2);
const rec=JSON.parse(fs.readFileSync(path.join(root,tag+'.json'),'utf8'));
const [width,height]=rec.size;
for(const [file,hash] of Object.entries(rec.files))assert.equal(digest(fs.readFileSync(path.join(root,file))),hash);
const e=read(path.join(root,tag+'.exr'),width,height);
const a=e['Linear.R'],b=e['Linear.B'];
const data=[];
let weightErr=0,neutralErr=0,peak=0,crossed=0;
for(const [j,row] of rec.levels.entries()){
  const m=row.expected.map((expected,k)=>{
    let x0=(5*j+k)*32,reflection=0,transmission=0,n=0;
    for(let i=8;i<height-8;i++)for(let x=x0+5;x<x0+27;x++){
      const p=i*width+x;
      reflection+=a[p];transmission+=b[p];n++;
    }
    reflection/=n;transmission/=n;
    weightErr=Math.max(weightErr,Math.abs(reflection+transmission-1));
    peak=Math.max(peak,Math.abs(reflection-expected));
    return {reflection,transmission,expected,n};
  });
  const val=m.map(o=>o.reflection);
  data.push({angle:row.angle,s:row.s,p:row.p,values:m});
  neutralErr=Math.max(neutralErr,Math.abs(val[1]-val[0]));
  crossed=Math.max(crossed,Math.abs(.5*(val[2]+val[3])-val[1]));
  console.log(row.angle.toFixed(3),'F, neutral, up, right, partial',val.map(q=>q.toFixed(5)).join(' '),'s p',row.s.toFixed(5),row.p.toFixed(5));
}
console.log({weightErr,neutralErr,peak,crossed});
const exact=rec.roughness===0;
const result={root,tag,weightErr,neutralErr,peak,crossed,exact,data,device:rec.device,files:rec.files};
fs.writeFileSync(path.join(root,tag+'-meter.json'),JSON.stringify(result,null,2)+'\n');
if(exact){
  assert(peak<.01&&neutralErr<.01&&crossed<.01);
  assert(weightErr<1.e-4);
  assert(data[2].p<1.e-10&&data[2].values[2].reflection<.0005);
}
