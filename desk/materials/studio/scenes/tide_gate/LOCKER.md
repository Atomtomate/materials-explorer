# Which part of the light in the hoist is dust?

[Move the shutter](index.html#detail=locker) · [Mark the two sampling strips](index.html#detail=locker&marks=strips) · [Find the direct rays](index.html#detail=locker&marks=centres) · [Isolated fixture](dust/README.md) · [Material and resolution](dust/TRANSITION.md)

The cotton hoist gives us a dry, shaded recess close to the camera. The front opening faces the jetty and stays open. Sun enters through the split louvre at the back. A bronze shutter can move 64 mm across that second opening. Every piece of lint stays where it is. This lets us isolate the light carried by a fine suspension, the light reflected from individual tufts and the effect of closing the louvre.

**Decision.** Keep the shaft inside the drum. Keep a separate view through the front opening. The continuous pool of light survives removal of the individual tufts. The large points are traceable to the suspended cotton. A shaded point can still return light from elsewhere in the harbour.

## Eight exposures

Both halves of a comparison use an 80 mm lens, the full third harbour assembly, a bearing of 22.5°, an elevation of 8.2°, the same sky, all eight local circuits and the same camera. The projection is 1,440 × 810. Blender 5.2.6 LTS, Cycles on a GeForce GTX 980 Ti with CUDA, 112 samples per pixel and five volume bounces. AgX Medium High Contrast at +1.75 EV is for inspection. All measurements use unfiltered scene-linear EXR values, before the exposure adjustment and image denoising.

| Materials | Shutter open | Shutter closed | Second open seed |
| --- | --- | --- | --- |
| Clear recess | [Clear](plates/locker-4.webp) | [Clear](plates/locker-5.webp) | |
| Fine suspension | [Suspension](plates/locker-2.webp) | [Suspension](plates/locker-3.webp) | [Suspension](plates/locker-7.webp) |
| Fine suspension and tufts | [Full](plates/locker-1.webp) | [Full](plates/locker-0.webp) | [Full](plates/locker-6.webp) |

## Where the shaft comes from

The [projection](bench/locker.py) uses the lower slot and the direction of the sun to locate the first strip. The second runs parallel, 232 pixels above it. Each region contains 17,712 pixels. The two estimates of brightness use Y = 0.2126 R + 0.7152 G + 0.0722 B.

| Mean Y | In the shaft, open | In the shaft, shut | Above, open | Above, shut |
| --- | ---: | ---: | ---: | ---: |
| Clear recess | 0.0008372 | 0.0008366 | 0.0007283 | 0.0007262 |
| Suspension | 0.0197911 | 0.0027923 | 0.0024327 | 0.0021657 |
| Suspension and tufts | 0.0198277 | 0.0028321 | 0.0025033 | 0.0022336 |
| Suspension and tufts, second seed | 0.0198745 | | 0.0025385 | |

Closing the shutter reduces the full strip by **85.72%**. The second strip loses **10.77%**. With the tufts hidden, subtract the clear recess from the suspension and compare this change between the two shutter positions. The difference is 0.016998 in the shaft and 0.000265 in the strip above. The fine suspension accounts for almost the entire change through the middle of the shaft. Individual tufts add short, bright peaks.

## Which points dim?

The solid geometry admits a ray to the middle of the sun from 31 of 234 tuft centres. Of these 31, 15 see all 197 sampled directions on the solar disc. A further 21 with a blocked centre see at least part of the disc. Closing the shutter admits no sampled directions. From the original 25° bearing the full gate pier blocks all sampled directions, even with the shutter open. The isolated fixture removes that obstruction. A ray that clears the masonry can still lose energy to clouds and local haze.

The [meter](bench/locker.cjs) subtracts each no-tuft exposure from its paired exposure and sums the signed Y difference inside a radius of 2.25 pixels about each predicted centre. Detection here means the sum exceeds 0.025 in these units. The 99th percentile over 333 adjacent blank tests was 0.01068 and the maximum was 0.01849. The threshold is an aid for comparing the raw frames. It does not predict whether a point will stand out on a given screen.

| Geometry | Projected centres | Above threshold in both open seeds | Above threshold in the closed exposure | Brighter open in both seeds |
| --- | ---: | ---: | ---: | ---: |
| Direct through centre | 31 | 30 | 27 | 31 |
| Edge of disc only | 21 | 19 | 16 | 14 |
| Full geometric shadow | 181 | 103 | 119 | 49 |

One further centre is hidden from the camera. The median signed drop between the first open frame and the closed frame is 0.43567 for the direct group, 0.04003 for the edge group and 0.000080 in shadow. For 30 direct centres the smaller of the two open readings exceeds the closed reading by more than the detection floor. The single closed subtraction has no second seed in this series.

- [Fleck 203](index.html#detail=locker&marks=203) covers 10.316 square pixels. Its entire solar disc is clear. Its signed signal is 3.9642, 0.3995 and 4.0424 for open, shut and repeated open.
- [Fleck 132](index.html#detail=locker&marks=132) covers 0.201 square pixels. Only 91 directions out of 197 reach it. Its readings are 0.01565, 0.00573 and 0.00683. Geometry alone would overstate what we can detect.

Pixel size, choice of aperture, sky, camera samples and surroundings all affect the result. Compare an open and closed state **within one series**. See the [angular comparison](dust/TRANSITION.md) for what changes when the frame is smaller. Distinguish the simultaneous presence of a point in two exposures from the difference in its brightness.

## Does the powered signal light the dust?

In the [grouped shutter pair](dust/FIT.md) the natural group accounts for 99.992% of the signed excess in the 31 central disks. It includes the world, sunlight and their subsequent bounces. It cannot distinguish an open patch of sky from light reflected by wood. A single nearby disk contributes most of the already small powered sum at the larger radius. Avoid ranking the individual lamps by those tiny differences.

The distinction between two kinds of reduction matters here.

| Question | Native | Half width | Quarter width |
| --- | ---: | ---: | ---: |
| Closed, sum in a disk of radius 2.25 output pixels | 27 | 8 | — |
| Closed, radius 2.25 native pixels with fractional coverage and constant units | 26 | 26 | — |
| Closed, radius 4.5 native pixels with fractional coverage and constant units | 26 | 26 | — |
| Open, repeatable local contrast above 0.010, original lint | 30 | 25 | 12 |
| Open, same test with the narrower sizes | 31 | 28 | 18 |

The first row measures averages over blocks with four times as much area at half width. Summing them without restoring their area raises the effective threshold fourfold. Restoring area alone moves eight to 26. Fractional coverage takes point 216 from 0.02518 to 0.02295 in the native measurement, moving it below the floor. All four block alignments and both fixed angles give the same five misses. Redistributing light along the boundary still changes the signed total by −7.20% in the narrow disk and −0.41% in the wide one at the original alignment.

I reran the [six aperture tests](dust/test_aperture.py) against the original EXRs. Reading all 620 rows of the [independent table](dust/aperture.csv) again confirmed the areas and identities, the 99.943% minimum natural share and a peak signed group error of 4.17 × 10⁻⁹ or less. See the [complete aperture note](dust/APERTURE.md) for the blank tests and threshold sensitivity.

The last two rows ask what can be detected **without subtraction** in the open compartment. The Gaussian centre is compared with its surrounding annulus in each seed separately. The size treatment preserves projected area summed before overlap. It loses some individual large flecks. I favoured the original in the [large print](index.html#detail=lint) and the narrower distribution in the [small one](index.html#detail=lint-small) before reading the [key](dust/fit_key.json). Keep the original in the harbour at every width. The [unlabelled trials](dust/blind/index.html) remain available for another reader.

## Replay

The frozen assembly is in `D:/Constellate-render-cache/TideGate/joint/hatch-3/code`. The output folder holds `survey.json`, the eight PNG and EXR pairs with individual build receipts, `measure.json` and `fibres.csv`. The field meter checks the camera, bulbs, samples, assembly source fingerprints and output digests before taking readings.

From the frozen code root, with the studio's Blender Python and an empty destination, run `python -B -m scenes.tide_gate.bench.locker <destination>`. Use `--survey` to check geometry before rendering. From the studio root, run `node scenes/tide_gate/bench/locker.cjs <destination>`. The later assemblies have different skies and fittings. A new measurement there is a separate transfer test.
