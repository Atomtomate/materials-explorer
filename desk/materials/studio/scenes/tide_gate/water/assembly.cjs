'use strict';
// Analyse a crop of the unmodified assembly or the same crop with an opt-in shelf.
// The flat-interface samples deliberately stay fixed under moving ripples.
const {read}=require('../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const root=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water/aligned');
const archive=path.join(__dirname,'assembly','aligned');
const held=require('./assembly/meter.json');
const proof=require('./assembly/aligned/sightlines.json');
const corrected=['day-layout','day-both','shelf-both','dawn-both'];
const save=process.argv.includes('--save');
const y=([r,g,b])=>.2126*r+.7152*g+.0722*b;
const mean=a=>a.reduce((x,z)=>x+z,0)/a.length;
const rgb=f=>[0,1,2].map(f);
const avg=a=>rgb(i=>mean(a.map(v=>v[i])));
const round=(_,v)=>typeof v==='number'?Number(v.toPrecision(6)):v;
const contrast=(a,b)=>(a-b)/(a+b);
const dot=(a,b)=>a.reduce((s,n,i)=>s+n*b[i],0);
const norm=a=>a.map(v=>v/Math.hypot(...a));
const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
const normal=[[3.23,.14],[4.27,.35],[5.25,.61],[6.1,.93]];

function projection(record) {
  const [eye,aim,lens]=record.camera,[w,h]=record.size;
  const forward=norm(rgb(i=>aim[i]-eye[i]));
  const right=norm(cross(forward,[0,0,1]));
  const up=cross(right,forward);
  const a=record.variant,slant=a?.skew??.34,steps=a?.stairs??normal;
  return (j,x,off,raised=false)=>{
    const [q,dep]=steps[j],d=dep-(raised?.008:0);
    const dx=x-eye[0],dy=q+slant*(x-.9)-off-eye[1],r=Math.hypot(dx,dy),n=1.333;
    let lo=0,hi=r;
    for(let i=0;i<38;i++){
      const t=(lo+hi)/2;
      if(t+d*t/Math.sqrt(n*n*eye[2]**2+(n*n-1)*t*t)>r) hi=t;
      else lo=t;
    }
    const v=[dx*lo/r,dy*lo/r,-eye[2]],f=w*lens/(36*dot(forward,v));
    return [w/2+f*dot(right,v),h/2-f*dot(up,v)];
  };
}

function locations(record){
  const pos=projection(record);
  const close=record.view==='shelf';
  return normal.map((_,j)=>{
    function at(k,off,raised){
      if(close) return pos(j,2.7+.0125*k,off,raised);
      const u=830+k;
      let lo=.9,hi=5;
      for(let i=0;i<28;i++){
        const x=(lo+hi)/2;
        if(pos(j,x,off,raised)[0]<u) lo=x;
        else hi=x;
      }
      const [,v]=pos(j,lo,off,raised);
      return [u,v];
    }
    const marks=[];
    for(let k=0;k<=80;k++){
      const stone=at(k,.52,false),tile=at(k,.123,true),label=at(k,.276,true);
      if([stone,tile,label].every(([x,y])=>x>=1&&y>=1&&x<record.size[0]-1&&y<record.size[1]-1))
        marks.push({stone,tile,label});
    }
    return {marks,row:at(40,.123,true),width:at(40,.215,true)[1]-at(40,.032,true)[1]};
  });
}

async function frame(tag){
  const file=ext=>path.join(root,tag+ext);
  const r=JSON.parse(fs.readFileSync(file('.json'),'utf8'));
  const ref=held[tag];
  assert.equal(hash(file('.png')),r.files[tag+'.png']);
  if(save||r.alignment){
    assert(corrected.includes(tag));
    for(const key of ['mood','seed','samples','camera','clip','exposure','device','lights'])
      assert.deepEqual(r[key],ref[key],key);
    assert.deepEqual(r.source,held['day-base'].source);
    assert.equal(hash(path.join(__dirname,'shoal.py')),r.variantSource);
    assert.equal(hash(path.join(__dirname,'assembly.py')),r.runner);
    assert.equal(hash(path.join(__dirname,'alignment.py')),r.alignmentSource);
    assert.deepEqual(r.alignment,proof.shoalAlignment);
  }
  const [x0,y0,x1,y1]=r.clip||[0,0,...r.size],w=x1-x0,h=y1-y0;
  const a=await sharp(file('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
  assert.equal(w,a.info.width); assert.equal(h,a.info.height);
  const exr=suffix=>{
    const f=file(suffix+'.exr');
    assert.equal(hash(f),r.files[path.basename(f)]);
    const px=read(f,w,h);
    return rgb(i=>px['Linear.'+'RGB'[i]]);
  };
  const full=exr('');
  const planes={};
  if(fs.existsSync(file('-GlossCol.exr'))){
    for(const k of ['Gloss','Trans']){
      const color=exr('-'+k+'Col'),dir=exr('-'+k+'Dir'),ind=exr('-'+k+'Ind');
      planes[k]=rgb(c=>Float32Array.from(color[c],(v,i)=>v*(ind[c][i]+dir[c][i])));
    }
  }
  const slots=locations(r);
  const samples=slots.map(({marks,row,width})=>{
    if(!marks.length)return {row};
    function values(key){
      const ids=[];
      for(const m of marks){
        const [u,v]=m[key];
        for(let l=-1;l<=1;l++){
          const i=Math.floor(u)-x0,t=Math.floor(v)-y0+l;
          assert(i>=0&&i<w&&t>=0&&t<h);
          ids.push(i+t*w);
        }
      }
      const pick=p=>avg(ids.map(i=>rgb(c=>p[c][i])));
      const raw=pick(full);
      const display=avg(ids.map(i=>rgb(c=>a.data[3*i+c])));
      const result={rgb:raw,Y:y(raw),display,Y8:y(display)};
      if(planes.Gloss){
        const g=y(pick(planes.Gloss)),t=y(pick(planes.Trans));
        Object.assign(result,{reflected:g,transmitted:t,remainder:y(raw)-g-t});
      }
      return result;
    }
    const stone=values('stone'),tile=values('tile'),tally=values('label');
    return {row,width,n:marks.length,stone,tile,tally,
            contrast:contrast(stone.Y,tile.Y),print:contrast(stone.Y8,tile.Y8)};
  });
  const result={camera:r.camera,view:r.view,mood:r.mood,seed:r.seed,samples:r.samples,
    device:r.device,version:r.version,exposure:r.exposure,lights:r.lights,sun:r.natural,clip:r.clip,
    assembly:r.frozen,runner:r.runner,water:r.source['water/module.py'],variant:r.variant,
    variantSource:r.variantSource,raw:r.files[tag+'.exr'],bands:samples,
    source:tag==='day-base'?r.source:undefined,
    sourceHash:require('node:crypto').createHash('sha256').update(JSON.stringify(r.source)).digest('hex'),
    inputs:r.files,alignmentSource:r.alignmentSource,alignment:r.alignment};
  if(save){
    fs.mkdirSync(archive,{recursive:true});
    const p=path.join(archive,tag+'.webp');
    await sharp(file('.png')).webp({quality:97,smartSubsample:true}).toFile(p);
    result.image=hash(p);
  }
  console.log(tag,JSON.stringify(samples.map(s=>[s.n,s.row,s.width,s.contrast,s.print,s.stone?.reflected,s.stone?.transmitted,s.stone?.remainder]),round));
  return result;
}
async function main(){
  const requested=process.argv.slice(3).filter(k=>k!=='--save');
  if(save)assert.deepEqual([...requested].sort(),[...corrected].sort());
  const records={};
  for(const id of requested) records[id]=await frame(id);
  if(save){
    const first=Object.values(records)[0];
    for(const entry of Object.values(records)){
      for(const k of ['samples','seed','device','water','exposure','sourceHash','runner'])
        assert.deepEqual(entry[k],first[k]);
      if(entry.mood==='day')assert(!Object.values(entry.lights).some(Boolean));
    }
    fs.writeFileSync(path.join(archive,'meter.json'),JSON.stringify(records,round,2)+'\n');
  }
}
module.exports={locations,projection};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
