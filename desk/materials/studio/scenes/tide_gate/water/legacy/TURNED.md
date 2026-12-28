# A flight facing the water

> **Superseded instructions.** The original worker stopped before rendering this version. Use the [corrected study](../TURNED.md) for decisions and the [registration guide](../REGISTRATION.md#replay) for replay. The code here is preserved for diagnosis.

[Geometry](../turned.py) · [Frozen fixture and staff placement](turn_run.py) · [Previous layout](ASSEMBLY.md) · [Reference painting](../../art/day.png)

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

**Tally and eelgrass.** The private test uses the original garden mesh, grouped in equal quarters per level. Apply `turned.remap(j,(x,y,z))` to points in the *original* 0.34 skew layout. In full, with original q values (3.23, 4.27, 5.25, 6.10), set `X = xmin[j] + (x−0.9)(xmax[j]−xmin[j])/4.1`, `v = old_q[j] + 0.34(x−0.9) − y`, `Y = L[j] − 1.02(X−0.9) + v`. Keep Z fixed. This affine map reverses handedness, so reverse each face winding once. The result is a tapered set of tally blocks. For newly authored geometry build directly with the new X bounds and positive inboard offsets. The tangent in increasing X is (1, −1.02, 0) and the other axis is (0, 1, 0). Do not apply a second transform.

The builder owns only the water objects. [The runner](turn_run.py) aligns the parent's frozen fixtures in a private in-memory scene. All shared files stay unchanged.
