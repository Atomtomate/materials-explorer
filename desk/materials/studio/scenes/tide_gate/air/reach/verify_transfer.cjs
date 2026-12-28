'use strict';
// node --test scenes/tide_gate/air/reach/verify_transfer.cjs
const assert=require('node:assert/strict');
const test=require('node:test');
const fs=require('node:fs');
const path=require('node:path');
const vm=require('node:vm');
const {createHash}=require('node:crypto');
const sharp=require('node:module').createRequire(require.resolve('../../../../composer/package.json'))('sharp');
const file=f=>path.join(__dirname,f);
const digest=f=>createHash('sha256').update(fs.readFileSync(file(f))).digest('hex');
const read=f=>JSON.parse(fs.readFileSync(file(f),'utf8'));
const close=(v,w,t=1e-6)=>assert(Math.abs(v-w)<t,v+' differs from '+w);
const sum=a=>a.reduce((s,n)=>s+n,0);
const {windows}=require('./transfer.cjs');

test('Frozen dawn and two unrendered directions share geometry and the same solar disc',()=>{
  const data=read('shore/sunbreak.json'),rays=read('rays.json');
  for(const [k,h] of Object.entries(data.inputs)){
    const module=['wall.py','wind.py','drift.py'].includes(k)?'../'+k:k;
    assert.equal(digest(module),h);
  }
  assert.deepEqual(data.helpers,rays.helpers);
  assert.deepEqual(data.camera,rays.camera);
  assert.deepEqual(data.device,rays.device);
  assert.deepEqual(data.patches.inner,windows().inner);
  assert.deepEqual(data.patches.outer,windows().outer);
  assert.equal(data.solarDiameter_deg,.65);
  assert.deepEqual(data.tests.map(t=>t.degrees),[[22.5,8.2],[21,8.2],[21,6.8]]);
  const locked=data.tests[0];
  assert.deepEqual(locked.chamber,rays.chamber);
  for(const key of data.probes){
    assert.deepEqual(locked.points[key],rays.solar[key].tests['22.5'].counts);
    for(const run of data.tests)assert.equal(sum(Object.values(run.points[key])),997);
  }
  for(const [name,q] of Object.entries(data.surveys)){
    const fine=name==='fine';
    assert.deepEqual([q.stride,q.steps,q.directions],fine?[2,96,23]:[4,48,13]);
    assert.deepEqual(q.records.map(t=>t.degrees),data.tests.map(t=>t.degrees));
    assert.equal(sum(Object.values(q.bodies)),100*72/q.stride**2);
    for(const record of q.records){
      assert.equal(sum(Object.values(record.hits)),q.directions*record.samples);
      assert.equal(record.unculledChecks,Math.ceil(q.directions*record.samples/229));
      for(const field of Object.values(record.fields)){
        for(const [region,item] of Object.entries(field)){
          const [l,t,r,b]=windows()[region];
          assert.equal(item.pixels,(r-l)*(b-t)/q.stride**2);
          assert(item.meanTau>0&&item.meanOpacity>0&&item.meanTau>=item.meanOpacity);
          close(item.clear+sum(Object.values(item.blockers)),1);
        }
      }
    }
    for(const label of ['D','F'])for(const region of ['inner','outer','tail','crest','foot']){
      const [a,b,c]=q.records.map(r=>r.fields[label][region]);
      close(a.meanTau,b.meanTau);
      close(a.meanTau,c.meanTau);
      close(a.meanOpacity,b.meanOpacity);
      close(a.meanOpacity,c.meanOpacity);
    }
  }
});

test('The angular warning comes from local obstructions as well as the separate HG calculation',()=>{
  const {tests,surveys}=read('shore/sunbreak.json');
  const fractions=(area,variant='F')=>surveys.fine.records.map(q=>q.fields[variant][area].clear);
  const percent=values=>values.map(q=>+(q*100).toFixed(2));
  assert.deepEqual(percent(fractions('inner')),[5.87,41.40,40.17]);
  assert.deepEqual(percent(fractions('outer')),[3.52,9.02,5.19]);
  assert.deepEqual(percent(fractions('outer','D')),[3.74,9.53,5.84]);
  assert.deepEqual(percent(fractions('tail')),[3.42,20.91,12.08]);
  assert.deepEqual(percent(fractions('foot')),[4.53,16.30,6.09]);
  const city=surveys.fine.records[0].fields.F.foot.blockers;
  const hills=Object.keys(city).filter(k=>k.startsWith('City ')).map(k=>city[k]);
  close(sum(hills),.939,.0005);
  for(const [area,limit] of Object.entries({inner:.0035,outer:.0011,tail:.0032,foot:.0046}))
    fractions(area).forEach((v,i)=>close(v,surveys.coarse.records[i].fields.F[area].clear,limit));
  assert.deepEqual(tests.map(t=>t.points.firstStrand.clear),[12,627,890]);
  assert.deepEqual(tests.map(t=>t.points.stripeInner.clear),[449,997,997]);
  assert.deepEqual(tests.map(t=>t.points.water.clear||0),[0,997,997]);
  assert.deepEqual(tests.map(t=>[t.chamber.blockers.clear,t.chamber.open]),[[31,31],[14,24],[36,36]]);
});

test('F keeps the blue shaft and amber signal with a small right flank and peak cost',()=>{
  const {dawn,night}=read('transfer/metrics.json').pairs;
  for(const p of [dawn,night]){
    const d=p.D,f=p.F;
    for(const k of ['near','middle','far'])close(d.lamps[k].buoys,f.lamps[k].buoys,1.e-5);
    close(f.areas.shaft.Beam.mean,d.areas.shaft.Beam.mean);
    close(f.areas.shaft.mean,d.areas.shaft.mean);
    close(f.hull.both,d.hull.both);
    close(f.rock.weber,d.rock.weber,1.e-5);
    close(f.areas.waterHit.Beam.mean,d.areas.waterHit.Beam.mean,2.e-5);
    close(f.coreWater.beam,d.coreWater.beam,2.e-5);
    assert(f.outer.peak<d.outer.peak);
    assert(f.outer.lower>d.outer.lower);
    assert(f.areas.foot.mean>d.areas.foot.mean);
    assert(f.areas.nearRightHigh.mean>d.areas.nearRightHigh.mean);
    assert(f.areas.nearRightLow.mean<d.areas.nearRightLow.mean);
  }
  const delta=(key,side='right')=>night.F.lamps.near[side][key]-night.D.lamps.near[side][key];
  close(delta('stops'),-.052,.0005);
  close(delta('medianStops'),-.203,.0005);
  close(delta('stops','left'),0,.0001);
  const high=k=>Math.log2(k.areas.nearCore.mean/k.areas.nearRightHigh.mean);
  close(high(night.F)-high(night.D),-.148,.0005);
  close(dawn.F.lamps.near.right.stops-dawn.D.lamps.near.right.stops,-.006,.0005);
});

test('Night and dawn reuse the original D inlets with identical neighbours and unmodified daytime F',async()=>{
  const {inputs,boxes,pairs}=read('transfer/metrics.json');
  const deck=vm.runInNewContext(fs.readFileSync(file('transfer/readings.js'),'utf8')+'\ntransfer');
  const archive=require('./metrics.json').frames;
  const day=read('shore/F/metrics.json').sets[1827];
  assert.deepEqual(boxes,windows());
  assert.equal(JSON.stringify(deck.boxes),JSON.stringify(boxes));
  assert.equal(Object.keys(deck.index).length,4);
  for(const [k,h] of Object.entries(inputs))assert.equal(digest(k),h);
  assert.deepEqual(boxes.nearCore,[1396,473,1420,504]);
  assert.deepEqual(boxes.middleCore,[1316,459,1326,473]);
  assert.deepEqual(boxes.farCore,[1272,455,1279,463]);
  assert.deepEqual(boxes.nearRightHigh,[1436,473,1450,488]);
  for(const light of ['night','dawn']){
    const pair=pairs[light],ref=archive[pair.D.id];
    assert.equal(pair.D.meta.receipt,ref.meta.receipt);
    assert.equal(pair.D.hash,ref.plateHash);
    assert.equal(pair.open,archive[light+'-open-inlet-on-1827'].meta.receipt);
    close(pair.D.areas.shaft.Beam.mean,ref.circuit.shaft.Beam);
    close(pair.D.hull.both,ref.hull.both);
    for(const variant of ['D','F']){
      const q=pair[variant],m=q.meta;
      assert.equal(m.banks,day[variant].meta.banks);
      assert.equal(m.variant,day[variant].meta.variant);
      assert.equal(m.state,variant==='D'?'wall':'drift');
      assert.deepEqual(m.solar,light==='night'?[119,29]:[22.5,8.2]);
      assert.equal(m.mood,light);
      assert(Object.keys(m.lights).length===8&&Object.values(m.lights).every(Boolean));
      assert(m.relativeResidual<1e-5);
      assert.equal(m.airObjects,11);
      for(const k of ['mood','seed','samples','rect','ev','volumeBounces','lights',
                      'neighbours','device','version','gate','indirectClamp','beamState',
                      'solar','sunAngle','energy','objects','airObjects'])
        assert.deepEqual(m[k],ref.meta[k],k);
      const tile=deck.index[q.id];
      assert.equal(tile.file,q.file);
      assert.equal(digest(q.file),q.hash);
      const {width,height}=await sharp(file(q.file)).metadata();
      assert.deepEqual([width,height],[984,294]);
      assert.equal(JSON.stringify(tile.rect),JSON.stringify(m.rect));
      close(tile.beam,q.areas.shaft.Beam.mean);
      close(tile.lamp,q.areas.nearCore.Buoys.mean);
      close(tile.flank,q.lamps.near.right.stops);
      close(tile.cliff,q.areas.outer.mean);
      for(const marker of ['near','middle','far']){
        const c=q.areas[marker+'Core'],lamp=q.lamps[marker];
        close(lamp.buoys,c.Buoys.mean);
        close(lamp.total,c.mean);
        close(lamp.display,c.display.mean);
        for(const [side,label] of [['left','Left'],['right','Right']]){
          const flank=q.areas[marker+label];
          close(lamp[side].stops,Math.log2(c.mean/flank.mean));
          close(lamp[side].medianStops,Math.log2(c.median/flank.median));
          close(lamp[side].codeContrast,(c.display.mean-flank.display.mean)/(c.display.mean+flank.display.mean));
        }
      }
    }
    for(const [key,[l,t,r,b]] of Object.entries(boxes)){
      const d=pair.D.areas[key],f=pair.F.areas[key],delta=pair.delta[key];
      assert.equal(delta.n,(r-l)*(b-t));
      close(f.mean-d.mean,delta.signed);
      close(f.Beam.mean-d.Beam.mean,delta.beam);
      assert(delta.absolute+1e-8>=Math.abs(delta.signed));
      assert(delta.beamAbsolute+1e-8>=Math.abs(delta.beam));
    }
  }
});
