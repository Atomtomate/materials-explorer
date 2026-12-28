# Last point on the blue run

[Compare both fittings at native size and 390 px](../index.html#terminal). Keep [the linked instrument](../study.py) intact. Check a single change to the final star at port 12. In the [full room](../plates/almanac-0615-off-room.webp) a reflected panel meets that point. The [first return](../rim.py) through the inside of the crystal reaches about a quarter of its glass outline.

## What changes?

The [fitting](study.py) has two fabrication settings. Zero leaves every part in the original place. At −15° a rigid turn about the embedded foot of the last 15 mm fibre takes the tip, ferrule, glowing core and mantle with it. The two end tangents of the bridge follow their respective sockets. Its new body is formed on the same tool profile, with the original finish and part identity. The receiver blank, hole centres, fixtures, source powers, position of the press, dial and operating control stay fixed. All lights except this terminal remain in the same positions. This option is separate from changing the vernier reading.

The actual fibre, guide and the three nested parts of the light occupy five named pieces. Together with the bridge, exactly six of the 604 evaluated objects change. The [dry check](check.py) compares topology and position against the reference, repeats the contact test against every other part, verifies both seats, checks the two inclusions, and measures the tip's local sightline at three angles. A neighbouring object can be visible through glass even when two projected shapes overlap.

| Turn about Y | End spacing at 1× | Distance to reflected edge | Estimated gap after allowing for radius |
| ---: | ---: | ---: | ---: |
| 0° | 15.50 px | 0.62 px | −0.94 px |
| −5° | 13.95 px | 2.40 px | 0.83 px |
| −11° | 12.17 px | 4.50 px | 2.93 px |
| −13° | 11.61 px | 5.19 px | 3.62 px |
| −15° | 11.07 px | 5.88 px | 4.31 px |
| −17° | 10.55 px | 6.56 px | 4.99 px |
| −25° | 8.75 px | 9.20 px | 7.63 px |

These are projected distances [computed](probe.py) on a grid with step 1/48 px in room units. The span is the centre spacing of the last two illuminated points. The distance is the nearest ideal inside reflection of the room's Rim panel from the terminal centre. The gap subtracts the projected radius of the glass ball. A signed overlap at 0° prompted this test. I chose −15° for a gap just over four pixels while keeping the projected span about 11 px. The amounts are specific to this room and these points. The table is a design estimate. The following test uses actual native exposures.

## What changed in the room?

At first light in [the reference room](../plates/almanac-0615-off-room.webp), the end of the lower group blends into the warm patch. The [registered room](../plates/terminal-0615-off-room.webp), [2× globe](../plates/terminal-0615-off-desk.webp) and [6× detail](../plates/terminal-0615-off-pair.webp) are from the same fitted assembly. The [matched trial](render.py) holds every light and effect fixed. The same 28-sample CUDA room, at 1664 × 936, now has a dark gap. On reduction the little blue point appears dimmer once it is clear. At 240 px across the entire room it is barely distinct. Read the two figures at closer range.

The [probe](probe.py) is a horizontal scan at the predicted height of the light's centre. The two endpoints are the centre of the bead and a fixed point five room pixels to the right of its original location, within the panel reflection. Take the smaller endpoint level and subtract the lowest value in the interval. Zero means no darker pixel intervenes. Values are display luma out of 255. This is a local separation measure, sensitive to the sampling phase and the extent of the reflection. The mobile tests reduce the entire frame with Lanczos before scanning.

| First light | Straight end | Tilted end | Brightness at the point, before → after |
| --- | ---: | ---: | ---: |
| Whole room, 1664 px | 0.00 | 131.05 | 231.58 → 230.02 |
| Whole room, 390 px | 0.00 | 23.02 | 156.69 → 94.34 |
| Whole room, 360 px | 0.00 | 23.98 | 135.22 → 89.82 |
| Whole room, 240 px | 0.00 | 1.78 | 103.46 → 54.26 |
| Globe, 1336 px | 4.07 | 125.63 | 243.36 → 245.50 |
| Globe, 390 px | 0.00 | 126.09 | 208.35 → 193.53 |
| Globe, 360 px | 5.21 | 128.76 | 193.77 → 170.16 |
| Globe, 240 px | 0.00 | 76.11 | 151.68 → 121.74 |
| Detail, 1356 px | 20.90 | 140.97 | 251.95 → 251.46 |

At full resolution the three positions across the fitted end measure 230.02, 29.53 and 160.59. Both main stars keep their bright diameters, 12.15 and 15.76 px. The printed path and the drilling still agree. The centre of the last raised lamp is now displaced by 5.27 px in projection. The preceding six tips are unchanged. The physical travel is 3.916 mm. The last chord now tilts 39.53° in the picture instead of 27.0°. It shortens to 11.07 px. All other chords are at least 15.35 px. Keep this cost in mind when choosing between a more faithful drawing and a clearer tip.

The native residual check compares display luma over the end of the drawing, x from 473 to 499 and y from 245 to 270, in room coordinates. The upper bounds are excluded. Of the 650 pixels in this area, 81 change by more than ten levels. Only twelve outside it do so among the other 1,556,854. The mean absolute change outside is 0.0041 of 255. This is a local photographic change. Individual indirect paths and denoising still vary.

## Does the light run into its neighbour instead?

At 2× and 390 px the new blue point has a dark gap between it and the orange reflection. I still see the last two lights separately. The difference between the fittings is much harder to read at 390 px across the entire room. The dimmer point at the end of the shortened line is a cost of moving it.

[The adjacent-point test](probe.py) projects the actual centres above ports 11 and 12 to the image and interpolates along the straight chord between their centres. Compare the dimmer centre with the median of 17 samples in the middle third. A negative value means one end has lost its own bright peak relative to the centre of the span. It does not imply a missing light. The measurement combines the wire, the lights and the surrounding field.

| Image width | Spacing before → after | Dimmer centre minus middle, before → after |
| --- | ---: | ---: |
| Entire room, 1664 px | 15.50 → 11.07 px | 108.65 → 108.45 |
| Entire room, 390 px | 3.63 → 2.59 px | 51.66 → 14.57 |
| Entire room, 240 px | 2.24 → 1.60 px | 13.47 → −23.39 |
| Globe, 1336 px | 31.00 → 22.14 px | 107.33 → 103.06 |
| Globe, 390 px | 9.05 → 6.47 px | 127.02 → 101.76 |
| Globe, 240 px | 5.57 → 3.98 px | 84.89 → 39.67 |

Use the closer view to trace the whole lower figure. At the desk the changed link is enough to see the gap without breaking the pattern. At 2× the blue and gold primary stars retain apparent diameters of 23.51 and 27.75 px at threshold 164. The gap at 70° on the enamel changes from 53.7 to 53.4 out of 255.

The [previous detail](../plates/almanac-0615-off-pair.webp) gives the final point a warm fringe. In the [inclined version](../plates/terminal-0615-off-pair.webp) the last tip sits on the blue, with the original warm reflection to its right. The shortened pale metal bridge is visible up to the cup. No bright support appears on the other side. The two main lights retain bright diameters of 68.38 and 80.47 px at 6×. The local contrast measures 175.33 and 205.59 in both versions.

The [extra receipt](../diagnostics.js) records the original and new readings, including spacing, preceding centre, middle, final centre and weaker endpoint contrast for each chord in `span`. [The check](../diagnostics.py) repeats the measurements on both WebPs. The page uses the native readings. The displayed images are fitted to the screen in phone mode.

## Does the trade still work at midnight?

[Complete room](../plates/terminal-0000-on-room.webp) · [Globe](../plates/terminal-0000-on-desk.webp) · [6× pair](../plates/terminal-0000-on-pair.webp) · [Matched test](../index.html#terminal)

The reflected rectangle at the end of the drawing appears cool and dimmer now. The 15° fitting leaves a clear stretch of blue. The dip is smaller than at first light when viewing the globe. At the smallest full-room width the cost remains. Below are the native values and the reductions made from the same complete images.

| Midnight | Straight end | Tilted end | Brightness at point, before → after |
| --- | ---: | ---: | ---: |
| Whole room, 1664 px | 0.00 | 69.19 | 239.03 → 235.28 |
| Whole room, 390 px | 0.00 | 52.87 | 123.45 → 82.13 |
| Whole room, 360 px | 0.00 | 48.40 | 99.72 → 79.62 |
| Whole room, 240 px | 0.00 | 1.13 | 61.29 → 40.55 |
| Globe, 1336 px | 17.48 | 75.25 | 245.16 → 246.61 |
| Globe, 390 px | 2.86 | 71.67 | 196.79 → 188.42 |
| Globe, 360 px | 14.91 | 77.01 | 178.93 → 163.16 |
| Globe, 240 px | 0.00 | 50.91 | 127.91 → 108.92 |
| Detail, 1356 px | 8.43 | 83.13 | 251.95 → 251.46 |

The contrast above the middle of the shortened line is 131.94 at 390 px across the globe. For 390 px across the whole room it is 23.95. At 240 px across the room it falls to −19.48. The new point is easy to trace from the desk. A phone view of the entire room can only reliably show the main pair and their curved route. At 2× and midnight the 40° and 70° contrasts remain 81.3 and 49.9.

## Do the primary lights change?

Check both glass apertures using the first two spherical interfaces at 6×. Include the metal shade and any fingers seen in front of the glass. The [same test](probe.py) takes a matched pair of native captures at each time. The rule tests the whole disc, including shadow. An RGB difference can be just one step in one channel.

| Time and target | Samples | Changed RGB pixels | Mean absolute luma change | Maximum |
| --- | ---: | ---: | ---: | ---: |
| Dawn, blue | 9,088 | 126 | 0.00533 | 1.0000 |
| Dawn, warm | 9,130 | 199 | 0.00731 | 0.9278 |
| Night, blue | 9,088 | 239 | 0.00847 | 1.7874 |
| Night, warm | 9,130 | 248 | 0.00904 | 0.9278 |

None of the pixels moved across the 188 bright-area threshold in either direction. At threshold 164 the diameter of the blue star at midnight changes from 57.28 to 57.29 px. The warm star stays at 76.85 px. The angled fitting shifts the small light and shortens the last bridge. It preserves the two main stars to within the limits of these measurements. The [18× diagnostics](../index.html#fan) use the signed straight assembly.

## Why does a sliver of blue move at the side?

[Find the divided reflection](../index.html#shoulder). Through an inner cut the eye can see the old metal link below or the revised point above. The long-standing bright spot on the reflected rectangle sits farther left. The change at the shoulder is only a few pixels wide. At 19 × 19 geometric samples per pixel the model finds 26 affected pixels on the old metal and 43 on the new glass. In both sets of native 6× images all 26 darken and all 43 brighten. Some changes are under ten levels. [Check both polarities and the misses](../INVESTIGATION.md#what-moves-at-the-edge-of-the-glass). There is no change to the actual edge of the crystal.

## What fits?

The evaluated exterior has the same SHA-256 as the unaltered instrument. Clearances from the revised bridge to the two glass beads are at least 0.29352 and 0.13693 mm. End centres across all 24 seats are 0.09250–0.18381 mm inside their cups. Contact pairs at the original six objects are unchanged. The two luminous layers have at least 0.39778 and 0.41284 mm clearance. The altered parts are at least 4.80848 mm inside the crystal. The front line of sight is clear. So is that at −8°. The existing scale and cut shoulder intervene at +8°. No changes are made to the original armillary or to the printed strip.

In independent [assemblies with the original press](check.py), the fitting passed the full sweep test three times. The lower clearance bounds at 34.6° with the table cut and silver under the enamel, 0° with the prism cut and 50° with the brass alternative were 0.29861, 0.29864 and 0.29862 mm. In each case the outer geometry digest matched the corresponding unaltered build. The armillary carrier, shared materials and reader position stay fixed in each comparison.

## How is the inclined fibre supported?

[Compare the two sections](../index.html#inlet). Select **Whole** to follow the stem, **Foot** to inspect the inlet or **Cup** for the three glass bodies at the top. The plane through the base and both centres is offset 0.00017 mm to avoid equatorial mesh vertices. Its axes are fixed. The cup view recentres each section. The two measured centres lie at (0, 15) and (−3.882, 14.489) mm. The ideal turn axis is room Y. The angle in this section rounds to the same 15°.

[The profile check](profile.py) traces the actual triangle edges across both versions. All contours close. The receiver and inlet traces agree in both cases. The full height shown is the distance from the embedded end to the centre of the bead. The stem itself stops inside the glass. The small metal bridge runs out of this plane. It is omitted here so the individual joints are clear. [A section along a bridge](../index.html#span) shows its seats separately.

[The seat check](seat.py) uses the evaluated 28-sided end of the glass stem. From its centre and each vertex it intersects the front of the inlet along the stem and the rear in the opposite direction. All 29 positions are inside the original plug at both settings. The centre has 0.087 mm of engagement before tilting and 0.073 mm after. The shortest measured engagement increases from 0.019 to 0.034 mm as the end lies more evenly in the curved face.

| Turn | Range to front in mm | Range to back in mm | Minimum gap to dish in mm |
| --- | ---: | ---: | ---: |
| 0° | 0.01872–0.15583 | 0.45136–0.58844 | 0.47882 |
| −15° | 0.03412–0.11173 | 0.39554–0.47318 | 0.47050 |

The aperture check samples distances from the entire stem axis to the closest actual triangle of the dish at steps of at most 0.005 mm. Between two samples the distance to the surface cannot fall by more than half that step from the nearer sample. Subtract that allowance, the entire measured radius of the fibre and 0.0005 mm for numerical error. The resulting gap is a lower bound. Unlike this gap, engagement is sampled at the 29 positions. The foot is represented by glass embedded into the solid inlet. No drilled bore, bond layer, pull-out load or resistance to bending is established.

## Which files are loaded?

Use `scenes.studies.star_glass.examples.orrery.terminal.study` only for this check. [The actual import check](mount.py) in a clean mounted process found all [36 inputs](../mounted.json) of the linked assembly plus exactly one Studio file, [terminal/study.py](study.py). The parent digest remains `33b566cb57ef81a0377c8de013d556d5def66ef4e7560f8f2f3694eeb7bb2666`. The additional file has SHA-256 `b5e22170051b1c756cc044caf822708c4a1f181a98ccbfc7afe54335476849c8`. The combined sorted dictionary digest is `464f2031e410708ca29c5f0a34aa2faa5f0114d8c3594e8dc9fec1e18ace3811`. No diagnostic, plotting or rendering module is loaded by the assembly itself.

Calling `build(m)` loads the fitted end in this separate module. To recover the original position, pass `{"terminalDeg":0}`. Other angles are rejected. Only the linked interior is available. The [parent builder](../study.py) accepts no angle option and remains at its original position. Its existing signatures are unchanged.

## Reproduce

From Studio, use a fresh prepared Blender interpreter for each invocation. The first commands check imports, the seat and the assembly. At either extreme the same checks repeat against the press and verify the full 0–50° sweep. The worker with `--check` prepares the complete room and compares registration with the original scratch captures without making an exposure. Omitting the flag renders to separate scratch paths. It requires the [linked study's native controls](../README.md) at the same time and distance. No accepted proof or existing linked input is a target.

```powershell
$turn = 'scenes.studies.star_glass.examples.orrery.terminal'
python -X utf8 -B -m "$turn.mount"
python -X utf8 -B -m "$turn.seat"
python -X utf8 -B -m "$turn.profile"
python -X utf8 -B -m "$turn.check"
python -X utf8 -B -m "$turn.check" low
python -X utf8 -B -m "$turn.check" high
python -X utf8 -B -m "$turn.probe"
python -X utf8 -B -m "$turn.return_path"
$env:NOCTURNE_DEVICE = 'CUDA'
python -X utf8 -B -u -m cycles_device -m "$turn.render" 0615-off room desk pair --check
python -X utf8 -B -u -m cycles_device -m "$turn.render" 0615-off room desk pair
python -X utf8 -B -u -m cycles_device -m "$turn.render" 0000-on room desk pair
$raw = '.work/study-star_glass/orrery'
python -X utf8 -B -m "$turn.probe" "$raw/terminal-0615-off-room-28.png" "$raw/terminal-0615-off-desk-28.png" "$raw/terminal-0615-off-pair-28.png"
python -X utf8 -B -m "$turn.probe" "$raw/terminal-0000-on-room-28.png" "$raw/terminal-0000-on-desk-28.png" "$raw/terminal-0000-on-pair-28.png"
```

[Save the angled setting](../index.html#terminal) and pass its JSON file to `terminal.mount` for a clean import and build check. If the page verification script has run, the exact command from Studio is `python -X utf8 -B -m "$turn.mount" "$raw/viewer/star-glass-terminal.json"`. Both the default check and that exported setting loaded the 37 sources listed above.

The [return test](return_path.py) compares both fittings with the packaged 6× plates. Add `--grid 19 --raw` for the finer measurement on both native pairs. This is a geometric test. It makes no exposures.

The default `profile` command verifies [the saved cuts](cuts.js) without writing anything. `profile --preview` creates a scratch copy. Only `profile --drawings` replaces `terminal/cuts.js`. These drawings come from the evaluated objects. They do not enter the renders.

[Back to the comparison](../index.html) · [Investigation](../INVESTIGATION.md)
