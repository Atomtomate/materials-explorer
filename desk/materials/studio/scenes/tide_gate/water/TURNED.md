# A flight facing the water

[Geometry](turned.py) · [Frozen fixture and staff placement](turn_run.py) · [Previous layout](ASSEMBLY.md) · [Reference painting](../art/day.png)

## Coordinates for the parent assembly

The landing descends **toward the eye and to the left**. Its front edges drop to the right in the inlet projection. The original and the more widely spaced flights descend toward positive Y, so their vertical faces point away from the cameras. The new normal on each exposed front is `normalize((−1.02, −1, 0))`. The depths, time, sky, lights, water volume, impact, nearshore normal treatment and cameras are those of the previous opt-in finish. This test has no focusing map.

Use `scenes.tide_gate.water.turned.build(scene, "field")` instead of the original water builder in a new scene, or `turned.apply(scene)` once immediately after the original field build. The separate `shoal.py` builder must not also run on this flight. The turned builder already uses its finish. The control remains the original clear builder.

Use metres and zero-based j. The world to stair transformation is **q = Y + 1.02 (X − 0.9)**. Inboard distance v = q − L[j] is positive on the top surface. X is unchanged. For the inverse use `turned.point(j, X, v, z)`, returning `(X, L[j] − 1.02 (X − 0.9) + v, −depth[j] + z)`. The z argument is relative height above the tread. v is a Y offset. Divide by √(1 + 1.02²) to obtain the perpendicular distance. These rows include the receiving faces for a separate focusing estimate.

| j | X range | Front L | Back q | Top Z | Exposed front to Z |
| --- | --- | ---: | ---: | ---: | ---: |
| 0 | 2.68…5.00 | 8.38 | 9.28 | −0.14 | −0.35 |
| 1 | 1.82…5.00 | 7.23 | 8.38 | −0.35 | −0.61 |
| 2 | 1.38…4.62 | 6.26 | 7.23 | −0.61 | −0.93 |
| 3 | 0.96…3.72 | 5.35 | 6.26 | −0.93 | −1.30 nominal |

For exact geometry the front face begins at v = 0.003 m, with 14 mm bevels and 4 mm X margins at individual slab joints. The return projects 24 mm below the next depth to avoid cracks. The last face ends at Z = −1.324 m, with the rock bed locally recessed. Adjacent steps overlap in X over their shared range. Beyond the shorter end of the next course the return continues into the foundation. The blue strip is v = 0.032…0.215, top z = 0.008. The star rule rises to z = 0.011. The original garden tally lies at v = 0.276 ± 0.058. Dark backing runs from v = 0.337…0.408.

**Staff.** Set the pole axis to **(4.20, 4.614) m** with Z unchanged. The seat is at Z = −0.350 m on level two, q = 7.980. For an already built frozen fixture the staff translates by (2.08, 0.634, 0) m. The 170 mm footprint has over 69 mm of additional perpendicular clearance from the blue backing. The original rod shaft at X = 2.12 would now stand on the lower course. Move the entire group, including ticks and the buried heel. The new axis projects close to x = 990 in the 1024 px inlet, beyond the first buoy.

**Tally and eelgrass.** Carry j explicitly from the original loop. The frozen tally contains 48, 56, 64 and 72 boxes, eight vertices per box. [Fixture checks](alignment.py) infer each tally vertex's level from its height and each frond's level from its root. Stones and weed have 1,422 vertices per level. Apply `turned.remap(j,(x,y,z))` to points in the *original* 0.34 skew layout. With original q values (3.23, 4.27, 5.25, 6.10), set `X = xmin[j] + (x−0.9)(xmax[j]−xmin[j])/4.1`, `v = old_q[j] + 0.34(x−0.9) − y`, `Y = L[j] − 1.02(X−0.9) + v`. Keep Z fixed. This affine map reverses handedness, so reverse each face winding once. The result is a tapered set of tally blocks. For newly authored geometry build directly with the new X bounds and positive inboard offsets. The tangent in increasing X is (1, −1.02, 0) and the other axis is (0, 1, 0). Do not apply a second transform.

The builder owns only the water objects. [The runner](turn_run.py) aligns the parent's frozen fixtures in a private in-memory scene. All shared files stay unchanged.

## Can the camera see the returns?

The [geometry probe](visibility.py) assembled the day scene, evaluated bevels and traced 101 evenly spaced mid-height samples on each return. Rays from the frozen eye bend at Z = 0 with n = 1.333. The test checks the landing, dock boards, plugs, pole, tally and vegetation along both segments. A ray qualifies if the first underwater hit lies within 7 mm of the target on a nearly vertical limestone face. The table gives rays reaching the target and the mean projected height at those X positions. [All hits, exclusions, positions and clearances](assembly/aligned/sightlines.json) are recorded. The fixed camera and geometry support this calculation. Surface waves and reflected light enter in the image tests separately.

| Top depth | Inlet hits / 101 | Height at 1,024 px | Inlet slope, px down per px right | Shelf hits / 101 | Height at 576 px |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0.14 m | 76 | 4.16 px | 0.138 | 96 | 7.67 px |
| 0.35 m | 69 | 6.30 px | 0.159 | 95 | 11.67 px |
| 0.61 m | 73 | 9.63 px | 0.186 | 91 | 17.26 px |
| 0.93 m | 77 | 13.63 px | 0.225 | 98 | 23.00 px |

The old edges face away. At the near wall of the original flight the adjacent shallower step hides the return, and at its outer edge the exposed front points seaward. Reversing the sign of the depth run exposes real faces. Tapering keeps the corners within the landing footprint. The new layout occupies X = 0.96…5.00 and Y = 2.466…7.464 m. Its inlet projection gives descending diagonals like the [day painting](../art/day.png). The shelf camera looks almost parallel to the normal, making those lines nearly horizontal.

The 128 samples around the 170 mm staff footprint hit the second tread at Z = −0.35 m. The projected waterline is (990.24, 485.68) on the inlet frame and (395.74, 72.34) on the shelf. Seven vertices of the frozen garden weed lie above the conservative −56 mm trough bound. Their minimum measured clearance below the actual mesh in this phase is 18.38 mm. No guarantee is made for all phases. The turned scene contains 686,138 base faces, 1,368 more than hatch-3 (+0.20%).

## What survives real waves?

[Inlet, day](assembly/aligned/day-turned.webp) · [Inlet, 22.5° glint](assembly/aligned/dawn-turned.webp) · [Shelf](assembly/aligned/shelf-turned.webp) · [Meter](assembly/aligned/turned.json)

| Registered shoal | Turned landing |
| --- | --- |
| ![Shoal in daylight](assembly/aligned/day-both.webp) | ![Tilted, shaded faces pointing toward the dock](assembly/aligned/day-turned.webp) |
| ![Shoal in dawn reflection](assembly/aligned/dawn-both.webp) | ![Lower submerged returns behind the same dawn reflection](assembly/aligned/dawn-turned.webp) |

![Four actual front faces at shelf scale](assembly/aligned/shelf-turned.webp)

The [day painting](../art/day.png) carries a bright upper plane into a dark cobalt edge, a shaded return and long weeds. The turned geometry makes these separate surfaces visible. The same [finish](ASSEMBLY.md#interventions) is held across both layouts. The comparison also changes taper, bed relief, plant placement, backing and staff location, so it tests the whole placement choice. The shadowed returns use the existing shell sand material. No new lights, caustic estimate, global wave change or screen mask enter the comparison.

| Method | 0.14 m | 0.35 m | 0.61 m | 0.93 m |
| --- | ---: | ---: | ---: | ---: |
| Inlet, mosaic | .131 | .083 | .018 | .057 |
| Inlet, return | .152 | .159 | .128 | .314 |
| Shelf, mosaic | .067 | .151 | .138 | .136 |
| Shelf, return | .224 | .352 | .281 | .220 |
| Dawn, mosaic | .172 | .049 | .314 | .111 |
| Dawn, return | .162 | .083 | .166 | .431 |

These are signed display contrasts against the tread. [The measurement code](turn_meter.cjs) uses the [same flat optical prediction](ASSEMBLY.md#measurements-and-revision) with positive inboard offsets and a new probe at the centre height of the front face. Each reading averages 81 × 3 pixel samples. Close up I can count all four. In the inlet I can follow two long edges and fragments of a third. The fourth remains unreliable. Higher mean return contrast alone does not establish a count.

At dawn, a dark third edge cuts across the gold reflection. The second is much less distinct. The apparent .431 on the last return includes bright sky over the adjacent tread. It cannot certify visibility of the submerged face by itself.

[A second check](continuity.cjs) splits x = 808…933 into seven groups of 18 columns clear of both staffs. In day, counts of groups where the face is darker than its tread are **7, 7, 5, 7**. The corresponding blue strips score **7, 7, 3, 4**. At a more demanding .05 display contrast, the counts fall to **7, 7, 4, 7** for returns and **6, 5, 3, 2** for mosaics. The .05 cutoff tests sensitivity. It has no perceptual calibration. Reflection, occlusion and sampling other parts of a distorted image all enter the result. The strongly shaded fourth return can merge with the dark water beneath it.

**Recommendation.** Keep the turn and the new staff seat for the dock. Relative to the registered shoal the strongest gain is a reading of depth, with the pole moved clear of the main stair. The day mosaic itself loses contrast on level three, from .064 to .018. In the 22.5° reflection the last three mosaic contrasts change sign from negative to positive. [Strip data](assembly/aligned/continuity.json) show the disrupted second return at dawn. The original shoal is still useful for a close overhead inspection of the top decoration. The [registration audit](REGISTRATION.md) gives replay steps.
