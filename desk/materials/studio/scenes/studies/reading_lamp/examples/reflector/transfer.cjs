'use strict';
// A separate check across the two studies. It uses no source or camera
// data from the viewer and never starts Blender. The optional PNG mode
// reads the original scratch records. Default mode reads the archives.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {hash}=require('./source.cjs');
const studio=path.resolve(__dirname,'../../../../..');
const sharp=require('node:module').createRequire(path.join(studio,'composer/package.json'))('sharp');
sharp.concurrency(1);
const [mode,one]=process.argv.slice(2);
assert([undefined,'--png'].includes(mode));
assert(!one||['raised','atlas','lowered'].includes(one));
const native=mode==='--png';
const earlier=path.resolve(__dirname,'../../evidence/fitting');
const current=path.join(__dirname,'evidence');
const work=path.join(studio,'.work','study-reading_lamp');
const read=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const records=native?null:[read(path.join(earlier,'measurements.json')),read(path.join(current,'measurements.json')).plates];
const round=x=>+x.toFixed(5);

async function plate(stem,later){
  const home=native?path.join(work,later?'reflector':'spring','plates'):(later?current:earlier);
  const bytes=fs.readFileSync(path.join(home,stem+(native?'.png':'.webp')));
  const d=native?read(path.join(home,stem+'.json')):records[+later][stem];
  const digest=native?d.pngSHA256:(later?d.webpSHA256:d.webp);
  assert.equal(hash(bytes),digest,stem);
  const reg=native?d.registration.maxErrorPx:later?d.maxErrorPx:d.registrationErrorPx;
  assert(reg<=.01&&reg>=0);
  const common={
    fixture:native?hash(JSON.stringify(d.fixture)):d.fixture,backend:native?d.device.backend:d.backend,
    version:native?d.blender:d.renderer,width:d.width,height:d.height,seed:d.seed,
    samples:d.samples??d.spp,denoise:d.denoise??d.denoised,view:d.view??d.transform,look:d.look,
    ev:d.ev??d.exposureEV??d.exposure,angle:d.settings?.angleDeg??d.angleDeg,
    reach:d.settings?.reachMm??d.reachMm,hit:d.beam.hitMm,origin:d.beam.originMm,
    lens:d.beam.lens,panel:d.beam.panelW,leaf:d.beam.page
  };
  if(native)common.registration=d.registration;
  const {data,info}=await sharp(bytes).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[1440,960,3]);
  const [u,v]=d.beam.lens[1],x=Math.round(u*info.width),y=Math.round(v*info.height);
  assert(x>=14&&y>=14&&x<info.width-14&&y<info.height-14);
  let sum=0;
  for(let i=y-14;i<=y+14;i++)for(let j=x-14;j<=x+14;j++){
    const p=(i*info.width+j)*3;
    sum+=.2126*data[p]+.7152*data[p+1]+.0722*data[p+2];
  }
  return {data,digest,common,point:[x,y],value:sum/841};
}

function difference(a,b){
  assert.deepEqual(a.common,b.common);
  let sum=0,n=0,max=0;
  for(let i=0;i<a.data.length;i++){
    const d=Math.abs(a.data[i]-b.data[i]);
    sum+=d;max=Math.max(max,d);if(d)n++;
  }
  return {sameFile:a.digest===b.digest,changedChannels:n,mean:round(sum/a.data.length),max};
}

async function main(){
  console.log(native?'Native PNG':'Archived WebP','· 29 × 29 px target · display Y′');
  for(const [pose,angle] of [['raised',-12],['atlas',0],['lowered',12]]){
    if(one&&one!==pose)continue;
    const steps=[];
    for(const state of ['dark','night']){
      const off=state==='dark',tag=pose+'-'+state+'-beam-';
      const prev=await plate('motion-'+pose+(off?'off':'')+'-revised',false);
      const bell=await plate(tag+'dressed',true);
      assert.deepEqual(prev.common,bell.common);
      const {backend,width,height,seed,samples,angle:actual,panel}=prev.common;
      assert.deepEqual([backend,width,height,seed,samples,actual,panel],['CUDA',1440,960,23,32,angle,off?0:515000]);
      console.log(pose,state,prev.common.leaf,prev.point.join(','),round(prev.value),'→',round(bell.value));
      if(pose==='atlas'){
        const mate=await plate(tag+'fitting',true);
        console.log('Second fitting with and without separate light groups',state,difference(prev,mate));
      }
      steps.push([prev.value,bell.value]);
    }
    const gains=steps[1].map((x,i)=>round(x-steps[0][i]));
    assert(gains.every(y=>y>0));
    console.log('On minus off',...gains);
  }
}
main().catch(e=>{console.error(e);process.exitCode=1;});
