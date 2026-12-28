'use strict';
// node scenes/tide_gate/signal/lantern/verify.cjs [--work scratch]
const assert=require('node:assert/strict');
const {join,resolve}=require('node:path');
const {digest,json,mean,luma}=require('../globe/frames.cjs');
const {pixels}=require('../edge/measure.cjs');
const {decode,printStats,printChange}=require('./meters.cjs');
const {assess}=require('./measure.cjs');
const forecast=require('./cone.cjs').study();
const work=process.argv[2]==='--work';
const root=work?resolve(process.argv[3]||'D:/Constellate-render-cache/TideGate/signal/lantern-9'):__dirname;
const r=json(join(root,'readings.json'));
const a=json(join(root,'audit.json')),grid=decode(a.sites);
const {frames,marks}=r;
function close(x,y,tol=1e-6) {
  assert(Number.isFinite(x)&&Number.isFinite(y)&&Math.abs(x-y)<=tol,JSON.stringify({x,y,tol}));
}
const sameRGB=(a,b,tol)=>a.forEach((v,i)=>close(v,b[i],tol));
const hash=(p,h)=>assert.equal(digest(join(__dirname,p)),h,p);
const channels=[0,1,2];
const integral=(budget,keep)=>channels.map(c=>Object.entries(budget.faces)
    .reduce((acc,[name,f])=>acc+(keep(name)?Math.PI*1e-6*f.areaMm2*f.radiance*f.rgb[c]:0),0));

function assembly() {
  assert.equal(digest(join(root,'audit.json')),r.audit);
  assert.deepEqual(a.model,require('../edge/lock.json'));
  for(const [path,h] of Object.entries(a.worker)) hash('../'+path,h);
  assert.deepEqual(a.worker,r.worker);
  assert.deepEqual(a.device,r.held.device);
  assert.equal(r.held.samples,40);
  assert.equal(r.held.objects,287);
  assert.equal(r.held.faces,1050277);
  assert.equal(r.held.exposure,0);
  assert.equal(r.faces,r.held.faces+96);
  assert.equal(a.bevel,r.bevel);
  const bevel={base:[.42,.84,1],pale:[.95,.988,1],cobalt:[.001,.014,.21]}[a.bevel];
  sameRGB(a.shape.passive.Girdle[0],bevel);
  const old=a.ref.hardware,next=a.shape.hardware;
  assert.deepEqual(old.contacts,next.contacts);
  assert.equal(next.vertices-old.vertices,48);
  assert.equal(next.triangles-old.triangles,96);
  close(next.volumeCm3,old.volumeCm3,.0001);
  close(next.maximumVertexMm,149.01343,.0001);
  for(const [name,v] of Object.entries(a.shape.passive))
    assert.deepEqual(v,a.ref.passive[name.split(' ')[0]]);
  assert.equal(a.guards.length,9);
  for(const test of a.guards) {
    const active=test.switch&&test.mood!=='day'&&test.state==='field';
    assert.equal(active,test.active);
    assert.equal(test.gains.length,13);
    if(active) {
      assert(test.gains.every(q=>q>0));
      assert.deepEqual(test.output,a.energy[test.pattern].total);
    } else {
      assert(test.gains.every(q=>q===0));
      assert(test.output.every(q=>q===0));
    }
  }
  assert.equal(a.sites.count.stone,2068);
  assert.equal(a.sites.count.Girdle,296);
  const facets=['Pin','Skirt','Ray','Spine','Ice','Deep','Frost','Girdle','Heart'];
  assert.deepEqual(facets.flatMap(k=>grid.masks[k].map(([x,y])=>1024*y+x)).sort((x,y)=>x-y),grid.edge.stone);
  const sites=require('../globe/sites.json').targets;
  for(const k of ['near','far']) assert.deepEqual(grid.twice[k],sites[k].pixels);
  assert.equal(grid.native.near.length,32);
  assert.equal(grid.native.far.length,38);
  assert.equal(grid.twice.near.length,153);
  assert.equal(grid.twice.far.length,150);
  for(const list of [grid.masks.gap,grid.masks.wall,grid.masks.ivory]) {
    const covered=new Set(grid.edge.stone);
    assert(list.every(([i,j])=>!covered.has(i+1024*j)));
  }
  close(a.sites.tip[0],forecast.wall[0],.02);
  close(a.sites.tip[1],forecast.wall[1],.02);
  sameRGB(a.sites.bare,forecast.bare,.001);
  assert.deepEqual(r.ideal,forecast);
  assert.deepEqual(grid.centre,[229,186]);
}

function output() {
  const ref=a.ref.budget;
  const front=integral(ref,k=>k!=='Table');
  const same=(x,y)=>x.forEach((n,i)=>close(n/y[i],1,2e-6));
  const pin=a.energy.pin;
  for(const [pattern,b] of Object.entries(a.energy)) {
    assert.equal(ref.table,b.table);
    assert.deepEqual(ref.faces.Table,b.faces.Table);
    same(integral(b,k=>k!=='Table'),front);
    same(integral(b,()=>true),ref.total);
    same(integral(b,()=>true),b.total);
    assert.equal(Object.keys(b.faces).length,13);
    for(const [key,f] of Object.entries(b.faces)) {
      same(integral(b,k=>k===key),f.outward);
      close(f.areaMm2,pin.faces[key].areaMm2);
      if(pattern==='plain') {
        const old=ref.faces[key.split(' ')[0]];
        assert.deepEqual(f.rgb,old.rgb);
        assert.equal(f.radiance,old.radiance);
      }
    }
  }
  const cap=key=>key.endsWith(' Pin')||key.endsWith(' Skirt');
  same(integral(pin,cap),integral(a.energy.soft,cap));
  const soft=a.energy.soft.faces;
  for(const [k,f] of Object.entries(pin.faces)) {
    if(!cap(k)) same(f.outward,soft[k].outward);
    else sameRGB(soft[k].rgb,soft['Deep Pin'].rgb);
  }
  const expected={Pin:[15,18,24],Skirt:[.42,4,8.75],Ray:[.04,8,15],Spine:[.20,6.9,11.5]};
  for(const [region,wanted] of Object.entries(expected)) {
    const faces=Object.entries(pin.faces).filter(([k])=>k.endsWith(' '+region)).map(q=>q[1]);
    const area=faces.reduce((s,f)=>s+f.areaMm2,0);
    close(area,a.settings.pin.accentAreaMm2[region],.002);
    if(region==='Pin') close(area,forecast.small.area,.002);
    if(region==='Skirt') close(area,forecast.broad.area-forecast.small.area,.002);
    for(const f of faces) sameRGB(f.rgb.map(n=>n*f.radiance),wanted,2e-6);
  }
  for(const [k,f] of Object.entries(pin.faces)) if(k!=='Table'&&!k.includes(' ')) {
    const base=a.energy.plain.faces[k];
    same(f.outward,base.outward.map((n,i)=>n*a.settings.pin.frontScaleRGB[i]));
  }
}

function scans() {
  assert.deepEqual(assess(r),r.pairs);
  if(r.direct) {
    assert.deepEqual(r.direct.device,a.device);
    assert.equal(r.direct.audit,r.audit);
    for (const [k,v] of Object.entries(r.direct.worker)) hash('../'+k,v);
    const alt=r.direct.alternative;
    assert.equal(alt.guards.length,3);
    for (const q of alt.guards) assert(q.gains.length===13&&q.gains.every(x=>x===0));
    const moved=alt.energy;
    const pin=a.energy.pin;
    assert.deepEqual(moved.faces.Table,pin.faces.Table);
    assert.deepEqual(moved.table,pin.table);
    for(const [k,q] of Object.entries(pin.faces)) {
      if(k==='Ice') continue;
      const ratio=['Skirt','Ray','Spine','Frost'].includes(k.split(' ').at(-1)) ? .5 : 1;
      const v=moved.faces[k];
      close(v.areaMm2,q.areaMm2);
      sameRGB(v.outward,q.outward.map(x=>ratio*x),1e-8);
    }
    sameRGB(moved.total,pin.total,1e-7);
    for (const name of ['plain','soft','pin','facets']) for(const k of ['near','far']) {
      const {passes,target}=r.direct.patterns[name][k];
      assert.deepEqual(target,[k==='near'?-.174:-.224,.121,0]);
      assert(Math.abs(passes[40].total.direct-passes[80].total.direct)<2e-6);
      for (const n of [40,80]) {
        const q=passes[n],total=Object.values(q.byMaterial).reduce((s,p)=>s+(p.direct||0),0);
        close(q.total.direct,total);
        close(q.front+q.rear,total);
        assert(q.front>0&&q.rear>0);
        close(q.rear,r.direct.patterns.plain[k].passes[n].rear);
        assert(q.accents>=0&&q.accents<=q.front+1e-8);
        close(q.accents,q.byMaterial['Frost Spine'].direct,1e-10);
        for(const [label,z] of Object.entries(q.byMaterial)) if(/ (Pin|Skirt|Ray)$/.test(label)) {
          assert(!z.direct);
          close(z.unblocked,z['Wind rose'],1e-10);
        }
      }
    }
  }
  for(const [key,ref] of Object.entries(r.originals)) {
    assert.equal(ref.seed,1827);
    assert.equal(ref.samples,40);
    assert.equal(ref.Star.n,6948);
    assert.equal(ref.Pilot.n,1664);
    assert.equal(ref.fit.signal,'kite');
    assert.equal(ref.fit.glass,'octant');
    assert.equal(ref.sourceCount,key==='model-9'?70:76);
    assert.deepEqual(ref.Star.at,[240,176]);
  }
  close(r.originals['model-10'].Star.peak,3.1269153);
  close(r.originals['model-10'].Pilot.peak,11.7513229);
  for(const [type,collection] of Object.entries({native:frames,twice:marks})) {
    for(const [tag,f] of Object.entries(collection)) {
      const expected=r.moods[f.mood];
      assert.equal(f.model,expected.receipt);
      const lights={...expected.lights};
      if(tag.includes('-off-')) lights.Star=false;
      assert.deepEqual(f.lights,lights);
      assert.equal(f.seed,tag.endsWith('2')?7643:1827);
      assert.equal(f.zero.includes('Star'),!f.lights.Star);
      if(f.mood==='day') assert.deepEqual(f.zero,r.held.lightgroups.slice(1));
      assert(f.scaledResidual<.00001);
      if(!tag.endsWith('-kite')) {
        const k=f.treatment.pattern;
        if(k==='facets') {
          assert(lights.Star);
          hash('trial.py',f.trial);
          assert.equal(f.treatment.fractionToIce,.5);
          assert.deepEqual(f.output,r.direct.alternative.energy.total);
        } else if(lights.Star) {
          assert.deepEqual(f.output,a.energy[k].total);
          assert.deepEqual(f.treatment,a.settings[k]);
        } else assert.deepEqual(f.output,[0,0,0]);
      }
      for(const [k,ids] of Object.entries(grid[type])) {
        const {star,combined}=f.samples[k];
        assert.equal(star.length,ids.length);
        assert.equal(combined.length,ids.length);
        close(mean(star),f.groups.Star[k][2]);
        close(mean(combined),f.groups.Combined[k][2]);
        if(lights.Star) assert(mean(star)>0);
        else assert(star.every(v=>v===0));
        for(const c of channels)
          close(f.groups.Combined[k][c],r.held.lightgroups.reduce((s,g)=>s+f.groups[g][k][c],0),.00001);
      }
      if(type==='twice') continue;
      const raw=f.raw;
      assert.equal(raw.scope.n,6948);
      assert.equal(raw.spot.cells.length,9);
      assert.equal(raw.throughTip.length,89);
      close(raw.throughTip[44],raw.spot.cells[4]);
      close(raw.spot.heart,mean(raw.spot.cells));
      close(raw.spot.split,raw.spot.heart-raw.spot.shoulder);
      assert(raw.scope.peak>=raw.scope.p999&&raw.scope.p999>=raw.scope.p99);
      assert.equal(raw.scope.peak>0,lights.Star);
      if(lights.Star) {
        close(raw.scope.half.level,.5*raw.scope.peak);
        assert(raw.scope.half.pixels>0);
      } else assert.equal(raw.scope.half,null);
      assert.equal(f.print.scaleEdges,grid.edges.length);
      for (const q of [raw,f.print]) {
        const {short,long,all,byDirection}=q.ribs;
        assert.deepEqual([short.n,long.n,all.n],[10,33,43]);
        const compass=['N','E','S','W'].map(d=>byDirection[d]);
        assert.deepEqual(compass.map(z=>z.n),[18,16,6,3]);
        for(const z of [short,long,all,...compass]) {
          close(z.crest-z.flanks,z.step);
          assert(z.aboveBoth>=0&&z.aboveBoth<=z.n);
        }
        close(short.crest,q.parts.Ray.mean);
        close(long.crest,q.parts.Spine.mean);
        close(all.step*all.n,short.step*short.n+long.step*long.n);
        close(all.step*all.n,compass.reduce((s,z)=>s+z.n*z.step,0));
        assert.equal(all.aboveBoth,compass.reduce((s,z)=>s+z.aboveBoth,0));
      }
      for(const [scale,v] of Object.entries(f.print.sizes)) {
        close(luma(v.centre),v.centreY);
        assert.equal(v.phase.length,(1024/scale)**2);
        close(v.phase[0].coreY,v.centreY);
        assert(v.coreWhite<=v.corePale&&v.corePale<=v.coreN);
        assert.equal(v.edge.n,{1024:490,512:236,256:104}[scale]);
      }
    }
  }
}

async function archive() {
  assert(r.direct);
  const edge=require('../edge/readings.json');
  const size=require('../size/readings.json');
  for(const k of ['near','far']) assert.deepEqual(grid.native[k],size.kite.view.marks[k].ids);
  for(const k of ['day-kite','dawn-kite','night-kite','day-pin','dawn-pin','night-pin',
                    'night-plain','night-soft','night-off-pin','night-pin2','night-plain2',
                    'dawn-soft','night-soft2']) assert(frames[k],k);
  for(const k of ['night-pin','night-plain','night-off-pin','night-pin2','night-plain2','night-off-pin2',
                  'night-soft','night-soft2'])
    assert(marks[k],k);
  assert.equal(Object.keys(r.plates).length,Object.keys(frames).length);
  const pictures={};
  for(const [name,frame] of Object.entries(frames)) {
    if(name.endsWith('-kite')) {
      const match=edge.frames[frame.tag];
      assert.equal(match.receipt,frame.receipt);
      assert.deepEqual(frame.groups,match.groups);
    }
    const p='plates/'+name+'.webp';
    hash(p,r.plates[p]);
    const img=await pixels(join(root,p));
    pictures[name]=img;
    assert.equal(img.length,192*162*3);
    assert.deepEqual(printStats(grid,img),frame.print);
  }
  assert(frames['night-facets']);
  assert(Object.keys(r.changes).length>=14);
  for(const {a,b,print} of Object.values(r.changes))
    assert.deepEqual(printChange(grid,pictures[a],pictures[b]),print);
  await require('./sheet.cjs').verify();
  for(const [path,h] of Object.entries(json(join(root,'manifest.json')))) hash(path,h);
}
async function run() {
  assembly();
  output();
  scans();
  if(!work) await archive();
  console.log('Verified centre geometry, area-weighted RGB and',Object.keys(frames).length,
              'native windows plus',Object.keys(marks).length,'marks windows.');
}
run().catch(e=>{console.error(e);process.exitCode=1;});
