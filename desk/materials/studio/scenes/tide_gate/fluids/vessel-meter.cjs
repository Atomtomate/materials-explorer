'use strict';
// Reuse the retained reading test. Verify against original files before display transforms.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {read}=require('../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {inspect,average,linear,lab}=require('./host-meter.cjs');
const {locate}=require('./locate.cjs');
const original=require('./host-measurements.json'),slots=require('./light-measurements.json');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const quantile=(a,t)=>a.slice().sort((x,y)=>x-y)[Math.floor(t*(a.length-1))];
const spread=a=>quantile(a,.95)-quantile(a,.05);
const median=a=>quantile(a,.5);
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const round=(k,v)=>typeof v==='number'?Number(v.toPrecision(8)):v;
const store=(file,value)=>fs.writeFileSync(file,JSON.stringify(value,round,2)+'\n');
const dest=path.join(__dirname,'vessel-plates');

async function load(dir,tag){
  const file=ext=>path.join(dir,tag+'.'+ext);
  const rec=JSON.parse(fs.readFileSync(file('json'),'utf8'));
  const [w,h]=rec.size;
  assert.equal(hash(file('exr')),rec.raw);
  assert.equal(hash(file('png')),rec.png);
  for(const [name,sum] of Object.entries(rec.source))assert.equal(hash(path.join(__dirname,name)),sum);
  const ch=read(file('exr'),w,h);
  const rawPixel=i=>['R','G','B'].map(c=>ch['Linear.'+c][i]);
  const raw=average(w,h,rawPixel);
  const {data:rgb,info}=await sharp(file('png')).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[w,h,3]);
  const pixel=i=>[0,1,2].map(c=>linear(rgb[3*i+c]/255));
  const display=average(w,h,pixel);
  return {rec,raw,display,rawPixel,pixel,png:file('png')};
}

function match(a,b){
  for(const k of ['host','hostSources','omitted','samples','seed','version','device','size',
      'eye','lens','rotation','origin','gate','sky','workLamp','roi'])assert.deepEqual(a[k],b[k]);
  for(const k of ['active','redAreaRadiance','scale','oldTotal','newTotal','readback','emitters'])
    assert.deepEqual(a.model[k],b.model[k]);
  assert.equal(b.workLamp,b.mood!=='day');
  assert.equal(b.workLamp,b.model.active);
  assert.equal(b.model.emitters.length,b.workLamp?5:0);
  assert(Math.abs(b.model.oldTotal-b.model.readback)<1e-7);
}

// Shallow line scan through 75% of each diameter. Track a persistent sharp
// edge independently of the position or tilt of each slot. A glint confined
// to one small part of the glass does not score as a full-height edge.
function cylinder(rec,display,name){
  const {centre:[x,y],halfWidth:R,axis}=rec.roi[name];
  const py=(y-axis[1])/10;
  const L=(i,j,dy)=>lab(display(i,j,.5,dy))[0];
  const depth=name==='Oil'?143:80;
  const headroom=name==='Oil'?70:101;
  const line=mm=>{
    const v=[];
    for(let i=Math.round(-.8*R);i<=Math.round(.8*R);i++)
      v.push(L(x+i,y-mm*py,1.25));
    return v;
  };
  const med=mm=>median(line(mm));
  const foot=Array.from({length:14},(_,i)=>med(i-depth));
  const head=line(22),body=line(-12);
  // Measure broad roll-off separately from a narrow, persistent edge.
  const sweep=[];
  for(let i=18;i<=depth-18;i+=2){
    const side=sign=>lab(display(x+sign*.4*R,y+i*py,.075*R,py*1.5))[0];
    sweep.push(side(1)-side(-1));
  }
  const M=65,N=Math.floor(.75*R);
  const edges=Array.from({length:M},(_,row)=>{
    const yy=y+py*(15+row/(M-1)*(depth-32));
    return Array.from({length:2*N+1},(_,i)=>Math.abs(L(x-N+i-1,yy,.8)-L(x-N+i+1,yy,.8)));
  });
  // A single reflected boundary can score as a strong edge. A false
  // pointer should also be lighter than *both* of its immediate flanks.
  const peaks=Array.from({length:M},(_,row)=>{
    const yy=y+py*(15+row/(M-1)*(depth-32));
    return Array.from({length:2*N+1},(_,i)=>{
      const u=x-N+i;
      return L(u,yy,.8)-Math.max(L(u-.1*R,yy,.8),L(u+.1*R,yy,.8));
    });
  });
  let sustained=0,run=0,ridge=0,edgePosition=null,ridgePosition=null;
  for(let i=0;i<=2*N;i++){
    for(let j=0;j<=2*N;j++){
      if(Math.abs(j-i)>.36*R)continue;
      const along=edges.map((row,t)=>row[Math.round(i+t*(j-i)/(M-1))]);
      const high=quantile(along,.25);
      if(high>sustained){
        sustained=high;
        edgePosition=[i-N,j-N];
      }
      const pulse=quantile(peaks.map((row,t)=>row[Math.round(i+t*(j-i)/(M-1))]),.25);
      if(pulse>ridge){
        ridge=pulse;
        ridgePosition=[i-N,j-N];
      }
      run=Math.max(run,along.filter(v=>v>=8).length/M);
    }
  }
  return {sustained,run,ridge,edgePosition,ridgePosition,
    bodySweep:median(sweep),headMedian:median(head),headSpread:spread(head),
    headLower:med(12),headUpper:med(headroom-12),headFade:med(12)-med(headroom-12),
    bodyMedian:median(body),bodySpread:spread(body),heelPeakOverBody:Math.max(...foot)-med(18-depth)};
}

function meter(frame){
  const {rec,display,raw}=frame;
  const m=inspect(rec,raw,display);
  const a={location:locate(rec,display)};
  for(const key of ['Oil','Aqua'])a[key]={...m[key],...cylinder(rec,display,key)};
  for(const gate of ['detail','gate1600','gate1024']){
    const {passed,C,dL}=m[gate];
    a[gate]={passed,C,dL};
  }
  a.exteriorY=m.exteriorY;
  return a;
}

async function archive(png,name){
  fs.mkdirSync(dest,{recursive:true});
  const file=path.join(dest,name+'.webp');
  // The target rim is only a few pixels wide. Retain every 8-bit RGB value
  // used by the print meter, including the neutral control and close crops.
  await sharp(png).webp({lossless:true,effort:4}).toFile(file);
  const bytes=p=>sharp(p).removeAlpha().raw().toBuffer();
  assert((await bytes(file)).equals(await bytes(png)));
  return hash(file);
}

async function compare(root,dir,variant,shots,save=false){
  const result={};
  for(const shot of shots){
    const tag=shot+'-'+variant,actual=variant==='light'?shot+'-sleeve':tag;
    const a=await load(path.join(root,'arc1'),shot+'-arc');
    const b=variant==='arc'?a:await load(path.join(root,dir),actual);
    const rec=b.rec;
    assert.equal(a.rec.raw,original.frames[shot+'-arc'].raw);
    if(variant==='light')assert.equal(rec.raw,slots[tag].raw);
    match(a.rec,rec);
    const m=meter(b);
    const brief=q=>[q.dE,q.colourFraction,q.strongestEdge_mm,q.headMedian,
      q.bodySpread,q.heelPeakOverBody,q.sustained,q.run,q.bodySweep].map(v=>v.toFixed(2)).join('/');
    console.log(tag,brief(m.Oil),brief(m.Aqua),m.detail.passed,m.gate1600.passed,m.gate1024.passed);
    result[tag]={raw:rec.raw,png:rec.png,arc:shot+'-arc',model:rec.model,source:rec.source,meter:m};
    if(save && !['arc','light'].includes(variant))result[tag].plate=await archive(b.png,tag);
  }
  return result;
}

function reduction(before,after){
  match(before.rec,after.rec);
  assert.deepEqual(before.rec.model.fixedMeshes,after.rec.model.fixedMeshes);
  for(const key of ['heel','wings','divisions','scatter_mm_inv','oilBoss_deg',
                    'maximumOpal_mm','smokeLoss_m_inv','halfAngle_deg'])
    assert.deepEqual(before.rec.model.fitting[key],after.rec.model.fitting[key]);
  // Compare the entire visible barrel between seats. Preserve bubble, rim,
  // highlight and meniscus pixels. Camera and sampling conditions are paired.
  const result={};
  for(const key of ['Oil','Aqua']){
    const r=after.rec,roi=r.roi[key],R=roi.halfWidth;
    const [x,y]=roi.centre,step=(y-roi.axis[1])/10;
    const down=key==='Oil'?143:80,up=key==='Oil'?70:101;
    const dx=Math.abs(roi.axis[0]-x);
    assert(dx<.1);
    const values=[];
    for(let j=Math.ceil(y-up*step);j<y+down*step;j++){
      const centre=x+(roi.axis[0]-x)*(y-j)/(10*step);
      for(let i=Math.ceil(centre-R);i<centre+R;i++){
        const index=i+j*r.size[0];
        const a=lab(before.pixel(index)),b=lab(after.pixel(index));
        values.push(Math.hypot(...a.map((v,k)=>v-b[k])));
      }
    }
    result[key]={pixels:values.length,median:median(values),p95:quantile(values,.95),
      p99:quantile(values,.99),above5:values.filter(t=>t>=5).length};
  }
  return result;
}

module.exports={hash,load,match,meter,compare,archive,store,mean,median,spread,quantile,reduction};
if(require.main===module){
  const [root,dir,variant,...shots]=process.argv.slice(2);
  assert(shots.length);
  compare(root,dir,variant,shots).catch(e=>{console.error(e);process.exitCode=1;});
}
