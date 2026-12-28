'use strict';
// Relative area of a visibly bright patch, not a reconstruction of radiance.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const S=require('../chamber/stage.cjs');
const areas={
  shelf:[.468,.436,.504,.494],bunk:[.048,.422,.086,.494],
  pillow:[.040,.519,.063,.533],atlas:[.748,.726,.804,.789],stars:[.179,.205,.306,.299]
};
const linear=Float64Array.from({length:256},(_,i)=>{
  const t=i/255;
  return t<=.04045?t/12.92:((t+.055)/1.055)**2.4;
});
const round=x=>Number(x.toFixed(4));
async function measure(file,expected){
  const source=fs.readFileSync(file);
  assert.equal(S.hash(source),expected);
  const {data,info:{width,height}}=await sharp(source).removeAlpha().toColourspace('srgb')
    .raw().toBuffer({resolveWithObject:true});
  const result={};
  for(const [name,box] of Object.entries(areas)){
    const [x0,y0,x1,y1]=box.map((a,i)=>Math.round(a*(i%2?height:width)));
    const n=(x1-x0)*(y1-y0);
    const counts=[0,0,0];
    let sum=0;
    for(let y=y0;y<y1;y++)for(let x=x0;x<x1;x++){
      const i=3*(y*width+x);
      const Y=.2126*linear[data[i]]+.7152*linear[data[i+1]]+.0722*linear[data[i+2]];
      if(Y>.5)counts[0]++;
      if(Y>.6)counts[1]++;
      if(Y>.7)counts[2]++;
      sum+=Y;
    }
    result[name]={area:n,mean:round(100*sum/n),percentAbove:counts.map(v=>round(100*v/n))};
  }
  return result;
}
async function run(label,series){
  const ref=S.get(label),root=ref.dir;
  const results={},art=path.resolve(__dirname,'../paintings');
  const r=S.json(path.join(root,'final/0000-on.json'));
  results.painting=await measure(path.join(art,'0000-on.webp'),S.json(path.join(art,'index.json')).pictures['0000-on'].webpSHA256);
  results.blender=await measure(path.join(root,'final/0000-on.png'),r.pngSHA256);
  results.print=await measure(path.join(root,'final/0000-on-paint.png'),r.printSHA256);
  for(const name of series){
    const dir=path.join(root,'research',name);
    const sheet=S.json(path.join(dir,'wicks.json'));
    assert.equal(sheet.inputSHA256,r.blendSHA256);
    assert.equal(sheet.geometry,r.pass.fixed.geometrySHA256);
    for(const trial of sheet.trials){
      const id=name==='wicks'?'stops-'+trial.stops:trial.stops;
      results[id]=await measure(path.join(dir,id+'.png'),trial.sha256);
    }
  }
  const metrics={geometry:r.pass.fixed.geometrySHA256,areas,
    thresholds:[.50,.60,.70],units:'Mean luminance and area as percentages. Linear sRGB.',results};
  for(const [key,item] of Object.entries(results)){
    console.log(key,'shelf',item.shelf.percentAbove[1],'bunk',item.bunk.percentAbove[1],
      'pillow mean',item.pillow.mean,'atlas mean',item.atlas.mean,'stars mean',item.stars.mean);
  }
  S.write(path.join(root,'research/lanterns.json'),metrics);
}
module.exports={areas,measure};
if(require.main===module){
  const groups=['wicks','reflector','flame','diffuse'];
  const last=Math.max(0,groups.findLastIndex(key=>process.argv.includes('--'+key)));
  const series=groups.slice(0,last+1);
  run(process.argv[2],series).catch(e=>{console.error(e);process.exitCode=1;});
}
