'use strict';
// Same sensor, top-left convention and sample positions as assembly.cjs. Positive
// offsets now run inboard, toward increasing Y. Measure the vertical faces too.
const {read}=require('../../trial/surfaces.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const hash=p=>require('node:crypto').createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const folder=path.join(__dirname,'assembly','aligned');
const proof=require('./assembly/aligned/sightlines.json');
const held=require('./assembly/meter.json');
const root=path.resolve(process.argv[2]||'D:/Constellate-render-cache/TideGate/water/aligned');
const mean=a=>a.reduce((s,n)=>s+n,0)/a.length;
const luma=([r,g,b])=>.2126*r+.7152*g+.0722*b;
const rgb=f=>[0,1,2].map(f);
const contrast=(a,b)=>(a-b)/(a+b);
const round=(_,v)=>typeof v==='number'?Number(v.toPrecision(6)):v;

function project(r,j,x,offset,d) {
  const [eye,aim,lens]=r.camera,[w,h]=r.size;
  const norm=a=>a.map(v=>v/Math.hypot(...a));
  const cross=([a,b,c],[d,e,f])=>[b*f-c*e,c*d-a*f,a*e-b*d];
  const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0);
  const f=norm(rgb(i=>aim[i]-eye[i])),right=norm(cross(f,[0,0,1])),up=cross(right,f);
  const y=r.variant.stairs[j][0]+r.variant.skew*(x-.9)+offset;
  const dx=x-eye[0],dy=y-eye[1],R=Math.hypot(dx,dy),n=1.333;
  let lo=0,hi=R;
  for(let i=0;i<36;i++){
    const t=(lo+hi)/2;
    if(t+d*t/Math.sqrt(n*n*eye[2]**2+(n*n-1)*t*t)>R)hi=t;
    else lo=t;
  }
  const v=[dx*lo/R,dy*lo/R,-eye[2]],a=w*lens/(36*dot(f,v));
  return [w/2+a*dot(right,v),h/2-a*dot(up,v)];
}

async function meter(k) {
  const id=k+'-turned',src=ext=>path.join(root,id+ext);
  const rec=JSON.parse(fs.readFileSync(src('.json'),'utf8'));
  const ref=held[k+'-both'];
  for(const key of ['mood','seed','samples','camera','clip','exposure','device','lights'])
    assert.deepEqual(rec[key],ref[key],key);
  assert.deepEqual(rec.source,held['day-base'].source);
  assert.equal(hash(path.join(__dirname,'turned.py')),rec.variantSource);
  assert.equal(hash(path.join(__dirname,'turn_run.py')),rec.runner);
  assert.equal(hash(path.join(__dirname,'alignment.py')),rec.alignmentSource);
  assert.deepEqual(rec.alignment,proof.alignment);
  const [x0,y0,x1,y1]=rec.clip,w=x1-x0,h=y1-y0;
  const a=await sharp(src('.png')).removeAlpha().toColourspace('srgb').raw().toBuffer({resolveWithObject:true});
  assert.equal(w,a.info.width); assert.equal(h,a.info.height);
  const exr=read(src('.exr'),w,h);
  for(const [name,sha] of Object.entries(rec.files))
    assert.equal(hash(path.join(root,name)),sha);
  const raw=rgb(i=>exr['Linear.'+'RGB'[i]]);
  const rows=rec.variant.stairs.map(([,d],j)=>{
    function sample(off,depth) {
      const px=[];
      for(let i=0;i<=80;i++){
        let [lo,hi]=rec.variant.ends[j];
        if(rec.view!=='shelf'){
          for(let t=0;t<32;t++){
            const mid=(lo+hi)/2;
            if(project(rec,j,mid,off,depth)[0]<830+i) lo=mid; else hi=mid;
          }
        } else lo=2.7+.0125*i;
        const [u,v]=project(rec,j,lo,off,depth);
        if(rec.view!=='shelf'&&Math.abs(u-(830+i))>.01)continue;
        const x=rec.view==='shelf'?Math.floor(u):830+i;
        for(let l=-1;l<=1;l++) {
          const y=Math.floor(v)+l;
          if(x<x0||x>=x1||y<y0||y>=y1)continue;
          px.push((y-y0)*w+x-x0);
        }
      }
      assert(px.length>0);
      const linear=rgb(i=>mean(px.map(p=>raw[i][p])));
      const display=rgb(i=>mean(px.map(p=>a.data[3*p+i])));
      return {n:px.length,linear,display,Y:luma(linear),Y8:luma(display)};
    }
    const slab=sample(.52,d),tile=sample(.123,d-.008),riser=sample(.003,(d+rec.variant.depthBelow[j])/2);
    return {depth:d,slab,tile,riser,rawContrast:contrast(slab.Y,tile.Y),
      displayContrast:contrast(slab.Y8,tile.Y8),riserContrast:contrast(slab.Y8,riser.Y8)};
  });
  const image=path.join(folder,id+'.webp');
  if(process.argv.includes('--save'))
    await sharp(src('.png')).webp({quality:97,smartSubsample:true}).toFile(image);
  console.log(k,JSON.stringify(rows.map(r=>[r.slab.n,r.tile.n,r.riser.n,r.rawContrast,r.displayContrast,r.riserContrast]),round));
  return {variant:rec.variant,seed:rec.seed,device:rec.device,light:rec.natural,lamps:rec.lights,
    samples:rec.samples,clip:rec.clip,camera:rec.camera,runner:rec.runner,variantSource:rec.variantSource,
    version:rec.version,source:held['day-base'].sourceHash,files:rec.files,
    alignmentSource:rec.alignmentSource,alignment:rec.alignment,
    image:fs.existsSync(image)?hash(image):undefined,rows};
}

async function main(){
  const result={};
  const tags=process.argv.slice(3).filter(a=>a!=='--save');
  if(process.argv.includes('--save'))assert.equal(tags.length,0);
  for(const k of (tags.length?tags:['day','shelf','dawn'])) result[k]=await meter(k);
  if(process.argv.includes('--save'))
    fs.writeFileSync(path.join(folder,'turned.json'),JSON.stringify(result,round,2)+'\n');
}
module.exports={project};
if(require.main===module)main().catch(e=>{console.error(e);process.exitCode=1;});
