'use strict';
// A difference in hashes does not prove that the local shading is useful.
// Measure only the actual rendered pair. Verify that close joins respond
// more than open surfaces and that the narrow sky sample remains unchanged.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const S=require('../chamber/stage.cjs');
const {all}=require('../trial/render.cjs');
const M=require('../model.js');
const width=2304,height=1296;
const samples={
  'open sky':[2071,47,133,66],
  'books':[980,295,187,344],
  'chair':[1371,606,238,104],
  'press':[169,857,575,281],
  'pages':[1347,1038,565,98],
  'saucer':[1894,848,222,128]
};
const linear=Float64Array.from({length:256},(_,i)=>{
  const t=i/255;
  return 100*(t<=.04045?t/12.92:((t+.055)/1.055)**2.4);
});
const luminance=(rgb,p)=>.2126*linear[rgb[p]]+.7152*linear[rgb[p+1]]+.0722*linear[rgb[p+2]];
const digits=x=>Math.round(x*10000)/10000;
function observations(a,b,mask){
  assert.equal(mask.length,width*height);
  assert.equal(a.length,mask.length*3);
  assert.equal(b.length,a.length);
  const scope={};
  for(const [name,[x,y,w,h]] of Object.entries(samples)){
    const all=[0,0,0],sheltered=[0,0,0],exposed=[0,0,0];
    for(let v=y;v<y+h;v++)for(let u=x;u<x+w;u++){
      const i=v*width+u;
      const before=luminance(a,i*3),after=luminance(b,i*3);
      all[0]++;
      all[1]+=before;
      all[2]+=after;
      const group=mask[i]<205?sheltered:mask[i]>250?exposed:null;
      if(!group)continue;
      group[0]++;
      group[1]+=before;
      group[2]+=after;
    }
    function result([count,sumA,sumB]){
      if(!count)return null;
      return {pixels:count,without:digits(sumA/count),with:digits(sumB/count),
        reductionPercent:sumA?digits((1-sumB/sumA)*100):null};
    }
    scope[name]={all:result(all),sheltered:result(sheltered),open:result(exposed)};
  }
  return scope;
}
async function load(file,expected,gray=false){
  const bytes=fs.readFileSync(file);
  assert.equal(S.hash(bytes),expected,'Changed original '+path.basename(file));
  const image=sharp(bytes).removeAlpha();
  const {data,info}=await (gray?image.greyscale():image.toColourspace('srgb')).raw().toBuffer({resolveWithObject:true});
  assert.equal(info.width,width);assert.equal(info.height,height);
  return data;
}
async function measure(dir,id,record,kind){
  const {controls:c}=record;
  const painted=kind==='painted';
  const stem=path.join(dir,id);
  const mask=await load(stem+'-shelter.png',c.shelterSHA256,true);
  const a=await load(stem+(painted?'-unshaded-paint':'-unshaded')+'.png',painted?c.printSHA256:c.unshadedSHA256);
  const b=await load(stem+(painted?'-paint':'')+'.png',painted?record.printSHA256:record.pngSHA256);
  return observations(a,b,mask);
}
async function run(label,limit){
  const ref=S.get(label),dir=path.join(ref.dir,'final');
  const data={geometry:ref.record.fixed.geometrySHA256,width,height,samples,
    units:'Mean relative luminance, 0 to 100, linear sRGB. Mask below 205 is sheltered. Above 250 is open.',
    frames:{}};
  const probes=all().slice(0,limit);
  assert(probes.length===limit&&limit>0);
  for(const doc of probes){
    const {frame:id}=M.resolve(doc);
    const record=S.json(path.join(dir,id+'.json'));
    assert.equal(record.pass.fixed.geometrySHA256,data.geometry);
    const stats=data.frames[id]={
      native:await measure(dir,id,record,'native'),
      painted:await measure(dir,id,record,'painted')
    };
    for(const [type,groups] of Object.entries(stats)){
      const sky=groups['open sky'];
      assert(!sky.sheltered&&sky.open);
      assert(Math.abs(sky.all.without-sky.all.with)<.03,'Check sky at '+id+' '+type);
      for(const [subject,{sheltered,open}] of Object.entries(groups)){
        if(!sheltered)continue;
        if(type==='native'&&sheltered.pixels>1200){
          assert(sheltered.without>sheltered.with,'Expected sheltered shading on '+subject+' '+id);
          if(open&&open.pixels>1200)assert(sheltered.reductionPercent>open.reductionPercent,subject+' '+id);
        }
      }
    }
    console.log(id,...['books','chair','press','pages','saucer'].map(k=>stats.painted[k].sheltered?.reductionPercent));
  }
  const out=path.join(ref.dir,'screens');
  fs.mkdirSync(out,{recursive:true});
  S.write(path.join(out,'shading-'+limit+'.json'),data);
}
module.exports={observations,samples};
if(require.main===module)run(process.argv[2],Number(process.argv[3]||36)).catch(e=>{console.error(e);process.exitCode=1;});
