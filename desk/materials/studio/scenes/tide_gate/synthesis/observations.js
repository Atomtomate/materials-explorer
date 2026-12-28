'use strict';
// A and B have the same camera. Measurements refer to the specific study named
// here, even when the coordinator later replaces the main harbour view.
const observations=[
  {
    key:'air', name:'Mist', subject:'Marine haze', title:'A brighter mist can reveal a darker hull',
    finding:'The ribbon behind the ferry doubled in brightness while the hull stood out more clearly. Stronger forward scattering changed how much light reached the eye along these two paths.',
    scope:'Isolated ferry · Dawn at 25°', samples:'24 samples · Seed 173',
    cue:'Compare the dark blue hull with the water on either side. Then follow the pale band behind the cabin.',
    above:['Scattering g = 0.68','air/plates/control.webp','A low dark ferry against a dim band of sea smoke.'],
    below:['Scattering g = 0.87','air/plates/angle.webp','The hull stands out more sharply below a brighter ribbon of mist.'],
    readings:[['Hull contrast','0.417','0.517'],['Ribbon Y','0.550','1.125']],
    method:'The phase parameter g controls how strongly light scatters forward. The mist geometry and extinction stay fixed. Hull contrast is one minus hull Y divided by the average of both flanks. Y measures scene-linear luminance before the display transform.',
    limit:'A distant stripe may cover just three pixels per patch in the inlet. Check it at higher sampling before attributing a change to the mist.',
    next:'At fourfold sampling the revised bank improves far-stripe contrast by 0.033 on both daylight seeds. Compare white and blue separately.',
    record:'../air/OPTICS.md', evidence:'INVESTIGATION.md#t1--why-the-ferry-and-the-ribbon-can-both-stand-out',
    recipe:'t1--the-ferry-disappears-in-front-of-a-bright-ribbon'
  },
  {
    key:'sky', name:'Cloud', subject:'Broken cloud', title:'A brighter gap can let less sun through',
    finding:'Filling the gap with a billow made it look almost three times brighter against the blue sky. On a white surface below, direct light fell by 95%.',
    scope:'Isolated cloud · Dawn at 25°', samples:'48 samples · Seed 173',
    cue:'Look for the blue opening in the cloud on the right. The two smaller strips show what reached a white receiver below.',
    above:['Open gap','sky/plates/open.webp','A blue hole through the right-hand bank against a uniform sky.'],
    below:['Extra billow','sky/plates/closed.webp','A pale billow fills most of the opening.'],
    secondary:[['sky/plates/meter-open.webp','Sunlit strip with cloud shadows.'],['sky/plates/meter-closed.webp','The white receiver darkens in the path below the billow.']],
    readings:[['Opening Y','0.291','0.858'],['Receiver Y','0.15837','0.00829']],
    method:'The camera pair omits the visible sun and halo. A separate pair replaces the sea with a white diffuse plane, sets the world to black and removes indirect bounces. The receiver reading is the mean over a 4 × 4 m patch. Both readings use scene-linear luminance Y.',
    limit:'The 22.5° harbour sun follows a different route. In the first harbour bank, rays crossing a cloud envelope encountered negligible density.',
    next:'Try the 22.5° harbour sun. Adding one cloud costs 84.5% of direct light at the reflection point and 63% across the wider plane.',
    record:'../sky/README.md', evidence:'INVESTIGATION.md#t2--where-the-cloud-sends-the-light',
    recipe:'t2--the-cloud-looks-bright-but-the-sea-goes-dark'
  },
  {
    key:'water', name:'Water', subject:'Submerged steps', title:'The average hides the last step',
    finding:'The new finish more than doubled the average contrast of four submerged edges. The fourth edge lost 82% of its contrast. A mean score would reward a change that makes the last step harder to find.',
    scope:'Harbour crop · Day', samples:'24 samples · Seed 1827',
    cue:'Start at the striped staff. Trace the blue edges from the foreground to the deepest part of the shelf.',
    above:['Original shelf','water/assembly/day-base.webp','Four pale submerged bands behind a striped depth staff.'],
    below:['Changed finish','water/assembly/day-finish.webp','A vivid blue front edge and a very faint last band on the same submerged stair.'],
    readings:[['Mean contrast','0.0411','0.0966'],['First edge','0.0613','0.2009'],['Fourth edge','0.0307','0.0056']],
    method:'These are displayed contrasts. Divide the stone minus tile difference by their sum, then give each of the four treads equal weight. The finish changes surface materials and water coefficients together while keeping the layout and wave phase fixed.',
    limit:'The 81 sampling positions on each tread use a flat-water projection. Ripples can move the visible marking away from that line.',
    next:'Switch on the inspection lamp at night. The last tread stands out, but only one narrow stretch clears both tests for all four steps.',
    record:'../water/ASSEMBLY.md', evidence:'HARBOUR.md#t3--counting-four-submerged-steps',
    recipe:'t3--a-submerged-edge-is-missing'
  },
  {
    key:'glass', name:'Glass', subject:'Cut glass', title:'Moving the cuts restores the scale',
    finding:'Starting the cuts five degrees farther from the front restored all 15 marks on the right of the chart. The side reflections remained. Another five degrees recovered no additional marks.',
    scope:'Oblique chart · Camera orbit 35°', samples:'32 samples · Seed 173', portrait:true,
    cue:'Follow the gold marks just above the horizontal point on the right. The same marks stay intact on the left.',
    above:['Cuts start at 50°','glass/review/plates/bench-angle.original.webp','The scale splits near the right point of a star chart inside a glass sphere.'],
    below:['Cuts start at 55°','glass/review/plates/shift-angle.plus5.webp','The right scale closes into one continuous ring.'],
    readings:[['Right marks','10 / 15','15 / 15'],['Right contrast','0.554','0.878'],['Split scans','25 / 151','0 / 151']],
    method:'The chart, light and camera are fixed. The start of the outer facets moves on a 2.5° mesh. The mark count uses a 20-code rise in the print. Split bands use a 40-code threshold on the 151 scans. Contrast uses linear light.',
    limit:'The camera orbit describes where the viewer sits. Incidence varies across the sphere. In the harbour the displayed star edge stayed near 0.154 at all three settings.',
    next:'The cool rear surface separates the points in all three harbour views. The same nine pixels of the bevel stand out at both dawn bearings.',
    record:'../glass/REVIEW.md', evidence:'HARBOUR.md#t4--edge-reflections-and-the-scale',
    recipe:'t4--glare-hides-the-compass-points'
  },
  {
    key:'signal', name:'Jewel', subject:'Local emission', title:'The star lights the ivory beside it',
    finding:'Turning on the star increased blue at all 469 sampled ivory pixels. The nearer patch gained about twice as much as the farther one. Two small empty-sky controls stayed unchanged.',
    scope:'Bare instrument · Dawn', samples:'48 samples · Seed 171', portrait:true,
    cue:'Look to the left of the star’s tip. Compare the inner edge of the ivory crescent with its outer side.',
    above:['Emission off','signal/plates/control.webp','Unlit facets surrounded by an ivory crescent.'],
    below:['Emission on','signal/plates/field.webp','Blue light spills from the star onto the ivory near its tip.'],
    readings:[['Blue at 174 mm','0.2700','0.4779'],['Blue at 224 mm','0.2707','0.3725']],
    method:'The complete cut jewel stays in place. Only emission changes. Subtract the unlit mean blue channel from the lit mean on each ivory patch. The gains are 0.2079 and 0.1018 in scene-linear values. No bloom is used in this pair.',
    limit:'This tests light reaching the scale. The instantaneous switch says nothing about how a material absorbs ultraviolet light or how long it glows.',
    next:'Check the star with the reading lamp off. In six fitted switch pairs all 303 ivory pixels gained blue. The nearby amber patch comes mainly from the lamp.',
    record:'../signal/README.md', evidence:'HARBOUR.md#t5--blue-facets-and-the-fitted-signal',
    recipe:'t5--the-star-shines-but-the-scale-appears-unlit'
  },
  {
    key:'fluids', name:'Fluids', subject:'Working liquids', title:'A visible liquid can still be hard to read',
    finding:'The revised backlight restored the aqua column from the left. At the specified 1,024-pixel alignment neither design separated any of the six sampled graduations. At 1,600 pixels the revision separated all six.',
    scope:'Instrument crop · Night · 30° left', samples:'24 samples · Seed 1827', portrait:true,
    cue:'Look first at the aqua liquid on the left. Now look for the narrow gaps between the marks on the central scale.',
    above:['Original backing','fluids/plates/host/night-left-stock.webp','The aqua liquid is nearly dark with the original backing.'],
    below:['Curved backing and lit rule','fluids/plates/host/night-left-arc.webp','The aqua column glows evenly beside a bright rule and an amber column.'],
    readings:[['Aqua Y','0.00474','0.24518'],['Marks at 1,024','0 / 6','0 / 6'],['Marks at 1,600','4 / 6','6 / 6']],
    method:'Aqua Y measures scene-linear luminance in the filled tube. The two smaller views use square averages of the detailed print at the parent pixel positions. A mark needs contrast of at least 0.25 and a lightness gap of ten or more.',
    limit:'The small sizes are estimates. Across 6,400 pixel alignments at 1,024 wide, the revised left view averaged 4.42 marks. Every tested alignment passed at 1,600.',
    next:'Check hue and lightness separately. The dense sleeve makes the oil too dark from the left at night. At dawn the aqua column loses colour from the front.',
    record:'../fluids/CARTRIDGE.md', evidence:'HARBOUR.md#t6--reading-the-aqua-column-from-the-side',
    recipe:'t6--the-colour-is-clear-but-the-level-is-ambiguous'
  },
  {
    key:'dust', name:'Lint', subject:'Suspended dust', title:'The shaft and the sparks have different causes',
    finding:'Opening the shutter brightened the shaft sevenfold. Fine suspension alone produced almost all of the mean change. Individual fibres still made bright points that the mean could barely register.',
    scope:'Assembled hoist · Dawn at 22.5°', samples:'112 samples · Seed 1827',
    cue:'Follow the diagonal shaft across the dark wood, then compare the strip just above it. The fibres stay in place.',
    above:['Shutter closed','plates/locker-0.webp','The shutter screens direct sunlight in the oak hoist.'],
    below:['Shutter open','plates/locker-1.webp','A diagonal shaft with bright glints crosses the wooden interior.'],
    readings:[['Shaft Y','0.00283','0.01983'],['Strip above Y','0.00223','0.00250'],['Clear shaft Y','0.00084','0.00084']],
    method:'The shutter moves 64 mm. Each strip covers 17,712 pixels. The clear comparison repeats this movement without either population of dust. Y measures scene-linear luminance. Separate volume-only controls distinguish the diffuse shaft from individual points.',
    limit:'With the shutter closed, the same 26 of 31 sites passed at full and half width after matching the viewing angle and pixel area. Knowing where to measure helps.',
    next:'Separate the sky from indirect sunlight. Together, natural paths account for over 99.9% of the signed signal at the 31 sites.',
    record:'../LOCKER.md', evidence:'HARBOUR.md#t7--fine-suspension-and-individual-fibres',
    recipe:'t7--a-bright-fleck-might-be-noise'
  }
];
if(typeof module!=='undefined') module.exports=observations;
