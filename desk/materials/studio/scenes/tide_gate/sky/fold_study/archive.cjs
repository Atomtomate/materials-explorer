'use strict';
// node archive.cjs ROOT checks all raw inputs. Only the explicit --archive
// switch writes files, all inside this optional study.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {hash,json,sharp,w,h,N,source,current,tags,array,crop,readProbe,frame,same,compareHost,ref}=require('./read.cjs');
const detail=require('./detail.cjs');
const scripts=['fold_study/read.cjs','fold_study/detail.cjs','fold_study/archive.cjs','fold_study/verify.cjs',
               'fold_study/compare.html','fold_study/viewer.cjs','followup/measure.cjs','../../trial/surfaces.cjs'];
const cases=['day-1827','day-7319','dawn-1827','night-1827','opacity','detail','residual'];
const banks=['ledge','fold'];
const file=(bank,view)=>'plates/'+bank+'-'+view+'.webp';
const rounded=(k,v)=>typeof v==='number'?Number(v.toPrecision(10)):v;

function ledger(f,p){
  const r=f.rec;
  return {record:f.stamp,files:r.files,mood:r.mood,seed:r.seed,seconds:r.renderSeconds,
    startDelay:r.startDelay,switchMs:r.switchMs,density:r.density,field:r.field,
    ...detail.single(f.maps,p.masks)};
}

function diagnostic(p,frames,bank){
  const a=detail.filter(frames[bank+'-day-1827'].maps).print.fine;
  const b=detail.filter(frames[bank+'-day-7319'].maps).print.fine;
  return {opacity:p.arrays[bank],detail:array(i=>(a[i]+b[i])*.5),residual:array(i=>(a[i]-b[i])*.5)};
}

async function stamp(book,loc,job){
  const dest=path.join(__dirname,loc);
  const buffer=await job.webp({lossless:true,effort:5}).toBuffer();
  fs.writeFileSync(dest,buffer);
  book.plates[loc]=hash(dest);
}

async function figures(p,frames,book){
  fs.mkdirSync(path.join(__dirname,'plates'),{recursive:true});
  for(const [tag,f] of Object.entries(frames)){
    await stamp(book,'plates/'+tag+'.webp',sharp(f.file+'.png'));
  }
  for(const k of banks){
    const panels=diagnostic(p,frames,k);
    for(const name of ['opacity','detail','residual']){
      const signed=name!=='opacity';
      const scale=book.details.displayLimit;
      let clips=0;
      const data=Buffer.from(panels[name].map(v=>{
        const q=signed ? .5+v/(2*scale):v;
        if(q<0||q>1)clips++;
        return Math.max(0,Math.min(255,Math.round(q*255)));
      }));
      assert.equal(data.length,N);
      const loc=file(k,name);
      await stamp(book,loc,sharp(data,{raw:{width:w,height:h,channels:1}}));
      book.details.clipped[loc]=clips;
    }
  }
}

async function archive(root,persist=false){
  detail.test();
  const p=readProbe(root),sources={...p.q.source};
  const evenFile=path.join(root,'field','even.json');
  const even=json(evenFile);
  assert.equal(even.probe,p.digest);
  assert.deepEqual(even.configured,p.q.configured);
  current(even.source);
  Object.assign(sources,even.source);
  const frames={},rows={},checks={},moods={};
  for(const tag of tags){
    const f=frames[tag]=await frame(root,tag,p);
    rows[tag]=ledger(f,p);
    const rec=f.rec;
    if(rec.field.treatment==='ledge'&&rec.seed===1827){
      const cross=checks[rec.mood]=await compareHost(f,p);
      assert(Math.abs(cross.raw.relative)<.01,rec.tag+' control mismatch');
      moods[rec.mood]={lights:rec.lights,natural:rec.natural,fit:rec.fit,fittings:rec.fittings,craft:rec.craft,
        focus:rec.parts.focusing.mode,spectrum:rec.parts.focusing.spectrum,fluxSeed:rec.parts.focusing.measure.seed};
    }
    assert.deepEqual(rec.source,frames[tags[0]].rec.source);
    assert.deepEqual(rec.device,p.q.configured);
    assert.deepEqual(rec.studySource,frames[tags[0]].rec.studySource);
    Object.assign(sources,rec.studySource);
  }
  const main=frames[tags[0]].rec;
  const pairs=cases.map(view=>({view,files:banks.map(b=>file(b,view))}));
  const colour={};
  for(const key of cases.slice(0,4)){
    const a=frames['ledge-'+key],b=frames['fold-'+key];
    same(a,b);
    colour[key]=detail.colour(a.maps,b.maps,p);
  }
  const details={scales:detail.scales,displayLimit:.04,clipped:{},paired:detail.paired(frames,p.masks)};
  const book={ref,crop,probe:p.q,probeHash:p.digest,settings:{camera:main.camera,size:main.size,
    objects:main.objects,faces:main.faces,vertices:main.vertices,materials:main.materials,
    samples:main.samples,volumeBounces:main.volumeBounces,maxBounces:main.maxBounces,clamp:main.clampIndirect,
    biased:main.biased,exposure:main.exposure,look:main.look,denoiser:main.denoiser,
    device:main.device,version:main.version},moods,frames:rows,source:sources,host:main.source,
    controls:checks,pairs,details,colour,even,evenHash:hash(evenFile),plates:{}};
  console.log('Daylight detail in the original interior',details.paired.interior.fine);
  console.log('Retained dense material',details.paired.retained.fine);
  if(persist){
    for(const name of scripts)sources[name]=hash(source(name));
    await figures(p,frames,book);
    fs.writeFileSync(path.join(__dirname,'measurements.json'),JSON.stringify(book,rounded,2)+'\n');
  }
  console.log('PASS',tags.length,'held crops and',Object.keys(checks).length,'full-frame cross-checks');
  return book;
}
module.exports={ledger,archive,figures,cases,banks,file};
if(require.main===module){
  const [root,flag,...extra]=process.argv.slice(2);
  if(!root || flag&&flag!=='--archive'||extra.length)throw Error('Usage: node archive.cjs ROOT [--archive]');
  archive(root,!!flag).catch(error=>{console.error(error);process.exitCode=1;});
}
