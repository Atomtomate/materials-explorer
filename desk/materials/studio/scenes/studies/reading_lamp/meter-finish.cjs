'use strict';
// Approximate display-space measurements on the 18× lamp window at three scales.
// Optional PNG probes need finish.py outputs in the study's scratch directory.
const fs = require('node:fs');
const path = require('node:path');
const assert = require('node:assert/strict');
const sharp = require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const dir = path.join(__dirname,'evidence/finish');
const scratch = path.join(__dirname,'../../../.work/study-reading_lamp/finish');
const earlier = path.join(__dirname,'../../inventory/proofs/lamp-hem-early.webp');
const sizes=[1584,894,390];
const views=['earlier','dawn-current','dawn-rough','dawn-formed','dawn-pooled','dawn-coined',
  'rake-current','rake-formed','rake-pooled','rake-coined'];
const round = v=>Number(v.toFixed(2));
const average = a=>a.reduce((s,n)=>s+n,0)/a.length;
const sd = a=>{const m=average(a);return Math.sqrt(average(a.map(n=>(n-m)**2)))};
const top = x=>535+.037*x+.000096*x*x; // blue field, ±6 px
const masks = {
  blueShadow: (x,y)=>x>298&&x<446&&inside(x,y),
  blueFlank: (x,y)=>x>602&&x<760&&inside(x,y),
  bluePanel: (x,y)=>x>941&&x<1120&&inside(x,y),
  brassShadow: (x,y)=>x>300&&x<560&&y>222&&y<441,
  brassPanel: (x,y)=>x>966&&x<1256&&y>312&&y<507,
};
function inside(x,y) {
  const d=y-top(x);
  return (d>18&&d<44)||(d>102&&d<124);
}
function measure(data,width,height,other) {
  const scale=1584/width;
  function luma(rgb,p){return .2126*rgb[p]+.7152*rgb[p+1]+.0722*rgb[p+2];}
  const out={};
  for (const [region,includes] of Object.entries(masks)) {
    const samples=[],step=[],diff=[];
    for (let j=Math.round(200/scale);j<Math.min(height,Math.round(860/scale));j++) {
      for (let i=0;i<width;i++) {
        const x=(i+.5)*scale,y=(j+.5)*scale;
        if(!includes(x,y)) continue;
        const p=3*(j*width+i),L=luma(data,p);
        samples.push(L);
        // Vertical difference across ~0.44 mm of the field, skipping borders and stars.
        const dy=Math.round(10/scale);
        if(includes(x,y+dy*scale)) step.push(Math.abs(L-luma(data,p+3*dy*width)));
        if(other)diff.push(Math.abs(L-luma(other,p)));
      }
    }
    out[region]=[average(samples),sd(samples),average(step),...(other?[average(diff)]:[])].map(round);
  }
  return out;
}
async function run(){
  fs.mkdirSync(scratch,{recursive:true});
  const args=process.argv.slice(2);
  if(args[0]==='--crops'){
    const region={left:560,top:394,width:768,height:504};
    for (const [source,label] of [['raw-dawn-current','raw'],['dawn-current','filtered']]){
      await sharp(path.join(scratch,source+'.png')).extract(region).removeAlpha()
        .webp({quality:96,effort:6,smartSubsample:true}).toFile(path.join(__dirname,'review',label+'-crop.webp'));
    }
    return;
  }
  console.log('Displayed luma, SD, mean absolute 10-source-pixel vertical step, optional luma MAE vs PNG');
  for(const name of (args.length?args:views)){
    assert.match(name,/^[a-z0-9-]+$/);
    const file = name==='earlier'?earlier:path.join(dir,name+'.webp');
    const png = path.join(scratch,name+'.png');
    const source = fs.existsSync(file)?file:path.join(scratch,name+'.webp');
    const metadata=await sharp(source).metadata();
    assert.equal(metadata.width,1584);assert.equal(metadata.height,1188);
    for(const width of sizes){
      const resized=sharp(source).removeAlpha().resize({width});
      if(width!==1584)await resized.clone().png().toFile(path.join(scratch,name+'-'+width+'.png'));
      const {data,info} = await resized.raw().toBuffer({resolveWithObject:true});
      const other=fs.existsSync(png)?await sharp(png).removeAlpha().resize({width}).raw().toBuffer():null;
      console.log(name,width,JSON.stringify(measure(data,width,info.height,other)));
      // Interior of the two stars in the brightest reflection. Stay in
      // the hub even when the profile of the band changes by 0.255 mm.
      if(width!==390) {
        const reports = [[860,719],[1213,799]].map(([x,y])=>{
          const codes=[],k=1584/width;
          for(let j=Math.floor((y-12)/k);j<(y+12)/k;j++)for(let i=Math.floor((x-12)/k);i<(x+12)/k;i++){
            if(((i+.5)*k-x)**2+((j+.5)*k-y)**2>100) continue;
            const p=(j*width+i)*3;
            codes.push(.2126*data[p]+.7152*data[p+1]+.0722*data[p+2]);
          }
          codes.sort((a,b)=>a-b);
          return [.1,.5,.9].map(p=>round(codes[Math.floor(codes.length*p)]));
        });
        console.log('  Star centres P10/50/90',reports);
      }
      if(width===1584&&other)console.log('  PNG',JSON.stringify(measure(other,width,info.height)));
    }
  }
}
run().catch(e=>{console.error(e);process.exitCode=1;});
