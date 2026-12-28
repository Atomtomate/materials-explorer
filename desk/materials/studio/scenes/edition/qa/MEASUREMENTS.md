# Star Glass measurements

## Edition U · Angled end fitting

At 6× the end of the cool constellation in [the previous assembly](#edition-t--combined-test) nearly touches a reflected window. The [last star comparison](../../inventory/index.html#item=star-glass&method=end-star) shows why the new [fitting](../../studies/star_glass/examples/orrery/terminal/README.md) turns inward by 15°. The small clear gap matters most when the room fits a phone screen.

| Study | Triangles | Meshes + curves | Vertices | First hits | Revision |
| --- | ---: | ---: | ---: | ---: | --- |
| Star glass and mount | 3,576,126 | 591 + 13 | 1,797,213 | 135,658 | `e8f3dc659cb0` |
| Reading lamp | 3,177,046 | 73 + 2 | 1,589,175 | 31,523 | `4609ede3e5db` |
| Atlas | 3,078,120 | 20 + 14 | 1,553,106 | 91,860 | `abd296a78f3e` |
| **Total** | **9,831,292** | **684 + 29** | **4,939,494** | **259,041** | |

In the combined test, `terminalDeg: -15` moves six parts under `stars.` inside the globe. They are `fibre11`, `guide12`, `tip11`, `node11`, `cloud11` and `link11.12`. The bridge shortens from 31 to 21 segments, saving 80 vertices and 160 triangles. The full room has 2,207 pieces and 5,128,292 vertices outside the sky. The lamp, atlas, camera and lighting stay fixed.

Two independent builds reproduced the assembly. The [fit check](combined.py) screened 81,301 pairs and tested 34 against their meshes. No parts crossed. All six supports met the desk within 0.0000019 mm. The three aim settings still reach the same pages. All 389,376 first hits match T because the moved pieces sit behind the glass. The [picker](../../inventory/picking.py) retains 2,231 named entries, 1,199 visible surfaces and 343 independent Blender checks.

| Record | SHA-256 |
| --- | --- |
| Source, including 105 study files | `04005913edee63a82561816d953d9b560375777c3d6d10b5f02a311937301259` |
| Assembled geometry | `e4bdd08624d79e919d94bc078b83f3e1d41e31eccc69b13fcc2182e4548e63b8` |
| Picker | `f51201d5d908d8fe8c0dd90bebcc01fb9ce714bf413176a6e0e79313f55b8654` |

## Edition T · Combined test

The [revised interior](../../studies/star_glass/examples/orrery/REVIEW.md) and [new shade](../../studies/reading_lamp/examples/reflector/index.html) join the same book as [Edition S](#edition-s). The measurements use the actual assembly at 1664 × 936. A camera ray stops at the first surface, so it counts the outer glass even where a star can be seen through it.

| Study | Triangles | Meshes + curves | Vertices | First hits | Revision |
| --- | ---: | ---: | ---: | ---: | --- |
| Star glass and mount | 3,576,286 | 591 + 13 | 1,797,293 | 135,658 | `2b261ab4605e` |
| Reading lamp | 3,177,046 | 73 + 2 | 1,589,175 | 31,523 | `4609ede3e5db` |
| Atlas | 3,078,120 | 20 + 14 | 1,553,106 | 91,860 | `abd296a78f3e` |
| **Total** | **9,831,452** | **684 + 29** | **4,939,574** | **259,041** | |

The assembly uses source `96862c84ad08` and geometry `7512d5041c53`. Outside the sky the room has 2,207 pieces and 5,128,372 vertices. The [fit check](combined.py) considered 81,301 pairs between objects. Of those, 34 needed mesh comparisons. No surfaces crossed. The largest measured desk gap was 0.0000019 mm. The lamp base cleared the saucer by 22.7693 mm. At −12°, 0° and +12° the light axis reached the left, right and right page respectively. The lamp still switches between 0 and 515,000 at the panel, 0 and 18 at the bulb, and 0 and 2.124 at the lining.

The [object picker](../../inventory/picking.py) checks 389,376 samples at half size. It matched 343 independent Blender rays, then reproduced the same grid in a second build. Its 2,231 entries include 1,199 surfaces hit by the camera. Interior details remain available through the table, including the ones behind glass.

### Is the reading lamp convincing at midnight?

Measure the same 1664 × 936 camera twice with the switch off and on. These are native PNG measurements in display Y′ on a scale of 0–255. Each number is the mean inside a fixed box in the picture. Coordinates give x, y, width and height in pixels from the top left. The two studies change together between editions. Each on–off pair changes only the switch. The separate [lighting check](lights.cjs) uses linearized samples.

| Sample | Box | S off → on | T off → on | T gain |
| --- | --- | ---: | ---: | ---: |
| Opal centre | 1417, 410, 21, 10 | 44.40 → 254.88 | 25.58 → 225.49 | 199.91 |
| Window upright under the shade | 1428, 440, 21, 12 | 6.30 → 34.34 | 6.31 → 6.96 | 0.65 |
| Left page | 995, 684, 96, 48 | 78.03 → 96.68 | 77.98 → 94.33 | 16.35 |
| Right page | 1248, 680, 96, 48 | 95.52 → 153.71 | 95.61 → 148.41 | 52.80 |

In the same 210 pixels of the bulb, the near-white count (Y′ ≥ 254) falls from 208 to zero. Under power the brightest pixel in that box is 233.94. A narrow highlight at the mouth looks brighter than the opal. Both shelf lights also read brighter, averaging 253.30 at (160, 389, 9, 13) and 246.33 at (806, 482, 12, 13). The upright sample includes glare, reflections and spill. A small change there explains why the light seems less connected to its surroundings. It does not measure beam power.

The charts are still clear. With the lamp on, the [two ink samples](#can-you-still-read-the-printing) contrast with their paper by 97.35 and 102.08 levels in T, compared with 98.85 and 103.48 in S. At dawn the same two shadows at 18× retain gaps of 80.01 and 144.96 in T, compared with 80.01 and 145.00 in S. Keep the printed sheets fixed. The tests below check whether more light through the opal preserves the curve and the rim.

The paired T reports start with `916d611aaf03` and `6bffa78e2005`. The two dawn corner reports start with `2d9e1bd08fe1` (S) and `cddfcdfbebd9` (T). These were early inspection frames from the combined test.

From Studio run `node scenes/edition/qa/desk.cjs --appearance OFF.png ON.png` on a registered pair. Check the signed reports, time, camera and lamp settings first. The reader measures pixels at fixed coordinates and accepts PNG and WebP. Small changes from compression are normal. For example, the earlier [delivery pair](../../inventory/proofs/desk-review.json) gives 254.84 in the lit centre, compared with 254.88 before compression.

~~~powershell
$proofs = 'scenes/inventory/proofs'
node scenes/edition/qa/desk.cjs --appearance "$proofs/desk-dark.webp" "$proofs/desk-light.webp"
~~~

**Inner opal trial.** At [2× under the same midnight light](../../studies/reading_lamp/examples/distribution/README.md) I tried a higher weight for diffuse transmission at the inner surface. Going from 0.56 to 0.84 added 5.12 levels to the source, 3.29 to the liner and 0.81 just below the rim. Red clipping increased from 2 to 23 of the 132 source pixels. The white centre looked almost unchanged from desk distance. Retain the 0.56 blend. This trial used the lamp study’s own book and camera crop. Compare the two test frames with each other.

### Why did the page lose light?

Follow the reflection on the right page in the [overhead comparison](../../inventory/index.html#item=reading-lamp&method=beam). The [earlier](../../studies/reading_lamp/examples/reflector/evidence/atlas-dark-beam-fitting.webp) and [revised](../../studies/reading_lamp/examples/reflector/evidence/atlas-dark-beam-dressed.webp) switch-off frames show the baseline. The [paper measurement](../../studies/reading_lamp/examples/reflector/paper.cjs) samples 29 × 29 pixels around (697, 676) in the 1440 × 960 overhead view. At neutral aim, the panel has the same position, projection, target and power in both builds. These 32-sample values are linear Y before glow. The last two rows isolate light groups in the powered frame. Group passes and the denoised image are evaluated separately.

| Paper patch | Earlier fitting | Dressed |
| --- | ---: | ---: |
| Switch off | 0.09637 | 0.09642 |
| Switch on | 0.35849 | 0.31967 |
| On ÷ off | 3.72 | 3.32 |
| Reading panel | 0.22097 | 0.22131 |
| Emitting lamp parts | 0.04032 | 0.00133 |

The paper loses 10.83% with the switch on. The reading panel contributes 0.15% more than before. The major loss comes from the lamp parts, including the guarded source and passive liner. Keep the beam as aimed. The two charts remain readable and the cover keeps its shape. Report the small loss in display brightness alongside that gain.

### Can more light recover the halo?

In the [distribution study](../../studies/reading_lamp/examples/distribution/README.md), compare three 2× midnight frames with the same 0.56 opal, reflector and beam. Brightness readings use display Y′ on the 0–255 scale. Side makes 187.13 mm² of the guard emit as well as the original 211.23 mm² disk and bevel. Axial concentrates the same area times strength on the original disk and bevel. This matches a source setting. It does not measure watts, escaped light or illuminance.

| 2× midnight reading | Dressed | Side | Axial |
| --- | ---: | ---: | ---: |
| Strength | 18 | 18 | 33.9464 |
| Source, 132 pixels | 226.02 | 234.26 | 226.55 |
| Red channel at 255 | 2 | 63 | 6 |
| Centre of glass | 228.83 | 234.43 | 229.28 |
| Right edge | 200.49 | 227.30 | 201.76 |
| Lining | 108.12 | 110.65 | 108.64 |
| Just below the rim | 8.35 | 9.25 | 8.43 |

The [two brighter sources](../../inventory/index.html#item=reading-lamp&method=distribution) leave less than a level of extra light below the rim. Side lifts the right edge almost to the centre, flattening the opal. Axial preserves the rounded edge but barely changes the light outside it. All four paper patches move by at most 0.06 levels. Retain the original Dressed source. This test includes the room’s indirect sample clamp of 7.

## Edition S

The [vitreous globe](../../studies/star_glass/examples/vitreous/REVIEW.md), [second lamp fitting](../../studies/reading_lamp/examples/fitting/REVIEW.md) and [atlas U](../../studies/atlas/INVESTIGATION.md) contain **8,537,784 evaluated triangles**. At 1664 × 936 they cover 259,075 pixel centres. The original three builders covered 260,123.

| Study | Original triangles | S triangles | S meshes + curves | S vertices | S visible pixels | Revision |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Star Glass and mount | 58,680 | 3,257,620 | 544 + 30 | 1,642,212 | 135,658 | `c0d6fc9031a7` |
| Reading lamp | 18,908 | 2,202,044 | 70 + 2 | 1,101,674 | 31,557 | `fd120129ea07` |
| Atlas | 80,010 | 3,078,120 | 20 + 14 | 1,553,106 | 91,860 | `abd296a78f3e` |
| **Total** | **157,598** | **8,537,784** | **634 + 46** | **4,296,992** | **259,075** | |

The census assigns objects to the builder that created them. All 679 mesh and curve names from R retain their study and part IDs. S adds `equator.silver` under the dial. The equator alone accounts for 2,000,006 triangles, including 709,632 on this backing. With glass in front, the backing had no direct camera hits. The lamp total covers all 72 parts. The atlas U cut changes the sheet edges while keeping R’s triangle count.

The room measurement excludes the outer sky and counts 2,174 pieces and 4,485,790 vertices. Its source begins `dceb9dad5c03` and geometry begins `295cc7510064`. The 15 glass, 29 lamp and 13 atlas Python files in the release plan matched the modules loaded by the three defaults.

All 36 room views, 18 close views and three archived CUDA comparisons passed. The [lighting check](lights.cjs) reads the same region of the right page and the same piece of sky with the lamp off and on. Across the 18 pairs the smallest page increase was 4.122 and the largest absolute window change was 0.028 on a 0–100 linear display scale. The table preserves three readings for the next lamp. Figures are rounded independently.

| Time | Right page off | Right page on | Increase | Window change, absolute |
| --- | ---: | ---: | ---: | ---: |
| Midnight | 12.2831 | 33.8137 | 21.5306 | 0.0018 |
| 06:15 | 59.3340 | 64.5980 | 5.2640 | 0.0155 |
| Noon | 56.8504 | 62.8015 | 5.9511 | 0.0163 |

The 61 prepared files share one private release digest, `d6b864f6412be1b56264812430196e0cf4c2ef18f8b0e30f18d2933197996cdb`. Edition S remains the comparison room. The [lamp and globe review](../../../workstreams/OBSERVATORY.md#room-review--28-december-2026) records why this set stayed private.

## Earlier checkpoints

With atlas R, the three studies contained **5,981,560 evaluated triangles**. Their surfaces were the first hit at 259,144 pixel centres in the 1664 × 936 room.

| Study | Original triangles | Checkpoint P | Checkpoint R | R meshes + curves | R vertices | R visible pixels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Star Glass and mount | 58,680 | 1,819,324 | 1,819,324 | 543 + 30 | 923,064 | 135,658 |
| Reading lamp | 18,908 | 1,084,116 | 1,084,116 | 70 + 2 | 542,706 | 31,619 |
| Atlas | 80,010 | 2,906,664 | 3,078,120 | 20 + 14 | 1,553,106 | 91,867 |
| **Total** | **157,598** | **5,810,104** | **5,981,560** | **633 + 46** | **3,018,876** | **259,144** |

From P to R, the right gathering (`edges.right`) accounted for all 171,456 additional triangles. Both edge blocks together used 1,575,936 triangles. Relative to P, 132 fewer pixel centres hit the atlas and four more hit the lamp foot. The lamp geometry was unchanged.

Both tables count only the replacement builders. Blender 5.2.6 evaluated the viewport dependency graph with no render-specific tessellation overrides. Counts include occluded surfaces. Visibility includes glass and excludes steam. These geometric measurements omit material shading, refraction and postprocessing.

## Calibration

Millimetres per native pixel at three first hits, measured parallel to the film plane. The coordinates use the full room’s upper-left origin.

| Surface | Room point | 1× | 2× | 6× | 18× |
| --- | --- | ---: | ---: | ---: | ---: |
| `equator.face` | 431, 333 | 0.61047 | 0.30523 | 0.10174 | 0.03391 |
| `shade` | 1421, 397 | 0.70385 | 0.35192 | 0.11731 | 0.03910 |
| `leaves.right` | 1497, 765 | 0.61355 | 0.30678 | 0.10226 | 0.03409 |

All three rays reach the same named parts at the same depths in R and S. From P to R, the right page edge moved from 1,069.688 to 1,068.583 mm in camera depth, changing its room pitch from 0.61419 to 0.61355 mm per pixel. The other two pitches stayed fixed. Each pitch agrees with a projected 10 mm horizontal span to within 0.00004 mm per room pixel. Surface tilt, depth and display scaling affect apparent detail.

## Fit and light

At the default pose, the instrument, lamp, atlas, tea service and loupe produced 75,613 cross-group object pairs in S and 75,489 in R. Bounds left 34 pairs for mesh tests in each room. None of those surfaces crossed. The six supports had a maximum desk gap of 0.0000019 mm across 924 sampled base vertices. The lamp and saucer foot circles cleared by 22.7693 mm.

At midnight, switching the lamp on left geometry and framing unchanged. Area power went from zero to 515,000 and the bulb and lining emission strengths rose from zero to 18 and 2.124. The central beam first reached the printed side of a page at each tested arm angle.

| Arm angle | First hit in R and S | World position in mm (x, y, z) |
| ---: | --- | --- |
| −12° | Left leaf | 210.954, 43.396, 97.128 |
| 0° | Right leaf | 308.341, 44.625, 53.451 |
| +12° | Right leaf | 372.229, 33.097, 35.339 |

These three rays check aim. The fit test covers only the default pose. Exposure across the page and clearances throughout the arm’s travel require separate tests.

## What the camera records

In [the midnight pair with the lamp off](../../inventory/proofs/desk-dark.webp) and [on](../../inventory/proofs/desk-light.webp), the right-hand page rises from 12.28 to 33.81 and the left from 8.38 to 13.18. The patch in the window stays within 0.002 of its original reading. These are averages on a linear 0–100 image scale. The [review notes](../../../workstreams/OBSERVATORY.md#room-review--28-december-2026) give the coordinates of the patches.

At [18× with the light on](../../inventory/proofs/lamp-bulb-18.webp), every pixel in a 120 × 90 sample of the bulb centred at (899, 1032) reaches a display luma of at least 254 on the 0–255 scale. The narrower 108 × 100 sample used in the fitting study gives the same count of 10,800. Both tests measure the **delivered picture**. A luminous centre can be white. Check whether a softer shoulder still describes the curved glass, whether there is space between the envelope and the reflector and whether the lining turns naturally into the rim. [With the power off](../../inventory/proofs/lamp-lining-6.webp), look for the socket and the window reflection. A lower exposure would change the entire room.

### Can you still read the printing?

Use the [same two leaves](../../inventory/proofs/atlas-volume-2.webp) to compare lamps. The following readings come from the uncompressed Edition S renders. Subtract the mean luma of the ink from that of the paper beside it, using Y′ = 0.2126 R + 0.7152 G + 0.0722 B on 8-bit display values. This measures the local separation of those marks. Check the drawings by eye as well.

| Time | Left upright, off → on | Right hook, off → on |
| --- | ---: | ---: |
| Midnight | 88.10 → 98.85 | 73.61 → 103.48 |
| Noon | 146.77 → 145.78 | 103.37 → 95.57 |

The midnight hook stands farther apart from the page in display levels under the lamp. The paper brightens even more, so the gap falls from 73% to 63% of the local paper value. At noon both gaps narrow. Keep both hours in the next test.

Use zero-based (x, y, width, height) from the top left of the 1664 × 936 room. Read the left stroke at (991, 709, 2, 8) against (981, 709, 5, 8). Read the right hook at (1228, 671, 6, 4) against the average of matching strips at y = 660 and 682. Verify the print and registration before reuse.

The lower corner shadow is only about a pixel thick at the desk. In the 1656 × 1152 inspection at 18×, the two shadows separate. With the lamp on at midnight they fall 83.94 and 99.57 levels below the paper. At first light with the lamp off those gaps are 80.01 and 145.00. Sample (980, 630, 96, 24) against (980, 711, 96, 12) and (1134, 744, 64, 10) against (1134, 764, 64, 8).

### Check the shape of the bulb

A uniformly dimmed disc could pass a clipping count. To measure how the brightness changes over the curved glass, take six horizontal strips of 24 × 8 pixels at x = 532 and y = 855, 869, 883, 897, 911 and 925 in the 1608 × 1140 fitting render. Use display luma Y′ = 0.2126 R′ + 0.7152 G′ + 0.0722 B′. Subtract the darkest strip mean from the lightest. Read the strips in order as well. A single speck can exaggerate the spread. Check the same positions after a Lanczos resize to 390 pixels wide.

| Fitting reference | Spread at native size / 255 | Spread at 390 px / 255 | Central 102 × 36 pixels at Y′ ≥ 254 |
| --- | ---: | ---: | ---: |
| [First light, off](../../studies/reading_lamp/evidence/fitting/dawn-part-revised.webp) | 26.50 | 26.29 | 0 / 3,672 |
| [Midnight, on](../../studies/reading_lamp/evidence/fitting/night-part-revised.webp) | 0.09 | 0.07 | 3,672 / 3,672 |

These readings use the native 28-sample PNGs of the second fitting. The links show compressed previews. The central box starts at (496, 870). In the [tighter 18× view](../../studies/reading_lamp/evidence/fitting/night-bulb-revised.webp), every one of the corresponding 33,048 pixels also reaches 254. Dawn and midnight have different surroundings. Use each as a control for the same hour. Check the seat from below because this camera hides it.

#### Excluding the new metal rim

The new retaining ring crosses **two of the 192 rays** in the top strip. The [surface check](../../studies/reading_lamp/examples/reflector/INVESTIGATION.md) moved that strip from y = 855 to **858** and left the other five fixed. We repeated the controls on the same PNGs. For comparisons between covers, count near-white pixels in a smaller shared area of 36 × 34 at (534, 867). All 1,224 rays reach the envelope on the checked new covers.

| Cover and source | First light, off | Midnight, on | Midnight at 390 px | Near white at midnight |
| --- | ---: | ---: | ---: | ---: |
| [Second fitting](../../studies/reading_lamp/evidence/fitting/night-part-revised.webp) | 24.446 | 0.090 | 0.066 | 1,224 |
| [Opal over the original core](../../studies/reading_lamp/examples/reflector/evidence/night-part-opal.webp) | 36.808 | 1.445 | 1.730 | 0 |
| [Same core inside the smooth shade](../../studies/reading_lamp/examples/reflector/evidence/night-part-cut.webp) | 36.796 | 1.449 | 1.730 | 0 |
| [Opal over the disc](../../studies/reading_lamp/examples/reflector/evidence/night-part-cutdisk.webp) | 36.050 | 3.425 | 3.854 | 0 |
| [Etched opal, recessed lining](../../studies/reading_lamp/examples/reflector/evidence/night-part-faircovehand.webp) | 30.754 | 3.520 | 3.711 | 0 |
| [Etched opal with a guard](../../studies/reading_lamp/examples/reflector/evidence/night-part-arcguard.webp) | 30.819 | 17.993 | 17.265 | 0 |
| [Same guard, fuller shoulder](../../studies/reading_lamp/examples/reflector/evidence/night-part-broadgold.webp) | 30.810 | 17.993 | 17.265 | 0 |
| [Less frosted cover, short polish stroke](../../studies/reading_lamp/examples/reflector/evidence/night-part-pearlwipe.webp) | 36.056 | 19.461 | 18.965 | 0 |

These are luma spreads on the display scale of 0–255. The earlier disc reading was 3.717 at native size and 3.245 at 390 px. Moving the sample clear of the metal changes the numbers.

On the smooth shade the spherical core and disc give midnight spreads of 1.449 and 3.425 respectively. Neither shows much curvature. With the new 3.81 mm projecting guard, the six means are 209.17, 217.14, 224.39, 227.17, 226.45 and 224.21. This is the first convincing change from a dark shoulder into a bright centre. The outside profile also changed in that trial. At [first light](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-arcguard.webp), the bottom of the glass still blends into the lining. Check the edge with a second glass treatment and the glow at 18×.

The [new cover in daylight](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-pearlwipe.webp) has a distinct lower edge and a small reflection on the right. It also looks darker. The average in the shared central patch falls from 151.34 in the [etched version](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-broadgold.webp) to 137.47. At midnight the six means are 211.98, 221.81, 228.15, 231.18, 231.45 and 229.48. The darker edge beneath the socket survives at 390 px. The short polishing stroke also changed on the outside of the shade. The measured reflection dip there stays at 1.1 at native size and 1.0 at 390 px.

The [glass-only trial](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-pearl.webp) leaves the older polishing stroke in place. Its central mean is 137.469, compared with 137.468 after the stroke changes. The corresponding strip spreads are 36.056 in both. The darkening follows the change of glass.

### Does a longer light path fix the stretched brass?

The [first opal cover](../../inventory/index.html#item=reading-lamp&method=seat) puts a retaining ring around the glass. In the midnight trial the central count falls to zero near-white pixels. The six-strip spread rises to 1.45 at native size and 1.73 at 390 px. The glass remains almost uniform when lit and looks smoky when off. Check the light distribution before selecting an envelope.

The next four photographs hold this 75-part head, the camera, power, exposure, seed 23, CUDA device and 28 samples per pixel fixed within each pair. The [ray-depth test](../../inventory/index.html#item=reading-lamp&method=rays) changes the total, diffuse, glossy and transmission limits together from 6/2/3/5 to 16/8/8/12. Each cell below is the mean absolute difference per RGB channel on the native 0–255 scale for a patch of the **outside brass**.

| Matching views at 6× | Shoulder | Main curve | Window reflection |
| --- | ---: | ---: | ---: |
| Dawn, off · [6](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-opal.webp) / [16](../../studies/reading_lamp/examples/reflector/evidence/deep-dawn-part-opal.webp) | 0.011 | 0.020 | 0.021 |
| Midnight, on · [6](../../studies/reading_lamp/examples/reflector/evidence/night-part-opal.webp) / [16](../../studies/reading_lamp/examples/reflector/evidence/deep-night-part-opal.webp) | 0.100 | 0.097 | 0.054 |

In the 1608 × 1140 PNGs the patches start at (414, 583), (344, 623) and (704, 685), and measure 198 × 33, 342 × 58 and 180 × 60 pixels, respectively. Use the linked WebPs for visual inspection only. Their compression error can exceed these small differences.

The long window streaks remain in both pairs. At midnight the contrast of each of the two dark bars changes by less than 0.07 levels at native size and 0.13 at phone size. **Inside the shade**, the 20 × 10 lining sample at (330, 822) rises from 124.78 to 130.48 Y′. Extra bounces do return light to the cavity. Test the shape of the outer brass and its surface finish separately.

### What changes with more triangles?

The [mesh comparison](../../studies/reading_lamp/examples/reflector/index.html#test=mesh&time=dawn&view=part&cut=50) uses the same unlit lamp at first light. Tripling both sampling directions on the shoulder brings the shade from 405,504 to 771,840 triangles. Both dark bars stay visible above the blue enamel.

To follow those reflections, read five vertical strips in each 6× PNG. Use 10 × 32 pixels starting at y = 688 and x = 749, 772, 798, 834 and 854. For each dark strip, subtract its mean Y′ from the average of its two brighter neighbours. A high value means a strong dark stripe. These fixed windows measure these two stripes only. Check the rest of the bell for any displaced reflection.

| Outside brass at dawn | First bar | Second bar |
| --- | ---: | ---: |
| [Original flutes](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-opal.webp) | 85.35 | 66.45 |
| [Same shape, denser mesh](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-dense.webp) | 85.22 | 68.72 |
| [Same shape, surface-length grain](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-metric.webp) | 78.69 | 62.47 |
| [Original flutes, satin finish](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-sateen.webp) | 63.23 | 46.65 |
| [Smooth, denser mesh, original finish](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-plain.webp) | 46.07 | −21.71 |
| [Smooth, denser mesh, satin finish](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-cut.webp) | 30.78 | −18.99 |

The [grain test](../../studies/reading_lamp/examples/reflector/index.html#test=maps&time=dawn&view=part&cut=50) keeps the 405,504-triangle shade. It measures the brush along the curve and around the turning axis. This slightly softens the streaks. Both remain conspicuous at 390 px, with a contrast of 75.43 and 61.73 against 81.58 and 66.53 on the control.

The [surface test](../../studies/reading_lamp/examples/reflector/INVESTIGATION.md) traces the ideal reflection across 120° at the 19 mm section. It reverses direction 16 times at both densities. The smooth profile gives zero reversals there.

The [matched brass test](../../inventory/index.html#item=reading-lamp&method=dome) now isolates the cause. Hold the material and the 771,840 triangles fixed. Removing just the shallow ribs changes the five-strip reading from 85.22 and 68.72 to 46.07 and −21.71. The negative value means the old dark bar is now brighter than its neighbours. The second repeated window disappears. Check the [reflection plot](../../studies/reading_lamp/examples/reflector/index.html#test=die&time=dawn&view=part&cut=50) against that view. With the smooth shape, changing the finish to satin also reduces the mean red minus blue on the six traces from 57.76 to 30.40. Keep the warmer material while revising the bend at the right of the window.

### What happened to the bend above the enamel?

Use the [shoulder comparison](../../inventory/index.html#item=reading-lamp&method=curve) at 6×. The [earlier curve](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-arcgold.webp) and [fuller curve](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-broadgold.webp) both have 910,080 triangles in the shade, a warm brushed finish and the same glass. Both use the same camera and first light with 28 samples on CUDA. The right edge of the window turns back towards the enamel on the earlier shade.

In the 1608 × 1140 PNG, follow a vertical strip centred on x = 830. Average the display brightness Y′ in 12 × 8 boxes centred at y = 688, 696, …, 808. For each interior box, take the highest mean above and the highest below. Subtract the current mean from the smaller of those two peaks. Keep the largest positive difference. This measures the dark gap between bright regions. The [reflected ray paths](../../studies/reading_lamp/examples/reflector/index.html#test=curve&time=dawn&view=part&cut=50) give a separate check on the shape of the metal.

| Curve | Brightness at y = 704 → 768 → 800 | Deepest dip / 255 | Dip at 390 px / 255 |
| --- | --- | ---: | ---: |
| Earlier | 243.4 → 159.7 → 233.2 | 73.5 | 75.5 |
| Fuller | 222.0 → 240.6 → 233.2 | 1.1 | 1.0 |

The fuller curve carries a broad highlight with no distinct second peak. The difference survives shifts of up to two pixels and widths of 8, 12 and 16 pixels. These readings describe the visible contrast in this strip. They do not measure an angle or identify the illuminating panel.

The last [polishing trial](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-dressed.webp) shortens and angles four passes. Against the [longer strokes](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-pearlwipe.webp) the texture looks less uniform on the steep right edge. The native dip remains 1.1 and the 390 px dip rises from 1.0 to 1.3. The reflection still crosses the shoulder smoothly.

#### Does the repeated highlight survive before denoising?

Compare the [old shoulder at dawn](../../studies/reading_lamp/examples/reflector/evidence/dawn-flare-fitting.webp) with the [new shoulder](../../studies/reading_lamp/examples/reflector/evidence/dawn-flare-dressed.webp), then [the old at midnight](../../studies/reading_lamp/examples/reflector/evidence/night-flare-fitting.webp) with the [new at midnight](../../studies/reading_lamp/examples/reflector/evidence/night-flare-dressed.webp). Each 1440 × 1080 pair uses the same 18× camera, 56 samples, CUDA, seed 23, lighting and exposure. Use the original PNG and scene-linear passes for measurements. The linked WebPs are viewing copies.

Start at (580, 610) and take 16 adjacent cells of 30 × 44 pixels from left to right. Count a peak when an interior cell is brighter on average than both its neighbours. The first cell is number one. At both hours the old highlight has three peaks and the new one has one. This holds for noisy linear light, denoised light, the glare pass and the display image. The values below come from the display image.

| Light | Old peak cells 4, 9 and 14, mean Y′ | New peak cell 6, mean Y′ | Pixels with Y′ ≥ 254, old → new |
| --- | --- | ---: | ---: |
| 06:15, off | 237.6, 247.7, 234.3 | 238.0 | 1,222 → 15 |
| 00:00, on | 174.4, 200.7, 166.4 | 175.3 | 0 → 0 |

The bright pixel count uses a separate 480 × 260 rectangle at (580, 560). At dawn the red channel still reaches 255 in 41,171 of 124,800 pixels, down from 64,797. The two stars just below the shoulder align best at zero whole-pixel shift over ±3 px. Broken marks on the right follow the brushing at both hours. Some noise may recur with a fixed seed. The whole head changes in this pair. The [die comparison](#what-changes-with-more-triangles) isolates the effect of the flutes.

### What happens when the source and bell change together?

At midnight, compare the [fluted original with the first opal cover](../../studies/reading_lamp/examples/reflector/evidence/night-part-opal.webp) and the [smooth satin shade with the downward disc](../../studies/reading_lamp/examples/reflector/evidence/night-part-cutdisk.webp). The repeated bars give way to a broad reflection with a sharp bend at the right. The [corrected strips](#excluding-the-new-metal-rim) show how little the brightness varies over the glass. On the smooth shade in daylight the [original core](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-cut.webp) and the [downward disc](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-cutdisk.webp) both leave a smoky cast. The [etched cover](../../studies/reading_lamp/examples/reflector/evidence/dawn-part-faircovehand.webp) looks paler, though its lower edge nearly disappears against the lining. This trial changes the source, die and finish together. Use the separate controls before assigning a cause.

### Inside the globe

The [front of the globe](../../inventory/proofs/globe-field-2.webp) shows a different failure. The [existing chart](../../studies/star_glass/celestial.py) already puts the figures on an 82 mm radius and the fine points on radii between 89 and 96 mm. The small lights and lines have [emissive finishes](../../studies/star_glass/optics.py). In the front view the points, figures and lines can still read as one bright drawing. Judge the foreground and distant field in that view before using a sideways camera move to check the construction.

The [fluted cups at 2×](../../inventory/index.html#item=star-glass&method=spokes) sit against a darker field. The first chart and this trial use the same camera, dawn light and 28 samples on CUDA. The independent re-render of the first chart matches the corresponding Edition S image to within one 8-bit step per channel. At 390 px the new stars keep their different colours, but their matching circular rims give little clue which one is nearer.

A [matched comparison of short unlit pointers](../../studies/star_glass/examples/orrery/index.html#model=chart&light=0615-off&view=desk&compare=1&base=eclipse) keeps the two shaded stars and the distant field in place. The small marks around the points are visible at 2× and hard to group at 390 px. The [view without pointers](../../studies/star_glass/examples/orrery/plates/eclipse-0615-off-desk.webp) and the [view with pointers](../../studies/star_glass/examples/orrery/plates/chart-0615-off-desk.webp) each differ from the native PNG by a mean absolute Y′ of about 0.84 on the 0–255 display scale. Use the lossless images when measuring the points.

The [linked version](../../inventory/index.html#item=star-glass&method=figures) adopts two seven-point paths from the paper strip. Follow the strokes between the points as well as the points themselves. Both groups are recognisable at 390 px. The darker seat of the cool star and the gold seat of its neighbour help distinguish the two from the fine points behind. The paths, background and stars all change in this comparison. The camera, light, exposure, seed 23, 28 samples and CUDA device match. The [native study](../../studies/star_glass/examples/orrery/INVESTIGATION.md) separates the changes and records how the links fit.

#### Does the bright fan appear only when magnified?

Open the [cool star at 18×](../../inventory/index.html#item=star-glass&method=blue-star). Follow the upper rays out from the white centre. A bright blue fan fills much of the space between the lower ones. The difference also appears in the [room](../../studies/star_glass/examples/orrery/plates/almanac-0615-off-room.webp) and at the [desk](../../studies/star_glass/examples/orrery/plates/almanac-0615-off-desk.webp). The [midnight view](../../studies/star_glass/examples/orrery/plates/almanac-0000-on-desk.webp) has more contrast between the lower rays.

The following readings use independently rendered PNGs at 06:15 with the lamp off. Each uses 28 samples, seed 23, a fixed eye and the same CUDA device. Compare the lower half of a ring with the upper half, omitting the centre. Positive values mean the lower half is brighter. Numbers are means of display Y′ on a 0–255 scale, rounded independently.

| Native scale | Earlier difference | New upper | New lower | New difference |
| --- | ---: | ---: | ---: | ---: |
| 1× | −3.35 | 121.67 | 184.05 | +62.38 |
| 2× | −4.45 | 107.74 | 173.41 | +65.68 |
| 3× | — | 104.06 | 164.73 | +60.67 |
| 6× | −3.94 | 102.07 | 165.42 | +63.35 |
| 18× | −3.85 | 100.70 | 163.09 | +62.39 |

Use pixel centres measured from the top left. Divide by the magnification and add the origin of the room crop from the [view records](../../studies/star_glass/examples/orrery/proofs.js) or the [18× records](../../studies/star_glass/examples/orrery/diagnostics.js). The [projected centre](../../studies/star_glass/examples/orrery/rays.py) is (351.45437, 258.78864) in the 1664 × 936 room. Include radii 2.42 to 5.39 mm at a nominal 1.420079 room pixels per mm. Split horizontally at the centre. Keep the shading lip and all other visible surfaces. The 18× halves contain 23,769 and 23,840 samples. Displacing the centre by −0.5, 0 or +0.5 room pixel on each axis gives differences from +60.68 to +65.58 at 18×. At midnight with the lamp on, the 2× difference falls to +45.80.

The earlier and later versions have different interiors. This test establishes that the asymmetry survives the change in scale. To identify what illuminates the lower fan, use the [measured light paths](../../studies/star_glass/examples/orrery/REVIEW.md) and [separate panel test](../../studies/star_glass/examples/orrery/vault_control.py).

Switch off only the Vault panel at 18×. Compare the [normal room light](../../studies/star_glass/examples/orrery/plates/almanac-0615-off-fan.webp) with the [diagnostic](../../studies/star_glass/examples/orrery/plates/no-vault-0615-off-fan.webp). The upper half of the same annulus drops from 100.70 to 97.66, the lower half from 163.09 to 139.47. The lower area above Y′ 188 falls from 53.94% to 22.99%. A difference of 41.81 levels between halves remains. The panel brightens the lower fan, but the fan persists without it. Keep the original room lighting and the asymmetric cup.

From Studio, `node scenes/edition/qa/desk.cjs` checks the [seven reference images](../../inventory/proofs/desk-review.json) and repeats the measurements. To compare a later design, use `node scenes/edition/qa/desk.cjs --measure OFF.webp ON.webp BULB.webp` with the two 1664 × 936 midnight frames and the 1584 × 1188 lamp inspection at 18× with the light on. Keep the same framing, light and exposure. The measurement command checks image sizes and samples the same pixels. Check the render records separately before comparing results.

#### Does the last light clear the window reflection?

At the right end of the blue figure, [turn the last fibre](../../studies/star_glass/examples/orrery/terminal/README.md) 15° towards its neighbour. Five pieces turn together and one short link follows its sockets. Keep the receiver holes, the other points and the position of the dial fixed. The calculated clearance in the 1× image changes from a 0.94 px overlap to a 4.31 px gap. These are projected distances, with the radius of the outer glass bead taken into account.

The [probe](../../studies/star_glass/examples/orrery/terminal/probe.py) reads along the horizontal line from the projected centre of the bead to a fixed point in the reflected panel. The value below is the darker endpoint minus the darkest intervening sample in display Y′, from 0 to 255. Zero means no darker pixel could be resolved on that line. It cannot establish physical contact. Smaller widths use Lanczos resampling of each entire native PNG.

| Whole room | Unmoved, all four sizes | Turned, 1664 px | 390 px | 360 px | 240 px |
| --- | ---: | ---: | ---: | ---: | ---: |
| 06:15, off | 0 | 131.05 | 23.02 | 23.98 | 1.78 |
| 00:00, on | 0 | 69.19 | 52.87 | 48.40 | 1.13 |

At 390 px the final light has lost some brightness as well as the unwanted overlap. At 240 px use a closer view to judge the two end points. The projected distance between them falls from 15.50 to 11.07 px at native room width.

At 2× and 390 px the final light now clears the reflection by 126.09 levels at first light and 71.67 at midnight, up from 0 and 2.86 with the [same probe](../../studies/star_glass/examples/orrery/terminal/probe.py). That is the useful viewing size for reading the whole figure.

Check the other side of the light too. Sample along the segment joining the last two centres in the same 2× images. A second check using Sharp’s Lanczos3 resampling at 390 px puts the remaining dip between them at 99.30 levels at first light and 131.64 at midnight, down from 127.34 and 150.92. All fourteen other sampled centres change by less than half a level at this size. In a 390 px view of the entire room the dip between the last two points is just 16.62 and 27.31. On such short spans the exact number depends on how the image is reduced.

In the [6× comparison](../../inventory/index.html#item=star-glass&method=end-star) the last two lights remain separated by a dip of 150.43 levels along the shorter link, compared with 145.34 before. The dip towards the panel rises from 20.90 to 140.97. These readings come from the full 1356 × 1230 crop at first light. Keep the angled fitting.

At midnight, compare the [straight fitting](../../studies/star_glass/examples/orrery/plates/almanac-0000-on-pair.webp) with the [15° fitting](../../studies/star_glass/examples/orrery/plates/terminal-0000-on-pair.webp). At native 6× the dip towards the panel rises from 8.43 to 83.12 levels. Across the shortened link it falls from 196.36 to 176.98. The last two points still read separately. The six pairs across both times use identical mounted study inputs apart from the fitting.

The four full frames use the isolated study's camera, seed 23, 28 samples and the same CUDA device. Registration error is below 0.00016 px. At first light the two native PNG digests begin `c24af05a7943` and `4cd2753e0e64`. At midnight they begin `d85c36496a0e` and `cb7bf179a6f1`. Reproduce the midnight pair with the same [terminal worker](../../studies/star_glass/examples/orrery/terminal/render.py) and the matching `0000-on` controls. The lamp in these four images is the earlier fitting. Assess its replacement separately in the combined room.

## Reproduce

From Studio after [renderer setup](../RENDERER.md), run these checks without rendering. The last line looks up the dial face in the generated part list.

~~~powershell
.\run.ps1 -m scenes.edition.qa.geometry original
.\run.ps1 -m scenes.edition.qa.geometry live
.\run.ps1 -m scenes.edition.qa.combined
node -e "const r=require('./.work/observatory-supervision/geometry-live.json'); console.log(r.studies['star-glass'].parts.find(p=>p.pieceId==='equator.face'))"
~~~

The original room geometry begins `b93df1f1992d`. Checkpoint P has source `46e4f0e192ba` and geometry `421ea996586e`. Atlas R has source `f6f0c36b37a8` and geometry `3fdaac149a69`. The two atlas input changes were `leaves.py` and `profile.py`. Full hashes, material connections, bounds and scale are in the census reports. See [ideal reflections](REFLECTIONS.md) for a separate check on what a surface can reflect.
