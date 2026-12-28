'use strict';
// node scenes/tide_gate/synthesis/cards.cjs PATH_TO_JOINT
// Compare each card with itself across a link switch. A side-by-side
// comparison in a single frame also changes the receiver position.
const path=require('node:path'),fs=require('node:fs'),assert=require('node:assert/strict');
const {digest,planes}=require('../bench/layers.cjs');
const {round}=require('./groups.cjs');
const groups={sky:'-Natural',sun:'-Source',amber:'-Spare',full:''};
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const get=(folder,file)=>fs.readFileSync(path.join(folder,file));
function read(joint,name,n) {
  const dir=path.join(joint,'uniform-'+n);
  const suffix=n>8?'-954-126':'-1827-80';
  const tag=name+suffix,file=get(dir,tag+'.json'),rec=JSON.parse(file);
  const owner=JSON.parse(get(dir,'check'+suffix+'.json')).review[name];
  assert.equal(owner.sha,digest(file));
  assert.deepEqual(rec.size,[128,64]);
  assert.equal(rec.both,n===5);
  assert.equal(rec.objects,![6,9,10].includes(n));assert.equal(rec.skyKind,n===8?'flat':'port');
  assert.equal(rec.tree,![7,9,12].includes(n));assert.equal(rec.device.backend,'CPU');
  const layers={};
  for(const [label,suffix] of Object.entries(groups)){
    if(label==='amber'&&!rec.objects){layers[label]=new Float64Array(128*64);continue;}
    const [r,g,b]=planes(dir,tag+suffix,rec);
    layers[label]=Float64Array.from(r,(v,i)=>.2126*v+.7152*g[i]+.0722*b[i]);
  }
  const {sky,sun,amber,full}=layers;
  const residual=full.map((v,i)=>Math.abs(v-sky[i]-sun[i]-amber[i]));
  assert(Math.max(...residual)<.0005);
  return {rec,layers,owner,receipt:digest(file)};
}
function tile(values,x0,y0,n){
  let sum=0;
  for(let y=y0;y<y0+n;y++)for(let x=x0;x<x0+n;x++)sum+=values[y*128+x];
  return sum/(n*n);
}
function measure(a,b,x0,side){
  const summary={};
  for(const label of Object.keys(groups)){
    const x=a.layers[label],y=b.layers[label],name=label==='amber'?'spare':label==='full'?'total':label;
    const before=tile(x,x0,8,48),after=tile(y,x0,8,48);
    assert(Math.abs(before-a.owner[name][side].mean)<1e-8);
    assert(Math.abs(after-b.owner[name][side].mean)<1e-8);
    const diff=y.map((v,i)=>v-x[i]);
    const sections=[];
    for(let i=8;i<56;i+=8)for(let j=x0;j<x0+48;j+=8)sections.push(tile(diff,j,i,8));
    sections.sort((x,y)=>x-y);
    assert(Math.abs(mean(sections)-(after-before))<1e-10);
    let brighter=0,darker=0;
    for(let i=8;i<56;i++)for(let j=x0;j<x0+48;j++){
      if(diff[i*128+j]>0)brighter++;
      if(diff[i*128+j]<0)darker++;
    }
    summary[label]={before,after,change:after-before,brighter,darker,up:sections.filter(v=>v>0).length,
      down:sections.filter(v=>v<0).length,median:(sections[17]+sections[18])/2,
      range:[sections[0],sections.at(-1)]};
  }
  return summary;
}
function matrix(joint,name) {
  // At seed 954 all four combinations of amber fixtures and the light tree
  // are available under the same right-card exclusion.
  const cases={};
  let reference;
  for(const [index,label] of [[9,'bare'],[10,'bareTree'],[12,'amber'],[11,'amberTree']]){
    const {rec,layers,owner,receipt}=read(joint,name,index);
    reference??=rec;
    for(const k of Object.keys(rec))if(!['files','tree','objects'].includes(k))
      assert.deepEqual(rec[k],reference[k],k);
    const delta=values=>tile(values,72,8,48)-tile(values,8,8,48);
    const sky=delta(layers.sky);
    assert(Math.abs(sky-owner.sky[1].mean+owner.sky[0].mean)<1e-8);
    cases[label]={index,receipt,sky,sun:delta(layers.sun),full:delta(layers.full)};
  }
  const main=cases.bareTree.sky-cases.bare.sky;
  const withAmber=cases.amberTree.sky-cases.amber.sky;
  return {seed:reference.seed,samples:reference.samples,sha:reference.sha,cases,
    treeEffectWithoutAmber:main,treeEffectWithAmber:withAmber,interaction:withAmber-main};
}
function inspect(joint){
  const result={};
  for(const name of ['linked','water','sealed','inlet','insea']){
    const a=read(joint,name,5),b=read(joint,name,3);
    const keys=new Set([...Object.keys(a.rec),...Object.keys(b.rec)]);
    for(const k of keys)if(k!=='both'&&k!=='files')assert.deepEqual(a.rec[k],b.rec[k],k);
    const right=measure(a,b,72,1),left=measure(a,b,8,0),checks={};
    for(const [index,field] of [[6,'objects'],[7,'tree'],[8,'skyKind']]){
      const other=read(joint,name,index);
      for(const k of keys)if(k!=='files'&&k!==field)assert.deepEqual(other.rec[k],b.rec[k],k);
      assert.notDeepEqual(other.rec[field],b.rec[field]);
      const {sky,sun,full}=other.layers;
      const delta=v=>tile(v,72,8,48)-tile(v,8,8,48);
      checks[field]={receipt:other.receipt,sky:delta(sky),sun:delta(sun),full:delta(full)};
      for(const [side,x] of [[0,8],[1,72]])
        assert(Math.abs(tile(sky,x,8,48)-other.owner.sky[side].mean)<1e-8);
    }
    const adjusted=Object.fromEntries(Object.keys(groups).map(k=>[k,right[k].change-left[k].change]));
    const {sha,wet,straight,volume,roughness}=a.rec;
    result[name]={both:a.receipt,excluded:b.receipt,sha,wet,straight,volume,roughness,right,left,adjusted,checks,second:matrix(joint,name),
      sameLinearY:Object.fromEntries(Object.keys(groups).map(k=>
        [k,a.layers[k].every((v,i)=>v===b.layers[k][i])])),
      identical:Object.fromEntries(Object.entries(groups).map(([label,suffix])=>{
        const file=name+'-1827-80'+suffix+'.exr';
        return [label,a.rec.files[file]===b.rec.files[file]];
      }))};
  }
  return JSON.parse(JSON.stringify(result,(_,n)=>typeof n==='number'?round(n):n));
}
if(require.main===module)console.log(JSON.stringify(inspect(process.argv[2]),null,2));
module.exports={inspect};
