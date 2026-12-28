# Star glass · Investigation record

[Open the study](index.html) · [Practical recipe](AGENT-GUIDE.md) · [Geometry and integration](README.md) · [Optical model and cited sources](PHYSICS.md)

The problem was to preserve the two brilliant stars, cobalt meridian and sloping scale of a working celestial recorder while giving the glass, mechanism and mount credibility at desk and inspection distances. This record follows the design work on 27 December 2026. All linked renders are local. They use the actual assembly above the press. The [workshop steps](README.md#design-log--27-december-2026) give the construction sequence.

## Does actual translucent enamel over machined silver change the reading?

[Compare the plates](examples/vitreous/index.html) · [Investigate the material and failed trials](examples/vitreous/README.md) · [Frame settings](examples/vitreous/evidence.json)

The [first dial](../../inventory/proofs/glass-scale-early.webp) had little variation in the blue. The subsequent [coated version](examples/vitreous/plates/coat-dial.webp) introduced a roll but lost its turning when reduced. The [separate enamel](examples/vitreous/plates/enamel-dial.webp) lets light return from an engraved silver blank, with a second reflection on the polish. The [section](examples/vitreous/plates/section.webp) shows the actual blank continuing behind the blue. At phone size the field’s standard deviation rose from 1.5 to 10.3 display levels. The measured gap between the white 40 and that field fell from 125.8 to 108.1.

The earliest [separate layer](examples/vitreous/plates/plain.webp) was nearly black. Changing its buried interface mattered more than reducing the dye. A first tool pass also overstated the slope. The [later test sequence](examples/vitreous/README.md#controlled-observations) records each diagnosis, including the corrected slopes, the 20 µm cutter setting, satin vernier and the remaining glare near 70°. The original builder stays available. This comparison uses the isolated [flinque builder](examples/vitreous/study.py).

## How do the recesses and the edge of the enamel affect the light?

Compare the [polished lip](examples/vitreous/qa/index.html) with the same light, silver and glass finish. The continuous roll produced a tapered highlight. A steep straight polishing pass tripled the number of bright samples at one station, while both shallower passes lost the bright line. The [measured section](examples/vitreous/index.html#trace) follows 783 stations on the two meshes. It includes the two bevels where the glass tapers to about 0.25 mm.

The [recut 10](examples/vitreous/qa/index.html#one) follows the raised face more closely. At an oblique angle the middle of the 1 moves six pixels in a 9.9 mm field. At [18× around 40](examples/vitreous/qa/index.html#figure), a rounded top on the white fill alone changes about 4% of samples by over ten display levels. The [trial record](examples/vitreous/qa/README.md) keeps the results and reproduction commands separate from the selected study.

The [combined inspection](examples/vitreous/qa/index.html#together) keeps the rounded lip. The height pattern of the fired surface stays the same, with the Bump distance reduced from 0.029 to 0.0075 mm. This cleans up the [warm reflection](examples/vitreous/qa/index.html#reflection) while retaining the silver cuts and recut opening. The optional [precision example](examples/vitreous/qa/precision.py) leaves the study defaults intact.

## Why does the white 40 look as if it floats above the blue?

The [fit experiment](examples/vitreous/qa/joint/index.html) shows an empty pocket, the fitted enamel and the same number moved 0.18 mm outward. The real separation exposed the warm sidewall. The seated copy also had a dark band beside the zero. This band continued beyond the very short exposed lip.

The [cut](examples/vitreous/qa/joint/index.html#cut) passes through the actual meshes. The 80 µm white fill sits 35 µm below the rim. A second firing is the intended bond. The design has no lock or separate glue layer. The [triangle checks](examples/vitreous/qa/joint/README.md#why-a-shared-outline-can-still-differ-inside) found a small discrepancy inside matching sidewalls and resolved it in the inspection copy by changing the shared diagonals.

At the [predicted reflection](examples/vitreous/qa/joint/index.html#paths), adding the ivory to the vacant pocket darkened 83% of the sampled positions by over five display levels. In the adjacent open glass the figure was 4%. The result is consistent with the silver reflecting the underside of the number. The light paths use ideal normals. The actual room render includes roughness and absorption. See the [limits and method](examples/vitreous/qa/joint/README.md).

## How did the mount, hoop clearances and vernier change?

| Evidence | Observation | Decision |
| --- | --- | --- |
| [Original room](../../frames/0615-off.webp) · [isolated original](plates/original.webp) | A crossing wire ran through the glass. The blue meridian hit two brass rings in 94 and 22 polygon pairs. The spindle met the glass in another 28. The old 240 marks were 1.5° apart. | Separate the hoops by radius and terminate each half on a real journal. Carry the optical wall on a flat bearing pad. Replace the decorative index with a captured vernier. |
| [First reconstruction](plates/pilot.webp) | The structure read as a cage but the slider blended into it. Reflected lights competed with the twin stars. | Preserve the silhouette. Introduce a pale moving rule against a dark dial. Rework the fork and press socket. |
| [First register](plates/pilot-register.webp) | The sixth interval aligned with 40° but the closer view clipped a star. The bronze finish still lost contrast in a wide view. | Move the sightline and lighten the insert. Lock the 34.6° example. |
| [First complete build](plates/first-build.webp) | The back of the dial and the room panelling competed with the stars. A wash helped, but the result still resembled a smooth bead suspended in thin wires. | Develop the rear sky, open a real slot between metal rails and enlarge the bearing cheek. |
| [First map](plates/mapped-early.webp) | At room size, a white net and peripheral specks competed with both gold figures. Three narrow rows of cuts looked frosted. | Break the polar net and retain two broad staggered rows of physical facets. Distinguish the two near lights from the deeper map. |

The pilot images differ in framing, sample count or construction. These historical images support design decisions only. They are not single-variable tests. The earliest exact builders were not retained.

## Which shoulder, constellation and grip treatments helped?

The first brief used `pbr`, `contact` and `specular` from the local [Concepts library](../../../concepts/index.html). The follow-up search returned `wear`, `contact`, `specular` and `hierarchy`. These are inspection prompts. The renderer implements the geometry and shaders directly. The [first-generation controls](index.html#methods) preserve the earlier object.

| Comparison | Fixed conditions | Observation | Inference and choice |
| --- | --- | --- | --- |
| `height` + `specular` · [smooth](plates/method-transit-without-facets.webp) / [cut](plates/method-transit.webp) · [room control](plates/method-detail-without-facets.webp) / [room cut](plates/method-detail.webp) | Bench 736² at 8 samples, room 396 × 324 at 9. Both use the same settings within their pair. | A continuous blue band on the lower right broke into shaded planes and narrow glints. | Retain broad cuts. The treatment changed both the bevel geometry and its finish. |
| `hierarchy` + `noise` · [crowded](plates/method-transit-without-quiet.webp) / [cleared](plates/method-transit.webp) · [room control](plates/method-detail-without-quiet.webp) / [room cleared](plates/method-detail.webp) | Same gate and light. Removed 47 of 311 seeded flecks after sampling. Every retained fleck stayed in place. | Mean adjacent contrast beside the eastern figure fell 33.42 → 21.86 on the bench, 32.08 → 31.17 in the room. A reflection still touched the outer point. | Keep the local clearing. Its effect is much smaller in the room. It cannot remove a real reflection. |
| `wear` + `roughness` · [uniform](plates/method-crown-without-wear.webp) / [rubbed](plates/method-crown.webp) | Identical geometry, 21 changed material bindings, 846 × 564 at 10 samples. | Raised areas on the winding head and retaining fingers separated from the deeper brown grooves. | Keep selective polish. A whole-object change to roughness would also brighten protected areas. |

[Checkpoint preserved before the physical investigation](plates/cut-checkpoint.webp). This version solved the crossed hoops but still had nearly straight-through transmission at the centre, a flat white pair and a graphic-looking dial.

## Was the problem too few polygons?

The following five frames use the same native 528 × 432 border of the 1280 × 720 room camera, 06:15, lamp off, seed 23, 32 samples, 1 EV and identical denoising and encoding. The [test notes](PHYSICS.md#matching-the-geometry-and-lighting) contain the measurement definitions. Each number counts evaluated triangles in the upper assembly. The press and other scenery are excluded.

| Pass | Changed from previous row | Measured or observed | Decision |
| --- | --- | --- | --- |
| [Cut checkpoint](plates/physics-detail-checkpoint.webp) | Starting geometry, 567,524 triangles | The two stellar discs were clipped white and the main glass read like a shallow display. | Preserve as the control. |
| [Curve density](plates/physics-detail-density.webp) | 421 resampled meshes, 1,537,314 triangles. Identical material assignments. | Peak sampled silhouette error fell from 0.159 to 0.014 px. The cheek chord error fell from 0.006506 to 0.001627 mm. Independent inspection found little visible change in the room. | Keep finer curves for close work. Reject density alone as the explanation for weak optical depth. |
| [Bare crown](plates/physics-detail-refraction.webp) | Only the glazing material changed. Same vertices, emitters and pigment. | The lower facets deepened. A rectangular reflection obscured the upper constellation. Median encoded luma below the gold lines rose from 66.0 to 168.2. | Keep internal reflection and absorption. Reject the bare viewing face for this light. |
| [Coated face](plates/physics-detail-coating.webp) | Only the film on the clear cover changed. | Luma in the same patch fell to 66.1. The upper figure was visible again. The old stars still had very bright, flat crosshairs. | Keep the coating. Test the illuminants and metal separately. |
| [First combined physical pass](plates/physics-detail-combined.webp) | Opal emission profiles, darker backing and machined metal | The window softened behind the chart and the star colours separated. Median luma in the same patch was 76.6. A warm glint beside the lower-right figure remained. | Adopt the physical wall. Reopen the mounting of the stars and the reading face under magnification. This row combines changes. |

## Where did density make a visible difference?

[Coarse grip](plates/physics-knurl-checkpoint.webp) → [finer grip](plates/physics-knurl-density.webp). Same gilding, 7.8 mm field, 170 mm from the target, 888 × 592 pixels, 40 samples, seed 23, same 0.65 EV bench light. Zoom in on the upper-left edge of the white reflection. The control cuts the highlight abruptly and has a long angular step in the lower outline. The finer surface rounds the highlight and shortens the flats. The twenty grip lands alone went from 3,520 to 11,320 triangles. The support underneath went from 2,396 to 9,116. This is the reason to keep the extra angular samples at the grip, even though the same change was barely visible in the room.

## What makes the grip look turned?

[Finer grip](plates/physics-knurl-density.webp) → [machined brass](plates/physics-knurl-metal.webp). Identical geometry and camera, 888 × 592 at 40 samples. The initial specular patch looks beaten. The new finish shows fine circumferential grooves continuing through the roll into the valley below. All 336 affected metal bindings change together, so this test isolates a finish system. It does not isolate a particular noise input. The final [wider mechanism](plates/crown.webp) and [7.8 mm frame](plates/knurl.webp) include the subsequent engraving and optical refinement.

## Did a thin film solve the glare?

Compare the [bare](plates/physics-detail-refraction.webp) and [coated](plates/physics-detail-coating.webp) images with identical stars. The film restored the opening between the two upper gold lines without changing the brightness of either emitter. The [physical notes](PHYSICS.md#optical-stack) give the index, attenuation and film settings.

The glare patch is x = 285…329, y = 154…165, measured in 8-bit output by [check_views.py](check_views.py). It describes the image at those pixels. It is not a laboratory measurement of coating transmission. Material assignment equality does not imply identical local curvature shading on two different meshes.

## What did the 18× room camera reveal about the glaze?

The 18× inspection revealed that the red pointer partly covered the zero and threw a second triangular shadow. The pale plate and dark finish looked featureless. [The first fired version](plates/register18-draft.webp) sank the pointer and the figures. It kept the reading clear, but the broad pigment variation resembled paper. The first review flagged excessive mottling. An independent review reached the same conclusion. [The revised 18× view](plates/fired-register18.webp) reduces the contribution of the large clouds and gives more of the surface response to polished glass. These are successive passes under the same camera. The later pass also includes the stellar seats.

## Does more roughness make the blue scale read as enamel?

The [early room review](../../inventory/proofs/glass-scale-early.webp) showed the raised zero, a triangular shadow and an apparently unlit blue surface. The [fired checkpoint](plates/fired-register18.webp) corrected those engraving defects. At a phone width of 390 pixels the face still looked printed. Its three sampled regions all read about 28–29 on a 0–255 display luma scale. The earlier reference was about 22 across all three. That is a comparison of successive builds, without assuming that changing roughness caused the difference.

[The shared sampling sweep](../../edition/qa/SAMPLING.md) held the earlier assembly fixed. The blue sample differed by only 0.18 RGB levels on average between 12 and 112 samples per pixel. The bronze channel differed by 0.87. Increasing the sample count helped the trim but did not recover broad shape on the face. The next trials use the 18× registered room rays at 06:15 with the lamp off. Each 896 × 640 region starts 362 px right and 18 px down in the 1584 × 1152 inspection gate. Use the same 32-pixel guard, seed 23, AgX +1 EV, 24 samples and denoising throughout unless specifically testing the denoiser. The measurement in [check_dial.py](check_dial.py) samples three 35 × 13 px parallelograms at 42.5° along the blue face, clear of the white line, nearest diamond and cut strokes. The long axes follow the arc locally. These are output pixel values, not photometric measurements.

[Control](plates/finish-fired.webp) → [roughness only](plates/finish-rough.webp). Adding 0.125 to the linked roughness inputs broadened the white reflections along both gold rolls. It raised the three blue regions from 28.8, 29.0, 28.8 to 34.6, 34.8, 34.8. The standard deviation of an empty blue patch fell from 1.82 to 0.98. Rejected. The field looked even flatter. Both are Cycles path-traced images. WebP conversion at quality 94 changed that patch by an average of just 0.86 and 0.60 levels respectively. The flat field was also present before compression.

## Did denoising erase the reflection?

[Filtering disabled](plates/finish-fired-raw.webp) → [filtered](plates/finish-fired.webp). Both have 24 samples, with CPU path tracing on the unfiltered version and CUDA on the filtered one. The first is a rendered, tone-mapped plate with glow, without denoising. The patch standard deviation falls from 4.07 to 1.82. The three broad blue regions were at 27.6, 28.1 and 27.8 before filtering. The unfiltered plate has noise at the lip and in the background. Neither image has a bright upper roll. With no change in exposure or AgX look, the next hypothesis to test was the path to the lights.

## What was the scale actually reflecting?

[Room](plates/finish-fired.webp) → [room with a diagnostic strip](plates/finish-fired-strip.webp). The strip on the ideal mirror ray lit a broad zone over 40° and lifted the brown channel. At 42.5° the three measurements were 41.6, 40.6 and 39.6. [A separate ray-direction inspection](../../edition/qa/REFLECTIONS.md) found the floor on 4,477 of 4,544 sampled blue mirror rays and 322 of 337 bronze rays. Those intersections describe ideal mirror directions. They do not measure diffuse lighting or the contribution of the full rough reflection. See the [light probe specification](PHYSICS.md#a-light-that-misses-the-blue-scale).

The diagnostic strip is absent from every deployed component. The probe was rendered by the CPU after the display device failed during the first attempt. The process returned an error on shutdown after saving the CPU frame. The PNG and encoded frame decoded and agreed to within 0.80 luma levels on average over the comparison patch. The three principal profile and roughness controls used Cycles CUDA. This lighting test establishes a visible response, without attributing small pixel differences to a single cause.

## Can the curved scale find the existing light?

[Original profile](plates/finish-fired.webp) → [rolled profile](plates/finish-rolled.webp). Same material graphs and room rig. Introducing an asymmetric 0.366 mm rise behind the numbers and a 0.115 mm scoop in the bronze revealed a soft highlight above 40°. The three blue regions now measured 46.7, 26.0 and 29.0. The crown creates a low-frequency change that survives reducing the image. A little texture by itself had failed to do this. The central bronze strip became darker along one edge and lighter toward the other.

The [independent audit](check_roll.py) confirmed 38 closed meshes including all the numbered inserts and the tick group. Across the 36 computational seams, 1,116 matching knots join the engraving tiles into a single surface. The measured rise was 0.366028 mm and the cove was 0.114990 mm deep. All 19,715 pocket floor polygons matched their fills. Maximum normal error at 340,524 outer corners was 0.04358°. The largest division centre error was 0.00001871°. All 36 applied diamonds contact the roll.

## Does the blue need a second surface response?

[Rolled, old finish](plates/finish-rolled.webp) → [silver ground and coloured glaze](plates/finish-glaze.webp). Same geometry. Separate the tool traces under the glaze and the reflections of the polish above them. The 42.5° measurements became 64.8, 38.8 and 41.7. The shoulder survives at small size while the circumferential feed is mainly visible at full size. The bronze channel shows a copper-coloured shoulder, a dark return and two bright edges. Both gold beads keep the same section. This pass also altered the carriage metal. It did not change the turned grip.

## Why did the diamond resemble an orange flag?

The [first glaze](plates/glaze-register18.webp) tilted the small gold plates to sit on the curve. The brightest metal roll caught the entire window, but the flat top of the right-hand lozenge saw mostly one orange reflection. [Four cut shoulders](plates/finish-pins.webp) helped. Their first grain was too broad for a 2.10 mm marker. [The finer result](plates/finish-final.webp) keeps a bright upper edge, shaded left facet and a rubbed centre. The markers sit in the same tangent planes, extending from −0.190 to +0.092 mm relative to the blank. The original diamond and revised pin share their footprint. The new one uses explicit planar cuts in place of a many-segment edge modifier.

On the fixed ring, the ink-scale number fills also received a 0.045 mm Cycles bevel **in the normal shader**, with a warmer edge tint. Their physical walls and pocket depths were already present. The effect on the small ivory text is slight at 18×. The angle of the seated marker and its polished cut are the dominant differences. The last two pictures include other finish changes and are not an isolated test of one bevel.

## How can the ivory vernier lose its paper appearance?

[First glaze](plates/glaze-register18.webp) → [final registered plate](plates/register18.webp). At native size the first revised carriage had broad, wood-like streaks and a chalky white rectangle between the screws. Halving the contribution of the broken film, narrowing its grain from 0.172 to 0.126 mm and cutting its relief scale from 0.0078 to 0.0042 mm gave the lands a finer brush. The lower plate now has a rounded seat for the three smaller numbers. The 0.178 mm rise enters at −17.30, peaks at −14.60 and returns to the nominal cylinder at −13.35. Neither the zero reference nor any graduated tick moves. The ivory polish shares a shallow flow with a softly silvered base. Metal coverage approximates a mixture of opaque enamel and silver visible through it.

The glint crosses between the ticks and 0, 5 and 10. A view of the [whole reading](plates/register5.webp) and the [oblique bench macro](plates/dial.webp) help distinguish the reflection from an extra graduation. The rear seat, both end caps, 732 pocket-floor polygons, all six closed moving meshes and the 0.249975 mm pointer gap passed [the moving audit](check_roll.py). The two screw settings clear the plate ends by 0.40678 mm and 0.06070 mm in the tested assembly. These are geometric measurements before any manufacturing tolerances.

## What remains visible on a phone?

Display each 1584 × 1152 inspection at 390 px wide. [Early](../../inventory/proofs/glass-scale-early.webp) → [flat fired](plates/fired-register18.webp) → [first glaze](plates/glaze-register18.webp) → [final](plates/register18.webp). At the approximately 53.7 mm field, 0.10 mm spans only 0.73 display pixels. Fine turning alone is inadequate. The final blue shoulder, centre and tick land read 65.1, 39.0 and 42.0 compared with 28.6, 28.5 and 27.9 on the flat fired plate. Two small patches on the lower insert, at native (1000,733) and (1012,766), went from less than a level apart to 189.3 and 178.6. The measurements use Lanczos reduction and 8-bit display luma. Browser downsampling may differ. The broad upper roll and smaller pale reflection beneath the graduations both survived in the offline browser at 390 px.

## How did the cut-in numerals and pointer affect the reading?

[The reading camera](plates/vernier.webp) shows zero slightly beyond 34°. The [25 mm view](plates/dial.webp) shows the coincidence against 40° and a thin wall at the tick mouths. The original outline extraction created crossed strokes in several Cinzel numerals. Resolving their winding before wrapping the stock retained the counters in 0 and 4. A 0.030 mm eased opening gives each tick a visible lip. The 0.045 mm bevel on the new pointer leaves a measured gap of 0.249975 mm to zero. The angle check works on actual fill vertices.

## What changed at the jewel and grip?

[Winding head](plates/crown.webp) → [stepped jewel seat](plates/collet.webp) → [single grip land](plates/knurl.webp). A 32 mm first framing cropped both the upper screw and the lower stone. The 54 mm camera keeps all three screw heads in view. The close angle exposed a segmented chase on each jaw, corrected with a sampled cubic. Two half-head meshes originally missed the common turning frame. They now share a spindle. The garnet uses its metal cup as a backing. Very close views still show finite facets in the depths of the grip.

## How can the stars sit at different depths inside the glass?

The [original pair](examples/orrery/plates/held-0615-off-desk.webp) has real depth, but two bright discs and continuous trails flatten the scene. The [pierced bowl](examples/orrery/plates/vault-0615-off-desk.webp) reveals a curved back. The two main lights still look like indicators on black posts. A [pointer ring](examples/orrery/plates/rete-0615-off-desk.webp) blocks a rear aperture. A [shared carrier](examples/orrery/plates/orbit-0615-off-pair.webp) clears the stems but leaves plain centres.

[Equal flutes](examples/orrery/plates/flute-0615-off-pair.webp) resemble badges. [Cut inclusions](examples/orrery/plates/spark-0615-off-pair.webp) lose colour at the core. A [shade](examples/orrery/plates/eclipse-0615-off-desk.webp) cuts into the deeper light, but [short pointers](examples/orrery/plates/chart-0615-off-desk.webp) leave the figures hard to trace.

The [linked pair](examples/orrery/plates/almanac-0615-off-desk.webp) has five folds in one mirror and six in the other. Eight metal bridges and four breaks follow two runs from [the printed strip](examples/orrery/index.html#paper). Both stars and the arc survive a 390 px [room](examples/orrery/plates/almanac-0615-off-room.webp). The last blue point meets a room reflection at the right. [Inclining its support](examples/orrery/index.html#terminal) frees the point at the cost of a shorter link. The [18× panel test](examples/orrery/index.html#edge) locates the broad lower reflection on the blue star. One patch darkens from 219 to 141 out of 255 while an upper ray stays at 243.

Look at the [6× return](examples/orrery/plates/almanac-0615-off-pair.webp), then [move the eye](examples/orrery/index.html#move). At 3× the marker and a light behind it move by −64.77 and +60.78 px. Two ray paths recover their depths within 0.17 mm. The brighter primary targets have more biased centres. The larger error is 1.80 mm. [Construction and failures](examples/orrery/INVESTIGATION.md) · [Recipe](examples/orrery/AGENT-GUIDE.md).

## How do the star lights sit inside the optical wall?

[Full optic](plates/crystal.webp) → [warm opal](plates/opal.webp). White spikes looked like a drawing across the first enlarged bead. The final body has four turned seat sectors and two opposed pairs of retaining clips. A curved lead keeps the connecting wire clear of the face and the end markers away from the tips. The two bead centres and the outer cage remain in place. The opals still use an authored luminous profile. This is a fixed optical display with no simulated light source electronics or orbital drive.

## What survives at 560, 360 and 240 px?

Use [Display size](index.html#sizes) to compare the unmodified instrument and the present one. Both square plates have a 425 mm field and use 32 samples and seed 23. At 560 px, the blue arc, three-jaw jewel, gold figure on each side of the star path and numeral groups along the scale remain distinct. At 360 px, the cool left lamp and warm right lamp still separate. The red cheek anchors the mechanism. At 240 px, I can identify the two stars, sloping dial and carriage but cannot judge a tenth of a degree. The return near 70° also costs some contrast. Use [the reading camera](plates/vernier.webp) or the exact saved value at that size.

[The image check](check_views.py) projects both fixed star positions. It subtracts the median brightness in a 14–23 mm annulus from the median within 3.35 mm of each star centre. At widths of 560, 360 and 240 the original returned (160,160), (158,160), (155,159). The revision returned (200,209), (201,207), (196,212). This test measures local separation. A partly masked seat can still pass it, as the [prism cut](plates/prism.webp) demonstrates near the right star.

I also inspected the [wrist mechanism](../../../../../../output/nocturne/Wrist-instrument.webp) and [station lens](../../../../../../output/nocturne/Station-lens.webp) at 360 px width. Both landscape crops have fewer competing centres. Their hands or amber lens dominate at once. The wider profile of this cage and its two lights require a darker peripheral field. Its small rule is a secondary reading, with less visual authority than the watch hand. At high magnification compare the stepped jewel seat and return highlights here with the screws holding the station glass.

## How does it read in the actual room?

[Room](plates/room.webp) → [5×](plates/register5.webp) → [18×](plates/register18.webp). The room gate holds 1664 × 936 pixels at 24 samples, with the original book, lamp and lower press. The 5× and 18× gates are native Cycles renders with the same eye and ray directions. The 5× frame shows both opal seats, the interrupted chart, the clear lower-right shoulder and the meeting of the scales. At 18× the lower highlight remains clear of the tick line. The amber strip still overlaps some markings near 70° in the wider views.

The two core-minus-surround measurements were 191 and 197 at full room width and 189 and 196 at 960 px width. At 960 × 540 the first shared pilot showed a broad clear belt with the background visible through the stars. The later dark shoulder and stepped red bearing separate the sky and mechanical layers more clearly. That earlier pilot included other revised objects at a different rendering resolution. This last judgement compares appearance at the same display width. It is not a controlled material trial.

## What is in the final build?

The final 573 identities remain stable. The fired checkpoint contains 1,735,698 evaluated triangles. The additional geometry belongs to the two recessed rule faces and their markings, three smoothed jaw lines, the two optical seats and higher-resolution pearls and inclusions. The rolled profile and first glazed build both have 1,829,640 triangles. Explicit facets on the lozenges replace dense rounded-edge modifiers. Together with the new ivory roll they bring the production build to 1,819,324 triangles. The final crop and the first combined physical pass represent different stages. Use the [current room](plates/room.webp) for the final silhouette and lighting.

## How can another agent verify or reuse the study?

The [reproduction commands](README.md#reproduce-from-studio) and [physical trial commands](PHYSICS.md#commands-from-studio) run locally. The [desktop and phone check](check-page.cjs) tests all 501 vernier values, saved JSON, invalid entries, image dimensions, matched pairs, native zoom steps and the comparison dividers with the browser offline. [Geometry checks](check.py) include the original interferences, both glass cuts, journal fits, contacts and a conservative full-motion bound. [Trial checks](check_physics.py) test the separate optical and machining comparisons. The [handoff](README.md) lists the approximations, links to the clock studies and the limits of these checks.
