'use strict';
// Replay the new series against the original HDR receipts. Never write into
// the pre-existing report, plates, or independent bench/host studies.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {hash,load,compare,store,archive,reduction}=require('./vessel-meter.cjs');
const {probe,measure}=require('./pocket-meter.cjs');
const {difference}=require('./pocket-difference.cjs');
const {fold}=require('./fold-meter.cjs');
const {rim,support}=require('./rim-meter.cjs');
const {windows}=require('./louvre-meter.cjs');
const {native}=require('./native-meter.cjs');
const {compareScale,phase}=require('./scale-meter.cjs');
const host=require('./host-measurements.json');

const difficult=['night-front','night-left'];
const natShots=[...difficult,'day-front','dawn-front'];
const all=['night','dawn','day'].flatMap(m=>['front','left','right'].map(v=>m+'-'+v));
const recommended='vessel';
const series=[
  ['arc1','arc',all],['sleeve2','light',difficult],['clearFoil','collar',difficult],
  ['press1','pressed',difficult],['draw1','drawn',difficult],
  ['fold1','return_cell',difficult],['split1','splitter',difficult],['polish1','polished',difficult],
  ['campaign1','polished',['day-right','night-right','dawn-front']],
  ['barrel1','barrel',['day-right']],
  ['frit1','frit',['day-right','night-front']],
  ['glaze1','glaze',['night-front']],
  ['core1','core',difficult],['basin1','basin',difficult],['cove1','cove',difficult],
  ['stamp1','stamp',difficult],['vessel1','vessel',all],
  ['louvre1','louvre',difficult],['lozenge1','lozenge',difficult],
];
const close=[['blankSpot','unbored'],['drawSpot','drawn'],['polishSpot','polished'],
             ['arcSpot','arc'],['vesselSpot',recommended]];
const small=[['nativeArc','arc',difficult],['nativeCandidate',recommended,difficult],
             ['smallArc','arc',natShots],['smallCandidate',recommended,natShots]];
const sourceFiles=['module.py','host-meter.cjs','test_vessel.py','test_opt_in.py','test.py',
 'vessel-archive.cjs','vessel-meter.cjs','pocket-meter.cjs','fold-meter.cjs','pocket-difference.cjs',
 'pocket.py','fold_trace.py','host-measurements.json','light-measurements.json','report.json',
 'native-meter.cjs','check_vessel.py','ray-paths.svg','path_figure.py',
 'scale-meter.cjs','review-data.cjs','review.html',
 'rim-meter.cjs','heel_trace.py','wing_trace.py','wing_mesh.py','horizon.py','wings.py','heel.py','press_error.py',
 'groove.py','louvre_trace.py','louvre-meter.cjs','harbour-meter.cjs','locate.cjs'];

async function main(){
  const [root,opt]=process.argv.slice(2);
  assert(root && ['--archive','--check','--summary'].includes(opt));
  const save=opt==='--archive';
  const file=path.join(__dirname,'vessel.json');
  const scene=path.resolve(root,'../joint',host.host,'scenes/tide_gate');
  for(const [name,sum] of Object.entries(host.hostSources))assert.equal(hash(path.join(scene,name)),sum);
  const results={},sources={},geometry={},pairs={},spots={},foldTest={},rimTest={},scaleTest={},windowTest={};
  let fixed=null;
  for(const name of sourceFiles)sources[name]=hash(path.join(__dirname,name));
  function storeSources(rec){
    for(const [name,sum] of Object.entries(rec.source)){
      if(sources[name])assert.equal(sources[name],sum);
      sources[name]=sum;
    }
    const model=rec.model;
    if(model.fixedMeshes){
      if(fixed)assert.deepEqual(fixed,model.fixedMeshes);
      fixed=model.fixedMeshes;
    }
    if(rec.source['vessel_host.py'])assert(model.fixedMeshes);
    return Object.keys(rec.source);
  }
  function plate(row,tag){
    const pic='vessel-plates/'+tag+'.webp';
    const sha=hash(path.join(__dirname,pic));
    if(save)assert.equal(row.plate,sha);
    return {file:pic,sha256:sha};
  }
  for(const [dir,variant,shots] of series){
    const recs=await compare(root,dir,variant,shots,save);
    for(const shot of shots){
      const tag=shot+'-'+variant,rec=recs[tag];
      const key=variant==='light'?shot+'-sleeve':tag;
      assert(!results[tag]);
      const fitting=rec.model.fitting;
      if(save && ['arc','light'].includes(variant))
        rec.plate=await archive(path.join(root,dir,key+'.png'),tag);
      if(fitting){
        if(geometry[variant])assert.deepEqual(geometry[variant],fitting);
        geometry[variant]=fitting;
      }
      const row={arc:rec.arc,dir,files:storeSources(rec),raw:rec.raw,png:rec.png,
        plate:plate(rec,tag),power:rec.model.readback,
        lamps:rec.model.emitters,meter:rec.meter};
      const needGrid=['arc','basin','cove','stamp','vessel','lozenge'].includes(variant);
      const frame=needGrid||difficult.includes(shot)?await load(path.join(root,dir),key):null;
      if(needGrid)row.phase=[1024,1600].map(w=>phase(frame,w));
      if(difficult.includes(shot)){
        row.pocket=measure(root,frame);
        if(['drawn','frit','core','basin','cove','stamp'].includes(variant))pairs[tag]=frame;
        if(variant==='vessel'){
          row.reduction=reduction(pairs[shot+'-stamp'],frame);
          pairs[tag]=frame;
        }
        if(variant==='louvre')windowTest[tag]=windows(root,pairs[shot+'-vessel'],frame);
        if(variant==='lozenge'){
          const base=shot+'-vessel';
          const grid=w=>compareScale(pairs[base],frame,w);
          scaleTest[tag]={base,coarse:grid(1024),normal:grid(1600)};
        }
        if(['return_cell','splitter','polished'].includes(variant))
          foldTest[tag]=fold(root,pairs[shot+'-drawn'],frame);
        if(variant==='polished')rimTest[tag]=rim(root,pairs[shot+'-drawn'],frame);
        if(variant==='glaze')rimTest[tag]=rim(root,pairs[shot+'-frit'],frame);
        if(variant==='basin'){
          rimTest[shot+'-core']=rim(root,frame,pairs[shot+'-core']);
          foldTest[shot+'-core']=fold(root,frame,pairs[shot+'-core']);
        }
        if(variant==='cove')rimTest[tag]=rim(root,pairs[shot+'-basin'],frame);
        if(['cove','glaze'].includes(variant)){
          const base=pairs[shot+(variant==='glaze'?'-frit':'-basin')];
          rimTest[tag].support=[1024,1600].map(w=>support(root,base,frame,w));
        }
        if(variant==='stamp'){
          const base=shot+(fitting.wings?'-cove':'-basin');
          const grid=w=>compareScale(pairs[base],frame,w);
          scaleTest[shot]={base,coarse:grid(1024),normal:grid(1600)};
        }
      }
      results[tag]=row;
    }
  }
  const macro={};
  for(const [dir,variant] of close){
    const rec=await probe(root,dir,variant,'front',true,save);
    const frame=await load(path.join(root,dir),rec.tag);
    macro[variant]=frame;
    const {samples,gate,size,origin,roi}=frame.rec;
    const row={arc:'night-front-arc',dir,files:storeSources(rec),raw:rec.raw,png:rec.png,
      plate:plate(rec,rec.tag),model:rec.model,samples,gate,size,origin,roi,pocket:rec.summary};
    spots[rec.tag]=row;
  }
  const read=name=>JSON.parse(fs.readFileSync(path.join(root,'pocket',name+'.json'),'utf8'));
  const closeRecess=difference(root,macro.unbored,macro.drawn);
  foldTest['night-front-polished-close']=fold(root,macro.drawn,macro.polished);
  const nativeFrames={};
  for(const [dir,variant,shots] of small)for(const shot of shots){
    const r=await native(root,dir,variant,shot,save);
    const files=storeSources(r);
    const rec={...r,dir,files,arc:shot+'-arc',plate:plate(r,r.tag)};
    delete rec.source;
    nativeFrames[r.tag]=rec;
  }
  const {hostSources,device,seed,samples,size,omitted,version}=host;
  const evidence={revision:host.host,hostSources,device,seed,samples,size,omitted,version,recommended,
    sources,geometry,fixed,frames:results,spots,nativeFrames,scaleTest,projected:read('pocket'),foldEstimate:read('fold'),
    closeRecess,foldTest,rimTest,heel:read('heel'),wing:read('wing'),horizon:read('horizon'),
    wingMesh:read('wing-mesh'),press:read('press'),groove:read('groove'),louvre:read('louvre'),
    windowTest,harbour:read('harbour')};
  if(save)store(file,evidence);
  if(opt==='--check'){
    const actual=JSON.parse(JSON.stringify(evidence,(k,v)=>typeof v==='number'?Number(v.toPrecision(8)):v));
    assert.deepEqual(actual,JSON.parse(fs.readFileSync(file,'utf8')));
  }
  console.log('Verified',Object.keys(results).length,'host records,',Object.keys(spots).length,
    'magnified crops and',Object.keys(nativeFrames).length,'small native borders.');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
