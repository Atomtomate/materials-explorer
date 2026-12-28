# Reading lamp · investigation record

The working question was how to make a small brass task lamp believable on the writing desk, then at the distance of a screw head. The evidence below comes from native Cycles renders and evaluated Blender geometry in the standalone study. Historical pilots record decisions, often with several simultaneous changes. Matched comparisons identify what was held constant. See the [agent guide](AGENT-GUIDE.md) for a short working recipe and the [handoff](README.md) for settings, camera coordinates, source references and tests.

## Why did the original lamp need a different arm?

**Evidence.** [Original profile](evidence/profile-original.webp) · [Dawn](evidence/dawn-original.webp) · [Midnight](evidence/night-original.webp) · [Original holder with shade removed](evidence/socket-original.webp).

**Observed.** The original fixed lamp comprised 21 pieces and 9,500 evaluated vertices. Its weight extended 71.83 px beyond the right edge at the 1,672 px room gate. The original audit measured 16.05 mm from the nearest bulb vertex to the socket and flagged 392 intersecting polygon pairs across two shade surfaces. That count alone cannot show whether a manufacturing overlap was intended.

**Decision.** Preserve the foot and optical centres. Return the glass neck to the holder and join the two faces of the shade in one hollow mesh. Rake the weight down and back to keep it inside the room gate. The [first compact assembly](review/sparse-profile.webp) already solves the broad composition. Later resolution tests address smaller features.

## Where did the moving parts collide?

**Test.** Hold the desk, room eye, cup, ball centre at zero and end stops fixed. Sweep the arm in one-degree steps and vary weight reach. Inspect the hidden cheek as well as the visible silhouette.

**Observed.** The first shortened arm reached the rear gland from −12° to −8°. A shallower rake relieved it but left little space by the stem at 70 mm. These were construction checks. There is no separate retained picture of the first collision. The final [raised](evidence/profile-raised.webp) and [lowered](evidence/profile-lowered.webp) plates show the corrected shape.

**Decision.** Set the crank 20 mm back, reduce the cheek and trim the union. At 70 mm reach and −12° the closest sampled ferrule-to-cheek gap is 0.608 mm. At 82 mm the worst room margin is still +6.59 px. The support circle keeps 384 contacts with a peak vertical error of 0.000002 mm. This establishes sampled fit, without a dynamic load or friction test. See [measurements](README.md#checks-and-measurements).

## Which graduations describe a real setting?

**Evidence.** [Full scale](review/full-scale.webp) · [Full scale at the raised stop](review/full-scale-raised.webp) · [Sparse scale](review/sparse-pivot.webp) · [Both final stops](index.html#view=pivot&ref=raised&frame=lowered).

**Observed.** Most marks on the full ring could never reach the fixed pointer. The earlier floor also caught the bright strip across the middle of the screw. It looked proud from this camera.

**Decision.** Show only 24° of effective travel on the reading edge. The upper moving tongue spans ±5°. The fixed shoulders start at ±17°. A central diamond, four short divisions and two longer silver end bars pass the stationary tip below. The narrow interrupted side arcs have no tick value. Measured index error at seven readings stayed below 0.000001°. Maximum sampled stop-plane error including overruns was 0.000011 mm. The sight line is oblique, so read the numerical angle for precision.

## Why did the first screw look painted?

**Evidence.** [Two flat halves](review/flat-head.webp) · [Bright slot floor](review/full-scale.webp) · [Turned replacement](review/sparse-pivot.webp) · [Earlier macro](review/close-clutch.webp) · [Final joint](evidence/form/clutch-c.webp) · [Oblique small bolt](review/bolt.webp).

**Observed.** The original replacement used a large bright disk and an open cut. Reducing the diameter gave the boss a visible shoulder. Cutting a finite slot improved the ends, but a bright floor could still appear raised. The oblique 12 mm field through the right-hand fastener separates the near lip, end walls and dark floor.

**Decision.** Keep the centre Ø8.6 head with a Ø0.8 end mill path 6.4 mm long overall. The floor is 0.76 mm below the two shoulder probes. Apply the same turned section at smaller scale on the stop and foot screws. Their measured depths are 0.276 and 0.353 mm. The oblique test supports keeping that depth. A darker floor is sufficient. Extend the bearing under the centre screw to the 3.79 mm seat bore. A 96-ray check verifies actual support.

## Does the light follow the arm?

**Test.** The unchanged room runner supplies a 52 × 52 mm area source, bulb and interior emission. Attach the existing panel to the moving frame only for posed examples. Keep the midnight rig, camera, spread, power, atlas and all other objects fixed. [Compare both beam limits](index.html#view=beam&ref=raised&frame=lowered).

**Observed.** The ray meets the curved page at X = 212.11, 307.86 and 371.63 mm from raised through level to lowered. The flat desk intersections are different. The panel is 2.232 mm clear of the glass, with at least 8.174 mm radial margin in the aperture. The broad illumination covers more than the centre ray.

**Decision.** Use the actual panel transform. A ray parallel to the shell axis would miss the original point on the atlas. Preserve the 0° alignment with no adapter in the normal drop-in. The [beam table](README.md#adjustment-and-light) records both intersections and the [display meter](meter.cjs) samples the saved page images.

## What did the Concepts controls change?

**Test.** The following five images preserve the *earlier* sparse-pivot recipes. These are native 1,152 × 768, eight-sample bench controls at 0° and 76 mm. Within each pair, the lights and materials remain identical except for the named intervention. Probe values are display luma codes out of 255 after AgX and WebP, so they depend on the sampled patch.

| Intervention | Observed on the sparse version | Decision |
| --- | --- | --- |
| [Brass waist](review/sparse-shade-unbanded.webp) to [blue waist](review/sparse-shade.webp) | The absolute difference between two nearby skirt and band samples rose from 6.43 to 54.70. | Preserve a continuous colour cue at room size. |
| [Clean](review/sparse-pivot-clean.webp) to [oxide mask](review/sparse-pivot.webp) | One cheek fell from 197.85 to 181.23, while the other stayed near 194. | Keep broken reflections but locate deposits more carefully in the later finish. |
| [Strip absent](review/sparse-pivot-nostrip.webp) to [strip present](review/sparse-pivot.webp) | Mean cheek-to-slot contrast rose from 83.69 to 108.97. | Keep the strip on the inspection bench. Leave the room lights untouched. |

**Limit.** Those readings describe the archived version only. The [current controls](index.html#methods) and [measurement notes](README.md#three-controlled-tests-from-concepts) use the latest finish. Probe a new location if a design moves the slot. The [wrist study](../../../../../../output/nocturne/Wrist-instrument.webp) provided the comparison for distinguishing the dial, metal shoulder and tool cut.

## Did those three methods still work on the final lamp?

**Test.** Repeat the [bench controls](index.html#methods) with the final die. Keep the same probes. Add two sets of 19 points, each on a lower quarter-circle of radius 26 px at the two smaller bolts. The circles stay fixed across [clean](evidence/pivot-clean.webp), [oxidised](evidence/pivot-atlas.webp) and [strip absent](evidence/pivot-nostrip.webp). Use `meter.cjs --methods` from this directory.

**Observed.** The difference in luma between waist and bell goes from 16.10 in the [brass-only control](evidence/shade-unbanded.webp) to 78.26 in the [blue treatment](evidence/shade-atlas.webp). The strip increases the centre slot contrast from 93.29 to 115.50. Deposits affect the centre screw much less than in the earlier recipe. Turning them off raises this contrast by just 0.05. They do affect the contact areas. Restoring them darkens the lower edges of the stop bolt seats by 31.57 and 35.07 points.

**Decision.** Retain the blue, the temporary strip for inspection and the selective seam treatment. The new oxide test refutes the old explanation about the centre screw. Keep both controls and report them separately. These probes measure the rendered region, including any visible background.

## Where did more triangles actually help?

**Test.** [Head A](evidence/form/head-a.webp) · [Head B](evidence/form/head-b.webp) · [Pivot A](evidence/form/pivot-a.webp) · [Pivot B](evidence/form/pivot-b.webp). Both have the revised continuous sections, finish, seed 23, exposure +1, 32 samples and 1,440 × 960 output within each camera. The earlier 185,752-triangle checkpoint had a different physical edge and is deliberately excluded from this pair.

**Measured.** The 283,236-triangle sampling becomes 1,009,236. Across mutually exposed probes, peak projected neck error falls from 2.135 to 0.0382 px. The crank falls from 8.898 to 0.0221 px. The rib crest normal error falls from 1.053° to 0.174°. These are geometric measurements before filtering. The [density script](density.py) includes the evaluated curves, modifiers and split normals.

**Observed.** The strongest easy-to-see improvements are the teeth of the socket collar and the sides of the adjustment wheel. The crescent-shaped outer hem already reads well in A. At Ø108.44, the 288-sided circle had about 0.019 px of sag in the head field.

**Decision.** Keep the rounder elbows, 576 angular samples through the flutes and the denser axial stations. Leave the central screw at 12,600 triangles. Adding triangles alone did little to separate the grey scale from the white marks or the bulb from the lining.

## How did the brass respond when the mesh stayed fixed?

**Test.** [Head B/C](form.html#view=head&pair=bc) · [Pivot B/C](form.html#view=pivot&pair=bc) · [Desk B/C](form.html#view=desk&pair=bc). Geometry digests and normals match on all 72 parts. Material graphs change on 57. The [first turning](review/first-turning.webp) is a historical reference, outside the controlled pair.

**Observed.** Concentric marks appear on the centre screw and the drum catches a finer, directional reflection in C. The lacquered bell breaks the window highlight across the shallow ribs. The darker dial separates the pale marks. C loses some of B’s rich amber warmth and the dial approaches black. The [first coating attempt](review/pilot-pivot.webp) had a warm grey veil over the entire blue face.

**Decision.** Keep satin blue on the reading surface and a glossier coat on the trim. Use local radial tangents on turned stock, axial grain on the stem and a polished isotropic film where the tube bends. The comparison tests a combined finish. It cannot attribute a pixel change to anisotropy alone. See [construction and material sources](README.md#shop-references).

## Does a denser mesh make a visible difference at the desk?

**Test.** [Desk A](evidence/form/desk-a.webp) · [Desk B](evidence/form/desk-b.webp) · [Desk C](evidence/form/desk-c.webp). Repeat A/B and B/C with the original 19:45 room, fixed camera and lamp on. Use 1,296 × 864 and 24 samples per pixel. The [meter](meter.cjs) counts pixels where the mean absolute difference over R, G and B is at least 10 of 255 codes.

| Region | Denser mesh A → B | Changed finish B → C |
| --- | ---: | ---: |
| Head | 2.94% | 14.96% |
| Pivot | 4.69% | 25.09% |
| Desk | 1.01% | 3.62% |

**Observed.** The bend immediately under the wheel becomes smoother. The material trial also lifts the bright arc on the elbow and changes the shape and colour of the window in the brass. At the desk the illuminated paper, chair and window dominate the frame. Most of the image changes little. These proportions cover the full plate, including background and residual sampling differences. They do not measure perceived quality.

**Decision.** Keep the denser bends because the microscope and silhouette both reveal them. For the broad fields, judge the reflection and glaze trial separately. A difference in the number of pixels with changed brightness cannot prove a particular surface is the right one.

## What did the camera find under the rolled lip?

**Evidence.** [Earlier hem](review/close-hem.webp) · [Control C hem](evidence/form/hem-c.webp) · [Earlier socket](review/close-seat.webp) · [Control C socket](evidence/form/seat-c.webp).

**Observed.** Flat caps spanning the skirt triangulated across the curve. Some tips looked lifted. The original dot-to-lozenge arc gap was approximately 0.006 mm. A flat brass shoulder also gave little clue that the grip had distinct hollows. The higher-resolution camera exposed these issues after the larger shape already read well.

**Decision.** Use a single 0.8 mm nominal reflector wall and a hollow 240° return. Fit 96 closed motifs to the cone, each through five profile rings. Widen the two nominal gaps to 0.137 and 0.272 mm. Give the 56-tooth grip darker roots and polished crests. Extend the Ø20 socket land to support the entire 1.31 mm clamp. These changes include physical reconstruction and shading changes together.

**Verification at C.** [The detail check](check_detail.py) isolates 24 stars, 48 diamonds and 24 dots. In C their crowns stood 0.150–0.151 mm proud and their bases seated 0.047–0.053 mm below the cone, measured radially. Eighteen front-facing intervals inside the perspective hem frame projected to 1.53–8.70 px at 1,320 px wide. The projection bounds say nothing about edge contrast or occlusion. The later crown test changes the radius of this surface.

## How much orange peel belongs on fired enamel?

**Test.** Compare [smooth hem](review/hem-smooth.webp) with [fired hem](review/hem-fired.webp) and [smooth sleeve](review/seat-smooth.webp) with [fired sleeve](review/seat-fired.webp). Each pair uses 804 × 536, 16 samples, the same native perspective and the same metal. The rougher [first hem](review/pebbled-hem.webp) and [first sleeve](review/pebbled-seat.webp) were six-sample pilots with the previous amber optics.

**Observed.** The early ripple resembled leather at the left of the hem and across the sleeve. The smooth version produces the cleanest uninterrupted reflection. The retained version perturbs only the grazing highlight strongly enough to see while leaving the stars and teeth distinct.

**Decision.** Keep field lengths of 0.232 and 0.47 mm. Scale their height contribution to 52% of the first attempt. Keep the meniscus and restrict deposits to within 0.30 mm of the edges. At the desk this texture becomes difficult to resolve. Its job is to break the glint under close inspection.

## Why was the bulb orange with the lamp off?

**Test.** Compare [amber at dawn](review/unlit-amber.webp) with [pale at dawn](review/unlit-cream.webp). Repeat with [amber at midnight](review/lit-amber.webp) and [pale at midnight](review/lit-cream.webp). Each is a native 1,056 × 704 render at 16 samples through the same 198 px region of the original gate. Within a pair only the glass and lining treatment changes.

**Observation.** The inherited materials use warm pigment as well as warm emission. At zero emission the globe and lining remained similar orange values. The white outer surface and pale matte reflector separate at dawn. The night view retains a bright globe inside a warmer rim.

**Decision.** Keep the host emitter on the core and upper crown. The local envelope and reflector read those two strengths independently through native single-property drivers. A test after the room builds checks full, zero, half and full power again. The area source remains unchanged. This tests the room appearance and property connections. It does not measure optical efficiency.

## Why did the blue band still look flat at 18×?

**Evidence.** [Original chat view](../../inventory/proofs/lamp-hem-early.webp) · [Ceramic control](evidence/finish/dawn-current.webp) · [Control with a strip](evidence/finish/rake-current.webp). The early image is a historical reference from a shared room build. The local matched trials keep the other objects at their original settings. The camera rays match, but do not attribute every early-to-control difference to the lamp alone.

**Observed.** The new reflector clearly separates from the frosted bulb. The left edge of the large cool highlight on the blue, just above the gilt dot, shows a soft ripple in the ceramic control. The interior of the reflection is still nearly uniform. In a clear patch between stars, the standard deviation of displayed luma is 0.95 in the early frame and 1.03 in the control on a 0–255 scale. The broad brass field already shows the room window, with much less detail in its brightest portion.

**Test.** Inspect the actual shader connections. The control drives both blue normals from one bump. The brass routes separate bumps to the base and coat and uses a radial Z tangent. Unit object scale and equal X and Y extents avoid an elliptical tangent field on the shell. Compare the same blue surface with one 15 × 265 mm strip added at a distance of 320 mm. It reflects at a point between the second full star and the next round dot. In the [lighting comparison](finish.html#finish=current&left=dawn&right=rake) a warmer patch enters the bell and a narrow ripple appears on the dark blue. A geometric reflection probe also puts the broad centre of the blue inside the projected Desk sky panel. That probe ignores occlusion and roughness. It does not measure the contribution to a pixel.

**Inference.** Cycles is already tracing the room. A broad source gives adjacent points similar light to reflect even when their normals differ slightly. The small variation in the middle is present before WebP encoding too. In the control the standard deviation at that patch is 0.97 on the denoised PNG. Encoding changes luma there by a mean absolute 0.61. An isolated mark 0.1 mm across covers about 1.3 pixels when the whole frame is 894 px wide and 0.6 px at 390. Inspect the surface at both sizes before deciding to add smaller marks.

## What did more roughness do by itself?

**Test.** [Ceramic control vs roughness only](finish.html#light=dawn&left=current&right=rough). Increase both base and coat roughness by 0.095, clamped to 0–1, on the blue and broad brass only. Keep the existing spatial variations, colour, oxide, normals, coat weights, tangent, bevels, gilding, rolled edge and all lighting fixed. The native camera in [finish.py](finish.py) samples the room rectangle (1378, 356, 88, 66) at 18×. Output is 1584 × 1188 after cropping the denoiser guard. All new macro pairs use 12 fixed samples, seed 23, six bounces, CPU Cycles with denoising, AgX Medium High Contrast at +1 EV and quality 96 WebP.

**Observed.** In [the rough plate](evidence/finish/dawn-rough.webp) the field between the window shapes bleeds into its neighbours. The left flank of the blue reflection loses definition. At 894 px width the luma spread in that region falls from 25.44 to 16.83. The centre barely changes, from 1.03 to 1.08. The shadow to bright patch difference on the brass falls from 129.81 to 115.04. At 390 px the blue flank shows the same trend, from 25.41 to 16.85.

**Decision.** Reject a uniform roughness increase. Turning and surface shape are harder to see and the broad patch remains. The [meter](meter-finish.cjs) samples fixed star-free areas, measuring SD and a short vertical luma difference. These values apply to the displayed view. Higher spread alone is not evidence that a material looks real.

## Did denoising remove the material?

**Test.** In C, turn only Cycles denoising off, retaining 12 samples per pixel and seed 23. Compare the [unfiltered](review/raw-crop.webp) and [denoised](review/filtered-crop.webp) native 768 × 504 crops. These start at (560, 394) in the 18× frame. Both come from the corresponding PNGs. The measurements below use the full gates with the same masks as the other trials. Recreate both with the optional [diagnostic commands](README.md#reproduction).

**Observed.** The unfiltered view has grain all over the image. In the clear central blue, PNG luma SD rises from 0.97 to 6.63. The mean absolute vertical difference at a 10 px offset rises from 0.72 to 7.33. On the full WebPs reduced to 390 px the spread reaches only 1.48 without the filter, compared with 0.99 in denoised C and 6.62 in denoised F.

**Inference.** The filter clearly removes fine variation. The extra grain on C disappears rapidly on reduction. It does not explain the wide gradient on the curved sample or substitute for it. This single seed and sample budget cannot distinguish every lost surface mark from residual noise. Keep denoising fixed for the material decisions and check independent bench detail at 32 samples.

## What survives when the highlight covers half the enamel?

**Test.** Try [polished lips at dawn](evidence/finish/dawn-formed.webp), then [the same surface with the strip](evidence/finish/rake-formed.webp). D changes the shallow borders and both finishes together. Use [the physical references](README.md#shop-references) to check where a buffed edge catches light and how the blue varies under a clear surface. Reopen the Concepts records with `'{"concepts":{"ids":["roughness","specular","height","wear"]}}' | node composer/cli.cjs catalog -`.

**Observed.** The 0.072 mm lips introduce a narrow copper glint above the blue at left. The broad brass reflection retains the window bars and fine turning while a longer interrupted streak crosses their edges. At 390 px the mean short vertical luma difference in the darker brass increases from 2.45 in C to 2.97 in D. The bright brass barely changes, from 1.51 to 1.53. The blue away from the window shows clearer depth, but the centre of the reflection is still pale and even. Its luma SD rises only from 0.99 to 1.70. Independent review preferred D to the rougher surface and identified the same issue at the two central stars.

**Decision.** Keep D’s brass. A common 1.09 mm polishing field in radius and height coordinates varies roughness in the metal and lacquer, plus a small deflection of the coat normal. Preserve the bright window. On the blue, keep the separate ground and clear-coat normals, 1.06–2.1 mm flow and real transition into each border. Test a wider change in the physical section before increasing fine ripple. D does not isolate a single shader input.

## Can an actual crown bend that reflection?

**Test.** [Lips against crown](finish.html#light=dawn&left=formed&right=pooled) · [Raking strip on the crown](evidence/finish/rake-pooled.webp). In E keep the materials, ribs, curl and both bright borders fixed. Change the conical field to a shallow parabola. The radial rise in millimetres is `0.255 × (1 − ((h + 1.60) / 3.21)²)` between axial heights −4.81 and +1.61. Add 39 intermediate meridian samples. The same function carries every gilt vertex, including the long star tips.

**Observed.** In [the dawn crown](evidence/finish/dawn-pooled.webp) the window curves across the width of the band. A secondary warm diagonal appears near the lower edge. The centre has a larger detectable range under the same sky. The stars remain almost white at the centre of the reflected window.

| Clear blue inside the reflected panel, luma SD | Native | 894 px | 390 px |
| --- | ---: | ---: | ---: |
| Earlier shared capture | 0.95 | 0.91 | 0.86 |
| C · Straight | 1.03 | 1.03 | 0.99 |
| C plus 0.095 roughness | 1.07 | 1.08 | 1.00 |
| D · Formed edges and finish | 1.73 | 1.73 | 1.70 |
| E · Crown | 6.59 | 6.60 | 6.65 |
| F · Facets | 6.60 | 6.61 | 6.62 |

**Decision.** Retain the crown. The width of the reflected gradient carries a cue at 390 px even when individual marks are hard to see. These are standard deviations of displayed luma in two strips inside X = 941–1120 px, following the arc and avoiding the gilt. They depend on the sampled view, tone curve and the location of the lights. See [the exact masks](meter-finish.cjs). The roughly constant value between E and F checks that the next revision leaves this cue intact.

## How do the two bright stars regain their facets?

**Test.** [Round and struck stars](finish.html#light=dawn&left=pooled&right=coined) · [Extra strip](evidence/finish/rake-coined.webp) · [Independent hem camera](review/hem-final.webp). Hold E’s glaze, crown, brass, strip position, dots and diamonds. In F divide each eight-point star into sixteen reflecting faces. Raise its centre from 0.150 to 0.226 mm. Set sharp normals at the radial folds while keeping the edge eased.

**Observed.** At 894 px the two hubs previously read almost as solid white. Their 10th to 90th percentile luma spans were 8.57 and 1.86. In [the struck version](evidence/finish/dawn-coined.webp) the spans are 55.72 and 61.59. The meter uses 10-source-pixel radius discs at (860, 719) and (1213, 799). The new facets pick up different warm and cool values on either side of the centre. The borders, return and turning remain continuous.

**Verification.** All 96 closed motifs have positive volume. No self-intersections were detected. All 1,728 perimeter vertices measured 0.04714–0.04794 mm inside the actual curved surface. In the 42 mm hem camera 17 front-facing gaps project to 1.64–8.76 px. Nominal spacing on the underlying cone is unchanged. At the proud centre the radius is 51.655 mm and the arc gaps are 0.13763 and 0.27347 mm.

**Decision and cost.** Use F in `study.build(m)`. The placement and pose checks pass with 542,706 vertices and 1,084,116 evaluated triangles. Only `shade` and `shade.chasing` change geometry from C. Only `shade` changes materials, in slots 2 and 3. At 390 px the central pair is fainter against the pale blue and the dots can attract the eye first. Keep that compromise because the stars now show real reflected planes at 894 px. The blue under a broad cool source still looks paler than the sheltered portion.

## Which view should decide the result?

**Evidence.** The [first desk camera](review/oblique-desk.webp) looked across the desk from a new angle. Its background put the bend against the chair and the stem beside the cup handle. The [registered desk crop](evidence/form/desk-c.webp) keeps the original eye, with the lamp framed against the outside sky.

**Observed at the final setting.** The [2× room view](evidence/finish/whole-dawn-production.webp) fits the foot, weight and cup. The [6× part view](evidence/finish/part-dawn-production.webp) separates the end stops, lower index and joint teeth. The narrow warm reflection at the right still brightens a few stars strongly. At [18×](evidence/finish/dawn-coined.webp) the cold window is visible behind the two main stars. The [42 mm bench close-up](review/hem-final.webp) gives the same facets a warmer, darker surround. Comparing the tested camera points at multiple depths gave maximum projection discrepancies of 0.00032, 0.00064 and 0.00231 output pixels at 2×, 6× and 18×.

**Decision.** Use the registered eye for room judgements and the neutral bench for attribution. Check the [whole lamp at 240 px](index.html#view=profile&frame=atlas&width=240) before judging individual glints. Use [the native macros](form.html) for the actual joints. A room image cannot verify the depth of a screw floor. A macro cannot verify whether the weight still fits the room. The [limits](README.md#limits) apply to all versions, including sampled clearance, electrical construction, preload and heat.

## What is the control for the second fitting?

A close inspection reopened the study after F. The specific concern was a broad blue field that still lost depth under the skylight. The reflection on the sheet above it and the scale of detail at the actual desk mattered as much as the star itself. I kept F and the old CPU proofs. A new series compares F, called `release` below, with the second fitting under the same Cycles lights and camera. The unmodified observatory lamp is older than either of these. See the [earlier controls](index.html#view=profile&ref=original&frame=atlas).

**Conditions.** The new pilots use Blender 5.2.6 LTS, Cycles CUDA, 20 samples per pixel, seed 23, fixed sampling, six bounces, OpenImageDenoise and AgX Medium High Contrast at +1 EV. The original room rig stays in the room. A native 13× pilot uses the same ray window as the later 18× shot, with a different pixel count. The 13× shade field is 1144 × 858 with a peak registration discrepancy of 0.00158 output pixels. The first bench pilots are 1116 pixels wide. All measurements here use the indicated images at their own sizes. The study contains original renders only.

**Inspection order.** See the [control under the window](evidence/fitting/pilot-dawn-macro-release.webp), [same fitting on the bench](evidence/fitting/pilot-bench-hem-release.webp) and [foot of the pivot](evidence/fitting/pilot-bench-brake-release.webp). Use the camera and specular reflection methods to locate large highlights first. Then test the roughness and wear methods in object coordinates. The occlusion test is geometric. No screen-space ageing or multiplied ambient occlusion pass is used.

## Why keep the window on the frosted glass?

**Reference.** [Marvin Pipkin’s lamp patent](https://patents.google.com/patent/US1687510A/en) describes an inside frost with a smooth outside. It suggests two different reflection scales on the globe. This interpretation uses a diffusing lobe under an IOR 1.51 outer coat. A very shallow second normal follows the large blown form. It is an appearance approximation on the existing envelope. The host core, neck position, reflector attachment and 52 × 52 mm panel stay registered.

**Paired 13× pilots.** The table reports mean displayed luma on the 1066 × 780 WebPs. [The probe](fitting-meter.cjs) samples two 18 × 18 patches on the pane and flank, plus two 38 × 25 patches clear of the seam. A bright reflection need not have the same location at another viewing angle.

| Under the same dawn light | Pane minus flank | Globe minus lining |
| --- | ---: | ---: |
| [F](evidence/fitting/pilot-dawn-bulb-release.webp) | 3.24 | 57.19 |
| [Clear coat over the diffusing surface](evidence/fitting/pilot-dawn-bulb-cool.webp) | 6.91 | 56.43 |
| [Same globe, white lining](evidence/fitting/pilot-dawn-bulb-cool-white.webp) | 7.15 | 42.22 |
| [Same globe, ivory into the curl](evidence/fitting/pilot-dawn-bulb-cool-ivory.webp) | 7.23 | 61.99 |

**Negative result.** A second, short vertical step across the window changed sign from +2.56 to −1.69. Its magnitude went down. A single edge sample would have missed the new reflected pane on the lower half of the glass. The [16 percent transmission test](evidence/fitting/pilot-dawn-bulb-clear-white.webp) gave little visible improvement over the coated globe.

**The black seam.** Both white trials have a line of dark speckles between the metal return and the lining. In [optics.py](examples/fitting/optics.py), the white material deliberately mixes a brown deposit around local height −6.15, half width 0.85. It survives the change in transmission. The ivory pass moves the mask into the curl at −6.78, narrows it to 0.46 and scales it by 0.32. The pale enamel reaches the inner lip. This changes coating and face assignment on the same closed geometry. The narrow dark stipple disappears at 520 px. I retained the ivory version. The original lining material remains in use on 576 inner crown faces. Both new surfaces follow the original emission sockets.

## How much relief can live under one blue coat?

**Physical cues.** [Jaeger-LeCoultre’s enamel dials](https://www.jaeger-lecoultre.com/kw-en/news/watchmaking/reverso-tribute-enamel-hidden-treasures) and [the wavy ground under blue lacquer on Calibre 948](https://press.jaeger-lecoultre.com/introducing-the-master-grande-tradition-calibre-948/) offer two ways to keep a continuous reflection over a cut ground. The brass lamp uses its own geometry. The pattern follows the local azimuth and millimetre height, with 48 repeats around the 24 roses. It moves with the arm.

**First trials.** The [deep wave](evidence/fitting/pilot-dawn-macro-moire-alloy.webp) competed with the star points. This test also replaced the brass with bare alloy. The [diamond field](evidence/fitting/pilot-dawn-macro-linen.webp) holds the brass fixed and is still too busy. In the [42 mm bench field](evidence/fitting/pilot-bench-hem-facet-satin-cool-ivory.webp) the quieter diamond treatment almost vanished. These are selection trials. Comparing the [honey and wave](evidence/fitting/pilot-bench-hem-wave-honey-cool-ivory.webp) to the [finer cut with a different toner](evidence/fitting/pilot-bench-hem-veil-rubbed-cool-ivory.webp) does not isolate a metal response.

**Decision.** The [0.315 mm pitch](evidence/fitting/pilot-dawn-macro-wave-rubbed-swage-coin-ivory-cool.webp) with a 0.036 mm bump input made the reflected sky look corrugated. I favoured the [0.277 mm pitch](evidence/fitting/pilot-dawn-macro-veil-inset-coin-struck-tinted-swage-ivory-cool.webp) with a 0.019 input. Both use a 0.76 strength on the ground normal alone. The values describe shader inputs. They are not measurements of cut depth. The actual 0.255 mm crown and the polished rails of F still control the large reflection.

## Which part of the warm reflection comes from the finish?

**Basis.** [Querry’s Cu70Zn30 optical constants](https://refractiveindex.info/database/data/other/alloys/Cu-Zn/nk/Querry-Cu70Zn30.yml) at 630, 550 and 460 nm give `n = (0.445, 0.527, 0.994)` and `k = (3.522, 2.765, 1.883)`. The bare coupon on the complete shade feeds those values into the [Metallic BSDF physical conductor](https://docs.blender.org/UATEST/manual/en/dev/render/shader_nodes/shader/metallic.html) in Cycles. The three wavelengths are an RGB approximation. For the lacquered trials, [metal.py](examples/fitting/metal.py) estimates reflectance at a metal to film boundary of index 1.49 and applies a deliberately warm transmission colour. The film colour and wear are design choices. [P. E. Guerin’s brass finishes](https://www.peguerin.com/finishes.php) distinguish directional brushing, burnishing and lacquer protection. [Louis Poulsen’s brass notes](https://www.louispoulsen.com/en/about-us/materials/brass) describe the practical difference between protected and exposed lamp brass.

**Controlled change.** Compare [toner and fine turning](evidence/fitting/pilot-dawn-macro-veil-inset-coin-struck-tinted-swage-ivory-cool.webp) with [the same field after burnishing](evidence/fitting/pilot-dawn-macro-veil-inset-coin-struck-burnished-swage-ivory-cool.webp). The same die, star treatment, glass, light and camera remain in place. Normal, roughness and small interruptions change in the finishing pass. A 1.48 mm field follows the roller. A second 1.06 mm pass crosses it. Finer 0.112 mm streaks interrupt the film under that pass. Tiny pits affect colour, height and roughness together.

**Observed.** The first treatment restored a warm sheet around the cool reflection. The second interrupted the window edges with short horizontal bands. The highlights stayed broad. At 894 px the cuts remain visible through the left reflection. At 390 px the large transition from warm shoulder to pale window carries most of the difference. Under the [bench strips](evidence/fitting/pilot-bench-hem-veil-inset-coin-struck-burnished-swage-ivory-cool.webp) the warm finish can approach copper. I favoured the burnished version under the actual sky.

**Isolated verification at 18×.** Return to F, including its original stars, enamel and bulb. Change only the brass sheet shader. The registered 06:15 OFF view uses 1584 × 1188, CUDA, 28 fixed samples, seed 23, AgX at +1 EV. The centre of the group of shoulder ribs is easier to distinguish when the surrounding lacquer absorbs some blue. At 560 px the two bare white reflections on the lightly toned version still read cool grey-green. In the last version both are warm ivory, with a much darker interval at the left of the window.

| Surface on the same sheet | Y′ in the metal patch | R−B in the same patch | B−R on the unchanged blue |
| --- | ---: | ---: | ---: |
| [First fitting](evidence/fitting/dawn-macro-release.webp) | 95.71 | 23.59 | 69.36 |
| [Bare conductor](evidence/fitting/dawn-macro-alloy.webp) | 125.64 | −20.14 | 69.20 |
| [Light toner](evidence/fitting/dawn-macro-rubbed.webp) | 97.06 | 25.85 | 69.32 |
| [Warm film and burnishing](evidence/fitting/dawn-macro-burnished.webp) | 74.96 | 51.40 | 69.30 |

Reproduce with `node scenes/studies/reading_lamp/fitting-meter.cjs release alloy rubbed burnished`. These values are from the encoded plates reduced to 894 px. The metal patch spans native X = 300–560 and Y = 222–441. The near-constant blue gives a useful independent check against a global change in grading. The measurements describe those two pieces of the displayed photograph. They cannot establish an alloy by colour alone.

## Why did the upper collar look cut away?

**Observed.** The [first side view](evidence/fitting/pilot-bench-elbow-release.webp) showed the lower bend entering one side of the upper collar. From the front it looked like a dark mark across the seam. A section at table height 244 mm in [fit.py](examples/fitting/fit.py) put the outside of the bend 10.24205 mm from the axis. The collar had a radius of 7.20 mm there. The round tube protruded 3.04205 mm. Comparing the evaluated polygonal sides gave a deficit of 3.04164 mm.

**Change.** Fix the attachment tangents before trying a finer mesh. I joined two tangent arcs and two straight leads between the same endpoints. The [side trial](evidence/fitting/pilot-bench-elbow-bend-silk.webp) also trades the earlier blotches for a quieter satin finish. At 121 rings and 68 sides the minimum coverage by the upper collar is now 0.29905 mm. The lower collar and the stem have 0.09907 and 0.59421 mm of coverage respectively. Both caps lie in planes of constant height. The test clips every triangle at changes of collar slope and measures the polygon face margins as well as the circles.

**Limit.** These figures bound the outside of an inserted solid. The model omits the drilled passage for the wire, solder and the inside wall of the tube. They tell us whether the pipe breaks through a visible shoulder. They do not prove a manufacturing fit or identify a bend radius for a particular tube stock.

## Should all three brass rings have the same teeth?

**Reference.** [Kinefac’s knurl profiles](https://www.kinefac.com/knurl-rolling-process/) show why flats and radii at the roots and crests matter. Equal and opposite helical passes produce a diamond. [Ganter’s adjusting nuts](https://www.ganternorm.com/en/products/2.2-Tensioning-clamping-withknobs/Knurled-screws-Knurled-nuts) give a more restrained straight form. I used the principles without copying a part or claiming conformity to a machining standard.

**Controlled comparison.** The [first retaining nut](evidence/fitting/pilot-bench-seat-release.webp) had axial flutes all the way to its ends. Under the same bench lights the [crossed cut](evidence/fitting/pilot-bench-seat-cross-bend.webp) breaks the whole band into bright studs. The [straight trial](evidence/fitting/pilot-bench-seat-straight-bend.webp) keeps a longer highlight in the middle and a quiet channel before each rolled lip. Both trials use the revised elbow. The change between these two socket crops is the tool path on the three rings.

**Decision.** Retain the straight cut on the socket. Truncate and soften the crossed teeth on the two small controls. The finger nut is visible at a grazing angle in the [clutch trial](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-seat.webp). The [geometry](examples/fitting/hardware.py) has 24 angular samples per tooth. Each part keeps the original width, hole and maximum outside diameter. The independent `fit` test evaluates the three resulting closed surfaces, checks edge continuity and volume and finds no self-crossing triangles.

| Sleeve | Teeth | Width (mm) | Bore Ø (mm) | Outside Ø (mm) | Triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Socket retainer | 56 | 4.83 | 23.52 | 25.14 | 196,224 |
| Clutch nut | 52 | 3.45 | 8.00 | 19.92 | 152,256 |
| Weight lock | 36 | 4.00 | 7.00 | 13.06 | 126,144 |

**Cost.** These three small rings alone use 474,624 triangles. The full form matters at the exposed lip and at the edge of a thumb nut seen against the sky. A less expensive distant version could keep the lips in geometry and bake the teeth, provided it passes the same silhouette and lighting tests.

## Did a change to the die survive the window?

**Problem.** Under the same pale rectangle, a round gilt stud still looked like a dot of white paint. The [first revision](evidence/fitting/dawn-macro-proposal.webp) added a punch but left the central one nearly flat in reflection. The metal of the narrow lozenges also merged with its surroundings.

**Intervention.** Hold the shade, wave pitch, glass, all shader graphs, die material and view fixed. Round the folds of the stars and lozenges with quadratic setbacks of 0.041 and 0.019 mm. Turn an annular ridge round each punched centre. The [second die](evidence/fitting/dawn-macro-diecut.webp) has 72 divisions around each circular punch. The ring reaches 0.174 mm above the local crown. The centre reaches 0.074 mm. The sixteen main facets still meet at a 0.226 mm peak. The points taper toward the cone without floating.

**Geometry failure.** The first rounded tool left 48 ordered overlap reports in a self-intersection check. Triangulating a large, concave polygon across the underside of a thin, curved leaf could put the underside through the top. [The repaired die](examples/fitting/die.py) connects a recessed central point to the perimeter so the base tracks the conical seat. No image was rendered with the failing die. All 96 metal pieces now close without self-intersection. Radial probes from 5,856 recessed vertices find 0.04710–0.04800 mm of burial beneath the actual mesh. The earlier unrounded tool had 1,728 recessed vertices and 0.04714–0.04794 mm of burial.

**Measurement.** The [display probe](fitting-meter.cjs) reads the centre of the brightest stud at native (1040, 757) inside a radius of 12 px. It measures the difference between the 90th and 10th percentiles of displayed luma in that disk. At the two star centres it uses 10 px. The following figures are from the encoded proof at the indicated widths. Both 18× shots are 1584 × 1188, 28 samples per pixel on the same GPU.

| Trial | Stud at 1584 px | Stud at 894 px | Stud at 390 px | Two stars at 894 px |
| --- | ---: | ---: | ---: | ---: |
| [First fitting F](evidence/fitting/dawn-macro-release.webp) | 11.13 | 16.57 | 33.09 | 57.67, 59.76 |
| [Initial punch](evidence/fitting/dawn-macro-proposal.webp) | 14.63 | 36.39 | 51.45 | 58.88, 66.84 |
| [Recess with rolled lip](evidence/fitting/dawn-macro-diecut.webp) | 96.54 | 96.81 | 79.54 | 63.65, 69.73 |

**Interpretation.** The rolled rim keeps a bright ring around a separate centre. The paired change at full size is especially clear. The *other* stud, farther from the brightest patch, loses contrast at 894 px, from 72.63 to 59.59. A single high contrast number would hide that tradeoff. At 390 px the disk is less than six screen pixels wide. Compare only within a column. I kept the second die.

## Is the seam around a star a painted shadow?

**Test.** At 16 mm across and 1116 × 744 pixels, compare the [bare interface](evidence/fitting/pilot-bench-rose-veil-coin.webp), [low bead](evidence/fitting/pilot-bench-rose-veil-coin-inset.webp) and [high bead](evidence/fitting/pilot-bench-rose-veil-coin-ridge.webp). The lower bead introduces a nominal 0.018 mm bump across 0.238 mm around each perimeter. The higher one uses 0.029 mm across 0.39 mm. The lower normal on the turning is unchanged. The effect almost disappears under broad light. [Burnishing the metal](evidence/fitting/pilot-bench-rose-veil-coin-inset-struck.webp) changes the facets more under these conditions.

**A second test.** A 9 × 58 mm light on the bench passes across the upper point. Its centre comes from one reflection off the original band. The position is held still through the test, with no change to the actual room. Compare the [original upper reflection](evidence/fitting/pilot-bench-glint-veil-coin.webp) and [the same strip at the lower bead](evidence/fitting/pilot-bench-glint-veil-coin-inset.webp). The reflected line curves along both sides of the top point. A slim trace also appears beside the long right point. This is most obvious by switching at full resolution.

**Decision.** Keep the low bead. The [surface treatment](examples/fitting/enamelling.py) derives its position from the actual pitch, tapered skirt, star outline and circular studs. It alters the coating normal and locally adjusts roughness and pigment at protected edges. The gold remains its own solid. The high bead had little benefit in the broad light. The narrow card is a diagnostic only.

## Where do the stop screws bear?

The [first stop](evidence/fitting/pilot-bench-brake-release.webp) read quite clearly from a distance, but the small screw looked as if someone had put it on top. A circular seat cast an abrupt black line. The brass block extended into the outside edge of the pressure plate.

**Construction.** I cut a through-hole and two annular levels into each of the [two brass blocks](examples/fitting/shoulder.py). Each screw now has a cylindrical shank and a shoulder with a real bearing face. Their common local plane is 11.16 mm in front of the pivot centre. The geometry probes measure 0.040 mm clearance at the shank and 0.055 mm around the shoulder on radius. A small foot reaches under the plate to its back face at 8.52 mm. The upright walls stop at 17° from vertical just as before. The 5° half-width of the tongue leaves 12° of movement either way.

**Test.** At 1116 × 837, the [first cut](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-seat.webp) produced a soft bulge around each small head. The [planed version](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed.webp) confines the interpolation of the vertex normals to the shoulders and the countersink. Both renders use 20 samples and the same 55 mm bench view. Follow the flat strip between each circular seat and the end of the block. The sharper step around the dark seating ring makes that strip look machined. I kept the second cut.

**Limits.** The shank and dark steel seat form one solid. No threads, tool drive or force model are involved. A closed surface and a matched seating plane are useful checks before judging the shadow. They cannot establish clamping force.

## Is blueing the answer for the little screws?

[A. Lange & Söhne](https://www.alange-soehne.com/sa-en/manufacture/art-of-watchmaking/traditional-elements) show heated screws against polished gold and identify magnetite and interference as the source of the blue. I tried that contrast on the lamp. [Querry’s optical constants for magnetite](https://refractiveindex.info/?book=Fe3O4&page=Querry&shelf=main) give n = 2.3435 and k = 0.12956 at 587.6 nm. The film trial borrows **only** the real index in the Principled thin-film input. The three thicknesses were deliberately chosen to test the appearance. The shader omits absorption by the actual oxide.

**Fixed geometry.** The [control head](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed.webp) has a real, finite slot with cut ends. Hold the geometry, light and camera constant. The [lapped head](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror.webp) changes only the metal on the seven screws. Two fine turning scales of 0.114 and 0.047 mm cross a slower variation in roughness. The outer shoulder and the flanks of the tool opening polish brighter. One sparse slip follows the edge of the driver, leaving the slot floor untouched. The [interference test](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-temper.webp) adds nominally 63 nm at the centre, 47 nm at the left stop and 85 nm at the right.

**Observation.** The control shows coarse circles across the central fastener. Polishing gives a broad travelling reflection, with fine turning still visible in it. The bright margin along the slot breaks at both rounded ends. With the oxide one small head reads blue, the other nearly silver. The colour draws attention away from the little red index. This rules out that three-thickness recipe. It does not rule out a matched pair of blued screws. The [head treatment](examples/fitting/caps.py) retains both options.

## Should the window reflection itself be blue?

**Question.** The engraving could catch a narrow source in the studio, yet the middle of the band still read as printed ink at dawn. The most useful change was to separate three surfaces. A facet on the gilt, a reflection on clear glass and a ripple in engraved silver under the glass can each send light in a different direction.

**Five controlled steps.** The [first plate](evidence/fitting/dawn-macro-release.webp) predates the new die and finishing passes. Start the optical comparison at the [second die](evidence/fitting/dawn-macro-diecut.webp). Hold that relief, exterior crown, window, sky, camera and the rest of the lamp fixed for the next three renders. These are native 06:15 OFF 18× crops of 1584 × 1188 pixels in Cycles. Each uses 28 samples, seed 23, CUDA and AgX at +1 EV. No diagnostic card is in this room.

1. In [one surface](evidence/fitting/dawn-macro-diecut.webp), the turning belongs to the lower normal of a coated material. Light does not cross a physical gap.
2. [Tinted glass](evidence/fitting/dawn-macro-foilfit.webp) introduces a second closed island into the shade. Its silvered face carries the turning. A 0.041 mm thick [carrier](examples/fitting/laminate.py) follows the band at 37 axial stations, from 0.142 to 0.316 mm radially below the clear exterior. The IOR is 1.51. Attenuating the glass colour at the interface gave a dark edge to the stars but also made the large reflection implausibly electric.
3. [Clear glass](evidence/fitting/dawn-macro-glassfit.webp) keeps the same interfaces and foil. White enters the Glass BSDF. A separate [absorbing medium](examples/fitting/vitreous.py) colours the path to the metal and back. The sky reflection remains pale. On the left of the band, clear furrows catch light beneath a smooth upper highlight.
4. [Soft silver](evidence/fitting/dawn-macro-silverfit.webp) retains that medium. It reduces the nominal engraving bump distance from 0.019 to 0.010 mm and introduces local variation in the metal and its scatter. The left field looks cloudy at 894 px and the turning disappears on the right. This last trial changes both cut depth and finish on the ground, so the images do not tell us how much each contributed.

**Implementation.** With unit object scale and one scene unit per mm the [Cycles absorption calculation](https://github.com/blender/blender/blob/main/intern/cycles/kernel/svm/closure.h#L1338-L1349) gives σ = density × (1 − colour). I chose density 10 and RGB inputs (0.179, 0.432, 0.646), giving (8.21, 5.68, 3.54) per mm. The ideal surviving fraction for an example 0.6 mm internal path is approximately (0.007, 0.033, 0.120). Cycles determines actual refracted path lengths. These coefficients were tuned by eye, with no measured enamel sample or spectral fit. The foil is a second island inside the original closed shade. Its rear and the other outer faces are opaque.

**Evidence.** [The display probe](fitting-meter.cjs) samples two narrow strips clear of the main stars. The step is the mean absolute luma change across vertically adjacent output pixels in the shadow. Sky separation is mean blue minus red in the reflection. The last column compares mean luma of the reflection with the dark field. Values use the encoded 8-bit WebPs. Compare within each column only.

| Ground and surface | Step at 1584 px | At 894 px | At 390 px | Sky B−R at 894 | Sky minus shadow at 894 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Coated die | 0.89 | 1.35 | 1.35 | 77.40 | 113.87 |
| Silver and tinted glass | 3.27 | 4.32 | 3.20 | 143.50 | 93.04 |
| Silver and clear glass | 3.44 | 4.62 | 3.59 | 79.23 | 129.95 |
| Soft silver and clear glass | 1.38 | 1.94 | 2.28 | 79.87 | 128.18 |

**Decision.** Keep clear glass over the stronger cut. The tint trial shows why a larger number alone cannot pick a material. At 894 px the clear option recovers the reflection colour of the one-surface control within two code values. A fixed sample on the upper brass changes by 0.01 in mean luma. Both star centres remain near their old contrast values. Reducing the width to 390 px merges most waves, but the transition between the window and shadow survives. There is still a pale patch behind the central stars. The simple coat is much less demanding to render if a second boundary is unaffordable.

**Recheck.** Use `node scenes/studies/reading_lamp/fitting-meter.cjs diecut foilfit glassfit silverfit` from Studio. Repeat with `--png` after rendering to distinguish encoding and resizing from differences in construction.

## Why did the smooth support still look stained?

**Diagnosis.** At table size a dark copper patch on the curved support competed with the clean blue grip. Enlarge [the first repair](evidence/fitting/pilot-dawn-curve-mixed-bend-silk-poise.webp) to 871 × 1118. The sharpest disturbance occurs where the bend changes direction. There is also fine, almost isotropic variation across the whole surface. I needed to separate reflected surroundings from local finish.

**Form.** In the [longer bend](evidence/fitting/pilot-dawn-curve-mixed-sweep-silk-poise.webp) the shoulder moves up 5.4 mm, the tip locations stay fixed and the bend develops between two straight leads. I integrated a tangent angle over 192 equal lengths. The rate changes continuously through the reversal and at each end. The 20 mm throw and 28.98 mm rise set the maximum tangent angle near 69.22°. The 13.26 mm minimum centreline radius on a Ø13.8 mm part calls for a shaped casting. The broad warm patch has moved upwards and softened with the altered curvature. That movement implicates the lighting reflected in the shape.

**Finish.** Hold the extended bend and replace only the finish on the two curved brass parts. The [longitudinal finish](evidence/fitting/pilot-dawn-curve-mixed-sweep-silk-poise-draw.webp) follows the material around the bend. The warm patch remains but reads as part of a broader light band. Fine streaks now travel all the way up the outside and curve around the corner in the [side view](evidence/fitting/pilot-bench-elbow-mixed-sweep-silk-poise-draw.webp). No light position changed between the dawn tests. This was an improvement in the close-up though the orange could still attract the eye at desk size.

**Mechanism.** [The brushing graph](examples/fitting/drawing.py) reconstructs length along the centreline from curve UVs. It wraps the circumference into a circle and compresses the long coordinate by 0.04 before sampling at 0.122 and 0.375 mm. This avoids an axial texture seam. Anisotropy starts at 0.49 with a quarter-turn from the UV tangent. Dirt and scatter increase where each end meets its actual collar. The [bearing test](examples/fitting/bearings.py) reads all 56,576 side corners on the cast offset and 49,152 on the upper arm. It verifies both coordinates at the join and checks the shader’s tangent source. The short casting closes inside the upper gland with a measured minimum outer margin of 0.32904 mm.

**Two changes to separate.** Reducing the metallic fraction to 91% of its existing value, raising roughness by 0.055 plus a varying amount up to 0.094 and reducing anisotropy to 81% gave [an even casting](evidence/fitting/pilot-dawn-curve-mixed-sweep-silk-poise-draw-cast.webp). The copper patch shrank. The sharp line along the return almost disappeared, leaving a pale area like frosted glass between two metal collars. Reducing the central diameter by 1.28 mm made [a narrower offset](evidence/fitting/pilot-dawn-curve-mixed-sweep-silk-poise-draw-cast-waist.webp) with the full-sized lands at both ends. The silhouette changed little at desk size. The [side view](evidence/fitting/pilot-bench-elbow-mixed-sweep-silk-poise-draw-cast-waist.webp) shows how much directional sheen it cost. This second comparison isolates an alternative profile only when read against the pale casting.

**Separating the two.** I also tested [the narrow profile with the original brushing](evidence/fitting/pilot-dawn-curve-mixed-sweep-silk-poise-draw-waist.webp) and [a mild polish on the full diameter](evidence/fitting/pilot-dawn-curve-mixed-sweep-silk-poise-draw-lap.webp). The latter keeps the same metallic and anisotropic inputs. The ground roughness rises by 0.018 plus up to 0.031, coat roughness by 0.021. All the dawn detail plates in this section use 13×, CUDA, 20 samples and the same camera. Bringing the brushing back to the narrow offset restored both the cool line at the top and the reflected brass below it.

**Measurement.** Run `node scenes/studies/reading_lamp/fitting-meter.cjs --only-neck`. Keep two fixed half-tone probes at (332, 390) and (488, 361) in each 871 × 1118 plate. On the lower length, take the mean absolute deviation of each pixel from the average two pixels to either side. Use X = 447–588 and Y = 634–744. This suppresses the slow gradient of the reflected window. The displayed Y′ codes include sampling, denoising and compression. A changed curve can move light through one of these probes even when the material stays constant.

| Finish and section | Lower value | Higher value | Separation | Across the draw |
| --- | ---: | ---: | ---: | ---: |
| Brushed, full | 79.67 | 218.37 | 138.71 | 1.78 |
| Satin, full | 107.53 | 232.65 | 125.12 | 0.66 |
| Satin, waisted | 117.11 | 247.13 | 130.03 | 0.64 |
| Milder polish, full | 83.94 | 222.82 | 138.88 | 1.70 |
| Brushed, waisted | 87.78 | 239.31 | 151.53 | 1.90 |

**Selection.** Keep the narrowed shape with the original lengthwise brushing. The slightly longer dark sweep below the upper collar gives the arm a more continuous outline at 360 px. The broad highlight down the lower tube stays bright. Near the upper corner, the patch of almost white light is shorter. In a 62 × 95 rectangle starting at (478, 285), the number of pixels with Y′ ≥ 254 falls from 936 to 733 between the two brushed plates. This small count depends on the window position. The warmer orange return remains, especially in the room. The [casting profile](examples/fitting/sweep.py) tapers with a squared sine from 13.8 mm at the ends to 12.52 mm in the middle, keeping the parallel bearing surfaces.

## Can the upper arm turn that sharply?

The 9.18 mm tube above the reflector had a pinched shoulder in profile. The [first arm](evidence/profile-atlas.webp) used 193 stations with 64 samples around each. Three successive centreline points at a time give a minimum fitted radius of 8.435 mm. The ideal smooth cubic gives approximately 8.49 mm. One is a measurement of Blender’s single-precision points, the other a calculation on the mathematical curve.

[Ercolina’s mandrel guidance](https://ercolina-usa.com/wp-content/uploads/2024/09/Pages-44-45-Mandrel-Information-from-2024_Complete-Master-Catalog.pdf#page=1) treats a radius below two tube diameters as demanding. [Russell’s forming examples](https://russellstubeforming.com/rotary-mandrel-metal-tube-bending-services/) include brass. These are useful design references, not a feasibility ruling for this particular alloy, temper, wall gauge or sequence of bends.

**Two alternative tools.** Keep the mounting axes, diameters, end positions, 193 stations and 64 sides. Place a 5.8 mm straight length at the pivot union and a 2.24 mm straight length into the shade socket. A [three-dimensional curve](examples/fitting/arch.py) with eight control points, the first three and last three each collinear, joins them at zero curvature. Vary the two free points and four end lengths to balance high curvature against movement of the crest. Resample by arc length. The independent measurement uses the mesh at both seats and the sampled centreline through the turn.

| Tube | Minimum radius in mm | Radius / Ø | Crest Y in mm | Minimum outer margin at union and socket in mm |
| --- | ---: | ---: | ---: | ---: |
| [First curve](evidence/fitting/dawn-part-archfit.webp) | 8.435 | 0.92 | 312.393 | 0.3682, 0.4463 |
| [Later turn](evidence/fitting/dawn-part-bowfit.webp) | 17.482 | 1.90 | 312.435 | 0.4493, 0.4493 |
| [Earlier turn](evidence/fitting/dawn-part-loopfit.webp) | 19.839 | 2.16 | 312.440 | 0.4493, 0.4493 |

**Constraint.** The original tube caps were tilted across their mounting bores by axial spans of 0.025 and 0.034 mm. With straight ends both cap spans are below 0.00003 mm. The crown moves less than 0.05 mm in height. Along the desk, however, the high point moves from X = 469.56 to 472.81 or 477.71 mm. Compare the whole S-shaped silhouette against the window before choosing by the radius alone. The bores themselves are represented as solid mounting volumes.

**Inspection.** All three 1608 × 1140 Cycles views hold the eye, light and finish still at 06:15 OFF, seed 23, 28 samples on CUDA. At 894 px the tight first bend concentrates the orange underside of the tube into a pointed patch just above the socket. At 17.48 mm it becomes a band. At 19.84 mm it follows the full upper arc. That third shape also brings a short bright line down the outside of the bend near the joint. Viewed at 390 px, the opening against the sky becomes round and the arm still comes free of the background post. I chose the largest radius. The second keeps closer to the first silhouette and would be the alternative in a narrower opening.

## Is the silver actually under the gold?

The dark line underneath each bright star might have been another layer of colour in the shader. I wanted to see the profile at the exact gold point visible from the desk. The [section probe](fitting.html#section) cuts the evaluated lamp at 255° around the shade. The first rounded die put the centre near (442.84, 235.08, −18.42) mm in the unrotated room. The [corresponding 16 mm bench view](fitting.html#band/rose) looks slightly to one side so that both the tip and its neighbour are visible.

**Procedure.** [section.py](examples/fitting/section.py) takes the evaluated triangle surfaces for every inlay, the silver and the wall. It traces radially from each side of the assembly at 321 axial stations, 0.02 mm apart. A 0.001 mm sideways offset avoids exact edge hits. In the graph the cone’s linear slope is subtracted at each station. Vertical distance is a radial difference, so a sheet thickness measured along the local normal will differ. The dash follows the blue surface even where the star penetrates it.

**Observed with the first rounded die.** At the midpoint the inner surface stood at 50.54148 mm radius. The two sides of the metal backing were at 51.29799 and 51.33899. The underside of the gold reached 51.60697. Its top was at 51.88094. The glass surface, at 51.65500, left 0.22594 mm exposed and 0.04803 mm embedded in the glass. That leaves 0.26798 mm of clear space for the blue medium between the foot and the metal. The gauge of the metal was 0.041 mm. Across the whole cut the undisturbed face stood 0.14132 to 0.31601 mm off the backing. The section tests the seating, even under the brightest reflection.

**What the current section shows.** With [the taller die](#how-deep-should-the-die-press-the-star), the centre in the unrotated room moves to (442.84579, 235.08987, −18.33853) mm. Its outer radius is now 51.96492 mm. All five other radial intersections at the centre stay fixed to the recorded precision. The new star reaches 0.30992 mm above the glass and stays 0.04803 mm below it at the base. Of the 321 radial stations, 277 meet metal above the blue. To inspect the current build, run `python -B -m scenes.studies.reading_lamp.examples.fitting.section` from Studio. The viewer reads its packaged samples and does not run this calculation.

**Boundary of the measurement.** The smooth shading normals add fine turning to the light, so an individual engraved furrow is absent from the mesh cut. The silver is a closed second island inside the original shade. The brass remaining beneath it is opaque. The gold presses slightly into the blue instead of subtracting its own shape from the glass. The section graphic assigns this overlap to the gold. A single cut cannot guarantee the fit of every point. [The independent inlay check](examples/fitting/check.py) probes all 96 pieces and rules out any gold running into the foil.

## Does a white card stay white?

The matched dawn plates use a very large window and sky. A second 16 mm bench view isolates one narrow reflection that crosses a gold point. I traced a ray from the inspection camera through the original glass and placed a 9 × 58 mm source 117 mm along the reflected direction. The same card stays fixed for each treatment. No extra light enters any room image. This series predates the new stamping die. Compare its optics with the stars held constant.

| Plate under one card | Card Y′ | Return Y′ | Difference | Card B−R |
| --- | ---: | ---: | ---: | ---: |
| [Tinted surface](evidence/fitting/pilot-bench-glint-veil-coin-inset-foil.webp) | 65.69 | 22.02 | 43.67 | 93.87 |
| [Clear surface and blue body](evidence/fitting/pilot-bench-glint-veil-coin-inset-bath.webp) | 126.23 | 21.73 | 104.51 | 27.16 |
| [Softened silver beneath the same body](evidence/fitting/pilot-bench-glint-veil-coin-inset-flint.webp) | 124.37 | 20.05 | 104.32 | 23.53 |

**Measurement.** All three use 1116 × 744, 20 fixed samples, seed 23, the same CUDA backend and the same view transform. `node scenes/studies/reading_lamp/fitting-meter.cjs --only-glint` measures 36 × 26 px rectangles at (524, 197) and (450, 421) on the delivered images. The first is on the reflected card, the second is in the return below the left point. These are display values after denoising, AgX and WebP encoding. No neutral grey calibration is implied.

**Decision.** Removing the tint from the outer surface more than doubled the separation without appreciably changing the dark field. The white mark bends at the two upper tips. The ripples of the underlying ground remain visible across the lower left. The soft backing leaves a similar pale reflection but loses most of the fine cuts, a failure the two patch averages cannot detect. Keep the clear surface and the stronger silver turning. The room remains the final test because the card is easier to read than a broad sky.

## Why did the return into the foot look angular?

The [first foot](evidence/fitting/pilot-bench-foot-release.webp) has rounded corners, and yet the reflection divides into horizontal shelves below the shaft. With only the edges eased, long lengths of the meridian remain straight. Adding more sides around the same profile leaves those shelves intact. A [new turning](examples/fitting/turning.py) joins the lands on the outer flare and the central trumpet with tangent cubic segments.

Look at the [first revision](evidence/fitting/pilot-bench-foot-plinth-wear-coin-silk.webp) and the [finished seating](evidence/fitting/pilot-bench-foot-plinth-seating-wear-coin-silk-push-azure.webp) on the same bench at 1116 × 744 and 20 samples. The light now curves continuously under the stem. Both pictures also include the worked brass and a shallow wear arc, so this is a design comparison. The four cup positions, foot centre, pedestal height and floor diameter are fixed. On reduction to 520 px the two revised trumpets look essentially alike. The later change is easiest to see at the switch.

## Does the button sit inside its bezel?

**Mechanical result.** The inset’s original 27.70 mm outside radius overlapped the inner pole of the switch bezel. Moving the trim 0.50 mm towards the lamp axis, leaving the button and outer border fixed, makes the radial gaps 0.17209 and 0.22790 mm. The underside of each of the four nearby screw cups now reaches the local plate at zero gap. The former 0.03 mm space was small enough to escape a room inspection. The [bearing check](examples/fitting/check.py) measures those contact planes and checks for intersections between the bezel and trim.

**Surface result.** The earlier [round red cap](evidence/fitting/pilot-bench-press-plinth-wear-coin-silk.webp) disappears below the dark inner annulus. The [plunger](evidence/fitting/pilot-bench-press-plinth-seating-wear-coin-silk-push-azure.webp) has a short straight skirt, an 8.24 mm dome on a narrower stem, a mould line and a brighter red finish. The continuous reflection over the dome breaks at the shoulder. Now there is a specific point at which the button enters the bezel. The thin scratches stay in an arc on the side a finger reaches. The four lower fasteners, narrow traces around the inset and both shoulders remain discrete at this 35 mm field.

**Limitation.** The second image combines adjustments to fit, cap profile and surface, at the same camera and light. The radial gauges establish clearance, but do not determine the visual contribution of each finish. This plunger is shown in its resting position. Switching power in the viewer calls up a separate lighting exposure, without simulating the spring or internal contacts.

## Should all blue grips use the same profile?

The long [original sleeve](evidence/fitting/pilot-dawn-handle-release.webp) ran 3 mm into its top collar. I kept both ferrules in place, introduced a 6.14 mm internal radius at the upper end and refitted the [reeded grip](evidence/fitting/pilot-dawn-handle-silk-reeds.webp) between 48.6 and 103.0 mm on the pedestal. Each of sixteen flutes eases out over 5.1 mm at both ends. The central depressions are 0.37 mm deep. There are 24 angular samples per flute. The highlights turn with the rounded ends. A palm tends to polish a high ridge while a recess can retain a deeper colour. This is the assumption behind the finish mask. The two dawn plates also differ in collar treatment.

The short socket needs room for a different action. In the [earlier collar](evidence/fitting/pilot-bench-seat-mixed-silk.webp), the coloured cylinder continued under the removable metal ring. The [formed lips](evidence/fitting/pilot-bench-seat-mixed-silk-saddle.webp) each catch a separate reflection immediately beside the axial flutes. Here the control retains the same bright cuts, light and satin brass, changing the seats and their short blue returns. The narrower blue lip on the shade side stops at 45.72 mm. The longer return starts at 50.55. Each terminates in an annular metal seat.

[The profile check](examples/fitting/bearings.py) compares both sets of polygonal stations, including breaks within a run. It gives minimum radial clearances of 0.03979 mm at the hand grip and 0.03997 at the socket retainer. Those numbers describe the model and the nominal contact faces. The fired thickness, tolerances and threaded fastening of a real assembly require their own design.

## Do the wires actually sit on the counterweight?

The two 0.48 mm bright wires on the [first weight](evidence/fitting/pilot-bench-poise-mixed-poise-silk.webp) each entered the surrounding blue by 0.04 mm. The small metal return above the blue showed a straight line in the reflection. The [smooth turning](evidence/fitting/pilot-bench-poise-mixed-poise-silk-domed.webp) replaces that short cone with a series of tangent transitions and rolls the edges of the two wires. The reflection now bows under the tightening ring. Its centre blurs to a single pale spot on the curved blue strip.

**One change.** Keep both end profiles, guide bore, brass, blue, collar and wires. On the [fluted grip](evidence/fitting/pilot-bench-poise-mixed-poise-silk-fluted.webp) twenty-four broad cuts lift out smoothly before the upper and lower bright lines. The maximum measured depth, 0.233 mm, almost exactly cancels the 0.234 rise at the centre of the grip. Each ridge has sixteen angular samples. All three are 1116 × 837, CUDA at 20 samples, on the same bench.

**Choice.** The third profile splits the broad white mark into short tapering streaks at the right and a smaller group near the centre. It identifies the area to hold when sliding the weight. The darker side stays quiet. Keep the two turned ends and twenty-four flutes. [The section check](examples/fitting/balance.py) finds a continuous 0.27 mm seat under each wire and 0.03988 mm minimum radial clearance at the guide bar. It checks all changes of slope in the two matching 384-sided profiles.

## What does the weight balance?

The long bar adjusts the moment about the spindle, while the separate friction nut holds the angle. At the reference pose, moving the weight from 70 to 82 mm changes its horizontal distance from 36.967 to 43.304 mm. It therefore changes that part’s opposing moment by 17.1%. The same ratio holds at each stop with the bar at a fixed angle.

**A deliberately narrow calculation.** [balance.py](examples/fitting/balance.py) integrates signed tetrahedra on two closed meshes. Compare a homogeneous shade and slider at equal density, with no second count for the silver embedded in the wall. The measured volumes for the formed bell and fluted weight are 14,268.63 and 22,693.17 cubic millimetres. At the centre pose and 76 mm reach the volume centroids relative to the spindle are (−82.357, −27.640, −17.822) and (40.135, −62.432, −16.351). Project along X after rotating about Z. Gravity acts along −Y. Dividing the two opposing moments cancels gravity and the common density.

| Pose | Bell offset X, mm | Weight X at 76, mm | Weight moment as % of bell at 70 | At 76 | At 82 |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Raised](fitting.html#motion/raised) | −86.304 | 26.278 | 44.60 | 48.42 | 52.25 |
| [Centre](fitting.html#motion/atlas) | −82.357 | 40.135 | 71.39 | 77.51 | 83.63 |
| [Lowered](fitting.html#motion/lowered) | −74.811 | 52.239 | 102.29 | 111.06 | 119.82 |

**Interpretation.** Even in this two-piece model, a single reach cannot cancel the moment at all three angles. A friction clutch makes sense. A value above 100% says only that the isolated slider has more leverage than the isolated bell in this thought experiment. The socket, tubes, glass, clamping rings, inlays and rod themselves also have mass. Internal cavities, actual densities, preload and thread friction would be needed to size a real clutch.

## Which changes were only obvious from a second distance?

I kept these checkpoints because each made a plausible first impression. Read them as a sequence of design decisions. Only the rows that hold the rest of the treatment fixed isolate a cause.

| Checkpoint | Observation | Consequence |
| --- | --- | --- |
| [First switch in the room](evidence/fitting/pilot-dawn-button-release.webp) | Below the column, the window breaks into almost straight horizontal steps. The small cap and the foot trim compete for the same space. | Inspect the trumpet as a profile and measure the trim separately. |
| [First clutch by the window](evidence/fitting/pilot-dawn-clasp-release.webp) → [crossed cut and brass stops](evidence/fitting/pilot-dawn-clasp-cross-ruby-silk-dial-bend.webp) | Both scales read clearly. The later grip throws off many small points of light and the red index has a bright edge. The earlier tube also pokes through the collar below. | Keep the crossed cut on this nut. Treat glare, control travel and the bend as three different problems. |
| [The same trial on the bench](evidence/fitting/pilot-bench-brake-cross-ruby-silk-dial-bend.webp) | The bright patches in the slots are harder to separate from the surrounding steel in the small heads. The large screw has concentric lines visible across its face. | Fit a circular shoulder and try a different polish before changing the light. |
| [Matching polished steel](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror-facets-crown.webp) → [matching oxide](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-silver-facets-crown.webp) | With both heads treated together, there is very little difference at 342 px. | Leave the paired screws in polished steel. A small or unresolved interference colour is a poor reason to keep another optical layer. |
| [Large repeat under the window](evidence/fitting/pilot-dawn-macro-lozenge-rubbed.webp) | At the size of a small photograph the dark diamonds in the blue are as large as the bright studs. | Reduce the scale of the ground, before increasing the depth of the studs. This early trial also changes the metal. |
| [Wave with a raised shoulder on the bench](evidence/fitting/pilot-bench-hem-wave-rubbed-swage-coin-ivory-cool.webp) | The blue is deep enough to hold a pale star in the dark half of this exposure. The same star has nowhere near as much separation in the bright window. | A good bench image does not settle the room result. |
| [New die at 16 mm](evidence/fitting/pilot-bench-rose-veil-coin-inset-struck-die.webp) → [the same die over foil](evidence/fitting/pilot-bench-rose-veil-coin-inset-struck-die-foil.webp) | The upper point is almost as dark as the field. The pressed outline remains stable, while the foil makes the engraved lines bluer. | Try the white card to see what the surface itself reflects. |
| [First assembled proposal at 6×](evidence/fitting/dawn-part-proposal.webp) → [same proposal at 2×](evidence/fitting/dawn-whole-proposal.webp) | The marks and the glass work close up. At the table the bright kink below the pivot and a tight return above the shade become more noticeable than the individual stars. | Revise both curves before deciding whether the metal itself needs more scatter. |

The pilot bench and window plates use 20 samples. The last two use 28. Each window view is rendered at its own magnification. These comparisons do not substitute for the final paired gates.

## Did the image codec create the new grain?

I was sceptical of the 390 px measurements. The directional steps in the delivered WebP varied from those in the larger PNG by more than I expected given the small difference in colour. A decoder can reduce a compressed image while loading it, long before the requested resizing filter sees it. A simpler comparison decodes both formats into full-size RGB buffers first and applies the same resampling operation to each buffer.

**Method.** From Studio, with the original PNGs in scratch, run `node scenes/studies/reading_lamp/fitting-meter.cjs --codec dawn-macro-release dawn-macro-glassfit`. Both controls use CUDA at 28 samples with otherwise identical settings. The uncompressed images have already been denoised and tone-mapped. Measure the upper shadow strip at X = 298–446, 18 to 44 native pixels below the curved upper edge. Compare the mean absolute vertical step and the 95th percentile of the absolute per-pixel difference Y′ between encodings. This smaller mask excludes the second strip that feeds the earlier two-strip table.

| Width | F step PNG → WebP | Clear glass step PNG → WebP | Clear glass P95 difference |
| --- | ---: | ---: | ---: |
| 1584 | 0.50 → 0.39 | 3.38 → 3.15 | 2.00 |
| 894 | 0.63 → 0.63 | 4.86 → 4.66 | 1.57 |
| 390 | 1.30 → 1.29 | 2.15 → 2.21 | 0.86 |

**Conclusion.** The extra turning is visible in the native render before compression. At phone width the difference is much smaller. Fine grooves being close to a pixel in width means the choice of filter can change their apparent sharpness. The broad window, warm shoulder and bright gold lips are better criteria at this size. No particular browser or device is required to match the numbers in the table exactly.

## Does the blue scale need the same glass as the shade?

A dark circular scale lives next to the much brighter brass adjustment nut. Copying the large pattern from the shade would compete with the six useful graduations. I used two smaller surface fields instead. [Rolex describes brushing followed by colour and lacquer](https://www.rolex.com/watches/datejust/m126334-0037). That manufacturing sequence informed the order of the operations. The exact dimensions and shader here are my own.

**Form.** Compare the [plain marks](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror.webp) and [faceted markers](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror-facets.webp) at the bottom of the dial. Keep the meridians, the arc of each foot and a maximum height of 0.16 mm. Form a flat central table 45% as wide as the foot, joining it to two longer polished flanks. The two silver markers still mean ±12°, the four intermediate gilt ticks are 4° apart and the red centre is zero. I also dulled the decorative arcs. At 390 px the bright ends no longer merge into the outer line.

**Two finishes.** [The first lacquer](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror-facets-crown.webp) bows the reflection on a narrow ring with a shading normal. The outer track has a coat weight of 0.79. It picks up the bench as a grey ring. The [brushed version](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror-facets-crown-sunray.webp) keeps this underlying curvature. At 15.24 mm radius it adds angularly continuous 0.081 and 0.328 mm fields, using the same grain in the ground colour, roughness and normal. Anisotropy rises to 0.75. Its rotation turns from 0.25 to 0 as the radius moves through 13.38 to 13.70. Coat weight falls to 0.428, and its roughness drops 0.061 on the outer track. This tests that combined surface treatment, with the same mesh and lighting.

**Two fixtures.** Compare [the smooth lacquer](evidence/fitting/pilot-dawn-clasp-mixed-ruby-silk-dial-bend-planed-mirror-facets-crown.webp) and [the radiating grain](evidence/fitting/pilot-dawn-clasp-mixed-ruby-silk-dial-bend-planed-mirror-facets-crown-sunray.webp) again at the window. Both pairs use 20 samples, CUDA, seed 23. Make the decision separately from the screws, whose polish is identical in these four images.

Use `node scenes/studies/reading_lamp/fitting-meter.cjs --only-clutch`. At native width 1116, a 17 × 50 sample at (251, 404) on the bench changes as follows. The initial faceted version gives Y′ 54.57 and B−R 26.69. Smooth lacquer raises the value to 86.54 but lowers the channel difference to 23.81. The radial pass gives Y′ 74.64 and B−R 49.17. Corresponding B−R changes on the two steel heads are only +0.10 and −0.01 between the last two versions. At 390 px the individual radial cuts mostly recede. The deeper blue still separates the gilt from the nut.

**Choice.** Keep the radial brush under the outer lacquer. Under the window the light strokes are easiest to see on either side of the wheel. The older smooth version has a broad inky patch in the same area. At phone size the grain is just visible near the lower left. The two silver markers, central diamond and brass pointer still read first. Leave the circular machining in the centre and the screw slots unchanged. The raised ticks are real mesh. The lacquer on this flat dial is a layered shader, a different construction from the silver behind the blue shade.

## Why does the lowest blue strip need two curves?

The lower brass wire at the foot previously overlapped the straight wall of the blue by 0.08 mm on radius. The control [below the button](evidence/fitting/pilot-dawn-button-plinth-wear-coin-silk.webp) shows a broad band with a single straight return. The [second profile](evidence/fitting/pilot-dawn-button-plinth-wear-coin-silk-skirt.webp) raises the narrow lower arc by 0.064 mm and the taller arc by 0.186, easing into the original end points. A matching 384-sided land of radius 49.72 mm supports the wire from 6.64 to 6.99 mm above the foot plane. The Ø104 overall footprint stays fixed.

**Control.** The paired views hold the same original plunger, polished brass, wear, stamped decoration, crop and light, CUDA at 20 samples. The second version also changes the coating near the rolled edges. Its two new bumps are local to the bottom of the foot. The final assembly adds the revised red switch and top seating independently.

**Observation and choice.** In the first close-up the line of brass looks stuck onto a uniformly blue face. In the revised plate a pink reflection follows the upper swell from the left, above a dark interval. A thinner, cooler line follows the lower return. The narrow dark relief immediately beside the wire survives at half scale. Keep both curves and the fitted wire. The two rises differ enough for the seam and the foot’s contact shadow to remain distinct.

## How deep should the die press the star?

The [first die on the new glass](evidence/fitting/dawn-macro-glassfit.webp) keeps the stars pronounced in the dark area. In the bright band the two central roses still look quite silvery. I wanted to keep a narrow bright side and also recover the warm reflection on the opposing facet. I changed the slope of each facet and left its material fixed.

**Control.** [The die](examples/fitting/die.py) adds height multiplied by one minus the radial fraction of the point. Keep the standing edge, fold radius, seated perimeter, studs, small leaves and glass fixed. The same 06:15 OFF view uses 1584 × 1188, 28 samples, seed 23 and CUDA throughout. No local light changes. [The mesh check](examples/fitting/check.py) measures every seating point against the real cone and checks for buried contacts with the silver foil. Run it with `--die`, `--middle` and `--proud`.

| Peak | Y′ spread at 894 | R−B at 894 | Y′ spread at 390 | R−B at 390 |
| --- | ---: | ---: | ---: | ---: |
| [0.226 mm](evidence/fitting/dawn-macro-glassfit.webp) | 62.94 / 71.37 | 6.62 / 11.80 | 67.44 / 63.98 | 6.83 / 11.58 |
| [0.268 mm](evidence/fitting/dawn-macro-middlefit.webp) | 55.80 / 83.29 | 12.99 / 15.88 | 48.44 / 87.02 | 13.28 / 15.79 |
| [0.310 mm](evidence/fitting/dawn-macro-highfit.webp) | 54.95 / 92.65 | 23.04 / 24.56 | 51.44 / 76.03 | 22.67 / 24.11 |

**Reading the numbers.** The first and second entries in each column are the stars at native centres (860, 719) and (1213, 799) respectively. Use `node scenes/studies/reading_lamp/fitting-meter.cjs glassfit middlefit highfit`. Each probe keeps a 10 px native radius after scaling. Y′ spread is the 90th minus the 10th percentile. R−B is the mean red channel minus blue at the same pixels. These adjacent facets can exchange a cool and a warm reflection at nearly the same luma. At 390 px the aperture is only about five pixels across.

**Selection.** Keep 0.310 mm. At 894 the narrow side of each point now catches a gold reflection alongside its near-white face. At 390 the full height still separates these stars in colour from the window. It loses some light–dark contrast on the first star. The intermediate height shows a similar loss with less warm colour and more contrast in the second hub at 390. Choose the 0.226 control for an evenly silvery sequence. The mean blue B−R at 894 varies by only 0.12 across the three plates. The change is concentrated on the facets.

## Why look behind the pivot?

The collar looked just seated from the front. Behind the lamp I found another problem. The original flat cheek ended at Z = −28 mm relative to the pivot. Its mounting collar, centred at −20 with radius 8.8 mm, ran to −28.8. The 0.80 mm that remained outside showed a small horizontal cut in the [rear view](evidence/fitting/pilot-bench-rear-mixed-sweep-silk-poise-draw.webp). This calculation concerns the top of the collar. The tube [inside that collar](#why-did-the-upper-collar-look-cut-away) is a separate fit.

**Change.** I tried a [turned blind back](evidence/fitting/pilot-bench-rear-mixed-sweep-silk-poise-draw-hood.webp). The [shallow spherical face](examples/fitting/sweep.py) has a 62 mm radius and a nominal centre at −31.47 mm. A relieved lip and a 2.85 mm quarter-round merge it into the Ø33 mm barrel. The front bearing stays at −7.5 mm, with the original 15.35 mm outer radius at the friction face. This is a one-piece turning. There is no second dial or functional adjustment on this side.

**Fit.** [The section check](examples/fitting/bearings.py) takes the complete cap of the collar into the bearing’s coordinates. Its axial limits are −28.80 and −11.20 mm, and its maximum distance from the bearing axis is 15.69841 mm. The smallest inscribed radius on the 288-sided housing between those planes is 16.10189 mm. The difference, 0.40349 mm before rounding the two inputs, is a conservative lower bound on radial coverage. The maxima need not occur at the same section. The test originally included the flat shoulder twice at Z = −30.2 and failed its increasing-Z check. Restricting it to the outer end of that land and the quarter-round leaves exactly one radius per station across the entire cap.

**Matched evidence.** Both reverse views use a 64 mm horizontal field at the focal plane, 1116 × 837, CUDA at 20 samples, and the same 31 × 195 mm strip 292 mm away. The centre of that strip sits six degrees from the ideal return on the flat cheek. This is the only camera with that extra strip. It never enters the room. In the first render I can follow the end of the collar horizontally across the turned face for about 110 pixels. On the second the cheek is continuous. Its right side reflects a long tapered highlight and the turning is visible on the darker left. At 410 px the contour still separates the cap, recess and shoulder. Keep the rounded housing. The relief at the edge reads as a dark ring even with a pale light behind the viewer.

The socket and cheek are solid mounting volumes here. The test excludes visible break-through, without modelling a bored mortise, brazing or load capacity.

## Does the assembled lamp still read on a phone?

The separate die and glass tests could have left a weaker image once the other brasswork returned. Follow the [28-sample control](evidence/fitting/dawn-macro-release.webp) and [assembled lamp](evidence/fitting/dawn-macro-revised.webp) under the original dawn sky. Both are 1584 × 1188 at 18×, CUDA, seed 23, AgX Medium High Contrast at +1 EV and denoising on. These use the full assembly under the room lights. No strip is present. The [measuring tool](fitting-meter.cjs) reads the saved WebPs using `node scenes/studies/reading_lamp/fitting-meter.cjs release revised`. The separate finer exposure is compared below.

| Probe | F at 894 | Revised at 894 | F at 390 | Revised at 390 |
| --- | ---: | ---: | ---: | ---: |
| Blue in shadow, mean Y′ step between adjacent rows | 0.64 | 4.65 | 1.30 | 3.52 |
| Blue under window minus shadow, Y′ | 99.47 | 130.00 | 99.56 | 129.97 |
| Bell, mean R−B | 23.59 | 51.32 | 23.50 | 51.23 |
| Stars 1 and 2, mean R−B | 6.77 / 12.37 | 23.50 / 24.56 | 7.28 / 12.00 | 22.89 / 24.11 |
| Stars 1 and 2, Y′ spread | 57.67 / 59.76 | 55.11 / 92.65 | 49.33 / 48.25 | 51.73 / 76.03 |
| Punched studs 1 and 2, Y′ spread | 72.37 / 16.57 | 59.51 / 93.63 | 66.92 / 33.09 | 50.40 / 78.03 |

**What these numbers describe.** The two clear blue arcs sit 18–44 and 102–124 native pixels below the top of the band. Sample X = 298–446 in shadow and X = 941–1120 at the window. Measure the bell above the first interval at X = 300–560 and Y = 222–441. Use the same two 10 px-radius [star probes](#how-deep-should-the-die-press-the-star) and two 12 px-radius circles on the stud heads, centred at (686, 683) and (1040, 757). The spread is P90 minus P10 in display codes. Compare across treatments at one width. The vertical step changes its physical sampling length when the image is reduced.

**Reading.** The left half of the glass keeps a dark blue row of cuts. The reflected window washes over the pattern, leaving portions of the same cuts visible. At 390 px the broad light on the glass and the warmth of the bell survive. The shallow dimples in the studs are hard to distinguish. The first stud and, at 894, the first star lose some contrast. The stud that used to vanish inside the bright patch gains a dark shoulder and a small broken reflection. Brightness alone misses much of the change in the gold. The metal also becomes darker in its shadow patch, from 95.71 to 74.93 at 894. It keeps a pale window elsewhere.

## Which changes survive at the table?

**First read.** Compare [the earlier profile](evidence/fitting/bench-profile-release.webp) and [the new one](evidence/fitting/bench-profile-revised.webp). These are separate 1440 × 1080 orthographic exposures, 478 mm across, 32 samples and the same inspection lights. The whole weight, nut and foot are visible. At 560 px the softer return at the crown is the first change I see. Its reflection follows one long curve. The new bell is darker and more amber next to the blue. The two exposed shoulders, grip and small foot switch retain separate highlights. At 360 the grip looks almost black on the right. At 240 the outline of the weight still clears the stem. The individual stars and fine marks on the rocker are no longer reliable cues.

**Same lamps in the room.** In [F at 2×](evidence/fitting/dawn-whole-release.webp) and [the second fitting at 2×](evidence/fitting/dawn-whole-revised.webp), check the arch where it crosses the dark upright. The curved return occupies more of the open sky without pushing the top above the original crop. The white shape under the shade now takes a reflection. The copper spot at the bend is still visible. At this scale the stem against the window and weight against the pale sky read more easily than on the dark bench. The switch is a red spot on the foot. The cup, book and foot retain their positions.

**At the joint.** At [6× on F](evidence/fitting/dawn-part-release.webp), the top of the offset was notched and the strain at the tightest part of the bend caught a knot of bright light. On [the second fitting](evidence/fitting/dawn-part-revised.webp) a continuous bright stripe follows the upper curve. The lower casting disappears inside its seat. The small heads still show their slots. A thin rectangular reflection appears across the blue grip above the shade, beside a rounder patch on the glass. Across the far right of the band there is enough glare to obscure a few points of one star. I kept the original lighting.

The room exposures use the same eye and on-disk camera and lamp signatures within each pair. The 860 × 1140 and 1608 × 1140 gates are recomputed from the original projection. These and the [18× detail](evidence/fitting/dawn-macro-revised.webp) are all 28 samples, seed 23, CUDA and the same view transform. Inspect the saved plates at 560, 360 and 240 in the viewer or use `node scenes/studies/reading_lamp/fitting-meter.cjs --sizes` to repeat the reductions. The full-width photos include fine residual grain on the dark backdrop and some softening on the smaller fittings.

## Do the settings still work together?

A good close-up can hide a regression in a less common saved design. In addition to the single-setting comparisons and extreme arm positions, `python -B -u -m scenes.studies.reading_lamp.examples.fitting.check --matrix` builds nine complete lamps. Each starts in an empty native scene. The table gives angle in degrees and reach in mm.

| Shade | Brass | Ink | Jade |
| --- | --- | --- | --- |
| Bell | −12 / 70 | +3.25 / 75.625 | +12 / 82 |
| Dome | +3.25 / 82 | +12 / 70 | −12 / 75.625 |
| Cone | +12 / 75.625 | −12 / 82 | +3.25 / 70 |

**What stays fixed.** Read the [matrix test](examples/fitting/check.py) together with the [independent repeat build](examples/fitting/replay.py). Hash the evaluated local vertex positions, topology, hard edges, face assignment and UVs for the shade and attached metal. Check the static material graphs separately from the animated hosts. Set both dimmers on, off, to half, then fully on in the disposable fixture, and read the evaluated strengths on the local glass and lining. Compare all part and slot IDs across builds.

**Result.** The nine combinations gave three distinct body shapes and three distinct groups of static surface graphs. The width and metal relief of the star band stayed identical across the shapes. All 72 identities and both optical anchors matched throughout. The minimum section distance through the swaged area was 0.78181 mm on the bell, 0.77220 on the dome and 0.77732 on the cone. The test samples the profile of the formed wall and checks all inlay vertices. It tests geometry and data flow. The matched photographs in this branch concentrate on the brass bell.

**Independent movement.** The original isolated [motion fixture](check.py) ran against the second entry point at 70, 76 and 82 mm. Each series samples every integer angle and then attempts one overrun at each end. The worst stop contact error was 0.000052 mm, and the minimum sampled gap before contact was 0.212 mm. The stationary tip clears the scale by 0.180 mm. At −12° and 70 mm, the closest sampled distance between ferrule and rear cheek was 0.608 mm. These are geometric measurements. A production lamp would need tolerances for heat, wear and the friction stack.

**Host check.** The same run rejected 44 invalid records before creating geometry. It measured 384 foot contacts with a maximum absolute error of 0.000002 mm. Separating gaps to the cup and atlas were 19.569 and 27.234 mm respectively, unchanged from the fixed lamp. The 52 × 52 mm panel sits 16.232 mm from the bulb centre with 2.232 mm to the glass. The at-rest clearance to the right of the original projection at width 1672 was 21.92 px. The smallest sampled margin, at 82 mm reach, was 6.43 px. This is the original placement test width. The close room exposures use a different reference gate of 1664 × 936.

**What the test does not do.** A second build restores every material binding, pose and evaluated part after the pilot sequence. This comparison checks the builder that goes into the room against the builder used to make the photographs. It does not re-expose any of them. The 34 saved frame records in the control log are from the earlier adjustment page. Their check confirms settings and target positions. For the new photographs use [the separate archive check](README.md#check-the-saved-second-fitting).

## How does the clutch compare with the wrist instrument?

I used the [wrist instrument](../../../../../../output/nocturne/Wrist-instrument.webp) to judge the size of the central fastener, the edge grip, the order in which the eye meets a pointer and its scale, and whether a polished bevel can still be separated from a dark seat. The [station lens](../../../../../../output/nocturne/Station-lens.webp) is a useful control for how a bright circular face can retain a set of small, independently seated fasteners around it. They have different materials, cameras and lighting. Neither image supplies pixels to the lamp.

**Comparison on the lamp.** Open [F](evidence/fitting/bench-brake-release.webp) and [the new bearing](evidence/fitting/bench-brake-revised.webp). Both have a 55 mm horizontal field, 1440 × 1080 pixels, 32 samples and the same camera and sources. In F the broad outer field looks charcoal grey and several partly clouded reflections surround the screw. On the new bearing, fine radial strokes cross the cool reflected light on the dial. Much finer circles on the nut turn through a right angle to them. The dark recess under the steel screw still reads as a separate layer. A bright line runs along each of the six small sloping marks. The two longer end marks are a quieter silver.

**Where to read.** At the bottom the triangle is fixed and the red centre diamond moves with the shade. Only the six small bars and the centre are angle references. The long gold arcs on either side pick out the outer rim. Above, the marked tongue moves between brass shoulders. A true pointer and a short range make more sense for this joint than a second full dial. On a reduced detail view the long reflection, steel screw and red mark still carry the position. Inspect the stops with [the matched poses](fitting.html#motion/atlas) before reading a number from an enlarged oblique view.

**Limits.** The gauge’s leather, stitching and open gear trains add an irregular visual rhythm. This joint has continuous turned surfaces and a closed case. At its centre the steel remains a broad, bright circle. The much smaller pair of fasteners need a separate [12 mm view](fitting.html#pivot/bolt) to read the seats and the cut ends of their slots.

**Closer test.** On [the earlier screw](evidence/fitting/bench-bolt-release.webp) the black seat ran directly into the brushed brass. In [the recessed seat](evidence/fitting/bench-bolt-revised.webp) a bevel picks up a gold line along the lower edge and a shadow at the top. The same 1440 × 960 bench gate, 12 mm wide at the screw, catches the inside of the slot as a narrow strip at the lower end. A few dark discontinuities interrupt the tool rings near that end. The crossed teeth at lower left and fine circular work on the dial behind the head are the neighbouring parts. This comparison shows the assembled choice. For the individual changes use [the shoulder test](#where-do-the-stop-screws-bear) and [the tempering trials](#is-blueing-the-answer-for-the-little-screws).

## Which surfaces still read at midnight?

At the original room exposure the [first fitting](evidence/fitting/night-macro-release.webp) shows a broad grey return on the bell and a mostly muted violet band. Light on the [second fitting](evidence/fitting/night-macro-revised.webp) catches a pale warm area on the brass, the cooler upper lip and the ridges of the silver work in blue. The thin line running through the stars is considerably darker to the left. The two central stars are very different in brightness. The right-hand one catches a narrow white facet. On the left-hand one the warm arms either side of the centre are the clearer signal.

Use `node scenes/studies/reading_lamp/fitting-meter.cjs --night`. The 28-sample midnight plates share the same eye, gate and seed as the dawn pair. Applying [the same band probes](#does-the-assembled-lamp-still-read-on-a-phone) gives the following differences.

| Midnight, F → revised | 894 px | 390 px |
| --- | ---: | ---: |
| Blue under window, B−R | 23.95 → 57.90 | 23.81 → 57.68 |
| Blue in shadow, mean Y′ step | 0.33 → 1.97 | 0.63 → 1.43 |
| Brass in shadow, mean Y′ | 25.47 → 19.48 | 25.49 → 19.50 |
| First star, Y′ spread | 65.40 → 57.51 | 55.27 → 56.95 |
| Second star, Y′ spread | 62.08 → 84.70 | 53.09 → 93.82 |

**Limit of the glass test.** At the 1584 px width, read two rectangles of 108 × 100 pixels with top left at (845, 982) on the globe and (260, 911) on the lining. In both midnight plates **all 10,800 samples on the bulb have Y′ ≥ 254**. Neither globe shows useful finish in that patch. The lining averages 242.89 in F and 240.57 after the second fitting. Its colour and its boundary with the glass are clearer than the grain. There is no exposure adjustment to recover the bright area. At dawn none of the pixels in either globe patch reaches the threshold. In the revised plate its mean is 176.57 with standard deviation 7.93, against 176.30 and 4.95 on F. Use the unlit view to judge the opal surface.

**The three distances.** Compare [2× on F](evidence/fitting/night-whole-release.webp) with [the whole second fitting](evidence/fitting/night-whole-revised.webp). At 560 px the arch has a broad line where the old arm made a short kink. The foot still shows a warm return above a blue shadow and the mass at the end of the lever clears the upright. At 360 and 240 the dark stem grip nearly disappears against the table. On [the earlier 6×](evidence/fitting/night-part-release.webp) and [the new head](evidence/fitting/night-part-revised.webp), the slot on the central screw and the lower stop marks are the most useful detail. The red inlays darken against the blue. The underside is still the brightest thing in the image. [The 18× mouth on F](evidence/fitting/night-bulb-release.webp) and [the revised mouth](evidence/fitting/night-bulb-revised.webp) show why a bright envelope alone is a poor way to compare lamp finishes. The shape of the return is easier to distinguish at the far left than anything in the white centre.

These readings are from the encoded display values. They show where detail stops being visible in this presentation. They cannot show how much radiance is in the highlights. Both the sky and the reading lamp change between these two times. Use the [same-sky switch comparison](fitting.html#motion/atlas) to isolate the reading lamp.

## What changes between 28 and 112 samples?

Compare F at [28](evidence/fitting/dawn-macro-release.webp) and [112](evidence/fitting/fine-dawn-macro-release.webp) beside the assembled second fitting at [28](evidence/fitting/dawn-macro-revised.webp) and [112](evidence/fitting/fine-dawn-macro-revised.webp). These are four separate native CUDA exposures of the same original 06:15 OFF view at 18×. The projected frame, light transforms and power, full 1584 × 1188 gate, seed 23, denoiser and AgX view stay fixed. Only the sample count changes within each pair.

**Measurement.** `node scenes/studies/reading_lamp/fitting-meter.cjs --samples` compares the saved WebPs. Measure consecutive rows on the clear area 20–42 native pixels below the curved upper lip. This is a narrower mask than the two strips used for the phone comparison. The table gives mean absolute step in Y′ from one displayed row to the next. A step can include noise. Compare it with the image before identifying a repeated line as a feature.

| Area | Native, 28 → 112 | 894 px, 28 → 112 | 390 px, 28 → 112 |
| --- | ---: | ---: | ---: |
| Window on F | 0.12 → 0.16 | 0.22 → 0.24 | 0.41 → 0.47 |
| Window on the second fitting | 1.65 → 2.62 | 2.40 → 3.42 | 3.12 → 3.05 |
| Shadow on the second fitting | 3.08 → 2.95 | 4.26 → 3.88 | 2.80 → 2.81 |
| Brass on the second fitting | 0.88 → 0.87 | 1.18 → 1.14 | 1.48 → 1.47 |
| Glass on the second fitting | 0.50 → 0.72 | 0.68 → 0.97 | 1.04 → 1.22 |

**Observation.** At 112 the silver lines can be followed farther into the window on the new glass. There is also a more distinct little reflection on the lower right of the opal globe, but its face still reads as a bubble. The broad highlight and turning on the brass barely change. At 390 px most of the new information on the blue is lost in reduction. F still shows a relatively uniform return at 112. Increasing samples alone did little there.

**Choice.** Use the 112 pair in the [dawn detail viewer](fitting.html#band/dawn). Use 28 for the path through the other room views and for each trial, retaining the 28 pair above. The [encoding check](#did-the-image-codec-create-the-new-grain) also works on the finer pair. With the original matching PNGs, `fitting-meter.cjs --codec` gives a mean absolute encoding difference of 0.87 in the native blue shadow patch at 112, against 0.88 at 28. This is a single-seed comparison after denoising. It does not measure variance across seeds.

## Why does the outside of a brass shade look stretched?

The [die comparison](examples/reflector/index.html#test=die&time=dawn&view=part&cut=50) uses 771,840 triangles on both sides. The same shader, room and camera see repeated stripes on the first bell and a single broad reflection on the second. Around the original 19 mm parallel, the mirror direction reverses 16 times. A deeper [ray limit](examples/reflector/index.html#test=depth&time=dawn&view=part&cut=50) changes the sampled exterior by only 0.084 display levels at dawn. The [finer mesh](examples/reflector/index.html#test=mesh&time=dawn&view=part&cut=50) follows the same unwanted bends more closely. One roller coordinate really is stretched. [Correcting that map](examples/reflector/index.html#test=maps&time=dawn&view=part&cut=50) alone leaves both main stripes.

The [plain satin finish](examples/reflector/evidence/dawn-part-cut.webp) loses much of the brass colour. Compare with [the first smooth die carrying the previous finish](examples/reflector/evidence/dawn-part-plain.webp). The [exterior log](examples/reflector/INVESTIGATION.md#can-changing-only-the-shape-remove-the-stripes) records the measurements, alternative turns and their limitations.

The [early return and continuous curve](examples/reflector/index.html#test=curve&time=dawn&view=part&cut=50) each have 910,080 evaluated shade triangles with the same warm lacquer. The first preserves the original 48.76 mm radius above the rail, which forces the surface to turn back. Relaxing that radius by 1.001 mm lets the wall leave the rail at 20.56°. The reflected narrow light now travels in one direction. The [measured excursion](examples/reflector/INVESTIGATION.md#why-release-the-shoulder-at-the-enamel-rail) falls from 91.9 to 0 px at 6×. A 12 px wide strip across the hook shows a 73.51 → 1.13 Y′ dip. The weak upright handling score that remains is a [separate tool issue](examples/reflector/INVESTIGATION.md#does-the-longer-score-belong-to-the-spinning-tool).

The [selected shoulder](examples/reflector/index.html#test=result&time=dawn&view=flare&cut=50) uses short finishing strokes across the turning. Inspect [the fixed 56-sample passes](examples/reflector/INVESTIGATION.md#what-survives-a-close-inspection-of-the-brass) for broad streaks before and after the denoiser. The few bright glints at the far right mostly follow the same positions at both hours. At 240 px, the [entire lamp](examples/reflector/index.html#test=result&time=night&view=whole&cut=50) still shows a reduction in the 24-fold ripple of the brass from 8.79 to 2.91 Y′ at midnight. The more restrained glow costs the desk page about four display levels in [four measured patches](examples/reflector/INVESTIGATION.md#does-the-dome-still-read-with-the-whole-lamp-in-view).

A [second eye above the dome](examples/reflector/index.html#test=above&time=night&view=beam&cut=50) sees the same problem on the earlier fitting. The narrow dark bars between bright columns give way to a broad pair of reflections. Switching off the lamp while holding the midnight sky keeps those two reflections. The [illumination control](examples/reflector/INVESTIGATION.md#does-the-book-still-receive-the-reading-light) also shows the cost of the new source. At the centre of aim, output from the task panel changes by only +0.15% while total reflected linear Y on the lit page falls by 10.83%.

The [actual dawn room](examples/reflector/index.html#test=result&time=dawn&view=reading&cut=88) keeps the original atlas, globe and cup. The 24-fold component falls from 9.88 to 3.31 at full width and from 8.33 to 3.44 [at midnight](examples/reflector/index.html#test=result&time=night&view=reading&cut=88). At 390 px only about 36 pixels span the mouth of the shade. Inspect the shape and the pool of light at this size. The [small details](examples/reflector/INVESTIGATION.md#how-much-remains-at-room-width) need their own camera.

## How can the bulb keep its shape under power?

The [second fitting at midnight](evidence/fitting/night-part-revised.webp) clips all 1,224 pixels in a 36 × 34 central sample at Y′ ≥ 254. A [passive diffuser over a smaller core](examples/reflector/index.html#test=seat&time=night&view=part&cut=50) clips none, yet six short samples down the glass span only 1.45 levels out of 255. The [downward disk](examples/reflector/evidence/night-part-cutdisk.webp) lifts the original span to 3.72. After moving the first row 3 px inward to [exclude the keeper](examples/reflector/INVESTIGATION.md#do-those-samples-really-land-on-glass), the same disk spans 3.42. The [unpowered cover](examples/reflector/evidence/dawn-part-cutdisk.webp) still looks smoky. Both intermediate examples retain the physical ledge, 0.52 mm wall and original room emission inputs. Compare the [lamp sections and fixed exposure measurements](examples/reflector/INVESTIGATION.md#what-holds-the-glass) before adjusting a light.

Recessing the disk behind a 3.81 mm guard darkens the top of the globe naturally. The six [samples inside the glass](examples/reflector/INVESTIGATION.md#does-a-real-guard-give-the-glass-some-depth) now span 17.99 levels. [Moving more of the scatter inside](examples/reflector/index.html#test=cover&time=night&view=part&cut=50) keeps a daylight glint and reaches 19.46 under power with no central pixels at Y′ ≥ 254. The cost is a darker off state, with the centre down from 151.34 to 137.47 Y′. At 390 px the [edge against the liner](examples/reflector/INVESTIGATION.md#which-part-of-the-opal-should-carry-the-frost) grows from 5.62 to 22.39 levels.

A [native 18× glass check](examples/reflector/index.html#test=result&time=night&view=bulb&cut=78) uses a separate 108 × 100 centre. All 10,800 pixels reached Y′ ≥ 254 on the earlier fitting. On the [guarded cover](examples/reflector/INVESTIGATION.md#where-does-the-globe-meet-the-holder) the count is zero. The [red channel still reaches 255](examples/reflector/INVESTIGATION.md#can-one-colour-saturate-while-the-glass-still-looks-round) at 282 points. At 390 px the range down the cover rises from 0.17 to 19.20. The brightest part of the lower face remains even. Inspect the [daylight ring](examples/reflector/index.html#test=result&time=dawn&view=bulb&cut=78) as well. A [diagnostic from below](examples/reflector/index.html#test=result&time=dawn&view=under&cut=50) shows both curled edges, the supporting sleeve and the dark space behind the liner. The polished diffuser makes an appreciable difference when the light is off.

At each stop and neutral, the [isolated switch](examples/reflector/index.html#beam) keeps the sky fixed and traces the source onto the atlas. The [three exposure pairs](examples/reflector/INVESTIGATION.md#do-the-stops-bring-the-light-across-the-atlas) give on/off ratios of 2.09, 3.32 and 4.55 for the denoised image before glare at the respective hits. The centre ray moves from one page to the other. The broad panel still lights both pages at both stops.

## Is the brighter atlas a result of changing the sky?

The 06:15 OFF and 00:00 ON window photographs differ in sky, sunlight and lamp power. They establish the range of appearance. They cannot isolate the effect of this switch. [The power control](fitting.html#motion/atlas/off) holds the room at midnight, using an overhead inspection camera. Each state calls [the room resolver](../../model.js), [lighting builder](../../trial/lighting.py) and the [second fitting](examples/fitting/study.py) afresh. The two resolved jobs differ only in the reading light. This control also keeps the rest of the original furniture.

The on and off pair at each angle uses 1440 × 960 pixels, 32 fixed samples, seed 23, AgX Medium High Contrast at +1 EV and the same CUDA backend as the other second-fitting trials. The verified emission strengths are 18, 18 and 2.124 for the bright envelope, neck and lining when lit and zero for all three when off. Panel power is the original 515000 or zero in the room’s millimetre convention. These are working scene values, with no physical wattage calibration.

**Independent checks.** [switch.py](examples/fitting/switch.py) tests the two model jobs and reads the evaluated shader inputs. [The render record](evidence/fitting/measurements.json) retains the measured beam origins, hit coordinates, projected points and a second camera/light signature computed with only that panel’s power removed. The [plate check](fitting-plates.cjs) requires byte-identical projected ray samples at both power levels. A fitted lamp can be unlit while the central axis still points at the same place. The optional guide uses those measured positions.

**Measurement.** `node scenes/studies/reading_lamp/fitting-meter.cjs --only-aim` measures mean display Y′ on each 29 × 29 patch centred on the first hit on the printed page. The following readings come from the second fitting WebPs. Gains use unrounded means.

| Head | Centre in px | Off | On | Increase |
| --- | --- | ---: | ---: | ---: |
| [Raised, −12°](fitting.html#motion/raised) | 515, 731 | 134.55 | 178.40 | 43.85 |
| [Neutral, 0°](fitting.html#motion/atlas) | 697, 676 | 121.59 | 187.21 | 65.61 |
| [Lowered, +12°](fitting.html#motion/lowered) | 820, 670 | 134.25 | 206.93 | 72.68 |

The off plates keep the book cool. The [raised lamp](evidence/fitting/motion-raised-revised.webp) casts warm light onto the left constellation. On the [last stop](evidence/fitting/motion-lowered-revised.webp) the brightest patch is nearer the spiral and saucer. On the clutch compare the [upper stop to the right](evidence/fitting/motion-right-revised.webp), [neutral](evidence/fitting/bench-brake-revised.webp) and [opposite stop](evidence/fitting/motion-left-revised.webp). The upper red indicator travels with the metal tongue between the screwed cheeks. The fixed lower point picks out the right-hand silver bar, the red diamond and the left-hand bar in that order. The extra gold strokes around the rim do not indicate further travel.

**Cross-check.** [The two head studies](examples/reflector/transfer.cjs) reproduce the same light setup, centre ray and first page hit at the three angles. Measured on the native PNGs the later head raises the patches by 39.86, 61.14 and 68.77 display levels. The original, brighter fitting reaches 44.06, 65.62 and 72.77. The [separate light groups](examples/reflector/INVESTIGATION.md#does-the-book-still-receive-the-reading-light) show why the page changed although the panel followed precisely the same path.

**Limit.** The guide traces a central ray to a curved page. It does not describe the boundary of the beam. The source is broad. At either stop the same lamp can still light part of the other page. Display luma is not illuminance.

## Does the window move separately from the cuts?

The [first card test](#does-a-white-card-stay-white) identified a problem with tint. A single position can still favour one set of folds, and it gives no evidence that light can move across the surface. [Move a second series of reflections](fitting.html#band/rose/0) with the completed arm on the bench. Switch the strip off and on to distinguish that source from the rest of the light. The no-strip plates are [F](evidence/fitting/bench-rose-release.webp) and [the new die](evidence/fitting/bench-rose-revised.webp).

**Three checks from Concepts.** From Studio run `'{"concepts":{"ids":["textures","height","specular"]}}' | node composer/cli.cjs catalog -`. For **textures**, check that the turning stays in register as the reflection changes. For **height**, distinguish the optical grain on the silver from the geometry of the folds. Inspect the [measured cut](fitting.html#section) to see the difference. For **specular**, watch the tip of a point with the bright strip above it and then below it. I left motion blur out because the lamp and camera stand still for every exposure. This follows the [room lighting guide](../../chamber/README.md) on the value of a controlled bypass.

**Fixture.** [The render script](examples/fitting/render.py) casts a ray from the centre of projection of the 16 mm wide bench view to a bare spot on F at (55%, 35.8%) of the image. Reflect it about the hit normal. Centre a 9 × 58 mm rectangle 117 mm away, facing that spot. Rotate the source around the room’s vertical through that point in 5° steps. The camera, all other sources, AgX transform, +1 EV, seed 23, 1440 × 960 pixels, 32 samples and CUDA backend stay fixed across the twelve exposures, including the two without this source. F and the second fitting share each pose. The lamp does not move. These images never supply light or painted detail to the object in the room.

**Measurement.** `node scenes/studies/reading_lamp/fitting-meter.cjs --strip` keeps the same pixels on the clear part of the band in the two no-strip images. Require B−R greater than 10 in both, inside the oblique crop in the script. Subtract the matching no-strip Y′ from every lit sample. Ignore the first ten levels of difference and use the positive remainder to weight a centre of the change in screen pixels. This reduces the influence of small changes from sampling and encoding. It also removes some genuine diffuse return. The [plate check](fitting-plates.cjs) verifies positions, common target, distance, power and the other light and camera settings independently of this image test.

| Strip | F centre (x, y) | Second fitting (x, y) | Mean excess Y′, F / second | Weighted Y′, F / second |
| --- | ---: | ---: | ---: | ---: |
| [−10°](fitting.html#band/rose/-10) | 571.58, 302.92 | 551.95, 284.69 | 6.83 / 8.17 | 82.94 / 98.31 |
| [−5°](fitting.html#band/rose/-5) | 656.66, 312.70 | 621.87, 287.80 | 7.07 / 7.74 | 83.38 / 99.80 |
| [0°](fitting.html#band/rose/0) | 776.15, 350.62 | 757.60, 335.76 | 8.29 / 9.01 | 89.72 / 106.38 |
| [+5°](fitting.html#band/rose/5) | 870.46, 371.45 | 882.35, 381.59 | 8.35 / 9.59 | 91.10 / 107.94 |
| [+10°](fitting.html#band/rose/10) | 972.52, 394.93 | 990.39, 408.93 | 7.45 / 8.51 | 90.62 / 108.47 |

The WebPs share 582,698 qualifying pixels. Mean excess is the average weight across this entire mask. Weighted Y′ is the mean of the lit image using those weights. On the original PNGs (`--strip --png`, private scratch required) the mask includes 583,142 pixels. Across all ten lit views the largest change from encoding in either centre coordinate is 0.35 px at the precision shown.

**Observation.** Both surfaces return a moving reflection. From −10° to +10° the centre moves 401 px to the right on F and 438 px on the new glass. In [the centre view](evidence/fitting/bench-glint-revised.webp), the strip breaks on the top point of the star. The wavy lines stay in place as the light moves toward [the stud on the right](evidence/fitting/bench-east-revised.webp). Compare the [matching view on F](evidence/fitting/bench-east-release.webp). Its reflection is dimmer and the outer blue looks nearly featureless once the light passes.

**Choice.** Retain the clear face, cut backing and folded inserts. A moving highlight alone would also have passed on F. What separates the later fitting is the visible structure left in the darker blue, the separate return of the gold facets and the small shadow at their feet. The stronger response also makes the window conspicuous on the bench. Check the [actual room light](fitting.html#band/dawn) before deciding whether to increase the depth of the cut.

The centre of the change depends on the mask, the interruption by the star and the crop. It is not a ray hit. A highlight can be genuine even when its centre differs little from F. The useful question is what happens to the details on either side of the bright patch.

## Which fittings hold up together on the bench?

These are checks of the assembled design. Each pair uses the same camera and light for F and the second fitting, 1440 px across, 32 samples, seed 23, CUDA and the same AgX display at +1 EV. The individual pilots above explain the choices. These pairs show which of those choices can still be seen when several parts reflect each other.

- **Shoulder and joint.** In [the assembly](fitting.html#head/bench) the lighter line up the neck survives its turn. The [side](fitting.html#pivot/elbow) shows the lower tube entering its collar, and the [reverse](fitting.html#pivot/rear) shows an uninterrupted brass rim over the socket. A narrow edge of light now separates the circular centre from the turned bead. This last pair has a separate strip behind the pivot, fixed from the original flat face. It checks the form from behind. It never lights a room render.
- **Holder and shade.** Inspect the [axial cuts at the holder](fitting.html#socket/bench). The blue and brass meet along two slim bright edges. [With the shade removed](fitting.html#glass/bench) the amber stem has given way to a glass neck and a pale window is visible on the globe. [With the rim back in view](fitting.html#band/bench) the raised points and the waves on the carrier separate at full size. The long vertical light patches on the exterior above them **still repeat**. Keep this failure as the control for the [next shoulder](examples/reflector/index.html#test=die&time=dawn&view=part&cut=50).
- **Foot.** Follow the window from the stem down to the [flared foot](fitting.html#foot/bench). The stepped rings on F become a longer continuous reflection. In the [35 mm view](fitting.html#foot/press) the bright line bends over the cap and the dark skirt remains visible inside the bezel. The [wider view](evidence/fitting/bench-profile-revised.webp) can show the switch position but loses the mould line.
- **Weight.** At [91 mm across](fitting.html#weight/bench) the window breaks into fingers on the blue grip. The knurl above it catches the light on the upper edges of the crossed teeth. At a fixed 28 mm field, compare [70](fitting.html#weight/short), [76](fitting.html#weight/travel) and [82 mm](fitting.html#weight/long). One, four and then all seven scores are visible on the bar. The long centre line comes up to the nut at the default reach. At the long stop the weight itself leaves the crop. Read its location from the last mark and inspect the [complete assembly at neutral](fitting.html#whole/bench) to put that detail in context. The [balance check](#what-does-the-weight-balance) only estimates part of the torque.

Use the [actual dawn room](examples/reflector/index.html#test=result&time=dawn&view=reading&cut=88) to judge the result at the table. The bench reveals how the screw, weight and button sit. It says little about their prominence at the edge of a crowded scene.
