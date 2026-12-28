'use strict';
// node scenes/tide_gate/signal/globe/verify.cjs [--work scratch-root]
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {luma,diff,digest,defaultRoot,json,sharp,mean,circle}=require('./frames.cjs');
const work=process.argv[2]==='--work';
const root=work?resolve(process.argv[3]||defaultRoot):__dirname;
const file=name=>join(__dirname,name);
const data=name=>json(join(root,name+'.json'));
const {held,natural,audit,survey,ideal,frames,diagnostics,pairs,revision,plates,circuits,isolated}=data('readings');
const uv=data('transfer');
const lock=json(file('lock.json'));
const joint=json(file('provenance.json'));
const approx=(a,b,tol=2e-6)=>assert(Math.abs(a-b)<tol,[a,b,tol].join(' / '));
const hex=str=>assert(/^[a-f0-9]{64}$/.test(str));
const hash=(name,want)=>assert.equal(digest(file(name)),want,name);
const checkHashes=list=>Object.entries(list).forEach(([name,want])=>
  hash(['prism.py','module.py'].includes(name)?'../'+name:name,want));
function controls() {
  hash('../measurements.json','0670c8ac9e02af14057285bdb6e3008ded1c1268e1f9ecee75dac071984b3cca');
  hash('stage1.json','8d93022f89ae6fcb10f74b6ba0ca125c4ca001e5200c3a22bc69bbcd3897a1e1');
  hash('lock.json','f69e174835606d00b2845b4fb79c055ca67a3c8b58958569499252519329731f');
  hash('lock.json',revision);
  hash('../module.py',lock['scenes/tide_gate/signal/module.py']);
  assert.equal(revision,audit.revision);
  checkHashes(audit.worker);
  assert.deepEqual(audit.device,{backend:'CUDA',device:'NVIDIA GeForce GTX 980 Ti (Display)'});
  assert.equal(held.fixture,'hatch-3');
  assert.equal(held.version,'5.2.6 LTS');
  assert.equal(held.exposure,0);
  assert.equal(held.samples,36);
  assert.equal(held.clampIndirect,36);
  assert.equal(held.volumeBounces,5);
  assert.equal(held.baseObjects,230);
  assert.equal(held.baseFaces,684770);
  assert.deepEqual(held.camera,[[0,-3.4,1.64],[0,15,1.8608],32]);
  assert.deepEqual(held.sensor.parent,[2048,1152]);
  assert.deepEqual(held.sensor.box,[168,88,576,576]);
  assert.deepEqual(held.lightgroups,['Natural','Star','Pilot','Cabin','Buoys','Beam','Near','Far','Watch']);
  assert.equal(audit.checks.length,8);
  assert(audit.checks.some(c=>c.mood==='day'&&c.switch&&c.state==='field'));
  for(const c of audit.checks) {
    const on=c.switch&&c.state==='field'&&c.mood!=='day';
    assert.equal(c.rear,on?10:0);
    assert.equal(c.peak,on?10:0);
  }
  for(const [mood,az] of Object.entries({dawn:22.5,day:38,night:119})) {
    const j=joint[mood];
    assert.equal(natural[mood].azimuth,az);
    assert.deepEqual(natural[mood],j.natural);
    assert.deepEqual(j.device,audit.device);
    assert.deepEqual(j.size,[1024,576]);
    assert.equal(j.seed,1827);
    assert.equal(j.samples,36);
    if(mood==='day') assert.deepEqual(j.allPixelZeros,held.lightgroups.slice(1));
    hex(j.receipt);
    for(const site of ['warm','outside','hoop']) for(let c=0;c<3;c++) {
      const sum=held.lightgroups.reduce((s,k)=>s+j.fields[k][site][c],0);
      approx(sum,j.fields.Combined[site][c],.0005);
      if(mood==='day') for(const g of held.lightgroups.slice(1)) assert.equal(j.fields[g][site][c],0);
    }
  }
  const {Pilot,Star,Combined}=joint.night.fields;
  for(const site of ['warm','hoop']) {
    assert(Pilot[site][0]/Combined[site][0]>.8);
    assert(Star[site][0]/Combined[site][0]<.01);
  }
}
function geometry() {
  const ideal2=require('./sphere.cjs').targets();
  for(const name of ['old','prism']) {
    const m=survey[name];
    for(const hash of Object.values(m.cache)) hex(hash);
    const {counts,openFraction}=m.aperture;
    approx(openFraction,counts.backWall/Object.values(counts).reduce((a,b)=>a+b));
    assert(openFraction>.70);
    assert.equal(counts.stone,m.masks.stone.pixels);
    for(const [side,v] of Object.entries(m.poles)) {
      assert.deepEqual(v.tipMm,[0,0,side==='upper'?373:-373]);
      for(const [key,value] of Object.entries({innerMm:382,outerMm:398,metalMm:400,airGapMm:9,outerGapMm:2}))
        approx(v[key],value,.001);
      assert.equal(v.view.hit,side==='upper'?'Signal · Polar wires':'T0 · Polar mounts');
    }
    for(const [site,point] of Object.entries(m.receivers)) {
      assert.deepEqual(point.worldLocalM,[site==='near'?-.174:-.224,.121,0]);
      assert.equal(point.aperture.pixels,site==='near'?153:150);
      assert.equal(point.core.pixels,site==='near'?72:70);
      assert.equal(point.visible.material,'Signal · Ivory');
      assert.equal(point.visible.surface,'Glass · Window');
      const p=ideal2[site];
      assert(Math.hypot(...diff(ideal[site].pixel,p.pixel))<1e-6);
      assert(Math.hypot(...diff(point.pixel,p.pixel))<.005);
      approx(point.visible.incidenceDeg,p.incidenceDeg,.05);
      approx(point.visible.pathMm,p.pathMm,.1);
    }
    assert.equal(m.masks.sky.pixels,193);
  }
  assert.deepEqual(survey.old.receivers,survey.prism.receivers);
  assert.deepEqual(survey.old.poles,survey.prism.poles);
  approx(survey.old.geometry.tableMm2,survey.prism.geometry.tableMm2,.01);
  assert(survey.prism.masks.stone.pixels>1.2*survey.old.masks.stone.pixels);
  assert(survey.prism.aperture.openFraction>survey.old.aperture.openFraction-.008);
}
function beams() {
  const placement=data('placement');
  for(const name of ['old','prism']) {
    const b=uv[name],t=placement[name].tilt;
    const q=b.tilt[1].response.design;
    approx(q.bladeTopAreaMM2+q.bladeBaseAreaMM2,t.upperAndLowerMM2);
    approx(q.topAreaMM2*q.alignedTop+q.baseAreaMM2*q.alignedBase,t.alignedMM2);
    approx(t.edgeYmm,-520*Math.sin(Math.PI/30));
    for (const z of t.sweep) {
      approx(z.totalFraction,1-z.blockedMM2/(q.topAreaMM2+q.baseAreaMM2));
      approx(z.lowerIfNoUpperBlocked,1-z.blockedMM2/q.baseAreaMM2);
    }
    assert(t.sweep[0].blockedMM2<t.sweep[1].blockedMM2&&t.sweep[1].blockedMM2<t.sweep[2].blockedMM2);
    approx(t.sweep[1].lowerIfNoUpperBlocked,q.fractionBase,.002);
  }
  assert.deepEqual(uv.old.data,uv.prism.data);
  const a=uv.old.data;
  assert.equal(a.proxy,'N-BK7');
  assert.equal(a.nm,365);
  approx(a.internal16,.971**.64);
  approx(a.from10,.988**1.6);
  approx(a.cases.bare.forward16,(1-((1-a.n)/(1+a.n))**2)**2*a.internal16);
  approx(a.cases.design.forward16,.910545);
  approx(a.cases.fit.forward16,.901716);
  for(const f of Object.values(a.cases)) {
    approx(f.Rfront+f.Tfront+f.Afilm,1);
    approx(f.forward16,f.Tfront*f.Tinner*a.internal16);
    assert(f.conditional16[0]<f.forward16&&f.forward16<f.conditional16[1]);
  }
  for(const b of [uv.old,uv.prism]) {
    assert.deepEqual(b.blade,{v:-.520,u:[-.25,.25],z:[-.27,0]});
    for(const k of ['normal','tilt','day','dawn']) {
      assert.deepEqual(b[k].map(t=>t.bundle),[144,288]);
      for(const t of b[k]) {
        const {design,bare}=t.response;
        const hits=t.incidentHits.top+t.incidentHits.base;
        approx(design.forwardPerHit*hits*t.pitchMm**2,design.topAreaMM2+design.baseAreaMM2);
        approx(design.vsBareJewel,(design.topAreaMM2+design.baseAreaMM2)/t.bareJewelAreaMM2);
        if(['day','dawn'].includes(k)) {
          assert.equal(t.wall.bare,hits);
          assert.deepEqual(design,bare);
          assert(t.wall.rearHits>0);
        } else {
          assert.equal(t.wall.filmed,hits);
          assert(design.forwardPerHit>bare.forwardPerHit);
          approx(design.fractionTop,1);
          approx(design.alignedBase,0);
          approx(design.fractionBase,design.bladeBaseAreaMM2/design.baseAreaMM2);
          if(k==='normal') {
            assert.equal(design.fractionBase,0);
            approx(design.alignedTop,1);
          } else {
            assert(design.fractionBase>.75 && design.fractionBase<.82);
            approx(t.edgeCorrectionMm,520*Math.tan(Math.PI/30),.001);
            assert(design.alignedTop>.90&&design.alignedTop<.92);
          }
        }
      }
    }
  }
}
function printChecks() {
  for(const [name,row] of Object.entries(frames)) {
    const [mood,cut,mode,i,diagnostic]=name.split('-');
    assert.equal(row.seed,i==='1'?1827:7643);
    assert.equal(row.samples,held.samples);
    assert.deepEqual(row.box,held.sensor.box);
    assert.equal(Object.keys(row.files).length,4);
    Object.values(row.files).forEach(hex);
    hex(row.receipt);
    checkHashes(row.worker);
    const active=mode==='on';
    assert.equal(active,row.peakStar>0);
    assert.equal(row.mode.Star,active);
    for(const g of held.lightgroups.slice(2)) assert.equal(row.mode[g],mood!=='day');
    assert.equal(Object.keys(row.gain).length,6);
    approx(row.gain['Signal · Table'],active?(cut==='dim'?3.3:10):0);
    if(!active) {
      assert(Object.values(row.gain).every(x=>x===0));
      for(const v of Object.values(row.regions)) assert.deepEqual(v.star,[0,0,0]);
    }
    if(mood==='day') assert(row.naturalResidual.every(q=>q.peak<.00005&&q.meanTimes1e9<5));
    const c=row.colour;
    assert.equal(c.common.n,4213);
    assert.equal(c.halfSize.blocks,950);
    assert.equal(c.halfSize.outerOctants.length,8);
    approx(c.iceDeepY,c.faces.Ice.Y50-c.faces.Deep.Y50);
    approx(c.common.blueMinusRed,c.common.meanRGB[2]-c.common.meanRGB[0]);
    if(diagnostic) assert(diagnostics[name]);
  }
  for(const [name,t] of Object.entries(pairs)) {
    const lit=frames[name],off=frames[name.replace('-on-','-off-')];
    assert.equal(lit.seed,off.seed);
    assert.equal(off.peakStar,0);
    const {near,far,outside}=t.regions;
    assert(near.delta[2]>.15 && far.delta[2]>.07);
    assert(near.delta[2]>far.delta[2] && far.deltaY>0);
    assert(Math.abs(outside.delta[2])<.00005 && outside.star[2]<.00005);
    for(const k of ['near','far','outside','hoop','gilt','warm','glint']) {
      const v=t.regions[k];
      const delta=diff(lit.regions[k].combined,off.regions[k].combined);
      diff(lit.regions[k].printRGB,off.regions[k].printRGB).forEach((value,i)=>approx(value,v.codeChange[i]));
      delta.forEach((value,i)=>approx(value,v.delta[i]));
      approx(luma(delta),v.deltaY);
      assert.deepEqual(v.star,lit.regions[k].star);
      if(k==='near'||k==='far') {
        assert(v.positiveFraction>.98);
        assert(Math.abs(v.otherChange[2])<.01);
      }
    }
  }
}
function sampleChecks() {
  const {targets,readings,registration}=data('sites');
  const key=([x,y])=>y*2048+x;
  assert.equal(Object.keys(readings).length,Object.keys(pairs).length+Number(Boolean(isolated)));
  for(const [name,q] of Object.entries(targets)) {
    const n=q.pixels.length;
    const mask=new Set(q.pixels.map(key));
    assert.equal(n,mask.size);
    for(const [tag,samples] of Object.entries(readings)) {
      const observed=(pairs[tag]||isolated).regions[name];
      const [on,off,star]=samples[name];
      for(const row of [on,off,star]) assert(row.length===n&&row.every(Number.isFinite));
      approx(mean(star),observed.star[2],2e-7);
      approx(mean(on)-mean(off),observed.delta[2],2e-7);
      if(name!=='outside') approx(mean(diff(on,off).map(v=>+(v>0))),observed.positiveFraction);
    }
    if(name==='outside'||!registration) continue;
    const r=diagnostics['night-old-on-1-ink'][name];
    assert.equal(n,r.nPredicted);
    assert.equal(q.core.length,r.coreN);
    const star=readings['night-old-on-1'][name][2];
    approx(mean(q.core.map(i=>star[i])),r.starBlue,2e-7);
    const [x0,y0]=registration.corner;
    for(const row of [r,...r.sensitivity]) {
      const pixels=circle(...r.predicted,12.5).filter(([x,y])=>registration.loss[y-y0][x-x0]>row.loss);
      const hit=pixels.filter(p=>mask.has(key(p))).length;
      assert.equal(pixels.length,row.nMarked);
      approx(hit/(pixels.length+n-hit),row.overlap);
      for(const axis of [0,1]) approx(mean(pixels.map(p=>p[axis]+.5)),row.observed[axis]);
    }
  }
}
function extraChecks() {
  const ink=diagnostics['night-old-on-1-ink'];
  const metal=diagnostics['night-old-on-1-metal'];
  if(ink) for(const [k,v] of Object.entries(ink)) {
    assert.deepEqual(v.predicted,survey.old.receivers[k].pixel);
    assert.equal(v.nPredicted,survey.old.receivers[k].aperture.pixels);
    assert.equal(v.coreN,survey.old.receivers[k].core.pixels);
    approx(v.centroidErrorPx,Math.hypot(...diff(v.observed,v.predicted)));
    approx(v.suppressed,1-v.blockedStarBlue/v.starBlue);
    assert(v.suppressed>.85 && v.centroidErrorPx<1 && v.overlap>.75);
  }
  if(metal) {
    for(const v of Object.values(metal))
      approx(v.starBlueDifference,v.open.star[2]-v.black.star[2]);
    assert(metal.gilt.starBlueDifference>.05);
    assert(metal.glint.black.combined[0]<metal.glint.open.combined[0]);
  }
  for (const [k,v] of Object.entries(circuits)) {
    const slate=k.endsWith('slate'),star=k.endsWith('alone')||slate;
    assert.equal(v.mode.Star,star);
    assert.equal(v.peakStar>0,star);
    for(const source of held.lightgroups.slice(2)) assert.equal(v.mode[source],slate);
    if(slate) {
      assert.deepEqual(v.ivory,[0,0,0]);
      for(const k of ['near','far']) assert(v.regions[k].star[2]<.005);
    }
    assert.deepEqual(v.box,held.sensor.box);
    checkHashes(v.worker);
    assert.equal(v.seed,1827);
    if(!star) {
      assert(!Object.values(v.gain).some(Boolean));
      assert(v.naturalResidual.every(q=>q.peak<.0001&&q.meanTimes1e9<5));
    }
  }
  if(isolated) {
    const lit=circuits['night-old-on-1-alone'],dark=circuits['night-old-off-1-dark'];
    for (const [site,data] of Object.entries(isolated.regions)) {
      const natural=diff(lit.regions[site].natural,dark.regions[site].natural);
      for (let i=0;i<3;i++) approx(data.delta[i]-data.star[i],natural[i],.000001);
    }
    for(const k of ['near','far']) {
      const z=isolated.regions[k];
      approx(z.delta[2],lit.regions[k].combined[2]-dark.regions[k].combined[2]);
      approx(z.star[2],pairs['night-old-on-1'].regions[k].star[2],.01);
    }
  }
  if(work) return;
  assert(ink&&metal&&isolated&&circuits['dawn-old-off-1-dark']&&circuits['night-old-on-1-slate']);
  for(const key of ['old','prism']) for(const test of ['night-on-1','night-on-2','dawn-on-1'])
    assert(pairs[test.replace('-on-','-'+key+'-on-')]);
  for(const key of ['night-dim-on-1','day-paint-day-1']) assert(frames[key]);
  for(const name of ['day-old-day-1','night-old-on-1','dawn-old-on-1']) {
    const a=frames[name].colour,b=frames[name.replace('-old-','-prism-')].colour;
    assert(b.common.blueMinusRed>a.common.blueMinusRed);
    assert(b.core.blueMinusRed>a.core.blueMinusRed);
    if(name.startsWith('day')) continue;
    assert(b.common.whiteFraction<a.common.whiteFraction);
  }
}
async function packed() {
  const reflection=data('mirror');
  hash('reflection.py',reflection.worker);
  hash('lock.json',reflection.fixture);
  assert.deepEqual(reflection.device,audit.device);
  const {stats}=require('./reflection.cjs');
  for(const [w,z] of Object.entries(reflection.grids)) {
    assert.deepEqual(stats(z.rows),z.result);
    const observed=+w===2048?circuits['night-old-on-1-slate'].regions.warm.combined[0]:
                                 data('provenance').night.fields.Pilot.warm[0];
    approx(observed,z.result.warm.red);
    const {warm,outer,inner,both,anyPath,entireWindow}=z.result;
    assert.equal(anyPath,outer+inner-both);
    assert(anyPath>.8*warm.n);
    assert(entireWindow.both.red>entireWindow.neither.red);
    const lamp='T0 · Warm reading light';
    assert.equal(z.inputs[0][lamp],outer);
    assert.equal(z.inputs[1][lamp],inner);
  }
  const prior=json(file('stage1.json')),report=json(file('../report.json'));
  assert.deepEqual(Object.keys(report),Object.keys(prior));
  assert.deepEqual(report.plates.slice(0,prior.plates.length),prior.plates);
  assert.deepEqual(report.sources.slice(0,prior.sources.length),prior.sources);
  assert(report.status==='verified'&&report.ready);
  for(const {file:name} of report.plates.slice(prior.plates.length)) {
    if(name.startsWith('plates/size-')) hash('../'+name,json(file('../size/readings.json')).sheets[name].sha256);
    else assert(plates[name]);
  }
  for(const [name,want] of Object.entries(plates)) {
    hash('../'+name,want);
    const {format,width,height}=await sharp(file('../'+name)).metadata();
    assert.equal(format,'webp');
    assert.deepEqual([width,height],[576,576]);
  }
  for(const [name,want] of Object.entries(json(file('manifest.json')))) hash(name,want);
}
async function run() {
  controls();
  geometry();
  beams();
  printChecks();
  sampleChecks();
  extraChecks();
  if(!work) await packed();
  console.log(work?'Checked scratch data':'Verified archived fitting',Object.keys(frames).length,
    'windows,',Object.keys(pairs).length,'physical switch pairs, two registered sites and both UV geometries.');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
