'use strict';
// A flat interface gives a fixed receiver mask for every optical variant.
// It cannot identify a tread at each rippled pixel. Keep these masks well
// within the bands and describe their statistics as estimates for the areas.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {read}=require('../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const mean=x=>x.reduce((s,v)=>s+v,0)/x.length;
const sub=(x,b)=>x.map((v,i)=>v-b[i]);
const norm=x=>x.map(v=>v/Math.hypot(...x));
const corr=(x,y)=>{
  const a=mean(x),b=mean(y);
  let u=0,v=0,w=0;
  for(let i=0;i<x.length;i++){
    const c=x[i]-a,d=y[i]-b;
    u+=c*c;v+=d*d;w+=c*d;
  }
  return u*v ? w/Math.sqrt(u*v) : null;
};
function stats(arr){
  const n=arr.length;
  assert(n && arr.every(Number.isFinite));
  const mu=mean(arr),sorted=arr.slice().sort((a,b)=>a-b);
  const [p05,p10,mid,p90,p95,p99]=[.05,.10,.5,.90,.95,.99].map(q=>sorted[Math.round(q*(n-1))]);
  return {n,mean:mu,sd:Math.sqrt(mean(arr.map(x=>(x-mu)**2))),
    p05,p10,mid,p90,p95,p99,max:sorted.at(-1),min:sorted[0]};
}
function masks(rec){
  const {camera:[eye,target,f],size:[w,h],parts:{water, gardens:{shelf}}}=rec;
  const {skew,stairs}=shelf.stairs ? shelf : {skew:.34,stairs:[[3.23,.14],[4.27,.35],[5.25,.61],[6.10,.93]]};
  const v=norm(sub(target,eye)),r=norm([v[1],-v[0],0]),up=[r[1]*v[2],-r[0]*v[2],r[0]*v[1]-r[1]*v[0]];
  const [rx,ry]=rec.parts.port.rod;
  const rows=stairs.map(([end,depth],j)=>({name:'Flight '+(j+1),depth,indices:[]}));
  const deep={name:'Open water',depth:null,indices:[]};
  const used=new Uint8Array(w*h);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    const u=(x+.5)/w,t=(y+.5)/h;
    const d=norm(v.map((k,i)=>k+36/f*((u-.5)*r[i]+(.5-t)*h/w*up[i])));
    if(d[2]>=-.01)continue;
    // Avoid the staff and a narrow margin around its cast metal bands.
    const uRod=((rx-eye[0])*d[0]+(ry-eye[1])*d[1])/(d[0]*d[0]+d[1]*d[1]);
    if(uRod>0 && eye[2]+d[2]*uRod>-.45 &&
        Math.hypot(eye[0]+uRod*d[0]-rx,eye[1]+uRod*d[1]-ry)<.149)continue;
    const sx=eye[0]-eye[2]*d[0]/d[2],sy=eye[1]-eye[2]*d[1]/d[2];
    const q=Math.sqrt(water.ior**2-d[0]**2-d[1]**2);
    for(const [j,[end,dep]] of stairs.entries()){
      const a=sx+dep*d[0]/q,b=sy+dep*d[1]/q,k=b-skew*(a-.9);
      if(shelf.ends){
        const [left,right]=shelf.ends[j],back=shelf.back[j];
        if(a<=left || a>=right || k<end || k>=back)continue;
        if(a>left+.21&&a<right-.14&&k>end+.443&&k<back-.105&&Math.hypot(a-rx,b-ry)>.248){
          rows[j].indices.push(y*w+x);used[y*w+x]=j+1;
        }
        break;
      }
      if(a<=.9 || a>=5 || b<2.45 || k>end || (j && k<=stairs[j-1][0]))continue;
      if(a>2.42 && a<4.8 && b>2.58 && k<end-.443 && (!j || k>stairs[j-1][0]+.141)){
        rows[j].indices.push(y*w+x);used[y*w+x]=j+1;
      }
      break;
    }
    // Remote surface in this particular camera, outside the water exit mask.
    if(rec.view==='inlet' && u>.697 && u<.739 && t>.672 && t<.712&&!used[y*w+x]){
      deep.indices.push(y*w+x);used[y*w+x]=5;
    }
    if(rec.view==='shelf' && u>.018 && u<.182 && t>.024 && t<.131){
      assert(!used[y*w+x]);deep.indices.push(y*w+x);used[y*w+x]=5;
    }
  }
  if(deep.indices.length)rows.push(deep);
  return {rows,used};
}
function load(root,name){
  const rec=JSON.parse(fs.readFileSync(path.join(root,name+'.json'),'utf8'));
  const [w,h]=rec.size;
  const file=ext=>{
    const loc=path.join(root,name+'.'+ext);
    assert.equal(hash(loc),rec.files[path.basename(loc)]);
    return loc;
  };
  const raw=read(file('exr'),w,h);
  const pixels=Float32Array.from(raw['Linear.R'],(red,i)=>.2126*red+.7152*raw['Linear.G'][i]+.0722*raw['Linear.B'][i]);
  const png=file('png');
  return sharp(png).removeAlpha().toColourspace('srgb').raw().toBuffer().then(codes=>{
    assert.equal(codes.length,w*h*3);
    return {name,rec,pixels,codes,display:Float32Array.from(pixels,(_,i)=>
      .2126*codes[3*i]+.7152*codes[3*i+1]+.0722*codes[3*i+2])};
  });
}
function changes(a,b){
  const delta=sub(b,a);
  return {a:stats(a),b:stats(b),difference:stats(delta),absolute:stats(delta.map(Math.abs)),
    corr:corr(a,b)};
}
function report(all,meter){
  const data={};
  for(let k=0;k<all.length;k+=2){
    const a=all[k],b=all[k+1];
    const mask=meter.indices;
    data[a.name+' → '+b.name]={};
    for(const axis of ['pixels','display']){
      const x=mask.map(i=>a[axis][i]),y=mask.map(i=>b[axis][i]);
      data[a.name+' → '+b.name][axis]=changes(x,y);
    }
  }
  const repeats={};
  if(all.length===4)for(const axis of ['pixels','display']){
    const [a,b,c,d]=all.map(frame=>meter.indices.map(i=>frame[axis][i]));
    const one=sub(b,a),two=sub(d,c);
    repeats[axis]={deltaCorrelation:corr(one,two),deltaSigned:mean(one.map((v,i)=>v*two[i])),
      repeatError:stats(sub(two,one).map(Math.abs)),control:changes(a,c).absolute};
  }
  return {name:meter.name,depth:meter.depth,n:meter.indices.length,data,repeats};
}
async function run(root,tags){
  assert([2,4].includes(tags.length));
  const frames=[];
  for(const name of tags)frames.push(await load(root,name));
  const ref=frames[0].rec;
  assert(['shelf','inlet'].includes(ref.view));
  for(const [i,{rec}] of frames.entries()){
    for(const k of ['version','device','mood','size','exposure','samples','natural','camera','volumeBounces','lights','fit','fittings','craft','source']){
      assert.deepEqual(rec[k],ref[k],k);
    }
    assert.equal(rec.seed,frames[i-i%2].rec.seed);
    for(const key of Object.keys(ref.parts).filter(k=>k!=='focusing')){
      assert.deepEqual(rec.parts[key],ref.parts[key],key);
    }
    if(i%2)assert.deepEqual(rec.parts.focusing.harmonics,frames[i-1].rec.parts.focusing.harmonics);
  }
  if(frames.length===4)assert.notEqual(ref.seed,frames[2].rec.seed);
  const {rows,used}=masks(ref);
  const measured=rows.map(m=>report(frames,m));
  const out=path.join(root,tags[1]+'-meter');
  const [width,height]=ref.size;
  const ink=[[0,0,0],[201,51,39],[25,201,156],[205,141,8],[21,109,245],[91,39,204]];
  const covered=Buffer.from(frames[0].codes);
  for(let j=0;j<used.length;j++)if(used[j]){
    for(let i=0;i<3;i++)covered[3*j+i]=Math.round(covered[3*j+i]*.42+.58*ink[used[j]][i]);
  }
  await sharp(covered,{raw:{width,height,channels:3}}).png().toFile(out+'.png');
  const result={method:'Fixed Snell masks for flat water, inside the estimated tread boundaries. Raw Rec. 709 Y and display code Y′.',
    tags,camera:ref.camera,size:ref.size,seeds:frames.map(f=>f.rec.seed),device:ref.device,measured};
  fs.writeFileSync(out+'.json',JSON.stringify(result,null,2)+'\n');
  for(const m of measured){
    const {pixels:p,display:d}=Object.values(m.data)[0];
    console.log(m.name,m.n,'linear mean',p.a.mean.toFixed(5),p.b.mean.toFixed(5),
      'SD',p.a.sd.toFixed(4),p.b.sd.toFixed(4),'display abs Δ mean / p95',d.absolute.mean.toFixed(2),d.absolute.p95.toFixed(2),
      'repeat correlation',m.repeats.display?.deltaCorrelation?.toFixed(3)??'–');
  }
}
if(require.main===module)run(process.argv[2],process.argv.slice(3)).catch(e=>{console.error(e);process.exitCode=1;});
module.exports={load,stats,masks,run};
