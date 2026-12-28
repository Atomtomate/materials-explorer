'use strict';
// Check the claims in this review against the local evidence without Blender.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const {inspect,changes} = require('./track.cjs');
const root = path.dirname(__dirname);
const bench = path.resolve(root, '../../concepts/transport');
const read = f=>fs.readFileSync(f,'utf8');
const book = require(path.join(bench,'evidence.js'));
const data = id=>JSON.parse(read(path.join(root,id,'measurements.json')));
const close = (x,y,tol)=>assert.ok(Math.abs(x-y)<=tol, x+' differs from '+y+' by more than '+tol);
const cases = ['air','sky','water','glass','signal','fluids','dust'];

test('Markdown targets, section links and handoffs resolve',()=>{
  let found=0;
  const guides=fs.readdirSync(__dirname).filter(n=>n.endsWith('.md'));
  for(const id of cases) for(const f of fs.readdirSync(path.join(root,id))) {
    if (f.endsWith('.md')) guides.push('../'+id+'/'+f);
  }
  for(const name of guides) {
    const doc=path.join(__dirname,name);
    const md=read(doc);
    for (const [,url] of md.matchAll(/\]\(([^)]+)\)/g)) {
      if (name.startsWith('../') && !url.startsWith('../synthesis/')) continue;
      if (/^https:\/\//.test(url)) continue;
      const [p,section]=url.split('#');
      const target=p ? path.resolve(path.dirname(doc),p) : doc;
      assert(fs.existsSync(target),name+' points to '+url);
      if(section && target.endsWith('.md')) {
        const ids=[...read(target).matchAll(/^#+\s+(.+)$/gm)].map(([,s])=>
          s.trim().toLowerCase().replace(/[^\p{L}\d _-]/gu,'').replace(/ /g,'-'));
        assert(ids.includes(section),name+' has a stale anchor '+url);
      }
      found++;
    }
  }
  assert(found>0);
  const guide=read(path.join(__dirname,'AGENT-GUIDE.md'));
  for(const [i,id] of cases.entries()) {
    const row=inspect(id,i+1);
    assert.deepEqual(row.issues,undefined,id+' '+row.issues?.join(', '));
    if(row.status==='verified') assert(row.archived>=row.plates && row.inputs>=2,id);
    assert(guide.includes('## T'+(i+1)+' ·') && guide.includes('../'+id+'/report.json'));
  }
});

test('Seven illustrated comparisons point to the named plates and measurements',()=>{
  const notes=require('./observations.js'),marks=require('./sites.js');
  assert.deepEqual(notes.map(o=>o.key),cases);
  const links=notes.flatMap(o=>[o.evidence,o.record,'AGENT-GUIDE.md#'+o.recipe]);
  for(const href of links){
    const [file,fragment]=href.split('#');
    const doc=read(path.resolve(__dirname,file));
    if(fragment)assert([...doc.matchAll(/^#+\s+(.+)$/gm)].map(([,s])=>
      s.trim().toLowerCase().replace(/[^\p{L}\d _-]/gu,'').replace(/ /g,'-')).includes(fragment),href);
  }
  for(const o of notes){
    for(const f of [o.above[1],o.below[1],...(o.secondary||[]).map(r=>r[0])])
      assert(fs.existsSync(path.join(root,f)),f);
    assert(marks[o.key].size.every(n=>n>0));
  }
  function column(topic,label,values,digits){
    const row=notes.find(o=>o.key===topic).readings.find(r=>r[0]===label);
    assert.deepEqual(row.slice(1),values.map(x=>x.toFixed(digits)));
  }
  const air=data('air'),cloud=data('sky').frames,water=require('../water/assembly/meter.json');
  column('air','Hull contrast',[air.control,air.angle].map(f=>f.summary.hullWeber),3);
  column('air','Ribbon Y',[air.control,air.angle].map(f=>f.summary.ribbonY),3);
  column('sky','Opening Y',[cloud.open,cloud.closed].map(f=>f.readings.opening.Y),3);
  column('sky','Receiver Y',['meter-open','meter-closed'].map(k=>cloud[k].readings.glint.Y),5);
  const steps=[water['day-base'],water['day-finish']];
  column('water','Mean contrast',steps.map(f=>f.bands.reduce((a,b)=>a+b.print,0)/4),4);
  column('water','First edge',steps.map(f=>f.bands[0].print),4);
  column('water','Fourth edge',steps.map(f=>f.bands[3].print),4);
  const marksBlue=data('signal').dawn.rows;
  for(const [k,site] of [['near',174],['far',224]]) {
    column('signal','Blue at '+site+' mm',[marksBlue[k].off[2],marksBlue[k].on[2]],4);
  }
  const text=read(path.join(root,'glass/review/pairs.js'));
  const pairedGlass=JSON.parse(text.slice(text.indexOf('['),text.lastIndexOf(']')+1))
    .find(v=>v.id==='shoulder');
  const glass=notes.find(n=>n.key==='glass');
  assert.deepEqual([glass.above[1],glass.below[1]],pairedGlass.images.map(v=>'glass/'+v[1]));
  for(const [k,metric,base] of [[0,'Right ticks out of 15',15],[1,'Right tick contrast',0],[2,'Split profiles out of 151 · R',151]]){
    const row=pairedGlass.rows.find(x=>x[0]===metric);
    assert.deepEqual(glass.readings[k].slice(1),row.slice(1).map(s=>base?s+' / '+base:s));
  }
  const gauges=require('../fluids/host-measurements.json');
  const paired=['stock','arc'].map(k=>gauges.frames['night-left-'+k].meter);
  column('fluids','Aqua Y',paired.map(m=>m.Aqua.wetY),5);
  for(const w of [1024,1600]){
    const label='Marks at '+(w===1024?'1,024':'1,600');
    const printed=notes.find(n=>n.key==='fluids').readings.find(r=>r[0]===label);
    assert.deepEqual(printed.slice(1),paired.map(m=>m['gate'+w].passed+' / 6'));
  }
  const {shaft,above}=require('./aperture.json').strips;
  column('dust','Shaft Y',[shaft.closed,shaft.field],5);
  column('dust','Strip above Y',[above.closed,above.field],5);
  column('dust','Clear shaft Y',[shaft['closed-clear'],shaft.control],5);
  const placement=data('signal').sites;
  for(const [i,key] of ['near','far','sky','gap'].entries()){
    const circle=marks.signal.circles[i];
    placement[key].pixel.forEach((v,j)=>close(v,circle[j],.01));
    assert.equal(placement[key].radius,circle[2]);
  }
});

test('Tracker detects edits, removals and new files independently',()=>{
  const base={files:{a:'Aa',b:'Bb',c:'Cc'}};
  assert.deepEqual(changes(base,base),[]);
  assert.deepEqual(changes({files:{a:'Aa',b:'B2',d:'Dd'}},base).sort(),['b','c','d']);
});

test('14 bench questions, 25 originals, 4 repeats and a separate bloom print',()=>{
  assert.equal(Object.keys(require(path.join(bench,'guide.js')).studies).length,14);
  assert.equal(Object.keys(book.readings).length,25);
  assert.equal(Object.keys(book.again).length,4);
  assert.notEqual(book.seed,book.repeatsSeed);
  assert.equal(Object.keys(book.outputs).length,26);
  for(const [id,rec] of Object.entries(book.outputs)) {
    const bytes=fs.readFileSync(path.join(bench,'plates',id+'.webp'));
    assert.equal(createHash('sha256').update(bytes).digest('hex'),rec.sha256,id);
  }
  const r=book.readings, excess=id=>r[id].marks.storedTop.Y-r.rest.marks.storedTop.Y;
  close(excess('later')/excess('release'),.125,.0001);
  assert(book.spots.length===6 && book.spots.every(s=>s.repeat>0));
  close(r.frost.lineContrast,-.0104,.0001);
  close(r.veil.patches[2].black[1],.2098,.0001);
});

test('Air contrasts retain their direction and disclose the unstable stripe',()=>{
  const {control,angle,height,field,clear}=data('air');
  for(const k of ['summary','raw']) {
    const [a,b,c,d]=[control,angle,height,field].map(r=>r[k]);
    assert(b.hullWeber>a.hullWeber && d.hullWeber>c.hullWeber);
    assert(c.cabinContrast>a.cabinContrast && d.cabinContrast>b.cabinContrast);
    assert(d.stripes[2]<clear[k].stripes[2]);
  }
  assert(control.summary.stripes[2]>field.summary.stripes[2]);
  assert(control.raw.stripes[2]<field.raw.stripes[2]);
  close(field.summary.hullWeber,.525,.0005);
  const {unlit,beam}=data('air');
  for(const key of ['raw','summary']) {
    assert(beam[key].beamY/unlit[key].beamY>1.45);
    close(beam[key].adjacentY,unlit[key].adjacentY,.000012);
  }
});

test('A brighter cloud opening coincides with less direct light below',()=>{
  const {frames:f}=data('sky');
  const y=(frame,region)=>f[frame].readings[region].Y;
  close(y('closed','opening')/y('open','opening'),2.95,.005);
  close(1-y('meter-closed','glint')/y('meter-open','glint'),.948,.0005);
  close(y('meter-closed','west'),y('meter-open','west'),.00001);
  assert.deepEqual(f.closed.component.closure,f['meter-closed'].component.closure);
  assert.equal(f.open.volumeBounces,f.closed.volumeBounces);
  assert.equal(f['meter-open'].volumeBounces,f['meter-closed'].volumeBounces);
});

test('Water cells, edge samples and focusing fixture remain distinct',()=>{
  const {paths,still,control,focus}=data('water').results;
  const col=paths.columns_m.indexOf(3);
  close(paths.table[1][col].measured[2],.9727,.0001);
  close(paths.table[2][col].measured[2],.2798,.0001);
  assert.equal(still.tesserae.length,13);
  still.probes.forEach((v,i)=>close(v.strip.contrast,[.140,.100,.061,.059][i],.00051));
  assert(still.probes.every((v,i)=>v.strip.contrast<control.probes[i].strip.contrast));
  const {quiet,spring,field,drift,pure,mouth}=data('water').results;
  assert.equal(mouth.comparedWith.a,'pure');
  close(1-mouth.channelY/pure.channelY,.0155,.00005);
  close(1-mouth.nearY/pure.nearY,.0644,.00005);
  close(1-mouth.probes[3].strip.contrast/pure.probes[3].strip.contrast,.604,.0005);
  close(drift.nearY/field.nearY,.931,.0005);
  close(drift.channelY/field.channelY,1.007,.0005);
  assert.equal(quiet.seed,spring.seed);
  close(spring.cloudY/quiet.cloudY,1.313,.0005);
  close(spring.outsideY/quiet.outsideY,.987,.0005);
  assert.equal(focus.expected_px,40);
  assert.equal(focus.observed_px,focus.expected_px);
  const tilt=data('water').results.tilt;
  assert.equal(tilt.observed_px,focus.observed_px);
  assert.equal(tilt.parameters.zenith_deg,12);
  close(tilt.columns[0].mean,.3706,.00005);
  const fixture=require('../water/assembly/meter.json');
  const base=fixture['day-base'], clear=fixture['day-clear'];
  for(const key of ['camera','seed','samples','exposure','clip']) assert.deepEqual(base[key],clear[key]);
  assert.equal(clear.variant.inletVolume,false);
  const last=base.bands[3];
  close(last.contrast,.146,.0005);
  close(clear.bands[3].contrast,.208,.0005);
  close(clear.bands[3].print-last.print,.0019,.00005);
  const variants=['base','finish','layout','both'].map(n=>fixture['day-'+n]);
  variants.forEach((v,i)=>{
    const t=v.bands.map(b=>b.print);
    close(t.reduce((sum,c)=>sum+c,0)/4,[.0411,.0966,.0213,.0598][i],.00005);
    close(Math.min(...t),[.0307,.0056,.0140,.0103][i],.00005);
    close(v.bands[2].row[1]-v.bands[3].row[1],i<2?11.54:18.57,.005);
    for(const k of ['camera','seed','samples','clip','sun','runner','water']) assert.deepEqual(v[k],base[k]);
    const file=path.join(root,'water','assembly','day-'+['base','finish','layout','both'][i]+'.webp');
    assert.equal(createHash('sha256').update(fs.readFileSync(file)).digest('hex'),v.image);
  });
  close((last.tile.reflected-last.stone.reflected)/(last.stone.transmitted-last.tile.transmitted),.421,.0005);
});

test('Glare response is local to the film, bead response to the edge',()=>{
  const {readings:r,edge,cuts,centreCuts,centreDew}=data('glass');
  for(const [a,b] of [['cut','film'],['angle-bare','angle-field']]) {
    const x=r[a].glare, y=r[b].glare;
    assert.deepEqual(x.pixels,y.pixels);
    assert(y.ice<x.ice && y.dark<x.dark);
    close(y.contrast-x.contrast,.108,.0006);
  }
  assert.deepEqual(r['angle-field'].glare.pixels,[621,37]);
  assert.equal(centreCuts.above01+centreDew.above01,0);
  close(cuts.above01,.242,.0001);
  const rim=require('./rim.json');
  assert.equal(rim.pixels,cuts.pixels);
  close(rim.mean,cuts.mae,1e-6);
  close(rim.median,cuts.median,1e-6);
  close(rim.tail.find(r=>r.count===20).shareOfSum,.757,.0005);
  close(edge.beads.above01,.1685,.00005);
  close(edge.surround.above01,.0051,.00005);
  assert(edge.beads.p95>edge.beads.mae && edge.beads.mae>100*edge.beads.median);
});

test('Signal witnesses, image processing and separate timing cells',()=>{
  const s=data('signal'), {near,far}=s.dawn.rows;
  assert.equal(near.bluePixelsIncreased+far.bluePixelsIncreased,469);
  close(near.delta[2]/far.delta[2],2.04,.005);
  assert.equal(s.bloom.input,s.frames.field.raw);
  assert.deepEqual(s.bloom.results.map(r=>r.skyPixelsAboveFiveCodes),[0,977,14847]);
  close(s.array.cells.minute.relativeToPump.stored,.0618,.0001);
  assert.equal(s.array.cells.cut.relativeToPump.prompt,0);
});

test('Fitting claims use actual passes and exclude the assembly-only receipt',()=>{
  const fitting=require('./fittings.json');
  assert.equal(fitting.find(r=>r.tag==='day').status,'assembly only');
  const assembled=require('./assemblies.json');
  const day=assembled.find(r=>r.mood==='day');
  assert(day && Object.keys(day.meanY).length===8);
  assert(day.meanY.Natural>0);
  for(const [key,value] of Object.entries(day.meanY)) if(key!=='Natural') assert.equal(value,0);
  const harbour=require('./harbour.json');
  const later=harbour.find(r=>r.mood==='day');
  assert(later.parts.includes('gardens') && Object.keys(later.meanY).length===9);
  for(const [key,value] of Object.entries(later.meanY)) if(key!=='Natural') assert.equal(value,0);
  const localShare = m=>1-m.Natural/Object.values(m).reduce((a,b)=>a+b,0);
  close(localShare(harbour.find(r=>r.mood==='dawn').meanY),.08942,.000005);
  close(localShare(harbour.find(r=>r.mood==='night').meanY),.46564,.000005);
  assert.notEqual(day.sourceSet,later.sourceSet);
  assert.equal(day.sourceSet,assembled.find(r=>r.mood==='dawn').sourceSet);
  for(const row of [...fitting,...assembled,...harbour]) {
    if(row.status==='assembly only') continue;
    assert(row.relativeError<1e-5);
    if(row.mood==='day') continue;
    const {near,far,upperSky}=row.starBlue;
    near.forEach((spot,i)=>{
      assert(spot.meanB>far[i].meanB && far[i].meanB>0);
      assert(upperSky[i].meanB<5e-9);
    });
  }
});

test('An actual night switch-off separates a mean difference from pixel errors',()=>{
  const r=require('./switches.json'), {region}=require('./switches.cjs');
  assert.equal(r.sourceCount,17);
  assert.equal(r.disabled.length,8);
  assert(r.disabled.every(k=>r.offGroups[k]===0));
  const {frame,panel,sky}=r.areas;
  close(frame.signedY/frame.offY,-.00934,.00001);
  close(frame.absoluteY/frame.offY,.198,.0001);
  assert(panel.changeY>.39 && Math.abs(sky.changeY)<.00001);
  assert.equal(r.displayCodeErrors.cabin.p95,17);
  const two=[0,1],swap=[1,0];
  const check=region([[two,two,two],[two,two,two],[swap,swap,swap]],[2,1],[0,0,1,1]);
  assert.equal(check.signedY,0);
  assert.equal(check.absoluteY,1);
});

test('The frozen host agrees across the air and signal locks and harbour receipts',()=>{
  const {sourceSet}=require('./groups.cjs');
  const a=require('../air/reach/lock.json');
  const b=require('../signal/globe/lock.json');
  const sources={...a.host,'air/module.py':a.t1};
  const subset=Object.fromEntries(Object.entries(b).filter(([k])=>k.startsWith('scenes/tide_gate/'))
    .map(([k,v])=>[k.slice('scenes/tide_gate/'.length),v]));
  assert.deepEqual(sources,subset);
  assert.equal(Object.keys(sources).length,18);
  const review=require('../review.js');
  const group=require('./groups.cjs');
  for(const name of ['dawn','day','night']) {
    const plate=review.plates[name];
    assert.equal(group.digest(path.join(root,plate.href)),plate.sha256);
    assert.deepEqual([plate.width,plate.height],review.main[name].size);
  }
  for(const frame of require('./harbour.json').filter(row=>row.run==='model-3')) {
    assert.equal(frame.sourceSet,sourceSet(sources),frame.mood);
  }
});

function pythonResults(name) {
  const python=process.env.NOCTURNE_PYTHON || (process.platform==='win32'?'python':'python3');
  const result=spawnSync(python,['-B',path.join(__dirname,name)],{encoding:'utf8'});
  assert.equal(result.status,0,result.stderr||String(result.error));
  return JSON.parse(result.stdout);
}

test('Gauge edges, working colours and frost are different measurements',()=>{
  const {meter:m,chart:c,frames}=data('fluids');
  close(m.field.oil.Y/m.off.oil.Y,11.3,.05);
  close(m.field.aqua.Y/m.off.aqua.Y,10,.05);
  close(m.angle.aqua.Y,.018,.0001);
  close(m.flat.oilTop.Y-m.field.oilTop.Y,.181,.0005);
  close(m.solid.bubble.Y-m.field.bubble.Y,.125,.0005);
  close(m.solid.oil.Y,m.field.oil.Y,.0001);
  close(c.slant.oil.observedShift_mm,22.58,.005);
  close(c.slant.aqua.observedShift_mm,18.68,.005);
  close(c.square.frost.stripeContrast,.556,.0005);
  close(c.slant.frost.stripeContrast,.024,.0005);
  const levels=require('./levels.json');
  for(const [id,rec] of Object.entries(levels)) {
    assert.equal(rec.exr,frames[id].raw);
    assert.equal(rec.webp,frames[id].plate);
    for(const [name,y] of [['oil',76],['aqua',108]]) {
      const row=rec[name];
      close(row.raw.middle.split,row.projectedY,1);
      assert.equal(row.raw.middle.split,y);
      assert.notEqual(row.raw.includingCaps.split,y);
      assert.deepEqual(row.displayCodes.guardedRange,[y,y]);
    }
  }
  assert.equal(levels['native-night'].aqua.displayCodes.middle.split,62);
  const proxy=pythonResults('../fluids/liquid_proxy.py');
  close(proxy.oil_rel['56'][2],.164,.0005);
  close(proxy.aqua['36'][0],.0407,.00005);
});

test('Gauge readability depends on sampling phase even with the print fixed',()=>{
  const {integrator}=require('./registration.cjs');
  const box=integrator(2,2,[1,0,0, 2,0,0, 3,0,0, 4,0,0],[1,0,0]);
  close(box(0,0,1),1,1e-12);
  close(box(1,1,1),4,1e-12);
  close(box(.5,.5,1),2.5,1e-12);
  close(box(.75,.25,1),2.25,1e-12);
  const {grid,results}=require('./registration.json');
  assert.equal(grid,80);
  const aligned={left:[0,0,4],front:[1,6,5],right:[2,6,3]};
  for(const [view,[stock,arc,large]] of Object.entries(aligned)){
    const a=results['night-'+view+'-stock'], b=results['night-'+view+'-arc'];
    assert.deepEqual([a[1024].aligned,b[1024].aligned,a[1600].aligned,b[1600].aligned],[stock,arc,large,6]);
    assert(b[1024].mean>a[1024].mean+3);
    assert.equal(b[1600].histogram[6],grid**2);
    assert.equal(b[1600].eachSide[6],grid**2);
    assert.equal(b[1024].eachSide[6],{left:2934,front:1983,right:3424}[view]);
    for(const t of [a[1024],a[1600],b[1024],b[1600]]){
      assert.equal(t.histogram.reduce((x,y)=>x+y),grid**2);
      close(t.histogram.reduce((x,n,i)=>x+i*n,0)/grid**2,t.mean,.000006);
      close(t.coarseMean,t.mean,.026);
    }
  }
  assert.equal(results['night-left-arc'][1024].histogram[0],731);
  assert.equal(results['night-left-arc'][1024].histogram[6],3500);
});

test('Dust counts separate repeated, shutter-sensitive and disjoint sites',()=>{
  const r=pythonResults('flecks.py');
  assert.equal(r.direct.n,26);
  assert.equal(r.direct.both,21);
  assert.equal(r.direct.bothAndBelowWhenShut,18);
  assert.deepEqual(r.excluded,[48,93,140,229]);
  close(r.shaftY.volumeFraction,.99457,.00001);
  assert.equal(r.isolatedByThresholdFactor['1'].bothAndBelowWhenShut,16);
  assert.equal(r.isolatedByThresholdFactor['0.75'].bothAndBelowWhenShut,17);
  assert.equal(r.noSampledSun.bothAndBelowWhenShut,0);
  assert.deepEqual(r.geometricOverlap.map(p=>[p.bearing,p.fullDisc,p.clearRays,p.directWithAll]),
                   [[22.5,15,6093,11],[22.6,11,6181,11],[25,0,0,0]]);
});

test('The four new peaks depend on filtering and on which part of the solar disc is visible',()=>{
  const t=require('../dust/transition.json'), assembly=require('./aperture.json');
  assert.equal(assembly.survey,t.joint.sha256);
  const rows=read(path.join(root,'dust','transition.csv')).trim().split(/\r?\n/).slice(1);
  const direct=rows.map(s=>s.split(',')).filter(r=>['full','partial'].includes(r[2]));
  const sites=(view,floor=t.visibleContrast)=>direct.filter(r=>r[0]===view&&Math.min(+r[3],+r[4])>floor)
    .map(r=>+r[1]).sort((a,b)=>a-b);
  for(const [k,v] of Object.entries(t.scores)) assert.equal(sites(k).length,v.direct.seenBoth,k);
  const added=sites('tuft').filter(i=>!sites('native').includes(i));
  assert.deepEqual(added,[5,135,140,216]);
  assert(added.every(i=>!sites('tuft-oidn').includes(i)));
  assert(sites('native').every(i=>sites('tuft').includes(i)));
  assert.deepEqual(assembly.rows.filter(r=>added.includes(r[0])).map(r=>[r[0],r[3],r[4]]),
    [[5,1,175],[135,0,40],[140,0,68],[216,1,197]]);
  for(const floor of [.0075,.01,.0125]) {
    const before=sites('oidn-before-reduction',floor),after=sites('oidn-after-reduction',floor);
    assert.deepEqual([before.length,after.length],[16,5]);
    assert(after.every(i=>before.includes(i)));
  }
  const phases=['reduced','phase10','phase01','phase11'].map(k=>sites(k));
  assert.equal(phases[0].filter(i=>phases.every(p=>p.includes(i))).length,20);
  assert.equal(new Set(phases.flat()).size,21);
});

test('A shutter-sensitive glint can remain bright when closed',()=>{
  const d=require('./aperture.json'), result=require('./aperture.cjs').analyze(d);
  assert.equal(d.source,require('../dust/meter.json').module);
  assert.equal(d.samples,112);
  for(const [name,seed] of Object.entries(d.seeds)) assert.equal(seed,name.startsWith('repeat')?948:1827);
  assert.equal(d.threshold,.025);
  const light=require('../dust/fit_light.json');
  assert.equal(light.survey,d.survey);
  const direct=light.seed1827.native.direct,small=light.seed1827.angular720.direct;
  assert.equal(direct.centres,31);
  assert.deepEqual([direct.above,small.above],[27,8]);
  close(direct.signed.Natural/direct.signed.Combined,.99992,.000005);
  close(direct.powered,.000218,.0000005);
  assert.deepEqual(result.all.centre,{n:31,repeatable:30,closed:27,fallsBelow:3,excess:30});
  assert.equal(result.all.edge.excess,8);
  assert.equal(result.all.shaded.excess,1);
  assert.equal(result.disjoint.centre.excess,29);
  assert.equal(result.sensitivity[1].fallsBelow,13);
  close(d.strips.shaft.interaction,.0169982,1e-7);
  close(d.strips.shaft.loss,.85716,1e-5);
});

test('Combined revision keeps the light on the two witnesses while the whole-frame mean falls',()=>{
  const a=require('./harbour.json').find(r=>r.tag==='dawn');
  const revisions=require('./revised.json');
  const b=revisions.find(r=>r.tag==='dawn');
  assert.equal(revisions.find(r=>r.tag==='day').meanY.Star,0);
  assert.notEqual(a.sourceSet,b.sourceSet);
  for(const k of ['seed','size','samples','azimuth']) assert.deepEqual(a[k],b[k]);
  close(1-b.meanY.Star/a.meanY.Star,.275,.0005);
  for(const k of ['near','far']) close(b.starBlue[k][1].meanB/a.starBlue[k][1].meanB,1,.022);
});

test('The apparent sign of the fourth edge change depends on glints in the close view',()=>{
  const [a,old,b]=require('./shelf.json');
  assert.deepEqual([a.run,old.run,b.run],['assembly','assembly','aligned']);
  assert.notEqual(old.raw,b.raw);
  for(const key of ['size','seed','samples','camera'])assert.deepEqual(a[key],b[key]);
  const x=a.bands[3], y=b.bands[3];
  const archive={...require('../water/assembly/meter.json'),...require('../water/assembly/aligned/meter.json')};
  for(const row of [a,b]) {
    const saved=archive[row.tag];
    assert.equal(row.raw,saved.raw);
    row.bands.forEach((v,i)=>close(v.contrasts.mean,saved.bands[i].contrast,1e-6));
  }
  close(archive['shelf-both'].bands[3].print,.145,.0005);
  close(archive['dawn-both'].bands[3].print,-.106,.0005);
  close(x.stone.topFiveShare,.942,.0005);
  close(y.stone.topFiveShare,.074,.0005);
  assert(x.contrasts.mean>y.contrasts.mean && x.contrasts.median<y.contrasts.median);
  for(const row of [...a.bands,...b.bands])for(const field of ['mean','median']) {
    const s=row.stone[field],t=row.tile[field];
    close((s-t)/(s+t),row.contrasts[field],1e-6);
  }
});

test('Dawn brightness is concentrated around the reflected sun',()=>{
  const {boxes,results}=require('./glint.json');
  assert.deepEqual(boxes,require('./glint.cjs').boxes);
  const receipts=['harbour','revised','trials','turned','screens','diagnostic','inlet-10','coast-11','inlet-12','inlet-13','desk-13'].flatMap(n=>require('./'+n+'.json'));
  for(const frame of results) {
    const source=receipts.find(r=>r.receipt===frame.receipt);
    assert.equal(source.sourceSet,frame.sourceSet);
    close(frame.mean,source.meanY.Natural,1e-6);
    for(const region of Object.values(frame.regions)) {
      const area=region.pixels/(frame.size[0]*frame.size[1]);
      close(frame.mean,region.meanElsewhere*(1-area)+region.contribution,1e-6);
      close(frame.mean*region.share,region.contribution,1e-6);
    }
  }
  const a=results.find(r=>r.run==='model-4'),b=results.find(r=>r.run==='model-5');
  for(const key of ['size','seed','samples','sun','exposure','volumeBounces']) assert.deepEqual(a[key],b[key]);
  close(b.mean/a.mean,2.66,.005);
  close(b.median/a.median,.72,.005);
  close(b.regions.main.share,.76,.0005);
  assert(b.regions.main.meanElsewhere<a.regions.main.meanElsewhere);
  assert(b.regions.disc.share<.005 && b.topShare>.77);
});

test('A fixed angle and restored pixel area preserve the same 26 closed detections',()=>{
  const data=require('../dust/aperture.json');
  assert.equal(data.signedFloor,.025);
  const old=data.radii['2.25']['00'];
  assert.equal(old.binaryUnscaled.above,8);
  assert.equal(old.binaryNativeArea.above,26);
  close(old.binaryNativeArea.totals.Combined,4*old.binaryUnscaled.totals.Combined,1e-8);
  for(const [radius,caseSet] of Object.entries(data.radii)){
    assert.equal(Object.keys(caseSet).length,5);
    for(const entry of Object.values(caseSet)){
      const {scale,radiusOutput,direct}=entry;
      assert.equal(radiusOutput*scale,+radius);
      assert.equal(direct.n,31);
      assert.deepEqual(direct.misses,[5,60,61,132,216]);
      assert.equal(direct.above,26);
      assert.equal(direct.naturalAbove,26);
      assert(direct.naturalFraction>.9994);
      assert(entry.areaError<1e-8 && entry.maxClosure<1e-6);
    }
  }
});

test('The mounted lint gains depend on threshold, site and processing',()=>{
  const counts=require('./aperture.cjs').fitted();
  const raw=counts.raw[720],processed=counts.clean[720];
  const meter=require('../dust/fit_open.json');
  for(const mode of ['raw','clean'])for(const gate of [360,720,1440]){
    const blanks=meter[mode][gate].blank;
    assert.equal(blanks.n,283);
    for(const k of ['original','graded','air'])assert.equal(blanks[k].both,0);
  }
  assert.deepEqual(raw.counts[.01],[25,28,0]);
  assert.deepEqual(raw.counts[.04],[11,17,0]);
  assert.deepEqual(raw.counts[.08],[4,3,0]);
  assert.deepEqual(processed.counts[.01],[18,25,0]);
  assert.deepEqual(raw.gain,[5,131,216]);
  for(const id of raw.gain)assert(processed.sites.find(v=>v.id===id).min[1]<.010);
  assert.deepEqual([raw.lost.length,processed.lost.length],[0,0]);
  const bright=raw.sites.find(v=>v.id===203);
  close(bright.min[0],.209,.0005);close(bright.min[1],.133,.0005);
});

test('The linked bead gains a dark gap and the opal edge survives reduction',()=>{
  const {bead,cover}=require('./indoor.json');
  const tracked=inspect('indoor',9);
  assert.equal(tracked.archived,11);assert.deepEqual(tracked.issues,undefined);
  const a=bead['held-0615-off-fan'].spots,b=bead['almanac-0615-off-fan'].spots;
  for(const name of Object.keys(a)){
    assert.deepEqual([a[name].x,a[name].y],[b[name].x,b[name].y]);
    for(const shot of [a,b])close(shot[name].saved,shot[name].recorded,1);
  }
  close(b.panel.recorded-a.panel.recorded,-.19,.001);
  close(b.between.recorded-a.between.recorded,-199.33,.001);
  for(const width of [1608,894,390]){
    for(const data of ['png','saved']){
      assert(cover.pearl[data][width].separation>cover.broadgold[data][width].separation);
    }
    assert.deepEqual(cover.pearl.png[width],cover.pearlwipe.png[width]);
  }
  close(cover.pearlwipe.saved[894].separation-cover.pearl.saved[894].separation,1.622,.0001);
});

test('Six indoor prints support the three local comparisons',()=>{
  const results=require('./room.json');
  for(const [id,pair] of Object.entries(results)){
    for(const entry of [pair.a,pair.b]){
      const file=path.resolve(root,'../studies',entry.filename);
      assert.equal(createHash('sha256').update(fs.readFileSync(file)).digest('hex'),entry.sha);
    }
    assert(pair.min<=pair.centre && pair.centre<=pair.max);
    assert(id==='globe'?pair.min>0:pair.max<0);
  }
  const {film,globe,paper}=results;
  for(let i=0;i<3;i++){
    const a=film.a.line[i],b=film.b.line[i];
    assert(b.stroke<a.stroke && b.gap>a.gap);
  }
  assert(film.b.line[1].gap/film.a.line[1].gap>3);
  close(globe.centre,3.67,.01);
  close(paper.centre,-4.60,.01);
  close(paper.b.centre.loupe-paper.a.centre.loupe,.025,.001);
});

test('Most of the sixth dawn increase is outside the fixed region',()=>{
  const results=require('./glint.json').results;
  const [a,b]=['model-5','model-6b'].map(n=>results.find(r=>r.run===n));
  for(const key of ['size','seed','samples','sun','exposure','volumeBounces']) assert.deepEqual(a[key],b[key]);
  close(1-(b.regions.main.contribution-a.regions.main.contribution)/(b.mean-a.mean),.932,.0005);
  close(b.regions.main.meanElsewhere/a.regions.main.meanElsewhere,1.455,.0005);
  const frames=require('./trials.json').filter(f=>f.run==='model-6b');
  const trial=tag=>frames.find(f=>f.tag===tag).meanY;
  const local=g=>Object.entries(g).filter(([k])=>k!=='Natural').reduce((n,[k,v])=>n+v,0);
  assert.equal(local(trial('day')),0);
  const night=trial('night');
  close(local(night)/(night.Natural+local(night)),.4356,.00005);
});

test('Corrected course assignments preserve the sign at every sampled water edge',()=>{
  const base=require('../water/assembly/meter.json');
  const fixed=require('../water/assembly/aligned/meter.json');
  const reg=require('../water/assembly/aligned/registration.json');
  assert.equal(Object.keys(fixed).length,4);
  for(const [tag,v] of Object.entries(fixed)){
    const r=reg[tag];
    assert.equal(r.before[tag+'.exr'],base[tag].raw);
    assert.equal(r.after[tag+'.exr'],v.raw);
    assert.notEqual(base[tag].image,v.image);
    assert(r.minimumGap_px>52);
    assert(r.insideBoundingBoxes.meanAbsDisplayY>5.9);
    assert(r.outsideBoundingBoxes.meanAbsDisplayY<.17);
    for(const [j,l] of r.rows.entries()){
      const [old,corrected]=l.print;
      close(v.bands[j].print,corrected,1e-6);
      close(base[tag].bands[j].print,old,1e-6);
      assert(Math.abs(corrected-old)<.000274);
      assert.equal(Math.sign(old),Math.sign(corrected));
    }
  }
  const C=tag=>({...base,...fixed})[tag].bands.map(v=>v.print);
  const mean=v=>v.reduce((a,b)=>a+b)/v.length;
  close(mean(C('day-finish'))-mean(C('day-base')),.05551,.00001);
  close(mean(C('day-both'))-mean(C('day-layout')),.03845,.00001);
  close(C('day-both')[3]-C('day-layout')[3],-.00649,.00001);
});

test('Off-camera shade helps each local edge without recovering the missing fixed sections',()=>{
  const {assembly,day,actualIntersections}=require('../water/shelter/evidence.json');
  assert.equal(assembly,'joint/model-9/code');
  const pair=[day.control,day.airship],score=pair.map(s=>s.displaySeparators.worst);
  assert(score[0].every((x,i)=>score[1][i]>x));
  for (const [j,cut] of [.04,.05,.06].entries()) {
    const passes=score.map(row=>row.flatMap((x,i)=>x>cut?[i+1]:[]));
    assert.deepEqual(passes[0],passes[1]);
    assert.equal(passes[0].length,7-j);
    if(j===1)assert.deepEqual(passes[0],[2,4,5,6,7,10]);
  }
  assert.deepEqual(pair.map(s=>s.rawSeparators.above05),[8,8]);
  assert.deepEqual(pair.map(s=>s.displaySliding[0].count),[163,163]);
  assert.deepEqual(pair.map(s=>s.displaySliding[0].above05),[82,99]);
  assert.deepEqual(pair.map(s=>s.displaySliding[0].longestPass),[59,67]);
  const {samples,hits,fresnelShare}=actualIntersections.prop;
  close(hits/samples,.1234,.00005);close(fresnelShare,.0741,.00005);
  assert(inspect('water',3).archived>=43 && inspect('air',1).archived>=38);
});

test('The independent readings on the turned stair refer to the correct surfaces',()=>{
  const entry=require('../water/assembly/aligned/turned.json');
  for(const view of ['day','shelf','dawn']){
    const v=entry[view];
    assert.deepEqual(v.alignment['T0 · Tally marks under the tide'].map(r=>r.vertices/8),[48,56,64,72]);
    for(const row of v.rows){
      for(const k of ['slab','tile','riser'])assert.equal(row[k].n,243);
      const contrast=other=>(row.slab.Y8-other.Y8)/(row.slab.Y8+other.Y8);
      close(row.displayContrast,contrast(row.tile),1e-5);
      close(row.riserContrast,contrast(row.riser),1e-5);
    }
  }
  close(entry.day.rows[2].displayContrast,.018,.0005);
  close(entry.day.rows[2].riserContrast,.128,.0005);
  close(entry.dawn.rows[3].riserContrast,.431,.0005);
});

test('Agreement in shadow does not establish access to the same part of a tread',()=>{
  const {tally}=require('./access.cjs');
  const toy=tally([0,2,1,1, 0,1,0,3, 0,0,0,0, 3,0,0,1],4);
  assert.equal(toy.sites,3); assert.equal(toy.rays,12);
  assert.equal(toy.both,3); assert.equal(toy.inaccessible,1);
  assert.equal(toy.noStraightSites,1);
  close(toy.fractionAtDarkSites,1/6,1e-6);
  assert.equal(tally([0,0,0,4],4).fractionAtDarkSites,null);
  assert.throws(()=>tally([1,0,1,1],4));
  const [dawn,day,night,repeat]=require('./access.json');
  assert.deepEqual([dawn,day,night,repeat].map(r=>r.elevation),[8.2,37,29,8.2]);
  const third=dawn.levels[2];
  assert.deepEqual([third.both,third.straight,third.refracted,third.rays],[191,258,7135,62257]);
  assert.deepEqual([third.noStraightSites,third.sites,third.inaccessible],[1317,4789,6944]);
  close(third.agreement,.887,.0005);
  close(third.fractionAtDarkSites,.973,.0005);
  close(repeat.levels[2].fractionAtDarkSites,.970,.0005);
  for(const rec of [dawn,day,night,repeat])for(const entry of rec.levels){
    assert.equal(entry.rays,entry.sites*rec.samples);
    assert(entry.inaccessible<=entry.refracted-entry.both);
    close(entry.inaccessible/entry.refracted,entry.fractionAtDarkSites,1e-6);
  }
});

test('The mapped pattern repeats across seeds in all four bands',()=>{
  const {bands,receipts,seeds}=require('./pattern.json');
  assert.deepEqual(seeds,[1827,1827,948,948]);
  assert.equal(new Set(receipts).size,4);
  for(const [i,m] of bands.entries()){
    if(i===4){
      assert.equal(m.name,'Open water');
      assert.deepEqual(m.display.medianAbs,[0,0]);
      assert.equal(m.display.changedBoth,90);
      assert(Math.abs(m.display.correlation)<.002);
    }else{
      assert(m.display.correlation>.93 && m.pixels.correlation>.98);
      assert(m.display.sameDirection>.88*m.display.changedBoth);
      for(const v of m.display.medianAbs)close(v,[4.35,8.81,7.88,5.17][i],.12);
    }
  }
  assert.equal(bands[3].display.sameDirection,16183);
  assert.equal(bands[3].display.changedBoth,18195);
});

test('The ivory comparison survives projected duplicates, native centres and aperture changes',()=>{
  const {sites,rows}=require('./ivory.json');
  assert.equal(sites,createHash('sha256').update(fs.readFileSync(path.join(root,'signal/globe/sites.json'))).digest('hex'));
  const frames=[...require('./diagnostic.json'),...require('./inlet-10.json')];
  for(const [i,s] of rows.entries()){
    assert.equal(s.receipt,frames[i].receipt);
    for(const [label,pair] of [['weighted',[153,150]],['unique',[49,44]],['native',[32,38]]]){
      const {near,far,ratio}=s[label];
      assert.deepEqual([near.n,far.n],pair);
      if(s.tag==='day'){assert.equal(near.blue+far.blue,0);continue;}
      close(near.blue/far.blue,ratio,2e-6);
      assert(ratio>1.8&&ratio<2.25);
    }
  }
  const [dawn,night]=rows.slice(-2);
  close(night.weighted.near.blue,.19759,.000005);
  close(night.weighted.far.blue,.10140,.000005);
  close(dawn.weighted.near.blue,.21097,.000005);
  close(dawn.weighted.far.blue,.10128,.000005);
  assert(night.radii[0]>dawn.radii[0]&&night.weighted.ratio<dawn.weighted.ratio);
});

test('The buoy halo changes source and even reverses the sign of a local display change',()=>{
  const {results}=require('./spill.json');
  const reports=require('./inlet-10.json');
  const ring=(tag,site='Nearest buoy')=>results[tag].rings[site];
  for(const {tag,receipt} of reports){
    assert.equal(results[tag].receipt,receipt);
    assert.equal(ring(tag).count,1188);
    for(const v of Object.values(results[tag].rings)){
      const imported=Object.values(v.groups).reduce((a,b)=>a+b,0);
      close(imported,v.raw.imported,1e-6);
      for(const row of [v.raw,v.reconstructed])close(row.before+row.imported-row.exported,row.after,1e-6);
    }
  }
  const share=(v,k)=>v.groups[k]/v.raw.imported;
  const day=ring('day'),dawn=ring('dawn'),night=ring('night');
  assert.equal(share(day,'Buoys'),0);
  close(share(dawn,'Natural'),.7251,.0001);close(share(dawn,'Buoys'),.2712,.0001);
  close(share(night,'Natural'),.04766,.0001);close(share(night,'Buoys'),.9402,.0001);
  close(dawn.raw.streak/dawn.raw.imported,.6565,.0001);
  close(dawn.reconstructed.streak/dawn.reconstructed.imported,.6132,.0001);
  close(dawn.display['0.12']-dawn.display['0'],42.05,.006);
  close(share(ring('night','Near the lamp'),'Pilot'),.9517,.0001);
  close(share(ring('night','Round the star'),'Star'),.3375,.0001);
  const a=day.daylight;
  assert.equal(a.above,937);assert.equal(a.aboveDisplay,938);assert.equal(a.count,12);
  close(a.linearAfter-a.linearBefore,a.topChange+a.restChange,1e-6);
  assert(a.linearAfter<a.linearBefore && a.peakAfter<a.peakBefore && a.medianAfter>a.medianBefore);
  close(day.display['0.12']-day.display['0'],11.28,.001);
});

test('The tenth harbour uses wall D and a different mix of local light',()=>{
  const set=require('./inlet-10.json'),before=require('./diagnostic.json');
  assert.deepEqual(set.map(r=>r.tag),['day','dawn','night']);
  assert.equal(new Set(set.map(r=>r.sourceSet)).size,1);
  const wallD=require('../air/reach/rays.json').integrals.wall.source;
  const wallC=require('../air/reach/trials/C/receipt.json').variant;
  for(const [i,r] of set.entries()){
    assert.equal(r.run,'model-10');assert.equal(r.samples,40);assert.equal(r.seed,1827);
    assert.deepEqual(r.size,[1024,576]);
    assert.equal(before[i].fittedSources['air/wall.py'],wallC);
    assert.equal(r.fittedSources['air/wall.py'],wallD);
    const total=Object.values(r.meanY).reduce((a,b)=>a+b,0);
    close(1-r.meanY.Natural/total,[0,.0331,.4488][i],.00005);
    assert(r.weightedMeanAbsError<5e-8);
  }
  const n=set[2].meanY,b=before[2].meanY;
  close(n.Pilot/b.Pilot,1.2053,.0001);close(n.Cabin/b.Cabin,.7592,.0001);
});

test('The diagnostic harbour, the hidden boat light and the flower mask answer different questions',()=>{
  const set=require('./diagnostic.json');
  assert.deepEqual(set.map(r=>r.tag),['day','dawn','night']);
  assert.equal(new Set(set.map(r=>r.sourceSet)).size,1);
  for(const [i,r] of set.entries()){
    assert.equal(r.run,'model-9');assert.equal(r.samples,40);assert.equal(r.seed,1827);
    assert.deepEqual(r.size,[1024,576]);
    const total=Object.values(r.meanY).reduce((a,b)=>a+b,0);
    close(1-r.meanY.Natural/total,[0,.0312,.4360][i],.00005);
    assert(r.weightedMeanAbsError<5e-8);
  }
  const {lamp,cabin}=require('./lamps.json');
  const {bloom,rope}=lamp.observations;
  close(bloom.pilot.mean[2]/bloom.pilot.mean[1],5.097,.001);
  close(bloom.pilot.side.sharePositive,.8447,.00005);
  close(rope.pilot.side.change,.00011941,5e-9);
  assert.equal(bloom.pilot.side.topN,263);
  assert.equal(bloom.pixels.side.n,2622);
  assert.equal(bloom.pixels.side.increased,1573);
  assert.equal(bloom.display.side.increased,2464);
  close(bloom.display.side.median,5.059,.0005);
  close(bloom.pixels.side.median,.00004,.000005);
  for(const name of ['night-boarding','night-windows']){
    const checks=Object.values(cabin[name].tests);
    assert.equal(checks.length,4);assert(checks.every(c=>c.n===1078 && c.passed===0));
  }
  const slats=cabin['night-ports'].tests;
  assert.deepEqual([slats[.2].passed,slats[.2].longest,slats[.8].passed,slats[.8].longest],[266,13,196,12]);
});

test('Departure lights add signal to the flowers and little to the interior control',()=>{
  const {sources,sites,mask}=require('./board.json');
  assert.equal(mask,require('./lamps.json').lamp.mask);
  assert.notEqual(sources[0],sources[1]);
  for(const sample of Object.values(sites)){
    for(const channel of Object.values(sample))close(channel.on-channel.off,channel.change,2e-7);
    close(sample.pixels.change,sample.pilot.change,.000013);
  }
  assert.equal(sites.inside.pixels.n,5720);
  close(sites.inside.pixels.change/sites.inside.pixels.off,.00271,.00001);
  assert.equal(sites.inside.display.median,0);
  close(sites.locker.display.change,1.92,.005);
  close(sites.bloom.pixels.change,.02645,.000005);
  close(sites.bloom.display.change,9.93,.005);
  close(sites.bloom.display.median,9.34,.005);
  close(sites.deck.display.change,1.29,.005);
});

test('Moving the flight loses width despite raising contrast locally',()=>{
  const {held,moved}=require('../water/assembly/aligned/approach-meter.json');
  assert.equal(held.image,require('../water/assembly/smalt/meter.json')['day-smalt'].image);
  assert.deepEqual([moved.dx,moved.dy],[-.055,-.12]);
  assert.deepEqual([held.columns,moved.columns],[187,163]);
  for(const [i,h] of [held,moved].entries()){
    assert.equal(h.display.all.values.length,8);
    assert.equal(h.display.all.values.filter(v=>v>.05).length,[3,1][i]);
    assert.equal(h.raw.all.values.filter(v=>v>.05).length,3);
    close(h.spans[3].display.contrast,[.120,.165][i],.0005);
  }
});

test('Blue risers improve each dock block, with the same three above threshold in both treated views',()=>{
  const m=require('../water/assembly/smalt/meter.json');
  for(const [a,b,seed,before,display,linear] of [
    ['day-turned','day-smalt',1827,[5,6,7],.0306615,.0567785],
    ['repeat-stone','repeat-smalt',2899,[5,6],.035537,.06795538]]){
    const ref=m[a],trial=m[b];
    for(const item of [ref,trial]){
      assert.equal(item.seed,seed);assert.equal(item.samples,24);
      assert.deepEqual(item.commonX,[758,937]);assert.equal(item.blocks,10);
    }
    const pass=d=>d.display.worstByBlock.flatMap((v,i)=>v>.05?[i+1]:[]);
    assert.deepEqual(pass(ref),before);
    assert.deepEqual(pass(trial),[5,6,7]);
    for(const [k,median] of [['display',display],['raw',linear]]){
      const difference=trial[k].worstByBlock.map((v,i)=>v-ref[k].worstByBlock[i]).sort((a,b)=>a-b);
      assert(difference[0]>0); close((difference[4]+difference[5])/2,median,1e-7);
    }
  }
  assert.equal(m['shelf-turned'].display.all.above05,9);
  assert.equal(m['shelf-smalt'].display.all.above05,12);
});

test('Moving an end bead away from a reflection can merge it with the preceding point',()=>{
  const results=require('./bead.json');
  for(const stamp of ['0615-off','0000-on']){
    const pair=results[stamp+'-room'];
    const r=pair.terminal.widths;
    assert.equal(Object.keys(r).length,9);
    assert(r['240'].previousGap<0 && pair.almanac.widths['240'].previousGap>0);
    assert(r['390'].panelGap>pair.almanac.widths['390'].panelGap);
    assert(results[stamp+'-desk'].terminal.widths['390'].previousGap>100);
  }
  const d=results['0615-off-desk'].terminal.widths;
  assert.deepEqual([d['390'].panelGap,d['390'].previousGap],[126.09,101.76]);
  const r=results['0615-off-room'].terminal.widths;
  assert.deepEqual([390,375,240].map(n=>[r[n].panelGap,r[n].previousGap]),[[23.02,14.57],[30.7,.22],[1.78,-23.39]]);
});

test('The atlas lamp moves the strongest gain right while the centre square peaks at neutral',()=>{
  const {plates}=require('../../studies/reading_lamp/examples/reflector/evidence/measurements.json');
  for(const stage of ['Clean','Noisy']){
    const pose=['raised','atlas','lowered'].map((name,i)=>{
      const [a,b]=['night','dark'].map(h=>plates[name+'-'+h+'-beam-dressed']);
      assert.deepEqual(a.beam.hitMm,b.beam.hitMm);
      assert.deepEqual([a.beam.panelW,b.beam.panelW,a.samples,b.samples],[515000,0,32,32]);
      const pick=(f,j)=>f.linear[stage]['paper'+(1+j)][4];
      assert([a,b].every(v=>[1,2,3].every(k=>v.linear[stage]['paper'+k][0]===841)));
      if(stage==='Clean')close(pick(a,i)/pick(b,i),[2.09,3.32,4.55][i],.005);
      return [0,1,2].map(j=>pick(a,j)-pick(b,j));
    });
    const [a,m,b]=pose;
    assert(m[1]>a[1] && m[1]>b[1] && b[2]>m[2] && m[2]>a[2] && a[0]>m[0] && m[0]>b[0]);
    if(stage==='Clean'){
      pose.forEach((v,i)=>close(v[1],[.20879,.22325,.20865][i],.000005));
      close(b[0]/a[0]-1,-.23,.005);
      close(b[2]/a[2]-1,.44,.005);
    }
  }
});

test('A covered sun break weakens the same streak on both seeds, with a much noisier mirror site',()=>{
  const v=require('../sky/followup/measurements.json'),d=v.depth.ledge.paired['5-8'];
  assert.equal(Object.keys(v.prints).length,49);assert.equal(v.pairs.length,36);
  assert(inspect('sky',2).archived>=57);
  for(const [j,seed] of [1827,7319].entries()){
    const frame=k=>v.frames['ripple-'+k+'-dawn-5-'+seed].distribution;
    const a=frame('base'),b=frame('plug'),c=frame('ledge');
    assert.equal(a.streak.pixels,986);
    close(1-b.streak.glossy.mean/a.streak.glossy.mean,[.8606,.8745][j],.00005);
    close(1-b.glint.glossy.mean/a.glint.glossy.mean,[.8734,.1121][j],.00005);
    close(1-c.streak.glossy.mean/a.streak.glossy.mean,[.00025,.00014][j],.000005);
    assert.equal(frame('clear').glint.combined.topCount,5);
    close(frame('clear').glint.combined.topFraction,[.872,.045][j],.0005);
    close(v.ripples['base-plug'].glossy.glint.medianTileDelta[j],[-.02448,-.02462][j],.000005);
    close(d.highCore.changes[j],[.006,.0058][j],.00005);
    close(d.lowerCore.changes[j],[.0326,.0318][j],.00005);
  }
  const transfer=v.model5.transfer.grid361;
  const {clear,intersection,centre}=transfer.assembly;
  const old=v.paths.sameDirections.fine;
  assert.equal(old.physical,84569);assert.equal(transfer.physical,old.physical);
  assert.equal(old.overlap['water-mirror'],0);assert.equal(intersection.both,27581);
  assert.equal(centre.water||centre.mirror,false);
  close(intersection.both/clear.water,.978,.0005);
  close(intersection.both/clear.mirror,.934,.0005);
});

test('The control frame separates overall dawn changes from the four stone patch changes',()=>{
  const {modes,report:r,waterShare}=require('./bendpair.json');
  assert.deepEqual(modes,['chord','chord','ripple']);
  const frames=[...require('./inlet-12.json'),...require('./inlet-13.json')];
  for(const s of r){
    const raw=frames.find(f=>f.receipt===s.receipt);
    assert.equal(raw.meanY.Natural,s.mean);
    assert.equal(raw.azimuth,21);
    assert.equal(raw.samples,40);
    assert(raw.weightedMeanAbsError<1e-7);
  }
  close(waterShare,.0131,.00005);
  close(r[0].mean-r[2].mean,.253,.0005);
  close(r[0].box.contribution-r[2].box.contribution,.260,.0005);
  for(const [j,gain] of [.139,.093,.121,.154].entries()){
    const [early,late,changed]=r.map(p=>p.moments['stone'+(j+1)]);
    assert.equal(early.n,changed.n);assert.equal(late.n,changed.n);
    assert(Math.abs(early.median/late.median-1)<.015);
    close(1-changed.median/late.median,gain,.0005);
    assert(1-changed.trimmed/late.trimmed>.091&&1-changed.trimmed/late.trimmed<.119);
  }
});

test('The desk and draft share model 13 sources but use distinct original images and sample budgets',()=>{
  const desk=require('./desk-13.json'),draft=require('./inlet-13.json');
  const glint=require('./glint.json').results;
  for(const [m,pct] of [['dawn',3.24],['day',0],['night',45.98]]){
    const ref=draft.find(r=>r.tag===m),r=desk.find(o=>o.tag===m);
    assert.deepEqual(r.size,[1152,648]);assert.equal(r.samples,48);
    assert.equal(r.sourceSet,ref.sourceSet);assert.equal(r.seed,ref.seed);
    assert.equal(r.azimuth,ref.azimuth);assert.notEqual(r.receipt,ref.receipt);
    assert.match(r.sourcePNG,/^[0-9a-f]{64}$/);
    const {Natural,...local}=r.meanY,y=Object.values(local).reduce((a,b)=>a+b,0);
    close(100*y/(y+Natural),pct,.005);
    assert(r.weightedMeanAbsError<5.06e-8);
  }
  for(const [k,q] of [['model-13-desk',.5507],['model-13',.5629]])
    close(glint.find(g=>g.run===k).regions.main.share,q,.00005);
  const {published}=require('./track.cjs'),rows=inspect('whole',0);
  assert.equal(rows.published.length,3);
  assert.equal(rows.issues,undefined);
  const files=fs.readdirSync(__dirname).filter(k=>/^desk-.*\.json$/.test(k));
  const records=files.flatMap(k=>JSON.parse(read(path.join(__dirname,k))));
  const v=structuredClone(require('../review.js'));
  assert.equal(published(v,records,rows.files).issues.length,0);
  v.plates.dawn.source='old preview';
  v.main.night.samples+=1;
  assert.equal(published(v,records,rows.files).issues.length,2);
});

test('Removing short waves puts more reflected light across otherwise ordered stair edges',()=>{
  const {light}=require('../water/lee/evidence.json');
  for(const [key,n,strong,share] of [['quiet',3,1,.694],['bound',16,12,.723]]){
    const {parts,explanation}=light[key];
    const s=parts.Transmission.gaps.flat(),g=parts.Glossy.gaps.flat(),d=parts.total.gaps.flat();
    assert.equal(s.length,70);assert(s.every(x=>x>0));
    assert.equal(d.filter(x=>x<0).length,n);
    assert.equal(s.filter((x,j)=>x+g[j]<0).length,n);
    assert.equal(d.filter((x,j)=>x<=-.05&&s[j]>=.05).length,strong);
    close(explanation.reflectedShare,share,.0005);
  }
  assert(inspect('water',3).archived>=66 && inspect('air',1).archived>=46);
});

test('The later landing, mark and shutter have distinct shadow, reflection and angular tests',()=>{
  const {versions:{arc:a,shell:b},lamps:{before:u,after:v,loss},lint}=require('./openings.json');
  assert.deepEqual(a.clear,[644,1015]);assert.deepEqual(a.clear,b.clear);
  assert.deepEqual(a.firstLost,[191,59]);assert.deepEqual(b.firstLost,[0,0]);
  assert.equal(b.hiddenSecond,17);
  assert.equal(a.power.levelPct[0],1.432);assert.equal(a.power.totalPct,.299);
  assert.deepEqual([u.gap.minimum,v.gap.minimum,u.reflection,v.reflection],[2,27,0,41]);
  close(loss,.411,.0005);
  assert.equal(u.flatSun['21.0'],v.flatSun['21.0']);
  for(const [key,n,paths,rate] of [['21.0',24,5049,25.63],['22.5',31,4311,21.88]]){
    const q=lint[key];
    assert.deepEqual([q.axisHarbour,q.discHarbour,q.discRays,q.shutterLeaks],[n,paths,46098,0]);
    close(q.discHarbour/197,rate,.005);
  }
});

test('The upper right flank, the full flank and the lamp core differ in the same transfer',()=>{
  const {pairs:p}=require('../air/reach/transfer/metrics.json');
  const {surveys:{fine}}=require('../air/reach/shore/sunbreak.json');
  for(const [key,change] of [['night',.052],['dawn',.006]]){
    const d=p[key].D.lamps.near,f=p[key].F.lamps.near;
    close(d.buoys,f.buoys,1e-7);close(d.right.stops-f.right.stops,change,.0005);
  }
  const {D,F}=p.night,top=v=>Math.log2(v.areas.nearCore.mean/v.areas.nearRightHigh.mean);
  close(D.lamps.near.buoys,5.16769,.000005);
  close(top(D)-top(F),.148,.0005);
  close(D.lamps.near.right.medianStops-F.lamps.near.right.medianStops,.203,.0005);
  for(const [i,t] of fine.records.slice(0,2).entries()){
    assert.deepEqual(t.degrees,[[22.5,8.2],[21,8.2]][i]);
    close(t.fields.F.outer.clear,[.0352,.0902][i],.00005);
    close(t.fields.D.outer.clear-t.fields.F.outer.clear,[.0022,.0051][i],.00005);
    close(t.fields.F.inner.clear,[.0587,.4140][i],.00005);
  }
});

test('Dilution in each channel recovers the upper segment for all four cards and six matched runs',()=>{
  const {code,runs}=require('./dilution.json');
  const {distances}=require('./dilution.cjs');
  assert.equal(code,createHash('sha256').update(fs.readFileSync(path.join(root,'bench/manifold.py'))).digest('hex'));
  assert.deepEqual(runs.map(r=>[r.samples,r.seed,r.radius]),[[24,1827],[37,917]].flatMap(x=>[6,12,24].map(y=>[...x,y])));
  assert.equal(new Set(runs.flatMap(r=>r.receipts)).size,12);
  for(const {cards} of runs){
    assert.deepEqual(cards.map(c=>c.depth),[.14,.35,.61,.93]);
    assert(cards.at(-1).water>cards[0].water&&cards.at(-1).air<cards[0].air);
    for(const c of cards){
      assert.deepEqual(distances(0,c.depth,2,1.333),[2,c.depth]);
      assert.equal(c.channels.length,3);
      for(const q of c.channels){
        assert(q.errorAir<.000138&&q.errorWater>5.15);
        assert(Math.abs(q.length-c.air)<=q.errorAir);
        close(q.length-c.water,q.errorWater,1e-10);
      }
    }
  }
  for(const i of [0,3]){
    for(const [j,l] of [[0,6.176],[3,6.113]])close(runs[i].cards[j].channels[0].length,l,.0005);
    for(const [j,l] of [[0,24.040],[3,24.000]])close(runs[i+2].cards[j].channels[0].length,l,.0005);
  }
  const [a,b]=distances(7,.93,6,1.333);
  close(Math.sqrt(a*a-36)+Math.sqrt(b*b-.93**2),7,1e-11);
  close(Math.sqrt(1-(6/a)**2),1.333*Math.sqrt(1-(.93/b)**2),1e-11);
});

test('Three full-strength colour ratios agree across the CPU and CUDA lamp controls',()=>{
  const {ratios,rows}=require('./graphics.json'),{runs}=require('./dilution.json');
  assert.deepEqual(ratios,[[0,2],[0,1],[1,2]]);
  assert.deepEqual(rows.map(r=>r.d),[6,24,0]);
  for(const {d,cpu,gpu,cards} of rows){
    assert.notEqual(cpu,gpu);
    assert.deepEqual(cards.map(c=>c.depth),[.14,.35,.61,.93]);
    if(!d){assert.equal(cards.reduce((s,c)=>s+c.zeros,0),3072);continue;}
    const source=runs.find(r=>r.seed===1827&&r.radius===d);
    assert.equal(cpu,source.receipts[0]);
    for(const [j,c] of cards.entries()){
      assert.equal(c.air,source.cards[j].air);
      assert.equal(c.ratios.length,3);
      for(const q of c.ratios){
        close(q.gpu,q.cpu,.0000011);
        close(q.gpu,c.air,.000012);
      }
    }
  }
});

test('All six model 13 exposures close within the light group error and exclude the assembly check',()=>{
  const rows=require('./inlet-13.json'),build=rows.filter(s=>!s.meanY);
  assert.deepEqual(build.map(s=>s.tag),['day-test']);
  assert.equal(new Set(rows.map(s=>s.sourceSet)).size,2);
  for(const [suffix,shares] of [['',[3.2851,0,45.8349]],['-chord',[3.2783,0,45.2743]]]){
    let version;
    for(const [i,m] of ['dawn','day','night'].entries()){
      const f=rows.find(o=>o.tag===m+suffix);
      version??=f.sourceSet;
      assert.equal(f.sourceSet,version);
      assert.equal(f.samples,40);assert.equal(f.seed,1827);
      assert.equal(f.mood,m);assert.equal(f.run,'model-13');
      assert(f.weightedMeanAbsError<5.39e-8);
      const {Natural,...local}=f.meanY,ys=Object.values(local);
      assert.equal(ys.length,8);
      if(m==='day')assert(ys.every(y=>y===0));
      const total=ys.reduce((s,n)=>s+n,0);
      close(100*total/(total+Natural),shares[i],.00005);
    }
    assert.equal(version===build[0].sourceSet,suffix==='');
  }
});

test('The map and the removed sun paths disagree in position even after normalisation',()=>{
  const {pairs:p,records,residual,support,fixed}=require('./rebound.json');
  assert.deepEqual([fixed.size,fixed.seed,fixed.samples,fixed.device.backend],[[64,28],1827,80,'CPU']);
  assert.equal(p['native-sham'].natural.zero,1792);
  assert.equal(p['linear-linearoff'].natural.zero,1792);
  assert.equal(records.linear.tree,false);assert.equal(records.native.tree,true);
  close(p['native-blocked'].natural.mean,.014371,.0000005);
  close(p['native-blocked'].sun.mean,-.000054,.0000005);
  assert(residual.meanAbsolute<1e-9);
  const change=p['bent-rebound'].full;
  close(change.mean,.00553,.000005);
  close(change.median,-.00270,.000005);
  assert.equal(change.dark,1119);
  assert(support.map.min>=0 && support.removed.min>=0);
  close(support.unequalShare,.537,.0005);
  close(support.tileShare.find(t=>t.n===8).share,.357,.0005);
  assert(support.tileShare.every((q,i,a)=>i===0||q.share<=a[i-1].share));
});

test('The same nine display pixels pass at both bearings with different raw medians',()=>{
  const {prior,views:v,tests:t,sites,shared,surround}=require('./aim.json');
  assert.equal(prior,require('./rear.json').hours.dawn.paired.receipt);
  assert.equal(sites.length,11);assert.equal(shared,9);
  assert.deepEqual(v.paired9.centres,v.mounted12.centres);
  for(const [j,key] of ['paired9','mounted12'].entries()){
    const s=v[key];
    assert.deepEqual(s.centres,sites.filter((p,i)=>s.display[i]>220));
    assert.equal(s.centres.length,9);assert.equal(s.clipped,8+j);
    close(s.raw.slice().sort((x,y)=>x-y)[5],[39.0,217.7][j],.05);
  }
  assert.deepEqual(surround,{count:71,above220:0,rawAbove2:0});
  assert.equal(t['1280/12'].rays,394752);
  assert(t['1280/12'].angles[0]>1.45);
  for(const q of Object.values(t))assert(q.relative>.303&&q.relative<.307);
});

test('The new rear surface changes the whole contour while the return catches an eastern glint',()=>{
  const {hours:h,frames}=require('./rear.json');
  assert.equal(frames,12);
  for(const [j,key] of ['day','night','dawn'].entries()){
    const v=h[key];
    for(const [i,name] of ['clear','cool','octant','paired'].entries()){
      const x=v[name];
      close(x.edge,x.inside-x.outside,1e-10);
      close(x.rimBR,x.rimRGB[2]-x.rimRGB[0],1e-10);
      assert.equal(x.extent,11);
      close(x.edge,[[6.13,21.05,6.13,21.05],[98.34,107.06,98.33,107.06],[53.43,68.08,53.43,68.07]][j][i],.005);
      if(key==='dawn')close(x.glint,[152.6,153.3,255,255][i],.05);
    }
    assert(Math.abs(v.paired.edge-v.cool.edge)<.01&&Math.abs(v.octant.edge-v.clear.edge)<.01);
    assert(v.paired.arms.length===8 && v.paired.arms.every((rise,i)=>rise>v.clear.arms[i]));
  }
  close(h.day.clear.inside-h.day.paired.inside,1.33,.005);
  close(h.day.clear.outside-h.day.paired.outside,16.26,.005);
  close(h.day.clear.rimRGB[2],173.23,.005);close(h.day.paired.rimRGB[2],168.20,.005);
  close(h.day.clear.rimRGB[0],114.29,.005);close(h.day.paired.rimRGB[0],91.38,.005);
});

test('Two seeds do not rank the outer ivory gain from changing size; redistributing emission raises both',()=>{
  const r=require('../signal/size/repeat.json'),m=require('../signal/size/readings.json');
  for(const [k,site] of ['near','far'].entries()){
    const p=r.fields[site].pairs;
    for(const [j,kind] of ['prism','kite','balance'].entries()){
      const {first,second}=p[kind],v=m.pairs['night-'+kind+'-on-1'][site];
      close(v.delta[2],first.change,1e-7);
      close((first.change+second.change)/2,[[.18862,.09726],[.18965,.09640],[.20318,.10084]][j][k],.000005);
      assert.equal(v.n,[32,38][k]);
      for(const row of [first,second])assert.equal(row.positive,v.n);
    }
    for(const key of ['first','second']){
      assert(p.balance[key].change>p.kite[key].change);
      if(site==='far')close(p.kite[key].fromStar-p.prism[key].fromStar,key==='first'?-.00229:.00074,.000005);
    }
    close(m.pairs['night-balance-on-1'][site].codeChange[2]-m.pairs['night-kite-on-1'][site].codeChange[2],[.78,.76][k],.005);
  }
});

test('Seven registered gaps and four tread medians agree in one short, grid-sensitive interval',()=>{
  const v=require('../water/lantern/evidence.json'),r=v.pairs.night;
  const {rows,plates,registration,all,widths,fixed}=require('./lantern.json');
  assert.equal(registration,v.cache['registration.npz']);
  for(const name of ['dark','lit']){
    assert.equal(plates[name],v.plates['night-'+name+'.webp']);
    assert.deepEqual(fixed,r.registration[name].sections.left);
    assert.equal(rows[name].edge[0],r.registration[name].sections.sevenAbove12);
    assert.equal(rows[name].both[0],r.registration[name].sections.passed);
    assert.equal(r[name].rawSeparation.above05,7);
  }
  assert.equal(r.regions.flight.n,37813);
  close(r.regions.flight.rawDelta,.01323,.000005);
  close(r.regions.flight.groupDelta,.01326,.000005);
  for(const [j,key] of ['dark','lit'].entries()){
    close(r[key].separation.face[3],[.364,.555][j],.0005);
    close(r[key].rawSeparation.face[3],[.299,.606][j],.0005);
    assert.equal(r[key].separation.above05,8+j);
  }
  assert(r.lit.separation.face.slice(0,3).every((v,k)=>v<r.dark.separation.face[k]));
  assert.equal(all,246);
  assert.deepEqual(rows.dark.edge,[1,17]);assert.deepEqual(rows.lit.edge,[4,77]);
  assert.deepEqual(rows.dark.both,[0,0]);assert.deepEqual(rows.lit.both,[0,13]);
  assert.deepEqual(rows.lit.atFull,Array.from({length:13},(_,i)=>743+i));
  assert.equal(fixed[0],758);
  assert.equal(758-18,740);
  for(const w of [12,18,24,36]){
    const r=widths[w];
    assert.equal(r.dark.left.length,0);
    assert(r.lit.minPixels>=6&&r.lit.left.length>0);
    for(const x of r.lit.left)assert(x<773 && x+w>743);
  }
  assert(inspect('water',3).archived>=55 && inspect('signal',5).archived>=42);
});

test('The central collector gain exceeds all eight neighbouring changes in both views',()=>{
  const {views}=require('./collector.json');
  for(const [i,view] of ['front','left'].entries()){
    const {controls,cuts,trials}=views[view];
    assert.deepEqual([controls.area,controls.sampledPixels,controls.seed,controls.samples],
      [[.921875,.84375][i],[6,3][i],1827,24]);
    assert.deepEqual(cuts,[4,8,12,16]);
    for(const [j,key] of ['return_cell','splitter','polished'].entries()){
      const {fixture,diff,on}=trials[key];
      assert.deepEqual(diff,on.map((v,k)=>v-controls.off[k]));
      assert.equal(diff.length,9);
      assert(diff.every((v,k)=>k===4?v>.149:v<1e-8&&Math.abs(v)<.0007));
      close(diff[4],[[.642,.671],[.150,.328],[.553,.684]][j][i],.0005);
      assert.equal(fixture.changes[1],[[488,239],[277,65],[316,93]][j][i]);
      assert.equal(fixture.all,[2440,1794][i]);
    }
    assert(trials.polished.fixture.changes.every((v,k)=>v<trials.return_cell.fixture.changes[k]));
  }
});

test('Four single factor changes give identical RGB while two ray checks use different scripts',()=>{
  const {trials:t,comparisons}=require('./influence.json');
  const cards=require('./cards.json');
  const modes=['transmission','specular','diffuse','volume'];
  for(const [j,m] of modes.entries()){
    const r=t[17+j];
    assert.equal(r.procedural,t[17].procedural);
    assert.deepEqual(r.input.factors,Object.fromEntries(modes.map(p=>[p,Number(p!==m)])));
    assert.deepEqual([r.input.sky,r.input.amber,r.input.backend,r.input.resolution,r.input.count,r.input.seed],
      ['flat',false,'CPU',[128,64],80,1827]);
    assert.deepEqual(r.hashes,t[17].hashes);
    assert.deepEqual(Object.keys(r.hashes),['linked','water','sealed','inlet','insea']);
    for(const [name,passes] of Object.entries(r.hashes)){
      assert.deepEqual(Object.keys(passes),['Combined','Source','Natural']);
      assert.equal(t[3].records[name],cards[name].excluded);
      assert.equal(t[5].records[name],cards[name].both);
    }
  }
  for(const [a,b] of [[3,15],[5,16]]){
    assert.notEqual(t[a].procedural,t[b].procedural);
    assert.equal(t[b].input.transmission,false);
    for(const name in t[a].hashes)assert.equal(t[a].hashes[name].Natural,t[b].hashes[name].Natural);
    const {metrics}=comparisons.find(v=>v.a===a&&v.b===b);
    assert.equal(Math.max(...metrics.map(r=>r.pixels)),2);
    close(Math.max(...metrics.map(r=>r.maximum)),.0000124,3e-9);
  }
});

test('The stair view survives all four grades but the first tread and nearby reflection differ',()=>{
  const {source,variants:v,before,lost,waves,cutoff,rise}=require('./strand.json');
  assert.equal(source,createHash('sha256').update(fs.readFileSync(path.join(root,'strand.py'))).digest('hex'));
  assert.equal(before.treads,34321);
  assert.deepEqual(Object.values(v).map(q=>q.covered),[0,0,0,0]);
  assert.deepEqual(v.raked.straight,[267,330]);
  close(v.raked.firstShare[0],267/1534,1e-10);
  close(v.raked.firstShare[1],330/1052,1e-10);
  assert.equal(v.raked.snell,16);
  assert.deepEqual([...v.slip.straight,v.slip.snell,v.slip.over],[0,0,0,0]);
  assert.deepEqual(Object.values(waves),[5296,3859,1778,9393]);
  close(cutoff,.08662,.000005);
  close(rise,.08303,.000005);
  assert.deepEqual([before.buoy,before.mantles,lost.body,lost.reflection],[3097,131,119,69]);
  close(lost.share,188/3097,1e-10);
});

test('The same right card can gain sky and total light after the sun link changes',()=>{
  const {linked,water,sealed,inlet,insea}=require('./cards.json');
  assert.equal(new Set([linked,water,sealed,inlet,insea].map(s=>s.sha)).size,1);
  close(linked.right.sky.change,.000139,.000001);
  close(linked.right.sun.change,-.10077,.000005);
  for(const [j,row] of [water,inlet].entries()){
    assert.equal(row.right.sky.brighter,2304);
    assert.equal(row.right.full.up,36);
    close(row.adjusted.sky,row.right.sky.change-row.left.sky.change,1e-7);
    close(row.adjusted.sky,[.08681,.06884][j],.000005);
    close(row.right.full.change,[.00354,.03319][j],.000005);
    assert.equal(row.straight,true);
  }
  assert.equal(inlet.right.full.brighter,2232);
  for(const [j,row] of [water,inlet].entries()){
    const s=row.second;
    assert.deepEqual([s.seed,s.samples],[954,126]);assert.equal(s.sha,row.sha);
    close(s.treeEffectWithoutAmber,[.08963,.07151][j],.000005);
    close(s.treeEffectWithAmber,[.08505,.06708][j],.000005);
    close(s.treeEffectWithAmber-s.treeEffectWithoutAmber,s.interaction,1e-7);
  }
  for(const {second:s} of [sealed,insea]){
    assert(Math.abs(s.treeEffectWithAmber)<.0015&&Math.abs(s.treeEffectWithoutAmber)<.0015);
  }
  assert(water.checks.objects.sky>.09);
  assert(Math.abs(water.checks.tree.sky)<.0033&&Math.abs(water.checks.skyKind.sky)<.00017);
  for(const row of [sealed,insea]){
    assert(Object.values(row.sameLinearY).every(Boolean));
    assert(row.right.sun.after>.06);
    assert(!row.straight);
  }
});

test('Attenuation beyond the gate changes the amount but preserves the reversal',()=>{
  const results=require('./horizon.json'),fileHash=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');
  const original=[...require('./bearings.json').results,...require('./bearing-repeat.json').results];
  assert.equal(results.length,9);
  for(const [j,row] of results.entries()){
    const b=original[j];
    assert.equal(row.tag,b.file);assert.equal(row.meta,b.meta);assert.equal(row.raw,b.raw);
    assert.equal(row.checked,12);assert.equal(row.margins[2],.052);
    assert.equal(row.source,fileHash(path.join(__dirname,'horizon.py')));
    assert.equal(row.trace,fileHash(path.join(__dirname,'mist.py')));
    for(let i=0;i<4;i++){
      const c=row.checks[i];
      assert(c.quadrature<1e-6);
      if(j<6)assert(c.gateDifference!==null&&c.gateDifference<1e-9);
      if(b.azimuth!==18.5)assert(c.hits===0&&c.beta<0);
      else assert(c.hits>0&&c.beta>0);
      assert(c.marineRange[0]>0 && c.marineRange[1]<.5);
      const {local,outer,both}=row.normalized;
      for(let m=0;m<5;m++){
        const v=both[i][m];
        assert(v<=outer[i][m]+1e-10&&v<=local[i][m]+1e-10);
        assert(v>0&&v<row.baseline[i][m]);
      }
    }
    const ratio=row.ratios.both;
    assert.equal(ratio.length,5);
    for(const [i,v] of ratio.entries())close(v,row.normalized.both[3][i]/row.normalized.both[2][i],1e-10);
    if(j<6){
      const losses=[[15.13,15.16],[15.31,15.43],[22.23,22.36],[22.21,22.36],[20.66,20.76],[24.57,24.77]];
      for(let k=2;k<4;k++)close(100*(1-row.normalized.both[k][2]/row.baseline[k][2]),losses[j][k-2],.00501);
      close(ratio[2],[1.220,.904,1.059,.949,1.006,.857][j],.00051);
    }
    if(j===2)assert(Math.min(...ratio)>1.051);
    if(j===3)assert(Math.max(...ratio)<.964);
    if(b.azimuth===21&&b.elevation===6.8)assert(Math.min(...ratio)<1&&Math.max(...ratio)>1);
  }
  close(results[7].ratios.both[2],1.001,.00051);
});

test('The local mist barely alters the lowest bearing and cannot overturn the close pair at 52 mm',()=>{
  const results=require('./mist.json'),reference=require('./bearings.json').results;
  const hash=f=>createHash('sha256').update(fs.readFileSync(f)).digest('hex');
  let n=0;
  for(const [j,r] of results.entries()){
    const b=reference[j];
    assert.equal(r.source,hash(path.resolve(__dirname,'mist.py')));
    assert.equal(r.densityReader,hash(path.join(root,'air/reach/pathcheck.py')));
    assert.equal(r.tag,b.file);assert.equal(r.meta,b.meta);assert.equal(r.raw,b.raw);
    assert.equal(r.verifiedRGB,12);assert.equal(r.margins[2],.052);
    close(r.baseline[2][2]*r.referenceY,b.third.mean,1e-7);
    close(r.baseline[3][2]*r.referenceY,b.fourth.mean,1e-7);
    assert.deepEqual(r.variants.map(s=>s.spacing),[.02,.01,.005]);
    n+=r.variants[0].arrivals.reduce((q,p)=>q+p.n,0);
    for(const v of r.variants){
      const k='T1 · Gate beam patch';
      assert(Object.keys(v.banks).every(n=>n===k));
      assert.equal(v.banks[k]?.box||0,[0,0,8192,2520,36990,215410][j]);
      if(j!==5){assert.deepEqual(v.levels,r.baseline);continue;}
      assert.equal(v.banks[k].positive,112614);
      close(1-v.levels[2][2]/r.baseline[2][2],.00149,.000005);
      close(1-v.levels[3][2]/r.baseline[3][2],.00235,.000005);
      close(v.ratio[2],.85836388,1e-8);
    }
    if(j===2||j===3){
      // A direction anywhere in the solar disc differs from its centre
      // by at most the chord length 2 sin(half-angle / 2).
      const rad=a=>a*Math.PI/180;
      const x=Math.sin(rad(r.azimuth))*Math.cos(rad(r.elevation))-2*Math.sin(rad(.325/2));
      assert(x>0 && x<1);
      const q=Math.hypot(x/1.75,Math.sqrt(1-x*x)/3.50);
      const floor=Math.exp(-.015*16/(15*q));
      assert(floor>.9536);
      if(j===2)assert(r.ratio[2]*floor>1.011);
      else assert(r.ratio[2]/floor<.998);
    }
  }
  assert.equal(n,1122214);
});

test('All 252 cloud planes separate the full launch boxes from the entire enlarged sun',()=>{
  const {bank,discRadius,normalTilt,results,code}=require('./clearance.json');
  const bearings=require('./bearings.json').results;
  assert.equal(bank.length,42);assert.equal(results.length,6);assert.equal(discRadius,.35);
  for(const [key,digest] of Object.entries(code))
    assert.equal(createHash('sha256').update(fs.readFileSync(path.join(root,key))).digest('hex'),digest);
  const rad=x=>x*Math.PI/180;
  const dot=(a,b)=>a.reduce((s,n,i)=>s+n*b[i],0);
  const {cos,sin}=Math;
  for(const [i,r] of results.entries()){
    const origin=bearings[i];
    for(const k of ['meta','file','azimuth','elevation'])assert.equal(origin[k],r[k]);
    const a=rad(r.azimuth),e=rad(r.elevation),q=rad(normalTilt);
    const axis=[sin(a)*cos(e),cos(a)*cos(e),sin(e)];
    const horizontal=[cos(a),-sin(a),0],vertical=[sin(a)*sin(e),cos(a)*sin(e),-cos(e)];
    const gaps=bank.map((cloud,j)=>{
      const t=rad(r.halfDegreeIndices[j]/2);
      const n=axis.map((u,k)=>u*sin(q)+cos(q)*(cos(t)*horizontal[k]+sin(t)*vertical[k]));
      close(dot(n,n),1,1e-12);assert(dot(n,axis)>sin(rad(discRadius)));
      // In each dimension choose the extreme that minimizes the projection.
      const start=n.reduce((s,b,k)=>s+b*r.bounds[k][b<0?1:0],0);
      const support=Math.hypot(...n.map((b,k)=>b*cloud[k+3]));
      return start-dot(n,cloud)-support;
    });
    close(Math.min(...gaps),r.minMetres,1e-7);
    assert.equal(gaps.indexOf(Math.min(...gaps)),r.boundaryIndex);
    assert(r.minMetres>4.89);
  }
  close(Math.min(...results.map(r=>r.minMetres)),4.89343,.00001);
});

test('The target and the wider plane give different costs for filling the gap',()=>{
  const {sites,expected,cover}=require('./tiles.json');
  close(expected,.20951,.000001);
  assert.equal(Object.keys(sites).length,6);
  for(const r of Object.values(sites)){
    assert(Math.abs(r.clearY/expected-1)<.00022);
    assert(Math.abs(r.prediction-r.base)<.00391);
  }
  close(sites.water.plug,.1553,.00005);close(sites.slot.plug,.2698,.00005);
  close(sites.dense.plug/sites.dense.base,.8324,.0001);
  assert.equal(cover.length,8);
  const first=cover[0];
  assert.deepEqual([first.count,first.base.underHalf,first.plug.underHalf,first.belowHalfOnFilling],[1844,225,1587,1362]);
  for(const t of cover){
    assert(t.clearError<.00002);
    assert(t.drop>.630 && t.drop<.645);
    assert.equal(t.ledge.over99,t.count);
    assert.equal(t.belowHalfOnFilling,t.plug.underHalf-t.base.underHalf);
  }
});

test('The underside shadow moves independently of camera opacity and survives shifting the windows',()=>{
  const {underside:u,rim,upperBlue}=require('./shadow.json').regions;
  for(const sample of [32,96]){
    const {before,after,recovered}=u[sample];
    close(before.opacity,after.opacity,1e-8);
    close((after.withoutRearShadow-after.visibility)/(before.visibility-after.visibility),recovered,1e-6);
    close(recovered,.88,.005);
  }
  close(u.raw.ratio,.567,.0005);close(u.print.before-u.print.after,16.08,.005);
  close(rim.raw.ratio,.976,.0005);close(rim.print.before-rim.print.after,.28,.005);
  assert(u.raw.bounds[1]<.652&&u.raw.bounds[0]>.505);
  for(const k of ['raw','print']){
    assert.equal(u[k].lower,49);assert(u[k].bounds[1]<rim[k].bounds[0]);
    assert(upperBlue[k].bounds.every(r=>Math.abs(r-1)<.0005));
  }
});

test('The far paint contrast reverses with Beam at night, and with processing at dawn',()=>{
  const results=require('./stripes.json');
  for(const [mood,rows] of Object.entries(results)){
    for(const trial of Object.values(rows)){
      const {n,blue,white,contrast,beam,subtract}=trial.bands.far;
      assert.deepEqual(n,[3,3]);
      close((white-blue)/(white+blue),contrast,6e-7);
      const [a,b]=beam;
      close(((white-a)-(blue-b))/((white-a)+(blue-b)),subtract,6e-7);
    }
    if(mood==='day')continue;
    for(const s of ['on','off'])assert.equal(rows['wall-'+s].receipt,require('./beam.json')[mood][s]);
  }
  const far=(h,v,s='on')=>results[h][v+'-'+s].bands.far;
  const w=far('night','wall'),a=far('night','original'),b=far('night','wall','off');
  close(w.beam[0],.01363,.000005);close(w.beam[1],.06992,.000005);
  close(w.subtract,.622,.0005);close(b.contrast,.584,.0005);
  for(const k of ['contrast','print']){
    assert(w[k]<a[k]);assert(b[k]>far('night','original','off')[k]);
  }
  const initial=far('dawn','original'),after=far('dawn','wall');
  assert(after.print>initial.print&&after.contrast<initial.contrast&&after.blocks<initial.blocks);
  const scatter=(g,t)=>(1-g*g)/(1+g*g-2*g*Math.cos(t*Math.PI/180))**1.5;
  close(scatter(.68,17.495637),scatter(.87,17.495637),1e-6);
});

test('A forward ray reflected once inside a bubble is distinct from the critical radius',()=>{
  for(const [n,answer] of [[1.46945,.611],[1.33299,.690]]){
    const t=(1+Math.sqrt(1+8*n*n))/(4*n*n);
    close(t,answer,.0005);
    close(Math.PI+2*Math.asin(t)-4*Math.asin(n*t),0,1e-9);
    assert(t<1/n);
    if(answer===.611)close((1/n-t)*18.75/2*1600/5120,.205,.001);
  }
});

test('White paint drives the improvement in both fourfold daylight pairs',()=>{
  const results=require('./scope.json');
  assert.deepEqual(results.map(f=>f.seed),[1827,3929]);
  for(const [j,{rows,raw,reduced,display}] of results.entries()){
    close(raw.change,[.033474,.033008][j],.000001);
    close(reduced.change,[.010405,.011539][j],.000001);
    assert(raw.change>display && display>reduced.change);
    assert(rows.original.transmission.attenuated>.78);
    assert(rows.original.transmission.blue.remainder>.23);
    for(const [reading,type] of [[raw,'raw'],[reduced,'reduced']]){
      const {white,blue}=rows.original[type],W=rows.wall[type].white,B=rows.wall[type].blue;
      const C=(x,y)=>(x-y)/(x+y);
      for(const [before,after] of [[C(white,blue),reading.before],[C(W,B),reading.after]])close(before,after,1e-6);
      close(reading.white,.5*(C(W,blue)-C(white,blue)+C(W,B)-C(white,B)),1e-6);
      close(reading.blue+reading.white,reading.change,1e-6);
      assert(reading.white>0 && reading.blue<0);
    }
  }
});

test('The eyelet changes mainly behind the metal',()=>{
  const {pixels,results,receipts}=require('../air/reach/shore/eyelet.json');
  assert.equal(pixels.length,208);
  for(const k of ['D','E','F']){
    const folder=k==='D'?'E':k;
    const book=require('../air/reach/shore/'+folder+'/metrics.json');
    assert.equal(receipts[k],book.sets[1827][k].meta.receipt);
  }
  const by={metal:[],background:[],mixed:[]};
  const total=pixels.reduce((a,p)=>a+p.D-p.F,0);
  for(const p of pixels){
    const group=p.front&&p.samples===16?'metal':!p.front&&!p.samples?'background':'mixed';
    by[group].push(p.D-p.F);
  }
  for(const [j,key] of ['metal','background','mixed'].entries()){
    const s=by[key].reduce((a,b)=>a+b,0);
    assert.equal(by[key].length,[90,77,41][j]);
    close(s/total,[.00656,.76389,.22955][j],.00001);
    close(-s/by[key].length,results[key].F.signed,1e-7);
  }
});

test('The daylight drift spreads the lower light across all sixteen measured columns',()=>{
  const {D,F,comparison,context}=require('../air/reach/shore/F/metrics.json').sets[1827];
  const sum=a=>a.reduce((s,n)=>s+n,0);
  function stack({delta,x}){
    const p=delta.map(y=>Math.max(0,y)),area=sum(p);
    assert.equal(p.length,18);
    return {x,low:sum(p.slice(-4))/area,peak:Math.max(...p),row:sum(p.map((v,j)=>v*(418+4*j)))/area};
  }
  const a=D.outer.values.map(stack),b=F.outer.values.map(stack);
  assert.equal(a.length,16);assert.deepEqual(a.map(s=>s.x),b.map(s=>s.x));
  assert(b.every((s,i)=>s.low>a[i].low));
  assert.equal(b.filter((s,i)=>s.row>a[i].row).length,15);
  assert.equal(b.filter((s,i)=>s.peak<a[i].peak).length,15);
  close(sum(b.map((s,i)=>s.row-a[i].row))/16,4.553,.001);
  close(F.outer.area/D.outer.area,1.00288,.00001);
  const {signed,absolute}=comparison.outer;
  close((absolute+signed)/2,.03078,.00001);
  close((absolute-signed)/2,.02852,.00001);
  assert(context.outer.absolute<.000002);
});

test('The water inside the cone still gains more from Beam after removing bright outliers',()=>{
  const results=require('./beam.json');
  const source=require('../air/reach/rays.json').integrals.wall.source;
  for(const [i,t] of ['dawn','night'].entries()){
    const {on,off,pairs,regions,variant}=results[t];
    assert.notEqual(on,off);assert.equal(variant,source);
    assert.deepEqual([regions.waterCore.n,regions.waterOutside.n],[222,205]);
    const a=regions.waterCore,b=regions.waterOutside;
    assert.deepEqual([a.peak.x,a.peak.y],[1378,495]);
    close(a.trims[0].group,pairs.waterCore.group,1e-8);
    assert(a.peak.group/(a.n*a.trims[0].group)>.25);
    for(const [j,test] of a.trims.entries())assert(test.group>b.trims[j].group);
    assert.deepEqual([a.trims[2].remove,b.trims[2].remove],[12,11]);
    close(a.trims[2].group,[.01228,.01231][i],.000005);
    close(b.trims[2].group,[.00157,.00140][i],.000005);
  }
  assert.deepEqual(results.dawn.regions.waterOutside.above[1],{limit:.005,group:31,delta:64});
});

test('The split glass slot changes apparent path length and the cool finish darkens both edge samples',()=>{
  const c=require('../glass/review/measurements.json');
  const a=c['meter4/front.grades-splitf'].near,b=c['meter4/front.grades-meterf'].near;
  assert.deepEqual(a.predicted,b.predicted);
  close(a.meanLengthMm*Math.log(a.measured[2])/Math.log(a.predicted[2]),398,.5);
  close(b.measured[2],.947985,.0000005);close(b.measured[2],b.predicted[2],.00001);
  const [bk,sf,f]=['b0','f0','f'].map(s=>c['grades/front.grades-'+s]);
  close(bk.glare.contrast,.494,.0005);close(sf.glare.contrast,.333,.0005);
  close(f.glare.contrast,sf.glare.contrast,.001);
  close(1-f.iceRGB[2]/sf.iceRGB[2],.0526,.00005);
  const clear=c['light/day.finish-ar'],cool=c['gentle/day.quiet-fine'];
  for(const [k,v] of [['light',.017],['dark',.201]])close(1-cool.raw.edge[k]/clear.raw.edge[k],v,.0005);
  assert.deepEqual([clear.display.blueSeparation,cool.display.blueSeparation],[51,39]);
  close(cool.background.ledge.relativeSD,.50,.005);
});

test('Equal mist transmission along the inlay does not control the enamel or the solar disc',()=>{
  const {solar,samples,integrals,contacts}=require('../air/reach/rays.json');
  assert.match(contacts.hull.material,/inlay/i);
  const {low,high}=integrals.original.hull;
  close(high.probes.hull,low.probes.hull,1e-8);
  assert.equal(low.driftOnly.n,2299);
  close(low.probes.cabin-high.probes.cabin,.0726,5e-5);
  close(low.driftOnly.mean-high.driftOnly.mean,-.03562,5e-6);
  assert(low.maxErrorVsGraph<7e-9);
  const a=solar.firstStrand,b=solar.stripeInner;
  close(Math.hypot(...a.start.map((x,i)=>x-b.start[i])),1.23,.005);
  assert.equal(samples,997);
  for(const [p,n] of [[a,12],[b,449]]){
    assert.equal(p.tests['22.5'].counts.clear,n);close(p.disc.open,n/samples,1e-8);
    assert.equal(p.disc.skyGivenOpen,1);
  }
  const ratio=b.disc.wall[1]/a.disc.wall[1];
  close(ratio,38.64,.005);
  close(ratio*a.disc.open/b.disc.open,1.033,.0005);
});

test('Girdle colour changes the weakest native sites and the typical reduced edge differently',async()=>{
  const {inspect:check,decode,encode}=require('./bevel.cjs');
  for(const x of [0,.025,.05,.6,1])close(encode(decode(x)),x,1e-10);
  const proof=require('./bevel.json');
  assert.deepEqual(await check(),proof);
  assert(inspect('signal',5).archived>=54);
  const wins=(a,k)=>a.filter(r=>['pale','cobalt','base'].every(t=>t===k||r[k].edge>r[t].edge)).length;
  for(const [j,key] of ['day','day2'].entries()){
    const n=proof[key].native;
    for(const k in n)assert.deepEqual([n[k].crossings,n[k].centres],[490,354]);
    for(const [i,t] of ['base','pale','cobalt'].entries()){
      const a=n[t];
      assert.deepEqual([a.weak,a.any,a.all],[[[86,79,38],[70,69,32],[41,38,5]],[[92,88,41],[72,70,36],[46,44,4]]][j][i]);
    }
  }
  const both=[...proof.day.half,...proof.day2.half];
  const standard=both.filter(r=>r.members===2);
  assert.equal(standard.length,16);
  assert.deepEqual([1,2,3,4].map(n=>wins(both.filter(r=>r.members===n),'pale')),[16,16,10,13]);
  close(Math.min(...standard.map(r=>r.pale.edge)),.0799,.00005);
  close(Math.max(...standard.map(r=>Math.max(r.cobalt.edge,r.base.edge))),.0737,.00005);
  assert.equal(wins(proof.night.half.filter(r=>r.members===2),'cobalt'),5);
});

test('The kite preserves the outward budget while common masks and changing neighbours matter',()=>{
  const {pair,edge,power}=require('./kite.json');
  for(const [i,n] of power.prism.entries())close(n,power.kite[i],2e-7);
  close(power.oldRadianceRatio[2],1.0719,.00005);
  assert.equal(pair.added,497);
  const {prism,kite}=pair.results;
  for(const [i,s] of [prism,kite].entries()){
    assert.deepEqual([s.seed,s.samples],[1827,36]);
    assert.deepEqual([s.marks.near.n,s.marks.far.n],[32,38]);
    close(s.marks.near.blue,[.18650,.18776][i],.000005);
    close(s.marks.far.blue,[.09825,.09563][i],.000005);
    assert.deepEqual(s.cuts.stone.n,[335,328]);assert.deepEqual(s.cuts.facet.n,[14,17]);
    close(s.cuts.stone.split,[45.67,57.20][i],.005);close(s.cuts.facet.split,[96.98,92.51][i],.005);
  }
  assert.equal(edge.crossings,490);
  for(const [i,name] of ['turned','screens','diagnostic'].entries()){
    const receipt=require('./'+name+'.json').find(row=>row.tag==='day');
    const shot=edge.results[receipt.run];
    assert.equal(shot.receipt,receipt.receipt);
    close(shot.median,[42.74,32.40,31.64][i],.005);
    assert.equal(shot.weak,[32,81,86][i]);
  }
  assert.deepEqual(edge.shifts.map(r=>r.n),[354,361]);
  close(edge.shifts[1].median,27.33,.005);
  close(edge.mixed.oldCentreNewNeighbour.median,32.16,.005);
});

test('The six traced switch pairs agree and turning off the other lamps alters the subtraction',()=>{
  const {frames,pairs,circuits}=require('../signal/globe/readings.json');
  assert.equal(Object.keys(pairs).length,6);
  for(const [site,n,retained] of [['near',153,.947],['far',150,.951]]){
    for(const [name,p] of Object.entries(pairs)){
      assert.equal(frames[name].regions[site].n,n);
      const r=p.regions[site];
      assert.equal(r.positiveFraction,1);
      const blue=name=>frames[name].regions[site].combined[2];
      close(blue(name)-blue(name.replace('-on-','-off-')),r.delta[2],2e-7);
      close(r.delta[2],r.star[2],.0005);
    }
    const sum=cut=>[1,2].reduce((s,i)=>s+pairs['night-'+cut+'-on-'+i].regions[site].delta[2],0);
    close(sum('prism')/sum('old'),retained,.0005);
  }
  const exposures=[circuits['night-old-off-1-dark'],circuits['night-old-on-1-alone'],
      frames['night-old-off-1'],frames['night-old-on-1']];
  assert.deepEqual(exposures.map(e=>Object.values(e.mode).filter(Boolean).length),[0,1,7,8]);
  for(const f of exposures){
    assert.equal(f.samples,36);assert.equal(f.seed,1827);
    assert.deepEqual(f.box,[168,88,576,576]);
  }
  const gains=channel=>{
    const [a,b,c,d]=exposures.map(f=>f.regions.far[channel][2]);
    return [b-a,d-c];
  };
  const [alone,withLamps]=gains('combined');
  const [a,b]=gains('natural');
  close(alone,.11723,.000005); close(withLamps,.10022,.000005);
  close(a,.01699,.000005); close(b,0,2e-7);
  close(alone-a,withLamps-b,.00003);
  const [s,t]=gains('star');
  close(s,t,.00032);
  close(circuits['night-old-on-1-slate'].regions.warm.combined[0]/
    frames['night-old-on-1'].regions.warm.combined[0],.835,.0005);
});

test('The fitted cut retains a larger blue gain on the nearer witness',()=>{
  const {results}=require('./witnesses.json');
  const base=require('./harbour.json')[0].sourceSet;
  const hashes=new Set();
  for(const v of results){
    assert.equal(v.host,base);
    hashes.add(v.on);hashes.add(v.off);
    assert.equal(v.samples,36);
    assert.equal(v.seed,v.caseId.endsWith('-1')?1827:7643);
    const {near,far,blank}=v.probes;
    assert.equal(near[1].count,88);assert.equal(far[1].count,88);
    for(let i=0;i<3;i++){
      assert(near[i].changeB>far[i].changeB*1.7);
      assert(Math.abs(blank[i].changeB)<.00001);
      for(const p of [near,far])close(p[i].changeB,p[i].groupB,.003);
    }
  }
  assert.equal(hashes.size,2*results.length);
  assert.equal(results.length,6);
  for(const [k,low,high] of [['near',.0492,.0600],['far',.00031,.0641]]){
    const drops=[1,2].flatMap(take=>{
      const sample=cut=>results.find(r=>r.caseId==='night-'+cut+'-'+take).probes[k];
      const a=sample('old'),b=sample('prism');
      return a.map((v,i)=>1-b[i].changeB/v.changeB);
    });
    close(Math.min(...drops),low,.0001);
    close(Math.max(...drops),high,.0001);
  }
  for(const [mood,changes] of [['night',[.052,.044]],['dawn',[.063,.078]]]){
    const get=cut=>results.find(r=>r.caseId===mood+'-'+cut+'-1').probes;
    for(const [i,k] of ['near','far'].entries())
      close(1-get('prism')[k][1].changeB/get('old')[k][1].changeB,changes[i],.0006);
  }
});

test('Crossed recovery distinguishes a signed residual from cancellation',()=>{
  const {fresnel,summary}=require('./glare.cjs');
  const n=1.333,a=fresnel(77,n),b=fresnel(0,n);
  close(a.s,.36418,.0001);close(a.p,.15167,.0001);
  close(b.s,b.p,1e-10);
  close(fresnel(Math.atan(n)*180/Math.PI,n).p,0,1e-12);
  const rec=summary([0,1],[[1,1],[1,.5],[1.5,1]]);
  assert.equal(rec.signedRecovery,0);
  assert.equal(rec.absoluteRecovery,.25);
});

test('The weighted crest drop is below target with either fixed weight set',()=>{
  const {movement}=require('./banks.cjs'),{inner,outer,variants}=require('./banks.json');
  assert.notEqual(variants[0],variants[1]);
  for(const [side,shift] of [[inner,-4.1291],[outer,10.3211]]){
    const v=movement(side.C,side.D);
    close(v.change,shift,.001);
    close(v.change,v.position+v.weight,1e-8);
  }
  assert(outer.oldWeights<15 && outer.newWeights<15);
  assert.deepEqual(outer.C.map(t=>t.y),[445,445,445,445,451,457]);
  assert.deepEqual(outer.D.map(t=>t.y),[439,463,469,463,463,463]);
});

test('A quarter-degree change reverses the order, while a near tie depends on the sampled margin',()=>{
  const {margins,results}=require('./bearings.json');
  assert.deepEqual(margins,[0,.026,.052,.078,.104]);
  assert.equal(results.length,6);
  assert.equal(results[0].raw,require('./incident.json').dawnCheck.raw);
  const expected=[[22.5,8.2,1.220],[21,8.2,.905],[21.75,6.35,1.061],
    [22,6.35,.951],[21,6.8,1.007],[18.5,5.6,.859]];
  for(const [i,s] of results.entries()){
    const [a,e,r]=expected[i];
    assert.deepEqual([s.azimuth,s.elevation],[a,e]);
    assert.equal(s.ratio.length,margins.length);
    close(s.ratio[2],r,.0005);
    close(s.fourth.mean/s.third.mean,s.ratio[2],1e-6);
    for(const entry of [s.third,s.fourth])assert(entry.open>=entry.air&&entry.air>=entry.wet);
    if(i===4)assert(s.ratio[0]<1 && s.ratio[2]>1);
    else assert(s.ratio.every(v=>(v>1)===(r>1)));
  }
  close(results[0].third.dark,.65,.005);close(results[0].fourth.dark,.61,.005);
});

test('Finer dawn checks keep the same sign at 52 mm and identify the same border sensitivity',()=>{
  const base=require('./bearings.json'), fine=require('./bearing-repeat.json');
  assert.deepEqual(fine.margins,base.margins);
  for(const name of ['2100-820','2100-680','1850-560']){
    const a=base.results.find(r=>r.file.endsWith(name));
    const b=fine.results.find(r=>r.file.endsWith(name));
    assert.deepEqual(b.ratio.map(v=>v>1),a.ratio.map(v=>v>1));
    assert.notEqual(a.raw,b.raw);
    assert(b.horizon.rays>1500000);
    assert(b.horizon.blockedUnresolved<=1);
    assert(b.horizon.upperDeltaY<.000012);
    assert(b.horizon.upperDeltaY<Math.abs(b.fourth.mean-b.third.mean));
  }
});

test('The deepest step receives more direct light in the first dawn geometry',()=>{
  const results=require('./incident.json');
  const ratio=(row,key='incident')=>row.steps[3][key]/row.steps[2][key];
  assert.equal(Object.keys(results).length,8);
  for(const [id,r] of Object.entries(results)){
    assert.equal(r.steps.length,4);
    for(const entry of r.steps){
      close(r.Y0*entry.means[4],entry.incident,2e-6);
      close(entry.means[0]-entry.losses.reduce((s,v)=>s+v,0),entry.means[4],1e-6);
      assert(entry.losses.every(v=>v>=-1e-7));
    }
    const reversed=['flat','dawn','dawnCheck','higher'].includes(id);
    for(const k of ['incident','full'])assert.equal(ratio(r,k)>1,reversed);
  }
  close(ratio(results.dawn),1.1994,.0001);
  close(ratio(results.dawn,'full'),1.1824,.0001);
  close(ratio(results.empty),.8624,.0001);
  assert.equal(results.empty.seed,results.flat.seed);
  assert.equal(results.dawnCheck.seed,results.flat.seed);
  assert.equal(results.dawnCheck.sub,results.flat.sub);
});

test('The camera filter comparison separates a mean reversal from a change at the stone',()=>{
  const {setup,regions,comparisons}=require('./glare.json');
  assert(setup.cameraOnly);
  assert.equal(setup.compensationStops,1);
  const better=v=>v[1]>v[0]&&v[0]>v[2];
  const pairs=Object.values(comparisons);
  assert.equal(pairs.length,8);
  assert(pairs.every(v=>better(v.byMedian)&&better(v.print)));
  assert.equal(pairs.filter(v=>better(v.bySharedCut)).length,6);
  assert(!better(comparisons.band4.byMean));
  for(const [i,v] of [12.10,14.68,9.95].entries())close(comparisons.band4.print[i],v,.005);
  for(const key of ['dock','rod'])assert(regions[key].all.absoluteRecovery<1e-7);
  close(regions.glint.all.signedRecovery,.0071,.00005);
  close(regions.glint.all.absoluteRecovery,.1878,.00005);
  close(regions.stone4.all.signedRecovery,.1091,.00005);
  close(regions.stone4.all.absoluteRecovery,.2462,.00005);
  for(const key of ['stone1','stone2','stone3','stone4'])assert(regions[key].flat.p>.15&&regions[key].flat.p<.27);
});

test('The Pilot group accounts for the fall in frame mean on the eighth night',()=>{
  const [a,b]=['turned','screens'].map(name=>require('./'+name+'.json').find(v=>v.tag==='night'));
  const other=g=>Object.entries(g.meanY).reduce((s,[key,v])=>s+(['Natural','Pilot'].includes(key)?0:v),0);
  assert(Math.abs(other(a)-other(b))<.00001);
  close(a.meanY.Pilot-b.meanY.Pilot,.00344,.00001);
  const receipts=require('./screens.json');
  assert.equal(receipts.find(v=>v.tag==='day-test').status,'assembly only');
  const day=receipts.find(v=>v.tag==='day');
  assert.equal(new Set(receipts.map(v=>v.sourceSet)).size,1);
  assert.equal(Object.keys(day.meanY).length,9);
  for(const [key,value] of Object.entries(day.meanY))if(key!=='Natural')assert.equal(value,0);
});

test('A wider panel reaches the filled bore more readily than the gas space',()=>{
  const stored=require('./bore.json'),model=require('./bore.cjs');
  assert(stored.maxDrift<.00004);
  const a=model.sweep(2000);
  for(const [key,p] of Object.entries(stored.views)){
    for(const level of ['liquid','gas']){
      const current=a[key][level],expected=p[level];
      for(const field of ['firstPass','coverage'])for(const [k,v] of current[field].entries()){
        close(v,expected[field][k],.001);
        assert(current.firstPass[k]<=current.coverage[k]);
      }
    }
    const [x,y,R,r]=stored.tubes[key.split(' ')[0]];
    close(p.gas.internalReflection,1-r/R,.0001);
    assert.equal(p.liquid.internalReflection,0);
    assert(p.gas.coverage[3]<p.liquid.coverage[3]);
  }
  for(const side of ['+30','-30']){
    const {liquid}=stored.views['aqua '+side];
    assert(liquid.coverage[1]>liquid.coverage[2]);
    assert.equal(liquid.coverage[3],1);
  }
  close(stored.views['aqua -30'].gas.firstPass[3],.508,.0005);
});

test('The dense sleeve misses lightness at night and chroma at dawn',()=>{
  const results=require('./sleeves.json');
  const shots={...require('../fluids/host-measurements.json').frames,
    ...require('../fluids/depth-measurements.json'),...require('../fluids/light-measurements.json')};
  assert.equal(Object.keys(results).length,8);
  for(const [id,d] of Object.entries(results)){
    assert.equal(d.png,shots[id].png);
    for(const k of ['Oil','Aqua']){
      const r=d[k],m=shots[id].meter[k];
      assert(m.distinct);close(r.held/r.n,m.colourFraction,1e-7);
      assert.equal(r.byL[20],r.held);
      const n=Object.values(r.byL);
      assert(n.every((v,i)=>!i||n[i-1]>=v));
    }
  }
  const s=results['night-left-sleeve'],l=results['night-left-light'],d=results['dawn-front-sleeve'];
  for(const [k,held,level,relaxed,expected] of [['Oil',16,55,25,71],['Aqua',24,22,32,47]]){
    assert.equal(s[k].held,held);assert.equal(s[k].rejected.hue,0);
    assert.equal(s[k].sole.level,level);assert.equal(s[k].byL[15],relaxed);
    assert(Object.values(l[k].byL).every(n=>n===expected));
  }
  assert.equal(d.Aqua.n-d.Aqua.held,16);assert.equal(d.Aqua.sole.chroma,16);
});

test('Day and dawn gauge sweeps keep the resolution effect',()=>{
  const {results,grid}=require('./registration-light.json');
  assert.equal(Object.keys(results).length,12);
  for(const tag of ['dawn-left','dawn-front','dawn-right','day-front','day-left','day-right']){
    const arc=results[tag+'-arc'],stock=results[tag+'-stock'];
    assert.equal(arc[1600].eachSide[6],grid**2);
    assert(arc[1024].mean>stock[1024].mean+3);
  }
  const host=require('../fluids/host-measurements.json');
  const complete={...results,...require('./registration.json').results};
  assert.equal(Object.keys(host.frames).length,18);
  for(const [tag,r] of Object.entries(host.frames)){
    assert.equal(r.png,complete[tag].png);
    for(const w of [1024,1600])assert.equal(r.meter['gate'+w].passed,complete[tag][w].aligned);
  }
  assert(host.frames['day-front-arc'].meter.Aqua.wetY<host.frames['day-front-stock'].meter.Aqua.wetY);
  for(const [n,v,c] of [['dawn-left-arc',0,3473],['day-front-arc',6,2427],['day-left-arc',2,4027]]){
    assert.equal(results[n][1024].aligned,v);
    assert.equal(results[n][1024].histogram[6],c);
  }
});

test('Flat limits and the change in short-wave spread depend on sun and depth',()=>{
  const {day,dawn,receipts}=require('./ripples.json');
  assert.equal(Object.keys(receipts).length,9);
  for(const s of [day,dawn]) {
    assert.equal(s.levels.length,4);
    s.levels.forEach(v=>{
      close(v.flatMean,s.flatLimit,.000024);
      assert(v.corr>.95);
    });
  }
  assert(day.levels.every(v=>v.fineRms>v.broadRms));
  assert(dawn.levels[3].fineRms<dawn.levels[3].broadRms);
  close(dawn.levels[3].meanAbs,.0835,.00005);
  const c=require('./crests.json');
  assert(c.day.maxDirectionalSlope<c.day.minimumSunSlope);
  close(c.disc12.pooled,.03527,.00001);
  close(c.centre.pooled,c.coarse.pooled,.000001);
  close(c.disc6.pooled,c.disc12.pooled,.00002);
  assert(c.upper.pooled<c.centre.pooled && c.centre.pooled<c.lower.pooled);
  assert.deepEqual(c.steps_m,dawn.levels.map(q=>q.depth));
  const quiet=require('./maps-r7-dawn-quiet.json'),lee=require('./maps-r8-dawn-lee.json');
  assert.deepEqual(quiet.stairs,lee.stairs);
  for(const sample of [quiet,lee]){
    assert.equal(sample.skew,.18);
    assert.equal(sample.amplitudes,26);
    assert(sample.day.maxDirectionalSlope<sample.day.minimumSunSlope);
    close(sample.centre.pooled,sample.coarse.pooled,.00005);
  }
  close(quiet.disc6.pooled,.00171,.000005);
  close(lee.disc6.pooled,.00471,.000005);
});

test('365 nm wall transmission distinguishes coating substitution from absorption',()=>{
  const {cases:c,n,internal16}=pythonResults('../signal/globe/uv.py');
  close(c.bare.forward16,internal16*(1-((n-1)/(n+1))**2)**2,.000001);
  close(c.fit.forward16-c.bare.forward16,.0062,.00005);
  close(c.design.forward16-c.fitLossless.forward16,.006,.00005);
  close(c.fitLossless.forward16-c.fit.forward16,.0028,.00005);
});

test('Host bearing, finite-disc counterexample, refraction and sensitivity',()=>{
  const {sun,shift1600_px,ivory,storedFractionAt60s}=pythonResults('transfer.py');
  const [standalone,host]=sun;
  assert.deepEqual([standalone.bearing,host.bearing],[25,22.5]);
  for(const view of ['eye','mirror']) {
    assert(host[view+'Centre'][0]>1);
    assert(host[view+'Probe'][0]<1 && host[view+'Probe'][1]===12);
  }
  assert(host.probeOffset_deg<host.sunRadius_deg);
  close(shift1600_px[0],-74.26,.01);
  close(shift1600_px[1],-4.32,.01);
  close(ivory[0].errorIfBareRay_mm,.97,.01);
  close(ivory[1].errorIfBareRay_mm,1.53,.01);
  close(storedFractionAt60s['0.8'],.06211,.00001);
  close(storedFractionAt60s['0.5'],.15525,.00001);
});
