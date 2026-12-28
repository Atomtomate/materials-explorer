# When narrowing the lobe helps

[Compare the angular pair](look.html#angle) · [Direction calculation](angles.cjs) · [Broad HG field](broad.py) · [Receipts and geometry](angles/metrics.json) · [Visual controls](PROTOCOL.md)

**Narrowing the lobe helps the ferry at both keys.** It also leaves a long, pale belt over the harbour. The [wall treatment](WALL.md) is what restores the triangular gap under the near tower. The two comparisons isolate different changes.

## What the real ferry shows

The same dark enamel mask has 2,299 pixels. Compare it with the same port and starboard water under the locked 32 mm camera. The two dawn prints use 22.5° / 8.2° with all lamps on. The day prints have all local sources off. Use one sample seed, 1827, and 24 samples per pixel on the shared CUDA device. All luminances in this table are scene-linear Y.

| Fitted camera | Day g .68 | Day g .87 | Dawn g .68 | Dawn g .87 |
| --- | ---: | ---: | ---: | ---: |
| Mean dark enamel Y | .14958 | .10669 | .16842 | .14845 |
| Port reference Y | .73345 | .71796 | .42125 | .41407 |
| Starboard reference Y | .49931 | .46425 | .43737 | .45399 |
| Hull contrast | .757 | .820 | .608 | .658 |
| Hull contrast using medians | .770 | .842 | .576 | .643 |
| Rock-edge contrast | .237 | .309 | −.106 | −.138 |

The enamel darkens 29% by day and 12% at dawn. The original low field with g = .87 wins on both flanks separately and using mask medians. At dawn the rock under the tower is still brighter than the adjacent water in both fields. The narrower phase makes this reversal stronger. Within the independent shaft window, the gate contribution at dawn stays at .03811 in both. The later gain in [shaft visibility](BEAM.md) belongs to the changed banks.

![Fitted dawn with the low banks and broad phase](angles/dawn-broad-inlet-on-1827.webp)
![Fitted dawn with the same low banks and narrow phase](plates/dawn-original-inlet-on-1827.webp)

The distant appearance needs its own check. In this wide dawn inlet the middle stripe loses display contrast, .247 → .129. The far stripe also loses display contrast, .049 → .015, even though its three-pixel linear contrast rises from .463 to .506. Its block estimate falls from .618 to .583. This is a poor location to base a direction-of-change claim on one row.

## What the resolved marker shows

Keep the same camera and light state. Render the 336 × 256 px crop at a 6,144 px gate width. In each of two seeds compare 60 pixels of white with 60 of blue. Each pair changes just the same three phase values. **The narrower lobe helps the distant paint by day and hurts it at dawn.**

| Far band contrast, g .68 → .87 | Day 1827 | Day 3929 | Dawn 1827 | Dawn 3929 |
| --- | ---: | ---: | ---: | ---: |
| Linear means | .350 → .435 | .335 → .432 | .229 → .147 | .173 → .051 |
| Block estimate | .350 → .444 | .319 → .429 | .258 → .196 | .160 → .078 |
| Display contrast | .083 → .121 | .077 → .115 | .037 → .013 | .039 → .012 |
| Blue band Y from Natural | .452 → .319 | .478 → .307 | .577 → 1.257 | .601 → 1.299 |

![Daylight broad phase, seed 1827](angles/day-broad-scope-off-1827.webp)
![Daylight narrow phase, seed 1827](plates/day-original-scope-off-1827.webp)

![Dawn broad phase, seed 1827](angles/dawn-broad-scope-on-1827.webp)
![Dawn narrow phase, seed 1827](plates/dawn-original-scope-on-1827.webp)

Pooling each band across both seeds gives .342 → .434 by day and .201 → .101 at dawn. The original, narrower field puts more than twice the Natural-group light on the blue-band sightlines at dawn. By day the same change lowers that contribution. The middle stripe follows the same direction of change at both seeds. The far body's measured contrast remains sensitive to sampling. The [pixel test](STRIPES.md#could-a-few-pixels-explain-the-gap) gives a dawn range of .165–.243 with the broad phase and .040–.170 with the narrow phase when omitting any one pixel across both seeds. The ranges overlap slightly. The broad phase still wins within each paired dawn seed on both registered estimators and the trimmed readings.

This comparison explains why simply narrowing the phase everywhere is a poor way to tune the whole channel. The [low, interrupted banks](WALL.md) recover both the dawn ferry and the marker. In the separate geometry comparison, D gives .270 pooled far contrast at dawn. Its cost at night appears in the [actual Beam switch](STRIPES.md#the-blue-shaft-costs-distant-contrast-at-night).

## A sign change within one harbour

Use the original low banks with g = .68 and .87 on the skimming drift and two channel strands. Those three angular parameters are the **only** differences. All extinctions match on every path. The wind treatment and the wall trials are separate. A comparison of wall D with the original field also changes locations, phases and densities, so it cannot answer this question by itself.

For a point between the camera and a target, dot the unit vector **from eye to point** with the unit vector **from point to source** to get μ. Both reverse if one follows photons. The angle θ is arccos μ. Forward scattering is θ = 0. See the [Cycles implementation](https://github.com/blender/blender/blob/v5.2.0/intern/cycles/kernel/closure/volume_henyey_greenstein.h#L28-L39) and the [original derivation](../OPTICS.md) for the sign of the outgoing direction.

Relative to isotropic scattering, the [HG factor](https://www.pbr-book.org/4ed/Volume_Scattering/Phase_Functions) is (1 − g²)/(1 + g² − 2gμ)^(3/2). With a = .68 and b = .87 the factors cross where

```text
k = [(1 − b²)/(1 − a²)]^(2/3)
μ* = [1 + b² − k(1 + a²)] / [2(b − ka)]
θ* = 17.49564°
```

For θ below this value the .87 field has the higher factor. Above it the broader .68 phase has the higher factor. At dawn the original drift over the middle of the hull and the strand in front of the last white band lie on opposite sides.

| Direction | θ at dawn | Factor .68 → .87 | θ by day | Factor .68 → .87 |
| --- | ---: | ---: | ---: | ---: |
| Mid-hull inlay | 20.20° | 6.70 → 5.57 | 50.11° | 1.19 → .47 |
| Dark enamel witness | 21.01° | 6.35 → 5.04 | 51.02° | 1.14 → .45 |
| Cabin | 19.46° | 7.03 → 6.13 | 48.98° | 1.25 → .50 |
| Middle white band | 10.02° | 12.44 → 26.85 | 41.48° | 1.82 → .80 |
| Far white band | 9.50° | 12.76 → 29.52 | 41.40° | 1.83 → .80 |

The sun's direction **at the eye** is insufficient for this test. Along the actual white-band bearing at Y = 24.7 m, 449/997 dawn disc samples clear the structures. Farther along at Y = 43.1 m all 997 do. The near drift on the central hull bearing sees 855/997. [These counts](PATHS.md) precede extinction through the clouds. The day axis is clear at all three points on this geometry.

## How far does the angle result travel?

With source elevation fixed at 8.2°, the central solar direction favours .87 toward the far white band for azimuths from 5.63° to 35.37°. On the central hull bearing that interval ends at 19.09°. A different gate opening can alter access without moving the phase crossover. Changing the elevation also changes both intervals.

Project every one of the 2,299 measured enamel centres back through the 32 mm camera. Compare its angle with the crossover, allowing the full solar disc. At 22.5° the centre angles span 16.48° to 25.34°. Of the 2,299 directions, **2,220** give a lower .87 factor throughout the disc, **26** give a higher one throughout and **53** straddle the crossover. At the disc centre alone 40 of the directions favour .87. At the earlier 25° azimuth all 2,299 favour .68. That last check projects the earlier source bearing onto this enamel mask. It is not a second render or a reading from the proxy hull.

The factors average 6.27 → 5.04 over the enamel at the 22.5° central direction, with equal pixel weights. Under the daylight 38° / 37° key the corresponding averages are 1.13 → .45. These are angular weights for one incident direction. The density, the masks from the arch and clouds, incoming illumination, passive fill and additional bounces determine how much of that difference reaches the picture.

## What moving the key would change

The [calculation](angles.cjs) also projects the two proposed solar bearings onto the same enamel and stripe directions. No additional image uses these bearings. The last three columns hold g at .87.

| Solar azimuth and elevation | Hull favours .87 on whole disc | Mixed | Hull favours .68 on whole disc | Mean enamel factor | Far white angle | Far white factor |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 22.5° / 8.2° | 26 | 53 | 2,220 | 5.04 | 9.50° | 29.52 |
| 21° / 8.2° | 155 | 155 | 1,989 | 5.86 | 9.31° | 30.62 |
| 21° / 6.8° | 379 | 216 | 1,704 | 6.54 | 7.91° | 39.74 |

Moving only the azimuth raises the far white band's forward weight by about 4%. Lowering the sun as well raises it by about 35% relative to the locked dawn. A sunlit strand could veil the distant blue band more strongly. On most of the hull directions .87 still gives less forward light than .68. At the lower bearing, the two weights averaged over the hull draw closer, 6.54 against 7.16. [A separate test of obstructions](TRANSFER.md) asks which rays actually see the source. These geometric factors predict neither total light nor the sign of a measured contrast difference on a different arch.
