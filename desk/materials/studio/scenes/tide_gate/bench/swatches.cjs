'use strict';
// Compare direct Blender swatches with browser interpolation including log encoding.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const {digest}=require('./layers.cjs'),desk=require('../desk.js');
const read=(dir,file)=>fs.readFileSync(path.resolve(dir,file));
const json=(dir,file)=>JSON.parse(read(dir,file));
function summarize(diff){
  const n=diff.length,ceil=q=>diff[Math.round((n-1)*q)];
  diff.sort((a,b)=>a-b);
  return {n,mean:diff.reduce((a,b)=>a+b)/n,p95:ceil(.95),p99:ceil(.99),peak:diff[n-1]};
}
async function bench(dir,fixture,bits){
  const {bases,levels,version,look,sha256}=json(fixture,'swatches.json');
  const profile=json(dir,'AgX.json');
  assert.equal(look,profile.look);
  assert.equal(version,profile.version);
  const bytes=read(dir,'AgX.png'),reference=read(fixture,'swatches.png');
  assert.equal(digest(bytes),profile.sha256);
  assert.equal(digest(reference),sha256);
  const rgb=async b=>sharp(b).removeAlpha().toColourspace('srgb').raw().toBuffer();
  const write=desk.transform(profile,await rgb(bytes));
  const truth=await rgb(reference);
  const max=2**bits-1,steps=profile.stops,base=profile.base;
  const temp=new Uint8ClampedArray(4);
  const near=[],bright=[],clipped=[],fields={};
  let n=0;
  for(const [name,colour] of Object.entries(bases)){
    const row=[];
    for(const level of levels){
      const triple=colour.map(v=>{
        const log=Math.min(1,Math.log2(1+base*level*v)/steps);
        const val=bits?Math.round(max*log)/max:log;
        return (2**(val*steps)-1)/base;
      });
      write(...triple,temp,0);
      for(let j=0;j<3;j++){
        const d=Math.abs(temp[j]-truth[n++]);
        row.push(d);
        (level<128?near:bright).push(d);
        if(level>(2**steps-1)/base)clipped.push(d);
      }
    }
    fields[name]=summarize(row);
  }
  assert.equal(n,truth.length);
  const result={profile,bits,near:summarize(near),bright:summarize(bright),
    clipped:clipped.length?summarize(clipped):null,fields};
  console.log(steps,bits,'low',result.near,'high',result.bright);
  return result;
}
async function main(root){
  const fixture=path.join(root,'calibration-long');
  const tests=[];
  for(const name of ['calibration','calibration-long']){
    for(const bits of [0,10,11])tests.push(await bench(path.join(root,name),fixture,bits));
  }
  fs.writeFileSync(path.join(fixture,'swatch-check.json'),JSON.stringify(tests,null,2)+'\n');
  for(const check of tests.slice(-3)){
    assert(!check.clipped);
    assert(check.near.p95<3&&check.bright.p95<3);
  }
}
if(require.main===module)main(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});
module.exports={summarize,bench};
