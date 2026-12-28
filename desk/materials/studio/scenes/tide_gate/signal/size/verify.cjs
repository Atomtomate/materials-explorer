'use strict';
// node scenes/tide_gate/signal/size/verify.cjs [--work scratch-root]
const {join,resolve}=require('node:path');
const assert=require('node:assert/strict');
const {digest,json,sharp,mean,quantile,diff}=require('../globe/frames.cjs');
const work=process.argv[2]==='--work';
const root=work?resolve(process.argv[3]||'D:/Constellate-render-cache/TideGate/signal/globe-4'):__dirname;
const r=json(join(root,'readings.json'));
const {audit,held,prism,kite,frames,pairs}=r;
const lock=require('./lock.json');
const check=(x,y,tol=1e-6)=>assert(Math.abs(x-y)<tol,[x,y,tol].join(' / '));
function hash(p,want) {assert.equal(digest(join(__dirname,p)),want,p);}
function workers(group) {
  for(const [name,want] of Object.entries(group)) {
    const path={'kite.py':'../kite.py','trace.py':'../globe/trace.py'}[name]||name;
    hash(path,want);
  }
}
function geometry() {
  hash('lock.json','49f815209cbaa100baa95fdc8b7aa929f745f9051099511ffe7bbdfb4293d744');
  hash('lock.json',audit.revision);
  hash('../prism.py',lock['scenes/tide_gate/signal/prism.py']);
  hash('../module.py',lock['scenes/tide_gate/signal/module.py']);
  workers(audit.worker);
  assert.deepEqual(prism.view.marks,kite.view.marks);
  assert.equal(kite.view.marks.near.twicePixels,153);
  assert.equal(kite.view.marks.far.twicePixels,150);
  const targets=require('../globe/sites.json').targets;
  for (const k of ['near','far']) {
    // Reproduce Python's repr of the ordered integer pairs in the first fitting.
    const form='['+targets[k].pixels.map(q=>'['+q.join(', ')+']').join(', ')+']';
    const stamp=require('node:crypto').createHash('sha256').update(form).digest('hex');
    assert.equal(stamp,kite.view.marks[k].twiceStamp);
  }
  for(const site of Object.values(kite.view.marks)) assert(site.ids.length>31);
  const sweep=audit.sweep.horizontal;
  assert.equal(Object.keys(sweep).length,66);
  assert(sweep[200].near2.stone>0);
  function first(group,part) {
    return Number(Object.keys(sweep).find(w=>sweep[w][group][part]>0));
  }
  assert.equal(first('near2','ties'),162);
  assert.equal(first('near2','stone'),180);
  assert.equal(first('near','stone'),195);
  assert.equal(first('witness','stone'),151);
  assert.equal(sweep[174].near2.stone+sweep[174].near2.ties,0);
  assert.equal(audit.sweep.proportional174.hoop.stone,8);
  assert.equal(audit.sweep.proportional174.witness.stone,18);
  assert.equal(r.hidden.witness.stone,0);
  assert.equal(r.hidden.witness.ties,4);
  assert.equal(r.hidden.rim.stone,1);
  for(const name of ['rim','witness']) assert.deepEqual(sweep[kite.report.horizontalMm][name],r.hidden[name]);
  for(const name of ['near','far','near2','far2']) {
    const z=sweep[kite.report.horizontalMm][name];
    assert.equal(z.stone+z.ties,0);
  }
  assert(kite.view.stone>prism.view.stone);
  assert(kite.view.fractionOpen>.65);
  assert(kite.hardware.maximumVertexMm<150);
  for(const [k,v] of Object.entries(prism.hardware.contacts)) {
    const after=kite.hardware.contacts[k];
    assert.equal(after.poleAnchors,v.poleAnchors);
    if(k==='Signal · Tensioners') assert(after.intersections.every(x=>x>0));
    else assert.equal(v.coords,after.coords);
  }
  for(const z of [prism,kite]) {
    const mid=z.view.slide.find(x=>x.eyeUOffsetMm===0);
    for (const pos of z.view.slide) for (const [k,m] of Object.entries(z.view.marks))
      assert.equal(pos.hits[k]['Signal · Witness'],m.twicePixels);
    for(const [k,m] of Object.entries(z.view.marks))
      assert.equal(mid.hits[k]['Signal · Witness'],m.twicePixels);
    const count=Object.values(z.view.counts).reduce((a,b)=>a+b);
    check(z.view.counts.backWall/count,z.view.fractionOpen);
    assert.equal(z.view.counts['Signal · Wind rose'],z.view.stone);
  }
}
function budget() {
  const x=prism.budget,y=kite.budget;
  assert.equal(x.table,y.table);
  assert.deepEqual(x.faces.Table,y.faces.Table);
  assert.equal(y.faces.Table.radiance,10);
  check(y.faces.Table.areaMm2,14388.898,.01);
  assert.equal(Object.keys(x.faces).length,6);
  for(const name in x.faces) {
    const a=x.faces[name],b=y.faces[name];
    assert.deepEqual(a.rgb,b.rgb);
    check(b.radiance/a.radiance,a.areaMm2/b.areaMm2);
    for(let i=0;i<3;i++) {
      check(b.outward[i],Math.PI*1e-6*b.areaMm2*b.radiance*b.rgb[i],1e-10);
      check(b.outward[i]/a.outward[i],1);
    }
  }
  for(let i=0;i<3;i++) check(y.total[i]/x.total[i],1);
  for(let i=0;i<3;i++) {
    const areaSum=Object.entries(x.faces).reduce((a,[name,t])=>
        a+y.faces[name].areaMm2*t.radiance*t.rgb[i],0);
    check(r.unscaled.outward[i],Math.PI*1e-6*areaSum,1e-9);
    check(r.unscaled.ratio[i],r.unscaled.outward[i]/x.total[i],1e-9);
    assert(r.unscaled.ratio[i]>1);
  }
  assert.deepEqual(r.direct,require('./direct.cjs').targets());
  const balanced=audit.balanced;
  assert.equal(balanced.table,x.table);
  check(balanced.faces.Table.radiance,8.75);
  check(balanced.faces['Table west'].radiance,11.25);
  check(balanced.faces.Table.areaMm2,balanced.faces['Table west'].areaMm2,.001);
  for(let i=0;i<3;i++) check(balanced.total[i]/x.total[i],1);
  assert.equal(audit.controls.length,11);
  assert(audit.controls.some(x=>x.mood==='day'&&x.switch));
  for(const c of audit.controls) {
    assert.equal(c.active,c.switch&&c.state==='field'&&c.mood!=='day');
    assert.deepEqual(c.total,c.active?(c.bias?balanced.total:y.total):[0,0,0]);
  }
}
function shots() {
  assert.deepEqual(held.sensor.parent,[1024,576]);
  assert.deepEqual(held.sensor.box,[84,44,288,288]);
  assert.equal(held.name,'model-4');
  assert.equal(held.revision,audit.revision);
  assert.equal(held.fit.glass,'rim55');
  assert.equal(held.fit.signal,'prism');
  assert.equal(held.objects,249);
  assert.equal(held.faces,796120);
  assert.equal(held.samples,36);
  assert.equal(held.exposure,0);
  assert.deepEqual(held.device,audit.device);
  for(const [tag,f] of Object.entries(frames)) {
    workers(f.worker);
    const [mood,cut,mode,i]=tag.split('-');
    assert.equal(f.seed,i==='1'?1827:7643);
    assert.deepEqual(f.box,held.sensor.box);
    assert.equal(f.mode.Star,mode==='on');
    if(mood==='day') {
      assert(!Object.values(f.mode).some(Boolean));
      assert.equal(Object.keys(f.dayGroups).length,8);
      assert(Object.values(f.dayGroups).every(x=>x===0));
    } else {
      for(const circuit of held.lightgroups.slice(2)) assert(f.mode[circuit]);
    }
    const expected=cut==='balance'&&mode==='on'?audit.balanced:(cut==='kite'?kite.budget:prism.budget);
    for(const [k,v] of Object.entries(expected.faces))
      check(f.gain['Signal · '+k],mode==='on'?v.radiance:0);
    if(mode!=='on') {
      assert.equal(f.peakStar,0);
      assert(!Object.values(f.gain).some(x=>x!==0));
    }
    assert.equal(f.print.sectors.length,8);
    const {ice,deep,split,scale}=f.print.surfaces;
    check(ice.medianY-deep.medianY,split);
    assert(ice.n>100&&deep.n>100);
    assert(scale.pixels>1000&&scale.edges>100);
    assert(scale.span>0&&scale.meanEdge>0&&scale.medianEdge>=0);
    for(const [key,site] of Object.entries(f.samples)) {
      for(const field of ['combined','star']) {
        assert.equal(site[field].length,key==='outside'?r.exterior.length:prism.view.marks[key].ids.length);
        check(mean(site[field]),f.meters[key][field][2],1e-10);
      }
    }
    assert(f.print.sectors.every(x=>x.n>0));
    assert(f.print.added.n>=kite.view.stone-prism.view.stone);
  }
  for(const [tag,p] of Object.entries(pairs)) {
    const a=frames[tag],b=frames[a.physicalOff];
    assert.equal(a.seed,b.seed);
    assert.equal(b.peakStar,0);
    for(const k of ['near','far','outside']) {
      const expected=a.meters[k].combined[2]-b.meters[k].combined[2];
      check(p[k].delta[2],expected);
      check(p[k].star[2],a.meters[k].star[2]);
      const d=diff(a.samples[k].combined,b.samples[k].combined);
      assert.equal(p[k].positive,d.filter(x=>x>0).length);
      check(p[k].p10,quantile(d,.1));
      check(p[k].p90,quantile(d,.9));
    }
    assert(p.near.delta[2]>p.far.delta[2]&&p.far.delta[2]>.05);
    assert(Math.abs(p.outside.delta[2])<.0001);
  }
}
function routes() {
  const z=json(join(root,work?'geometry/routes.json':'routes.json'));
  hash('routes.py',z.worker);
  assert.deepEqual(z.device,audit.device);
  assert.equal(z.revision,audit.revision);
  const keys=['near','far'];
  for(const key of keys) {
    const m=z.installed.marks[key],site=kite.view.marks[key];
    assert.equal(m.twiceStamp,site.twiceStamp);
    assert.equal(m.native,site.ids.length);
    assert.equal(m.twice,site.twicePixels);
    for(const i of [0,1]) check(m.centre[i]/2,site.centre[i],.001);
  }
  for(const angle of [0,6]) {
    const items=z.admission[angle];
    assert.deepEqual(items.map(v=>v.bundle),[144,288]);
    for(const shot of items) {
      const {fractionTop,fractionBase,alignedTop,alignedBase,forwardPerHit}=shot.response.design;
      assert.equal(fractionTop,1);
      assert.equal(alignedBase,0);
      assert(forwardPerHit>.90&&forwardPerHit<.93);
      assert(!shot.wall.bare);
      if(angle===0) assert.equal(fractionBase,0);
      else assert(fractionBase>.45&&fractionBase<.98&&alignedTop>.75);
    }
  }
  for(const cut of ['prism','kite']) {
    const {centre,quadrature}=z[cut];
    assert.equal(centre.counts.absent['City • Headlands'],85);
    assert(!centre.counts.present['City • Headlands']);
    assert.equal(centre.counts.exitFace.Table,85);
    assert.deepEqual(Object.keys(quadrature),['16','40','80']);
    const {circle}=require('../globe/frames.cjs');
    assert.deepEqual(centre.paths.map(p=>p.xy),circle(457.55/2,375.86/2,5.25));
    for(const [field,counts] of Object.entries(centre.counts)) {
      const expected={};
      for(const row of centre.paths) expected[row[field]]=(expected[row[field]]||0)+1;
      assert.deepEqual(expected,counts);
    }
    for(const [n,targets] of Object.entries(quadrature)) {
      for(const k of keys) {
        const {byMaterial,total,rear,shift,adjusted}=targets[k];
        const east=byMaterial['Table east'],west=byMaterial['Table west'];
        for(const [tag,v] of Object.entries(total)) {
          check(v,Object.values(byMaterial).reduce((a,b)=>a+(b[tag]||0),0),1e-10);
        }
        check(total.unblocked,Object.entries(total).reduce((a,[tag,v])=>a+(tag==='unblocked'?0:v),0));
        check(rear,west.direct+east.direct);
        check(shift,.125*(west.direct-east.direct));
        check(total.direct+shift,adjusted);
        assert(total.unblocked>=total.direct-1e-7);
        if(n==='80') {
          check(east.unblocked,r.direct[k].east.blue,2e-5);
          check(west.unblocked,r.direct[k].west.blue,2e-5);
          check(total.direct,quadrature['40'][k].total.direct,5e-4);
        }
      }
    }
  }
  if(!work) {
    const fixture=json(join(root,'installed.json'));
    assert.equal(fixture.frames.night.receipt,z.installed.receipt);
    assert.deepEqual(fixture.sockets.checks,z.installed.sockets);
  }
}
function harbour() {
  const follow=json(join(root,'harbour.json')),installed=json(join(root,'installed.json'));
  for(const name of ['model-7c','model-8']) {
    for(const mood of ['day','dawn','night']) {
      const row=follow.frames[name][mood],test=installed.frames[mood];
      if(name==='model-7c') assert.equal(test.receipt,row.receipt);
      assert.equal(row.local['signal/kite.py'],test.source.kite);
      assert.equal(Object.keys(row.files).length,11);
      assert.deepEqual(row.device,held.device);
      assert.equal(row.seed,1827);
      assert.equal(row.sites.core.print.n,85);
      assert.equal(row.sites.gaps.print.n,follow.mask.gaps.length);
      for(const site of ['near','far']) {
        assert.deepEqual(follow.mask[site],kite.view.marks[site].ids);
        const {groups}=row.sites[site];
        assert.deepEqual(Object.keys(groups),['Combined',...held.lightgroups]);
        if(name==='model-7c') check(groups.Star[2],test.blue[site],1e-10);
        if(mood==='day') for(const lamp of held.lightgroups.slice(1)) assert.deepEqual(groups[lamp],[0,0,0]);
        for(let i=0;i<3;i++) check(groups.Combined[i],
            held.lightgroups.reduce((sum,k)=>sum+groups[k][i],0),1e-5);
      }
    }
  }
}
async function archive() {
  harbour();
  const narrow=require('./narrow.cjs');
  const cross=json(join(root,'repeat.json'));
  assert.deepEqual(cross.border,narrow.border);
  assert.equal(Object.keys(cross.book).length,6);
  assert.deepEqual(narrow.stats(cross.book,r),cross.fields);
  for(const zone of Object.values(cross.fields)) for(const item of Object.values(zone.pairs)) {
    assert(item.first.change>0 && item.second.change>0);
    assert(item.first.fromStar>0 && item.second.fromStar>0);
  }
  const ref=json(join(root,'reference.json'));
  const installed=json(join(root,'installed.json'));
  const {window365}=require('./installed.cjs');
  for(const z of Object.values(installed.windows))
    assert.deepEqual(z,window365(z.filmIndex,z.filmNm,z.faces));
  assert.equal(installed.sockets.openings,0);
  assert.deepEqual(Object.keys(installed.zero),held.lightgroups.slice(1));
  assert.deepEqual(installed.frames.day.blue,{near:0,far:0});
  assert.equal(installed.zero.Star,installed.frames.day.star);
  hash('../kite.py',installed.frames.day.source.kite);
  assert.equal(installed.sockets.wireTipMM,373);
  assert.deepEqual(installed.sockets.checks.centralAxisMM,Array(2).fill([373.05,382,398,399.96,400]));
  assert(Object.values(installed.sockets.checks.intersections).every(n=>n===0));
  for(const m of ['dawn','night']) {
    const f=installed.frames[m];
    hash('../kite.py',f.source.kite);
    assert.equal(f.fit.glass,'clear');
    assert(f.blue.near>f.blue.far&&f.blue.far>0);
  }
  for(const key of ['day','night','dawn']) {
    for(const cut of ['prism','kite']) assert(frames[key+'-'+cut+'-'+(key==='day'?'day':'on')+'-1']);
    assert.deepEqual(ref[key].size,held.sensor.parent);
    if(key==='day') assert.deepEqual(ref[key].zero,held.lightgroups.slice(1));
    assert.equal(Object.keys(ref[key].files).length,11);
    for(const site of ['near','far']) {
      const z=ref[key].fields[site];
      assert(z.Combined>0 && Math.abs(z.fullMinusWindow)<.04);
    }
  }
  for(const tag of ['night-prism-on-1','night-kite-on-1','night-balance-on-1','night-unscaled-on-1']) assert(pairs[tag]);
  assert(frames['dawn-balance-on-1']);
  assert(r.opacity && frames['night-unscaled-on-1']);
  assert.equal(Object.keys(frames).length,Object.keys(r.plates).length);
  for(const [path,h] of Object.entries(r.plates)) {
    hash(path,h);
    const a=await sharp(join(root,path)).metadata();
    assert.deepEqual([a.width,a.height,a.format],[288,288,'webp']);
  }
  assert.equal(Object.keys(r.sheets).length,3);
  for(const [file,{tags,sha256}] of Object.entries(r.sheets)) {
    hash('../'+file,sha256);
    assert.equal(tags.length,4);
    const sheet=join(root,'..',file);
    const {width,height,format}=await sharp(sheet).metadata();
    assert.deepEqual([width,height,format],[576,576,'webp']);
    for(let i=0;i<4;i++) {
      const box={left:i%2*288,top:Math.floor(i/2)*288,width:288,height:288};
      const portion=await sharp(sheet).extract(box).removeAlpha().raw().toBuffer();
      const original=await sharp(join(root,'plates',tags[i]+'.webp')).removeAlpha().raw().toBuffer();
      assert(portion.equals(original),file+' / '+tags[i]);
    }
  }
  for(const [name,want] of Object.entries(json(join(root,'manifest.json')))) hash(name,want);
}
async function main() {
  geometry();
  budget();
  routes();
  shots();
  if(!work) await archive();
  console.log('Verified larger compass, matched output, mount contacts and',Object.keys(frames).length,'native windows.');
}
main().catch(e=>{console.error(e);process.exitCode=1;});
