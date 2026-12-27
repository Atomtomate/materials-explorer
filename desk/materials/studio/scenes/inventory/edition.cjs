'use strict';
// A reviewed edition is an optional presentation of the same room and locks.
// Only trusted application setup selects the directory. Requests supply no paths.
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {createHash}=require('node:crypto');
const M=require('../model.js');
const digest=text=>createHash('sha256').update(text).digest('hex');
const valid=hash=>typeof hash==='string'&&/^[a-f0-9]{64}$/.test(hash);

function url({mood:{time,lamp},locks}){
  const u=pathToFileURL(path.join(__dirname,'index.html'));
  const hash=new URLSearchParams({edition:'studies',time,lamp});
  if(locks.length)hash.set('lock',locks.map(k=>k.slice(5)).join(','));
  u.hash=hash.toString().replaceAll('%3A',':').replaceAll('%2C',',');
  return u.href;
}

function create(register,dir=path.resolve(__dirname,'../edition')){
  const review=register.reviews.edition;
  if(!review)return null;
  const read=name=>fs.readFileSync(path.join(dir,'frames',name),'utf8').replace(/\r\n/g,'\n');
  const index=JSON.parse(read('index.json'));
  const {geometrySHA256,sourceSHA256}=review;
  if(index.scene!==M.room.id||index.edition!=='studies'||!valid(sourceSHA256)||sourceSHA256!==index.sourceSHA256)
    throw Error('Star Glass edition sources differ from the review.');
  const picker=require('./revised.js');
  if(!valid(geometrySHA256)||geometrySHA256!==index.fixed?.geometrySHA256||geometrySHA256!==picker.geometrySHA256)
    throw Error('Star Glass geometry differs from the review or object map.');
  const mapped=require('./map.js')(register,picker,require('./assignments.json'));
  // Read only the JSON argument of the bundled dual browser/Node script.
  const script=read('samples.js');
  const data=/\}\)\((\{[\s\S]*\})\);\s*$/.exec(script);
  if(!data||digest(script)!==index.samplesSHA256)throw Error('Star Glass edition samples differ from the pack.');
  const {patches,values}=JSON.parse(data[1]);
  const frames=Object.keys(index.frames).length;
  if(frames!==2*M.entries.length||patches.length!==5)throw Error('Incomplete Star Glass edition.');
  const info=Object.freeze({name:index.name,edition:index.edition,geometrySHA256,sourceSHA256,
    registrationSHA256:index.registrationSHA256,parts:picker.items.length,frames,url:url(M.create())});
  function resolve(current){
    const {spec,frame}=M.resolve(current.spec);
    const sample=values[frame];
    if(current.frame!==frame||!index.frames[frame]||!Array.isArray(sample)||sample.length!==patches.length||
       sample.some(v=>!Number.isFinite(v)||v<0||v>100))throw Error('Invalid Star Glass edition frame.');
    return {preview:'scenes/edition/frames/'+frame+'.webp',url:url(spec),
      relativeLuminancePercent:Object.fromEntries(patches.map(({name},i)=>[name,sample[i]]))};
  }
  return Object.freeze({info,resolve,parts:mapped.parts,shared:mapped.shared,owning:mapped.owning});
}
module.exports={create};
