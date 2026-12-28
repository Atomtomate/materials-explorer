'use strict';
// Self-contained evidence check. The original host and large EXRs may be offline.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {hash,json,sharp}=require('./measure.cjs');
const {selected,seeds,pairs,tags}=require('./sets.cjs');
const {current,survey,fixtures}=require('./lock.cjs');

async function verify(dir){
  const read=file=>json(path.join(dir,file));
  const book=read('measurements.json'),report=read('report.json');
  assert.equal(book.survey,survey);
  assert.equal(book.selected,selected);
  assert.equal(book.local['module.py'],book.manifest['sky/module.py']);
  assert.deepEqual(book.settings.fixtures,fixtures);
  assert.deepEqual(book.settings.seeds,seeds);
  current(book.local);
  assert.equal(report.id,'sky');
  assert.equal(report.status,'verified');
  assert.equal(report.ready,true);
  for(const key of ['title','control','field','held','result','limits','next']) assert(report[key].trim());
  assert(report.sources.length && report.sources.every(v=>v.title && v.url.startsWith('https://') && v.use));
  assert.equal(book.pairs.length,pairs.length);
  assert.deepEqual(book.pairs.map(({label,from,to,change})=>({label,from,to,change})),pairs);
  const page=fs.readFileSync(path.join(dir,'compare.html'),'utf8');
  const manifest=[...page.matchAll(/<option value="([^"|]+)\|([^"]+)">/g)];
  assert.equal(manifest.length,pairs.length);
  assert.equal(new Set(manifest.map(([,a,b])=>a+'|'+b)).size,pairs.length);
  for(const [,a,b] of manifest)
    assert(pairs.some(p=>p.from===a&&p.to===b),'Unknown pairing '+a+' → '+b);
  assert.deepEqual(Object.keys(book.frames).sort(),[...tags].sort());
  assert.equal(Object.keys(book.prints).length,tags.length);
  for(const tag of tags){
    const rel='plates/'+tag+'.webp',file=path.join(dir,rel);
    assert.equal(hash(file),book.prints[rel],tag);
    const [panel]=tag.split('-');
    const [spp,[l,t,r,b]]=fixtures[panel];
    const info=await sharp(file).metadata();
    assert.deepEqual([info.width,info.height],[r-l,b-t],tag);
    const row=book.frames[tag];
    assert.equal(row.spp,spp);
    assert(row.seconds>0 && row.delay>=0 && row.files[tag+'.exr'] && row.files[tag+'.png']);
    assert(row.record && Object.values(row.Y.combined).every(Number.isFinite));
    if(['harbour','depth','west'].includes(panel)){
      assert.deepEqual(Object.keys(row.printCode),Object.keys(row.Y.combined));
      assert(Object.values(row.printCode).every(v=>v>=0 && v<=255));
    }
    if(panel==='harbour'){
      assert.equal(row.gate.linearEdges.count,642);
      assert.equal(row.gate.printEdges.count,row.gate.linearEdges.count);
      assert(row.gate.printEdges.medianAbsolute>=0 && row.gate.printEdges.medianAbsolute<=255);
    }
    if(panel==='ripple'){
      assert(Object.values(row.Y.glossy).every(Number.isFinite));
      for(const area of ['streak','glint','channel','band']){
        const q=row.distribution[area];
        assert(q.pixels && q.print.nearWhite>=0 && q.print.nearWhite<=1);
        for(const pass of ['combined','glossy']){
          assert(Math.abs(q[pass].mean-row.Y[pass][area])<1e-5);
          assert(Object.values(q[pass]).every(Number.isFinite));
        }
      }
      for(const p of ['Color','Direct','Indirect'])assert(row.files[tag+'-'+p+'.exr']);
    }
    if(tag.split('-')[1]==='plug'){
      assert.equal(row.intervention.newFacePairs,0);
      assert.equal(row.intervention.plugBoundary,50);
      assert.equal(row.volumes,24);
    }
  }
  for(const {from,to,change} of pairs){
    const a=book.frames[from],b=book.frames[to];
    assert.equal(from.split('-')[0],to.split('-')[0]);
    for(const k of ['mood','seed','spp'])assert.equal(a[k],b[k]);
    if(change==='field')assert.equal(a.bounces,b.bounces);
    else{
      assert.equal(a.volumes,b.volumes);
      assert.notEqual(a.bounces,b.bounces);
    }
  }
  assert(report.plates.length>=2);
  assert.equal(new Set(report.plates.map(p=>p.label)).size,report.plates.length);
  assert.equal(new Set(report.plates.map(p=>p.file)).size,report.plates.length);
  for(const plate of report.plates){
    assert(plate.label.trim() && plate.file.startsWith('plates/harbour-') && book.prints[plate.file]);
  }
  assert(!Object.values(book.moods.day.lights).some(Boolean));
  assert.deepEqual(book.fullFrameChecks.signatures,require('./reflect.cjs').signatures);
  for(const item of Object.values(book.fullFrameChecks.clips))assert(Math.abs(item.relativeChange)<.01);
  const treatment=book.dayComparison.placementChange;
  assert(treatment.underside<0 && Math.abs(treatment.underside)>Math.abs(treatment.rim));
  assert(Math.abs(treatment.gap)<.01 && Math.abs(treatment.clearRing)<.01);
  for(const name of ['base',selected]){
    const series=book.depth[name];
    for(const n of [4,5,8]){
      const rows=seeds.map(seed=>book.frames['depth-'+name+'-dawn-'+n+'-'+seed]);
      const expected=rows.reduce((s,t)=>s+t.Y.combined[series.area],0)/rows.length;
      assert(Math.abs(expected-series[n].core)<1e-6);
      assert(Math.abs(series[n].aperture-series[5].aperture)<.01);
    }
    for(const span of ['4-5','5-8']){
      const changes=series.paired[span][series.area].changes;
      assert(changes.length===2 && changes.every(v=>v>0));
    }
  }
  for(const z of Object.values(book.paths.boundary)){
    assert(z.cube.metresPerRay>z.tight.metresPerRay && z.tight.metresPerRay>=z.ellipsoid.metresPerRay);
    assert(z.cube.hits>z.tight.hits && z.tight.hits>=z.ellipsoid.hits);
  }
  assert.equal(book.paths.coincidences.tight.facePairs,0);
  assert.equal(book.paths.coincidences.cube.facePairs,28);
  assert.equal(book.paths.ledgePlanes.facePairs,0);
  for(const pair of book.paths.originalFaces){
    assert(Object.values(pair.minimumMargins).every(value=>value>0));
    assert(!pair.possibleWindows.includes('aperture'));
    assert(!pair.possibleWindows.includes('baseCore'));
  }
  const night=book.model5.starTest;
  assert(night.masked>0 && night.masked<night.total);
  for(const name of ['tight','ledge']){
    const trial=night.cases[name],base=night.cases.spire;
    assert(trial.deficit<base.deficit && trial.columns[39].longestOver20<base.columns[39].longestOver20);
  }
  for(const case_ of Object.values(book.paths.fringe.cases)){
    assert.equal(case_.support.excluded,41);
    assert.equal(case_.support.possible[0].id,36);
    assert(case_.support.closestExcluded.lowerR>1);
    for(const n of ['1x1-80','1x1-512','5x5-512']){
      const sample=case_[n];
      assert(!sample.possibleFacePairs.cube.length && !sample.possibleFacePairs.tight.length);
      assert.equal(sample.contacts['36'].contributingSubrays,sample.subrays);
      const a=sample.meanByRow;
      assert(a[2]<Math.min(a[0],a[4]));
    }
    const gain=case_.single.gainPerSr;
    assert(gain[2]<Math.min(gain[0],gain[4]));
  }
  const rough=book.frames['watch-ledge-night-5-1827'].notch;
  const clear=book.frames['watch-clear-night-5-1827'].notch;
  assert(rough.linear.firstSix>clear.linear.firstSix && rough.print.allSeven>clear.print.allSeven);
  assert(book.seam.controlSky.tight>.99 && book.seam.controlSky.cube>.99);
  for(const name of ['acrossFace','seam']){
    const r=book.seam[name];
    assert(r.tightMAE<r.cubeMAE && Math.abs(r.tight-r.prediction)<.02);
  }
  const {base,candidate,installed}=book.paths.transmission;
  assert.equal(installed.bank,selected);
  assert.equal(installed.radiusDegrees,.35);
  for(const angle of ['22.5','25.0']){
    const q=installed.proof[angle];
    assert(q.minR>1 && q.closestPlaneMetres>0);
  }
  for(const rig of ['original','nested']){
    const m=book.paths.spacing.masks[rig];
    assert(m.arm.cases[selected].toTenth>0 && m.arm.cases[selected].toHalf>m.arm.cases.spire.toHalf);
    assert(m.needle.cases[selected].mean<m.needle.cases.spire.mean);
  }
  assert.equal(book.paths.opacity.variants[selected].mechanism.maximum,0);
  assert.equal(book.paths.opacity.variants[selected].gap.maximum,0);
  assert.equal(book.paths.opacity.variants[selected].crown.firstRow,book.paths.opacity.variants.spire.crown.firstRow);
  assert.equal(base.hatch.count,6093);
  assert.equal(base.hatch.possible,3369);
  for(const v of Object.values(base)){
    assert(v.meanFloor<=v.quadrature['384'].mean+1e-6);
    assert(v.minFloor<=v.quadrature['384'].minimum+1e-6);
  }
  for(const group of Object.values(candidate))for(const proof of Object.values(group)){
    assert(proof.worstLowerR>1 && proof.widerDisc.minR>1);
  }
  for(const loc of ['slot','water']){
    const r=book.meter.ratios[loc];
    assert(r.base>.95 && r[selected]>.95 && r.plug<.5*r.base);
  }
  for(const r of Object.values(book.meter.ratios)){
    assert(Math.abs(r.base-r.prediction)<.02);
    assert(Math.abs(r[selected]-1)<.01);
  }
  const {coarse,fine}=book.paths.sameDirections;
  assert.equal(hash(path.join(dir,'sightlines.svg')),fine.figure);
  const transfer=book.model5.transfer;
  assert.equal(hash(path.join(dir,'transfer.svg')),transfer.figure);
  assert.deepEqual(transfer.configured,book.device);
  assert.equal(transfer.reference,book.model5.sun);
  assert.equal(transfer.replay.sun.lint.clear,30835);
  assert.equal(transfer.replay.sun.lint.total,30835);
  assert.equal(transfer.grid181.physical,coarse.physical);
  assert.equal(transfer.grid361.physical,fine.physical);
  assert.equal(transfer.spiral.physical,997);
  assert.equal(transfer.spiral.originalArm.clear.camera,224);
  assert.equal(transfer.spiral.originalArm.clear.incoming,5);
  assert.equal(transfer.spiral.nestedArm.clear.camera,984);
  assert.equal(transfer.spiral.nestedArm.clear.incoming,348);
  assert(transfer.cloudClearance[selected].minR>1);
  assert.equal(transfer.admittedOrigins,52);
  assert.deepEqual(transfer.fans.return.retained,[]);
  for(const grid of ['spiral','grid181','grid361']){
    const r=transfer[grid];
    assert.equal(r.originalArm.intersection.both,0);
    assert.equal(r.assembly.rejectedOnReturn,0);
    assert.deepEqual(r.assembly.clear,r.nestedArm.clear);
    assert(r.assembly.intersection.both>0 && r.assembly.intersection.waterOnly>0 &&
           r.assembly.intersection.mirrorOnly>0);
    for(const arm of ['originalArm','nestedArm','assembly']){
      const {clear,intersection:m,rejectedOnReturn}=transfer[grid][arm];
      assert.equal(clear.water,m.waterOnly+m.both);
      assert.equal(clear.mirror,m.mirrorOnly+m.both);
      assert.equal(clear.mirror,clear.incoming-rejectedOnReturn);
      assert.equal(transfer[grid].physical,m.waterOnly+m.mirrorOnly+m.both+m.neither);
    }
  }
  for(const [series,grid] of [[coarse,transfer.grid181],[fine,transfer.grid361]]){
    assert.equal(series.overlap['water-mirror'],0);
    const a=grid.assembly;
    assert(a.centre.camera && !a.centre.water && !a.centre.mirror);
    assert(a.painted.camera>.98 && a.horizontalWater>0 && a.painted.mirror>0);
    for(const k of ['camera','water','mirror']){
      const r=series.paths[k];
      assert.equal(grid.originalArm.clear[k],series.clear[k]);
      assert.equal(r.directClear,series.clear[k]);
      assert.equal(r.directClear,r.contacts.physical.clear);
      assert(Math.abs(r.uniform.openGeometry-r.directClear/series.physical)<1e-8);
    }
  }
  for(const seed of seeds){
    const get=bank=>book.frames['ripple-'+bank+'-dawn-5-'+seed].distribution.streak;
    const a=get('base'),b=get('plug');
    assert(b.glossy.mean<a.glossy.mean && b.combined.median<a.combined.median);
    assert(b.print.nearWhite<a.print.nearWhite);
    assert(Math.abs(get('ledge').glossy.mean/a.glossy.mean-1)<.01);
  }
  const sky=bank=>book.frames['depth-'+bank+'-dawn-5-1827'].Y.combined;
  assert(sky('plug').aperture<sky('base').aperture && sky('plug').gap>sky('base').gap);
  console.log('PASS',book.pairs.length,'pairs,',tags.length,'prints,',report.plates.length,'report images,',
              Object.keys(book.local).length,'local inputs');
}
module.exports={verify};
if(require.main===module)verify(__dirname).catch(e=>{console.error(e);process.exitCode=1;});
