'use strict';
// A field comparison owns one camera and a list of compatible exposures.
// Each one can be opened from the corresponding component study.
const assert=require('node:assert/strict');
const fs=require('node:fs'),path=require('node:path');
const {digest}=require('./layers.cjs');
const data=(dir,file)=>JSON.parse(fs.readFileSync(path.join(dir,file+'.json'),'utf8'));
const held=['view','camera','device','version','size','samples','exposure','volumeBounces','clampIndirect',
  'natural','lights','fit','fittings','craft'];

function validate(root,pair){
  const dir=path.join(root,pair.folder);
  const records=pair.controls.map(key=>{
    const report=data(dir,key),file=key+'.png';
    assert.equal(report.files[file],digest(fs.readFileSync(path.join(dir,file))),file);
    return report;
  });
  const first=records[0];
  for(const record of records.slice(1)){
    for(const k of [...held,'source'])assert.deepEqual(record[k],first[k],k);
  }
  assert.equal(pair.labels.length,records.length);
  for(const [label,a,b] of pair.matches){
    assert(records[a]&&records[b]&&a!==b,label);
  }
  return records;
}

function locker(root,measurement){
  const pair={folder:'hatch-3',controls:['dawn-closed','dawn-field'],
    labels:['Louvre closed','Louvre open'],title:'Inside the hoist',study:'dust',
    caption:'The same cotton fibres hang in the same positions. A bronze shutter moves 64 mm across the sunlight.',
    notes:'LOCKER.md',matches:[['Shutter','0','1']]};
  if(measurement){
    const csv=fs.readFileSync(path.join(root,pair.folder,'fibres.csv'),'utf8').trim().split(/\r?\n/);
    const names=csv.shift().split(',');
    assert.equal(names.join(','),'id,x,y,area,sun,samples,open,closed,repeat');
    pair.locations=csv.map(line=>Object.fromEntries(line.split(',').map((item,i)=>
      [names[i],names[i]==='sun'?item==='true':Number(item)]))).filter(p=>p.sun);
    const {threshold,direct}=measurement.disks;
    assert.equal(pair.locations.length,direct.n);
    assert.equal(pair.locations.filter(p=>Math.min(p.open,p.repeat)>threshold).length,direct.both);
    assert.equal(pair.locations.filter(p=>p.closed>threshold).length,direct.shut);
    assert.deepEqual(pair.locations.find(p=>p.id===203),measurement.disks.strongest);
    assert(pair.locations.every(p=>Number.isFinite(p.x+p.y+p.area+p.samples+p.open+p.closed+p.repeat)));
    assert(pair.locations.find(p=>p.id===132).area<.21);
    pair.controls.push('dawn-air','dawn-closed-air','dawn-control','dawn-closed-clear','dawn-repeat','dawn-repeat-air');
    pair.labels.push('Suspension only · open','Suspension only · closed','Clear air · open','Clear air · closed',
      'Second seed · fibres','Second seed · suspension');
    pair.matches.push(['Suspension','4','2'],['Shaded air','5','3'],['Fibres','2','1'],
      ['Shaded fibres','3','0'],['Second seed','7','6'],['Repeatability','1','6'],['Empty hatch','5','4']);
  }
  const records=validate(root,pair);
  for(const [i,r] of records.entries()){
    if(measurement)assert.deepEqual(measurement.frames[pair.controls[i].slice(5)].files,r.files);
    assert.equal(r.view,'hatch');
  }
  return pair;
}

const sources=[
  {title:'Irradiance under waves',use:'Hieronymi and Macke study how wave slope and depth affect a field of sunlight.',
    url:'https://os.copernicus.org/articles/8/455/2012/os-8-455-2012.html'},
  {title:'Reflection and transmission',use:'Check the refracted direction and the Fresnel power at a dielectric surface.',
    url:'https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission'},
  {title:'Projected footprints',use:'Figures 3 to 6 show how projected light samples form a continuous pattern on a receiver.',
    url:'https://developer.nvidia.com/blog/generating-ray-traced-caustic-effects-in-unreal-engine-4-part-2/'}
];
function shallows(root){
  const folder='tidal-1',dir=path.join(root,folder);
  const {measured,tags}=data(dir,'day-focus-meter');
  const pair={tag:'shallows',folder,controls:['day-ripple','day-focus','day-base'],
    labels:['Short waves','Waves with focusing','Original water'],title:'A net of sunlight',study:'water',
    matches:[['Focusing','0','1'],['Short waves','2','0']],
    caption:'Keep the waves still in time. Trace where small patches of water concentrate daylight on the stone.',
    look:'Start on the broad slab at the right. Slide across the pale web, then look above the steps at the glints in open water.',
    held:'Same camera, day sky, four steps, water tint and sunlight. The focusing pair shares the same eight short waves and five longer ones. Each exposure uses 48 samples at 896 × 504, seed 1827.',
    limit:'A calculated pattern modulates direct sunlight. The renderer still uses a straight path for loss and shadow. The measuring areas predict the treads through a flat water surface. Ripples can shift their outlines.',
    next:'Repeat the wave and camera samples independently. Test how much of the pattern survives the view from the dock.',
    notes:'FOCUSING.md',sources};
  const rows=validate(root,pair);
  assert.deepEqual(tags,pair.controls.slice(0,2));
  assert.equal(rows[0].view,'shelf');
  assert.equal(rows[0].samples,48);
  for(const row of rows)assert.equal(row.seed,1827);
  assert.deepEqual(rows[0].parts.focusing.harmonics,rows[1].parts.focusing.harmonics);
  assert.equal(rows[0].parts.focusing.mode,'ripple');
  assert.equal(rows[1].parts.focusing.mode,'focus');
  assert(!rows[2].parts.focusing);
  assert(rows.every(r=>Object.values(r.lights).every(on=>!on)));
  const delta=measured.map(x=>Object.values(x.data)[0].display.absolute.mean);
  const i=delta.indexOf(Math.max(...delta));
  assert.equal(i,1);
  pair.result='The second step changed most. Across '+measured[i].n.toLocaleString('en-US')+
    ' pixels the mean absolute change was '+delta[i].toFixed(2)+
    ' display levels out of 255. In open water it was '+delta[4].toFixed(2)+'.';
  pair.meters=measured.map(({name,depth,n},i)=>({name,depth,n,meanAbsolute:delta[i]}));
  return pair;
}

// Preserve each exact input pixel of a measuring patch as horizontal runs.
// The outline is independent of the magnification and of the A/B divider.
function patches(record,meter) {
  const {masks}=require('./mosaic.cjs');
  const {rows}=masks(record),[width,height]=record.size;
  assert.equal(rows.length,meter.measured.length);
  return rows.map(({depth,indices},j)=>{
    const score=meter.measured[j];
    assert.equal(indices.length,score.n);
    assert.equal(depth,score.depth);
    let count=0,x=0,y=0;
    const runs=[];
    for(const i of indices){
      const u=i%width,v=Math.floor(i/width),last=runs.at(-1);
      assert(v>=0&&v<height);
      if(last&&last[1]===v&&last[0]+last[2]===u)last[2]++;
      else runs.push([u,v,1]);
      x+=u+.5;y+=v+.5;count++;
    }
    const label=depth===null?'Open water':depth.toFixed(2)+' m';
    const pairs=Object.values(score.data).map(d=>({
      codes:d.display.absolute.mean,raw:d.pixels.absolute.mean,signed:d.display.difference.mean
    }));
    return {runs,x:Math.round(x/count),y:Math.round(y/count),label,depth,count,pairs,
      repeat:score.repeats?.display?.deltaCorrelation,rawRepeat:score.repeats?.pixels?.deltaCorrelation};
  });
}

function patterns(root){
  const folder='tidal-2',meter=data(path.join(root,folder),'day-focus-meter');
  const pair={tag:'patterns',folder,controls:['day-ripple','day-focus','day-repeat-ripple','day-repeat'],
    labels:['Surface · first','Focusing · first','Surface · repeat','Focusing · repeat'],
    title:'Does the pattern survive another sample?',short:'Two traces of the same sunlight',
    series:'Sheltered steps · Day',study:'water',secondary:true,
    matches:[['First seed','0','1'],['Second seed','2','3'],['Surface repeat','0','2'],['Focusing repeat','1','3']],
    caption:'Hold the water still. Add the calculated light to the submerged stone. Repeat both exposures with fresh samples of the sky, water and camera rays.',
    held:'Each pair uses the same 21 short waves and five longer ones. An 80-sample view at 1152 × 648, the sheltered shelf and the same daylight, with all eight circuits off. Rendering seeds 1827 and 948. Light map seeds 609 and 907.',
    look:'Check the pale web in front of the second blue stripe. Look at the open-water rectangle to see how little the focusing switch changes there.',
    limit:'The linear maps redistribute direct light on horizontal planes. A separate approximation determines shadow and path length. Surface reflections can still overwhelm a dark mark. The outlines use flat refraction.',
    next:'Try gentler waves. Look again from the landing, where a different part of the sky reflects into the eye.',
    notes:'FOCUSING.md',sources};
  const rows=validate(root,pair);
  assert.deepEqual(pair.controls,meter.tags);
  assert.deepEqual(meter.seeds,[1827,1827,948,948]);
  assert.deepEqual(rows[0].size,[1152,648]);
  assert.equal(rows[0].samples,80);
  assert.equal(rows[0].view,'shelf');
  assert.equal(rows[0].fit.water,'shoal');
  for(const [i,row] of rows.entries()){
    const s=row.parts.focusing;
    assert.equal(row.seed,meter.seeds[i]);
    assert.deepEqual(s.harmonics,rows[0].parts.focusing.harmonics);
    assert.equal(s.harmonics.length,26);
    assert.equal(s.spectrum,'inlet');
    assert.equal(s.mode,i%2?'focus':'ripple');
    if(i%2)assert.equal(s.measure.seed,i===1?609:907);
    assert(Object.values(row.lights).every(on=>!on));
    for(const [file,hash] of Object.entries(row.files)){
      assert.equal(hash,digest(fs.readFileSync(path.join(root,folder,file))),file);
    }
  }
  pair.zones=patches(rows[0],meter);
  const c=pair.zones.slice(0,4).map(row=>row.repeat);
  const remote=pair.zones[4].pairs[0].codes;
  assert(Math.min(...c)>.93&&remote<.04);
  pair.result='Across the four measuring areas the two changes agree closely. Correlations range from '+
    Math.min(...c).toFixed(3)+' to '+Math.max(...c).toFixed(3)+
    '. The second step changes by '+pair.zones[1].pairs[0].codes.toFixed(2)+
    ' display levels on average, against '+remote.toFixed(2)+' in open water.';
  const columns=[];
  for(const index of [0,1])for(const axis of ['a','b']){
    columns.push(meter.measured.map(m=>Object.values(m.data)[index].display[axis].mean.toFixed(2)));
  }
  pair.readings={title:'Mean brightness in the print',rows:pair.zones.map(r=>r.label),columns,
    note:'Weighted brightness on a 0 to 255 scale. Dark and light filaments partly cancel in these averages. Select a measuring area to see the absolute change and repeat agreement.'};
  return pair;
}
function routes(root){
  const traces=require('./traces.cjs');
  const {rows,dir}=traces.checks(root);
  const items=data(dir,'traces'),labels=[],controls=[],matches=[];
  assert.equal(items.length,rows.length*2);
  for(const [index,row] of rows.entries()){
    for(const [j,kind] of traces.turns.entries()){
      const m=items[index*2+j];
      assert.equal(m.raw,row.raw);
      assert.equal(m.meta,row.meta);
      assert.equal(m.input,row.file);
      assert.equal(m.file,row.file+'-'+kind.toLowerCase());
      assert.equal(m.sha,digest(fs.readFileSync(path.join(dir,m.file+'.png'))));
      assert.deepEqual(m.stats,traces.stats(row.rec,j===1));
      controls.push(m.file);labels.push(row.name+' · '+kind.toLowerCase());
    }
    matches.push([row.name,String(index*2),String(index*2+1)]);
  }
  matches.push(['Both dawns','1','7'],['Rising sun','1','3']);
  const columns=items.map(m=>m.stats.map(z=>z.label));
  assert.deepEqual(columns[1],['18.91%','12.20%','11.46%','13.87%']);
  assert.deepEqual(columns[7],['18.80%','12.22%','11.07%','13.41%']);
  const counts=items.map(m=>m.stats.map(z=>z.visible.toLocaleString('en-US')+' / '+z.n.toLocaleString('en-US')));
  return {tag:'routes',folder:'steps-1',labels,controls,matches,
    title:'Can the sun see past the step above?',short:'Where a bent ray can reach',
    series:'Survey from above · Solar and lunar paths',study:'water',secondary:true,
    caption:'Follow a ray from stone to sky. Let it run straight, then bend it at a flat surface. Check which paths clear the higher steps, the railings and the gate.',
    held:'Each pair uses identical points, source directions and solid geometry. The first dawn and day use 13 directions per point. Night uses 7 across the wider moon. The dawn repeat uses 17 and a fresh, denser grid.',
    look:'In the plan at left, cream marks a clear route to the whole disc. Blue means the harbour blocks the direct path. Dark gaps show places without a usable sample. The section at right gives the ideal length at 35 cm depth.',
    result:'At dawn the second tread has 1,637 clear paths out of 60,086 when traced straight. Bending the rays gives 7,330. Only 598 paths clear both ways. With fresh samples the refracted share changes from 12.20% to 12.22%.',
    limit:'Visibility alone cannot predict brightness. The survey ignores wave slopes, partial transmission through solids and losses in water, spray, air and cloud. A straight shadow with corrected colour still misses many paths.',
    next:'Test crests, refraction and extinction together. Compare the predicted pattern against a measurement from the quay.',
    readings:{title:'Unobstructed directions by depth',
      rows:['0.14 m','0.35 m','0.61 m','0.93 m','Paths at 0.14 m','Paths at 0.35 m','Paths at 0.61 m','Paths at 0.93 m'],
      columns:columns.map((col,i)=>[...col,...counts[i]]),
      note:'Clear paths divided by all tested directions at valid sites. A point on a joint, bevel, leaf or stone outside the horizontal face is omitted. Each reported percentage describes its own panel.'},
    notes:'FOCUSING.md#which-rays-reach-the-sun',sources:[sources[1],sources[0]]};
}
function length(root){
  const folder='tidal-3',place=path.join(root,folder);
  const modes=['ripple','short','chord','focus'];
  const pair={tag:'length',folder,controls:modes.map(m=>'dawn-'+m),
    labels:['Straight','Shorter','Shorter + focus','Wide focus'],
    title:'Can a shorter water path bring back a shadowed step?',short:'Length under water',
    series:'Sheltered steps · Dawn',study:'water',secondary:true,
    matches:[['Change the loss','0','1'],['Add focusing','1','2'],['Wide focus only','0','3'],['Both changes','0','2']],
    caption:'The rising sun is almost level with the sea. Bending the light shortens its trip through the water. Start by accounting for that change in loss alone.',
    held:'A camera above the flight, turned stonework, the same quiet waves and a 22.5° bearing. Four renders at 896 × 504 with 56 samples, seed 1827. Identical lights, surface reflections and refraction on the camera side.',
    look:'Watch the shallow stone just above the first stripe. Switch to the fourth step. It has the longest underwater path and barely changes.',
    limit:'Every treatment still tests obstruction along a straight shadow ray. The shorter path changes attenuation close to the horizontal stone. Wide focus uses the original attenuation and extends the pattern beyond that narrow band.',
    next:'Follow the routes from the second tread to the sky. A missed path stays dark even when given perfect transmission.',
    notes:'FOCUSING.md',sources};
  const shots=validate(root,pair);
  const ref=shots[0];
  assert.deepEqual(ref.size,[896,504]);
  assert.equal(ref.samples,56);
  assert.equal(ref.view,'shelf');
  assert.equal(ref.fit.water,'turned');
  const cols=[],changes=[];
  for(const [i,row] of shots.entries()){
    const s=row.parts.focusing;
    assert.equal(row.seed,1827);
    assert.deepEqual(s.harmonics,ref.parts.focusing.harmonics);
    assert.equal(s.spectrum,'quiet');
    assert.equal(s.mode,modes[i]);
    assert.equal(!!s.shortLeg,i===1||i===2);
    assert.equal(s.newLights,0);
    if(i>1)assert.equal(s.measure.seed,609);
    for(const k of Object.keys(ref.parts))if(k!=='focusing')assert.deepEqual(row.parts[k],ref.parts[k],k);
    const file=pair.controls[i]+'.exr';
    assert.equal(row.files[file],digest(fs.readFileSync(path.join(place,file))),file);
    if(!i)continue;
    const meter=data(place,pair.controls[i]+'-meter');
    assert.deepEqual(meter.tags,pair.controls.slice(i-1,i+1));
    assert.deepEqual(meter.seeds,[1827,1827]);
    const values=meter.measured.map(m=>Object.values(m.data)[0]);
    const baseline=values.map(v=>v.pixels.a.mean.toFixed(5));
    if(i===1)cols.push(baseline);
    else assert.deepEqual(baseline,cols.at(-1));
    cols.push(values.map(v=>v.pixels.b.mean.toFixed(5)));
    changes.push(values.map(v=>v.display.absolute.mean));
  }
  const [a,b]=changes;
  assert(a[0]>.4&&a[0]<.5&&b[0]>1&&b[0]<1.1);
  assert([a,b].every(v=>v[2]<.005&&v[3]<.005&&v[4]<.011));
  pair.result='Shortening the path changes the first stone by '+a[0].toFixed(2)+
    ' display levels on average. Adding focusing changes it by '+b[0].toFixed(2)+
    '. Both changes fall below 0.005 levels on the two deepest stones. The obstruction test still excludes most of the sun.';
  pair.readings={title:'Mean scene-linear luminance',rows:['14 cm','35 cm','61 cm','93 cm','Open water'],columns:cols,
    note:'Fixed areas estimated through a flat surface. The patch in open water includes a reflection of the sun. Its mean exceeds one. Averages can hide opposite changes in nearby pixels.'};
  return pair;
}

function direct(root){
  const folder='sunbed-1',dir=path.join(root,folder);
  const solver=require('./direct.cjs');
  const {index,compare}=data(dir,'direct');
  const labels=[],controls=[],columns=[];
  for(const name of ['dawn','day','night','flat','empty','dawnCheck','dayCheck','higher']){
    const entry=index[name];
    assert.equal(entry.file,solver.series[name]);
    const sample=solver.load(dir,entry.file);
    assert.equal(sample.meta,entry.meta);assert.equal(sample.raw,entry.raw);
    const record=data(path.join(root,'model-7c'),sample.rec.hour);
    assert.deepEqual(entry.tests,solver.verify(sample,record).tests);
  }
  for(const name of ['dawnCheck','dayCheck'])for(const cell of compare[name]){
    assert(cell.r>.97&&Math.abs(cell.delta)<.0011);
  }
  for(const [name,stage,label] of [
    ['dawn',4,'Dawn · At the tiles'],['day',4,'Day · At the tiles'],
    ['dawn',0,'Dawn · Surface alone'],['dawn',1,'Dawn · Clear crests'],
    ['dawn',2,'Dawn · Through the gate'],['dawn',3,'Dawn · Past the stone'],
    ['day',2,'Day · Through the gate'],['day',3,'Day · Past the stone'],
    ['night',4,'Night · At the tiles'],['flat',4,'Dawn · Flat surface']]){
    const entry=index[name],{name:image,sha}=entry.plates[stage];
    assert.equal(sha,digest(fs.readFileSync(path.join(dir,image))));
    const rec=data(dir,entry.file),v=entry.tests.map(t=>t.means[stage]);
    const source=rec.verticalIrradianceY;
    labels.push(label);controls.push(image.slice(0,-4));
    columns.push([...v.map(f=>(100*f).toFixed(2)+'%'),source.toFixed(4),
      ...v.map(f=>(source*f).toFixed(4))]);
  }
  assert.deepEqual(columns[0].slice(0,4),['14.65%','6.43%','4.96%','5.94%']);
  return {tag:'direct',folder,controls,labels,
    matches:[['Change of hour','0','1'],['Crests','2','3'],['Gate','3','4'],['Underwater shadows','4','5'],
      ['Dawn losses','5','0'],['Day losses','7','1'],['Moonlight','1','8'],['Flat water','9','0']],
    title:'How much reaches the tiles?',short:'Direct light on the steps',
    series:'Sun and moon · Receiver maps',study:'water',secondary:true,
    caption:'Follow light from a small disc, through moving water and past the stonework. Read the amount arriving on each of four horizontal planes.',
    held:'The gate and four levels stay fixed. All five dawn stages use the very same rays. Day and dawn each use 16 samples per source cell and the moon uses 9. The flat dawn uses 4 with a separate seed. Each plane is 13 mm above the tiles.',
    look:'Start with the dark wedge at the right. Try Gate, then Underwater shadows. Blue marks weak direct light. The hottest streaks receive more than the open water above them. In daylight the staff casts a long shadow across several levels.',
    result:'At dawn the third step receives 4.96% of the open-water reference. The fourth receives 5.94%. The deeper step has a clearer line to the sun. By day the share falls steadily from 77.26% to 38.00%.',
    limit:'Direct sunlight or moonlight only. The colours show relative irradiance at each hour, so a warm patch at night can be far dimmer than a cool patch by day. Reflected sky, scattered light, partial transmission through glass and the camera path are outside this calculation.',
    next:'Turn the analyser over the same inlet. A bright tile can be invisible from the dock.',
    readings:{title:'Incoming direct light',rows:['0.14 m','0.35 m','0.61 m','0.93 m','Open water Y₀','0.14 m · Y','0.35 m · Y','0.61 m · Y','0.93 m · Y'],columns,
      note:'The percentages use a horizontal reference in air at the same hour. Y values are linear, in scene units. An independent sample set changes every dawn and day mean by less than 0.11 percentage points. The maps show the full footprint. The means omit a margin around each step.'},
    notes:'SUNLIGHT.md',sources:[sources[0],sources[1],{title:'Shadows between waves',
      url:'https://doi.org/10.2971/jeos.2013.13039',use:'Hieronymi describes visibility in the presence of a moving sea surface at low sun angles.'}]};
}
function glare(root){
  const folder='lenses-1',dir=path.join(root,folder);
  const m=data(dir,'dawn-angle');
  const axes=['neutral','up','right'];
  assert.deepEqual(m.tags,axes.map(t=>'dawn-'+t));
  assert.deepEqual(m.settings.map(x=>x.setting),axes);
  const aperture=key=>m.measured.find(q=>q.key===key);
  const areas=['glint','reach','dock','rod'];
  const columns=axes.map(k=>[
    ...areas.map(t=>aperture(t).pixels.values[k].mean.toFixed(5)),
    ...m.pairs.filter(p=>p.other.startsWith('edge')).map(c=>c.values[k].displayDifference.toFixed(2))]);
  assert.equal(columns[1][5],'34.07');
  assert.equal(columns[2][5],'22.88');
  assert.equal(m.influence.tread.all.n,75186);
  assert(Math.abs(m.influence.total.all.ratio)<.00014);
  const pair={tag:'glare',folder,controls:m.tags,labels:['Neutral','Up axis','Crossed axis'],
    title:'Does cutting glare reveal the flight?',short:'Turn a polarising filter',
    series:'At the camera · Dawn',study:'water',secondary:true,
    matches:[['Cut glare','0','1'],['Turn 90°','1','2'],['Increase glare','0','2']],
    caption:'Turn a compensated polarising filter at the first water crossing. Leave the light reaching the tiles alone.',
    held:'Same camera, sea, weather, focus maps and lamps. The crop spans 914 × 378 pixels of the 1,792 px frame. CUDA, 80 samples, seed 1827. Each exposure uses the same split between reflective and transmissive closures, with different weights.',
    look:'Follow the interruption in the pale second step under the sun. The up axis darkens the sky in the water. Check the brass staff on the right and the oak in the lower left.',
    result:'The up axis strengthens the second face against the top from 27 to 34 display levels. Turning 90° lowers it to 23. The light changes on the water, but the four steps still do not read as a continuous flight.',
    limit:'This models polarisation at one surface. In the first face region 14 of 1,850 pixels account for 88% of the neutral signal. The crossed average misses that mean by 22.65%, even though the entire crop agrees within 0.014%. Keep the glints in the readings.',
    next:'Bring the test flight closer to the observer and check whether it stays legible at the original camera height.',
    readings:{title:'Four apertures and four faces',
      rows:['Glint · Y','Channel · Y','Oak · Y','Staff · Y','Face 1 · display','Face 2 · display','Face 3 · display','Face 4 · display'],columns,
      note:'Y is linear luminance before the display transform. The last four rows give the difference between top and face in display levels, out of 255. Each fixed region follows a ray bent at the mean waterline. Waves shift what the ray actually sees.'},
    notes:'GLARE.md',sources:[{title:'Fresnel equations',url:'https://www.rp-photonics.com/fresnel_equations.html',
      use:'Resolve power into the two planes of polarisation at the interface.'},
      {title:'Polarisation in Mitsuba',url:'https://mitsuba.readthedocs.io/en/stable/src/key_topics/polarization.html',
      use:'Understand the reference frames and full transport omitted here.'}]};
  const shots=validate(root,pair);
  for(const r of shots){
    assert.deepEqual(r.clip,m.clip);assert.deepEqual(r.fullSize,m.fullSize);
    assert.equal(r.seed,1827);assert.equal(r.samples,80);assert.equal(r.device.backend,'CUDA');
  }
  return pair;
}

function passage(root){
  const folder='lightmap-1',dir=path.join(root,folder);
  const {match,angles,angleName,aperture}=require('./glitter.cjs');
  const {masks}=require('./mosaic.cjs');
  const proof=data(dir,'glitter'),survey=data(path.join(root,'sunbed-3'),'passages');
  const controls=[],labels=[],columns=[],rows=['Direct Y on stone','Disc visible','Flat glint clear',
    'Equivalent fibres','White in frame','White over steps','0.14 m','0.35 m','0.61 m','0.93 m'];
  const pct=n=>(100*n).toFixed(1)+'%';
  const int=n=>n.toLocaleString('en-US');
  const white=t=>t.treads.reduce((n,r)=>n+r.white,0);
  let ref;
  for(const [i,[az,el]] of angles.entries()){
    const k=angleName(az,el),t=proof.review[i],rec=data(dir,k);
    assert.deepEqual([az,el,k],[t.az,t.el,t.tag]);
    assert.deepEqual([az,el],[rec.natural.azimuth,rec.natural.elevation]);
    if(!ref)ref=rec;else match(ref,rec);
    for(const [suffix,sha] of [['.json',t.sha],['.png',t.png],['-Natural.exr',t.raw],['-highlights.png',t.annotated]]){
      assert.equal(sha,digest(fs.readFileSync(path.join(dir,k+suffix))));
    }
    const q=survey.review.find(p=>p.az===az&&p.el===el);
    assert.deepEqual([t.irradiance,t.eye,t.glint,t.lint],[q.first.contribution,q.eye,q.glint,q.locker.equivalent]);
    assert.equal(t.glare.n,36530);
    assert.deepEqual(t.glare.bounds,aperture);
    assert.deepEqual(t.treads.map(r=>r.n),[946,2428,2532,3308]);
    controls.push(k);
    labels.push(az+'° · '+el+'°');
    columns.push([t.irradiance.toFixed(5),pct(t.eye),pct(t.glint),t.lint.toFixed(2),int(t.glare.pixels),
      int(white(t)),...t.treads.map(p=>int(p.white)+' / '+int(p.n))]);
  }
  assert.deepEqual(proof.review.map(white),[449,106,894,559]);
  const regions=masks(ref).rows;
  const boundary=patches(ref,{measured:regions.map(r=>({n:r.indices.length,depth:r.depth,data:{}}))});
  const sites=[{
    key:'stone',label:'Four steps',name:'The four depths · 9,214 pixels',
    shapes:boundary.slice(0,4).map(({runs})=>({runs})),
    explain:'The same four areas throughout. At a bearing of 21°, lowering the sun from 8.2° to 6.8° takes the near-white count from 106 to 894.'},
    {key:'frame',label:'Glitter',name:'Water beside the staff · 36,530 pixels',shapes:[{rect:aperture}],
      explain:'This fixed box includes open water as well as submerged steps. It measures the width and position of the bright path, which shifts as the sun moves.'},
    {key:'disc',label:'Sun',name:'The gap in the right arch',shapes:[{rect:[794,126,906,222]}],
      explain:'Follow the small disc behind the right arm. At 21° across and 8.2° up, only 16 of 53 sampled directions to the sun clear the structure.'}
  ];
  return {tag:'passage',folder,controls,labels,sites,secondary:true,study:'water',notes:'SUNLIGHT.md',
    matches:[['Change the bearing','0','1'],['Lower the sun','1','2'],['Most light','0','2'],['Widest gap','2','3']],
    title:'When brighter stone is harder to see',short:'Sun through the gate',series:'Dawn · Four openings',
    caption:'Follow the sun past the right arm of the gate. The brightest path on the sea can obscure the staircase below.',
    held:'Ninth harbour, same glass and lamps, camera, sky palette, source power, wave slopes, seed 1827 and 40 samples at 1,024 pixels. The sun and the sky around it move together. No focusing map is applied.',
    look:'Choose Lower the sun, then Four steps. The rays reach more of the stone, but you see a wider strip of glare. The Sun marker shows how the arch masks the disc.',
    result:'At 21° across and 8.2° up, the steps receive 92% more direct light than at the original bearing. Near-white pixels over the steps fall from 449 to 106. Lowering the sun another 1.4° adds 20% to direct light and raises the count to 894.',
    limit:'Direct Y comes from the independent ray calculation. White is a count in the rendered image after exposure. Neither number measures legibility. The fixed step masks trace a level surface, so moving water displaces the actual image of the stone.',
    next:'Check the dust separately. The clearer view of the steps costs about five fully lit fibres and hides much of the sun from the dock.',
    readings:{title:'Light on the steps and glare in the eye',rows,columns,
      note:'Labels give bearing and elevation. Direct Y uses a common linear scale at the stone. The white threshold is 248 on a weighted 0–255 display scale. Frame and step apertures overlap. Counts use the original PNG before web compression.'},
    sources:[{title:'Glittering light on water · NOAA',url:'https://www.psl.noaa.gov/outreach/education/science/glitter/',
      use:'How the slope of each patch of water determines whether you see a reflection of the sun.'},
      {title:'Shadows between waves · Hieronymi',url:'https://doi.org/10.2971/jeos.2013.13039',
      use:'Why near-horizontal rays need an explicit check for obstruction by neighbouring crests.'}]};
}
function sight(root){
  const folder='eyepiece-1',dir=path.join(root,folder);
  const {rings,radius,samples,raw}=data(dir,'aperture');
  const controls=[],columns=[];
  let ref;
  for(const name of ['solid','bore']){
    const t=raw[name],s=samples[name];
    const record=data(dir,t.tag);
    if(!ref)ref=record;
    for(const k of [...held,'seed'])if(k!=='craft')assert.deepEqual(ref[k],record[k],k);
    assert.deepEqual(ref.craft,record.craft.filter(key=>key!=='sight'));
    for(const [suffix,sha] of [['.json',t.sha],['.png',t.png],['-Natural.exr',t.raw]])
      assert.equal(sha,digest(fs.readFileSync(path.join(dir,t.tag+suffix))));
    for(const m of [s.first,s.repeat]){
      const f=path.join(dir,name,m.label);
      assert.equal(digest(fs.readFileSync(f+'.npy')),m.sha);
      assert.equal(digest(fs.readFileSync(f+'.json')),m.metadata);
    }
    assert.equal(t.sun.disk,107);assert.equal(s.current.locker.sum,2484);
    assert.equal(s.gate.glint,277);
    assert(s.agreement.every(t=>t.r>.981));
    controls.push(t.tag);
    columns.push([s.gate.eye+' / '+rings.samples,s.gate.glint+' / '+rings.samples,t.sun.white+' / '+t.sun.disk,
      t.sun.mean.toFixed(2),''+t.glare.pixels,''+t.levels.reduce((n,t)=>n+t.white,0),
      s.repeat.mean.toFixed(5),s.current.locker.equivalent.toFixed(2),s.legacy.locker.equivalent.toFixed(2)]);
  }
  assert(rings.bore.info.margin>.14&&radius<.417);
  const sites=[
    {key:'disc',label:'Sun',name:'A sight on the eastern arm',shapes:[{rect:[832,133,887,184]}],
      explain:'The sight sits at a bearing of 21° and an elevation of 8.2°. Inside the predicted disc, 38 of 107 pixels reach the white threshold behind the solid arm and all 107 through the sight.'},
    {key:'glitter',label:'Reflection',name:'Reflected path · 36,530 pixels',shapes:[{rect:raw.bore.glare.bounds}],
      explain:'The eye and its reflection look up through different parts of the gate. The solar image in the water barely moves. Each version has 106 near-white pixels across the four marked step interiors.'},
    {key:'lint',label:'Locker',name:'A third line to the sun',shapes:[{rect:[157,454,294,559]}],
      explain:'The fibres sit below and to the left of the observer. The 21° opening leaves their sum of visible solar directions intact. Move to 22.5° with this arm and the housing shadows the locker.'}
  ];
  return {tag:'sight',folder,controls,labels:['Solid arm','Brass sight'],sites,secondary:true,study:'water',notes:'SIGHT.md',
    matches:[['Open the sight','0','1']],
    title:'Put the sun through the eye of the gate',short:'The brass sight',series:'First passage · Dawn',
    caption:'The best light for the staircase left most of the sun hidden. Bore a sight in the moving arch and line it with enamel and brass.',
    held:'Same 21° bearing, 8.2° elevation, 0.65° sun, inlet camera, fibre positions, four treads, sea and light groups. Matched 1,024 × 576 CUDA views, seed 1827 and 40 samples.',
    look:'Magnify the Sun. Follow its reflection down to the steps, then compare the much smaller opening in the locker.',
    result:'The opening reveals the whole solar disc. The ideal flat-water reflection keeps exactly the same 277 directions. Independent estimates of sunlight on the stone differ by less than 0.05% between arms.',
    limit:'The gate count samples only the brass. The image includes the whole scene. The direct calculation follows a second path to the four stones. The locker row counts visible fractions of a disc, so a partially lit fibre contributes less than one.',
    next:'Retain the sight for this alignment. Use the original solid arm for the earlier 22.5° dust study. Its shaft depends on a different angle.',
    readings:{title:'What each opening admits',
      rows:['Gate · sun directions','Gate · flat reflection','Disc · near-white pixels','Disc · mean Natural Y','Glitter · near white','Steps · near white','Stone · incident Y','Locker · 21°','Locker · 22.5°'],columns,
      note:'Near white means 248 or higher on the 0–255 display scale. The mean Natural reading uses 107 raw pixels. The stone reading uses 1,726,286 rays and a second seed. Locker totals use 97 directions at each of 234 fibres.'},
    sources:[{title:'Glittering light on water · NOAA',url:'https://www.psl.noaa.gov/outreach/education/science/glitter/',
      use:'Why the direct view and the broken reflection follow different directions.'}]};
}
function returned(root){
  const folder='.',test=data(root,'lightmap-2/bent'),a=data(root,'lightmap-1/dawn-2100-680-shelf-return');
  const controls=[],columns=[];
  let ref;
  const labels=['Straight','Sun excluded','Baked return','Bent','Bent · excluded'];
  const keys=['native','blocked','mapped','bent','cut'];
  assert.deepEqual(test.captures.map(t=>t.name),keys);
  assert.deepEqual(test.comparison.map(r=>r.n),[4722,15620,18137,18493,7938,1792]);
  assert.equal(test.seed,1827);assert.equal(test.samples,64);
  for(const [i,t] of test.captures.entries()){
    const k=t.folder+'/'+t.tag,rec=data(root,k);
    if(!ref)ref=rec;
    for(const f of held)assert.deepEqual(rec[f],ref[f],f);
    assert.deepEqual(rec.size,[896,504]);
    assert.equal(rec.parts.water.shadowApproximation,i<3);
    assert.equal(rec.parts.incident.excluded,[1,2,4].includes(i));
    assert.equal(rec.parts.incident.mode,i===2?'mapped':i===0||i===3?'native':'blocked');
    assert.equal(rec.parts.incident.measured,a.modeInput);
    for(const [suffix,sha] of [['.json',t.sha],['.png',t.png],['-Natural.exr',t.raw]])
      assert.equal(sha,digest(fs.readFileSync(path.join(root,k+suffix))));
    const row=test.comparison.map(r=>r.states[t.name]);
    columns.push([...row.slice(0,4).map(v=>v.pixels.toFixed(5)),row[5].pixels.toFixed(5),
      ...row.slice(0,4).map(v=>v.display.toFixed(2))]);
    controls.push(k);
  }
  for(const c of test.comparison.slice(0,4)){
    assert(c.pairs['native-blocked'].pixels.delta>0);
    assert(c.pairs['native-bent'].display.delta<-14);
    assert(c.pairs['bent-cut'].pixels.absolute<3e-9);
  }
  const boundary=patches(ref,{measured:a.measured.map(r=>({n:r.n,depth:r.depth,data:{}}))});
  const sites=[{
    key:'stone',label:'Four steps',name:'Fixed masks · 56,972 pixels',
    shapes:boundary.slice(0,4).map(({runs})=>({runs})),
    explain:'The four apertures follow ideal rays bent at a level sea surface. Ripples displace the stone within each one.'},
    {key:'patch',label:'Second step',name:'Second step · 1,792 pixels',shapes:[{rect:[256,120,320,148]}],
      explain:'This same patch was traced separately with the sky and sun recorded in different channels. The increase when excluding sunlight comes almost entirely from the sky.'},
    {key:'open',label:'Open water',name:'Surface glints · 7,938 pixels',shapes:[{runs:boundary[4].runs}],
      explain:'The open water has no recipient tiles. It still responds when we change the shadow behaviour of the whole water surface.'}
  ];
  return {tag:'return',folder,controls,labels,sites,secondary:true,study:'water',notes:'RETURN.md',
    matches:[['Exclude the sun','0','1'],['Add the map','1','2'],['Remove the shortcut','0','3'],['Exclude again','3','4']],
    title:'Why did the step brighten?',short:'Two paths to the stone',series:'Natural light · Dawn',
    caption:'Switch off the direct sun on the horizontal faces. If the light really went away, could a measured map put it back?',
    held:'One close camera, a sun at 21° and 6.8°, the same four depths, sea, lamps and source power. Five CUDA renders at 896 × 504, seed 1827 and 64 samples. Every version separates the same 866 upper faces.',
    look:'Check the second step. Excluding the sun makes it brighter. Compare the last pair, where sunlight must follow the bent path through the water. The step barely changes this time.',
    result:'With straight shadow paths, excluding the sun raises the second step from 0.154 to 0.170 in linear Y. Adding the measured diffuse map raises it again to 0.178. A separate reading finds that the sky changed while the solar contribution persisted.',
    limit:'The map can be calibrated in an empty scene. In the harbour it adds light on top of a path that survives the exclusion. We rejected this use of the map. The two Bent frames retain indirect light and filtered glossy paths.',
    next:'To substitute a measured return, isolate the single light path at the scattering event and test it separately from skylight, interreflection and every other source.',
    readings:{title:'Light in the same four areas',rows:['0.14 m · Y','0.35 m · Y','0.61 m · Y','0.93 m · Y','Patch · Y','0.14 m · display','0.35 m · display','0.61 m · display','0.93 m · display'],columns,
      note:'The first five rows use raw linear luminance. The four bottom rows use weighted display levels from 0 to 255. The Patch row covers 64 × 28 pixels inside the second step.'},
    sources:[{title:'Light linking · Blender',url:'https://docs.blender.org/manual/en/4.2/render/cycles/object_settings/light_linking.html',
        use:'Which receivers can be included and excluded for an individual light.'},
      {title:'Light path node · Blender',url:'https://docs.blender.org/manual/en/latest/render/shader_nodes/input/light_path.html',
        use:'Distinguish transparent shadow rays from transmission and count preceding events.'},
      {title:'A better path tracer · PBRT',url:'https://www.pbr-book.org/4ed/Light_Transport_I_Surface_Reflection/A_Better_Path_Tracer',
        use:'Why contributions from two ways of sampling the same light need consistent weights.'}]};
}
function lens(root,mood='night'){
  const folder='lens-10',dir=path.join(root,folder);
  const proof=data(dir,mood+'-scattered'),base=data(path.join(root,proof.label),mood);
  const night=mood==='night';
  assert.equal(proof.label,'model-10');
  assert.equal(proof.origin,mood+'-print');
  assert.equal(proof.sha,base.files[proof.origin+'.exr']);
  assert.equal(digest(fs.readFileSync(path.join(root,proof.label,proof.origin+'.exr'))),proof.sha);
  assert(proof.checks.every(k=>k.residual<1e-10));
  const controls=[0,120,40,10].map(n=>mood+'-'+n);
  const frames=controls.map(k=>proof.states[k]);
  assert(frames[0].reference.mae<.5);
  const areas=night?[3,7,5,6,2,10]:[8,7,3,6,2,10];
  const labels=night?['Work lamp','Buoy','Far tower','Gate','Star','Planks']:['Silver path','Buoy','Work lamp','Gate','Star','Planks'];
  const columns=frames.map((t,i)=>{
    assert.equal(t.f,[0,.12,.04,.01][i]);
    assert.equal(t.sha,digest(fs.readFileSync(path.join(dir,t.name))));
    return areas.map(j=>t.readings[j].display.mean.toFixed(2));
  });
  const sites=areas.map((slot,i)=>{
    const z=frames[0].readings[slot];
    const label=labels[i];
    return {key:['lamp','buoy','tower','gate','star','wood'][i].replace('lamp',night?'lamp':'silver').replace('tower',night?'tower':'lamp'),
      label,name:label+' · '+z.display.n.toLocaleString('en-US')+' pixels',
      shapes:[{ring:[z.x,z.y,z.a,z.b]}],
      explain:'From a clear lens to 12% scatter, this area goes from '+columns[0][i]+' to '+columns[1][i]+' display levels. The light at the surfaces stays fixed.'};
  });
  return {tag:night?'lens':'lens-dawn',folder,controls,labels:['Clear','12%','4%','1%'],secondary:true,study:'signal',notes:'LENS.md',
    matches:[['Strong spread','0','1'],['Moderate spread','0','2'],['Subtle spread','0','3'],['Weak to strong','3','1']],
    title:night?'How much light spreads in the lens?':'When the sun takes over the lens',short:night?'Lens at night':'Lens at dawn',
    series:'Camera · '+(night?'Night':'Dawn'),
    caption:night?'Compare the warm edge around the work lamp with the blue beacon in the distance.':'Look at the patch of sea around the nearest buoy, beside the solar reflection.',
    held:'One 1,024-wide linear image from the tenth harbour, 40 samples, seed 1827. The camera, all lamps, the mist and the sky stay fixed. All four settings use the same display transform.',
    look:night?'Start with the ring around the work lamp. Check the right shore, the blue light beside the far tower and the thin bright edge above the gate.':'Use the buoy and then the gleam on the water. As the spread increases, the marker loses its dark outline. Compare it with the plank patch in the lower centre.',
    result:night?'The ring around the work lamp brightens by 27 levels at 12%. The ring around the star gains less than two. The blue glass still has to do most of the work.':'At 12% the neighbourhood of the buoy brightens by 42 levels. The rings around the faraway compass star and the wet boards change by less than two.',
    limit:'A model of camera scatter. The widths are chosen for this experiment. This effect moves light across the image after rendering. It cannot change a shadow, a material or the amount of mist.',
    next:'Try the same percentages on the lighting desk with only the Pilot circuit or the two distant towers.',
    sources:[{title:'Veiling glare in high dynamic range imaging · Talvala and colleagues',
      url:'https://graphics.stanford.edu/papers/glare_removal/',
      use:'How bright image regions can hide fine detail in nearby dark regions. The four widths here are an artistic choice for this camera.'}],
    sites,readings:{title:'Mean display level around each source',rows:labels,columns,
      note:'Choose a ring to locate each measured patch. Values on this 0–255 scale use all three colour channels. The stronger setting redistributes 12% of the light from every pixel before AgX.'}};
}
module.exports={locker,shallows,patterns,routes,length,direct,glare,passage,sight,returned,lens,validate};
