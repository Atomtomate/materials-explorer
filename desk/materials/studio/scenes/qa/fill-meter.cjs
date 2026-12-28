'use strict';
// A display-space check on a proposed light-group change. The actual
// new exposure has its own sampling pattern. Report errors, never assume
// that subtracting a group reproduces a fully relit Cycles image.
const {strict:assert}=require('node:assert');
const fs=require('node:fs'),path=require('node:path');
const S=require('../trial/stage.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const regions={
  chair:{
    chair:[.642,.481,.711,.551], shawl:[.606,.603,.664,.675],
    arm:[.698,.587,.737,.638], books:[.485,.334,.523,.415]
  },
  arch:{
    pillow:[.040,.519,.063,.533], blanket:[.04,.552,.069,.617],
    curtain:[.053,.348,.078,.387], brass:[.129,.262,.19,.33]
  },
  page:{
    paper:[.584,.738,.679,.801], edge:[.631,.833,.705,.865],
    cup:[.835,.665,.862,.713], desk:[.606,.899,.714,.93]
  },
  slats:{
    wood:[.139,.936,.391,.981], paper:[.593,.732,.638,.77],
    press:[.183,.685,.26,.796], cover:[.601,.872,.645,.896]
  }
};
const linear=Float64Array.from({length:256},(_,i)=>{
  const t=i/255;
  return 100*(t<=.04045?t/12.92:((t+.055)/1.055)**2.4);
});
const rounded=v=>Number(v.toFixed(5));
function differences(a,b){
  assert.equal(a.length,b.length);
  const n=a.length,sizes=new Uint32Array(256);
  let peak=0,sum=0,total2=0;
  for(let i=0;i<n;i++){
    const d=Math.abs(a[i]-b[i]);
    sum+=d;total2+=d*d;peak=Math.max(d,peak);
    sizes[d]++;
  }
  let p=0,seen=0;
  while(p<255&&(seen+=sizes[p])<.95*n)p++;
  return {meanAbsolute:rounded(sum/n),rms:rounded(Math.sqrt(total2/n)),p95:p,peak};
}
async function collect(label,which){
  assert(Object.hasOwn(regions,which));
  const folder=S.pathFor(label);
  const dir=path.join(folder,'research/fill',which);
  const entry=S.json(path.join(dir,'index.json'));
  const [w,h]=entry.gate,[x0,y0,x1,y1]=entry.crop;
  const {frame}=entry;
  assert(['0615-off','0000-on'].includes(frame));
  const record=S.json(path.join(folder,'final',frame+'.json'));
  assert.equal(entry.inputSHA256,record.blendSHA256);
  assert.equal(entry.geometry,record.pass.fixed.geometrySHA256);
  assert.equal(entry.files['linear.exr'],S.hash(fs.readFileSync(path.join(dir,'linear.exr'))));
  assert.equal(entry.device.backend,record.plan.backend);
  const results={},raw={};
  let size;
  for(const name of ['source','light-unity','light-group','light-half-stop','light-one-stop','light-predicted','actual']){
    const bytes=fs.readFileSync(path.join(dir,name+'.png'));
    assert.equal(S.hash(bytes),entry.files[name+'.png']);
    const {data,info}=await sharp(bytes).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
    const {width,height}=info;
    if(!size)size=[width,height];
    assert.deepEqual(size,[width,height]);
    assert(Math.abs((x1-x0)*w-width)<2&&Math.abs((y1-y0)*h-height)<2);
    raw[name]=data;
    const item=results[name]={};
    for(const [key,rect] of Object.entries(regions[which])){
      const [u0,v0,u1,v1]=rect.map((k,i)=>i%2?Math.round((k-y0)*h):Math.round((k-x0)*w));
      assert(u0>=0&&v0>=0&&u0<u1&&v0<v1&&u1<=width&&v1<=height);
      let value=0;
      for(let y=v0;y<v1;y++)for(let x=u0;x<u1;x++){
        const i=3*(y*width+x);
        value+=.2126*linear[data[i]]+.7152*linear[data[i+1]]+.0722*linear[data[i+2]];
      }
      item[key]=rounded(value/((u1-u0)*(v1-v0)));
    }
  }
  const tests={
    unity:differences(raw.source,raw['light-unity']),
    change:differences(raw.source,raw.actual),
    error:differences(raw['light-predicted'],raw.actual)
  };
  assert(tests.unity.peak<=1,'Gain of one changed the original image');
  assert(tests.change.meanAbsolute>0,'Verify the source and crop');
  assert(raw['light-group'].some(v=>v>4),'No isolated contribution');
  console.table(results);
  console.table(tests);
  const report={frame,panel:entry.panel,crop:entry.crop,size,regions:regions[which],
    units:'Means in linearised display sRGB on 0 to 100. Differences in 8-bit display codes.',results,tests};
  S.write(path.join(dir,'metrics.json'),report);
  return report;
}
module.exports={differences,collect,regions};
if(require.main===module)collect(...process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
