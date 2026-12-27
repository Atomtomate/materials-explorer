'use strict';
// A display-space comparison of actual outputs for device timing. The
// techniques can land on slightly different samples at the same seed.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const dir=path.resolve(process.env.STAR_GLASS_CACHE||path.join(__dirname,'../../.work/star-glass'),'bench');
async function load(id){
  assert(/^[a-z0-9-]+$/i.test(id));
  const stem=path.join(dir,id);
  const info=JSON.parse(fs.readFileSync(stem+'.json','utf8'));
  const {data,info:img}=await sharp(stem+'.png').removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.equal(img.width,info.width);assert.equal(img.height,info.height);
  assert.equal(img.channels,3);
  assert(data.length===info.width*info.height*3);
  return {info,data};
}
function diff(ref,test){
  const n=ref.length;
  assert.equal(n,test.length);
  const bins=new Uint32Array(256);
  let mae=0,mse=0;
  for(let i=0;i<n;i++){
    const d=Math.abs(ref[i]-test[i]);
    bins[d]++;mae+=d;mse+=d*d;
  }
  const percentile=f=>{
    let total=0;
    for(let i=0;i<256;i++){total+=bins[i];if(total>=f*n)return i;}
  };
  return {meanAbsoluteChannelError:+(mae/n).toFixed(4),
    p99:percentile(.99),peak:percentile(1),
    rootMeanSquare:+Math.sqrt(mse/n).toFixed(4)};
}
async function run(ids){
  assert(ids.length>1,'Pass two or more stems from the bench directory, CPU first.');
  const ref=await load(ids[0]);
  assert.equal(ref.info.backend,'CPU');
  const summary=[];
  for(const id of ids){
    const t=await load(id);
    for(const field of ['frame','geometry','width','height','version','samples','cpuThreads','denoiser'])
      assert.deepEqual(t.info[field],ref.info[field],field+' differs');
    summary.push({...t.info,...diff(ref.data,t.data),speedup:+(ref.info.renderSec/t.info.renderSec).toFixed(3)});
  }
  console.table(summary.map(({backend,loadSec,deviceSetupSec,renderSec,speedup,meanAbsoluteChannelError,p99,peak})=>
    ({backend,loadSec,deviceSetupSec,renderSec,speedup,meanAbsoluteChannelError,p99,peak})));
  fs.writeFileSync(path.join(dir,ids[0]+'-comparison.json'),JSON.stringify(summary,null,2)+'\n');
}
run(process.argv.slice(2)).catch(err=>{console.error(err);process.exitCode=1;});
