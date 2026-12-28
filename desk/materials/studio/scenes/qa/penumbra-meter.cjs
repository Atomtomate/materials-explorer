'use strict';
// A cut through the linear illumination of the actual walnut. No mask from
// the colour of the desk. Recover the plane of the wood from Cycles Z and
// world normals, then divide the isolated group by an open-shutter control.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const S=require('../trial/stage.cjs');
const {read}=require('../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const round=v=>Number(v.toFixed(5));
function intensity(planes,size){
  const rgb=['R','G','B'].map(k=>planes['Band.'+k]);
  assert(rgb.every(p=>p&&p.length===size));
  const [r,g,b]=rgb;
  return Float32Array.from(r,(v,i)=>.2126*v+.7152*g[i]+.0722*b[i]);
}
function locate(d,ny,v,height){
  // Camera space depth in mm, not distance along the normalised ray.
  const y=310+d*(300-(v+.5)*940.5/height)/1750;
  return d>=700&&d<=1590&&ny>.92&&Math.abs(y)<3.7;
}
function sample(field,wood,w,i){
  let sum=0;
  for(let y=-1;y<2;y++)for(let x=-1;x<2;x++){
    const j=i+y*w+x;
    if(!wood[j])return 0;
    sum+=field[j];
  }
  return sum/9;
}
const names=['fine','soft'];
function examine(fields,width,height,wood,threshold){
  const count=width*height;
  const mask=Buffer.alloc(count);
  const marks={};
  for(const name of names)marks[name]={transition:0,lit:0,shade:0,visibility:0,fringe:0,overshoot:0,
    image:Buffer.alloc(count),edge:Buffer.alloc(count)};
  let pixels=0;
  for(let y=1;y<height-1;y++)for(let x=1;x<width-1;x++){
    const i=y*width+x;
    if(!wood[i])continue;
    const fine=sample(fields['fine-open'],wood,width,i),soft=sample(fields['soft-open'],wood,width,i);
    if(Math.min(fine,soft)<threshold)continue;
    mask[i]=255;
    pixels++;
    for(const name of names){
      const metric=marks[name],a=sample(fields[name+'-slats'],wood,width,i);
      const f=a/(name==='fine'?fine:soft);
      if(f>1.1)metric.overshoot++;
      const v=Math.max(0,Math.min(1,f)),e=4*v*(1-v);
      if(v<.1)metric.shade++;
      else if(v>.9)metric.lit++;
      else metric.transition++;
      metric.visibility+=v;
      metric.fringe+=e;
      metric.image[i]=Math.round(255*v);
      metric.edge[i]=Math.round(255*e);
    }
  }
  const metrics={};
  assert(pixels>2000,'Not enough light on the wood to compare shadows');
  for(const name of names){
    const {edge,image,...stats}=marks[name];
    metrics[name]=Object.fromEntries(Object.entries(stats).map(([k,v])=>[k,round(v*100/pixels)]));
  }
  return {marks,mask,pixels,metrics};
}
async function collect(label,which='fan'){
  assert(['fan','raking'].includes(which));
  const fan=which==='fan';
  const room=S.pathFor(label);
  const root=path.join(room,fan?'research/penumbra':'research/raking');
  const data=S.json(path.join(root,'index.json'));
  const record=S.json(path.join(room,'final/0615-off.json'));
  assert.equal(record.blendSHA256,data.inputSHA256);
  assert.equal(record.pass.fixed.geometrySHA256,data.geometry);
  assert.equal(record.plan.backend,data.device.backend);
  assert.equal(data.slats,fan?50:41);
  assert.equal(data.light,fan?'Sun on table':'Raking light');
  if(data.angles)assert.deepEqual(data.angles,[fan?.173:.156,.26]);
  assert.equal(data.energy,record.pass.rig.ambientLights[data.light].power);
  for(const [name,sha] of Object.entries(data.files)){
    assert.equal(S.hash(fs.readFileSync(path.join(root,name))),sha);
  }
  const meta=await sharp(path.join(root,'fine-slats.png')).metadata();
  const {width:w,height:h}=meta,n=w*h;
  assert.deepEqual(data.gate,[1664,936]);
  assert(Math.abs((data.crop[2]-data.crop[0])*data.gate[0]-w)<2);
  assert(Math.abs((1-data.crop[1])*data.gate[1]-h)<2&&data.crop[3]===1);
  const guide=read(path.join(root,'desk-surfaces.exr'),w,h),top=data.gate[1]-h;
  const wood=Uint8Array.from(guide['Depth.V'],(d,i)=>+locate(d,guide['Normal.Y'][i],top+Math.floor(i/w),data.gate[1]));
  const fields={};
  for(const name of names)for(const mode of ['open','slats']){
    const tag=name+'-'+mode;
    assert(data.files[tag+'.png']&&data.files[tag+'-light.exr']);
    const file=path.join(root,tag+'-light.exr');
    fields[tag]=intensity(read(file,w,h),n);
  }
  // Reject wood shaded by other objects even with the slats withdrawn.
  const open=fields['fine-open'].filter((v,i)=>wood[i]&&v>0).sort();
  const ref=open[Math.floor(open.length*.8)];
  assert(ref>0,'Missing open control');
  const {marks,mask,pixels,metrics}=examine(fields,w,h,wood,ref*.17);
  console.log({w,h,pixels,top,reference:ref});
  console.table(metrics);
  const proofs={};
  async function save(pixels,name){
    const bytes=await sharp(pixels,{raw:{width:w,height:h,channels:1}}).png().toBuffer();
    fs.writeFileSync(path.join(root,name+'.png'),bytes);
    proofs[name+'.png']=S.hash(bytes);
  }
  await save(mask,'tested-wood');
  for(const name of names){
    await save(marks[name].image,name+'-visibility');
    await save(marks[name].edge,name+'-edge');
  }
  const report={input:S.hash(fs.readFileSync(path.join(root,'index.json'))),width:w,height:h,
    units:'Sampled pixels in percent. Visibility is a clamped ratio. Fringe is the mean of 4v(1-v).',
    reference:round(ref),gate:.17,pixels,metrics,proofs};
  S.write(path.join(root,'metrics.json'),report);
  return report;
}
module.exports={intensity,locate,examine,collect};
if(require.main===module)collect(...process.argv.slice(2)).catch(e=>{console.error(e);process.exitCode=1;});
