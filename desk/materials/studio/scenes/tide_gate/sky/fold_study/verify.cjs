'use strict';
// Self-contained checks of optional study controls and internal consistency.
// Raw source images and the host freeze are needed only by archive.cjs.
const fs=require('node:fs');
const path=require('node:path');
const assert=require('node:assert/strict');
const {ref,crop,current,hash,json,w,h,tags,sharp,mean}=require('./read.cjs');
const {cases,file,banks}=require('./archive.cjs');
const detail=require('./detail.cjs');
function close(x,y){
  assert(Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<1e-7*Math.max(1,Math.abs(y)),x+' vs '+y);
}

async function verify(){
  detail.test();
  const here=f=>path.join(__dirname,f);
  const a=json(here('measurements.json')),report=json(here('report.json')),q=a.probe;
  assert.deepEqual(a.ref,ref);
  assert.deepEqual(q.captures,ref);
  assert.deepEqual(a.crop,crop);
  assert.deepEqual(q.crop,crop);
  assert.equal(Object.keys(a.host).length,63);
  current(a.source);
  for(const [k,v] of Object.entries(q.source))assert.equal(a.source[k],v);
  for(const k of ['module.py','cumulus.py','spire.py','tight.py'])assert.equal(a.source[k],a.host['sky/'+k]);
  const s=a.settings;
  assert.deepEqual(s.device,q.configured);
  assert.equal(s.version,q.version);
  assert.equal(s.samples,36);
  assert.equal(s.volumeBounces,5);
  assert.equal(s.exposure,0);
  assert.equal(s.biased,false);
  assert.deepEqual(s.size,[1024,576]);
  assert(!Object.values(a.moods.day.lights).some(Boolean));
  for(const mood of Object.keys(ref)){
    const c=a.controls[mood];
    assert(Math.abs(c.raw.relative)<.01&&Math.abs(c.interiorRaw.relative)<.01);
    close(c.raw.relative,c.raw.crop/c.raw.full-1);
    assert.equal(a.moods[mood].fit.sky,'ledge');
    assert.equal(a.moods[mood].focus,'chord');
  }
  for(const name of banks){
    assert.equal(new Set(q.graphs[name]).size,1);
    assert.equal(q.graphs[name].length,3);
  }
  assert.notEqual(q.graphs.fold[0],q.graphs.ledge[0]);
  for(const n of ['22.5','25.0']){
    assert(q.support[n].lowerR>1&&q.support[n].separationMetres>0);
    assert.equal(q.support[n].radius,.35);
  }
  const base=q.views.ledge,fold=q.views.fold;
  for(const k of ['arm','needle','orb']){
    const a=base.shape.parts[k],b=fold.shape.parts[k];
    assert(b.toTenth>=a.toTenth && b.toHalf>=a.toHalf);
  }
  assert.equal(base.shape.firstRow,fold.shape.firstRow);
  assert(fold.shape.shelf.withinOne<base.shape.shelf.withinOne);
  assert(fold.shape.shelf.span90>base.shape.shelf.span90);
  for(const area in q.areas){
    assert(q.areas[area]>0);
    assert(fold.measurements[area].T.mean>=base.measurements[area].T.mean-1e-7);
  }
  const b=q.extinction.squareMetres;
  assert.equal(a.even.probe,a.probeHash);
  assert(a.even.maxError<1e-6&&a.even.westNonzero===0);
  const [before,after]=q.extinction.perLobeMean;
  for(const key of ['uniform','perLobe']){
    const scales=a.even[key];
    assert.equal(scales.length,42);
    assert(scales.every(v=>v>=0&&v<=1));
    close(before.reduce((s,v,i)=>s+v*scales[i],0),b.bank.fold);
    if(key==='perLobe')scales.forEach((v,i)=>close(before[i]*v,after[i]));
  }
  for(const key of banks)close(a.even.results[key].areas.interior.T.mean,
                               q.views[key].measurements.interior.T.mean);
  for(const key of cases.slice(0,4)){
    const u=a.frames['ledge-'+key].regions.interior,v=a.frames['fold-'+key].regions.interior;
    close(a.colour[key].interior.blueRedChange,v.blueRed.mean-u.blueRed.mean);
  }
  close(b.westernAndLow.ratio,1);
  assert(0<b.east.ratio && b.east.ratio<b.bank.ratio && b.bank.ratio<1);
  for(const bank of banks)close(b.east[bank]+b.westernAndLow[bank],b.bank[bank]);
  for(const row of Object.values(b)){
    assert.equal(row.runs.length,q.extinction.batches);
    for(const [i,name] of banks.entries())close(row[name],mean(row.runs.map(x=>x[i])));
    close(row.ratio,row.fold/row.ledge);
    const diff=row.runs.map(([x,y])=>y-x);
    close(row.pairedSE,Math.sqrt(mean(diff.map(v=>(v-mean(diff))**2))/(diff.length-1)));
  }
  assert.deepEqual(Object.keys(a.frames).sort(),[...tags].sort());
  for(const tag of tags){
    const row=a.frames[tag],[bank,mood,seed]=tag.split('-');
    assert.equal(row.mood,mood);
    assert.equal(row.seed,+seed);
    assert.equal(row.density,q.graphs[bank][0]);
    assert(row.files[tag+'.exr']&&row.files[tag+'.png']&&row.seconds>0&&row.startDelay>=0);
    assert.equal(row.field.treatment,bank);
    assert.equal(row.field.g,.56);
    assert.equal(row.field.peakPerMetre,.13);
    assert.equal(row.field.emitters,0);
    assert.equal(row.field.volumes,42);
    for(const [name,r] of Object.entries(row.regions)){
      if(q.areas[name])assert.equal(r.n,q.areas[name]);
      assert(r.n>0&&r.codes.mean>=0&&r.codes.mean<=255);
      if(r.smooth)assert(r.smooth.flat3<=r.smooth.flat5&&r.smooth.flat5<=r.smooth.flat8);
    }
  }
  assert.deepEqual(a.details.scales,detail.scales);
  for(const k of detail.names){
    const row=a.details.paired[k];
    assert(row.pixels===a.frames[tags[0]].regions[k].n&&row.tiles);
    for(const band of detail.bands){
      const f=row[band];
      for(const mode of ['raw','print']){
        const m=f[mode];
        assert(m.positiveTiles<=row.tiles&&m.positiveTiles>=0);
        for(const name of [...banks,'delta']){
          const e=m[name];
          assert(Number.isFinite(e.signal)&&e.noise>=0);
          close(e.noiseRms**2,e.noise);
          if(e.signal>0)close(e.resolvedRms**2,e.signal);
          else assert.equal(e.resolvedRms,null);
        }
        if(m.rmsRatio!==null)close(m.rmsRatio,m.fold.resolvedRms/m.ledge.resolvedRms);
      }
      for(const rec of Object.values(f.oppositeSeed)){
        if(rec.mean!==null){
          assert(rec.values.every(x=>Math.abs(x)<=1+1e-8));
          close(rec.mean,mean(rec.values));
        }
      }
    }
  }
  const options=[...fs.readFileSync(here('compare.html'),'utf8').matchAll(/<option value="([^"]+)">/g)];
  assert.deepEqual(options.map(x=>x[1]),cases);
  assert.deepEqual(a.pairs,cases.map(view=>({view,files:banks.map(b=>file(b,view))})));
  assert.equal(Object.keys(a.plates).length,2*cases.length);
  for(const item of a.pairs)for(const path_ of item.files){
    assert.equal(hash(here(path_)),a.plates[path_]);
    const info=await sharp(here(path_)).metadata();
    assert.deepEqual([info.width,info.height],[w,h]);
  }
  assert.equal(report.id,'sky');
  assert.equal(report.status,'verified');
  assert.equal(report.ready,true);
  for(const k of ['title','control','field','held','result','limits','next'])assert(report[k].trim());
  assert(report.sources.length&&report.sources.every(x=>x.url.startsWith('https://')&&x.title&&x.use));
  assert(report.plates.length>=2&&report.plates.length%2===0);
  const labels=report.plates.map(q=>q.label);
  assert(labels.every(Boolean)&&new Set(labels).size===labels.length);
  for(let i=0;i<report.plates.length;i+=2){
    const pair=report.plates.slice(i,i+2).map(p=>p.file);
    assert(a.pairs.slice(0,4).some(p=>p.files.every((v,j)=>v===pair[j])));
  }
  console.log('PASS',tags.length,'matched crops,',a.pairs.length,'pairs,',Object.keys(a.source).length,
              'local inputs, three frozen controls, optical bounds and signed detail estimates');
}
module.exports={verify};
if(require.main===module)verify().catch(e=>{console.error(e);process.exitCode=1;});
