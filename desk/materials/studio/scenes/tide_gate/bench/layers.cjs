'use strict';
// Make the browser light desk from scene-linear passes. Never subtract display codes.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {deflateSync}=require('node:zlib');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {read}=require('../../trial/surfaces.cjs');
const desk=require('../desk.js');
const digest=b=>createHash('sha256').update(b).digest('hex');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const round=v=>+v.toPrecision(6);
const pack=b=>deflateSync(b,{level:9}).toString('base64');

function planes(dir,name,record) {
  const file=path.join(dir,name+'.exr');
  assert.equal(digest(fs.readFileSync(file)),record.files[path.basename(file)],file);
  const channels=read(file,...record.size);
  return ['R','G','B'].map(k=>channels['Linear.'+k]);
}

function reduce(p,size,factor) {
  const [width,height]=size, w=width/factor,h=height/factor;
  const samples=new Float32Array(w*h*3);
  assert(Number.isInteger(w)&&Number.isInteger(h));
  for (let y=0;y<height;y++) {
    for(let x=0;x<width;x++) {
      const j=y*width+x;
      const i=3*((y/factor|0)*w+(x/factor|0));
      for(let k=0;k<3;k++) {
        const value=p[k][j];
        assert(Number.isFinite(value));
        samples[i+k]+=Math.max(0,value)/(factor*factor);
      }
    }
  }
  return samples;
}

function encode(f,w,h,profile,steps,ceiling) {
  const length=w*h*3;
  const temp=new Uint16Array(w*3);
  const result=Buffer.alloc(length*2);
  for(let i=0;i<length;i++){
    const col=i%(w*3);
    const value=Math.round(steps*Math.log2(1+profile.base*f[i])/profile.stops);
    if(!Number.isFinite(value)||value<0||value>ceiling)throw Error('Refusing to clip a source before the lens');
    const delta=value-(col<3?0:temp[col-3]);
    temp[col]=value;
    result[i]=delta&255;
    result[length+i]=(delta>>>8)&255;
  }
  return pack(result);
}

function contributions(dir,tag,record) {
  const [w,h]=record.size;
  const sums=new Float64Array(3*w*h),stats={};
  for(const name of record.lightgroups) {
    const p=planes(dir,tag+'-'+name,record);
    let sum=0,peak=0,n=0;
    for(let j=0;j<w*h;j++) {
      const v=.2126*p[0][j]+.7152*p[1][j]+.0722*p[2][j];
      if(v>.001)n++;
      sum+=v;
      peak=Math.max(peak,v);
      for(let c=0;c<3;c++) sums[3*j+c]+=p[c][j];
    }
    const active=name==='Natural'||record.lights[name];
    if(!active) assert.equal(peak,0,'Disabled circuit leaked '+name);
    else assert(n>0,'Missing contribution from '+name);
    stats[name]={meanY:round(sum/(w*h)),maxY:round(peak),pixelsOver001:n};
  }
  const combined=planes(dir,tag,record);
  let mae=0,max=0;
  for(let j=0;j<w*h;j++) {
    for(let c=0;c<3;c++) {
      const x=Math.abs(sums[3*j+c]-combined[c][j]);
      max=Math.max(max,x);
      mae+=x;
    }
  }
  mae/=3*w*h;
  assert(mae<1e-5,'Combined pass differs from light sum, '+mae);
  return {stats,meanResidual:round(mae),maxResidual:round(max)};
}

function make(dir,tag,meta,profile,factor,preview=false) {
  const [w,h]=meta.size.map(n=>n/factor);
  // Same quantisation below white. Keep 16 extra stops for spreading very bright glints.
  const steps=1023,ceiling=steps*2;
  const source=preview?tag:tag+'-print';
  const total=reduce(planes(dir,source,meta),meta.size,factor);
  if(meta.mood==='day'){
    assert(!Object.values(meta.lights).some(Boolean));
    return {size:[w,h],steps,ceiling,lens:meta.camera[2],groups:{Natural:encode(total,w,h,profile,steps,ceiling)}};
  }
  const sum=new Float32Array(3*w*h),passes={},groups={};
  for(const group of meta.lightgroups) {
    const x=reduce(planes(dir,source+'-'+group,meta),meta.size,factor);
    passes[group]=x;
    for(let i=0;i<sum.length;i++) sum[i]+=x[i];
  }
  // Estimate non-negative shares using equally filtered passes. Reconcile
  // with the denoised Combined result so all switches together reproduce it.
  for(const [name,frame] of Object.entries(passes)) {
    for(let i=0;i<frame.length;i++) {
      const share=sum[i]>1e-9 ? frame[i]/sum[i] : Number(name==='Natural');
      frame[i]=share*total[i];
    }
    groups[name]=encode(frame,w,h,profile,steps,ceiling);
  }
  return {size:[w,h],steps,ceiling,lens:meta.camera[2],groups};
}

async function check(set,mood,dir,tag,meta,factor,out) {
  const state=await desk.decode(set,mood);
  const width=state.width,height=state.height;
  const pixels=new Uint8ClampedArray(width*height*4);
  const enabled=Object.keys(meta.lights).filter(k=>meta.lights[k]);
  state.paint(enabled,pixels);
  const png=sharp(Buffer.from(pixels),{raw:{width,height,channels:4}});
  await png.png().toFile(path.join(out,tag+'-assembled.png'));
  // Compare at display size with an independently decoded AgX reference.
  const ref=await sharp(path.join(dir,tag+'.png')).removeAlpha().toColourspace('srgb')
    .resize(width,height,{kernel:'lanczos3'}).raw().toBuffer();
  const hist=new Array(256).fill(0);
  let sum=0;
  for(let i=0;i<width*height;i++) for(let c=0;c<3;c++) {
    const distance=Math.abs(ref[3*i+c]-pixels[4*i+c]);
    hist[distance]++;
    sum+=distance;
  }
  let cumulative=0;
  const p95=hist.findIndex(n=>(cumulative+=n)>=ref.length*.95);
  const error={meanDisplayDelta:round(sum/ref.length),p95DisplayDelta:p95,reduction:factor};
  // Resizing before and after the look differs at narrow bright silhouettes.
  if(factor===1) assert(error.meanDisplayDelta<1.6&&p95<4,JSON.stringify(error));
  console.log(mood,error);
  state.paint([],pixels);
  await sharp(Buffer.from(pixels),{raw:{width,height,channels:4}}).png().toFile(path.join(out,tag+'-natural.png'));
  return error;
}

async function build(calibration,dir,out,tags,factor=1,preview=false) {
  fs.mkdirSync(out,{recursive:true});
  const profile=json(path.join(calibration,'AgX.json'));
  const file=path.join(calibration,'AgX.png');
  assert.equal(profile.sha256,digest(fs.readFileSync(file)));
  const cube=await sharp(file).removeAlpha().raw().toBuffer();
  const data={profile,cube:pack(cube),moods:{}}, stats={};
  for(const tag of tags) {
    const meta=json(path.join(dir,tag+'.json')),mood=meta.mood;
    assert.equal(profile.version,meta.version);
    assert(['night','dawn','day'].includes(mood)&&!data.moods[mood]);
    stats[mood]=contributions(dir,tag,meta);
    const filtered=Object.hasOwn(meta.files,tag+(mood==='day'?'-print.exr':'-print-Natural.exr'));
    if(!filtered) assert(preview&&factor>1,'Use pixel averaging for unfiltered working previews');
    stats[mood].filtered=filtered;
    data.moods[mood]=make(dir,tag,meta,profile,factor,!filtered);
    stats[mood].preview=await check(data,mood,dir,tag,meta,factor,out);
    console.log(mood,'residual',stats[mood].meanResidual);
  }
  const content='globalThis.TideLayers='+JSON.stringify(data)+';\n';
  const save=(file,data)=>fs.writeFileSync(path.join(out,file),data);
  save('layers.js',content);
  save('meters.json',JSON.stringify({preview,lens:Object.keys(stats),sha256:digest(content),bytes:Buffer.byteLength(content),stats},null,2)+'\n');
  console.log('Layer bundle',Buffer.byteLength(content),'bytes');
}
if(require.main===module) {
  const [calibration,dir,out,factor,...tags]=process.argv.slice(2);
  if(!tags.length||!['1','2','3'].includes(factor)) throw Error('Expected CALIBRATION DIR OUT REDUCTION TAG [TAG…]');
  const draft=tags.includes('--draft');
  build(calibration,dir,out,tags.filter(k=>k!=='--draft'),+factor,draft).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={contributions,planes,digest,build};
