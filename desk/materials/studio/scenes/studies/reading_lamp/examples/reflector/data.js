/* Pair descriptions, checked against the raw camera and fixture records by pack.cjs. */
(function(host){
  'use strict';
  const fallback='dressed';
  const views={
    reading:['Room',1664,936,1],
    whole:['2×',860,1140,2],
    part:['6×',1608,1140,6,[63,419,1040,686]],
    flare:['18×',1440,1080,18],
    bulb:['Glass',1476,1080,18],
    under:['Below',1120,997,0],
    beam:['Above',1440,960,0,[734,32,456,276]]
  };
  const time={dawn:'06:15 · off',night:'00:00 · on'};
  const palette=['dawn','night'];
  const trial=(id,title,labels,records,question,caption,cue,metrics,notes)=>
    ({id,title,labels,records,question,caption,cue,metrics,notes});
  const record=(view,first,next,{hours=palette,samples=28,allow=[]}={})=>
    hours.map(stage=>{
      const stem=label=>label.includes('%')?label.replace('%',stage+'-'+view):[stage,view,label].join('-');
      return {stage,view,left:stem(first),right:stem(next),samples,allow};
    });
  const tests=[
    trial('result','The finished shade',['Second fitting','Spun bell'],[
      ...record('part','revised','dressed'),
      ...record('whole','revised','dressed'),
      ...record('flare','fitting','dressed',{samples:56}),
      ...record('bulb','revised','dressed'),
      ...record('reading','fitting','dressed'),
      ...record('under','fitting','dressed',{hours:['dawn']})
    ],'Why did the dome look stretched?',
      {dawn:'Twenty-four ribs repeated the window across the brass. One brush coordinate also stretched. A continuously rounded shoulder and shorter tool passes let the window turn smoothly across the metal.',
       night:'The pale reflection follows the curve to the blue enamel. With the lamp on, the source sits behind opal glass. Watch the light fall away where the glass meets its ring.'},
      {dawn:'Watch the right-hand window as you drag the divider. Try “Ray depth” and “More geometry” next. Neither one removed the bars on the first form.',
       night:'Compare the blue reflection at the crown and the warm strip above the stars. The original room light, exposure and lamp power stay fixed.'},
      {dawn:[['24-fold ripple','11.04 → 3.33'],['Shade triangles','405,504 → 910,080'],['Glass centre','137.47 Y′']],
       night:[['24-fold ripple','9.08 → 3.07'],['Centre Y′ ≥ 254','1,224 → 0 px'],['Down the glass','19.46 Y′']]},
      'what-changed-on-the-finished-lamp'),
    trial('turning','Shorter polishing strokes',['Circular burnish','Crossed polish'],[
      ...record('part','pearlwipe','dressed')
    ],'Does the brushing follow the dome?',
      'Shorter polishing strokes turn across the circular grain. The middle of the window still reflects cleanly. The side near the right-hand rim looks less combed, with more visible variation.',
      'Start on the warm flank of the shade, then follow a brush mark through the large window. The same 910,080 triangles carry both finishes. The glass, star band and light stay fixed.',
      {dawn:[['Right side lay','3.57° → 7.66°'],['Mean change','4.08 / 255'],['Red minus blue','54.9 → 54.6']],
       night:[['Right side lay','4.47° → 6.82°'],['Mean change','3.25 / 255'],['Red minus blue','14.2 → 14.3']]},
      'can-the-final-brush-direction-be-measured-from-the-picture'),
    trial('curve','Freeing the curve at the rail',['Early return','Continuous curve'],[
      ...record('part','arcgold','broadgold',{hours:['dawn']})
    ],'Why does the new window sweep straight down?',
      'Letting the brass out by 1 mm just above the stars removes the sharp turn in the reflection. The neck and shoulder now pick up the same light in a continuous sweep.',
      'Start at the narrow reflection on the right. Follow it down to the enamel. Both domes use the same warm lacquer, brush direction, glass, light and face count.',
      [['Rightward turn','91.9 → 0.0 px'],['Triangles each','910,080'],['Red minus blue','55.6 → 54.9']],
      'does-the-convex-curve-work-in-the-room'),
    trial('above','The brass from above',['Second fitting','Spun bell'],[
      ...record('beam','atlas-%-fitting','atlas-%-dressed',{hours:['night'],samples:32})
    ],'Does the reflection work from another angle?',
      'The earlier bell splits the light into several narrow highlights. From above, the spun bell shows a broad sweep and a small amber reflection on the left.',
      'Follow the stripe down to the blue band. Open Full frame to see the atlas. Both lamps point at the same spot. Less light escapes from the new holder and lining.',
      [['Lamp angle','0° each'],['Panel at page','+0.15%'],['Lit target patch','−10.83%']],
      'does-the-book-still-receive-the-reading-light'),
    trial('die','Same brass, different die',['Pressed ribs','Smooth die'],[
      ...record('part','dense','plain',{hours:['dawn']})
    ],'What if only the shape changes?',
      'Most of the vertical stripes disappear, even with the original brushing and the same number of faces. The pale gold survives. A trace of the old rib pattern remains in the colour.',
      'Watch the large window just above the stars. A second window still turns back on the right. Follow its reflected paths on the plot below.',
      [['Triangles each','771,840'],['24-fold ripple','11.12 → 4.38'],['Red minus blue','57.0 → 57.8']],
      'can-changing-only-the-shape-remove-the-stripes'),
    trial('satin','New finish, same ribs',['Burnished','Plain satin'],[
      ...record('part','opal','sateen',{hours:['dawn']})
    ],'Could a different finish hide the bars?',
      'The first satin finish shortens the grain, but the window still separates into long bright fingers. The middle of the brass now looks cool.',
      'Hold the metal shape fixed. The same 405,504 triangles carry both finishes. A less reflective patch between the windows still shows a stripe.',
      [['24-fold ripple','11.04 → 10.05'],['Red minus blue','56.9 → 29.2'],['First dip','85.4 → 63.2']],
      'what-does-the-satin-comparison-rule-out'),
    trial('ribs','Keeping a fine rib',['Broad ribs','Fine ribs'],[
      ...record('part','sateen','flute',{hours:['dawn']})
    ],'Could a thinner rib catch the light more naturally?',
      'The thin ribs cast less of a stripe, but a comb of sharp seams still cuts into the bright window. A broad hook remains on the right.',
      'Follow the top of the pale window. The satin and lighting stay fixed. The second stamping also uses finer sampling and a fairer curve.',
      [['24-fold ripple','10.05 → 4.65'],['Ripple at 390 px','10.14 → 4.58'],['Narrow light','3 intervals → 2']],
      'can-the-ribs-be-kept'),
    trial('blank','New finish, smooth die',['Same burnish','Plain satin'],[
      ...record('part','plain','cut',{hours:['dawn']})
    ],'Where did the gold go?',
      'The two pictures have identical geometry. A large white reflection spreads across the centre on the satin trial. The left retains a much better sense of the brass, with a long brush stroke through the window.',
      'Compare the colour just above the gold line of the star band. Then look for the bend in the narrow light at the right.',
      [['Triangles each','771,840'],['24-fold ripple','4.38 → 4.18'],['Red minus blue','57.8 → 30.4']],
      'what-does-the-satin-comparison-rule-out'),
    trial('radius','Moving the return',['Fair curve','Early return'],[
      ...record('part','faircovehand','arcguard')
    ],'What makes that angle of light?',
      'The same narrow panel turns back in the brass as the wall flares towards the rim. Moving the turn lower pushes the hook towards the edge. A bright corner survives.',
      'Trace the narrow light below the azimuth plot. Both forms carry the same brass finish. The second lamp also gains a guard around its source.',
      {dawn:[['Rightmost point','12.96 → 7.90 mm'],['Triangles each','910,080'],['Red minus blue','48.7 → 46.3']],
       night:[['Down the glass','3.52 → 17.99'],['Across','2.83 → 14.00'],['Y′ ≥ 254','0 px each']]},
      'where-does-the-reflection-bend-on-a-smooth-bell'),
    trial('arc','Shoulder in both lights',['Early return','Convex brass'],[
      ...record('part','arcguard','broadgold')
    ],'Does the new curve still work at night?',
      {dawn:'The smaller reflection loses its sharp toe and runs down to the enamel. The main window keeps more of the gold and the brushed surface beneath it.',
       night:'The pale hook becomes a single curved sweep. The centre of the glowing glass stays within a thousandth of a display level when the outside changes.'},
      'Both lamps have the same guarded source. The burnish and curve change together here. Choose “Freeing the curve at the rail” to isolate the geometry at dawn.',
      {dawn:[['Red minus blue','46.3 → 54.9'],['Near white','3% → <0.1%'],['Glass centre','151.36 → 151.34']],
       night:[['Red minus blue','11.1 → 14.2'],['Near white','0% each'],['Down the glass','17.99 each']]},
      'does-the-shape-read-under-power'),
    trial('alloy','Bringing back the warm finish',['Satin under amber','Burnished brass'],[
      ...record('part','arcguard','arcgold',{hours:['dawn']})
    ],'How does the original gold behave on the new curve?',
      'The brushing now crosses the large window and the small warm reflection on the left shows through. The hook at the right softens but the light still turns back.',
      'Both lamps have the same raised shoulder and the same glass. The burnish uses the earlier alloy and toner with measured stroke lengths and no extra tint in the old rib positions.',
      [['Red minus blue','46.3 → 55.6'],['Near white','3% → 1%'],['Triangles each','910,080']],
      'can-the-warmth-be-kept-without-the-flutes'),
    trial('pressure','Light planishing',['Spun','Planished'],[
      ...record('part','arcgold','arcgoldtaps',{hours:['dawn']})
    ],'Can shallow tool marks break up the reflection?',
      'A few short ripples appear along the edge of the warm reflection. They barely change the shape of either window. The narrow upright nick also remains.',
      'Flip between the two whole images and look just inside the light on the right. Only the metal surface moved. Colour, finish, camera and the rest of the lamp stay fixed.',
      [['Deepest strike','28.83 µm'],['Mean change','1.06 / 255'],['95% below','3.57 / 255']],
      'does-light-planishing-change-the-picture'),
    trial('amber','A stronger amber layer',['Burnished','Amber over satin'],[
      ...record('part','arcgoldtaps','arcguardtapsamber',{hours:['dawn']})
    ],'Can a second toner restore the original gold?',
      'The two finishes have similar average warmth. The stronger amber around the edges makes the white patch and the hook more conspicuous. The colour average misses this difference.',
      'Hold the small planishing marks fixed. Compare the top of the right-hand window and the boundary of the bright centre on the left.',
      [['Red minus blue','55.5 → 55.3'],['Mean luma','149.6 → 137.8'],['Near white','1.1% → 3.0%']],
      'can-an-extra-toner-recover-the-gold'),
    trial('buff','Buffing the clear coat',['Satin','Buffed'],[
      ...record('part','cut','lapped',{hours:['dawn']})
    ],'Will a finer polish help?',
      'The edge of the white patch is crisper. The narrow light now makes a sharper hook in the brass, and the centre remains pale.',
      'Start on the warm side just below the collar. The two samples have the same continuous die and colour formula. Their surface scatter and small relief differ.',
      [['Red minus blue','30.4 → 31.7'],['First dip','30.8 → 41.2'],['24-fold ripple','4.18 → 5.70']],
      'can-polishing-remove-the-hook'),
    trial('sweep','Turning the shoulder',['Ribbed','Plain satin'],[
      ...record('part','opal','cut')
    ],'Where do the long bars come from?',
      'One window breaks into several bright stripes on the first bell. A smoother, continuously curved shoulder brings the reflection back together. The satin trial also loses too much of the warm brass.',
      'Start on the metal just above the big star. The window at the right still bends sharply. The trials below separate the turning tool, the die and the finish.',
      {dawn:[['24-fold ripple','11.04 → 4.18'],['Red minus blue','56.9 → 30.4'],['Ripple at 390 px','11.26 → 3.95']],
       night:[['24-fold ripple','9.38 → 4.04'],['Red minus blue','23.8 → 0.4'],['Ripple at 390 px','9.82 → 4.02']]},
      'what-does-an-unribbed-shoulder-change'),
    trial('depth','Ray depth',['6 bounces','16 bounces'],[
      ...record('part','opal','deep-%-opal',{allow:['bounces']})
    ],'Would longer paths fix the brass?',
      'The same stripes stay in the same places. Longer paths do lift the lining inside the shade at night. The outside scarcely moves.',
      'Start at the narrow dark stroke just right of the large white window. Switch between full plates, then repeat at night.',
      {dawn:[['Glossy limit','3 → 8'],['Mean change','0.084 / 255'],['24-fold ripple','11.04 → 11.05']],
       night:[['Glossy limit','3 → 8'],['Mean change','0.104 / 255'],['24-fold ripple','9.384 → 9.383']]},
      'what-do-longer-paths-change'),
    trial('mesh','More geometry',['576 around','1,728 around'],[
      ...record('part','opal','dense',{hours:['dawn']})
    ],'Are there too few faces?',
      'The finer surface follows the die much more closely. The narrow highlights, their spacing and the dark notch on the right survive.',
      'Trace the three pale stripes above the last few stars. The polygon count includes the complete shade mesh, with the extra faces concentrated on the shoulder.',
      [['Triangles','405,504 → 771,840'],['Chord miss at 6×','0.114 → 0.013 px'],['Mean change','0.91 / 255']],
      'does-more-geometry-help'),
    trial('maps','Direction of brushing',['Projected','Arc length'],[
      ...record('part','opal','metric',{hours:['dawn']})
    ],'Does the brush stretch?',
      'One coordinate nearly stops changing as it travels around the shoulder. Measuring actual tool travel shortens the streaks in the grain. The broad window still repeats.',
      'Look for horizontal lines crossing the brown edge of the large white reflection. The ratios describe one roller field before small irregularities are added.',
      [['Median stretch','89.9 → 6.0'],['95th percentile','395 → 6.1'],['Mean change','3.85 / 255']],
      'does-the-brush-stretch'),
    trial('disk','Replacing the luminous core',['Round source','Flat disk'],[
      ...record('part','cut','cutdisk')
    ],'How much does a new source change the glass?',
      {dawn:'The cover still looks smoked. At dawn the globe is unpowered and the difference in the two interiors is very small.',
       night:'A downward-facing source darkens the glass slightly. The centre remains almost uniform with a luminous edge.'},
      'Compare the patch just inside the ring and follow it down to the centre. Both have the same brass, liner and clear outer surface.',
      {dawn:[['Glass centre','119.8 → 120.8'],['Down the glass','36.80 → 36.05'],['Across','37.45 → 37.68']],
       night:[['Glass centre','246.2 → 237.8'],['Down the glass','1.45 → 3.42'],['Across','0.49 → 1.58']]},
      'what-changes-when-the-disk-replaces-the-round-source'),
    trial('return','Curved liner and pale glass',['Clear cover','Etched cover'],[
      ...record('part','cutdisk','faircovehand')
    ],'Does the glass separate from the bowl?',
      {dawn:'A softer outer face lightens the opal. The liner returns more steeply at the mouth, casting a darker reflection there. The lower edge of the glass gets lost at small sizes.',
       night:'The lower liner gains depth. The etched face keeps colour in the light, but still varies very little across the bright centre.'},
      'Follow the silhouette below the keeper. The same disk sits inside both covers. These assemblies also differ in the shoulder and lacquer.',
      {dawn:[['Glass centre','121 → 152'],['Edge at 390 px','59.6 → 5.9'],['Lining span','1.8 → 20.9']],
       night:[['Glass centre','238 → 229'],['Down the glass','3.42 → 3.52'],['Across','1.58 → 2.83']]},
      'does-the-etched-face-give-the-globe-volume'),
    trial('opal','Only the opal finish',['Matte outer face','Polished outer face'],[
      ...record('part','broadgold','pearl',{hours:['dawn']})
    ],'Where should the white layer sit?',
      'Letting the outer glass catch a clearer reflection gives the lower edge more contrast. The centre also darkens. The small glint on the right makes the unlit glass easier to read.',
      'Start with the arc under the glass, then check the brass. The dome, its finish, the liner, the disk and the guard are identical.',
      [['Centre','151.34 → 137.47'],['Edge at 390 px','5.62 → 22.39'],['Metal change','0.001 / 255']],
      'which-part-of-the-opal-should-carry-the-frost'),
    trial('polish','Redirecting a single wipe',['Upright score','Shallow sweep'],[
      ...record('part','pearl','pearlwipe',{hours:['dawn']})
    ],'Can a scratch follow the tool?',
      'A long vertical score interrupts a circular cut just above the stars. A shorter wipe follows the metal around the shade. Most of the turning looks the same.',
      'Zoom to native size. Look just above the star where the gold meets the left edge of the brightest window. The short score alone moves.',
      [['Upright peak','9.09 → 3.66'],['Stroke width','0.14 mm'],['Glass centre','137.47 each']],
      'does-the-longer-score-belong-to-the-spinning-tool'),
    trial('cover','Pearl under both skies',['Etched face','Polished face'],[
      ...record('part','broadgold','pearlwipe')
    ],'Does the polished cover still look round?',
      {dawn:'More of the room shows in the polished face. The glass gets darker, but the glint on the right and its lower edge separate from the bowl at small sizes.',
       night:'The lower edge stays distinct when the lamp is lit. Light finds its way around the guard, leaving a soft shadow near the holder and a brighter belly.'},
      'Compare the right edge of the glass, then the narrow scratch above the stars. This pair includes one redirected polishing mark on the metal. Both lamps use the same disk and guard.',
      {dawn:[['Centre','151.34 → 137.47'],['Edge at 390 px','5.62 → 22.39'],['Upright score','9.09 → 3.66']],
       night:[['Centre','221.13 → 225.53'],['Down the glass','17.99 → 19.46'],['Y′ ≥ 254','0 px each']]},
      'which-part-of-the-opal-should-carry-the-frost'),
    trial('frost','Where to put the scatter',['Etched face','Pressed milk'],[
      ...record('part','arcguard','arcshield',{hours:['dawn']})
    ],'Does the glass hold its edge in daylight?',
      'A milky outer surface catches a small bright reflection on the right. The glass lightens, but the boundary against the pale liner fades at phone size.',
      'Follow the curve of the glass into the liner at the bottom. Switch between full images. The geometry, outer brass, guard and bowl are identical.',
      [['Glass centre','151 → 158'],['Down the glass','30.82 → 26.66'],['Edge at 390 px','5.93 → 3.30']],
      'does-more-scatter-separate-the-daylight-cover'),
    trial('seat','Opal prototype',['Second fitting','First opal'],[
      ...record('part','revised','opal')
    ],'Where does the bulb sit?',
      'The first opal trial separates the lamp, its glass and the retaining ring. A second spun sheet catches light behind the new rim. At dawn the glass is too smoky. At night the bright face still looks flat.',
      'The ring under the glass bead is real geometry. The section below shows the two separate axes and the supporting ledge.',
      {dawn:[['Glass wall','0.52 mm'],['Liner stock','0.54 mm'],['Keeper overlap','0.25 mm']],
       night:[['Centre Y′ ≥ 254','1,224 → 0 px'],['Lamp seat','0.25 mm'],['Glass wall','0.52 mm']]},
      'what-holds-the-glass')
  ];
  tests[0].views={};
  tests[0].views.flare={
    question:'Which marks belong to the metal?',
    caption:{dawn:'The earlier shoulder breaks the window into separate bars. At the same magnification, the spun bell reflects a single sweep of light, crossed by short polishing marks.',
       night:'The cool edge now follows the shoulder down from the socket. The broad reflection leaves room to see the finer lines made by turning and polishing the brass.'},
    cue:'Inspect the right of the large window, then move up to the silhouette. Open “Follow one reflection through the denoiser” below to check the grain before and after each pass.',
    metrics:{dawn:[['Native width','1,440 px'],['Samples','56 each'],['Right edge flecks','0.06 → 0.29%']],
       night:[['Native width','1,440 px'],['Samples','56 each'],['Right edge flecks','0.32 → 0.36%']]},
    notes:'what-survives-a-close-inspection-of-the-brass'
  };
  tests[0].views.whole={
    question:'Does the change survive at the desk?',
    caption:{dawn:'The repeated patches on the earlier shade still show at phone size. One continuous reflection now wraps around the bell. The neck, stars and counterweight stay in place.',
       night:'The bulb lights up inside a much darker rim. The new lamp gives up some of its halo and the page is a little dimmer. The pool of light stays on the book.'},
    cue:'Choose Full frame and try 360 or 240 px. Alternate First and Trial to compare the entire shade at one size.',
    metrics:{dawn:[['Ripple at 860 px','10.89 → 3.14'],['At 360 px','10.60 → 3.20'],['At 240 px','10.36 → 3.03']],
       night:[['Ripple at 860 px','9.05 → 2.94'],['At 360 px','8.94 → 2.93'],['At 240 px','8.79 → 2.91']]},
    notes:'does-the-dome-still-read-with-the-whole-lamp-in-view'
  };
  tests[0].views.bulb={
    question:'How does the glass sit in the rim?',
    caption:{dawn:'The keeper curls under a narrow glass bead. The window appears softly in the face. The new glass is darker and warmer in daylight.',
       night:'A small guard shades the top of the globe. The lower face stays bright. A few red channel values reach 255 even though the centre stays below the white threshold.'},
    cue:'Move the divider toward the right edge to compare the same point on the glass. Inspect the narrow shadow between the separate rolls on the left.',
    metrics:{dawn:[['Centre','176.37 → 137.17'],['Span down','23.66 → 39.16'],['Width of glass','24.8 mm']],
       night:[['Centre Y′ ≥ 254','10,800 → 0 px'],['Span down','0.06 → 19.24'],['Span across','0.02 → 13.40']]},
    notes:'where-does-the-globe-meet-the-holder'
  };
  tests[0].views.reading={
    question:'Does the brass still read across the room?',
    caption:{dawn:'The turned shade catches one broad window. At phone size the brush marks disappear. The round edge, blue band and warm reflection carry the shape.',
       night:'The smaller glowing area draws less attention to the lamp. The warm pool on the book remains clear. The earlier, brighter opening is easier to spot on a small screen.'},
    cue:'The divider starts on the lamp at the right. Alternate First and Trial to see the whole head against the sky. Both scenes keep the original globe, book and furniture.',
    metrics:{dawn:[['Ripple at 1,664 px','9.88 → 3.31'],['At 894 px','9.63 → 3.10'],['Rim at 390 px','≈ 36 px']],
       night:[['Ripple at 1,664 px','8.33 → 3.44'],['At 894 px','8.13 → 3.26'],['Rim at 390 px','≈ 36 px']]},
    notes:'how-much-remains-at-room-width'
  };
  tests[0].views.under={
    question:'What makes the dark ring under the edge?',
    caption:'Two separate sheets turn back in opposite directions. A dark gap appears between the rolls. The glass sits in a much smaller retaining ring near the middle.',
    cue:'Compare the shadow at the top of the rim, then the narrow lip holding the glass. This view uses a camera below the shade at dawn. The cutaway below shows the fit.',
    metrics:[['Liner stock','0.54 mm'],['Gap at widest roll','2.30 mm'],['Glass bearing','0.25 mm']],
    notes:'what-does-a-view-from-below-reveal'
  };
  const poses={raised:-12,atlas:0,lowered:12};
  const pairs=tests.flatMap(t=>t.records.map(r=>r.allow.length?[r.left,r.right,r.allow]:[r.left,r.right]));
  for(const p of Object.keys(poses))pairs.push([p+'-night-beam-'+fallback,p+'-dark-beam-'+fallback,['power']]);
  pairs.push(['atlas-night-beam-fitting','atlas-dark-beam-fitting',['power']],
    ['atlas-dark-beam-fitting','atlas-dark-beam-'+fallback]);
  const diagrams={
    fitting:{
      all:['The second fitting','One rolled shell carries the lining. The glass and luminous part share an object. The thin blue insert sits in a return at the mouth.'],
      lip:['The first curl','The sheet turns back on itself below the enamel. The pale inner face extends down to this edge.'],
      lamp:['One optical object','The light and the cover occupy one object. Both follow the original centre of the desk light.'],
      land:['Before the keeper','The bulb has a neck but lacks a ring supporting the shoulder of the glass here.'],
      neck:['Spun brass at the neck','The upper land connects the spun sheet to the socket. The optical axis is offset below it.']
    },
    new:{
      all:['Two axes, 6.48 mm apart','The centre of the light must stay over the atlas. A porcelain holder brings the threaded shade and offset globe together. The dashed lines show their axes.'],
      lip:['Two separate returns','The shoulder and its 0.54 mm liner end in separate curls. The rim of the liner rolls towards the protected gap between the sheets.'],
      lamp:['Light inside the cover','The luminous source sits inside a 0.52 mm wall. The glass catches room light, even when the small emitter has no power.'],
      land:['A 0.25 mm ledge','The underside of the glass bead bears on a flat ledge. The retaining ring wraps around the cover and reaches the porcelain holder.'],
      neck:['A second clamped sheet','The new liner sits under the crown of the brass bell. The retaining nut moves 0.54 mm down the same axis.']
    }
  };
  const api={views,time,tests,pairs,poses,diagrams,selected:fallback};
  if(typeof module!=='undefined')module.exports=api;
  else host.lampHead=api;
})(globalThis);
