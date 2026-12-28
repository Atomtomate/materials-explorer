# The Tide Gate · First fittings

[Inspect the harbour](index.html) · [Object register](TABLE.md) · [Builder’s guide](AGENT-GUIDE.md) · [Geometry report](measurements.json) · [Plate records](plates/records.json)

## The inlet

The signal, measuring staff and buoy form three successive distance checks. A small screw can carry the foreground. At the staff, the spacing of the bands carries farther than the numerals. Across the channel, the outline of the lantern and the dark interval around its glass matter more than the pattern on a screw. The first seven studies address those differences in scale. They cover 22 entries across eight Blender meshes.

| Dawn | Day | Night |
| --- | --- | --- |
| [![Original dawn](plates/dawn.webp)](plates/dawn.webp) | [![Original day](plates/day.webp)](plates/day.webp) | [![Original night](plates/night.webp)](plates/night.webp) |
| 22.5° bearing, 8.2° altitude | 38° bearing, 37° altitude | 119° bearing, 29° altitude |
| Eight local circuits on | All local circuits off | Eight local circuits on |

The lighting team’s **joint/model-3** plates supply all three original harbour views. Their receipts agree on the 32 mm inlet camera, zero exposure offset, seed 1827, 1,024 × 576 pixels, 36 samples and Blender 5.2.6 LTS. The original renders used CUDA. Each image links to a same-size WebP preview. The [ledger](../LEDGER.md) owns the lighting results.

No new harbour image was rendered for the inventory. The close views below are **separate, paired tests** in daylight, plus a dawn pair for the emitting work lamp. Each pair keeps the viewpoint, key, stock, backdrop, sample count and seed fixed. Only the fittings change in those pairs. The separate [enclosed mantle comparison](#dawn-with-the-same-guard) changes the light source and shell. The sky can meet a hard horizon on the isolated staff and buoy benches. There is no water surface in those two studies. A dark patch against this background says little about its contrast in the mist.

## Joint inlet

[Inspect the joint study](joint/README.md) · [Whole scene comparison](index.html#item=valve&edition=joint&mood=day&view=builds)

The lighting session subsequently used the first six fittings in a 249-object assembly. The [daylight check](joint/measurements.json) found the four surrounding fittings still clear of the modified glass and dew. The foot met the altered second tread. The seated heads, wire sections and valve depths matched the first check. The [dawn](joint/dawn.json) and [night](joint/night.json) checks confirm the same six substitutions. All three views still use the original landing hardware and work lamp. This joint assembly also contains other studies and is separate from the 230-object workshop copy.

The [fitted harbour](fitted/README.md) contains the final eight meshes. It adds the landing, a revised pipe terminal and the work lamp with its enclosed mantle. All photographs of the full inlet come from the lighting team. The [assembly survey](fitted/manifest.json) checks the source, paths and fittings in that specific 255-object build.

## Pivots

[Compare the bearing](index.html#item=pivots&view=compare) · [Construction](armillary.py)

| Original | Fitting |
| --- | --- |
| ![Plain round end pin and narrow ribs](plates/pivots-day-control.webp) | ![Fluted blue bearing with a recessed keeper and gilt indexes](plates/pivots-day-field.webp) |

The old domed pin sat at the end of a broad, flat land. The slotted keeper, dished blue ring and stepped shoulder now tell you which part holds the shaft. A dark seal breaks up adjacent bright edges. A narrow band of tool marks runs around the turned land. The finish uses radius and axial position from the lathe section, so the marks follow each part’s own axis.

The two bows have recessed blue tracks and gilt index marks of three lengths. Behind them, the inclined wires use distinct radii. At each pole, a compliant liner follows the 398 mm globe. Its inside profile uses a radius of 398.35 mm to allow for the polygon chords. The four nearby fittings gave zero surface crossings with the crown and dew meshes. A surface intersection test cannot establish pressure or contact force.

**Keep checking** the poles, rear quadrant and the junction of the keeper and bow in the assembled model. Only the side bearing and part of the track are visible here.

## Valve

[Compare the valve](index.html#item=valve&view=compare) · [Construction](valve.py) · [Slot geometry](metal.py)

| Original | Fitting |
| --- | --- |
| ![Flat handwheel, dark bar and closed exhaust](plates/valve-day-control.webp) | ![Raked handwheel on a turned housing, slotted plug and hollow lip](plates/valve-day-field.webp) |

The original wheel showed little through its spokes. Tilting the stem 18° towards the operator opened the wheel to this view. Six swept spokes meet the lobes of the hand grip. Follow them to the spindle, exposed thread and hexagonal packing nut. The earlier pedestal is visible behind both valves. The low feed and its brackets need inspection from the side.

| Ray test in local coordinates | Original | Fitting |
| --- | ---: | ---: |
| Centre of the inspection slot, relative to the surrounding land | 1.80 mm proud | 3.85 mm deep |
| Along the exhaust from its original lip plane | 1.00 mm proud | 26.00 mm deep |

A dark strip standing above a screw head failed the profile test. The cut now has side walls and a continuous floor. The vent keeps the original plume anchor but turns back into a copper throat. These are geometric depths. The pipe and screw are static, with no simulation of steam flow or valve motion.

## Staff

[Compare the scale](index.html#item=staff&view=compare) · [Compare the crown](index.html#item=staff&view=compare&plate=1) · [Construction](staff.py)

| Original | Fitting |
| --- | --- |
| ![Alternating sleeves with horizontal ticks](plates/staff-day-control.webp) | ![Centimetre labels and four minor divisions](plates/staff-day-field.webp) |
| ![Last sleeve enclosing the original finial](plates/cap-day-control.webp) | ![Separate turned neck and exposed spherical cap](plates/cap-day-field.webp) |

The earlier twelve sleeves began at −204 mm. The last reached +1,592 mm and ran over the sphere. The base reached 44 mm below the limestone surface. Simply adding numbers would have kept both faults.

Eleven collars now span −150 to +1,350 mm in ten 150 mm intervals. The copper zero collar is at mean water. Four minor marks give 30 mm subdivisions. A label denotes the **lower** collar of the interval, in centimetres. The top numbered sleeve runs from 120 to 135 cm and ends below the cap. The base rests on the second tread at −350 mm. The computed separation is less than 0.001 mm.

Read the band rhythm from the inlet and judge the figures only in close view. The isolated sky and planet give no evidence about the submerged marks or the instantaneous height of a wave.

## Buoys

[Compare the lantern](index.html#item=buoys&view=compare) · [Fitting and clearances](buoy/README.md) · [Construction](buoy/fitting.py)

| Original | Fitting |
| --- | --- |
| ![Straight braces and a centre hoop cutting into the chimney](plates/buoys-day-control.webp) | ![Curved stays with foot sockets and a stand-off hoop](plates/buoys-day-field.webp) |

The earlier centre hoop reached 203 mm from the axis, inside the glass wall at a 210 mm outer radius. The new hoop sits on the rods. Its inner polygon clears the glass by 33.59, 33.07 and 31.91 mm from near to far. The first collar left a socket projecting past the edge. Widening its landing from 261 to 267 mm leaves at least 1.87 mm of support. The stations use progressively fewer sides. Only the nearest shoe needs the slotted heads.

The same carrier retains the Buoys circuit. The 768 glass faces and 384 mantle faces match the originals point for point, including smooth shading flags. Metal can still change occlusion and reflections. Before accepting the cage, check the three amber lights against their reflections in a future night exposure.

## Stand

[Compare the chart](index.html#item=stand&view=compare) · [Construction](pedestal.py) · [Contact test](contacts.py)

| Original | Fitting |
| --- | --- |
| ![Line of raised studs and stars on the bell](plates/stand-day-control.webp) | ![Chart seated in the cast surface with pointed stars](plates/stand-day-field.webp) |

The flattened front and the rounded skirt meet at a crease. The old chart used a second, approximate profile to place the metal. Seven of the ten main studs stood entirely clear of the blue shell. One of them missed by at least 4.57 mm. Two nearly coincident points described the same turn in the chart.

The new design projects from the front onto the actual triangulated shell. Each tip has its own seat. Nine main heads now cross the glaze and rise out of it. The two swept lines were sampled at 196 sections, with eight vertices per section. The shallowest visible extent was 1.802 mm and the smallest penetration was 0.882 mm, measured along the local front-to-back axis. No sampled section was wholly buried or loose. One short stretch below the centre star still loses contrast in the small plate. Keep that legibility check open.

An early foot profile left 13 collapsed faces where two radial steps at the same height met the flat apron. Moving the trailing lip up 1 mm restored a continuous shoulder. All eight revised meshes passed the edge and face checks.

## Cleat

[Compare the mooring cleat](index.html#item=cleat&view=compare) · [Inspect the fender](index.html#item=posts&view=compare) · [Construction](landing.py)

| Original | Fitting |
| --- | --- |
| ![Straight bar on a cylindrical boss](plates/cleat-day-control.webp) | ![Swept bronze horns and a narrow waist on a rolled foot](plates/cleat-day-field.webp) |
| ![Plain timber cap and bands](plates/posts-day-control.webp) | ![Turned cap and riveted straps](plates/posts-day-field.webp) |

At inlet scale the old cleat read as a brass bar. The new palm sweeps up into rounded horns. The brighter underside follows the part of the casting a line would rub against. The bronze shoe, dark gasket and four fasteners lie in the board axes.

The thickest visible hawser uses a 25 mm nominal radius. A three-strand lay extends a little farther. A 26 mm test radius allows for the crests. At 128 positions on a 64 mm radius circle at Z = 874 mm, the old fitting intruded into this proposed turn by as much as 22.87 mm. The new minimum clearance is 8.00 mm. The board faces compress the bottom of the modelled gasket by 0.595 to 0.707 mm at the fastening centres. The scene’s existing coir mesh has no surface crossings with the revised cleat and fenders. These checks cover one static route and four points under the foot. They provide no rating for load, friction or knot security.

Three timber piles share this mesh. The paired straps have rolled shoulders and individual heads. A keeper sits in the centre of each cap. The three shafts step down from 40 to 28 and 20 sides with distance. Judge the nearest rim against the flowers in the inlet.

The [later dawn trial](index.html#item=cleat&mood=dawn&view=later) shows how the horn profile and the riveted fender cap carry at inlet scale. Its [geometry check](joint/landing.json) repeated the 128-position test with the same clearances in the 258-object assembly. The sky, signal fittings and gate also changed.

## Reader

[Compare the unlit guard](index.html#item=reader&view=compare) · [Light the opal](index.html#item=reader&view=compare&plate=1) · [Construction](reader.py) · [Visibility test](lamp_test.py) · [28 trials](lamp_trials.json)

| Original | Fitting |
| --- | --- |
| ![Daylight on the original cage and blue foot](plates/reader-day-control.webp) | ![Six bowed rods, scalloped sockets and ribbed foot](plates/reader-day-field.webp) |
| ![Lit opal with a rib near the middle](plates/reader-dawn-control.webp) | ![Lit opal framed by two dark uprights](plates/reader-dawn-field.webp) |

The old holder crossed the opal in 288 pairs of faces. The fitted cup returns under the glass. Its thin bed follows the third parallel of the original sphere, 22.5° from the lower pole. At 48 points around that line the clearance to the nearest surface measured 0.0999–0.1000 mm. The small allowance avoids coplanar faces. No face of the revised holder or guard crossed the glass.

Keeping the same source still leaves a question about how much light the brass obstructs. The first trial covered too much of the globe from every direction. A geometric test compared **28 variants without rendering**. For each viewpoint a grid of rays aimed at the opal. The fractions below count the rays that reached the sphere before hitting any other part of the lamp, among those that would reach it with the guard removed.

| Viewpoint | Samples on opal | Original | First trial | Selected |
| --- | ---: | ---: | ---: | ---: |
| Inlet camera | 4,355 | 78.48% | 68.68% | 79.17% |
| Valve | 4,501 | 84.87% | 77.76% | 84.18% |
| Gauge | 4,414 | 80.13% | 72.36% | 80.38% |

Lowering the lip 6.5 mm, reducing the rod and hoop radii to 2.25 and 1.70 mm, rotating the cage −5° and scaling the crown to 75% gave the smallest worst difference from the original, 0.69 percentage points. The emitter retains the same 1,152 faces, vertex coordinates, smoothing and material on the Pilot circuit. The [assembled check](measurements.json) records an emission strength of 13.7 at dawn.

Daylight shows the new fluted foot and slotted screw. At dawn the uprights frame the lit area and a thin line marks the lower hoop. The lifting ring reaches the top of the close view. The opal remains nearly white. The percentages describe visible area only. In the [fitted harbour](fitted/README.md), the same guard surrounds the enclosed mantle described below. An isolated test of the guard’s effect on the valve and gauges would require the original opal in that same assembly.

## Enclosed mantle

[See the placement check](index.html#item=reader&view=measure) · [Burner builder](../wick.py) · [Before shortening the support](mantle_seat.json) · [Final report](mantle.json) · [Regression test](mantle.py)

This is a **separate light source experiment**. The workshop file and the Day and Dawn guard comparisons use a glowing opal. The optional enclosed lamp instead puts a ceramic emitter behind a transmitting opal shell. The emitter has a smaller area. At dawn its emission strength is about 35.24, compared with 13.7 for the original globe. The product of area and strength is unchanged before transmission. The light reaching the valve can still differ.

The first frozen version of the enclosed lamp used the reader’s local centre as a world position. The whole burner missed its globe by almost a metre. A surface intersection check alone gave a misleading zero. Comparing the centres and testing whether every point lies inside the opal caught the error.

| Fitted guard at dawn | Early experiment | Corrected experiment |
| --- | ---: | ---: |
| Centre separation | 923.8749 mm | 0.0000 mm |
| Mantle and support vertices inside | 0 of 1,348 | 1,348 of 1,348 |
| Intersecting face pairs with the opal | 0 | 0 |
| Intersecting face pairs with the guard | 0 | 0 |
| Bare emitting area × strength | 0.5002263 | 0.5002263 |

The burner now uses the reader’s full transform. Its nearest sampled vertex is 0.1898 mm inside the opal. A second test with the original holder revealed another issue. Its flat brass lid cut the bottom of the passive support in 144 face pairs. The lower ferrule now stops 0.1 mm above that lid. On the hollow workshop cup the longer support still extends 46 mm below the centre. Both holders clear the burner. This test is specific to the burner. The original guard’s separate interference with the glass is documented [above](#reader).

The [eight isolated checks](mantle.json) cover both holders at dawn, at night, with Pilot switched off at night and with daylight overriding the Pilot setting. A fresh **263-object** dawn assembly using the lighting team's experimental options also retained all ten camera paths and 31 open light paths. It contained all eight workshop meshes, including the revised terminal. This was a geometry check with the current source. The earlier `model-6` test specification uses the offset burner. No image using that source can verify the correction.

### Dawn with the same guard

[Drag the divider](index.html#item=reader&view=compare&plate=2) · [Source check](enclosed.py) · [Plate records](plates/records.json)

| Emitting opal | Enclosed ceramic mantle |
| --- | --- |
| [![Guard fitted around the emitting opal](plates/reader-dawn-field.webp)](plates/reader-dawn-field.webp) | [![Same guard around the enclosed mantle](plates/reader-source.webp)](plates/reader-source.webp) |

The left image is the fitted half of the Dawn comparison above. The right image is one additional 320 × 240 exposure. The scene files, camera, guard, key light, Pilot setting, 10 samples and seed match. Only the source and its shell change. The new lamp shows a brighter centre within a softer rim. Two vertical rods and the thin hoop still read across the glow. The white centre is too bright to resolve the ceramic surface. The framing excludes the nearby gauges. In the [full dawn image](index.html#item=reader&edition=fitted&mood=dawn&view=builds) the lamp reads as a warm disc under a dark ring. The full view also changes the daylight and mist. The lamp and both gauge strips share the Pilot circuit. The amount of light reaching the gauges from this lamp alone is still unknown.

## Hidden joints

[Upper and lower seats](index.html#item=cups&view=measure) · [First measurements](sections_early.json) · [Final measurements](sections.json) · [Sampling code](sections.py)

The six checks below use the geometry of the saved inspection file. They cover details hidden or too small in the paired images. The code reads the active and original meshes together, transforms other components into the instrument’s local coordinates and measures the polygon surfaces. All dimensions below are in millimetres. Measurements describe the static model. The six draft scores remain blank pending a clear visual check.

| Joint | What was tested | Finding |
| --- | --- | --- |
| [Polar cups](index.html#item=cups&view=measure) | At each pole, 192 rays at each of nine radii from 132 to 158. Measure along the polar axis between the glass and the lip or liner. | The original gaps ranged from 6.271 to 10.116. With the new lining they ranged from 0.330 to 0.571. The liner clears the glass throughout the sampled annulus. |
| [Bonnet](index.html#item=bonnet&view=measure) | Separate the central solids at the cap, enamel shoulder, neck, ball and needle. Check each consecutive pair for overlapping surfaces. | All four joints intersect. Their axial overlaps are 1, 3, 12 and 3. The point reaches 2,651 above mean water. |
| [Meridian marks](index.html#item=ticks&view=measure) | Compare all eight corners of each raised mark to the blue track along its local radius. | Both sets of 96 have three lengths, with every mark partly embedded. The least relief above the front track was 0.904 and above the inclined track 0.836. Other pieces can still hide a mark from the camera. |
| [Inclined equator](index.html#item=equator&view=measure) | Follow 720 radial lines in the plane of the inclined ring. Test the two wire surfaces separately from the sixteen beads. | The median clear interval grew from 0.563 to 2.045. Neither pair of bare wires crosses. |
| [Rear quadrant](index.html#item=gear&view=measure) | Check nine rim points on each of four end faces against the pivot shafts. Then test the 35 pegs against both rails. | Even the shallowest point is 1.882 inside the pivot. Every peg crosses both rail skins. |
| [Feed pipe](index.html#item=feed&view=measure) | At U = 53, V = −260 and Z = 1,264, compare the gauge and pipe edges at 720 angles. | The 14-sided original differed by up to 0.2257. The first 20-sided refinement still differed by 0.1108. The 48-sided terminal matches the gauge within 0.001. |

The feed joint exposed the limit of measuring diameter alone. Each end already had a 9 mm radius. Between vertices the smaller polygon stopped short. A 21 mm copper terminal now carries the gauge profile back into the first hexagonal union. The transition to the lighter 20-sided tube is hidden inside that union. The terminal adds 50 faces. The [first workshop](workshop.json) and the [revised workshop](measurements.json) gave identical results for the other physical tests and sightlines. The paired valve study shows the earlier upper casting, well away from this joint. The [fitted harbour](index.html#item=feed&edition=fitted&mood=day) includes the revised terminal. The difference is too small to resolve at the inlet camera.

## Assembled check

[Check script](check.py) · [Inspection copy builder](model.py) · [Measurements and file digest](measurements.json)

| Mesh | Original faces | Fitted faces | Difference |
| --- | ---: | ---: | ---: |
| Polar mounts | 16,318 | 20,958 | +4,640 |
| Meridians | 14,268 | 16,436 | +2,168 |
| Hydraulic lines | 5,598 | 18,232 | +12,634 |
| Tide staff | 1,586 | 14,905 | +13,319 |
| Mooring lights | 5,154 | 21,064 | +15,910 |
| Enamel stand | 11,176 | 14,204 | +3,028 |
| Fenders and cleat | 864 | 12,016 | +11,152 |
| Oil reader | 4,302 | 11,126 | +6,824 |
| **Active scene** | **684,770** | **754,445** | **+69,675** |

The eight substitutions add 10.17% to the active base mesh face count. This is a geometry count, independent of render time. The 230 objects keep their names, transforms, light groups and light energies. Both original and revised meshes are retained in the inspection copy. The totals count each active mesh once, excluding the inactive alternatives.

The same ten camera rays remained clear before and after the substitutions. The 31 rays through the locker slot at dawn stayed open. The [first check](instrument.json) covers the six instrument and channel meshes. The [second check](landing.json) adds the landing. The [first workshop check](workshop.json) includes the lamp. The [complete check](measurements.json) includes the revised pipe end. The host gained optional assembly, atmosphere, ferry and water controls during the study. Its `bench/paths.py`, `cascade.py`, `expose.py`, `ferry.py`, `gardens.py`, `port.py`, `quay.py` and `vault.py` fingerprints differ from the original plates. The optional experiments were left off. Camera, original object and base face counts, target rays and locker paths agree. The earlier pairs predate the final list in `proof.py` and `module.py`. The individual geometry builders used in the close views match the first workshop record. The [plate records](plates/records.json) preserve the historical fingerprints.

The inspection copy was saved with previews disabled, reopened and switched back to its eight originals and then to its eight fitted meshes. It passed the physical and sightline checks again. It contains no linked libraries or external image dependencies. The solid viewport opens on the valve. Numpad 0 returns to the inlet camera. Fog volumes are hidden in the solid viewport to keep opaque boxes out of the way. Alt+H reveals them. This viewport uses approximate material colours.

The two pick layers share the original camera. The outer map reaches the crown at 9,029 samples, open water at 27,452, the aqua jacket at 156 and the oil jacket at 279. All 129,600 through rays match the earlier survey. Volume boundaries, reflections, refraction and subpixel features need visual judgement. The table can locate objects that no ray reaches.

**Review status** — The visual and verified-detail columns are still at their starting values. The [joint study](joint/README.md) records the first daylight observations. Recheck the dark intervals around the star at dawn, the lower chart line at closer scale and the lamps in mist at night. Keep the original stage and the study distinct in any new record.

## Evidence from other sessions

The [source register](TABLE.md#shared-views) pairs 15 existing close views with the relevant inlet areas for 59 entries. The early [ferry](sources/launch.png) has brighter panes and an earlier wake. The [spring](sources/outlet.png) shows the dark lanes and pointed jets that motivated a change to the liner and spray. The early [city](sources/cliff.png) exposes the receiving wall behind the outlet. Follow each builder’s notes for the changes between those tests and the inlet. The remaining twelve files are shared directly with the optical studies.

## Replay

Start in Studio with Blender 5.2 on the Python path. Prefer the installed plates. Both the [offline queries](AGENT-GUIDE.md) and the table work without Blender. For a fresh geometry check and optional local inspection file, choose a new directory outside the checkout. The command below uses one idle-priority logical processor on Windows.

```powershell
$scratch = Join-Path $env:TEMP ('TideGate-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $scratch | Out-Null
$env:NOCTURNE_DEVICE = 'CPU'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
function Invoke-TideFitting([string]$Arguments, [string]$Log) {
    $job = Start-Process -FilePath (Get-Command python.exe).Source -WindowStyle Hidden -PassThru `
        -ArgumentList ('-X utf8 -B -u -m scenes.tide_gate.inventory.' + $Arguments) `
        -RedirectStandardOutput "$scratch/$Log.log" -RedirectStandardError "$scratch/$Log.err"
    if (!$job.HasExited) {
        $job.PriorityClass = 'Idle'
        $mask = $job.ProcessorAffinity.ToInt64()
        $job.ProcessorAffinity = [IntPtr]($mask -band (-$mask))
    }
    $job.WaitForExit()
    if ($job.ExitCode) { throw (Get-Content "$scratch/$Log.err" -Raw) }
}
Invoke-TideFitting ('check "{0}/fit.json" --blend "{0}/fittings.blend"' -f $scratch) 'fit'
Invoke-TideFitting ('sections "{0}/fittings.blend" "{0}/sections.json" --receipt "{0}/fit.json"' -f $scratch) 'sections'
```

For a memory-only assembly check with a JSON report, omit `--blend` and its path and skip the second command. The section tests verify the saved file against the SHA-256 digest in its receipt before reading it. The optional [bench worker](proof.py) makes a small matched pair only when a geometry change calls for one. The worker fixes Cycles and denoising to CPU, sets one render thread and refuses an occupied output path. The launcher above limits the process as well. Run one pair at a time.

```powershell
Invoke-TideFitting ('proof "{0}" valve --width 416 --samples 10' -f $scratch) 'valve'
Invoke-TideFitting ('lamp_test "{0}/guard.json"' -f $scratch) 'guard'
Invoke-TideFitting ('proof "{0}" reader --mood dawn --width 320 --samples 10' -f $scratch) 'lit'
```

| View key | Image size | Samples | Horizontal field |
| --- | ---: | ---: | ---: |
| `pivots` | 384 × 288 | 8 | 302 mm |
| `valve` | 416 × 312 | 10 | 597 mm |
| `staff` | 352 × 264 | 8 | 745 mm |
| `cap` | 352 × 264 | 6 | 717 mm |
| `buoys` | 368 × 276 | 8 | 2,740 mm |
| `stand` | 400 × 300 | 8 | 435 mm |
| `cleat` | 368 × 276 | 8 | 487 mm |
| `posts` | 320 × 240 | 6 | 710 mm |
| `reader` in day | 320 × 240 | 8 | 424 mm |
| `reader` at dawn | 320 × 240 | 10 | 424 mm |
| `reader-source` at dawn, one additional frame | 320 × 240 | 10 | 424 mm |

To test the separate enclosed source, use `Invoke-TideFitting ('mantle "{0}/mantle.json"' -f $scratch) 'mantle'`. Add `--early` with the original frozen `model-6/code/scenes/tide_gate/wick.py` to reproduce the misalignment. Only the recorded early source digest is accepted. Add `--inlet` with the corresponding `day-test.json` to check a fresh assembly with those component options at dawn. The latter uses the current builders and records their hashes. Neither option starts a render.

To reproduce just the right side of the [source comparison](#dawn-with-the-same-guard), the [worker](enclosed.py) needs the archived scene files from the lighting study. Point `$joint` at the local archive of those trials. The worker matches each file to the earlier close view by digest and checks the lamp against the assembled burner before rendering. It writes one new frame to a fresh directory.

```powershell
$joint = 'D:/Constellate-render-cache/TideGate/joint'
Invoke-TideFitting ('enclosed "{0}/source" "{1}/model-5/code" "{1}/model-6b/code"' -f $scratch,$joint) 'source'
```

The lamp sweep records the geometric proportions for each variant. The assembled check also measures the selected seat. All paired images use the appropriate analytic sky, seed 1827, AgX Medium High Contrast and CPU denoising. The [collector](collect.cjs) verifies the input digests before packaging matched bench images as lossless WebP. The wider harbour views use quality 94. To review a different assembly, start a separate record and preserve the original images and camera identity.
