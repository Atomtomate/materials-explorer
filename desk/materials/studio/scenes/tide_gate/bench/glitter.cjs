'use strict';
// A display highlight is a property of the chosen exposure. Compare an
// identical view and a common aperture to the incident power on the steps.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,stats,masks}=require('./mosaic.cjs');
const {opens}=require('./landing.cjs');
const sharp=require('node:module').createRequire(require.resolve('../../../composer/package.json'))('sharp');
const angles=[[22.5,8.2],[21,8.2],[21,6.8],[18.5,5.6]];
const read=file=>JSON.parse(fs.readFileSync(file+'.json'));
const aperture=[688,400,969,530];
const angleName=(az,el)=>'dawn-inlet-'+Math.round(100*az)+'-'+Math.round(100*el);
const total=a=>a.reduce((s,n)=>s+n,0);
function measure(d,width,ax=aperture){
  const [x0,y0,x1,y1]=ax,idx=[],nearWhite=[],hot=[],row=[],col=[];
  assert(width===1024);
  for(let y=y0;y<y1;y++){
    let count=0,streak=0,run=0;
    for(let x=x0;x<x1;x++){
      const i=y*width+x;
      idx.push(i);
      if(d.display[i]>=248){
        nearWhite.push(i);
        count++;
        run=Math.max(run,++streak);
      }else streak=0;
      if(d.day[i]>2)hot.push(i);
    }
    row.push({y,count,run});
  }
  for(let x=x0;x<x1;x++){
    let count=0,streak=0,run=0;
    for(let y=y0;y<y1;y++){
      if(d.display[y*width+x]>=248){
        count++;
        run=Math.max(run,++streak);
      }else streak=0;
    }
    col.push({x,count,run});
  }
  const flux=total(idx.map(i=>d.day[i]));
  const peak=Math.max(...idx.map(i=>d.day[i]));
  const pixels=nearWhite.length;
  const xbar=pixels?total(nearWhite.map(i=>i%width+.5))/pixels:null;
  return {bounds:ax,n:idx.length,pixels,xbar,hot:hot.length,peak,flux,
    lines:row.filter(r=>r.count).length,wide:Math.max(...row.map(r=>r.run)),
    tall:Math.max(...col.map(t=>t.run)),share:total(hot.map(i=>d.day[i]))/flux,
    natural:stats(idx.map(i=>d.day[i])),display:stats(idx.map(i=>d.display[i]))};
}
function register(d,regions){
  const w=d.rec.size[0];
  return regions.slice(0,4).map(({name,indices})=>{
    const take=a=>stats(indices.map(i=>a[i]));
    const hits=indices.filter(i=>d.display[i]>=248);
    return {name,n:indices.length,display:take(d.display),natural:take(d.day),white:hits.length,
      minY:Math.min(...indices.map(i=>Math.floor(i/w))),maxY:Math.max(...indices.map(i=>Math.floor(i/w)))};
  });
}
function match(a,b){
  for(const k of ['mood','view','camera','volumeBounces','device','version','exposure','size','lights','seed',
                   'samples','source','fit','craft','fittings','clampIndirect','objects','vertices','faces'])
    assert.deepEqual(a[k],b[k],k);
  for(const k of ['energy','colour','angle','environment'])
    assert.deepEqual(a.natural[k],b.natural[k],k);
  for(const k of ['water','focusing','gardens','port'])
    assert.deepEqual(a.parts[k],b.parts[k],k);
}
async function run(root,folder='lightmap-1',subset=null){
  const dir=path.join(root,folder);
  const passage=read(path.join(root,'sunbed-3','passages'));
  let ref,regions;
  const review=[];
  for(const [az,el] of subset||angles){
    const tag=angleName(az,el);
    const survey=passage.review.find(t=>t.az===az&&t.el===el);
    const d=await load(dir,tag);
    const {rec}=d;
    const [w,h]=rec.size;
    assert.equal(rec.natural.azimuth,az);
    assert.equal(rec.natural.elevation,el);
    assert.equal(rec.parts.focusing.mode,'ripple');
    assert.equal(rec.parts.focusing.spectrum,'quiet');
    assert.equal(w,1024);assert.equal(h,576);assert.equal(rec.view,'inlet');
    if(ref)match(ref,rec);
    else {ref=rec;regions=masks(rec);}
    d.day=opens(dir,tag,rec,'Natural');
    const glare=measure(d,w);
    const treads=register(d,regions.rows);
    const t={az,el,tag,glare,treads,irradiance:survey.first.contribution,glint:survey.glint,
      eye:survey.eye,lint:survey.locker.equivalent,sha:digest(fs.readFileSync(path.join(dir,tag+'.json'))),
      raw:rec.files[tag+'-Natural.exr'],png:rec.files[tag+'.png']};
    const overlay=Buffer.from(d.codes);
    for(let i=0;i<w*h;i++){
      const x=i%w,y=Math.floor(i/w),[a,b,c,e]=aperture;
      const frame=(x===a||x===c-1)&&y>=b&&y<e||(y===b||y===e-1)&&x>=a&&x<c;
      const white=x>=a&&x<c&&y>=b&&y<e&&d.display[i]>=248;
      const inside=regions.used[i]>0&&regions.used[i]<5;
      const rgb=frame?[255,206,125]:white?[255,102,62]:inside?[7,229,182]:null;
      if(rgb){
        const f=frame?1:white?.78:.46;
        for(let k=0;k<3;k++)overlay[i*3+k]=Math.round(d.codes[i*3+k]*(1-f)+f*rgb[k]);
      }
    }
    const proof=await sharp(overlay,{raw:{width:w,height:h,channels:3}}).png().toBuffer();
    fs.writeFileSync(path.join(dir,tag+'-highlights.png'),proof);
    t.annotated=digest(proof);
    console.log(az,el,t.irradiance.toFixed(5),glare.pixels,glare.tall,glare.wide,glare.hot,
      glare.share.toFixed(4),glare.xbar?.toFixed(2),glare.flux.toFixed(1),glare.peak.toFixed(1),
      treads.map(t=>t.white+'/'+t.n).join(' '));
    review.push(t);
  }
  if(!subset)fs.writeFileSync(path.join(dir,'glitter.json'),JSON.stringify({
    folder,samples:ref.samples,seed:ref.seed,device:ref.device,review},null,2)+'\n');
  return review;
}
module.exports={run,measure,register,aperture,angles,angleName,match};
if(require.main===module){
  const [root,folder,...items]=process.argv.slice(2);
  run(root,folder,items.length?items.map(k=>angles[+k]):null)
    .catch(e=>{console.error(e);process.exitCode=1;});
}
