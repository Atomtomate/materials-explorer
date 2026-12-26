'use strict';
// node composer/qa/station-surfaces.cjs
// Read only the published Cycles WebPs. No server, working maps, cache or render.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const sharp=require('sharp');
const {root,sha,digest}=require('../store.cjs');
const I=require('../../library/station/engine.js');
const S=require('../../library/station/runtime.js');
const pack=require('../../library/station/previews.js');
const settings=S.settings();
const base=I.create({},['gauge.reading','lamp.lens','lamp.power','materials.leather']);

async function published(spec){
  const entry=S.bundled(spec);
  assert(entry,'Missing published station plate for '+JSON.stringify(I.diff(base,spec).values));
  assert.equal(S.preview(spec),entry.file);
  assert.equal(entry.renderKey,digest({scene:S.identity(spec),settings,renderer:pack.build}));
  assert.equal(entry.file,'station/plates/station-'+entry.sha256.slice(0,20)+'.webp');
  const bytes=fs.readFileSync(path.join(root,'library',entry.file));
  assert.equal(sha(bytes),entry.sha256);
  const {data,info}=await sharp(bytes).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([info.width,info.height,info.channels],[settings.width,settings.height,3]);
  return data;
}

// Project the front-view socket centres into the unscaled photograph. Use broad
// annuli clear of both glasses and the visor. Exclude the lamp's 24 mm surround
// from the panel control, and leave the guard rails outside the optic control.
function regions(){
  const {width,height}=settings,{spanMm,centerMm,yawDeg,tiltDeg,rollDeg}=base.camera;
  assert.deepEqual([centerMm,yawDeg,tiltDeg,rollDeg],[[0,0,0],0,0,0]);
  const [,g,l]=base.instances.map(i=>i.transform.translationMm);
  const samples={gauge:[],lamp:[],optic:[],panel:[],background:[]};
  for(let j=0;j<height;j++)for(let i=0;i<width;i++){
    const x=(i+.5-width/2)*spanMm/width, y=(height/2-j-.5)*spanMm/width;
    const G=Math.hypot(x-g[0],y-g[1]), L=Math.hypot(x-l[0],y-l[1]), offset=3*(j*width+i);
    if(G>17.4&&G<19.3)samples.gauge.push(offset);
    if(L>13.3&&L<15.9&&y-l[1]<10)samples.lamp.push(offset);
    if(L<6)samples.optic.push(offset);
    if(Math.abs(x)<67&&Math.abs(y)<30&&L>24)samples.panel.push(offset);
    if(Math.abs(x)>75||Math.abs(y)>38)samples.background.push(offset);
  }
  return samples;
}

// Mean absolute error in 8-bit display levels per RGB channel, plus the share
// exceeding 8 levels. Signed changes distinguish warmer copper from cooler nickel.
// Area and colour bounds tolerate indirect reflections, denoising and WebP noise.
function measure(a,b,region){
  const n=region.length;
  assert(n>2000,'Not enough sampled pixels');
  let error=0, changed=0, redGreen=0, redBlue=0;
  for(const i of region){
    const r=b[i]-a[i],g=b[i+1]-a[i+1],blue=b[i+2]-a[i+2];
    const distance=(Math.abs(r)+Math.abs(g)+Math.abs(blue))/3;
    error+=distance;
    changed+=distance>8;
    redGreen+=r-g;
    redBlue+=r-blue;
  }
  return {mae:error/n,share:changed/n,redGreen:redGreen/n,redBlue:redBlue/n};
}

async function check(){
  const copper=I.patch(base,{'materials.alloy':'copper'});
  const local=I.patch(copper,{'lamp.alloy':'nickel'});
  const window=I.patch(base,{'environment.id':'parlour'});
  const steam=I.patch(base,{'environment.id':'platform'});
  const changes=(a,b,key)=>I.diff(a,b)[key].map(row=>row.path);
  assert.deepEqual(changes(base,copper,'values'),['materials.alloy']);
  assert.deepEqual(changes(base,copper,'effective').sort(),['gauge.alloy','lamp.alloy','materials.alloy']);
  assert.deepEqual(changes(copper,local,'values'),['lamp.alloy']);
  assert.deepEqual(changes(copper,local,'effective'),['lamp.alloy']);
  const metals=spec=>spec.instances.map((item,i)=>item.bindings[['hardware','housing','lampHousing'][i]].id);
  assert.deepEqual(metals(base),['brass','brass','brass']);
  assert.deepEqual(metals(copper),['copper','copper','copper']);
  assert.deepEqual(metals(local),['copper','copper','nickel']);
  assert.deepEqual(changes(window,steam,'values'),['environment.id']);
  assert.deepEqual(window.instances,steam.instances);
  const cool=I.resolve(window).values, warm=I.resolve(steam).values;
  assert(cool['light.kelvin']>warm['light.kelvin']&&cool['medium.density']<warm['medium.density']);
  for(const spec of [copper,local,window,steam]){
    assert.deepEqual(spec.camera,base.camera);
    assert.deepEqual(spec.locks,base.locks);
    assert.deepEqual(I.resolve(spec).mechanism,I.resolve(base).mechanism);
  }
  const locked=I.locks(base,[...base.locks,'lamp.alloy']);
  assert.throws(()=>I.patch(locked,{'materials.alloy':'copper'}),
    err=>err.issue.code==='LOCKED'&&err.issue.path==='/values/lamp.alloy');
  const [a,b,c,w,s]=await Promise.all([base,copper,local,window,steam].map(published));
  const mask=regions();
  function sample(label,left,right,key){
    const m=measure(left,right,mask[key]);
    console.log(label,key,'MAE',m.mae.toFixed(2),'changed',(100*m.share).toFixed(2)+'%');
    return m;
  }
  for(const key of ['gauge','lamp']){
    const m=sample('Shared brass to copper',a,b,key);
    assert(m.mae>8&&m.share>.55&&m.redGreen>12,key+' should turn visibly redder');
  }
  const nickel=sample('Local copper to nickel',b,c,'lamp');
  assert(nickel.mae>10&&nickel.share>.55&&nickel.redBlue< -25,'Lamp bezel should cool towards nickel');
  for(const key of ['gauge','panel','optic']){
    const m=sample('Local copper to nickel',b,c,key);
    assert(m.mae<4&&m.share<.12,key+' changed with a lamp-only override');
  }
  for(const key of ['panel','background']){
    const m=sample('Window to backlit steam',w,s,key);
    assert(m.mae>9&&m.share>.5&&m.redBlue>16,key+' should shift from cool to warm');
  }
}
check().catch(err=>{console.error(err);process.exitCode=1});
