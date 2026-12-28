'use strict';
// Four little sources are measured independently of the changes to the base
// material. Apertures come from the mirror construction or are held regions.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const {load,stats}=require('./mosaic.cjs');
const {opens,fixed}=require('./landing.cjs');
const file=(dir,key)=>fs.readFileSync(path.join(dir,key));
const data=(dir,key)=>JSON.parse(file(dir,key+'.json'));
const sum=v=>v.reduce((a,b)=>a+b,0);
const onQuay={
  horn:[380,454,458,512],lip:[393,523,438,537],locker:[180,478,265,531],
  deck:[451,550,600,575],outer:[571,558,681,574],sky:[681,45,724,100],
  clock:[437,97,468,129],gold:[437,515,468,535],hawser:[343,528,387,568]
};
function fit(x,y,b){return x>=b[0]&&x<b[2]&&y>=b[1]&&y<b[3];}
function lines(root,clock){
  if(clock){
    const t=data(root,'watch-1/reference-31'),q=data(root,'watch-1/reference-13');
    assert.equal(t.sites,38440);
    assert.deepEqual(t.source,q.source);
    assert.equal(t.reflect.clear,t.paths.length);
    assert.equal(t.reflect.clear+t.reflect[t.dial.name]+sum(Object.entries(t.reflect).filter(([k])=>k!==t.dial.name&&k!=='clear').map(([k,v])=>v)),t.face.oak);
    assert(t.paths.every(([x,y])=>fit(x,y,onQuay.gold)));
    for(const k of ['direct','reflect'])assert(Math.abs(t[k].clear/t.sites-q[k].clear/q.sites)<.004);
    return {n:t.sites,glints:t.paths.length,clear:t.direct.clear,bounds:t.footprint,area:t.dial.area};
  }
  const t=data(root,'berth-1/cleat-11'),rows=t.rows;
  assert.equal(rows.length,14);assert.equal(t.samples,11);
  const pts=rows.flatMap(r=>r.glints);
  assert(rows.every(r=>!r.lint&&!sum(r.seen)));
  assert(pts.every(([x,y])=>fit(x,y,onQuay.lip)));
  return {n:t.samples*t.samples*rows.length,glints:pts.length,area:sum(rows.map(r=>r.area)),
    eyes:rows[0].seen.length,lintSites:234};
}
async function run(root,type='cleat'){
  const clock=type==='clock';
  assert(['clock','cleat'].includes(type));
  const controls=clock?['model-12/night','watch-2/night-clock','watch-2/night-pools']:
    ['model-10/night-cleatoff','model-10/night'];
  const rays=lines(root,clock);
  const states=[];
  let ref;
  for(const [j,key] of controls.entries()){
    const dir=path.dirname(path.join(root,key)),tag=path.basename(key);
    const d=await load(dir,tag),r=d.rec;
    assert.equal(r.mood,'night');assert.deepEqual(r.size,[1024,576]);
    if(!ref)ref=r;
    for(const k of [...fixed,'objects','vertices','faces'])assert.deepEqual(r[k],ref[k],k);
    const canonical=v=>v.craft.filter(s=>!['firstwatch','cleatlight','cleatoff','pools'].includes(s));
    assert.deepEqual(canonical(r),canonical(ref));
    const diff=Object.keys({...r.source,...ref.source}).filter(k=>r.source[k]!==ref.source[k]).sort();
    assert.deepEqual(diff,clock&&j?['expose.py','fitting.py','horology.py',...(j===2?['pools.py']:[])]:[]);
    if(clock){
      assert.equal(r.parts.fairlead.lit,true);
      assert.equal(!!r.parts.planks,j===2);
      if(j){
        assert.equal(r.parts.dial.lit,true);assert.equal(r.parts.dial.newLights,0);
        assert.equal(r.parts.dial.circuit,'Watch');
        assert.equal(r.parts.dial.area,rays.area);
      }else assert(!r.parts.dial);
    }else{
      const k=r.parts.fairlead;
      assert.equal(k.circuit,'Pilot');
      assert.equal(k.lit,j===1);
      assert.deepEqual(k.windows,ref.parts.fairlead.windows);
      assert.equal(k.area,rays.area);
      assert(Math.abs(k.power*k.area-(j?.077:0))<1e-8);
    }
    const planes={combined:d.pixels,display:d.display};
    for(const k of ['Natural','Pilot','Watch'])planes[k]=opens(dir,tag,r,k);
    const meters={};
    for(const [name,b] of Object.entries(onQuay)){
      const sample=meters[name]={};
      for(const [kind,v] of Object.entries(planes)){
        const q=[];
        for(let y=b[1];y<b[3];y++)for(let x=b[0];x<b[2];x++)q.push(v[y*1024+x]);
        sample[kind]=stats(q);
      }
    }
    const files=Object.fromEntries(['.json','.png','.exr','-Natural.exr','-Pilot.exr','-Watch.exr']
      .map(s=>[s,digest(file(root,key+s))]));
    states.push({key,files,meters});
  }
  const proof={type,controls,rays,onQuay,states,samples:ref.samples,seed:ref.seed};
  for(const k of clock?['clock','gold','deck','outer','lip','locker']:['horn','lip','deck','outer','hawser','locker']){
    const row=states.map(t=>t.meters[k]),metric=clock?'Watch':'Pilot';
    console.log(k,row[0].display.n,'mean / sd / p95 / p99 / circuit / Natural');
    for(const t of row)console.log(...[t.display.mean,t.display.sd,t.display.p95,t.display.p99,t[metric].mean,t.Natural.mean].map(x=>x.toFixed(5)));
  }
  fs.writeFileSync(path.join(root,(clock?'watch-2/clock':'model-10/cleat')+'.json'),JSON.stringify(proof,null,2)+'\n');
  return proof;
}
function compare(root,type){
  const clock=type==='clock',proof=data(root,clock?'watch-2/clock':'model-10/cleat');
  assert.equal(type,proof.type);
  assert.deepEqual(proof.rays,lines(root,clock));
  assert.deepEqual(proof.onQuay,onQuay);
  const {states,controls,rays}=proof;
  assert.deepEqual(controls,states.map(x=>x.key));
  assert.equal(states.length,clock?3:2);
  assert.deepEqual([proof.seed,proof.samples],[1827,40]);
  for(const s of states){
    for(const [suffix,sha] of Object.entries(s.files))assert.equal(digest(file(root,s.key+suffix)),sha);
  }
  const names=clock?['clock','gold','lip','deck','locker']:['lip','horn','hawser','deck','locker'];
  const columns=states.map(({meters:m})=>[
    ...names.map(k=>m[k].display.mean.toFixed(2)),
    m.lip.display.p95.toFixed(2),
    m.lip.Pilot.mean.toFixed(5),
    m.gold.Watch.mean.toFixed(5)
  ]);
  assert.deepEqual(columns.map(c=>c[0]),clock?['49.66','133.60','133.60']:['25.90','58.26']);
  const patch=(key,label,name,explain)=>({key,label,name,shapes:[{rect:onQuay[key]}],explain});
  return {
    tag:type,study:'signal',notes:'LANDING.md',secondary:true,folder:'.',controls,
    labels:clock?['Unlit dial','Lit dial','Lit · cupped oak']:['Unlit cleat','Lit cleat'],
    matches:clock?[['Clock alone','0','1'],['Wet finish','1','2'],['Together','0','2']]:[['Two amber strips','0','1']],
    series:clock?'Watch · Night':'Pilot · Night',
    title:clock?'Can the clock put a reflection on the pier?':'A pool of light beneath the cleat',
    short:clock?'The reflected dial':'The mooring cleat',
    caption:clock?'Turn on the clock at the observatory. Follow its reflection down to the oak. Then try a second wet finish.':'Two small strips illuminate the mooring cleat from below. Compare the brass lip and the two boards under it.',
    sites:[
      ...(clock?[patch('gold','Reflection','Below the clock · 620 pixels','The reflection sits beside the two strips. See how the broken surface interrupts its outline.'),
        patch('clock','Clock','Face of the clock · 992 pixels','The existing dial emits from the front. Its hands stay in shadow.')]:[
        patch('horn','Cleat','Cleat and base','The legs reflect warm light from below. Neither emitting strip is in direct view.')]),
      patch('lip','Planks','Below the cleat · 630 pixels','This strip contains every predicted reflection from the undersides of the cleat.'),
      patch('locker','Locker','Locker · 4,505 pixels','Check the dark opening and spool beside the new light.')],
    held:'The fittings remain in place. The three floating markers keep their original positions in this test. Each plate uses 40 samples per pixel and seed 1827.',
    look:clock?'Read the dark hands against the face. Then find the amber patch on the second seam, just to the right of the cleat.':'Look for two streaks below the brass base. Check that there is no white streak on top of the cleat.',
    result:clock?'The clock lifts the reflected area from 32 to 46 levels. Cupped boards bring it back to 42 and turn the two streaks from the cleat into narrower dabs. The brighter end of the cleat reflection rises from 117 to 166.':'The planks beneath the cleat rise from 26 to 58 display levels. The average within the locker changes by less than a hundredth. I kept the two strips.',
    limit:clock?'The last change alters the height normal, surface roughness and water coating together. The wood silhouette stays fixed. The same seed gives a useful comparison but does not measure variance.':'These strips add light to the Pilot circuit. The first design let one nearby eye see an emitter. Only the corrected version is shown.',
    next:clock?'Check the two reflections again beside the bound rope end and in the larger print.':'Check a second amber return from the clock beside this one.',
    readings:{title:'What reaches the oak',columns,
      rows:[...(clock?['Dial','Reflection','Below cleat']:['Below cleat','Cleat','Rope']),
        'Middle planks','Locker','Cleat · 95th pct.','Pilot below cleat','Watch below dial'],
      note:'Means on a 0–255 display scale, followed by a bright percentile and two scene-linear Y means. A flat mirror test predicts '+rays.glints.toLocaleString('en-US')+' open paths from '+rays.n.toLocaleString('en-US')+' sampled sites. The print includes the real surface roughness.'},
    sources:clock?[
      {title:'Rendering of Wet Materials · Jensen, Legakis and Dorsey',url:'https://graphics.ucsd.edu/~henrik/papers/rendering_wet_materials/',
        use:'Why water in a porous material and water on its surface can change both lightness and sheen.'},
      {title:'Physically based wet surfaces · Sébastien Lagarde',url:'https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/',
        use:'Separate a wet substrate from the smoother layer where liquid collects.'}
    ]:[{title:'Area lights · Physically Based Rendering',url:'https://www.pbr-book.org/4ed/Light_Sources/Area_Lights',
      use:'Orientation and projected area set how each strip contributes.'}]
  };
}
module.exports={run,lines,onQuay,compare};
if(require.main===module)run(process.argv[2],process.argv[3]).catch(e=>{console.error(e);process.exitCode=1;});
