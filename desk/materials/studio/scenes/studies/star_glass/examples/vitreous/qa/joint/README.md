# What holds the 40?

[Open the joint inspection](index.html) · [Empty recess](plates/reading-empty.webp) · [Seated](plates/reading-seated.webp) · [Deliberately lifted](plates/reading-lifted.webp) · [Cross-section](plates/cut-fired.webp)

**The pocket locates the number. The intended bond comes from a second firing.** The warm white is an opaque enamel fill, shaped to meet the blue glass along its floor and sides. The walls have no undercut. Without adhesion the shape would let an insert lift straight out. The model describes a fused joint. It has no mechanical fastener or glue layer and gives no prediction of bond strength.

The [Fondation Haute Horlogerie](https://www.hautehorlogerie.org/en/watches-and-culture/watchmaking-professions/enameller) describes applying white enamel over a dark enamel ground. In a [visit to Donzé Cadrans](https://quillandpad.com/2014/12/24/why-do-ulysse-nardins-dials-look-so-good-because-donze-cadrans-authentically-fires-enamel/), the numerals are transferred in enamel and fired again. These examples inform the material and firing concept. This dial's recessed lettering, curved 0.115 mm pockets and silver tool paths are original design choices. Compatibility of the two enamels, flow during firing, contraction and adhesion would need physical trials.

## What reveals a gap?

The Studio Concepts lookup returned `contact`, `shadows`, `occlusion` and `specular`. A follow-up added `camera`. I tested the fit directly, with no added outline, shadow or ambient occlusion layer. A 9.30 mm field looks across the 40 from the right. All three views use the same intact recut instrument, room, lighting, framing, exposure, seed and samples. Only the white copy of 40 changes.

| Plate | One change | Look at the left of the zero |
| --- | --- | --- |
| [Empty](plates/reading-empty.webp) | Hide the white solid | Both walls and the blue island remain. The machined pattern continues below the opening. |
| [Seated](plates/reading-seated.webp) | Restore it at its designed position | A thin blue line runs just outside the white. The lighter stroke has a median width of 43 pixels. |
| [Lifted](plates/reading-lifted.webp) | Move the entire white solid 0.180 mm outward | A second rim appears. The side starts to show. The stroke is now 54 pixels wide and its centre moves 11.5 pixels left. |

The lifted position is a deliberate fault, independent of the instrument's working adjustment. The offset is measured along the radial direction at 40. The underside is then about 65 µm clear of the outer glass at the centre. The image measurement uses the first and last samples above 105 in display luma, across columns 560–770 on each of rows 358–420. It includes the newly exposed side of the raised number.

## Where the solids meet

The [geometry check](geometry.py) reads the two instrument collections from the reopened 13-scene inspection file. It compares XYZ coordinates and winding across every contact. Its transverse section passes through the sloping and vertical strokes of the 4 and through the two sides of the 0 at axial station 2.683 mm. All four cuts preserve the central opening. The [measured contours](joint-data.js) use micrometres in the tangent plane. The drawing keeps equal scales in both directions.

| Stroke | Projected width | White thickness | From mouth to bed | Blue left under the centre |
| --- | ---: | ---: | ---: | ---: |
| 4 slope | 0.376 mm | 0.080 mm | 0.115 mm | 0.472 mm |
| 4 stem | 0.307 mm | 0.080 mm | 0.115 mm | 0.471 mm |
| 0 left | 0.541 mm | 0.080 mm | 0.115 mm | 0.472 mm |
| 0 right | 0.542 mm | 0.080 mm | 0.115 mm | 0.466 mm |

The 40 has 8.690 mm² beneath its strokes and about 3.514 mm² of sidewall. In the recut assembly all 65,232 numeral floor triangles have a matching opposite on the blue. Including 360 graduation floors gives the 65,592 count in the earlier tests. The sampled sections agree at 1,721 floor positions, spaced at 1 µm and at least 6 µm inside each lateral edge. The checks use the actual triangular faces. The silver contact is measured at the visible silver, 3 µm ahead of the hidden closure of the glass.

## Why a shared outline can still differ inside

The recut has 24,284 four-sided contacts along the numbered walls. Both solids shared the same corner coordinates and opposite winding. On reducing those quads to triangles, Blender used opposite diagonals. On a curved surface a pair of diagonals can differ slightly in height.

To measure each discrepancy, the check projects the four corners onto a least-squares plane, finds the crossing of the diagonals and compares their heights along the normal. The median difference was 0.0051 µm and the maximum was 0.03094 µm. That is less than one hundredth of a pixel here. It describes the digital mesh and has no implication for a manufacturing tolerance.

The [inspection copy](fired.py) starts each white wall loop at the same vertex as the corresponding blue wall. It keeps opposite winding. The same 24,284 wall polygons now produce 48,568 exactly matched triangular faces. Together with the floors that gives 113,800 pairs. All measured coordinates, the visible contour and the assembly's triangle count are unchanged. The check compares the actual triangles after the operation.

## Reading the reflected figure

[Show the predicted paths](index.html#paths) · [Ray calculation](trace.py) · [Recorded samples](joint-rays.js)

The scene contains two optical surfaces and an opaque number. A ray can enter the blue clear of the numeral, reach the turned silver and reflect back to the back of the ivory. This makes a second, dim edge possible even where the joint is closed.

I traced 28,812 camera directions through the uncut three meshes on a four-pixel grid. The trace uses interpolated normals, air to glass at index 1.515, a perfect reflection from the silver and the first intersection on the return. The offset and distance tolerance are 0.35 µm. It stops at the next surface. It predicts directions and contacts. It excludes the surface ripple, finite roughness, absorption, lighting, multiple reflections and denoising in the actual Cycles image.

| Predicted path in the seated assembly | Samples | Mean loss from adding ivory | Positions darkened by over 5 levels |
| --- | ---: | ---: | ---: |
| Silver to underside of 40 | 4,961 | 9.00 | 82.75% |
| Silver to open glass | 17,979 | 0.13 | 3.87% |

The remaining rays reached the ivory directly, reached a side or encountered an edge. At pixel (703, 395) the empty and seated images read 21.69 and 10.72 on a 0–255 display scale. At (751, 395) the values are 23.13 and 22.99. This association supports a reflection of the underside. It does not assign individual path-traced samples to a particular cause. An offset band by itself cannot diagnose a floating numeral.

## Looking through the glass at the joint

The ordinary recut assembly models the pocket and fill as two individually closed solids. Right at the coincident faces a ray reaching them from the blue can see either the clear boundary or the opaque return. I tested the measured fit and the optical treatment separately.

| Pair | What changed | Mean absolute change | Pixels changing by over 10 |
| --- | --- | ---: | ---: |
| [Seated](plates/reading-seated.webp) to [aligned](plates/reading-aligned.webp) | Start each white wall loop on the same vertex as the reverse face in the glass. Keep all coordinates. | 0.231 | 0.372% |
| [Aligned](plates/reading-aligned.webp) to [bonded](plates/reading-fired.webp) | Give both buried faces the same opaque diffuse return. Keep both outer finishes. | 0.429 | 0.734% |

**Observation.** All three have the same measured stroke centre and apparent width. With the diagonals aligned, the small bright flecks beside the upright remain. Treating the buried contact as a single opaque return reduces these flecks. It also makes the displaced dark reflection a little stronger. The second change averages 3.27 display levels around the outside right edge of the zero and 0.037 in the ivory centre of the left stroke. These are small, local effects.

**Interpretation.** Which face a ray encounters at a coincident boundary matters here. Matching the two sides avoids an unintended shiny glass-to-air return in the bond. The local diffuse closure is an approximation to scattering by opaque enamel. The displaced reflection survives that change. I would use the bonded treatment to explain the joint at this distance. Its difference in the registered room has not been measured. The room input and both builders stay as they were.

Reproduce the two means with the absolute luma difference in the half-open rectangles x 884–911, y 332–481 and x 635–652, y 334–470. The full-frame values use all pixels. All measurements are in 8-bit display luma, after denoising and display conversion.

## The section in the renderer

[Left side of zero](plates/cut-fired.webp) · [Wider section](plates/arch-fired.webp) · [Section procedure](section.py)

The [capture](capture.py) uses a disposable copy. It isolates the area within 4.45° of the 40, removes the foreground portion at the measured station and caps the glass, ivory and silver with their respective materials. The freshly exposed silver uses its interface with air. A 1 µm offset on its cut face prevents two cut planes from fighting within the 3 µm safety overlap at the buried back of the glass. The visible glass-to-ivory contact has no such overlap. Both views keep the room and lights.

The 2.16 mm view resolves the small step into the white enamel. Both the newly exposed silver and the cut ends of the white enamel look warm in this light. This is most obvious in the 4.75 mm view which shows the entire upper arch of the zero. The thin warm ends belong to the white strokes. The broad warm band below the transparent cobalt is exposed silver. Both are illustrations of the machined section. Use the mathematical slice of the intact mesh for dimensions.

## How much of the lip can the camera show?

The [projection check](evidence.py) takes the edge and mouth of the right wall of the left stroke of the zero at the same section. It projects those two points using the stored sensor width, lens, image width and camera transform. The distance between their image positions is an estimate of the largest direct signal from the height of that wall. Refraction, local occlusion and filtering can change the visible signal further.

| Camera | Separation between the endpoints |
| --- | ---: |
| 18× registered room | 0.318 px |
| Same gate at 390 px | 0.078 px |
| 9.30 mm field across 40 | 3.365 px |
| 2.16 mm section | 16.035 px |

**Practical consequence.** At phone size the edge itself falls well inside one pixel. Use a closer or more oblique camera to resolve the joint. Drawing a thick line around each stroke would change the angular measurement and could suggest an air gap.

## How to verify and reproduce it

Run from Studio, using the interpreter and module path prepared for the [glass study](../../README.md#reproduce-the-study). The first two commands only check the supplied evidence or write browser screenshots in scratch. Neither changes study plates.

```powershell
$joint = 'scenes.studies.star_glass.examples.vitreous.qa.joint'
python -X utf8 -B -m "$joint.evidence"
node scenes/studies/star_glass/examples/vitreous/qa/joint/check-page.cjs
```

For new renders, first create the [four-scene file](../../README.md#open-the-actual-materials-in-blender) and the [inspection file](../README.md#examine-the-same-comparisons-in-blender) if absent. The following commands write into `.work/study-star_glass/vitreous/live/`. Use one device throughout a series. The supplied trials ran through the queued CUDA launcher on the same GPU. Each exposure uses the 06:15 lamp-off room, its original props, Blender 5.2.6 LTS, AgX Medium High Contrast at +1 EV, seed 23, 64 samples, six bounces, three glossy and five transmission bounces and denoising. The image size is 1,188 × 792.

```powershell
python -X utf8 -B -u -m cycles_device -m "$joint.capture" reading seated empty lifted
python -X utf8 -B -u -m cycles_device -m "$joint.capture" reading aligned
python -X utf8 -B -u -m cycles_device -m "$joint.capture" reading fired
python -X utf8 -B -u -m cycles_device -m "$joint.capture" cut fired
python -X utf8 -B -u -m cycles_device -m "$joint.capture" arch fired
python -X utf8 -B -m "$joint.geometry"
python -X utf8 -B -m "$joint.trace"
```

**Writing evidence changes files.** Only for an intentional replacement, run `python -X utf8 -B -m "$joint.evidence" --record` in a working copy after the complete series. It replaces this directory's compact lossless WebPs, the two datasets and [the frame record](evidence.json). Running without the switch is the read-only check. The comparison scripts do not save changes to either Blender file.
