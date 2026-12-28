'use strict';
// Reopen the groups independently of the original statistics. The exclusion
// applies only to the sun. Compare the effect in the *sky* group at fixed
// card positions, holding all of the amber surfaces and the aperture fixed.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest,planes}=require('./layers.cjs');
const file=(dir,stem)=>fs.readFileSync(path.join(dir,stem+'.json'));
const meta=(dir,stem)=>JSON.parse(file(dir,stem));
const y=[.2126,.7152,.0722];
const near=(a,b,tol=1e-7)=>assert.ok(Number.isFinite(a+b)&&Math.abs(a-b)<tol,a+' != '+b);

function raw(dir,stem,record,name,mask){
  const cols=planes(dir,stem+name,record);
  let sum=0;
  for(const p of mask)sum+=cols.reduce((s,col,i)=>s+y[i]*col[p],0);
  return sum/mask.length;
}
const grid=(width,first,last,left,right)=>{
  const mask=[];
  for(let j=first;j<last;j++)for(let i=left;i<right;i++)mask.push(j*width+i);
  return mask;
};
function cards(root,run){
  const dir=path.join(root,'uniform-'+run);
  const batch=run<9?'1827-80':'954-126';
  const base=meta(dir,'check-'+batch);
  const output={};
  const panels=[grid(128,8,56,8,56),grid(128,8,56,72,120)];
  const notice=['objects','both','tree','skyKind','roughness','seed','samples','version','sha'];
  let common;
  for(const mode of ['linked','water','sealed','inlet','insea']){
    const tag=mode+'-'+batch;
    const record=meta(dir,tag),receipt=base.review[mode];
    assert.equal(digest(file(dir,tag)),receipt.sha);
    assert.deepEqual(record.size,[128,64]);
    assert.equal(record.seed+'-'+record.samples,batch);
    assert.equal(record.case,mode);
    if(!common)common=Object.fromEntries(notice.map(k=>[k,record[k]]));
    for(const k of notice)assert.deepEqual(common[k],record[k]);
    assert.equal(record.straight,['water','inlet'].includes(mode));
    assert.equal(record.volume,mode.startsWith('in')?5:0);
    assert(receipt.maxError<.000005);
    const v={};
    for(const [name,extension] of Object.entries({sky:'-Natural',sun:'-Source',total:'',...(record.objects?{spare:'-Spare'}:{})})){
      const means=panels.map((mask,i)=>{
        const value=raw(dir,tag,record,extension,mask);
        near(value,receipt[name][i].mean,1e-9);
        return value;
      });
      v[name]=[...means,means[1]-means[0]];
    }
    for(const k of [0,1])near(v.total[k],v.sky[k]+v.sun[k]+(v.spare?.[k]||0),1e-6);
    output[mode]=v;
  }
  assert.equal(common.objects,![6,9,10].includes(run));
  assert.equal(common.tree,![7,9,12].includes(run));
  assert.equal(common.both,run===5);
  assert.equal(common.skyKind,run===8?'flat':'port');
  for(const mode of ['linked','sealed','insea'])near(output[mode].sky[2],0,.007);
  for(const mode of ['water','inlet']){
    const delta=output[mode].sky[2];
    if(common.tree&&common.skyKind==='port'&&!common.both)assert(delta>.06&&delta<.10);
    else near(delta,0,.007);
  }
  near(output.linked.sun[1],common.both?output.linked.sun[0]:0,.0001);
  assert(output.sealed.sun[1]>.08);
  return {run,...common,output};
}
function strip(root,id,names){
  const dir=path.join(root,'account-'+id);
  const review=meta(dir,'summary-1827-80');
  assert.deepEqual(review.region,[256,120,320,148]);
  const source=meta(path.join(root,'lightmap-1'),'dawn-2100-680-shelf-mapped.returned');
  assert.equal(review.sha,source.sha);
  const panels={};
  for(const opt of names){
    const tag=opt+'-1827-80',r=meta(dir,tag);
    const expect=review.cases[opt];
    assert.equal(r.case,opt);
    assert.equal(r.sha,source.sha);
    assert.deepEqual(r.clip,review.region);
    assert.deepEqual(r.size,[64,28]);
    assert.equal(r.tree,id===1);
    assert.equal(digest(file(dir,tag)),expect.sha);
    const measurements={};
    for(const [kind,suffix] of [['sky','-Natural'],['sun','-Source'],['total','']]){
      const f=raw(dir,tag,r,suffix,grid(64,0,28,0,64));
      near(f,expect[kind].mean,1e-9);
      measurements[kind]=f;
    }
    measurements.other=measurements.total-measurements.sky-measurements.sun;
    near(measurements.other,expect.other.mean,1e-9);
    panels[opt]=measurements;
  }
  return panels;
}
function audit(root,two=false){
  const refs=[3,5,6,7,8,9,10,11,12].map(i=>cards(root,i));
  assert.equal(new Set(refs.map(r=>r.sha)).size,1);
  const scene=strip(root,1,['native','blocked','mapped','sham']);
  for(const k in scene.sham)near(scene.sham[k],scene.native[k],1e-7);
  near(scene.native.sun,scene.blocked.sun,.00006);
  near(scene.blocked.sun,scene.mapped.sun,1e-7);
  near(scene.native.other,scene.mapped.other,1e-6);
  assert(scene.blocked.sky>scene.native.sky+.014);
  if(two)Object.assign(scene,strip(root,2,['linear','linearoff']));
  return {refs,scene};
}
module.exports={audit,cards,strip};
if(require.main===module){
  const source=audit(process.argv[2],process.argv.includes('--tree'));
  for(const r of source.refs)console.log(r.run,...Object.values(r.output).map(v=>v.sky[2].toFixed(5)));
  console.table(source.scene);
}
