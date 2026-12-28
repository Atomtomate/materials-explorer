# Does the drift transfer to dawn and night?

[Daylight and the profile](SHORE.md) · [Dawn transfer](look.html#drift-dawn) · [Night transfer](look.html#drift-night) · [The independent Beam switch](BEAM.md) · [The independent phase test](PHASE.md)

**Keep F unchanged at all three hours on this fit.** It anchors the daylight tail and costs little on the lamps. Leave D available as the three-hour control. There is no need to change the bank with the sun. Use the same [drift module](../drift.py) in a clean T1 slot each time, with [wall.py](../wall.py) and [wind.py](../wind.py) beside it.

```python
from scenes.tide_gate.air import drift
receipt = drift.build(scene, "field")
```

In another clean build, `drift.build(scene, "control")` restores D. The integrated public module retains its original behaviour. The [four lit prints and readings](transfer/metrics.json) share one seed. The two D prints are the exact on frames in the Beam study. The paired F prints change only T1. Select **Closer view** to inspect the right third of each inlet at up to twice its native width or disable it to see the whole crop.

## What survives at night?

![D at night, all circuits on](plates/night-wall-inlet-on-1827.webp)
![F at night, all circuits on](transfer/night-drift-inlet-on-1827.webp)

The blue shaft, amber cores and dark hull read alike. Look just to the right of the nearest brass cap. In D a faint blue-grey line hangs in front of the rock. F carries it lower into the dark base of the cliff. The warmer lamp retains its colour and shape. The cost is local contrast against a slightly lighter background.

| Same night, all circuits on | Wall D | Drift F |
| --- | ---: | ---: |
| Nearest lamp, Buoys group Y | 5.16769 | 5.16769 |
| Middle lamp, Buoys group Y | 5.31193 | 5.31193 |
| Far lamp, Buoys group Y | 4.43915 | 4.43915 |
| Nearest lamp over left flank, stops | 7.448 | 7.448 |
| Nearest lamp over right flank, stops | 7.756 | 7.704 |
| Nearest lamp over upper right flank, stops | 8.145 | 7.997 |
| Blue shaft, Beam group Y | .15724 | .15724 |
| Lower curl, Beam group Y | .05718 | .05719 |
| Water, Beam group Y | .01678 | .01677 |
| Foot at the cliff, all groups Y | .01170 | .01334 |

Mean Buoys RGB at the nearest core remains (10.156, 4.148, .582). The upper right flank gains .00199 Y, the lower flank loses .00014. Together they cost **.052 stops**. Against just the upper rows the lamp loses **.148 stops**. The bright white centre in AgX conceals much of the source colour. The raw group reading and the perceived outline answer different questions. On the central shaft the total Y changes by less than .000001. The 57 water pixels average .03713 Y with D and .03706 with F. These differences describe moving the mist with all eight circuits on.

Using medians for both core and right flank increases the apparent loss from .052 to .203 stops. The AgX display contrast against that flank falls from .790 to .778. The left stays at .752. The middle lamp sees a much brighter area to its right than to its left. Its two separations stay within .003 stops of D. At the far lamp both changes are below .001 stops. An independent visual review found the extreme right wall a little fainter and the amber light and blue shaft still distinct.

## What survives in the dawn shadow?

![D at 22.5° and 8.2°, all circuits on](plates/dawn-wall-inlet-on-1827.webp)
![F at 22.5° and 8.2°, all circuits on](transfer/dawn-drift-inlet-on-1827.webp)

The cliff loses the white daylight line in both. On the lit side a short blue wisp runs under the gold point of the right banner. Beyond the near lantern the foot of the wall gains about **1.5 code levels** in the eight-bit print with F. The higher crest changes by .2. This is a subtle change in a shadowed patch. There is little evidence for visible outward motion at this hour.

| Same dawn, all circuits on | Wall D | Drift F |
| --- | ---: | ---: |
| Nearest lamp, Buoys group Y | 5.16374 | 5.16374 |
| Nearest lamp over right flank, stops | 5.444 | 5.438 |
| Same separation, median estimate | 6.260 | 6.222 |
| Display contrast against that flank | .425 | .422 |
| Blue shaft, all groups Y | .84643 | .84643 |
| Blue shaft, Beam group Y | .15655 | .15655 |
| Lower curl, Beam group Y | .05615 | .05607 |
| Water, Beam group Y | .01784 | .01783 |
| Whole 64 × 72 cliff window, all groups Y | .12069 | .12033 |
| Last 40 pixels, upper 36 rows Y | .11533 | .11634 |
| Last 40 pixels, lower 16 rows Y | .11207 | .11505 |

Using the [daylight screen test](SHORE.md), mean positive ΔY above the open frame in the 64 × 72 px window drops from .09032 by day to .00679 at dawn with F. The low share rises from 11.6% in D to 17.0% in F at dawn and from 15.9% to 33.5% at night. At night the mean positive change is only .00247 in F. A large percentage in that dim tail can describe very little absolute light.

Both dark hull scores remain .932 at dawn and .930 at night. The triangle of rock below the lighthouse holds at .660 and .282. The wider 222-pixel water core receives .02261 from Beam at dawn in either version and .02233 → .02232 at night. All of these values round at the precision shown. The F shots took 72.3 s at dawn and 59.4 s at night after admission on the shared GTX 980 Ti, against 56.2 s and 44.6 s for D. These are one-off total crop times with a changing machine load. The additional 53 shader nodes in the hook are a known cost. These timings do not isolate their cost.

## Locked comparison

Keep D untouched. Use [the same F](../drift.py) across the entire day. In each of two new 984 × 294 px crops change only the T1 source from D to F. Compare them to the two retained, all-on D crops. Keep the original hatch-3 scene, full 1,536 × 864 camera, 24 samples, seed 1827, five volume bounces, 0 EV, AgX Medium High Contrast and all eight local circuits. Dawn uses the 22.5° / 8.2° sun. Night uses the 119° / 29° moon. The [smaller daylight comparison](SHORE.md) already holds all local circuits off. These controls do not vary g or switch any lamp.

## What to check before seeing the new inlets

At the three real mooring lights, project a rectangle about each luminous body at Z = 1.177 m. Use horizontal offsets from −.14 to +.14 m and vertical offsets from −.18 to +.18 m. Sample the neighbouring strips at horizontal offsets of .33 to .49 m on either side at the same rows. The [gate camera](lock.json) looks slightly up. Round edges to include the pixel centres in each window. Coordinates refer to the full gate, upper left origin, right and bottom exclusive.

| Marker | Core | Left flank | Right flank |
| --- | --- | --- | --- |
| Near | 1396 473 1420 504 | 1365 473 1379 504 | 1436 473 1450 504 |
| Middle | 1316 459 1326 473 | 1302 459 1309 473 | 1334 459 1340 473 |
| Far | 1272 455 1279 463 | 1264 455 1268 463 | 1283 455 1287 463 |

Keep each flank separate. The nearest right flank at rows 473–487 faces the droplet edit. Its lower rows can pick up water. The middle flanks lie in the blue shaft. The cores include the mantle, glass, struts and a thin gold band. Report what the eye receives in the Buoys group and in the combined linear image. Compare the core with each flank in stops, log₂(mean core Y / mean flank Y), and include medians. A bright lamp can clip in the display even as its raw signals change. Include the displayed brightness contrast as well. A change in the background matters even with a constant core.

For the blue shaft use the existing 189 pixels and the same-sized clear sightline above it. Read both the total and the Beam group. Look also at the lower right streak and the 57 water pixels in [the Beam study](BEAM.md). Use the same previously chosen image windows at the cliff, along with the final 40 pixels of that window. The upper 36 and lowest 16 pixels test crest and foot separately. Check the original dark enamel and the gap under the tower. Keep same-seed changes and source-group differences distinct. The on-frame groups include indirect paths. This series has one seed per light and tests the assembled appearance, without estimating a sampling confidence interval.

## Solar sensitivity without new exposures

The [geometry survey](sunbreak.py) takes the original dawn geometry and queries three directions. It leaves the entire environment, lights and materials untouched. First repeat the finite-disc and chamber checks at 22.5° / 8.2°. Then use 21° / 8.2° and 21° / 6.8° as geometric queries only. Trace to the first surface, treating glass as an obstruction and skipping pure medium boxes. Count direct geometric openings. These checks do not include extinction on the solar path or replace lighting tests on a different fit.

Sample the real hook in the [inner and outer windows](SHORE.md) up to the nearest surface along each camera ray. First use a centre ray per 4 × 4 px cell with 48 equal depth intervals. Repeat at 2 × 2 px and 96 intervals. Weight each midpoint by σₜ times segment length. At every nonempty midpoint test a 0.65° sun disc with 13 directions in the coarse run and 23 in the finer one. For each profile divide the sum of open weights by that profile's total weight. The finer result and the change with refinement describe how much of the visible mist has an unobstructed sun path. This weighting integrates optical depth along the visible path. It omits extinction back toward the camera, solar radiance, phase and multiple scattering. The [angular control](PHASE.md) answers a different question.

### The pier and the hills share the shadow

The [survey](shore/sunbreak.json) has 54,904 active midpoints in its finer run, with common locations for D and F. At 22.5° / 8.2° the water towers are the first obstruction for 45.2% of the F outer window's optical-depth weight. The headlands block 35.5% and the outer caldera 15.7%. Only **3.5%** has a clear path. At the foot in the last 40 px, the two distant landforms together block **93.9%**. The centre of the hook sees no direct disc. That one point would miss the openings across the bank.

| Frozen geometry | D outer | F outer | F last 40 px | Inner, both | F foot, last 40 px |
| --- | ---: | ---: | ---: | ---: | ---: |
| 22.5° / 8.2° | 3.74% | 3.52% | 3.42% | 5.87% | 4.53% |
| 21° / 8.2° | 9.53% | 9.02% | 20.91% | 41.40% | 16.30% |
| 21° / 6.8° | 5.84% | 5.19% | 12.08% | 40.17% | 6.09% |

On refinement, F's outer fractions change by at most .11 percentage points, its last 40 px by .32 points, its inner window by .35 points and its foot by .46 points. These sensitivity checks vary the three sample densities together. The 5,515 unculled cross-checks per key in the finer run agree with the conservative bounding-box cull.

### A different opening can matter more than the drift

| Probe on the same fit | 22.5° / 8.2° | 21° / 8.2° | 21° / 6.8° |
| --- | ---: | ---: | ---: |
| Eye, clear rays of 997 | 224 | 441 | 658 |
| First strand, clear rays of 997 | 12 | 627 | 890 |
| Far white direction at the same depth | 449 | 997 | 997 |
| Far white direction at the second strand | 997 | 997 | 997 |
| Above nearest lantern | 0 | 24 | 811 |
| Shaft witness | 997 | 997 | 997 |
| Water under spot axis | 0 | 997 | 997 |
| Chamber, unobstructed central rays / internally open | 31/31 | 14/24 | 36/36 |

The chamber uses individual motes and the central direction, independent of the 997-ray disc tests. The original key leaves the chamber open while almost missing the first isolated strand. Moving to 21° could expose that strand, brighten the water under the spot and increase the brightness behind the middle lantern. The **21° / 8.2°** option opens more of F's extreme tail but the gate blocks ten of the 24 internally open chamber rays. The **21° / 6.8°** option opens the chamber in this geometry while increasing both geometric access and forward weight on the far stripe. Watch the far dark paint for extra veiling and the blue gate shaft for competition from solar light.

Recheck the chosen solar view against its actual fitted arch. A moved arch, a different pier or altered cloud coverage can change the outcome. The only rendered transfer uses the original key.
