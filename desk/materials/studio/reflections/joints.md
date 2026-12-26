# Where the handle meets the drawer

Design study for the [reflection tests](index.html). The measurements describe the original alcove setup. The [interactive follow-up](contact.html) tests a set of fitted seats, two light directions and both handle positions. See the [measured results](contact.md).

## Why the grip looks weightless

Compare the [resting grip](views/alcove-handle.webp) with the [52° lift](views/alcove-lift.webp). A dark patch emerges on the walnut when the grip rises. At rest the grip conceals much of its own shadow. The remainder competes with the dark horizontal trim.

Trace a line through the centre of the ribbed barrel to the wood plane at `z = 0`. These are predicted intersections in drawer coordinates, rounded to the nearest scene unit. The camera column shows where the barrel hides the wood. Each light column gives the centre ray of one rectangular emitter.

| Pose | Barrel centre (x, y, z) | Camera | Book light | Page return |
|---|---|---|---|---|
| Hanging | 234, 56, 35 | 250, 48 | 214, 49 | 194, 53 |
| Raised | 234, 92, 90 | 277, 70 | 179, 79 | 118, 91 |

At rest, both rays hit within six vertical units of the apparent barrel centre. The barrel spans 92 units horizontally, with substantial collars and arms beyond. The clear wood ends at about y = 37. A steeper overhead lamp risks sending the shadow onto the moulding.

To try another lamp centre `L` and barrel point `P`, the ray hits the drawer at `P + (P − L) × P.z / (L.z − P.z)`. The estimates use the [hinge](../hardware.py), [front](../cabinet.py), [camera](render.py) and [lights](rooms.json). Actual brightness depends on how much of each source the wood can see.

**First test.** Keep the camera and exposure fixed. Temporarily isolate one side light and move it until a curved arm throws a readable shadow across open grain. Try a light to the right, low enough to keep the shadow above the trim. Check both handles. Reduce the source’s angular size if its shadow dissolves, then restore fill gradually. [PBRT, figure 12.15](https://pbr-book.org/4ed/Light_Sources/Area_Lights) shows the tradeoff with highlight width.

## Decide how the parts fit

In the [Cleveland highboy photograph](../catalog/library/highboy.png), follow the upper left pull. A narrow dark edge hugs the round mounting plate. A broader shadow sits to the right of the hanging drop, even on strongly figured maple. [Cleveland Museum of Art, 1700–1720](https://www.clevelandart.org/art/1986.207). [Soane’s desk XF187](https://collections.soane.org/object-xf187) combines inset side pulls, surface-mounted keyhole plates and central swinging handles. Even the same pair of materials needs several different joints.

For each fitting, record the supporting surface, actual contact footprint, fastening method, clearance through motion and places subject to rubbing. Keep these with the assembly so a different finish or light can reuse them.

| Joint | Geometry and contact | What changes with use |
|---|---|---|
| Brass rosette on wood | Seat a flat underside at each post. Turn a small bevel into the rim. Allow slight compression under load only where the foot bears. Leave daylight under raised leaves. | A faint impression can remain at the foot. Preserve grain through the openings. |
| Swinging grip in brass eyes | Fit pins through the two eyes with running clearance. Keep the supports fixed as the grip rotates. | Brighten the bearing track and handhold. Add a strike mark only if the moving part reaches the wood. |
| Bezel on padded leather | Compress the leather under the lip and let its surface recover just outside it. | Flatten the grain under pressure. Keep raised creases elsewhere. |
| Flush inlay in wood | Cut a matching recess. Bring the two faces level. | A fine seam may remain. A proud edge casting a continuous shadow suggests a loose strip. |

[Horton Brasses’ fitting diagrams](https://horton-brasses.com/pages/screw-fittings) show how a post can clamp from behind. A visible pivot cap can serve a different role. Keep wear optional. The [Gillet brass detail](../catalog/library/knocker.png) shows local directional strokes on a [c. 1840 fitting](https://www.clevelandart.org/art/1964.33). The [Canadian Conservation Institute](https://www.canada.ca/en/conservation-institute/services/care-objects/furniture-wooden-objects-basketry/basic-care-furniture-objects-wood.html) notes that polishing can also damage adjacent finish. Neither calls for a uniform dirty outline.

## Verify the joint

Render the fixed assembly alone, then with the grip hanging and raised. Compare the same visible wood pixels in linear light, excluding pixels covered by metal in either view. Check at 300 and 150 pixels per pull. The moving shadow should cross identifiable grain while the mounting feet stay seated. Reverse the light. Shadow direction should reverse and wear should stay put.

Use [short-range ambient occlusion](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/ao.html) to inspect gaps. Cycles already traces blocked light. Multiplying another dark pass over the finished image can blacken the recesses while leaving the missing directional cue unresolved.
