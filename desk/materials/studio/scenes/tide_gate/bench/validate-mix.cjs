'use strict';
// A separate Cycles frame changes light sampling as well as lamp energies.
// Compare fixed regions and the whole print against the preview at its own size.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {contributions,digest}=require('./layers.cjs');
const desk=require('../desk.js');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8'));
const round=v=>+v.toPrecision(5);
const regions={
  frame:[0,0,1,1],star:[.152,.219,.291,.474],panel:[.097,.558,.323,.734],
  cabin:[.538,.529,.683,.646],beacons:[.71,.328,.894,.49],
  sky:[.902,.013,.992,.123],water:[.426,.738,.927,.811],
};
function difference(preview,reference,width,height,[l,t,r,b]){
  const histogram=Array(256).fill(0);
  let total=0,bias=0,n=0;
  for(let y=Math.floor(t*height);y<Math.floor(b*height);y++){
    for(let x=Math.floor(l*width);x<Math.floor(r*width);x++){
      const i=y*width+x;
      for(let j=0;j<3;j++){
        const d=preview[4*i+j]-reference[3*i+j];
        histogram[Math.abs(d)]++;
        total+=Math.abs(d);
        bias+=d;
        n++;
      }
    }
  }
  let sum=0;
  return {mean:round(total/n),bias:round(bias/n),p95:histogram.findIndex(count=>(sum+=count)>=.95*n)};
}

async function validate(dir,tag,out,control=tag+'-unlit'){
  const bundle=path.join(out,'layers.js');
  const spec=json(path.join(out,'meters.json'));
  assert.equal(digest(fs.readFileSync(bundle)),spec.sha256,'Wrong light table');
  require(path.resolve(bundle));
  const baseline=json(path.join(dir,tag+'.json')),test=json(path.join(dir,control+'.json'));
  for(const key of ['seed','size','samples','mood','camera','volumeBounces','device','version',
                     'exposure','clampIndirect','lightgroups','source']) assert.deepEqual(test[key],baseline[key],key);
  const lamps=Object.keys(test.lights).filter(k=>test.lights[k]);
  assert(lamps.length<Object.keys(baseline.lights).length);
  const reference=path.join(dir,control+'.png');
  assert.equal(digest(fs.readFileSync(reference)),test.files[control+'.png']);
  const check=contributions(dir,control,test);
  const mix=await desk.decode(globalThis.TideLayers,test.mood);
  const {width,height}=mix;
  const pixels=new Uint8ClampedArray(width*height*4);
  mix.paint(lamps,pixels);
  const ref=await sharp(reference).removeAlpha().toColourspace('srgb')
    .resize(width,height,{kernel:'lanczos3'}).raw().toBuffer();
  const deltas={};
  for(const [label,rect] of Object.entries(regions)){
    deltas[label]=difference(pixels,ref,width,height,rect);
  }
  console.log(control,lamps,deltas);
  const result={control,lamps,size:[width,height],displayCodeErrors:deltas,regions,reference:check};
  fs.writeFileSync(path.join(out,control+'.json'),JSON.stringify(result,null,2)+'\n');
  return result;
}
if(require.main===module){
  validate(...process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
}
module.exports={validate,difference,regions};
