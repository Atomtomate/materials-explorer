'use strict';
// A conservative spread after the scene has been rendered. No threshold.
// Each channel is a convex combination of the direct pixel and four
// symmetric separable filters with half-pixel reflection at both edges.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {digest,planes}=require('./layers.cjs');
const {transform,model,spread}=require('../desk.js');
const {stats}=require('./mosaic.cjs');
const contents=(d,n)=>fs.readFileSync(path.join(d,n));
const json=(d,n)=>JSON.parse(contents(d,n+'.json'));
const windows=[
  ['Star centre',229,187,0,9],['Star points',229,187,28,40],['Round the star',229,187,45,63],
  ['Near the lamp',118,400,22,32],['Below the lamp',118,400,36,52],
  ['Distant blue tower',828,253,5,12],['Bright gate light',716,215,7,18],
  ['Nearest buoy',937,326,14,24],['Gold in water',891,425,36,67],
  ['Far bank',782,278,8,19],['Wet wood',485,539,1,13]];
const sum=v=>v.reduce((s,n)=>s+n,0);
function selfCheck(){
  const w=93,h=55,s=model(w);
  const flat=new Float64Array(w*h).fill(.25);
  for(const z of spread(flat,w,h,s))assert(Math.abs(z-.25)<1e-12);
  for(const i of [0,1,w-1,w,2744,w*h-1]){
    const imp=new Float64Array(w*h);
    imp[i]=1;
    const a=spread(imp,w,h,s);
    assert(Math.min(...a)>-1e-12);
    assert(Math.abs(sum(a)-1)<1e-12);
    if(!i)assert(Math.abs(a[w*h-1])<1e-14);
  }
  const w2=255,h2=187,n=w2*h2,mid=n>>1,a=new Float64Array(n);
  a[mid]=1;
  for(const l of model(w2)){
    const beam=spread(a,w2,h2,[{...l,weight:1}]);
    let moment=0;
    for(let i=0;i<n;i++){
      assert(Math.abs(beam[i]-beam[n-i-1])<1e-12);
      moment+=beam[i]*(i%w2-(w2>>1))**2;
    }
    assert(Math.abs(moment-l.sigma**2)<1e-8);
  }
}
function annuli(w,h){
  return windows.map(([name,x,y,a,b])=>{
    const positions=[];
    const scale=w/1024;
    for(let j=Math.max(0,Math.floor(scale*(y-b)));j<=Math.min(h-1,Math.ceil(scale*(y+b)));j++){
      for(let i=Math.max(0,Math.floor(scale*(x-b)));i<=Math.min(w-1,Math.ceil(scale*(x+b)));i++){
        const d=((i+.5)/scale-x)**2+((j+.5)/scale-y)**2;
        if(d>=a*a&&d<b*b)positions.push(j*w+i);
      }
    }
    return {name,x,y,a,b,positions};
  });
}
async function run(root,label,tag,out,options={}){
  selfCheck();
  const dir=path.join(root,label),meta=json(dir,tag);
  const profile=json(path.join(root,'calibration'),'AgX');
  const bytes=contents(path.join(root,'calibration'),'AgX.png');
  assert.equal(digest(bytes),profile.sha256);
  const cube=await sharp(bytes).removeAlpha().raw().toBuffer(),write=transform(profile,cube);
  assert.equal(meta.version,profile.version);
  assert.equal(meta.exposure,0);assert.equal(meta.view,'inlet');assert(!meta.clip);
  const [w,h]=meta.size,lens=meta.camera[2],n=w*h;
  assert.equal(h*16,w*9);
  const origin=options.raw||!meta.files[tag+'-print.exr']?tag:tag+'-print';
  const base=planes(dir,origin,meta),lenses=model(w,lens),channels=[];
  for(const raw of base){
    let dropped=0;
    const v=Float64Array.from(raw,x=>{
      assert(Number.isFinite(x));
      if(x<0)dropped-=x;
      return Math.max(0,x);
    });
    const tail=spread(v,w,h,lenses);
    const i=sum(v),o=sum(tail);
    const residual=Math.abs(o-i)/i;
    assert(residual<1e-10);
    channels.push({input:v,tail,budget:i,residual,dropped});
  }
  const sampling=annuli(w,h),dest=path.join(root,out);
  fs.mkdirSync(dest,{recursive:true});
  const result={label,tag,origin,sha:meta.files[origin+'.exr'],profile:profile.sha256,size:meta.size,
                lenses,checks:channels.map(({input,tail,...rest})=>rest),states:{}};
  const wants=options.values||[0,.01,.04,.12];
  const y=(r,g,b)=>.2126*r+.7152*g+.0722*b;
  let zero;
  for(const f of wants){
    assert(f>=0&&f<=1);
    const pixels=Buffer.alloc(4*n),luma=new Float32Array(n),codes=new Float32Array(n);
    const [red,green,blue]=channels;
    for(let i=0;i<n;i++){
      const r=(1-f)*red.input[i]+f*red.tail[i],g=(1-f)*green.input[i]+f*green.tail[i],b=(1-f)*blue.input[i]+f*blue.tail[i];
      luma[i]=y(r,g,b);
      write(Math.max(0,r),Math.max(0,g),Math.max(0,b),pixels,4*i);
      codes[i]=y(pixels[4*i],pixels[4*i+1],pixels[4*i+2]);
    }
    if(f===0)zero=codes;
    const id=tag+'-'+Math.round(1000*f),name=id+'.png';
    const png=await sharp(pixels,{raw:{width:w,height:h,channels:4}}).removeAlpha().png().toBuffer();
    fs.writeFileSync(path.join(dest,name),png);
    const readings=[];
    for(const {positions,...info} of sampling){
      const metric=a=>stats(positions.map(i=>a[i]));
      const shift=stats(positions.map(i=>codes[i]-zero[i]));
      readings.push({...info,linear:metric(luma),display:metric(codes),shift});
    }
    const s=result.states[id]={f,name,sha:digest(png),readings};
    if(f===0&&origin!==tag){
      const shot=await sharp(contents(dir,tag+'.png')).removeAlpha().raw().toBuffer();
      let error=0,maximum=0;
      for(let i=0;i<n;i++)for(let k=0;k<3;k++){
        const v=Math.abs(shot[i*3+k]-pixels[i*4+k]);
        error+=v;maximum=Math.max(maximum,v);
      }
      s.reference={mae:error/(3*n),maximum};
    }
    console.log(id,readings.map(t=>t.display.mean.toFixed(1)).join(' '),s.reference??'');
  }
  console.log(origin,'mean Y in rings from star to dock. Sum residual',Math.max(...result.checks.map(t=>t.residual)));
  fs.writeFileSync(path.join(dest,tag+'-scattered.json'),JSON.stringify(result,null,2)+'\n');
  return result;
}
async function main(){
  const [root,label,out,...tags]=process.argv.slice(2);
  assert(tags.length);
  for(const tag of tags)await run(root,label,tag,out);
}
module.exports={selfCheck,model,spread,annuli,run};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
