# Three channel lanterns

**Quick check** — Follow a near stay from its slotted foot into the collar. Look through the unlit chimney, then check that all three amber cores separate from their reflections at night.

## What changed

The [original](../../port.py) put the centre hoop at radius 212 mm with 9 mm stock. Its inner edge reached 203 mm, the inside of the 210 mm glass. The upper ends of the six stays also stopped about 7 mm short of their support.

[The fitting](fitting.py) bends six stays around a fuller cobalt shoulder. Their centre lines clear the painted profile by at least 23.09 mm, leaving over 9 mm after allowing for the thickest stock. A first 261 mm collar left 4 mm of the upper socket hanging over its edge. The 267 mm landing leaves at least 1.87 mm of support beyond it, even on the coarsest float. The burnished deck lip, sheltered brass canopy and open lifting eye carry the silhouette. The cut screw slots appear only at the nearest station.

| From the inlet | Float / hood sides | Faces | Minimum hoop clearance |
| --- | --- | --- | --- |
| Near | 72 / 54 | 9,796 | 33.59 mm |
| Middle | 42 / 36 | 6,436 | 33.07 mm |
| Far | 30 / 24 | 4,832 | 31.91 mm |

The hoop now bears on the rods. Its inner polygon clears the glass by at least `244 cos(π / hood sides) − 210` mm. The three 32-sided chimneys retain their original bevels and seat on matching graphite rings. The mantle rests in a flared cup. Its centre stays at 1.177 m. The existing Buoys circuit controls its material.

## Recipe and checks

1. Pass a fresh [Casting](../metal.py) with the scene stock to `draw(h)` for `T0 · Mooring lights`. Keep the carrier, circuit and [three positions](../../port.py) fixed. The buoy and lantern face ranges begin at 0 and 10,806. A lightweight geometry check found 21,064 faces, 22,366 vertices, paired directed edges and positive signed volumes for all 153 closed pieces. Glass and mantle face coordinates matched the original at all three stations.
2. Compare the lower shoe, return under the collar and glass seats from a second angle. Reject a floating screw, a stay cutting through enamel, metal in the glass or a break in the bail highlight. The sockets and pins overlap intentionally. This is a fitted visual assembly, with no simulation of loading or buoyancy.
3. Keep the inlet view and exposure fixed within each control and fitted pair. Check the two ivory bands at 368–483 and 706–761 mm. Confirm zero emission in daylight. At night, the narrow transverse hoop alone should cross the middle of each light.

**Existing evidence** — [Painted direction](../../art/day.png). The original whole views are `D:/Constellate-render-cache/TideGate/joint/model-1/day.png` and `model-2/night.png` under the same cache. They show the baseline at different hours and widths. The [dawn air strip](../../air/plates/field.webp) uses [proxy landmarks](../../air/README.md). Register the [sampling windows](../../air/meter.cjs) again before testing the fitted buoys. The measurements above are geometric. Reflection, glare and contrast require the fitted views.
