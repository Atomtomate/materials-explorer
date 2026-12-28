'use strict';
// A separate unpack of the browser bundle checked against the unclamped,
// unquantised camera study after the same angular scattering and AgX curve.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {digest}=require('./layers.cjs');
const {difference,regions}=require('./validate-mix.cjs');
const {decode}=require('../desk.js');
const {selfCheck}=require('./glow.cjs');
const data=(dir,file)=>JSON.parse(fs.readFileSync(path.join(dir,file+'.json')));
async function run(root,label,stage,dir,mood){
  selfCheck();
  const host=path.join(root,label),folder=path.join(host,stage),study=path.join(root,dir);
  const proof=data(study,mood+'-scattered'),base=data(host,mood),meters=data(folder,'meters');
  assert.equal(proof.origin,mood+'-print');
  assert.equal(proof.sha,base.files[mood+'-print.exr']);
  const script=fs.readFileSync(path.join(folder,'layers.js'));
  assert.equal(digest(script),meters.sha256);
  const js=script.toString('utf8').trim();
  const marker='globalThis.TideLayers=';
  assert(js.startsWith(marker)&&js.endsWith(';'));
  const layers=JSON.parse(js.slice(marker.length,-1));
  assert.equal(layers.profile.sha256,proof.profile);
  const rec=layers.moods[mood];
  assert(rec.ceiling>rec.steps);
  assert(meters.stats[mood].filtered);
  if(mood==='day')assert.deepEqual(Object.keys(rec.groups),['Natural']);
  const table=await decode(layers,mood);
  const w=table.width,h=table.height,pixels=new Uint8ClampedArray(w*h*4);
  const controls=Object.keys(base.lights).filter(k=>base.lights[k]);
  assert.equal(controls.length,mood==='day'?0:8);
  const full=base.size[0]===w;
  const checks={};
  for(const [name,state] of Object.entries(proof.states)){
    const png=fs.readFileSync(path.join(study,state.name));
    assert.equal(digest(png),state.sha);
    const ref=await sharp(png).removeAlpha().resize(w,h,{kernel:'lanczos3'}).raw().toBuffer();
    const start=performance.now();
    table.paint(controls,pixels,true,state.f);
    const ms=performance.now()-start;
    const box=Object.fromEntries(Object.entries({...regions,reflection:[.796,.56,.931,.97]}).map(([k,area])=>
       [k,difference(pixels,ref,w,h,area)]));
    console.log(name,box.frame,box.reflection,Math.round(ms)+' ms');
    if(full){
      assert(box.frame.mean<.22&&box.frame.p95<=1);
      assert(box.reflection.mean<.34);
    }
    checks[name]={...box,ms};
  }
  table.paint([],pixels,false,.12);
  for(let i=0;i<pixels.length;i+=4){
    assert(pixels[i]===0&&pixels[i+1]===0&&pixels[i+2]===0&&pixels[i+3]===255);
  }
  fs.writeFileSync(path.join(folder,mood+'-lens.json'),JSON.stringify({
    host:label,source:meters.sha256,linear:proof.sha,black:true,total:[w,h],full,checks
  },null,2)+'\n');
}
async function main(){
  const [root,label,stage,dir,...times]=process.argv.slice(2);
  assert(times.length);
  for(const mood of times)await run(root,label,stage,dir,mood);
}
module.exports={run};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
