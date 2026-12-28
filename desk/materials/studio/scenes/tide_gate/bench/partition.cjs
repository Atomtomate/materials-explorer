'use strict';
// A camera patch and two reference cards. Count histories ending on the key
// independently of the object receiving the first diffuse event.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {digest,planes}=require('./layers.cjs');
const near=(x,y,tol=1e-7)=>assert.ok(Number.isFinite(x+y)&&Math.abs(x-y)<tol,x+' != '+y+' (within '+tol+')');
const Y=[.2126,.7152,.0722];
function raw(dir,tag,r,group,mask){
  const rgb=planes(dir,tag+group,r);
  const a=mask.map(p=>rgb.reduce((s,v,j)=>s+Y[j]*v[p],0));
  return {a,mean:a.reduce((s,x)=>s+x,0)/a.length};
}
function grid(w,x,y,n,h=n){
  return Array.from({length:n*h},(_,i)=>(y+Math.floor(i/n))*w+x+i%n);
}
const meta=(dir,stem)=>fs.readFileSync(path.join(dir,stem+'.json'));
function inspect(root,tag,modes,mask,panel,reference){
  const tape={},raws={};
  let frozen;
  for(const [probe,caseName] of Object.entries(modes)){
    const dir=path.join(root,reference?'filter-'+probe:'account-3');
    const id=reference?'3187-64':'1827-80';
    const plate=caseName+'-'+id;
    const bytes=meta(dir,plate),r=JSON.parse(bytes);
    const items=JSON.parse(meta(dir,(reference?'check-':'summary-')+id));
    const review=reference?items.review[caseName]:items.cases[caseName];
    const record=digest(bytes);
    assert.equal(record,review.sha);
    assert.equal(r.case,caseName);
    assert.equal(r.seed+'-'+r.samples,id);
    assert.equal(r.tree,true);
    assert.equal(r.device.backend,'CPU');
    const {sha,version,source,size,clamp,samples,seed,device}=r;
    const common={sha,version,source,size,clamp,samples,seed,device};
    if(reference){
      assert.deepEqual(size,[128,64]);
      assert.equal(r.probe,probe);
      assert(r.both&&r.objects&&r.refract);
      assert.equal(r.skyKind,'port');
      assert.equal(r.clamp,0);
      assert.equal(r.straight,['inlet','water'].includes(caseName));
      for(const key of ['sun','sky','blur','volume','diffuse','roughness','wet','straight','factor'])common[key]=r[key];
    }else{
      assert.deepEqual(size,[64,28]);
      assert.deepEqual(r.clip,[256,120,320,148]);
      assert.equal(r.partition.filter,probe==='rebound'?'rest':probe);
      assert.equal(r.partition.returned,probe==='rebound');
      assert.equal(r.partition.bent.sourceCount,0);
      for(const key of ['water','profile','bent'])common[key]=r.partition[key];
      assert.equal(r.sha,JSON.parse(meta(path.join(root,'lightmap-1'),'dawn-2100-680-shelf-mapped.returned')).sha);
    }
    if(!frozen)frozen=common;
    else assert.deepEqual(common,frozen);
    const means={record},values={};
    const groups={sky:'-Natural',sun:'-Source',total:''};
    if(reference)groups.spare='-Spare';
    for(const [kind,suffix] of Object.entries(groups)){
      const sample=raw(dir,plate,r,suffix,mask);
      near(sample.mean,(reference?review[kind][panel]:review[kind]).mean,1e-9);
      values[kind]=sample.a;
      means[kind]=sample.mean;
    }
    if(reference)near(means.total,means.sky+means.sun+means.spare,1e-6);
    else {
      means.spare=means.total-means.sun-means.sky;
      near(means.spare,review.other.mean,1e-9);
    }
    tape[probe]=means;
    raws[probe]=values;
  }
  const {one,cross,rest,rebound}=tape;
  const error=raws.one.sun.map((v,i)=>Math.abs(v-raws.cross.sun[i]-raws.rest.sun[i]));
  const residual={mean:error.reduce((s,v)=>s+v,0)/error.length,peak:Math.max(...error)};
  near(one.sun,cross.sun+rest.sun,2e-6);
  for(const r of [cross,rest]){
    near(one.sky,r.sky,1e-6);
    near(one.spare,r.spare,1e-6);
  }
  if(rebound)near(rebound.sun,rest.sun,1e-6);
  console.log([tag,panel+1,...[one.sun,cross.sun,rest.sun,residual.mean,residual.peak].map(v=>v.toFixed(7))].join(' '));
  return {tag,panel,frozen,tape,residual};
}
function proof(root,patch=false){
  const cards={};
  for(const k of ['linked','water','sealed','inlet','insea']){
    const modes={one:k,cross:k,rest:k};
    cards[k]=[8,72].map((x,i)=>inspect(root,k,modes,grid(128,x,8,48),i,true));
  }
  assert.equal(new Set(Object.values(cards).flat().map(r=>r.frozen.sha)).size,1);
  for(const i of [0,1]){
    const f=Object.fromEntries(Object.entries(cards).map(([k,v])=>[k,v[i].tape]));
    near(f.linked.cross.sun,0);
    near(f.sealed.rest.sun,0,1e-6);
    assert(f.water.cross.sun>.09&&f.water.rest.sun>.075);
    assert(f.inlet.cross.sun>.07&&f.inlet.rest.sun>.037);
    assert(f.insea.cross.sun>.06&&f.insea.rest.sun<.0011);
  }
  const shelf=patch?inspect(root,'step2',{one:'bent',cross:'cross',rest:'rest',rebound:'rebound'},grid(64,0,0,64,28),0,false):null;
  if(shelf)console.table(Object.fromEntries(Object.entries(shelf.tape).map(([k,{record,...rest}])=>[k,rest])));
  return {cards,shelf};
}
if(require.main===module){
  const root=process.argv[2],result=proof(root,process.argv.includes('--patch'));
  const name=result.shelf?'account-3':'filter-one';
  fs.writeFileSync(path.join(root,name,'partition.json'),JSON.stringify(result,null,2)+'\n');
}
module.exports={proof};
