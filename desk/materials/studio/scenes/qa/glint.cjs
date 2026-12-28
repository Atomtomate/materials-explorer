'use strict';
// A glint at a known position on the plane of the cut sight. Do not locate
// it by searching for the brightest spot. The other two stars are brighter.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const S=require('../trial/stage.cjs');
const M=require('../model.js');
const sharp=require('node:module').createRequire(require.resolve('../../composer/package.json'))('sharp');
const round=v=>Math.round(v*1000)/1000;
function projection(framing,light,width,height){
  const {gatePx:[gx,gy],focalPx:f,horizonPx:h}=M.room.camera;
  const [u,v]=framing.glass;
  const q=[(.5-u)*gx/f,(v*gy-h)/f,1];
  const n=q.map(k=>k/Math.hypot(...q));
  const {direction}=light.sun;
  const sun=light.ambientLights['West sun on the glass'];
  assert(sun.power>0&&sun.glossy&&sun.angle>0);
  assert.equal(sun.receivers,'The flint sight');
  const c=direction.reduce((sum,k,i)=>sum+k*n[i],0);
  const r=n.map((k,i)=>2*c*k-direction[i]);
  const x=width*(.5-f*r[0]/(gx*r[2]));
  const y=height*(h+f*r[1]/r[2])/gy;
  // Include enough of the halo to find its centre even in the AgX shoulder.
  const radius=Math.ceil((f*width/gx)*Math.tan(sun.angle)*1.12);
  return {x,y,radius};
}
async function glint(pixels,spot,offset=[0,0]){
  const x=spot.x-offset[0],y=spot.y-offset[1],radius=spot.radius;
  const left=Math.floor(x-radius),top=Math.floor(y-radius),side=2*radius+1;
  const rgb=await sharp(pixels).extract({left,top,width:side,height:side}).removeAlpha()
    .toColourspace('srgb').raw().toBuffer();
  let sx=0,sy=0,mass=0,hot=0,white=0,g=0,b=0,r=0,n=0;
  for(let i=0;i<side*side;i++){
    const dx=left+i%side+.5-x,dy=top+Math.floor(i/side)+.5-y;
    const d=Math.hypot(dx,dy);
    if(d>radius)continue;
    const red=rgb[3*i],green=rgb[3*i+1],blue=rgb[3*i+2];
    // Warm rays in a cool interior. A symmetric white glare can nearly
    // eliminate the hue difference at the centre, so count it separately.
    const amber=Math.max(0,red-167)*Math.max(0,Math.min(1,(red-blue)/29));
    sx+=amber*dx;sy+=amber*dy;mass+=amber;
    if(red>=230)hot++;
    if(Math.min(red,green,blue)>=238)white++;
    if(d>radius*.45&&d<radius*.88){r+=red;g+=green;b+=blue;n++;}
  }
  return {mass:round(mass),distance:mass?round(Math.hypot(sx,sy)/mass):null,
    hot,white,r:Math.round(r/n),g:Math.round(g/n),b:Math.round(b/n)};
}
async function series(label,film=false){
  const root=S.pathFor(label);
  const final=path.join(root,'final');
  const base=S.json(path.join(final,'1915-on.json'));
  const {framing}=base.pass.fixed,rows={};
  if(film){
    const folder=path.join(root,'research/flint');
    const data=S.json(path.join(folder,'index.json'));
    assert.equal(data.stageSHA256,base.plan.stageSHA256);
    assert.equal(data.geometry,base.pass.fixed.geometrySHA256);
    const [w,h]=data.gate;
    const spot=projection(framing,base.pass.rig,w,h);
    const offset=[Math.floor(w*data.crop[0]),h-Math.floor(h*(1-data.crop[1]))];
    for(const [key,sha] of Object.entries(data.files)){
      const bytes=fs.readFileSync(path.join(folder,key));
      assert.equal(S.hash(bytes),sha);
      rows[key]=await glint(bytes,spot,offset);
    }
    S.write(path.join(folder,'metrics.json'),{spot,offset,rows});
  }else{
    const w=base.plan.width;
    const spot=projection(framing,base.pass.rig,w,w*9/16);
    console.log(spot);
    for(const mode of ['on','off'])for(const time of ['1830','1915','1945']){
      const id=time+'-'+mode;
      const file=path.join(final,id);
      if(!fs.existsSync(file+'.json'))continue;
      const record=S.json(file+'.json');
      assert.deepEqual(record.pass.fixed,base.pass.fixed);
      for(const [ext,hash] of [['.webp',record.webpSHA256],['.png',record.pngSHA256]]){
        const bytes=fs.readFileSync(file+ext);
        assert.equal(S.hash(bytes),hash);
        rows[id+ext]=await glint(bytes,spot);
      }
    }
  }
  console.table(rows);
  return rows;
}
module.exports={projection,glint};
if(require.main===module)series(process.argv[2],process.argv[3]==='--film').catch(e=>{console.error(e);process.exitCode=1;});
