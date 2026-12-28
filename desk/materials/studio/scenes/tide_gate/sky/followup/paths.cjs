'use strict';
const assert=require('node:assert/strict');
const path=require('node:path');
const {hash,json,source}=require('./measure.cjs');
const {opacity}=require('./inspect.cjs');
const {survey,current}=require('./lock.cjs');

function evidence(root,manifest){
  const read=name=>json(path.join(root,name+'.json'));
  const raws={};
  const fingerprint=(file,digest)=>{
    const actual=hash(path.join(root,file));
    if(digest)assert.equal(actual,digest,file);
    raws[file]=actual;
  };
  const names=['rays/paths','rays/visibility','analysis/disc','analysis/optics','analysis/opacity'];
  const [paths,visibility,disc,field,shape]=names.map(read);
  const fine=read('fine/disc');
  const boundary=read('analysis/boundary');
  const relay=read('analysis/relay');
  const fringe=read('analysis/fringe');
  const faces=read('analysis/faces');
  current(faces.source);
  assert.equal(faces.reference,survey);
  assert.equal(faces.radiusDegrees,.35);
  for(const [name,box] of Object.entries(faces.windows))
    assert.deepEqual(box,require('./measure.cjs').windows[name]);
  fingerprint('analysis/faces.json');
  current(fringe.source);
  assert.equal(fringe.reference,require('./accept.cjs').signature.night);
  fingerprint('analysis/fringe.json');
  for(const [name,row] of Object.entries(fringe.cases)){
    const p=row['1x1-80'].opacity;
    const image=require('node:fs').readFileSync(path.join(root,'analysis',name+'.f32'));
    for(let y=0;y<5;y++)for(let x=0;x<7;x++)
      assert(Math.abs(image.readFloatLE(4*(1024*(y+56)+x+951))-p[y][x])<2e-5);
  }
  const spacing=read('analysis/spacing');
  assert.equal(spacing.reference,survey);
  assert.equal(spacing.model5,require('./accept.cjs').signature.sun);
  assert.equal(spacing.opacity,hash(path.join(root,'analysis/opacity.json')));
  current(spacing.source);
  fingerprint('analysis/spacing.json');
  assert.equal(relay.reference,survey);
  current(relay.source);
  fingerprint('analysis/relay.json');
  assert.equal(boundary.reference,survey);
  current(boundary.source);
  fingerprint('analysis/boundary.json');
  const coarse=read('analysis/intersections'),detail=read('fine/intersections');
  for(const [grid,mask,folder] of [[disc,coarse,'analysis'],[fine,detail,'fine']]){
    assert.equal(grid.masks,mask.mask);
    assert.equal(grid.direct,mask.physical);
    assert.equal(grid.reference,survey);
    assert.deepEqual(grid.source,disc.source);
    fingerprint(folder+'/intersections.json');
  }
  assert(fine.direct>disc.direct);
  fingerprint('fine/disc.json');
  fingerprint('fine/disc.npz',fine.masks);
  for(const name of names)fingerprint(name+'.json');
  for(const ref of [paths.sourceSurvey,visibility.reference,disc.reference,field.reference,shape.reference])
    assert.equal(ref,survey);
  for(const data of [disc,field,shape])current(data.source);
  for(const [name,value] of Object.entries(disc.frozenProbes))
    assert.equal(value,manifest['bench/'+name],name);
  for(const [name,value] of Object.entries(visibility.source))
    assert.equal(value,manifest[name],name);
  assert.deepEqual(paths.record.source,manifest);
  assert.equal(visibility.probe,hash(source('visibility.py')));
  assert.equal(field.rays,paths.checksum);
  fingerprint('rays/paths.npz',paths.checksum);
  fingerprint('analysis/disc.npz',disc.masks);
  fingerprint('analysis/per-ray.npz',field.individual);
  const variants={};
  for(const [k,v] of Object.entries(shape.variants)){
    fingerprint('analysis/'+k+'.f32',v.sha);
    variants[k]={...v.regions,...opacity(path.join(root,'analysis'),k)};
  }
  const clips={};
  for(const [bank,cones] of Object.entries(field.candidate)){
    clips[bank]={};
    for(const [az,rows] of Object.entries(cones)){
      assert(rows.every(x=>x.lowerR>1));
      clips[bank][az]={worstLowerR:rows[0].lowerR,closestPlaneMetres:Math.min(...rows.map(x=>x.marginMetres)),
                       widerDisc:disc.candidateWide[bank][az]};
    }
  }
  const base=field.baseline;
  const {selected}=require('./sets.cjs');
  const installed={bank:selected,radiusDegrees:.35,proof:relay.cone[selected]};
  assert(installed.proof);
  for(const a of ['22.5','25.0']){
    const p=installed.proof[a];
    assert(p.minR>1 && p.closestPlaneMetres>0);
  }
  assert.equal(paths.envelope.count,6093);
  assert.equal(paths.envelope.possible,3369);
  assert.equal(base.hatch.count,paths.envelope.count);
  assert.equal(base.hatch.possible,paths.envelope.possible);
  assert.equal(base.hatch.openFlecks.length,paths.counts.filter(v=>v>0).length);
  for(const r of base.hatch.openFlecks)assert.equal(r.rays,paths.counts[r.id]);
  base.hatch.activeFlecks=base.hatch.openFlecks.length;
  delete base.hatch.openFlecks;
  const {metal,sky}=visibility.mechanism;
  const result={
    rawDigests:raws,configured:field.deviceConfigured,blender:field.blender,
    boundary:boundary.crops,coincidences:boundary.coincidences,ledgePlanes:boundary.ledge.tight,
    originalFaces:faces.faces,
    fringe:{box:fringe.box,cases:fringe.cases,smooth:fringe.smooth},
    spacing:{boxes:spacing.boxes,masks:Object.fromEntries(Object.entries(spacing.masks).map(([scene,rows])=>
      [scene,Object.fromEntries(Object.entries(rows).map(([part,{pixels,cases}])=>[part,{pixels:pixels.length,cases}]))]))},
    shadow:{axes:relay.axes,boxes:relay.boxes,cases:relay.cases,cone:relay.cone},
    geometry:{spirals:visibility.rows,gatePixels:{metal:metal.length,nearby:sky.length}},
    opacity:{size:shape.size,steps:shape.steps,boxes:shape.boxes,variants},
    transmission:{base,sourceSurvey:paths.envelope,candidate:clips,installed,
      prism:disc.prism,activeOrigins:disc.activeOrigins,plugOverHatch:disc.hatchPlugFactor,
      receiverPrediction:field.validation},
    sameDirections:{coarse:{...coarse,directions:disc.directions,paths:disc.paths},
                    fine:{...detail,directions:fine.directions,paths:fine.paths}}
  };
  return {result,gateMask:visibility.mechanism};
}

module.exports={evidence};
