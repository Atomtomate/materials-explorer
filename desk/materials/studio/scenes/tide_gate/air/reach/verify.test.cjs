'use strict';
// node --test scenes/tide_gate/air/reach/verify.test.cjs
const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
require('./verify_shore.cjs');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const {frames,profiles,switches,survival,source,selected}=require('./metrics.json');
const cases=require('./cases.cjs'),lock=require('./lock.json'),rays=require('./rays.json');
const names=cases.map(k=>k.replace('-wind-','-'+selected+'-')).concat(
  cases.filter(k=>k.includes('-wind-inlet-')).map(k=>selected==='wall'?k:k.replace('-wind-','-wall-')));
const file=p=>path.join(__dirname,p);
const digest=p=>createHash('sha256').update(fs.readFileSync(file(p))).digest('hex');
const close=(v,w,t=1e-6)=>assert(Math.abs(v-w)<t,v+' differs from '+w);
const media=['open','original',selected];
const moods=['day','dawn','night'];
const collars=['white','blue'];
const rects={inlet:[528,300,1512,594],float:[1260,444,1344,508],scope:[5040,1776,5376,2032]};
const set=(a,b)=>assert.deepEqual(a.slice().sort(),b.slice().sort());

test('Frozen host, public component and optical sampler remain identifiable',()=>{
  assert.equal(lock.revision,'joint/hatch-3/code');
  assert.equal(Object.keys(lock.host).length,17);
  for(const [p,h] of Object.entries(source))assert.equal(digest(p),h,p);
  assert.equal(source['../module.py'],lock.t1);
  assert.equal(rays.hostLock,source['lock.json']);
  assert.equal(digest('../../../../cycles_device.py'),rays.helpers['cycles_device.py']);
  for(const state of ['original','wind','wall']){
    const row=rays.integrals[state];
    assert.equal(row.source,state==='original'?lock.t1:source['../'+state+'.py']);
    assert(row.maxError<.005);
    assert.equal(row.hull.measuredField.n,rays.mask.pixels);
    if(state==='original'){
      const {high,low}=row.hull;
      close(high.probes.hull,low.probes.hull);
      assert(low.maxErrorVsGraph<1.e-5);
      assert(low.probes.cabin>high.probes.cabin);
      assert(low.probes.hullEnamel<high.probes.hullEnamel);
      assert(low.driftOnly.mean<high.driftOnly.mean);
      close(low.driftOnly.mean,row.hull.measuredField.mean);
    }else{
      close(row.hull.measuredField.mean,1);
    }
    for(const p of Object.values(row.probes)){
      close(p.tau,Object.values(p.banks).reduce((a,b)=>a+b,0));
      close(p.T,Math.exp(-p.tau));
    }
    for(const k of ['buoy1-white','buoy1-blue','gate']) close(row.probes[k].T,1);
    assert(row.probes.throw.T<1);
    assert.equal(Object.keys(row.locker).length,rays.chamber.blockers.clear);
    for (const t of Object.values(row.locker))close(t,1);
  }
  const area=rays.mask.scanlines.reduce((n,[,x,r])=>n+r-x,0);
  assert.equal(area,rays.mask.pixels);
  assert(area>100);
  assert.equal(rays.key.azimuth,22.5);
  for(const k of Object.values(rays.solar)) for(const test of Object.values(k.tests))
    assert.equal(Object.values(test.counts).reduce((a,b)=>a+b,0),rays.samples);
  const eye=rays.solar.eye.tests;
  assert.equal(eye['22.5'].counts.clear,224);
  assert.equal(eye['25.0'].counts.clear,undefined);
  assert.equal(rays.solar.shaft.tests['22.5'].counts.clear,rays.samples);
  assert.equal(rays.solar.firstStrand.tests['22.5'].counts.clear,12);
  assert.equal(rays.solar.stripeInner.tests['22.5'].counts.clear,449);
  assert.equal(rays.solar.secondStrand.tests['22.5'].counts.clear,rays.samples);
  assert.equal(rays.solar.wallCrest.tests['22.5'].counts.clear,rays.samples);
  assert.equal(rays.solar.rightCrest.disc.open,0);
  assert.equal(rays.solar.water.disc.open,0);
  assert.equal(rays.chamber.blockers.clear,31);
  assert.equal(rays.filter.cyclesType,'BLACKMAN_HARRIS');
  close(rays.filter.cyclesWidth,1.5);
  for(const item of Object.values(rays.solar)){
    const disc=item.disc;
    close(disc.open,(item.tests['22.5'].counts.clear??0)/rays.samples);
    for(const state of ['original','wind','wall'])for(const [i,t] of disc[state].entries()){
      assert(t>=0 && t<=disc.open+1.e-6);
      if(disc.open)assert(t<=disc.skyAndOuter[i]+1.e-6);
    }
  }
  assert(rays.contacts.hullEnamel.material.match(/Midnight vitreous enamel|Keel blue/));
  assert(rays.contacts.receiver.material.endsWith('Inlet'));
  close(rays.contacts.receiver.target[2],0,.001);
  const w=rays.witnesses;
  assert.equal(w.waterHit.receiverInCone,w.waterHit.n);
  assert.equal(w.darkWater.coneOnSightline,0);
  assert.equal(w.shaft.coneOnSightline,w.shaft.n);
  assert.equal(w.darkAir.coneOnSightline,0);
  assert.equal(w.throughGate.coneOnSightline,0);
  assert.equal(w.outerWater.receiverInCone,0);
  assert.equal(w.darkAir.materials.clear,w.darkAir.n);
  assert.equal(w.nearBlue.materials['T0 · Cobalt glaze'],w.nearBlue.n);
  assert.equal(w.nearBlue.coneOnSightline,0);
  assert.equal(w.nearRock.materials['T0 · Basalt footing'],80);
  assert.equal(w.rockWater.materials['Water · Inlet'],80);
  for(const a of [w.nearRock,w.rockWater])assert.equal(a.coneOnSightline,0);
  for(const [k,mask] of Object.entries(rays.receiverMasks)){
    assert.equal(mask.scanlines.reduce((n,[,x,r])=>n+r-x,0),mask.pixels,k);
    for(const f of Object.values(frames))if(f.hull)assert.equal(f.areas[k].n,mask.pixels);
  }
});

test('All 50 receipts agree on camera, neighbours, device, sampling, circuits and crop',()=>{
  assert.equal(names.length,50);
  set(Object.keys(frames),names);
  const ref=frames[names[0]].meta,neighbours={},banks={};
  for(const [id,f] of Object.entries(frames)){
    const m=f.meta;
    assert.equal(m.id,id.replace('-wall-','-wind-')+'-24');
    assert.equal(id,[m.mood,m.state,m.crop,m.lights.Beam?'on':'off',m.seed].join('-'));
    assert.equal(m.samples,24);
    assert.equal(m.volumeBounces,5);
    assert.equal(m.ev,0);
    assert.equal(m.indirectClamp,36);
    assert.deepEqual(m.rect,rects[m.crop]);
    assert.deepEqual(m.gate,m.crop==='scope'?[6144,3456]:[1536,864]);
    assert.equal(m.objects-m.airObjects,223);
    assert.equal(m.variant,({open:null,original:lock.t1,wind:source['../wind.py'],wall:source['../wall.py']})[m.state]);
    assert.deepEqual(m.device,ref.device);
    assert.equal(m.version,ref.version);
    assert(m.secondsAfterQueue>0 && m.secondsAfterQueue<=m.secondsWithQueue);
    assert(m.relativeResidual<1e-5 && m.peaks.Natural>0);
    assert.deepEqual(m.solar,({dawn:[22.5,8.2],day:[38,37],night:[119,29]})[m.mood]);
    assert.equal(Object.keys(m.lights).length,8);
    for(const [name,on] of Object.entries(m.lights)){
      if(m.mood==='day')assert.equal(on,false);
      else if(name!=='Beam')assert.equal(on,true);
      if(!on)assert.equal(m.peaks[name],0);
    }
    assert.equal(m.beamState.watts,m.lights.Beam?64000:0);
    assert.equal(m.beamState.emission,m.lights.Beam?42:0);
    set(Object.keys(f.bands),Object.keys(f.stripes));
    for (const [k,pair] of Object.entries(f.bands)){
      set(Object.keys(pair),Object.keys(m.peaks));
      for (const [i,colour] of collars.entries()){
        const total=Object.values(pair).reduce((a,p)=>a+p[i],0);
        close(total,f.stripes[k][colour].mean,1e-5);
        close(pair.Beam[i],f.stripes[k][colour].beam);
      }
      for(const [c,on] of Object.entries(m.lights))
        if(!on)assert.deepEqual(pair[c],[0,0]);
    }
    neighbours[m.mood]??=m.neighbours;
    banks[m.state]??=m.banks;
    assert.equal(neighbours[m.mood],m.neighbours);
    assert.equal(banks[m.state],m.banks);
    if(f.hull) {
      assert.equal(f.hull.n,rays.mask.pixels);
      const h=f.hull.mean;
      close(f.hull.port,1-h/f.areas.port.mean);
      close(f.hull.starboard,1-h/f.areas.starboard.mean);
      close(f.hull.both,1-2*h/(f.areas.port.mean+f.areas.starboard.mean));
      close(f.rockEdge.weber,1-f.areas.nearRock.mean/f.areas.rockWater.mean);
      close(f.rockEdge.blocks,1-f.areas.nearRock.blocks/f.areas.rockWater.blocks);
      for(const [name,parts] of Object.entries(f.circuit)){
        set(Object.keys(parts),Object.keys(m.peaks));
        close(parts.Beam,f.areas[name].beam);
        close(Object.values(parts).reduce((a,b)=>a+b,0),f.areas[name].mean,1.e-5);
        for(const [k,on] of Object.entries(m.lights))if(!on)assert.equal(parts[k],0);
      }
      if(m.mood==='night'){
        const c=f.circuit;
        assert(c.warmThrow.Near>c.warmThrow.Beam);
        assert(c.nearPupil.Near>c.nearPupil.Far);
        assert(c.farPupil.Far>c.farPupil.Near);
      }
    }
  }
  assert.equal(Object.keys(profiles).length,9);
  for(const p of Object.values(profiles)){
    assert.equal(p.peaks.length,25);
    for (const [name,n] of [['left',16],['right',26]])for (const k of ['radiance','opacity']){
      const sample=p.walls[name][k];
      assert.equal(sample.peaks.length,n);
      assert(sample.peakMassTwoRows>=0 && sample.peakMassTwoRows<=1);
      assert(sample.runPx>=0 && sample.runPx<=8*n);
    }
    for(const [i,column] of p.grid.entries()){
      assert.equal(column.length,10);
      close(p.peaks[i],Math.max(...column));
    }
  }
});

test('Wind B and wall curls keep the marker paths and gate axis matched',()=>{
  const map=require('./map.json'),context=require('./context.json');
  for(const [p,h] of Object.entries(map.source))
    assert.equal(digest(p==='check_wall.py'?p:'../'+p),h);
  assert.equal(map.source['wind.py'],context.context['model-5/dawn'].t1);
  assert.equal(context.chamber.dawn.blockers.clear,rays.chamber.blockers.clear);
  assert.equal(context.context['model-3/dawn'].port,lock.host['port.py']);
  assert.notEqual(context.context['model-5/dawn'].port,lock.host['port.py']);
  assert.equal(context.revisedArc.sun.eye.clear,984);
  assert.equal(map.pointsEach,65536);
  for(const k of ['Pier wash','Windward hook']){
    const b=map.banks[k];
    assert(b.meanRelativeDeviation<.001 && b.determinantError<1.e-7);
    close(b.crossSection_m2[0]/b.crossSection_m2[1],1,.0005);
  }
  const {wind,wall}=rays.integrals;
  for(const name of ['hullEnamel','cabin','nearTower','farTower','gate','gatePupil',
                     'throw','waterView','shaftView','shaftLight']){
    close(wind.probes[name].T,wall.probes[name].T,1.e-5);
  }
  for(const patches of Object.values(rays.coverage))
    for(const k of Object.values(patches))k.wind.forEach((v,i)=>close(v,k.wall[i],1.e-5));
  assert.equal(Object.keys(wind.receiver).length,2*rays.receiverMasks.waterCore.pixels);
  set(Object.keys(wind.receiver),Object.keys(wall.receiver));
  const delta=[];
  for(const [k,v] of Object.entries(wall.receiver)){
    if(k.startsWith('core-eye-'))close(v,wind.receiver[k]);
    else delta.push(v-wind.receiver[k]);
  }
  assert.equal(delta.filter(t=>t>.01).length,7);
  close(Math.max(...delta),.03082,5.e-6);
  close(delta.reduce((a,b)=>a+b)/delta.length,.00065,5.e-6);
  assert.equal(map.banks['Windward hook'].map.frequency,.98);
});

test('Far samples use matching paint, position and estimator on both seeds',()=>{
  for(const mood of moods)for(const seed of [1827,3929])for(const crop of mood==='night'?['scope']:['float','scope']){
    const row=medium=>frames[[mood,medium,crop,mood==='day'?'off':'on',seed].join('-')];
    const high=crop==='scope',width=high?6144:1536;
    for(const medium of media){
      const f=row(medium),p=f.stripes.far;
      for(const k of collars){
        const c=rays.coverage[width]['buoy3-'+k];
        assert.deepEqual(p[k].box,c.box);
        assert.equal(p[k].rows,high?5:1);
        assert.equal(p[k].n,high?60:3);
        assert.equal(c.original.length,p[k].n);
        assert.equal(c.wind.length,p[k].n);
        assert.equal(c.cone.pixels,p[k].n);
        assert.equal(c.cone.onSightline,c.cone.pixels);
        assert.equal(c.cone.onReceiver,0);
        assert.equal(c.cone.clearToBestAngle,c.cone.pixels);
        for(const [medium,taus] of Object.entries(c.cone.meanTau)){
          const pathT=c[medium].map(v=>-Math.log(v));
          assert(Object.values(taus).reduce((a,b)=>a+b,0)<pathT.reduce((a,b)=>a+b)/c.cone.pixels);
        }
        if(high)assert.deepEqual(c.adjacentBuoySubpixels,
            {[k==='white'?'T0 · Porcelain stripe':'T0 · Cobalt glaze']:608});
        assert(c.cone.receiverAngle[0]>c.cone.halfAngle);
        assert.equal(Object.values(c.subpixels).reduce((a,b)=>a+b,0),16*p[k].n);
        assert.deepEqual(c.firstSubpixels,c.subpixels);
        const [x,y,r,b]=c.box;
        assert.equal(Object.values(c.adjacentBuoySubpixels).reduce((a,b)=>a+b,0),
                     16*((r-x+2)*(b-y+2)-p[k].n));
        assert.equal(Object.values(c.firstContact).reduce((a,b)=>a+b,0),p[k].n);
        for(const sample of [c.subpixels,c.firstContact]) {
          assert.equal(Object.keys(sample).length,1);
          assert(Object.keys(sample)[0].endsWith(k==='white'?'Porcelain stripe':'Cobalt glaze'));
        }
      }
      for(const estimate of ['mean','blocks'])close(p[estimate],
        (p.white[estimate]-p.blue[estimate])/(p.white[estimate]+p.blue[estimate]));
      if(high)assert.deepEqual(f.filtered.far.white.box,
        rays.coverage[1536]['buoy3-white'].box);
      if(medium!=='open'){
        const s=survival[[mood,medium,crop,mood==='day'?'off':'on',seed].join('-')].far;
        close(s.clear,row('open').stripes.far.mean);
        close(s.measured,p.mean);
        for(const k of collars)close(s[k].attenuated+s[k].remainder,p[k].mean);
      }
    }
  }
});

test('Every real lamp comparison changes Beam alone',()=>{
  assert.equal(Object.keys(switches).length,6);
  for(const light of moods.slice(1))for(const medium of ['original','wind','wall']){
    const key=[light,medium,'inlet','on',1827].join('-');
    const on=frames[key],off=frames[key.replace('-on-','-off-')];
    assert.deepEqual({...off.meta.lights,Beam:true},on.meta.lights);
    assert.equal(off.meta.lights.Beam,false);
    for(const k of ['seed','samples','variant','neighbours','banks','ev','volumeBounces'])
      assert.equal(on.meta[k],off.meta[k]);
    for(const [k,d] of Object.entries(switches[key])){
      const a=on.areas[k],b=off.areas[k];
      close(d.signed,a.mean-b.mean,1e-5);
      assert(d.absolute+1e-6>=Math.abs(d.signed));
      close(d.group,a.beam);
      close(b.beam,0);
      close(d.residual,d.signed-d.group);
    }
  }
  for(const seed of [1827,3929]){
    const key=['night',selected,'scope','on',seed].join('-');
    const on=frames[key],off=frames[key.replace('-on-','-off-')];
    assert.deepEqual({...off.meta.lights,Beam:true},on.meta.lights);
    assert.equal(off.meta.lights.Beam,false);
    for (const k of ['seed','samples','variant','neighbours','banks','rect','ev','volumeBounces'])
      assert.deepEqual(on.meta[k],off.meta[k]);
    for(const band of collars){
      assert.deepEqual(on.stripes.far[band].box,off.stripes.far[band].box);
      assert.equal(off.stripes.far[band].beam,0);
      assert(on.stripes.far[band].beam>0);
    }
  }
});

test('Receiver and hull interpretations survive the switch and robust estimators',()=>{
  const witness=rays.witnesses;
  assert.equal(witness.waterHit.n,57);
  assert.equal(witness.waterHit.materials['Water · Inlet'],57);
  assert.equal(witness.waterAxis.materials['Water · Inlet'],29);
  assert.equal(witness.waterAxis.materials['T0 · Cast brass'],1);
  assert.equal(witness.outerWater.coneOnSightline,57);
  assert.equal(rays.receiverMasks.waterCore.pixels,222);
  assert.equal(rays.receiverMasks.waterOutside.pixels,205);
  const median=f=>1-2*f.hull.median/(f.areas.port.median+f.areas.starboard.median);
  for(const light of ['dawn','night']){
    const key=light+'-wall-inlet-on-1827';
    const d=switches[key],a=frames[key],b=frames[key.replace('-on-','-off-')];
    const original=frames[key.replace('-wall-','-original-')];
    assert(d.shaft.signed>.14 && d.shaft.group>.15);
    assert(d.waterHit.signed>.015 && d.waterHit.group>.015);
    assert(d.waterCore.groupMedian>40*d.waterOutside.groupMedian);
    assert(d.waterCore.brightestShare>.25);
    for(const n of ['darkAir','nearBlue','darkWater','outerWater'])
      assert(d[n].group<.001);
    assert(d.starboard.group>.08 && d.starboard.groupMedian<.0002);
    assert(Math.abs(a.hull.mean-b.hull.mean)<.00004);
    assert(a.hull.both>original.hull.both);
    assert(median(a)>median(original));
    assert(median(b)>median(original));
    assert(a.circuit.warmThrow.Near>.17 && a.circuit.warmThrow.Beam<.0001);
    assert(a.circuit.shaft.Beam>a.circuit.shaft.Far && a.circuit.shaft.Far>.07);
  }
});

test('The staggered footprint and fourfold stripe claims match the records',()=>{
  const lower=rays.coverage[1536],higher=rays.coverage[6144];
  assert.equal(lower['buoy3-white'].adjacentBuoySubpixels['T0 · Cobalt glaze'],40);
  assert.equal(lower['buoy3-blue'].adjacentBuoySubpixels['T0 · Cast brass'],7);
  for(const [id,p] of Object.entries(lower)){
    const label=id.endsWith('-white')?'T0 · Porcelain stripe':'T0 · Cobalt glaze';
    assert.deepEqual(p.firstContact,{[label]:p.wall.length});
    if(!id.startsWith('buoy3'))assert.equal(p.cone.onSightline,0);
  }
  for(const k of collars){
    const T=id=>higher['buoy'+id+'-'+k].wall.reduce((a,b)=>a+b)/higher['buoy'+id+'-'+k].wall.length;
    assert(T(3)<T(2) && T(2)<1);
    assert(lower['buoy1-'+k].wall.every(t=>t===1));
  }
  for(const mood of ['day','dawn']){
    const f=frames[mood+'-wall-inlet-'+(mood==='day'?'off':'on')+'-1827'];
    assert(f.display.near.mean>f.display.middle.mean && f.display.middle.mean>f.display.far.mean);
    const get=state=>profiles[mood+'-'+state+'-inlet-'+(mood==='day'?'off':'on')+'-1827'].walls.left;
    assert.equal(get('original').radiance.runPx,128);
    assert.equal(get('wall').radiance.runPx,32);
    assert.equal(get('wind').opacity.runPx,get('wall').opacity.runPx);
  }
});

test('Fourfold caveats follow from actual per-pixel signal and source contributions',()=>{
  const archive={...frames,...require('./angles/metrics.json').frames};
  const q=require('./influence.json');
  assert.equal(q.source,digest('influence.cjs'));
  set(Object.keys(q.records),Object.keys(archive).filter(id=>id.includes('-scope-')));
  assert.equal(Object.keys(q.records).length,24);
  assert.equal(Object.keys(q.sets).length,12);
  const avg=a=>a.reduce((s,n)=>s+n,0)/a.length;
  const c=(a,b)=>(a-b)/(a+b);
  for(const [id,p] of Object.entries(q.records)){
    const ref=archive[id];
    assert.equal(p.receipt,ref.meta.receipt);
    const means=[],beamless=[],trim=[],reduced=[];
    for(const [i,name] of collars.entries()){
      const {y,light,beam,peak,box}=p.bands[name];
      assert.deepEqual(box,ref.stripes.far[name].box);
      assert.equal(y.length,60);
      close(avg(y),ref.stripes.far[name].mean);
      close(avg(light),ref.bands.far.Natural[i]);
      close(avg(beam),ref.bands.far.Beam[i]);
      const j=(peak.pixel[1]-box[1])*(box[2]-box[0])+peak.pixel[0]-box[0];
      close(Math.max(...y),peak.value);
      close(peak.value,y[j]);
      close(peak.natural,light[j]);
      close(peak.beam,beam[j]);
      const a=avg(y);
      means.push(a);
      close(peak.value/(60*a),p.score[name].peakShare);
      beamless.push(a-avg(beam));
      trim.push(avg(y.slice().sort((x,y)=>x-y).slice(3,57)));
      reduced.push(y.map((_,n)=>avg(y.filter((__,k)=>n!==k))));
    }
    const omit=[...reduced[0].map(v=>c(v,means[1])),...reduced[1].map(v=>c(means[0],v))];
    close(Math.min(...omit),p.score.oneLess[0]);
    close(Math.max(...omit),p.score.oneLess[1]);
    close(c(...beamless),p.withoutGroup);
    close(c(...trim),p.score.trim);
    close(c(...means),p.score.mean);
    close(p.score.mean,ref.stripes.far.mean);
    close(p.blocks,ref.stripes.far.blocks);
  }
  for(const [name,item] of Object.entries(q.sets)){
    const a=q.records[name+'-1827'],b=q.records[name+'-3929'];
    const mean=key=>avg([...a.bands[key].y,...b.bands[key].y]);
    close(c(mean('white'),mean('blue')),item.pooled);
    close(Math.min(...a.score.oneLess,...b.score.oneLess),item.envelope[0]);
    close(Math.max(...a.score.oneLess,...b.score.oneLess),item.envelope[1]);
  }
  for(const seed of [1827,3929]){
    const f=state=>q.records['day-'+state+'-scope-off-'+seed].score;
    close(f('wall').mean-f('original').mean,.033,.0005);
  }
  const d=q.records['dawn-original-scope-on-3929'];
  close(d.score.blue.peakShare,.12673,.00001);
  close(d.score.trim,.12622,.00001);
  assert.deepEqual(d.bands.blue.peak.pixel,[5112,1889]);
  close(d.bands.blue.peak.natural,9.9393,.0001);
  const original=q.sets['dawn-original-scope-on'],wall=q.sets['dawn-wall-scope-on'];
  close(original.pooled,.10117,1.e-5);
  close(wall.pooled,.26999,1.e-5);
  assert(original.envelope[1]<wall.envelope[0]);
  assert(original.trimmedRange[1]<wall.trimmedRange[0]);
  for(const seed of [1827,3929]){
    const r=q.records['dawn-wall-scope-on-'+seed];
    assert(r.withoutGroup>r.score.mean);
    assert(avg(r.bands.blue.beam)>avg(r.bands.white.beam));
    const [on,off]=['on','off'].map(k=>q.records['night-wall-scope-'+k+'-'+seed]);
    close(on.withoutGroup,off.score.mean,.017);
    assert(on.score.oneLess[1]<off.score.oneLess[0]);
    for(const colour of ['white','blue']){
      const b=on.bands[colour],fraction=avg(b.beam)/avg(b.y);
      assert(colour==='white'?fraction>.19&&fraction<.21:fraction>.63&&fraction<.67);
      assert(off.bands[colour].beam.every(t=>t===0));
      close(avg(b.y)-avg(off.bands[colour].y),avg(b.beam),.003);
    }
  }
  close(q.sets['night-wall-scope-off'].pooled,.60817,.00001);
  close(q.sets['night-wall-scope-on'].pooled,.29116,.00001);
  close(q.sets['day-broad-scope-off'].pooled,.34233,.00001);
  close(q.sets['dawn-broad-scope-on'].pooled,.20135,.00001);
  for(const light of ['day','dawn'])for(const seed of [1827,3929]){
    const tag=kind=>[light,kind,'scope',light==='day'?'off':'on',seed].join('-');
    const a=tag('broad'),b=tag('original'),s=light==='day'?1:-1;
    for (const key of ['mean','trim'])
      assert(s*(q.records[b].score[key]-q.records[a].score[key])>0);
    for(const extract of [f=>f.stripes.far.blocks,f=>f.display.far.mean,f=>f.stripes.middle.mean])
      assert(s*(extract(archive[b])-extract(archive[a]))>0);
    assert(s*(avg(q.records[a].bands.blue.light)-avg(q.records[b].bands.blue.light))>0);
  }
});

test('The near night highlight is present without T1 and in the Natural group',()=>{
  const glint=require('./glint.cjs');
  const sum=a=>a.reduce((s,n)=>s+n);
  for(const name of ['open','wall']){
    const f=frames['night-'+name+'-inlet-on-1827'];
    const {blue,white}=f.nearColumns;
    for (const [k,p] of Object.entries({white,blue})){
      assert.equal(p.length,12);
      close(sum(p)/p.length,f.stripes.near[k].mean);
    }
    close(sum(blue.slice(-2))/sum(blue),.57631,5.e-6);
    assert(f.stripes.near.mean<f.stripes.middle.mean);
    for (const [i,k] of collars.entries())
      assert(f.bands.near.Natural[i]/f.stripes.near[k].mean>.999);
    const angles=glint(f.stripes.near,f.meta.solar).blue;
    assert(angles[0]>24 && angles.at(-1)<3.1);
  }
});

test('Fitted HG controls pair the original low banks with the broad phase only',()=>{
  const r=require('./angles/metrics.json');
  const index=vm.runInNewContext(fs.readFileSync(file('angles/readings.js'),'utf8')+'\nangular');
  assert.equal(digest('broad.py'),r.source);
  assert.equal(digest('angles.cjs'),r.calculator);
  const angle=require('./angles.cjs')(rays);
  close(r.geometry.angle,angle.angle);
  close(angle.angle,17.49564,.00001);
  for(const [key,h] of Object.entries(angle.hull)){
    const stored=r.geometry.hull[key];
    assert.equal(h.lower+h.higher+h.straddling,h.n);
    assert.equal(h.n,rays.mask.pixels);
    for (const k of ['higher','lower','straddling','higherOnAxis'])assert.equal(stored[k],h[k]);
    h.meanFactors.forEach((v,i)=>close(v,stored.meanFactors[i]));
  }
  assert.equal(angle.hull.dawn.lower,2220);
  assert.equal(angle.hull.dawn.higher,26);
  assert.equal(angle.hull.dawn.higherOnAxis,40);
  assert.equal(angle.hull.day.lower,2299);
  assert.equal(angle.hull.earlierBearing.lower,2299);
  for(const [name,n,k,g] of [['newAzimuth',155,1989,30.6161],['lowerKey',379,1704,39.7390]]){
    const h=angle.hull[name];
    assert.equal(h.higher,n);
    assert.equal(h.lower,k);
    assert.equal(h.lower+h.higher+h.straddling,2299);
    close(angle.probes['buoy3-white'][name].factors[1],g,.0001);
    close(r.geometry.probes['buoy3-white'][name].factors[1],g,.0001);
  }
  const far=angle.probes['buoy3-white'];
  assert(far.dawn.factors[0]<far.dawn.factors[1]);
  assert(far.day.factors[0]>far.day.factors[1]);
  assert.equal(digest('angles/readings.js'),r.index);
  const cases=require('./phase.cjs');
  set(Object.keys(r.frames),cases.map(k=>k.replace('-wind-','-broad-')));
  assert.equal(cases.length,6);
  assert.deepEqual(r.changed,['Skimming drift','Windward strand','Sounding strand']);
  for(const [id,q] of Object.entries(r.frames)){
    const ref=frames[q.pair];
    assert.equal(q.meta.variant,r.source);
    assert.equal(q.meta.state,'broad');
    assert.equal(q.meta.slot,'wind');
    assert.equal(ref.meta.variant,lock.t1);
    assert.equal(q.plateHash,digest('angles/'+id+'.webp'));
    for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                    'neighbours','device','version','objects'])assert.deepEqual(q.meta[k],ref.meta[k]);
    close(q.stripes.far.mean,index[id].far[0]);
    close(q.stripes.far.blocks,index[id].far[1]);
    close(q.display.far.mean,index[id].code);
    if(q.hull){
      close(q.hull.both,index[id].hull);
      close(q.rockEdge.weber,index[id].edge);
      const median=f=>1-2*f.hull.median/(f.areas.port.median+f.areas.starboard.median);
      assert(q.hull.mean>ref.hull.mean);
      assert(q.hull.both<ref.hull.both);
      assert(q.hull.port<ref.hull.port && q.hull.starboard<ref.hull.starboard);
      assert(median(q)<median(ref));
      close(q.hull.both,q.meta.mood==='day'?.757:.608,.0005);
    }
  }
});

test('Earlier wind trials remain paired with their own frozen controls',()=>{
  const root=file('trials');
  const section=vm.runInNewContext(fs.readFileSync(file('trials/readings.js'),'utf8')+'\nearlier');
  assert.equal(JSON.stringify(section),JSON.stringify(require('./proofs.cjs')()));
  for(const name of fs.readdirSync(root)){
    if(!/^[A-Z]$/.test(name))continue;
    const dir='trials/'+name+'/';
    const r=JSON.parse(fs.readFileSync(file(dir+'receipt.json'),'utf8'));
    assert.equal(r.attempt,name);
    const wall=r.component==='wall.py';
    assert.equal(r.variant,digest(dir+(r.component??'wind.py')));
    for(const [p,h] of Object.entries(r.source??{})) assert.equal(digest(dir+p),h);
    if(wall){
      const map=JSON.parse(fs.readFileSync(file(dir+'map.json'),'utf8'));
      const paths=JSON.parse(fs.readFileSync(file(dir+'rays.json'),'utf8'));
      assert.equal(map.source['wind.py'],digest('../wind.py'));
      assert.equal(map.source['wall.py'],r.variant);
      assert.equal(paths.integrals.wall.source,r.variant);
      assert.equal(Object.keys(r.frames).length,5);
    }
    for(const [id,q] of Object.entries(r.frames)){
      assert.equal(q.meta.variant,r.variant);
      assert.equal(q.plateHash,digest(dir+id+'.webp'));
      const m=frames[q.pairedWith].meta;
      assert.equal(m.variant,wall?digest('../wind.py'):lock.t1);
      for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                      'neighbours','device','version'])assert.deepEqual(q.meta[k],m[k]);
    }
  }
});

test('All displayed numbers and local prints belong to the same captures',async()=>{
  const deck=vm.runInNewContext(fs.readFileSync(file('readings.js'),'utf8')+'\nreadings');
  set(Object.keys(deck.index),names);
  let count=0;
  for(const [id,f] of Object.entries(frames)){
    const tile=deck.index[id];
    close(tile.far[0],f.stripes.far.mean);
    close(tile.far[1],f.stripes.far.blocks);
    for(const [i,band] of collars.entries()) close(tile.beamBands[i],f.stripes.far[band].beam);
    close(tile.code,f.display.far.mean);
    if(f.hull){
      close(tile.hull,f.hull.both);
      close(tile.edge,f.rockEdge.weber);
      close(tile.opening,f.areas.opening.mean);
      close(tile.shaft,f.areas.shaft.mean);
      close(tile.water,f.areas.waterHit.mean);
    }else{
      assert(f.rawHash);
      close(tile.raw,f.rawAgX.far.mean);
    }
    for(const [folder,hash] of [['',f.plateHash],['raw/',f.rawHash]]){
      if(!hash)continue;
      const name='plates/'+folder+id+'.webp';
      assert.equal(digest(name),hash);
      const info=await sharp(file(name)).metadata();
      assert.deepEqual([info.width,info.height],f.meta.size);
      count++;
    }
  }
  assert.equal(count,82);
});

test('Both handoffs identify the right evidence and keep the original bench intact',()=>{
  const bench=require('../report.json'),field=require('./report.json');
  set(Object.keys(bench),Object.keys(field));
  for(const record of [bench,field]){
    assert.equal(record.id,'air');
    assert.equal(record.status,'verified');
    assert.equal(record.ready,true);
    for (const k of ['title','control','field','held','result','limits','next'])
      assert(record[k].trim().length>0);
    assert(record.sources.length>=2);
    for(const entry of record.sources){
      assert(entry.title && entry.use);
      assert.equal(new URL(entry.url).protocol,'https:');
    }
    assert.equal(new Set(record.plates.map(q=>q.label)).size,record.plates.length);
    assert.equal(new Set(record.plates.map(q=>q.file)).size,record.plates.length);
  }
  const original=require('../measurements.json');
  set(bench.plates.map(p=>p.file),Object.keys(original).map(n=>'plates/'+n+'.webp'));
  for(const [k,q] of Object.entries(original))
    assert.equal(digest('../plates/'+k+'.webp'),q.plateHash);
  for(const p of field.plates){
    const name=path.basename(p.file,'.webp'),row=frames[name];
    assert.equal(p.file,'plates/'+name+'.webp');
    assert.equal(row.meta.crop,'inlet');
    assert.deepEqual(row.meta.size,[984,294]);
    assert.equal(digest(p.file),row.plateHash);
  }
  for(const mood of moods){
    const id=mood+'-original-inlet-'+(mood==='day'?'off':'on')+'-1827';
    const candidate=id.replace('-original-','-'+selected+'-');
    for(const name of [id,candidate,...(mood==='day'?[]:[candidate.replace('-on-','-off-')])])
      assert(field.plates.some(p=>p.file==='plates/'+name+'.webp'),name);
    if(mood!=='night')for(const name of [id,candidate])
      assert(field.result.includes(frames[name].hull.both.toFixed(3)),name);
    if(mood!=='day')assert(field.result.includes(switches[candidate].waterHit.signed.toFixed(4)));
  }
  assert(field.held.includes('hatch-3'));
  assert(field.limits.includes('model-5'));
  assert(bench.result.includes('hatch-3'));
});

test('The small daylight border uses the same D field as the wide channel',()=>{
  const deck=vm.runInNewContext(fs.readFileSync(file('shore/readings.js'),'utf8')+'\nshoreline');
  const spot=JSON.parse(fs.readFileSync(file('shore/'+deck.variant+'/metrics.json'),'utf8'));
  const q=spot.sets[1827],d=frames['day-wall-inlet-off-1827'];
  assert.equal(q.context.receipt,d.meta.receipt);
  assert.equal(q.D.meta.variant,d.meta.variant);
  assert.equal(q.D.meta.banks,d.meta.banks);
  assert.equal(q.D.meta.neighbours,d.meta.neighbours);
  assert(q.context.outer.medianAbsolute<1.e-6);
});
