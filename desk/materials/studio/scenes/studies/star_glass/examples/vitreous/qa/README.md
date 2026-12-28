# The lip and the lettering

[Compare the pairs](index.html) · [Selected dial](../index.html) · [Assembly and light paths](../README.md) · [Plate record](evidence.json)

The study uses **flinque**. The trials on this page change a disposable copy of the same assembly. The curved lip, machined silver and numbered face in the original comparison and the editable Blender file have not changed. The purpose of the additional trials is to separate the effect of a small change of angle from the effect of a more detailed white fill.

## What moved the blue reflection

Look just below the brass and above the 4. Each comparison uses the [same rounded lip](../plates/flinque.webp) on the left. The polished lip starts at the same height, drops 0.321 mm and ends on the same seat. In the trial, the grinding pass has a constant middle slope and a raised cosine transition at each end. The [mesh and normals](shoulder.py) both follow this profile. The glass shader, silver, mark positions and light rig stay fixed.

| Trial | Width | Ease at each end | Peak angle | Peak median | Positions at 100 or above |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Study](../plates/flinque.webp) | 0.805 mm | Continuous cosine | 32.1° | 122.8 | 3 |
| [Steeper](plates/vault-patch.webp) | 0.687 mm | 27.7% | 32.9° | 136.8 | 9 |
| [Gentler](plates/desk-patch.webp) | 0.812 mm | 28.5% | 28.9° | 68.2 | 0 |
| [Widest](plates/linen-patch.webp) | 1.075 mm | 23.0% | 21.2° | 50.9 | 0 |

**Observation.** The steepest cut gives the bright line a broad, nearly constant core. The two shallower cuts lose it. The field behind 40 and the lozenge keep the same pattern. The original tapers toward the 4, with a bright tip near the lozenge.

**Interpretation.** The room contains a narrow range of useful reflection directions at this point on the glass. Holding the glass at one steep angle gives more of the lip a similar reflection. For this view I kept the continuous roll. It gives the eye a line of light to follow without competing with the two lines on the brass. The file names identify passes and do not establish which object each light ray visited.

**Measurement.** The peak angles come from the designed slopes. For the trial profile use `atan(0.321 / (width × (1 − ease)))`. For the continuous cosine use `atan(0.321 × π / (2 × width))`. The [measurement](measure.py) probes 21 positions across the lip around pixel (562, 152) on the 896 × 640 image. Each uses the median luma of 91 samples along the sloping edge. The threshold is 100 on a 0–255 display scale. The counts refer to the bright cores in this sample. The reflections vary around the ring.

## What the ivory fill adds

The study has an ivory inlay recessed in each mark. The upper edge is 0.035 mm below the opening. The base is 0.115 mm deep. A first pass [rounds the fill](fills.py) by 0.024 mm over the outer 0.083 mm of each stroke. The footprint and shader stay the same. A second pass uses the same raised surface and replaces the finish. Its opaque ivory body has a polished top, fine pores and slight variation in gloss. This is separate from the transparent blue glass.

| Treatment | View around 40 at 18× | 11.8 mm field | Triangles in all 36 numbers |
| --- | --- | --- | ---: |
| Study | [Patch](../plates/flinque.webp) | [Macro](../plates/macro.webp) | 71,824 |
| Rounded | [Patch](plates/meniscus-patch.webp) | [Macro](plates/meniscus-macro.webp) | 538,954 |
| Paler fill | [Patch](plates/opal-patch.webp) | [Macro](plates/opal-macro.webp) | 538,954 |
| Refitted and paler | [Patch](plates/curved-patch.webp) | [Macro](plates/curved-macro.webp) | 560,646 |

**Observation.** At 18×, rounding the fill alone changes 4.01% of the samples by more than ten display levels in the rectangle around 40. Switching to the paler finish lifts this to 4.94% relative to the original. The changes gather near the edges. At the closer camera the corresponding percentages are 3.94% and 4.96%. The light in the open part of the zero still comes from the silver.

**Interpretation.** Adding 467,130 triangles to the numerals accounts for very little of the perceived depth of the blue. The main effect of the paler finish is a cooler edge. These are differences on a rendered display. Physical colour and visual quality need separate judgments.

## Where the original recess departs from the crown

There is a more precise geometrical issue than the apparent flatness of the white. The original opening and white fill meet. Several strokes join two points on a curved face with a straight chord. The [seat check](seats.py) samples 33 points along every edge of each of the 36 numbers. At each point it compares the radial depth with the target 0.035 mm below the designed profile. For each number it records the worst residual.

* The median of those 36 maxima was 25.74 µm. The edge of 40 reached 62.75 µm. The upright of 10 reached 88.03 µm.
* A first rounded fill followed the same chord. The next attempt replaced both the blue opening and the ivory inlay. Sorting the old perimeter by rounded coordinates mismatched vertices at half steps. The mesh closure check caught the open edges. Sorting by the original integer stations retained the same 82 boundary vertices on each panel.
* The [refitted seats](panels.py) use intervals of at most 0.115 mm around the glyphs. The longitudinal and radial coordinates of the floor are shared by both solids. The full trial has 1,029,260 glass triangles and 65,592 matching inlay floor polygons, including the 360 short and long marks. Both refits reduced the median residual to 0.141 µm and the maximum to 0.152 µm. For 40 the new maximum was 0.143 µm. The 686,592 silver interface triangles and both perimeter seats remain in place.

This error measures the shape of the opening. It does not indicate a separation between the two solids. The small residuals describe the mesh at the sampled positions. Physical tolerances would require a separate study of fabrication.

The [oblique comparison](index.html#one) shows 10 across a 9.9 mm field. The [original](plates/control-one.webp) and [recut seat](plates/refit-one.webp) use the same material and the same nominal 0.035 mm recess. Only the supporting geometry changes. The [rounded version](plates/curved-one.webp) uses the recut seat plus the 0.024 mm rise and the paler fill.

The clearest displacement is in the middle of the upright. In a 40-row band the centre moved six pixels left under the oblique camera. The median apparent width changes from 36 to 32 pixels across the sampled rows. Both still fit their respective openings. The test uses luma above 106 on rows 172–545 in columns 382–537, between the serifs of the 1 and clear of the 0. The centre is the midpoint between the first and last qualifying pixel on each row. The [calculation](measure.py) compares the median displacement across rows 330–369.

The recut alone brings the fixed equator to 2,301,640 triangles, including 200,980 in the white numbers. The recut with rounded fill reaches 2,661,306. I would use the recut on a close study of how a figure follows the surface. The reference uses 2,000,006 triangles in the fixed equator. The small change around 40 at 18× does not justify replacing the room assembly on its own.

## Looking along the cut

The [25 mm view](../plates/section.webp) shows a full 40 and the machined rows continuing beneath the blue. A [steeper view through 11.2 mm](plates/blade-blade.webp) catches a warm reflection along the section. The edge disappears into the reflection and the top of the 4 leaves the frame. The first shot provides the clearer explanation.

For the thickness, use the [measured section](../index.html#trace) at the same 42.55° station. It follows 783 radial stations sampled from the two sides of the actual, uncut meshes. The bevels taper from about 0.43 mm to about 0.25 mm. On the face, colour depth ranges from 0.43 mm to 0.69 mm. The turned hollow adds depth under the short marks while the buried tool cuts change the angle of the reflection.

## What tore the reflection into bright fragments

The [stress angle](../plates/rake.webp) obscures the middle of the zero. To separate the glare from the underlying grain, I moved the eye to a [second 21 mm view](plates/strip-glance.webp) where the same warm strip falls across both the cuts and the plain land. That view revealed a ragged reflection below 40 and scattered bright flecks above it.

I made a local copy of the glass material. Only the Bump node’s Distance changed, from 0.029 to 0.0075 mm. Strength stays at 0.79. The same noise drives the height and roughness inputs. Index, absorption, silver, geometry and lighting stay fixed. These distance settings scale the change in shading normals. The physical surface roughness is unknown.

| Image | Warm reflection | Neighbouring blue |
| --- | ---: | ---: |
| [Study glass](plates/strip-glance.webp) | 46.92 | 6.35 |
| [Finer polish](plates/polish-glance.webp) | 13.67 | 6.14 |

Each value is the 95th percentile of the absolute change in display brightness over four horizontal pixels. The two samples start at (360, 537) and (60, 537) in the 1,188 × 792 image. Both span 125 × 103 pixels between the white marks.

**Observation.** The broken patches inside the warm reflection largely disappear. Thin lines on the blue land are still visible inside the light. The [frontal test](plates/polish-patch.webp) gives a much smaller difference against the [reference](../plates/flinque.webp).

**Interpretation.** The angular variation of the outer surface was excessive in this reflection. I prefer the shallower ripple for oblique close-ups. The silver itself can carry the more pronounced tool marks. The large bright area is still present where the angle catches the room light.

## Combining the two useful changes

[View the complete comparison](index.html#together) · [Dial](plates/precision-dial.webp) · [Phone](plates/precision-phone.webp) · [Oblique](plates/precision-glance.webp) · [Globe](plates/precision-whole.webp) · [Room](plates/precision-room.webp)

The **precision** example combines the recut opening with the shallower surface ripple. It retains the full rounded lip, the original opaque ivory inlay and the silver cuts at 20 µm. The earlier **flinque** assembly remains the study default. The alternative is a separate, optional [builder](precision.py) with the same three controls.

```python
from scenes.studies.star_glass.examples.vitreous.qa import precision
instrument = precision.build(m)
```

| Assembly | 18× gap | Phone gap | Phone field SD | Phone lower return |
| --- | ---: | ---: | ---: | ---: |
| Study | 122.1 | 108.1 | 10.3 | +25.7 |
| Recut and polished | 120.9 | 106.8 | 10.1 | +25.6 |

These use the [same foreground mask and field](../README.md#at-reading-distance) in display levels. The recut and polish together change 0.081% of the 18× pixels by more than ten levels. At phone size the value falls to 0.033%. The close angular difference is much easier to see than the difference between the two finishes in a frontal room crop. The conspicuous change from the first dark dial comes mainly from putting real glass over the engraved metal.

I prefer the combined version where the room light travels across the dial. The study version remains useful when the goal is to preserve the room image exactly and reduce geometry. The strongest comparison of the glass itself is [the same ground beneath two polishes](index.html#reflection). The inventory image in the combined comparison is historical. Use the paired glass views for a controlled test.

The [independent build check](verify.py) reconstructs the assembly with no packed input. At the 34.6° setting it found 574 pieces, 65,592 corresponding inlay floor polygons, a 0.29861 mm lower clearance bound across the entire 0–50° sweep and 1.81076 mm at the nearer stop. The sixth vernier stroke coincides with 40° within 0.000007°. The fit of the gasket, press and spindle is unchanged. The two limit tests also passed. At 0° with the prism, the lower bound was 0.29864 mm. At 50° with the brass alternative it was 0.29862 mm.

## First light and midnight

[First light at 18×](index.html#dawn) · [Midnight at 18×](index.html#midnight) · [Day and night at 390 px](index.html#hours)

The [midnight test](night.py) builds one 00:00 observatory with its original reading lamp on. It renders the study glass, applies the polish and the recut on the same assembly and renders again. Camera matrix, lens, shift, margin and exposure agree with the first-light pair. Each pair uses Blender 5.2.6 LTS, the same CUDA device, 64 samples, seed 23, AgX Medium High Contrast at +1 EV and the same denoiser and bounce limits. Between the two hours both sky and lamp change. These images keep the stock lamp, press and book.

| Light and size | Study | Recut and polished | Mean absolute change | Pixels changing by over 10 | Reading gap, study → recut |
| --- | --- | --- | ---: | ---: | ---: |
| 06:15 · 18× | [Dial](../plates/enamel-dial.webp) | [Dial](plates/precision-dial.webp) | 0.242 | 0.0811% | 122.1 → 120.9 |
| 06:15 · 390 px | [Phone](../plates/enamel-phone.webp) | [Phone](plates/precision-phone.webp) | 0.197 | 0.0334% | 108.1 → 106.8 |
| 00:00 · 18× | [Dial](midnight/flinque-dial.webp) | [Dial](midnight/precision-dial.webp) | 0.087 | 0.0222% | 72.9 → 71.4 |
| 00:00 · 390 px | [Phone](midnight/flinque-phone.webp) | [Phone](midnight/precision-phone.webp) | 0.077 | 0.0090% | 68.8 → 68.3 |

**Observation.** Both versions keep the top brass line, the fine light along the lower edge and the 40 visible at midnight. The dark blue courses are much harder to distinguish. The paired differences above are in 8-bit display luma, measured across the full crop except for the reading gap, which uses the same fixed mask as the first-light test.

**Decision.** I would keep the selected glass for the room. The extra geometry and polish do little in these two frontal views. Use the recut geometry when the height of the inlay is being inspected, or the finer polish for the [raking reflection](index.html#angle). The first dial versus the new glass is a much larger visual change than the difference between the two new assemblies.

## Contact between the ivory and the glass

[Inspect the joint](joint/index.html) · [Trace the reflection](joint/index.html#paths) · [Measurements and limitations](joint/README.md)

The 40 has an 80 µm opaque fill in a 115 µm pocket. An offset band remains even when the sides meet, because light can reach the underside of the figure by reflection from the silver. The separate joint test keeps the 13-scene file and both builders unchanged.

## Examine the same comparisons in Blender

The optional [inspection export](inspection.py) creates a separate local `Star-glass-workbench.blend`. The first four scenes remain the reference instrument. The next five isolate the changes. The final four show the complete optional assembly. Select a scene from the top bar and press F12.

| Studio file scenes | Comparison |
| --- | --- |
| 05 and 06 | Fixed material, original and recut opening at 10 |
| 03 and 07 | Original and recut 40 with the rounded, paler inlay |
| 08 and 09 | Original and reduced surface ripple from below the hoop |
| 10 to 13 | Combined result in the room, at 18×, at 2× and looking up at the 40 |

The actual glass and silver are two objects in every scene. The hidden return at the bond, tool cuts and visible bevels remain in place. The file links the unchanged parts, the metal substrate, the sky and the lights. Each experimental opening has its own mesh. Scene 09 and the four combined views use the polished version of the glass. A material edit affects all linked instances unless you duplicate it first.

The export checks the 13 cameras, 574 stable part identities per scene, the physical glass and absorption connections, the five packed images and the scene transforms after reopening. The original four-view file and the scene builder stay unchanged.

## Reproduce the comparisons

Use the [prepared Studio interpreter](../README.md#reproduce-the-study) and run these commands from Studio. The commands for the measured pairs used the same queued CUDA backend and device as the parent study. Leave automatic selection enabled on a different workstation. Keep one device throughout a series.

```powershell
$study = 'scenes.studies.star_glass.examples.vitreous'
$lab = "$study.qa"
python -B -m "$lab.measure"
python -B -m "$lab.night"
node scenes/studies/star_glass/examples/vitreous/qa/check-page.cjs

# Build the isolated file once if it does not exist.
python -B -u -m cycles_device -m "$study.model"
python -B -m "$lab.profile"
python -B -m "$lab.seats" --case refit
python -B -m "$lab.seats" --case curved

# Reproduce the unchanged controls in fresh workers.
python -B -u -m cycles_device -m "$study.render" selected patch macro dial whole room
python -B -u -m cycles_device -m "$lab.compare" reopen patch

# Reopen the packed control for each temporary treatment.
foreach ($shape in 'vault','desk','linen') {
    python -B -u -m cycles_device -m "$lab.compare" $shape patch
}
foreach ($finish in 'meniscus','opal') {
    python -B -u -m cycles_device -m "$lab.compare" $finish macro patch
}
python -B -u -m cycles_device -m "$lab.compare" control one
python -B -u -m cycles_device -m "$lab.compare" refit one
python -B -u -m cycles_device -m "$lab.compare" curved macro patch one
python -B -u -m cycles_device -m "$lab.compare" blade blade
python -B -u -m cycles_device -m "$lab.compare" strip glance
python -B -u -m cycles_device -m "$lab.compare" polish glance patch
python -B -u -m cycles_device -m "$lab.compare" precision dial glance whole room
python -B -u -m cycles_device -m "$lab.night" --render
python -B -m "$lab.verify"
python -B -m "$lab.verify" --prism
python -B -m "$lab.verify" --brass
python -B -u -m cycles_device -m "$lab.inspection"
python -B -m "$lab.inspection" --verify
```

[Compare](compare.py) loads the packed study, works on its in-memory copy and never saves the altered assembly. The outputs and their JSON camera records go beside the model in `.work/study-star_glass/vitreous/live/`. The `one` view looks across 10. Only the `blade` shot cuts the model. All trial changes are relative to the saved dial.

The first-light pairs use Blender 5.2.6 LTS, the 06:15 room with the lamp off, seed 23, six bounces, three glossy and five transmission bounces, AgX Medium High Contrast at +1 EV and denoising. The patch is a registered 18× view at 32 samples, with 32 pixels of margin removed on each side after rendering. The close cameras use 64 samples and a full gate of 1,188 × 792. The dial has 64 samples. The whole instrument has 40 and the room has 28. The measured phone files use the same Lanczos reduction as the study. For the historical comparison the [phone viewer](index.html#phone) gives both full images the same browser scaling. Camera position, focal length, shift, rig digest, display settings and backend are compared within each view.

The [first-light record](evidence.json) and the [midnight record](midnight/evidence.json) identify the plates and controls by SHA-256. The new WebPs encode the RGB values losslessly. `qa.measure` and `qa.night` verify the supplied plates without Blender or scratch data. Each has an optional `--record` switch that rewrites the respective plate set in a working copy after a complete rerender. Use it only to author a replacement series. Run `python -B -m "$lab.measure" --record` first, then `python -B -m "$lab.night" --record`. The checks include raw frame hashes, camera settings and stored primary controls.
