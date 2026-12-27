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

**The black seam.** Both white trials have a line of dark speckles between the metal return and the lining. In `optics.py`, the white material deliberately mixes a brown deposit around local height −6.15, half width 0.85. It survives the change in transmission. The ivory pass moves the mask into the curl at −6.78, narrows it to 0.46 and scales it by 0.32. The pale enamel reaches the inner lip. This changes coating and face assignment on the same closed geometry. The narrow dark stipple disappears at 520 px. I retained the ivory version. The original lining material remains in use on 576 inner crown faces. Both new surfaces follow the original emission sockets.

## How much relief can live under one blue coat?

**Physical cues.** [Jaeger-LeCoultre’s enamel dials](https://www.jaeger-lecoultre.com/kw-en/news/watchmaking/reverso-tribute-enamel-hidden-treasures) and [the wavy ground under blue lacquer on Calibre 948](https://press.jaeger-lecoultre.com/introducing-the-master-grande-tradition-calibre-948/) offer two ways to keep a continuous reflection over a cut ground. The brass lamp uses its own geometry. The pattern follows the local azimuth and millimetre height, with 48 repeats around the 24 roses. It moves with the arm.

**First trials.** The [deep wave](evidence/fitting/pilot-dawn-macro-moire-alloy.webp) competed with the star points. This test also replaced the brass with bare alloy. The [diamond field](evidence/fitting/pilot-dawn-macro-linen.webp) holds the brass fixed and is still too busy. In the [42 mm bench field](evidence/fitting/pilot-bench-hem-facet-satin-cool-ivory.webp) the quieter diamond treatment almost vanished. These are selection trials. Comparing the [honey and wave](evidence/fitting/pilot-bench-hem-wave-honey-cool-ivory.webp) to the [finer cut with a different toner](evidence/fitting/pilot-bench-hem-veil-rubbed-cool-ivory.webp) does not isolate a metal response.

**Decision.** The [0.315 mm pitch](evidence/fitting/pilot-dawn-macro-wave-rubbed-swage-coin-ivory-cool.webp) with a 0.036 mm bump input made the reflected sky look corrugated. I favoured the [0.277 mm pitch](evidence/fitting/pilot-dawn-macro-veil-inset-coin-struck-tinted-swage-ivory-cool.webp) with a 0.019 input. Both use a 0.76 strength on the ground normal alone. The values describe shader inputs. They are not measurements of cut depth. The actual 0.255 mm crown and the polished rails of F still control the large reflection.

## Which part of the warm reflection comes from the finish?

**Basis.** [Querry’s Cu70Zn30 optical constants](https://refractiveindex.info/database/data/other/alloys/Cu-Zn/nk/Querry-Cu70Zn30.yml) at 630, 550 and 460 nm give `n = (0.445, 0.527, 0.994)` and `k = (3.522, 2.765, 1.883)`. The bare coupon on the complete shade feeds those values into the [Metallic BSDF physical conductor](https://docs.blender.org/UATEST/manual/en/dev/render/shader_nodes/shader/metallic.html) in Cycles. The three wavelengths are an RGB approximation. For the lacquered trials, `metal.py` estimates reflectance at a metal to film boundary of index 1.49 and applies a deliberately warm transmission colour. The film colour and wear are design choices. [P. E. Guerin’s brass finishes](https://www.peguerin.com/finishes.php) distinguish directional brushing, burnishing and lacquer protection. [Louis Poulsen’s brass notes](https://www.louispoulsen.com/en/about-us/materials/brass) describe the practical difference between protected and exposed lamp brass.

**Controlled change.** Compare [toner and fine turning](evidence/fitting/pilot-dawn-macro-veil-inset-coin-struck-tinted-swage-ivory-cool.webp) with [the same field after burnishing](evidence/fitting/pilot-dawn-macro-veil-inset-coin-struck-burnished-swage-ivory-cool.webp). The same die, star treatment, glass, light and camera remain in place. Normal, roughness and small interruptions change in the finishing pass. A 1.48 mm field follows the roller. A second 1.06 mm pass crosses it. Finer 0.112 mm streaks interrupt the film under that pass. Tiny pits affect colour, height and roughness together.

**Observed.** The first treatment restored a warm sheet around the cool reflection. The second interrupted the window edges with short horizontal bands. The highlights stayed broad. At 894 px the cuts remain visible through the left reflection. At 390 px the large transition from warm shoulder to pale window carries most of the difference. Under the [bench strips](evidence/fitting/pilot-bench-hem-veil-inset-coin-struck-burnished-swage-ivory-cool.webp) the warm finish can approach copper. I favoured the burnished version under the actual sky.

## Why did the upper collar look cut away?

**Observed.** The [first side view](evidence/fitting/pilot-bench-elbow-release.webp) showed the lower bend entering one side of the upper collar. From the front it looked like a dark mark across the seam. A section at table height 244 mm in `fit.py` put the outside of the bend 10.24205 mm from the axis. The collar had a radius of 7.20 mm there. The round tube protruded 3.04205 mm. Comparing the evaluated polygonal sides gave a deficit of 3.04164 mm.

**Change.** Fix the attachment tangents before trying a finer mesh. I joined two tangent arcs and two straight leads between the same endpoints. The [side trial](evidence/fitting/pilot-bench-elbow-bend-silk.webp) also trades the earlier blotches for a quieter satin finish. At 121 rings and 68 sides the minimum coverage by the upper collar is now 0.29905 mm. The lower collar and the stem have 0.09907 and 0.59421 mm of coverage respectively. Both caps lie in planes of constant height. The test clips every triangle at changes of collar slope and measures the polygon face margins as well as the circles.

**Limit.** These figures bound the outside of an inserted solid. The model omits the drilled passage for the wire, solder and the inside wall of the tube. They tell us whether the pipe breaks through a visible shoulder. They do not prove a manufacturing fit or identify a bend radius for a particular tube stock.

## Should all three brass rings have the same teeth?

**Reference.** [Kinefac’s knurl profiles](https://www.kinefac.com/knurl-rolling-process/) show why flats and radii at the roots and crests matter. Equal and opposite helical passes produce a diamond. [Ganter’s adjusting nuts](https://www.ganternorm.com/en/products/2.2-Tensioning-clamping-withknobs/Knurled-screws-Knurled-nuts) give a more restrained straight form. I used the principles without copying a part or claiming conformity to a machining standard.

**Controlled comparison.** The [first retaining nut](evidence/fitting/pilot-bench-seat-release.webp) had axial flutes all the way to its ends. Under the same bench lights the [crossed cut](evidence/fitting/pilot-bench-seat-cross-bend.webp) breaks the whole band into bright studs. The [straight trial](evidence/fitting/pilot-bench-seat-straight-bend.webp) keeps a longer highlight in the middle and a quiet channel before each rolled lip. Both trials use the revised elbow. The change between these two socket crops is the tool path on the three rings.

**Decision.** Retain the straight cut on the socket. Truncate and soften the crossed teeth on the two small controls. The finger nut is visible at a grazing angle in the [clutch trial](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-seat.webp). The `geometry` has 24 angular samples per tooth. Each part keeps the original width, hole and maximum outside diameter. The independent `fit` test evaluates the three resulting closed surfaces, checks edge continuity and volume and finds no self-crossing triangles.

| Sleeve | Teeth | Width (mm) | Bore Ø (mm) | Outside Ø (mm) | Triangles |
| --- | ---: | ---: | ---: | ---: | ---: |
| Socket retainer | 56 | 4.83 | 23.52 | 25.14 | 196,224 |
| Clutch nut | 52 | 3.45 | 8.00 | 19.92 | 152,256 |
| Weight lock | 36 | 4.00 | 7.00 | 13.06 | 126,144 |

**Cost.** These three small rings alone use 474,624 triangles. The full form matters at the exposed lip and at the edge of a thumb nut seen against the sky. A less expensive distant version could keep the lips in geometry and bake the teeth, provided it passes the same silhouette and lighting tests.

## Did a change to the die survive the window?

**Problem.** Under the same pale rectangle, a round gilt stud still looked like a dot of white paint. The [first revision](evidence/fitting/dawn-macro-proposal.webp) added a punch but left the central one nearly flat in reflection. The metal of the narrow lozenges also merged with its surroundings.

**Intervention.** Hold the shade, wave pitch, glass, all shader graphs, die material and view fixed. Round the folds of the stars and lozenges with quadratic setbacks of 0.041 and 0.019 mm. Turn an annular ridge round each punched centre. The [second die](evidence/fitting/dawn-macro-diecut.webp) has 72 divisions around each circular punch. The ring reaches 0.174 mm above the local crown. The centre reaches 0.074 mm. The sixteen main facets still meet at a 0.226 mm peak. The points taper toward the cone without floating.

**Geometry failure.** The first rounded tool left 48 ordered overlap reports in a self-intersection check. Triangulating a large, concave polygon across the underside of a thin, curved leaf could put the underside through the top. `The repaired die` connects a recessed central point to the perimeter so the base tracks the conical seat. No image was rendered with the failing die. All 96 metal pieces now close without self-intersection. Radial probes from 5,856 recessed vertices find 0.04710–0.04800 mm of burial beneath the actual mesh. The earlier unrounded tool had 1,728 recessed vertices and 0.04714–0.04794 mm of burial.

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

**Decision.** Keep the low bead. The `surface treatment` derives its position from the actual pitch, tapered skirt, star outline and circular studs. It alters the coating normal and locally adjusts roughness and pigment at protected edges. The gold remains its own solid. The high bead had little benefit in the broad light. The narrow card is a diagnostic only.

## Where do the stop screws bear?

The [first stop](evidence/fitting/pilot-bench-brake-release.webp) read quite clearly from a distance, but the small screw looked as if someone had put it on top. A circular seat cast an abrupt black line. The brass block extended into the outside edge of the pressure plate.

**Construction.** I cut a through-hole and two annular levels into each of the `two brass blocks`. Each screw now has a cylindrical shank and a shoulder with a real bearing face. Their common local plane is 11.16 mm in front of the pivot centre. The geometry probes measure 0.040 mm clearance at the shank and 0.055 mm around the shoulder on radius. A small foot reaches under the plate to its back face at 8.52 mm. The upright walls stop at 17° from vertical just as before. The 5° half-width of the tongue leaves 12° of movement either way.

**Test.** At 1116 × 837, the [first cut](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-seat.webp) produced a soft bulge around each small head. The [planed version](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed.webp) confines the interpolation of the vertex normals to the shoulders and the countersink. Both renders use 20 samples and the same 55 mm bench view. Follow the flat strip between each circular seat and the end of the block. The sharper step around the dark seating ring makes that strip look machined. I kept the second cut.

**Limits.** The shank and dark steel seat form one solid. No threads, tool drive or force model are involved. A closed surface and a matched seating plane are useful checks before judging the shadow. They cannot establish clamping force.

## Is blueing the answer for the little screws?

[A. Lange & Söhne](https://www.alange-soehne.com/sa-en/manufacture/art-of-watchmaking/traditional-elements) show heated screws against polished gold and identify magnetite and interference as the source of the blue. I tried that contrast on the lamp. [Querry’s optical constants for magnetite](https://refractiveindex.info/?book=Fe3O4&page=Querry&shelf=main) give n = 2.3435 and k = 0.12956 at 587.6 nm. The film trial borrows **only** the real index in the Principled thin-film input. The three thicknesses were deliberately chosen to test the appearance. The shader omits absorption by the actual oxide.

**Fixed geometry.** The [control head](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed.webp) has a real, finite slot with cut ends. Hold the geometry, light and camera constant. The [lapped head](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-mirror.webp) changes only the metal on the seven screws. Two fine turning scales of 0.114 and 0.047 mm cross a slower variation in roughness. The outer shoulder and the flanks of the tool opening polish brighter. One sparse slip follows the edge of the driver, leaving the slot floor untouched. The [interference test](evidence/fitting/pilot-bench-brake-mixed-ruby-silk-dial-bend-planed-temper.webp) adds nominally 63 nm at the centre, 47 nm at the left stop and 85 nm at the right.

**Observation.** The control shows coarse circles across the central fastener. Polishing gives a broad travelling reflection, with fine turning still visible in it. The bright margin along the slot breaks at both rounded ends. With the oxide one small head reads blue, the other nearly silver. The colour draws attention away from the little red index. This rules out that three-thickness recipe. It does not rule out a matched pair of blued screws. The `head treatment` retains both options.

## Should the window reflection itself be blue?

**Question.** The engraving could catch a narrow source in the studio, yet the middle of the band still read as printed ink at dawn. The most useful change was to separate three surfaces. A facet on the gilt, a reflection on clear glass and a ripple in engraved silver under the glass can each send light in a different direction.

**Five controlled steps.** The [first plate](evidence/fitting/dawn-macro-release.webp) predates the new die and finishing passes. Start the optical comparison at the [second die](evidence/fitting/dawn-macro-diecut.webp). Hold that relief, exterior crown, window, sky, camera and the rest of the lamp fixed for the next three renders. These are native 06:15 OFF 18× crops of 1584 × 1188 pixels in Cycles. Each uses 28 samples, seed 23, CUDA and AgX at +1 EV. No diagnostic card is in this room.

1. In [one surface](evidence/fitting/dawn-macro-diecut.webp), the turning belongs to the lower normal of a coated material. Light does not cross a physical gap.
2. [Tinted glass](evidence/fitting/dawn-macro-foilfit.webp) introduces a second closed island into the shade. Its silvered face carries the turning. A 0.041 mm thick `carrier` follows the band at 37 axial stations, from 0.142 to 0.316 mm radially below the clear exterior. The IOR is 1.51. Attenuating the glass colour at the interface gave a dark edge to the stars but also made the large reflection implausibly electric.
3. [Clear glass](evidence/fitting/dawn-macro-glassfit.webp) keeps the same interfaces and foil. White enters the Glass BSDF. A separate `absorbing medium` colours the path to the metal and back. The sky reflection remains pale. On the left of the band, clear furrows catch light beneath a smooth upper highlight.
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
