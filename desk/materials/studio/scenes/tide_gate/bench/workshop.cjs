'use strict';
// Pairing ledger for the second round. Each group uses a single host,
// framing and lighting arrangement. Keep the chart separate from the port.
const fs=require('node:fs'),path=require('node:path');
const assert=require('node:assert/strict');
const {digest}=require('./layers.cjs');
const root=path.resolve(__dirname,'..');
const file=href=>fs.readFileSync(path.join(root,href));
const read=href=>JSON.parse(file(href));
const pairs=[['Baseline and trial','0','1']];

function water() {
  const historical=read('water/assembly/meter.json');
  const aligned=read('water/assembly/aligned/meter.json');
  const meter={...historical,...aligned};
  const held=['camera','view','mood','seed','samples','device','version','exposure','lights','sun',
    'clip','water','sourceHash'];
  const original=historical['day-base'].runner,corrected=aligned['day-both'].runner;
  assert.notEqual(original,corrected);
  assert.deepEqual(Object.keys(aligned).sort(),['dawn-both','day-both','day-layout','shelf-both']);
  for(const [k,item] of Object.entries(meter)){
    assert.equal(item.runner,k in aligned?corrected:original);
    if(k in aligned){
      assert.equal(item.alignmentSource,aligned['day-both'].alignmentSource);
      for(const field of held)assert.deepEqual(item[field],historical[k][field],k+' '+field);
      assert.equal(item.variantSource,historical[k].variantSource);
      assert(item.bands.every((b,i)=>Math.abs(b.print-historical[k].bands[i].print)<.0003));
    }
  }
  const names={base:'Original flight',both:'Finish and spacing',clear:'No inlet volume',finish:'Finish alone',layout:'Layout alone'};
  function variant(prefix,options,meta) {
    const keys=options.split(' ').map(o=>prefix+'-'+o);
    const rows=keys.map(k=>meter[k]),base=rows[0];
    assert.equal(base.samples,24);
    assert.equal(base.seed,1827);
    assert.equal(base.mood,prefix==='dawn'?'dawn':'day');
    assert.equal(base.view,prefix==='shelf'?'shelf':'inlet');
    for(const row of rows){
      for(const field of held)assert.deepEqual(row[field],base[field],prefix+' '+field);
      assert.equal(row.bands.length,4);
      assert.equal(Object.keys(row.lights).length,8);
      assert(Object.values(row.lights).every(on=>Boolean(on)===(base.mood==='dawn')));
      for(const x of row.bands){
        const {stone,tile}=x;
        assert(Math.abs((stone.Y8-tile.Y8)/(stone.Y8+tile.Y8)-x.print)<.00002);
      }
    }
    const [x0,y0,x1,y1]=base.clip;
    const frame=prefix==='shelf'?'38 mm shelf view at 576 × 324':'32 mm inlet view, 480 × 180 pixels from the same 1024 × 576 frame';
    return {
      study:'water',series:'First harbour · '+(base.mood==='day'?'Day':'Dawn'),notes:'water/ASSEMBLY.md',
      shots:keys.map((k,i)=>['water/assembly/'+(k in aligned?'aligned/':'')+k+'.webp',rows[i].image]),
      size:[x1-x0,y1-y0],labels:options.split(' ').map(o=>names[o]),
      held:frame+'. The four depths, sea level, sky, exposure and lamp switches stay fixed. All plates use 24 samples and seed 1827. Revised placements use the corrected ceramic registration.',
      matches:pairs,readings:{
        title:'Stone against mosaic',
        rows:['0.14 m','0.35 m','0.61 m','0.93 m'],
        columns:rows.map(r=>r.bands.map(b=>b.print.toFixed(3))),
        note:'The difference in display brightness divided by the sum. A negative value means the mosaic looks lighter in this strip. Each strip follows the proposed layout through a flat surface. Waves can carry another edge into it.'
      },...meta
    };
  }
  const span=m=>m.bands[2].row[1]-m.bands[3].row[1];
  assert.equal(span(meter['day-base']).toFixed(2),'11.54');
  assert.equal(span(meter['day-both']).toFixed(2),'18.57');
  assert(meter['shelf-both'].bands.every(b=>b.print>=.119));
  assert.deepEqual(meter['dawn-both'].bands.map(b=>Math.sign(b.print)),[1,-1,-1,-1]);
  return [
    variant('day','base both finish layout clear',{
      tag:'spacing',title:'Why does the last step vanish?',short:'Spacing seen from the dock',
      caption:'Try deeper colours and calmer ripples. Change the spacing separately. Finally, remove absorption and scattering while leaving the surface in place.',
      look:'Start above the right edge of the dock. Find the short gold tally marks and follow the blue bands away from the pole.',
      result:'At column 870 the last two bands move from 11.54 to 18.57 pixels apart. Even so, local contrast at the last edge falls from 0.031 to 0.010. Removing the water volume alone gains only 0.002.',
      limit:'Finish combines stone, glaze, volume and local surface changes. Layout also changes the backing under the tally and the leaves. Each is a group of edits.',
      next:'Move over the water for a second reading, then check the view against low sunlight.',
      matches:[['All changes','0','1'],['Finish','0','2'],['Layout','0','3'],['Layout after finish','2','1'],['Water loss','0','4']]
    }),
    variant('shelf','base both',{
      tag:'count',title:'Can we count four blue bands?',short:'Above the landing',
      caption:'Combine the new finishes and spacing. Read the marks from higher above the landing.',
      look:'The far edge lies at the upper left. Follow its strip around the grass, then count the other three towards the bottom right.',
      result:'Contrast exceeds 0.119 on all four bands. The third edge had measured just 0.002. At this angle the dark backing separates the gold ticks from the pale tread.',
      limit:'The close camera sees less of the low sky reflected in the water. This result applies to the view above the steps.',
      next:'Check the same changes under the reflected dawn sky at the lower eye height.'
    }),
    variant('dawn','base both',{
      tag:'reversal',title:'When the dark tile looks lighter',short:'Reversal at dawn',
      caption:'Make the same paired changes at first light. Both views keep the lamps lit and the key at 22.5° bearing and 8.2° elevation.',
      look:'Look at the blue behind the staff and the sky glint on the right. Check the signs of the three deeper readings.',
      result:'The original mosaic reads lighter at the deepest edge. With the new layout and finish, three of the four readings reverse. The nearest edge remains dark against its stone.',
      limit:'Reflections, waves and narrow strips all affect the reading. The sign describes these samples. It says little about the pigment on its own.',
      next:'Turn the stair so that lit stone and shaded risers can carry the pattern together.'
    })
  ];
}

function turned(){
  const place='water/assembly/aligned/';
  const first=read(place+'meter.json'),second=read(place+'turned.json');
  const narrative={
    day:['Which side of the step can we see?','Day from the dock',
      'Look left of the staff. Follow the shadowed faces down to the lower right. The lowest blue band now steps towards you.',
      'The fourth mosaic gains contrast from 0.010 to 0.057. The third falls from 0.064 to 0.018. The vertical faces help separate the depths even where the inlay fades.'],
    dawn:['Does the dawn reversal survive the turn?','Turned at dawn',
      'The peach reflection runs across the stone. Look for an uninterrupted dark face under the second blue edge.',
      'The three deeper bands used to look lighter than the stone. All four sampled contrasts are now positive. The second face still dissolves in the reflection.'],
    shelf:['Where the steps lead','Turned from above',
      'The first landing has four strips that point away from the pole. Watch for the darker stones underneath as the stairs turn towards you.',
      'I can follow all four risers in the new view. The earlier, broader top surfaces make the separate leaves and the inlaid tally easier to inspect.']
  };
  return Object.entries(narrative).map(([time,[title,short,look,result]])=>{
    const f=first[time+'-both'],t=second[time];
    for(const k of ['camera','device','version','clip','samples','seed','alignmentSource'])assert.deepEqual(f[k],t[k],k);
    assert.deepEqual(f.sun,t.light);
    assert.deepEqual(f.lights,t.lamps);
    assert(t.rows.length===4&&f.bands.length===4);
    for(const r of t.rows){
      const a=r.slab.Y8,b=r.tile.Y8;
      assert(Math.abs((a-b)/(a+b)-r.displayContrast)<.00003);
    }
    const [x0,y0,x1,y1]=t.clip;
    return {
      tag:'turn-'+time,study:'water',series:'Second landing · '+(time==='dawn'?'Dawn':'Day'),
      notes:'water/TURNED.md',size:[x1-x0,y1-y0],
      labels:['Broad tops','Facing the dock'],matches:pairs,title,short,look,result,
      shots:[[place+time+'-both.webp',f.image],[place+time+'-turned.webp',t.image]],
      caption:'Present the vertical faces to the dock. Taper the corners, bring the last step nearer and seat the staff on the second stone.',
      held:'Both versions use the corrected registration. Fixed camera, 24 samples, seed 1827. Same four water depths, sky, lamps, waves, stone finish and bulk loss. No focusing map.',
      limit:'This comparison changes the footprint, plants and staff all at once. The sample strips move with each layout. A positive local contrast may still leave a broken line.',
      next:'Test a darker glazed face on the same stone and separate the reflected sky from transmitted light.',
      readings:{title:'Stone against inlay',rows:['14 cm','35 cm','61 cm','93 cm'],
        columns:[f.bands.map(b=>b.print.toFixed(3)),t.rows.map(r=>r.displayContrast.toFixed(3))],
        note:'The brightness difference divided by the sum in the display image. Each strip follows the proposed position through flat water. The measurements use the inlay on top, separate from the vertical face.'}
    };
  });
}

function facing(){
  const place='water/assembly/aligned/',base='water/assembly/smalt/';
  const proof=read(base+'meter.json'),approach=read(place+'approach-meter.json');
  function course(key,letter){
    const a=proof[key+'-turned'],b=proof[key+'-smalt'],near=key==='shelf';
    for(const k of ['camera','device','version','clip','samples','seed','exposure','lamps','natural','blocks'])
      assert.deepEqual(a[k],b[k],k);
    assert.equal(b.change.fronts,18);
    assert(!Object.values(a.lamps).some(Boolean));
    const [x0,y0,x1,y1]=a.clip;
    const columns=[a,b].map(row=>{
      const cnt=row.display.worstByBlock.filter(t=>t>.05).length;
      assert.equal(cnt,row.display.all.above05);
      return [...row.full.map(d=>d.display.contrast.toFixed(3)),cnt+' / '+row.blocks,
        row.raw.all.above05+' / '+row.blocks];
    });
    return {tag:letter,study:'water',series:'Indigo tile · Day',notes:'water/SMALT.md',size:[x1-x0,y1-y0],
      labels:['Stone return','Glazed return'],matches:pairs,
      shots:[[place+key+'-turned.webp',a.image],[base+key+'-smalt.webp',b.image]],
      title:near?'Where can we follow a dark edge?':'Does deeper blue help?',
      short:near?'Indigo from above':'Indigo from the dock',
      caption:'Leave every edge in place. Apply a deeper blue glaze to the narrow faces that look towards the harbour.',
      held:'Both use the same turned steps, rule, plants, reflection, absorption and camera. Seed 1827, 24 samples, no short ripples or focusing map. The material changes on 18 faces.',
      look:near?'Start under the staff. Follow the joints, then the gold rule on the last riser. There is a bright spot on the left over the lowest two.':
        'With the pole on your right, trace the second blue edge and the short patch of pale stone below it. Then try to count every step.',
      result:near?'In this higher view the glaze separates all four levels in 12 of 14 strips. The untreated stone manages 9. Each joint still interrupts the line.':
        'Every face stands out more from the tread above it. Both treatments separate the entire flight in only 3 of 10 strips. A reflection still covers the middle.',
      limit:'These probes use the flat-water positions. Moving waves can shift the true edge. A passing strip needs all three pale treads to clear both their neighbours by more than 0.05 in contrast.',
      next:near?'Keep the indigo for the close view. Check the same material from the dock.':'Compare the higher view. Then move the whole stair towards the dock.',
      readings:{title:'Tread against the face below it',rows:['14 cm','35 cm','61 cm','93 cm','All four on screen','All four in linear light'],columns,
        note:'The first four entries use display brightness. Subtract the darker face from the tread and divide by their sum. The two counts use the same strips on the two sides of the comparison.'}};
  }
  const both=[approach.held,approach.moved];
  assert.equal(approach.held.image,proof['day-smalt'].image);
  assert.equal(approach.held.seed,approach.moved.seed);
  assert.deepEqual(approach.held.device,approach.moved.device);
  assert.deepEqual([approach.moved.dx,approach.moved.dy],[-.055,-.12]);
  const columns=both.map(t=>{
    assert.equal(t.display.all.values.length,8);
    assert.equal(t.display.all.values.filter(v=>v>.05).length,t.display.all.above05);
    return [t.columns,t.display.all.above05+' / 8',t.raw.all.above05+' / 8',t.display.all.positive+' / 8',
             t.spans[3].display.contrast.toFixed(3)];
  });
  return [course('day','indigo'),course('shelf','indigo-close'),{
    tag:'approach',study:'water',series:'Position · Day',notes:'water/APPROACH.md',size:[480,180],
    title:'What does the dock hide?',short:'Moving the whole flight',
    caption:'Slide all four steps 12 cm towards the dock and 5.5 cm to the left. The pole and inlays travel with the stone.',
    held:'Both views keep the indigo, light, wave, seed, camera and level depths fixed. Compare the same eight strips in the shared part of the picture.',
    labels:['Original position','Closer to dock'],matches:pairs,
    shots:[[base+'day-smalt.webp',approach.held.image],[place+'day-approach.webp',approach.moved.image]],
    look:'Compare the bottom edge as it meets the wood. The reflection now crosses a different part of each step.',
    result:'The bottom face stands out better locally. The entire flight loses 24 shared columns and only one of the eight strips separates all four steps on screen. Keep the original position.',
    limit:'In raw light the count stays at three. Relaxing the contrast threshold to zero also changes the comparison. Neither print supports a claim that simply moving the flight closer will clarify every level.',
    next:'Check where the reflected sky enters the image. Compare the controlled view through a polarising filter.',
    readings:{title:'What survives in the same eight strips',rows:['Shared columns','All four on screen','All four in linear light','Any positive contrast','Last face contrast'],columns,
      note:'The three counts compare all three internal pale courses with both neighbours. A strong separation requires more than 0.05. The last row uses the whole bottom face. The width test also keeps the inlay in view.'}
  }];
}

function glass(){
  return [{
    tag:'cuts',study:'glass',series:'Glass bench · 35° right',notes:'glass/REVIEW.md',
    title:'Where should the diamonds begin?',short:'Read the right-hand ticks',
    labels:['50° shoulder','55° shoulder','60° shoulder','Uncut shell'],size:[544,544],
    shots:[
      ['glass/plates/angle-field.webp','35f9103bf30ecda2546af0279534efec67c5d2b1777a177aadd5008ae6516071'],
      ['glass/review/plates/shift-angle.plus5.webp','e9e02c76c13755245c77c26ed45ef3a1175a2e053b89961ada3bbf58d11ca8bf'],
      ['glass/review/plates/shift-angle.plus10.webp','fb1072f973c655e156b33925fcba3d02dae1c01d34727931e968cd522aff7403'],
      ['glass/review/plates/shift-angle.smooth.webp','8965a001dba6e7dad331ebb071400356fe8eb692e0eff004e52fc64f1731d4f7']
    ],
    matches:[['50° to 55°','0','1'],['55° to 60°','1','2'],['Smooth and cut','3','1']],
    caption:'Slide the start of the lozenge cuts away from the glass pole.',
    held:'The camera turns 35° to the right of the chart. The outer coating, glare strip, two flags, 15 beads and dawn key at 25° stay fixed. Each exposure uses 32 samples and seed 173.',
    look:'Drag the divider across the thin gold ring at three o’clock. A second arc crosses the smallest bars.',
    result:'Moving the cuts out by 5° recovers all five missing ticks on the right. Both shoulder reflections remain. Another 5° gives no more ticks and would disturb six vertices at the droplet seats.',
    limit:'At 60° those six vertices stay spherical. The test chart has a flat surface and its own light. The next comparison uses the real signal.',
    next:'Check the shoulder against the daylight sun on the quay.',
    readings:{title:'Right side of the chart',rows:['Ticks out of 15','Double arcs out of 151','Tick contrast','Flag pixels above Y 2'],
      columns:[[10,25,'0.554',270],[15,0,'0.878',296],[15,0,'0.879',232],[15,0,'0.879',270]],
      note:'A tick needs 20 levels of display contrast against its gaps. The two-arc test looks for separated warm peaks on each radial line. Neighbouring lines can share pixels.'}
  },{
    tag:'shoulder',study:'glass',series:'First harbour · Day',notes:'glass/REVIEW.md',
    title:'A point of sun on the crown',short:'The sun on the shoulder',
    labels:['50° shoulder','55° shoulder','60° shoulder'],size:[288,288],
    shots:[
      ['glass/review/plates/shift-day.original.webp','238c0b15e5c7c8c6f6066f3c3982dab3d4cc729719400f52632386cb1ab0b9fb'],
      ['glass/review/plates/shift-day.plus5.webp','f70700c59cd59bbfa9760dab041b3cf2060455f6848b263d55934684fc759591'],
      ['glass/review/plates/shift-day.plus10.webp','c925d47c285df2e6a7659db30ae3cba35f90deb3df0f6ba72af9edc86400d885']
    ],
    matches:[['50° to 55°','0','1'],['55° to 60°','1','2']],
    caption:'Move the same cuts on the globe around the original jewel.',
    held:'First complete harbour, all eight local circuits off. Same daylight, original star, mounts, glass and camera. A crop from 1024 × 576 at 36 samples and seed 1827.',
    look:'Look above the star on the right. Switch from one whole plate to the other, then check the star against the cliff.',
    result:'With the 55° shoulder, 11 pixels near the predicted sun reflection clear 235 display levels. The original shows none. The star’s printed edge contrast stays at 0.154.',
    limit:'In raw light just three of the 27 pixel centres at the solar point clear Y 5. Denoising spreads the highlight. This comparison uses the first star and its original surroundings.',
    next:'Check how much of the cliff remains visible through the rear glass with the larger star fitted.',
    readings:{title:'Original jewel',rows:['Sun patch over 235','Edge contrast in print','Blue separation','Raw edge contrast'],
      columns:[[0,'0.154',37,'0.442'],[11,'0.154',37,'0.441'],[8,'0.154',37,'0.441']],
      note:'The sun sample has a radius of three pixels. Blue separation compares median blue minus red within the jewel and between its points.'}
  }];
}

function fluids(){
  return [{
    tag:'cartridge',study:'fluids',series:'Signal on the jetty · Night',notes:'fluids/CARTRIDGE.md',
    title:'Light behind both tubes',short:'The oblique reading',
    labels:['Flat strips','Curved cartridge'],size:[480,608],
    shots:[
      ['fluids/plates/host/night-left-stock.webp','a6a698ae2ff41351d78115dcb6582f85762810b0d28b130f8b7fa8e7759a043e'],
      ['fluids/plates/host/night-left-arc.webp','ed65ded64c95f1de4035bc8942929c5f95e2ca5f5037c826ddc63815d23f3ae3']
    ],
    matches:pairs,
    caption:'Fit a wider curved backing and give 5.31% of the shared output to the scale. Change the reflectors, wires and printed marks with it.',
    held:'Night view, 30° left. Same two tubes, levels, bubbles, feed, lamp cage, sky and integrated source output. A 480 × 608 crop from 5120 × 2880, 24 samples, seed 1827.',
    look:'Start with the dark aqua column beside the white rule. Compare the colour across its width, the scale divisions and the bubbles in the oil.',
    result:'A dark column can still give a strong level edge. Here the curved fitting doubles colour separation across the aqua level while the full colour difference stays near 42. The scale gains contrast as well.',
    limit:'A closer flat panel already intercepts many more rays. Width, position and curvature all change. The distant port is absent. The upper glass can still look solid.',
    next:'Retain the side reading and try passive highlights to make the round glass wall easier to see.',
    readings:{title:'Colour and scale',rows:['Aqua colour distance','Six strokes, mean ΔL*','Source integral'],
      columns:[['18.6','27.7','0.033551'],['39.0','63.0','0.033551']],
      note:'Colour distance uses only the a* and b* channels of the displayed liquid and gas samples. The last row integrates emitted red radiance over area before obstruction, in scene units.'}
  }];
}

function lint(){
  const sheets=read('dust/blind/prints.json');
  const fit=read('dust/fit_open.json');
  const key=read('dust/fit_key.json');
  assert.deepEqual(key,{A:'original',B:'graded',C:'original',D:'graded'});
  assert.deepEqual(fit.seeds,[1827,948]);
  assert.equal(fit.threshold,.01);
  assert.deepEqual(sheets.crop,[520,232,1320,640]);
  assert.deepEqual(sheets.gate,[1440,810]);
  assert.equal(sheets.recipe,digest(file('dust/fit_blind.py')));
  assert.equal(sheets.ev,1.75);
  const widths=[1440,720,360];
  const sample=(w,t)=>fit.raw[w].direct[t];
  const count=(w,t)=>sample(w,t).both;
  const treatment=Object.values(key);
  assert.deepEqual(widths.map(w=>[count(w,'original'),count(w,'graded')]),[[30,31],[25,28],[12,18]]);
  for(const w of widths)for(const t of treatment){
    assert.equal(fit.raw[w].direct.n,31);
    assert.equal(fit.raw[w].blank.n,283);
    assert.equal(fit.raw[w].blank[t].both+fit.raw[w].blank[t].split,0);
  }
  return [1440,360].map((w,j)=>({
    tag:j?'lint-small':'lint',study:'dust',series:'Dry locker · Dawn',notes:'dust/FIT.md',
    title:j?'What survives at a quarter of the width?':'A few large flecks or a more even trail?',
    short:j?'Quarter width':'Grading the lint',
    labels:['A · Varied','B · Narrower','C · Varied','D · Narrower'],size:[800*w/1440,408*w/1440],
    shots:Object.keys(key).map(k=>{
      const name=k+'-'+w+'.webp';
      return ['dust/blind/'+name,sheets.files[name]];
    }),
    matches:[['First seed','0','1'],['Second seed','2','3'],['Varied repeat','0','2'],['Narrower repeat','1','3']],
    caption:j?'Reduce the same four frames in linear light before applying the display transform. The viewer enlarges the 200 × 102 crop for inspection.':
      'Shorten the largest clumps and enlarge the smallest. Keep the sum of their projected areas from the locker camera.',
    held:'234 fixed centres, identical folds, orientations and materials. The shutter stays open and the thin haze stays in the locker. Two full lighting trials at 112 samples per pixel, seeds 1827 and 948. No denoising.',
    look:j?'Follow the trail from the upper right into the shaft. Check whether the lower end remains visible in both seeds.':
      'Look left of the knurled wheel. A large tuft there creates a sense of depth. Notice the gap between the smaller specks above it.',
    result:j?'At quarter width, six more points pass the local contrast test in both seeds. Seven appear and one falls below the threshold. In the small prints I found the narrower trail easier to follow.':
      'At the original width, the narrower sizes gain just one reliable detection. Repeating the original with a different crop also shifted one count. I prefer the varied sizes in the full-size image.',
    limit:'A point can pass this test through local contrast alone. The result depends on pixel sampling and nearby clumps. The two static seeds cannot establish motion or flicker.',
    next:'Compare the full-width and quarter-width pairs. Keep the geometry fixed when resizing the harbour.',
    readings:{title:'Locations above the contrast threshold in both seeds',rows:['1440 wide','720 wide','360 wide','360 away from neighbours','360 denoised','Blank controls'],
      columns:treatment.map(t=>[...widths.map(q=>count(q,t)+' / 31'),fit.raw[360].separated[t].both+' / 12',fit.clean[360].direct[t].both+' / 31','0 / 283']),
      note:'Each column reports both seeds for the chosen size distribution. The centre must exceed the local background by 0.010 linear Y. The separate closed-shutter test measures integrated light.'}
  }));
}

function shelter(){
  const place='water/shelter/',t=read(place+'evidence.json'),summary=read(place+'report.json');
  assert.equal(summary.status,'verified');assert(summary.ready);
  assert.equal(t.frame.seed,1827);assert.equal(t.frame.samples,40);
  assert.deepEqual(t.frame.clip,[544,396,1024,576]);
  assert(!Object.values(t.frame.lights).some(Boolean));
  assert.equal(t.assembly,'joint/model-9/code');
  const pair={study:'water',series:'Sky reflection · Day',notes:place+'README.md',
    held:'The ninth harbour in daylight. Both frames use 40 samples from seed 1827. The sun, indigo tile, staff, waves, exposure, mist and water chemistry stay fixed. All local lights are off.',
    matches:[['A shade outside the picture','0','1']],labels:['Open sky','Airship']};
  const shots=(...names)=>names.map(id=>[place+id+'.webp',t.images[id+'.webp']]);
  const local=t.day.regions.flight.display;
  const readings=[t.day.control,t.day.airship].map(({displaySeparators:s,rawSeparators:u},i)=>
     [s.above05+' / 10',s.longest+' / 10',u.above05+' / 10',s.median.toFixed(4),
      local[i?'b':'a'][2].toFixed(2),local.luminance[i].toFixed(2)]);
  assert.deepEqual(readings.map(row=>row[0]),['6 / 10','6 / 10']);
  const d=t.distance;
  assert.deepEqual(d.clip,[240,286,976,352]);
  const {interior:m,water:w}=d.peaks;
  const findRect=b=>b.map((x,j)=>x-d.clip[j%2]);
  assert.equal(m.raw.relativeY.toFixed(3),'-0.293');
  const bands=[m,w];
  return [{...pair,tag:'shelter',title:'Can a shade reveal the stair?',short:'An airship overhead',
    shots:shots('open','ship'),size:[480,180],
    caption:'Place a blue survey airship just beyond the right edge of the frame. Its hull covers part of the reflected sky.',
    look:'Follow the pale stone between the second and third blue edges. Compare the water around the foot of the staff and the dark ends at the left.',
    result:'The darkest edge improves slightly. Both prints still separate the four steps in six of ten strips. The blue of the water falls by two display levels. The shadow farther out costs much more.',
    limit:'One camera and one wave phase. The earlier indigo test uses a different host. Compare only the two columns in this table.',
    next:'Look at the reflected lower hull and the shadow on the mist before keeping this geometry.',
    readings:{title:'Across all four depths',rows:['Strips on screen','Longest run','Strips in linear light','Median weak contrast','Blue in the water','Display luma'],
      columns:readings,note:'Ten fixed strips cross all four depths. A passing strip clears 0.05 contrast at each separation. Blue and luma use 37,811 pixels over the projected flight.'}
  },{...pair,tag:'airship',title:'Where does the airship cast a shadow?',short:'A shadow on the mist',
    shots:shots('shadow-open','shadow'),size:[736,66],
    caption:'With the same airship, check the foot of the towers across the harbour.',
    look:'Look between the ferry and the marker. In the lower mist bank, the airship darkens a horizontal strip twice the width of the second measuring box.',
    result:'Leave the airship out. It reduces raw light in the darkest patch of mist by 29.3%. In the water below, the largest local drop is 9.2%.',
    limit:'Each 60 × 3 patch was selected for the strongest display loss in its region. These are local extremes. The control comes from a wider render, so the denoiser also sees a different border.',
    next:'Recheck the sun and the mist together if the camera or the shade moves.',
    sites:bands.map((q,j)=>({key:j?'sea':'mist',label:j?'Water':'Mist',name:(j?'Water':'Mist')+' · 180 pixels',
      shapes:[{rect:findRect(q.band.worstWindow)}],explain:'In this 60 × 3 patch the average display value falls by '+(-q.band.mostNegative).toFixed(2)+' levels. Raw linear light falls by '+(-100*q.raw.relativeY).toFixed(1)+'%.'})),
    readings:{title:'Two dark bands',rows:['Mist in linear light','Water in linear light','Mist on screen','Water on screen'],
      columns:[0,1].map(j=>[...bands.map(q=>q.raw.luminance[j].toFixed(5)),...bands.map(q=>q.display.luminance[j].toFixed(2))]),
      note:'Choose Mist or Water to locate the two measured areas. Both are well inside the crop. A run of 111 pixels through the mist loses more than four display levels.'}
  }];
}

function bank(){
  const place='air/reach/shore/';
  const get=key=>read(place+key+'/metrics.json').sets[1827];
  const f=get('F'),e=get('E');
  assert.equal(f.open.hash,e.open.hash);assert.equal(f.D.hash,e.D.hash);
  const items=[f.D,f.F,e.E,f.open];
  for(const entry of items){
    assert.deepEqual(entry.meta.gate,[1536,864]);
    assert.deepEqual(entry.meta.rect,[1260,396,1512,594]);
    assert.deepEqual(entry.meta.solar,[38,37]);
    assert.equal(entry.meta.seed,1827);assert.equal(entry.meta.samples,24);
    assert.deepEqual(entry.meta.device,f.open.meta.device);
    assert(!Object.values(entry.meta.lights).some(Boolean));
  }
  const wet=items.slice(0,3).map(t=>t.outer);
  for(const t of wet)assert.deepEqual(t.box,[1440,416,1504,488]);
  assert.deepEqual(wet.map(t=>Math.round(t.lower*1000)),[128,340,240]);
  const columns=items.map(({outer:t,stripes:u})=>[
    ...(t?[t.area.toFixed(5),t.peak.toFixed(3),(100*t.lower).toFixed(1)+'%',t.widthSD.toFixed(1)+' px']:['0','0','—','—']),
    u.near.mean.toFixed(3),u.middle.mean.toFixed(3),u.far.mean.toFixed(3)]);
  return [{tag:'bank',study:'air',series:'Shore mist · Day',notes:'air/reach/SHORE.md',
    size:[252,198],labels:['Raised tail · D','Low bank · F','First dip · E','Clear'],
    shots:items.map((t,i)=>[place+(i===2?'E':'F')+'/'+t.file,t.hash]),
    matches:[['At the waterline','0','1'],['Two low shapes','2','1'],['With and without mist','3','1']],
    title:'Where does sea smoke touch the cliff?',short:'Along the right bank',
    caption:'Lower the white ribbon behind the front marker until the mist rests on the water. Keep the amount of suspended material almost constant.',
    held:'A 252 × 198 crop of the same 1,536-wide harbour. Daylight, 24 samples, seed 1827. Five volume bounces. The open view removes the whole low bank.',
    look:'Start immediately to the right of the roof. Follow the white curl to the last piece of cliff. Find the gap between the mist and the water. Try First dip to see where a sharp V appeared.',
    result:'The lower bank carries 34.0% of its positive brightness change close to the water. The raised tail carries 12.8%. I prefer the broken height of F. The lower peak costs some contrast on the cliff.',
    limit:'One daylight sample set. Removing the whole mist volume also changes indirect light. The fractions describe the resulting picture.',
    next:'Compare the blue gate shaft and amber marker under Night. Check the right edge of the lamp where the change is easiest to see.',
    sites:[{key:'bank',label:'Cliff',name:'Outer 64 × 72 pixels',shapes:[{rect:[180,20,244,92]}],
      explain:'The meter divides the bank into four-pixel columns. F has a softer peak, a wider range of heights and roughly the same overall brightness change.'}],
    readings:{title:'Light and geometry at the wall',rows:['Mean positive change','Mean peak','Low share','Width variation','Near marker','Middle marker','Far marker'],
      columns,note:'Changes in linear Y are relative to the open control. Low share measures the part in the bottom 16 pixels. Width variation is the standard deviation of half-height widths. The last three readings compare adjacent ivory and blue bands.'}
  }];
}

function transfer(){
  const place='air/reach/',meter=read(place+'transfer/metrics.json');
  return ['dawn','night'].map(hour=>{
    const {D,F}=meter.pairs[hour],states=[D,F],night=hour==='night';
    for(const k of ['mood','seed','samples','size','gate','rect','solar','lights','volumeBounces',
                     'sunAngle','energy','objects','neighbours','beamState','ev','version','device'])
      assert.deepEqual(D.meta[k],F.meta[k],k);
    assert.deepEqual([D.meta.state,F.meta.state],['wall','drift']);
    assert.deepEqual(D.meta.rect,[528,300,1512,594]);
    assert.deepEqual(D.meta.solar,night?[119,29]:[22.5,8.2]);
    assert(D.meta.mood===hour&&D.meta.samples===24&&D.meta.seed===1827&&D.meta.volumeBounces===5);
    for(const t of states){
      assert.equal(t.meta.variant,meter.inputs['../'+t.meta.state+'.py']);
      assert(t.meta.relativeResidual<1e-6&&Object.values(t.meta.lights).every(Boolean));
    }
    const change=D.lamps.near.right.stops-F.lamps.near.right.stops;
    assert(change>0&&change<.053);
    assert(Math.abs(F.areas.shaft.Beam.mean-D.areas.shaft.Beam.mean)<1e-7);
    assert(Math.abs(F.lamps.near.buoys-D.lamps.near.buoys)<1e-7);
    const columns=states.map(t=>[t.lamps.near.buoys.toFixed(5),t.areas.shaft.Beam.mean.toFixed(5),
      t.areas.foot.mean.toFixed(5),t.areas.nearRight.mean.toFixed(5),
      t.lamps.near.right.stops.toFixed(3),t.lamps.near.right.codeContrast.toFixed(3),
      (t.outer.lower*100).toFixed(1)+'%',t.hull.both.toFixed(4)]);
    const at=k=>({rect:meter.boxes[k].map((n,j)=>n-D.meta.rect[j%2])});
    return {
      tag:'drift-'+hour,study:'air',series:'Shore mist · '+(night?'Night':'Dawn'),
      notes:place+'TRANSFER.md',size:D.meta.size,labels:['Raised tail · D','Low bank · F'],
      shots:states.map(t=>[place+t.file,t.hash]),matches:[['Move the mist','0','1']],
      title:night?'Can mist veil a lit buoy?':'A bank of mist in the pier shadow',
      short:night?'Amber lamp at night':'The pier at dawn',
      caption:'The tail of the bank drops behind the amber lantern. The mast, lamp and pier stay where they were.',
      held:'Both exposures use the same earlier harbour, with the original mast position and the same eight circuits. A 984 × 294 crop at 1,536 pixels, seed 1827, 24 samples and five volume bounces.',
      look:'Start with the patch just to the right of the largest lantern. Compare the shaft between the towers. The water beneath the gate is a useful check on a larger change.',
      result:'Lowering the bank costs '+change.toFixed(3)+' stops of contrast on the right of the lantern. The amber source and the blue gate shaft stay within 0.0000001 of the raised version at their two measuring windows.',
      limit:'Subtle changes in the dark rock include indirect lighting and sampling noise. The low share compares each exposure with an open control. The original host has a different layout from the current harbour.',
      next:'Keep F and repeat the shadow check when the sun moves behind the sighting ring. Keep a separate control before putting any higher fog between the towers.',
      sites:[{key:'lamp',label:'Amber lantern',name:'Near lamp and right flank',
        shapes:[at('nearCore'),at('nearRight')],explain:'The first window measures the lamp. The adjacent window measures the background. A brighter background can hide some of the contrast without dimming the lamp.'},
        {key:'shaft',label:'Blue shaft',name:'Gate light · 189 pixels',
        shapes:[at('shaft')],explain:'The reading isolates the Gate light circuit. The sky, the two distant towers and the buoy lights are excluded from this one measurement.'},
        {key:'foot',label:'Cliff base',name:'Lower edge of the cliff',shapes:[at('foot')],
        explain:'This window covers the bottom 16 pixels across the last 40 columns of the outer test area. Look for an uneven layer along the surface.'}],
      readings:{title:'Light across the bank',rows:['Buoy group · Y','Shaft group · Y','Cliff base · Y','Right flank · Y',
        'Right contrast · stops','Print contrast','Low share','Hull contrast'],columns,
        note:'Y measurements use linear light. Right contrast compares the lamp with its background. Low share is the fraction of the positive change in the bottom 16 pixels of the wider 64 × 72 window.'}
    };
  });
}

function inspection(){
  const place='water/lantern/',z=read(place+'evidence.json'),night=z.pairs.night,
        original=z.broad.pairs.night,dawn=z.pairs.dawn,low=z.standby.pair;
  assert.equal(z.day.lamp.strength,0);
  assert.equal(z.day.lamp.lit,false);
  assert.equal(z.day.lamp.lights,0);
  for(const [j,test] of [night,original,dawn,low].entries()){
    assert.equal(test.params.seed,1827);assert.equal(test.params.samples,40);
    assert.equal(test.lamp.lightgroup,'Buoys');
    assert.deepEqual(test.lamp.origin,[.49,4.86,-.1]);
    assert.equal(test.lamp.budget,j===3?8.5:68);
    assert.equal(test.regions.flight.n,37813);
    assert.equal(test.drift.Position,0);
    assert(test.drift.Normal<1e-6);
    assert.deepEqual(test.params,j<2?night.params:dawn.params);
    assert.equal(test.lamp.lights,0);
    if(j!==1)assert.deepEqual(test.lamp.colour,[.56,.60,1]);
  }
  assert.equal(dawn.regions.flight.rawY[0],low.regions.flight.rawY[0]);
  const scale=low.regions.flight.rawDelta/dawn.regions.flight.rawDelta;
  assert(Math.abs(scale-.125)<.002);
  const image=k=>[place+k+'.webp',z.plates[k+'.webp']];
  const define=atNight=>{
    const groups=atNight?[[night,0],[night,1],[original,0],[original,1]]:
                          [[dawn,0],[low,1],[dawn,1]];
    const labels=atNight?['Grille · off','Grille · on','Open hood · off','Open hood · on']:['Off','One eighth','Full'];
    const names=atNight?['night-dark','night-lit','broad-night-dark','broad-night-lit']:['dawn-dark','dawn-low','dawn-lit'];
    const columns=groups.map(([p,i])=>{
      const r=p.regions;
      return [r.flight.Y[i].toFixed(2),r.flight.rawY[i].toFixed(5),r.flight.groupY[i].toFixed(5),
         ...[r.tread1,r.tread2,r.tread3,r.tread4,r.water,r.deck].map(t=>t.Y[i].toFixed(2)),
         ''+p.highlights.all.ceiling[i?'after':'before']];
    });
    const sites=[{key:'lower',label:'Deep step',name:'Where the beam reaches the lower steps',
      shapes:[{rect:[190,87,333,135]}],
      explain:'This window marks where to look. The readings use the projected shapes of whole treads. The brighter green is light on the weed.'},
      {key:'staff',label:'Staff',name:'The five lower markings',shapes:[{rect:[469,14,500,91]}],
      explain:'The opal is submerged to the left of the steps. The staff remains unlit from within. Look at the dark marks in the reflected path.'}];
    if(!atNight)sites.push({key:'glare',label:'Sun',name:'All channel-ceiling hits',shapes:[{rect:[349,0,406,138]}],
      explain:'These highlights include 2,572 pixels with at least one channel at its maximum before the new lamp is turned on.'});
    return {
      tag:atNight?'inspection':'inspection-dawn',study:'water',series:atNight?'Fourth landing · Night':'Fourth landing · Dawn',
      notes:place+'README.md',size:[520,176],labels,shots:names.map(image),sites,
      matches:atNight?[['Switch the grille','0','1'],['Change the hood','3','1'],['Switch the open hood','2','3']]:
        [['Standby','0','1'],['Full power','0','2'],['Turn down','2','1']],
      title:atNight?'A small light below the surface':'Does the pilot still need the lamp?',
      short:atNight?'Underwater lantern':'Lantern at dawn',
      caption:atNight?'A shielded milk-glass light shines across the landing from ten centimetres below the waterline.':'Power the same grille with the rising sun reflected between the staff and the deeper steps.',
      held:'Model 10, original 22.5° dawn or 119° night, the same west mounting point, camera, water, staircase and eight other light settings. 520 × 176 crop, seed 1827 and 40 samples. The daylight circuit remains off.',
      look:atNight?'Compare both hoods with their own dark controls. In the open hood the bright green leaf draws the eye. The grille leaves the lower right edge dark.':'Follow the blue stone below the broad white streak. Turn down the lamp, then look back at the wet oak below it.',
      result:atNight?'The grille raises average brightness across the steps by 9.12 display levels. The open hood adds 21.70 and washes light across the faces. With the grille the central part of the deepest tread rises from 40 to 72.':'The lower setting delivers '+(100*scale).toFixed(1)+'% of the full increase in raw light. Full power brightens the projected flight by four display levels and the oak by just 0.03.',
      limit:atNight?'The open hood uses a warmer opal and different geometry. The top course stays in shadow even at full power. I can follow two treads and part of a third from the dock.':'The 16-bit ceilings occur within the existing solar streak. At 21° the streak moves. Do not copy the ceiling counts into the revised wide view.',
      next:'Test the wet edge and the visible amber reflection with the new dry treads in place. Keep this measured series at its original angle.',
      readings:{title:'What the light reaches',rows:['Flight · display','Flight · linear Y','Buoys · linear Y','14 cm · display',
        '35 cm · display','61 cm · display','93 cm · display','Water · display','Deck · display','Ceiling · pixels'],columns,
        note:'The flight uses 37,813 registered pixels. Tread rows cover each separate tread. A centre strip can be brighter than the average. The ceiling count spans the full image and includes any channel at the 16-bit maximum.'}
    };
  };
  return [define(true),define(false)];
}

function lee(){
  const place='water/lee/',z=read(place+'evidence.json'),record=read(place+'report.json');
  assert.equal(record.status,'verified');
  assert.deepEqual(z.overlap.criteria,[8,12,16]);
  assert.deepEqual([z.overlap.first,z.overlap.last],[758,991]);
  assert.equal(z.secondPhase.phase.step,11);
  const versions={quiet:'Original',directional:'Wall shelter',pocket:'Wind taper',bound:'Broad only'};
  return [false,true].map(later=>{
    const ids=later?['quiet','pocket']:Object.keys(versions);
    const clip=later?[600,420,1024,576]:[548,380,1024,576];
    const shots=ids.map(id=>{
      const key=(later?'later':'day')+'-'+id+'.webp';
      const run=z.runs[(later?'second/':'')+'day-'+id];
      assert.deepEqual(run.clip,clip);
      return [place+key,z.local[key]];
    });
    const columns=ids.map(id=>{
      const {display:d,raw}=later?z.shifted[id]:z.heldPhase[id];
      const q=(later?z.overlap.shifted:z.overlap.registered)[id];
      assert.equal(q.aligned[18].n,217);
      assert.equal(d.aligned.count,13);
      return [d.broad.passed12.length,d.aligned.passed12.length,d.broad.medianGap.toFixed(2),d.fixed.six.above05,raw.fixed.six.above05,
        q.broad[18].passing[1],q.aligned[18].passing[1]].map(String);
    });
    const [left,top,right,bottom]=clip;
    return {tag:later?'lee-shift':'lee',study:'water',series:later?'Second wave pattern':'Thirteenth harbour · Day',
      notes:place+'README.md',size:[right-left,bottom-top],shots,labels:ids.map(id=>versions[id]),
      matches:later?[['Wind taper','0','1']]:[['Behind the wall','0','1'],['Wind taper','0','2'],['All small waves gone','0','3']],
      title:later?'Does the calmer patch still help?':'Can the landing shelter its own steps?',
      short:later?'Second pattern':'Sheltered ripples',
      caption:later?'Advance the 21 short waves by 1.507 seconds, leaving the broad swell and every lamp fixed. Test the original slopes against the same local taper.':
        'Compare the original with a directional shadow behind the wall, a 20% taper behind the stone and a deliberately smooth limit. The five large swells remain.',
      held:'Same camera, steps, surface mesh, sun, render seed and 40 samples per pixel. All local lights off. Both crops in each pair start at the same pixel.',
      sites:[{key:'strip',label:'Stair',name:'234 columns over the landing',shapes:[{rect:[758-left,435-top,992-left,522-top]}],
        explain:'These are the horizontal limits for the sliding test. Samples inside follow either the large swells or the full wave pattern. The rectangle helps locate them.'}],
      look:'Trace the pale tread immediately below the dry tiles. Follow the darker blue ledge to the left until it disappears. Try counting the four depths before reading the results.',
      result:later?'The local taper now gives 62 successful windows against 75 for the original. Tracking the refracted gaps gives 88 and 91. I kept the original small waves.':
        'The taper raises the fixed count from 73 to 89 of 217 windows. With the masks following refraction, 98 falls to 95. Removing the ripples reverses 16 of 70 light and dark edges where the original reverses three.',
      limit:later?'This is a second arrangement of small waves at the same swell. It does not show motion through the whole harbour.':
        'Counting bright and dark strips depends on where the test starts. The 217 sliding windows overlap. A shift in the reflected sky can hide a clearer view through the water.',
      next:later?'Change the angle of view. Check whether a higher eye can read the entire flight under the same sky.':'Try the second pattern, then compare a higher eye looking down at the water.',
      readings:{title:'Readability of the four treads',columns,
        rows:['Fixed · 13 blocks','Tracked · 13 blocks','Median weakest gap','Centre · display','Centre · linear','Fixed · 217 starts','Tracked · 217 starts'],
        note:'The 18-pixel windows require all seven signed gaps above 12 display steps. Fixed windows follow the broad waves. Tracked windows also follow the fine slopes. The two centre tests require six contrasts above 5% in each of ten sections.'}};
  });
}

function workshop() {
  const result=[...bank(),...transfer(),...water(),...turned(),...facing(),...shelter(),...lee(),...inspection(),...glass(),...fluids(),...lint()];
  for(const item of result){
    item.workshop=true;
    const {size,labels,shots,readings}=item;
    assert.equal(shots.length,labels.length);
    assert.equal(size.length,2);
    assert.equal(readings.columns.length,labels.length);
    for(const column of readings.columns)assert.equal(column.length,readings.rows.length);
    assert(item.matches.length);
    for(const [name,left,right] of item.matches)assert(name&&labels[left]&&labels[right]&&left!==right);
    assert(item.notes.startsWith(item.study+'/')&&!item.notes.includes('..'));
    item.notesHash=digest(file(item.notes));
    for(const [href,hash] of shots){
      assert(href.startsWith(item.study+'/')&&!href.includes('..'));
      assert.equal(digest(file(href)),hash,href);
    }
  }
  return result;
}
module.exports={workshop};
if(require.main===module)console.log(workshop().map(r=>[r.tag,r.shots.length]));
