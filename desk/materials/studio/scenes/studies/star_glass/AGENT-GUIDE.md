# A glass celestial instrument above a working press

> Keep the twin stars sharp inside a hollow, coated glass shell. If the sky looks flat, compare the window reflection before adding more geometry.

[Compare the actual renders](index.html#physical) · [Investigation and failed passes](INVESTIGATION.md) · [Build contract and tests](README.md) · [Sources](PHYSICS.md)

## Diagnostic order

1. **Register the view.** Fix the mount, two light centres, seating plane and working clearances. Use [the room](plates/room.webp) at first light and a [complete bench view](plates/transit.webp). Keep camera, energy, exposure, seed, samples and denoising fixed within a pair. This instrument uses seed 23, 32 samples for the bench and a 425 mm horizontal field there. Room illumination and bench illumination differ.
2. **Prove the fit.** Test the shell against the press and all hoops, especially apparent crossings. Trace contacts through socket, saddle and gasket. On rotating rails, bound the whole travel in axial height and cylindrical radius. Test both endpoints against stops separately. Preserve the 0.30 mm running space on this slide. At the [default 34.6° setting](plates/vernier.webp) the sixth short interval meets 40°. Check again at 0°, 50° and an arbitrary tenth.
3. **Isolate tessellation.** Double angular samples on curved work. Keep intentionally planar facets and the cross sections of turned metal. Measure error on the actual projected outline. If the peak is already below roughly 0.2 px at room scale, inspect the largest close view before spending the next pass on geometry. In this case the room outline improved by less than 0.15 px, while the bare glass reflected a distracting white rectangle.
4. **Separate glass, backing and illumination.** Check both boundary normals and the air cavity. Trace refraction and internal reflection through both surfaces. Calibrate the wall tint by distance. First render the bare wall with the original emitters. If a lamp or window sits over the target, test a coating restricted to the clear face. Then work on the light profile. Preserve a clear distinction between the near pair and the fainter, deeper chart. [Inspect the window](index.html#physical) and [the bead seat](plates/opal.webp).
5. **Machine the actual hardware.** Carry the spindle centre and axis with the part. Turn the tool direction from circumferential on the barrel to concentric on the end. Keep the two cheeks of each slotted screw on the same centre. Inspect crests for touch polish and protected grooves for an intact darker film. Measure mark spacing under the [7.8 mm camera](plates/knurl.webp).
6. **Check the reading under magnification.** Recess the marks and the pointer. Keep the zero stroke clear. Inspect the counters inside 0, 4 and 8, along with intersections in compound outlines. Check the [18× registered view](plates/register18.webp) for shadows crossing the reference, flat colour, broad mottling or clipped ends. Keep the surface differences small enough that the eye goes straight to the reading at [560, 360 and 240 px](index.html#sizes).

## When the dial reads as flat print

1. **Find the reflected surface.** Inspect the [sampling sweep](../../edition/qa/SAMPLING.md) and [ideal mirror rays](../../edition/qa/REFLECTIONS.md). A face that sees the floor has little bright structure to reflect. Keep the scene fixed. Add one temporary strip on the mirror path, trace it and remove it.
2. **Compare one roughness offset.** Try +0.08 to +0.15. The [0.125 trial](plates/finish-rough.webp) softened the brass but left less than one brightness level between the blue shoulder and centre. More roughness can erase an already weak cue.
3. **Turn the section under that light.** Choose the required slope from the existing window direction. For a face this size, test a 0.2–0.4 mm crest with a 10–16° return on a free edge. Keep control marks and running lands cylindrical. Match pocket floors and inlays to the rise. The 0.366 mm rise and 13.47° return yielded [a 21-level separation](plates/finish-rolled.webp) before any new shader.
4. **Separate metal and glaze normals.** Keep a broader ground lobe, a smoother coat and a common turn axis. Start near 0.12–0.18 mm pitch on the coloured ground, then judge the actual reflection. The independent 0.178 mm rise on the ivory insert ends below the red pointer. Match the size of the grain to the hardware. Enlarge [the original carriage](plates/glaze-register18.webp) to see why the screw lands need finer marks.
5. **Verify the phone preview.** At 390 px the [final image](plates/register18.webp) retains two broad reflections and a black zero line clear of the red point. The blue shoulder and centre differ by 26 luma levels. The lower glint adds about 11. Use these as local comparisons under this light. Recheck closed seams, seat contact and the full travel whenever the section changes.

## Starting points for a similar object

These are suggested trial ranges at the scale of this 214 mm glass. Only the exact values in the third column describe this build. The public controls stay limited to `readingDeg`, `scale` and `cut`.

| What to tune | Useful first bracket | Star glass |
| --- | --- | --- |
| Curve sampling | 2× to 4× current angular divisions | 64 → 256 around the smooth table-cut wall, 512 → 1,024 on the turned control dial |
| Clear glass | 1.49–1.53 IOR, 0.01–0.04 roughness | 1.51680 IOR, 0.014–0.030 clear roughness, 5 mm pole thickness |
| First coating trial | Bare, then quarter-wave at 520–570 nm | 111.8 nm film, index 1.23 at a 550 nm design wavelength |
| Fine lathe feed | 0.05–0.10 mm on a polished grip | 0.060 on end faces, 0.052 on barrels, relief scaled down with pitch |
| Subsurface fills | 0.02–0.05 mm below the face | 0.035 mm for graduations, 0.010 mm for the red pointer |
| Zero separation | 0.20–0.35 mm after bevels | 0.25 mm along the rule |
| Verification | 24–48 samples per pixel for the comparisons | 32 for the bench series and paired room trials, 12 for the supplied 18× inspection condition |

## Translucent enamel over metal

[See the new instrument](examples/vitreous/index.html) · [Reproduce the trials](examples/vitreous/README.md) · [Inspect the cut](examples/vitreous/plates/section.webp)

1. Hold the 18× camera and start with colourless glass. Put the tool cuts in the silver. Make the outside a separate dielectric. If the blank looks black, check the last interface encountered by the transmitted ray before increasing the light.
2. On this instrument the cobalt spans 0.43–0.69 mm. Use glass index 1.515 and RGB absorption (3.25, 2.035, 1.05) per mm. Test zero absorption on the same pair of surfaces. The active metal meets the glass 3 µm before the hidden closure. The overlap keeps air out of the optical path.
3. Compare 16.5–23.5 µm cuts at 0.59 mm row spacing. Hold the cut at 20 µm through the narrow tips if flashes vanish at 390 px. Leave the divisions on a quieter land. A 0.145 mm hollow behind them gives a broader light return.
4. Check the figure at 18×, the offset shadow in a [macro](examples/vitreous/plates/macro.webp), glare under the [strip reflection](examples/vitreous/plates/rake.webp), then the [whole instrument](examples/vitreous/plates/whole.webp). Recheck the 0.25 mm index gap and full 0–50° sweep. Use `examples.vitreous.study.build` to reproduce this variant.

## Inspection ladder

| Whole | Joint | Material | Stop and repair if… |
| --- | --- | --- | --- |
| [Instrument](plates/transit.webp) | [162 mm winding head](plates/crown.webp) | [54 mm collet](plates/collet.webp) · [7.8 mm grip](plates/knurl.webp) | The retaining arms float, a slot has no floor, or the turning runs across the groove. |
| [Room](plates/room.webp) | [5× room](plates/register5.webp) · [100 mm rule](plates/vernier.webp) | [25 mm reading](plates/dial.webp) · [18× registered room](plates/register18.webp) | The pointer obscures zero, a figure is filled in, or the division casts a false second line. |
| [Instrument](plates/transit.webp) | [330 mm crystal](plates/crystal.webp) | [54 mm opal](plates/opal.webp) | The chart and near stars merge, a window becomes a third light, or the cut rim looks like a painted outline. |

Run [the test sequence](README.md#reproduce-from-studio) before handing the study back. Verify the images at actual size. The stars should separate at 240 px. Use the reading camera or saved settings to resolve the last tenth.
