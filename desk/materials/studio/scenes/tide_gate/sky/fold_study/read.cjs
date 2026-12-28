'use strict';
// Image numbers come from the original 32-bit EXR and 16-bit PNG. The
// lossless 8-bit web copies never enter the measurement path.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {read}=require('../../../trial/surfaces.cjs');
const {hash,json,sharp}=require('../followup/measure.cjs');
const host=process.env.T2_MODEL8||'D:/Constellate-render-cache/TideGate/joint/model-8';
const ref={
  day:'23bb9e3077bc13d7af32c01153b6cd05e3322561db012f73244cb40af95a085a',
  dawn:'fda58a11782edfd39640367a4c1f801e864b62b73e74cbb760c8be71e9571841',
  night:'63183abcec5179a8bb4db566e01dca3a05ff9696957b320ecc7c94075863b668'
};
const crop=[762,9,1002,144], [left,top,right,bottom]=crop;
const w=right-left,h=bottom-top,N=w*h;
const source=file=>path.join(__dirname,'..',file);
const current=s=>{for(const [k,v] of Object.entries(s))assert.equal(hash(source(k)),v,k);};
const tags=['dawn','day','night'].flatMap(m=>(m==='day'?[1827,7319]:[1827]).flatMap(
  s=>['ledge','fold'].map(b=>[b,m,s].join('-'))));
const array=f=>Float64Array.from({length:N},(_,i)=>f(i));
const coords=i=>[i%w+left,Math.floor(i/w)+top];
const index=(x,y)=>(y-top)*w+x-left;
const all=Array.from({length:N},(_,i)=>i);
const Y=(r,g,b)=>.2126*r+.7152*g+.0722*b;
const decoded=v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4;
const mean=a=>a.reduce((s,v)=>s+v,0)/a.length;
const median=a=>{
  const s=a.slice().sort((x,y)=>x-y);
  return .5*(s[Math.floor(s.length/2)]+s[Math.floor((s.length-1)/2)]);
};

function readProbe(root){
  const folder=path.join(root,'field'),file=path.join(folder,'probe.json'),q=json(file);
  assert.deepEqual(q.captures,ref);
  assert.deepEqual(q.crop,crop);
  current(q.source);
  const arrays={};
  for(const [name,digest] of Object.entries(q.arrays)){
    const p=path.join(folder,name);
    assert.equal(hash(p),digest);
    const buf=fs.readFileSync(p);
    const a=name.endsWith('.f32')?new Float32Array(buf.buffer,buf.byteOffset,buf.byteLength/4):buf;
    assert.equal(a.length,N);
    arrays[name.split('.')[0]]=a;
  }
  const masks={};
  for(const [name,n] of Object.entries(q.areas)){
    const ids=all.filter(i=>arrays[name][i]===1);
    assert.equal(n,ids.length);
    masks[name]=ids;
  }
  // Stronger secondary test limited to locations that stay optically thick.
  // This includes candidate geometry but no measured radiance in the mask.
  function minimum(a,i,r){
    let out=1;
    for(let y=-r;y<=r;++y)for(let x=-r;x<=r;++x)out=Math.min(out,a[i+x+w*y]);
    return out;
  }
  masks.retained=masks.interior.filter(i=>arrays.fold[i]>=.72&&minimum(arrays.fold,i,3)>=.48);
  masks.deep6=masks.retained.filter(i=>minimum(arrays.fold,i,6)>=.48);
  masks.deep15=masks.deep6.filter(i=>minimum(arrays.fold,i,15)>=.48);
  masks.recess=masks.interior.filter(i=>arrays.fold[i]<.5);
  const arrayClear=array(i=>1-arrays.ledge[i]);
  masks.clear=masks.sky.filter(i=>minimum(arrayClear,i,15)>.99);
  function checkMask(k){assert(masks[k].length>=80,k);}
  for(const key of Object.keys(masks))checkMask(key);
  return {q,arrays,masks,digest:hash(file)};

}

function reference(mood){
  const file=path.join(host,mood+'.json');
  assert.equal(hash(file),ref[mood]);
  const master=json(file);
  for(const [k,v] of Object.entries(master.source))
    assert.equal(hash(path.join(host,'code/scenes/tide_gate',k)),v,k);
  return master;
}

function check(rec,probe,master){
  const [bank,mood,seed]=rec.tag.split('-');
  assert(tags.includes(rec.tag));
  assert.equal(rec.reference,ref[mood]);
  assert.equal(rec.probe,probe.digest);
  current(rec.studySource);
  assert.deepEqual(rec.crop,crop);
  for(const k of ['mood','size','view','camera','device','version','source','lights','natural','fit',
                   'fittings','craft','lightgroups','objects','faces','vertices','materials','samples',
                   'volumeBounces','clampIndirect','exposure'])assert.deepEqual(rec[k],master[k],k);
  for(const k of ['sky','port','water','focusing'])assert.deepEqual(rec.parts[k],master.parts[k],k);
  assert.equal(rec.parts.sky.treatment,'ledge');
  assert.equal(rec.seed,+seed);
  assert.equal(rec.mood,mood);
  assert.equal(rec.biased,false);
  assert.equal(rec.maxBounces,17);
  assert.equal(rec.look,'AgX - Medium High Contrast');
  assert.equal(rec.field.treatment,bank);
  assert.equal(rec.density,probe.q.graphs[bank][0]);
  for(const k of ['mood','volumes','g','phase','peakPerMetre','boundaryFaces','emitters','state'])
    assert.equal(rec.field[k],rec.parts.sky[k]);
  assert.equal(rec.field.emitters,0);
  assert.equal(rec.field.volumes,42);
  assert.equal(rec.field.boundaryFaces,50);
  if(mood==='day')assert(!Object.values(rec.lights).some(Boolean));
}

async function planes(base,full=false){
  const file=base+'.png',width=full?1024:w,height=full?576:h;
  const raw=read(base+'.exr',width,height);
  const [r,g,b]=['R','G','B'].map(k=>raw['Linear.'+k]);
  const meta=await sharp(file).metadata();
  assert.deepEqual([meta.width,meta.height,meta.channels,meta.depth],[width,height,3,'ushort']);
  const buf=await sharp(file).toColourspace('rgb16').raw({depth:'ushort'}).toBuffer();
  const png=new Uint16Array(buf.buffer,buf.byteOffset,buf.byteLength/2);
  const ix=i=>full?i%w+left+(Math.floor(i/w)+top)*width:i;
  const rgb=[0,1,2].map(c=>array(i=>png[3*ix(i)+c]/65535));
  const result={raw:array(i=>Y(r[ix(i)],g[ix(i)],b[ix(i)])),
    print:array(i=>Y(...rgb.map(channel=>decoded(channel[i])))),
    codes:array(i=>255*Y(...rgb.map(channel=>channel[i]))),
    blueRed:array(i=>255*(rgb[2][i]-rgb[0][i]))};
  for(const values of Object.values(result))assert(values.every(Number.isFinite));
  return result;
}

async function frame(root,tag,probe=readProbe(root)){
  const file=path.join(root,'frames',tag),rec=json(file+'.json');
  assert.equal(rec.tag,tag);
  const master=reference(rec.mood);
  check(rec,probe,master);
  for(const [k,v] of Object.entries(rec.files))assert.equal(hash(path.join(root,'frames',k)),v,k);
  const maps=await planes(file);
  return {rec,maps,master,stamp:hash(file+'.json'),file};
}

function same(a,b){
  const select=rec=>Object.fromEntries(Object.entries(rec).filter(([k])=>!['tag','files','density',
    'startDelay','renderSeconds','switchMs','field','parts'].includes(k)));
  assert.deepEqual(select(a.rec),select(b.rec));
  assert.equal(a.rec.field.treatment,'ledge');
  assert.equal(b.rec.field.treatment,'fold');
  assert.notEqual(a.rec.density,b.rec.density);
  for(const k of ['sky','water','port','focusing'])assert.deepEqual(a.rec.parts[k],b.rec.parts[k]);
}

async function compareHost(f,probe){
  assert.equal(f.rec.seed,1827);
  assert.equal(f.rec.field.treatment,'ledge');
  const root=path.join(host,f.rec.mood);
  const digests={};
  for(const suffix of ['.png','.exr']){
    const name=f.rec.mood+suffix;
    digests[name]=hash(root+suffix);
    assert.equal(digests[name],f.master.files[name]);
  }
  const full=await planes(root,true);
  function compare(k,idx){
    const a=mean(idx.map(i=>full[k][i])),b=mean(idx.map(i=>f.maps[k][i]));
    return {full:a,crop:b,relative:b/a-1,mae:mean(idx.map(i=>Math.abs(f.maps[k][i]-full[k][i])))};
  }
  return {digests,raw:compare('raw',all),codes:compare('codes',all),
          interiorRaw:compare('raw',probe.masks.interior),interiorCodes:compare('codes',probe.masks.interior)};
}

module.exports={hash,json,sharp,host,ref,crop,w,h,N,source,current,tags,array,coords,index,all,mean,median,
                readProbe,reference,check,planes,frame,same,compareHost};
