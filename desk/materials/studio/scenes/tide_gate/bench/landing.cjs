'use strict';
// A single raycast mask for all crops. No masks selected by brightness.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {read}=require('../../trial/surfaces.cjs');
const {load,stats}=require('./mosaic.cjs');
const json=file=>JSON.parse(fs.readFileSync(file,'utf8').replace(/^\uFEFF/,''));
const fixed=['camera','view','size','fullSize','clip','seed','samples','version','device',
 'lightgroups','volumeBounces','clampIndirect','exposure','natural','fit','fittings','lights'];
function opens(dir,name,meta,key){
  const filename=name+'-'+key+'.exr',p=path.join(dir,filename);
  const bytes=digest(fs.readFileSync(p));
  assert.equal(bytes,meta.files[filename],name+' '+key);
  const exr=read(p,...meta.size);
  return Float32Array.from(exr['Linear.R'],(r,i)=>.2126*r+.7152*exr['Linear.G'][i]+.0722*exr['Linear.B'][i]);
}
function subset(data,indices){
  const elements=indices.map(i=>data[i]);
  return stats(elements);
}
const keyFiles=['frame.py','quay.py','skirt.py','iris.py','paint.py','swing.py','joinery.py','wick.py'];
async function meter(root,stage,base='model-9') {
  const d=path.join(root,stage),prefix=path.join(root,base,'dock-mask');
  const mask=json(prefix+'.json'),bytes=fs.readFileSync(prefix+'.bin');
  assert.equal(digest(bytes),mask.digest);
  const ids={};
  for(const [idx,key] of mask.keys.entries()){
    if(!idx)continue;
    const points=[];
    for(const [i,t] of bytes.entries())if(t===idx)points.push(i);
    assert.equal(points.length,mask.counts[key],key);
    ids[key]=points;
  }
  // An interior control away from the aperture and any visible hull.
  ids.inside=[];
  for(let y=255;y<307;y++)for(let x=282;x<392;x++)ids.inside.push(y*689+x);
  let fixedFrame;
  const trials=stage===base?['solid','slits','side']:['boardoff','departure'];
  const measures={mask:mask.digest,receivers:Object.keys(ids),frames:{}};
  for(const label of trials){
    const name='night-'+label;
    const {rec,pixels,display,codes}=await load(d,name);
    assert.deepEqual(rec.clip,[0,479,689,864]);assert.deepEqual(rec.clip,mask.clip);
    assert.deepEqual(rec.fullSize,[1536,864]);assert.deepEqual(rec.size,[689,385]);
    assert.equal(rec.lights.Pilot,true);
    if(fixedFrame){
      for(const field of [...fixed,'source','objects','vertices','faces'])assert.deepEqual(rec[field],fixedFrame[field],field);
      const extras=t=>t.craft.filter(key=>!['footlight','shaded','petals','blindpetals','boardoff','departure'].includes(key));
      assert.deepEqual(extras(rec),extras(fixedFrame));
    }else fixedFrame=rec;
    for(const k of keyFiles)assert.equal(rec.source[k],mask.source[k],k);
    const {aperture,petals,departure}=rec.parts;
    assert(Math.abs(petals.total-aperture.before)<1e-6);
    assert.equal(aperture.lit,label!=='solid');
    assert.equal(petals.lit,['side','departure','boardoff'].includes(label));
    if(stage!==base)assert.equal(departure.lit,label==='departure');
    const pilot=opens(d,name,rec,'Pilot'),natural=opens(d,name,rec,'Natural');
    const entry=measures.frames[label]={name,aperture,petals,departure,files:rec.files,
      receiver:{}};
    const warm=Float32Array.from(display,(_,i)=>codes[3*i]-codes[3*i+2]);
    for(const [key,indices] of Object.entries(ids)){
      const sample=entry.receiver[key]={};
      for(const [src,channel] of Object.entries({pilot,natural,pixels,display,warm})){
        sample[src]=subset(channel,indices);
      }
    }
    const row=(axis)=>Object.values(entry.receiver).map(d=>+d[axis].mean.toPrecision(4));
    console.log(name,measures.receivers.join(' '));
    for(const axis of ['pilot','natural','display','warm'])console.log(axis,row(axis).join(' '));
  }
  const out=path.join(d,'lamp.json');
  fs.writeFileSync(out,JSON.stringify(measures,null,2)+'\n');
  return measures;
}

module.exports={meter,opens,fixed};
if(require.main===module)meter(process.argv[2],process.argv[3]||'model-9')
  .catch(e=>{console.error(e);process.exitCode=1;});
