'use strict';
// A feature has to remain separable from its neighbours. Brightness alone
// cannot pass either test. Use raw EXRs for scene Y and prints for display.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {createHash}=require('node:crypto');
const {read}=require('../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const hash=p=>createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const dir=process.argv[2];
const archive=process.argv.includes('--archive');
const Y=rgb=>.2126*rgb[0]+.7152*rgb[1]+.0722*rgb[2];
const avg=a=>a.reduce((s,v)=>s+v,0)/a.length;
const contrast=(a,b)=>(a-b)/Math.max(1e-8,a+b);
const linear=v=>v<.04045?v/12.92:((v+.055)/1.055)**2.4;
function lab([r,g,b]){
  const f=t=>t>(6/29)**3 ? Math.cbrt(t) : (841/108)*t+4/29;
  const x=f((.4124564*r+.3575761*g+.1804375*b)/.95047);
  const y=f(.2126729*r+.7151522*g+.072175*b);
  const z=f((.0193339*r+.119192*g+.9503041*b)/1.08883);
  return [116*y-16,500*(x-y),200*(y-z)];
}
function separation(a,b){
  const u=lab(a),v=lab(b),d=u.map((x,i)=>x-v[i]);
  return {dE:Math.hypot(...d),dL:d[0],chromaPlane:Math.hypot(...d.slice(1))};
}
function average(w,h,pixel){
  // Fractional box coverage in pixel coordinates.
  return (x,y,rx,ry)=>{
    const total=[0,0,0];
    assert(x-rx>=0 && x+rx<=w && y-ry>=0 && y+ry<=h);
    for(let i=Math.floor(x-rx);i<Math.ceil(x+rx);i++){
      const dx=Math.min(x+rx,i+1)-Math.max(x-rx,i);
      for(let j=Math.floor(y-ry);j<Math.ceil(y+ry);j++){
        const dy=Math.min(y+ry,j+1)-Math.max(y-ry,j),rgb=pixel(j*w+i);
        for(let c=0;c<3;c++)total[c]+=dx*dy*rgb[c];
      }
    }
    return total.map(v=>v/(4*rx*ry));
  };
}
function inspect(rec,raw,display){
  const result={};
  for(const key of ['Oil','Aqua']){
    const {centre:[x,y],halfWidth,axis}=rec.roi[key];
    const px=(y-axis[1])/10;
    const rect=(mm,half=2.2)=>[x,y-mm*px,halfWidth*.42,half*px];
    const dry=rect(10),wet=rect(-10);
    const light=Y(raw(...dry)),filled=Y(raw(...wet));
    const jump=separation(display(...dry),display(...wet));
    let best=-1,offset;
    for(let d=-12;d<=12;d+=.5){
      const step=separation(display(...rect(d+3,1.3)),display(...rect(d-3,1.3))).dE;
      if(step>best){best=step;offset=d;}
    }
    // A black column can make a strong edge. Separately count where a
    // recognisable wet colour occupies the central 75 percent of the bore.
    let hit=0,all=0;
    for(let i=Math.ceil(x-.75*halfWidth);i<=x+.75*halfWidth;i++){
      const drop=display(i+.5,y+10*px,.5,2.2*px);
      const gas=display(i+.5,y-10*px,.5,2.2*px);
      const [L,a,b]=lab(drop);
      const hue=(Math.atan2(b,a)*180/Math.PI+360)%360;
      const correct=key==='Oil'?hue>=15 && hue<=100:hue>=145 && hue<=280;
      if(correct && L>=20 && Math.hypot(a,b)>=12 && separation(gas,drop).chromaPlane>=10)hit++;
      all++;
    }
    result[key]={dryY:light,wetY:filled,rawContrast:contrast(light,filled),...jump,
      colourFraction:hit/all,
      strongestEdge_mm:offset,edgeDelta:best,
      distinct:jump.dE>=12 && best>=10 && Math.abs(offset)<=5};
  }
  result.exteriorY=Y(raw(...rec.roi.exterior,4,4));
  function mark(points,gate){
    // Compare each engraved stroke to its immediate neighbours. For the
    // reduced print choose the *one actual* parent pixel containing each point.
    const box=([x,y])=>{
      if(!gate) return [x,y,1.48,.5];
      const [l,b]=rec.origin,top=rec.gate[1]-b-rec.size[1];
      const s=rec.gate[0]/gate;
      return [(Math.floor((x+l)/s)+.5)*s-l,(Math.floor((y+top)/s)+.5)*s-top,s/2,s/2];
    };
    const [below,ink,above]=points.map(p=>display(...box(p)));
    const paper=below.map((v,i)=>(v+above[i])*.5);
    const C=contrast(Y(paper),Y(ink));
    const dL=lab(paper)[0]-lab(ink)[0];
    return {C,dL,distinct:C>=.25 && dL>=10};
  }
  for(const gate of [0,1600,1024]){
    const detail={};
    for(const n of [7,9,10,13,15,16]) detail[n]=mark(rec.roi[n],gate);
    const v=Object.values(detail);
    result[gate?'gate'+gate:'detail']={passed:v.filter(x=>x.distinct).length,
      C:avg(v.map(x=>x.C)),dL:avg(v.map(x=>x.dL)),ticks:detail};
  }
  return result;
}
async function scan(tag){
  const p=e=>path.join(dir,tag+'.'+e);
  const r=JSON.parse(fs.readFileSync(p('json'),'utf8'));
  assert.equal(hash(p('exr')),r.raw);
  assert.equal(hash(p('png')),r.png);
  const [w,h]=r.size;
  const v=read(p('exr'),w,h);
  const raw=average(w,h,i=>['R','G','B'].map(c=>v['Linear.'+c][i]));
  const {data:bytes,info:details}=await sharp(p('png')).removeAlpha().raw().toBuffer({resolveWithObject:true});
  assert.deepEqual([details.width,details.height,details.channels],[w,h,3]);
  const display=average(w,h,i=>[0,1,2].map(c=>linear(bytes[3*i+c]/255)));
  const meter=inspect(r,raw,display);
  if(process.env.T6_DETAIL==='1')console.log(JSON.stringify(meter));
  const {Oil,Aqua,detail,gate1600,gate1024,exteriorY}=meter;
  const desc=row=>[row.dE,row.chromaPlane,row.strongestEdge_mm,row.wetY,row.colourFraction].map(x=>x.toFixed(2)).join('/');
  console.log(tag,desc(Oil),desc(Aqua),detail.passed,gate1600.passed,gate1024.passed,
              detail.dL.toFixed(1),exteriorY.toFixed(3));
  if(archive){
    const target=path.join(__dirname,'plates','host',tag+'.webp');
    fs.mkdirSync(path.dirname(target),{recursive:true});
    await sharp(p('png')).webp({quality:97,chromaSubsampling:'4:4:4'}).toFile(target);
    r.plate=hash(target);
  }
  return {...r,meter};
}
async function main(){
  const frames={},rows=[];
  const views=['front','left','right'];
  const shots=['dawn','day','night'].flatMap(m=>views.map(v=>m+'-'+v));
  const tags=archive ? shots.flatMap(k=>[k+'-stock',k+'-arc']) : process.argv.slice(3);
  assert(tags.length);
  for(const tag of tags)frames[tag]=await scan(tag);
  if(!archive)return;
  const ref=frames['night-front-stock'];
  const common=['host','hostSources','source','seed','samples','device','version','omitted','size'];
  for(const [name,sum] of Object.entries(ref.source))assert.equal(hash(path.join(__dirname,name)),sum);
  for(const t of Object.values(frames)){
    for(const k of common)assert.deepEqual(t[k],ref[k]);
    assert(t.workLamp===(t.mood!=='day') && t.model.active===t.workLamp);
    assert(Math.abs(t.model.newTotal-t.model.oldTotal)<1e-7);
    if(t.mood==='day')assert.equal(t.model.newTotal,0);
    else assert(t.model.newTotal>0);
  }
  for(const shot of shots){
    const a=frames[shot+'-stock'],b=frames[shot+'-arc'];
    for(const k of ['eye','rotation','roi','sky','origin','gate'])assert.deepEqual(a[k],b[k]);
    assert(Math.abs(a.model.oldTotal-b.model.readback)<1e-7);
  }
  const header=Object.fromEntries(common.map(k=>[k,ref[k]]));
  for(const t of Object.values(frames))for(const k of common)delete t[k];
  const out=JSON.stringify({...header,frames},(k,v)=>typeof v==='number'?Number(v.toPrecision(8)):v,2);
  fs.writeFileSync(path.join(__dirname,'host-measurements.json'),out+'\n');
}
module.exports={inspect,average,linear,lab};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
