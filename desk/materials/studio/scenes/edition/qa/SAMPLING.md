# Why do these blue surfaces look flat?

[Wider comparison](../REALISM.md) · [Matched 18× renders](MATCHED.md) · [Globe investigation](../../studies/star_glass/INVESTIGATION.md) · [Lamp investigation](../../studies/reading_lamp/INVESTIGATION.md)

The [numbered dial](../../inventory/proofs/glass-scale-early.webp) and [star band](../../inventory/proofs/lamp-hem-early.webp) came from the same 18× inspection at first light. The question was whether tracing more rays, changing the roughness or changing what the eye sees in the reflection would help.

**Start with the reflection.** At first light the earlier dial looked almost uniformly dark even when rendered with more samples. The lamp had a broad patch of reflected light, but little variation inside it. The experiments below isolate each cause. The [matched replay](MATCHED.md) holds the camera, lighting and sample count fixed while the design changes.

## What was already in the image?

The [render settings](../../inventory/proofs/early.json) record Cycles, a fixed seed of 23, six total bounces, three glossy bounces, denoising and AgX. Each ray samples a small set of possible [light paths](https://docs.blender.org/manual/en/4.5/render/cycles/render_settings/light_paths.html). More samples can reduce uncertainty in that estimate. The light, geometry and material determine what is available to reflect.

At the scale, the 1,584-pixel image covers approximately 53.7 mm across. A 0.1 mm mark parallel to the camera spans 2.95 native pixels. In a 390-pixel preview of the same view that mark spans 0.73 pixel. On the shade those figures are 2.56 and 0.63 pixels. Fine surface texture can help the full-size view while disappearing in the fitted one. Judge the broad pattern of reflected light at both sizes.

## Does tracing more rays recover the missing depth?

The two rows follow the numbered dial and the lamp respectively. Left to right, the same material receives 12, 28 and 112 samples per pixel. The patches preserve each rendered pixel at 18×.

![Two controlled sample sweeps across the number 40, the blue star band and the metals above them](../../inventory/proofs/ray-samples.webp)

On the dial the blue remains almost featureless at all three sample counts. The gold trim becomes cleaner. On the shade, additional rays reveal more fine turning and a shallow ripple at the left of the large star. The broad highlight and uninterrupted blue field persist.

| Unmarked patch | 12 vs 112 | 28 vs 112 |
| --- | ---: | ---: |
| Blue beside 40 | 0.18 | 0.18 |
| Bronze channel above the dial | 0.87 | 0.74 |
| Blue above the lamp ornament | 1.29 | 0.83 |
| Spun shade above the band | 2.45 | 1.80 |

Numbers are mean absolute differences in the three displayed RGB channels, on a 0–255 scale. The 112-sample run is a comparison point, with its own sampling and filtering errors. These measurements describe stability. A blank patch can also give a very low difference. The [measured strips](../../inventory/proofs/ray-samples.json) avoid text and raised ornaments.

The original 12-sample inspection and the 12-sample border run differed across the whole patch by 0.50 levels on the dial and 0.59 on the lamp. This small but measurable offset is one reason to compare the columns of the sheet directly.

The [sampling worker](patches.py) selected a border in each original film gate, with a 52-pixel margin for compositing and denoising. The [comparison](patches.cjs) checked the recorded inputs, image hashes and decoded pixels. The settings, material graphs, geometry, camera and seed stayed fixed. All samples came from the earlier assembly, before the two finishes were revised. The smaller border can affect image-wide processing such as glow. Use the same border for all three cases.

## Which surface cue is missing?

[Roughness](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) changes the spread of reflected light. A bright line can widen until it merges with a dark strip. A gentle crown or a rounded meeting edge changes which parts of the room appear in the reflection. The [coat](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) can respond differently to light from the base beneath it.

An [enamel dial at The Met](https://www.metmuseum.org/art/collection/search/194067) is a useful reference for construction. It has a translucent blue ring and gold divisions. The case uses pockets cut into metal, filled with enamel and polished flush. A significant step between colours is only one possible cue to depth. Look at how a reflection passes over the polish and how the metal boundary catches the light.

The [reflection probe](REFLECTIONS.md) on a later assembly traced ideal mirror directions from the visible surfaces at the same camera. Of 4,544 points on the dial, 4,477 led to the floor. The bronze channel gave 322 floor hits in 337. The rounded trim picked up other parts of the room. On the lamp, 832 of 1,556 band directions crossed the broad Desk sky panel and 710 crossed both it and the Vault panel. These are geometric counts. They omit the distribution of roughness, fine bump and the relative power of each source.

## What changed on the numbered scale?

Follow the same region around 40°. Each row starts from its own control. The [dial trials](../../studies/star_glass/INVESTIGATION.md) used 24 samples per pixel on these matched patches.

| Change | A | B | Observation |
| --- | --- | --- | --- |
| Increase roughness by 0.125 | [Fired enamel](../../studies/star_glass/plates/finish-fired.webp) | [Rougher](../../studies/star_glass/plates/finish-rough.webp) | The bright lines above 40 soften. The blue loses some of its already faint variation. |
| Put a strip light along the reflected direction | [Room](../../studies/star_glass/plates/finish-fired.webp) | [Room with strip](../../studies/star_glass/plates/finish-fired-strip.webp) | A new highlight crosses the numeral. The surface can reflect a source in the right place. The strip stays out of the room. |
| Round the profile | [Earlier edge](../../studies/star_glass/plates/finish-fired.webp) | [Curved edge](../../studies/star_glass/plates/finish-rolled.webp) | The unchanged enamel catches a sweep of light above the 4 and 0. |
| Change the finish on this same curve | [Fired](../../studies/star_glass/plates/finish-rolled.webp) | [Cobalt over silver](../../studies/star_glass/plates/finish-glaze.webp) | A polished coat returns a broad reflection over the fine lines of the turned base. |

The [next full view](../../studies/star_glass/plates/glaze-register18.webp) exposed two more problems. The gold diamonds looked flat and the ivory rule resembled a paper label. In the [revised view](../../studies/star_glass/plates/register18.webp) each diamond catches light on a facet. A narrow reflection follows the lower scale, leaving the zero stroke and pointer clear. This last pair includes several changes.

The [repeat probe](REFLECTIONS.md) found that 5.4% of ideal mirror rays from the blue crossed a light panel, up from 0.1% before the profile change. On the bronze channel the proportion rose from 0.6% to 11.4%. This gives a geometric reason to expect a different reflection. The rendered trials establish its appearance.

## What changed on the lamp?

Under the original room lights, increasing the roughness by 0.095 softened the window reflection on the spun bell. Compare the [control](../../studies/reading_lamp/evidence/finish/dawn-current.webp) with the [rougher shade](../../studies/reading_lamp/evidence/finish/dawn-rough.webp). Above the central star the broad pale patch on the blue has even less texture. The [formed edge](../../studies/reading_lamp/evidence/finish/dawn-formed.webp) adds thin glints along both rails. The two central stars still sit against a fairly uniform reflection. The [lamp investigation](../../studies/reading_lamp/INVESTIGATION.md) records the further trials.

Two steps solved different parts of the problem.

1. [Bow the enamel by 0.255 mm](../../inventory/index.html#item=reading-lamp&method=profile). The reflected light varies between the middle stars at phone size, even though the same large panels light the shade. The stars themselves still reflect white across most of their faces.
2. Compare the [flat stars](../../studies/reading_lamp/evidence/finish/dawn-pooled.webp) and [faceted stars](../../studies/reading_lamp/evidence/finish/dawn-coined.webp) on this same curved band. One face now reflects a dark part of the room while the neighbouring face catches a glint. Look above them to confirm the window still reads across the brushed bell.

On the lamp the overall fraction of mirror directions crossing a panel changed little, from 57.8% to 55.6%. The position and shape of the reflection within the band changed visibly. A single percentage for the whole band misses that local effect.

At a display width of 390 pixels, the [lamp study](../../studies/reading_lamp/INVESTIGATION.md) measured how much the brightness varied inside the central reflection, clear of the gold. The original band and the rougher version measured 0.99 and 1.00 respectively. Forming the edges and changing the finish raised the value to 1.70. Bowing that same surface brought it to 6.65. Adding facets to the stars left it at 6.62. These values are the standard deviation of displayed luma on a 0–255 scale. They describe the visible gradient in [those two strips](../../studies/reading_lamp/meter-finish.cjs) under this light.

## Does a separate glass layer help?

Inspect the two objects independently. Each pair uses the same camera, exposure, light, seed and CUDA device on both sides. Sample counts belong to each pair. The earlier CPU experiments above retain their own controls.

| Comparison | What to look for | Limit |
| --- | --- | --- |
| [Dial · absorption](../../inventory/index.html#item=star-glass&method=absorption) · 32 samples | Compare clear and blue glass over the same silver. The groove behind the zero stays in place. The ivory numeral stands out more clearly against blue. | This isolates colour inside the glass. |
| [Dial · construction](../../inventory/index.html#item=star-glass&method=silver) · 64 samples | A broad reflection moves across much narrower glints on the silver below. Check the [cutaway](../../studies/star_glass/examples/vitreous/plates/section.webp) and the [glare angle](../../studies/star_glass/examples/vitreous/plates/rake.webp). | The fixed ring, markers and moving rule all change. At the glare angle, part of the 40 disappears into the reflection. |
| [Shade · construction](../../inventory/index.html#item=reading-lamp&method=silver) · 28 samples | Select **1:1**. The bright stud casts a narrow shadow over fine ripples under the blue. | The silver and glass change together. |
| [Shade · tint](../../inventory/index.html#item=reading-lamp&method=tint) · 28 samples | Select **Fit**. A clear face over absorptive glass leaves the window reflection pale. The star on the left still sits against dark blue. | A stronger surface tint made the whole band look luminous. The lamp was off throughout. |

The [dial builder](../../studies/star_glass/examples/vitreous/REVIEW.md) places 0.426–0.691 mm of glass over cut silver. The exposed face reflects the room. Light entering the glass can also return from the patterned metal, picking up colour along its path. A first-hit ray stops at the glass and cannot tell us how bright the buried silver will appear. Use the actual renders for that comparison.

## What should I test first on another object?

| What the viewer sees | Hold fixed | Try next |
| --- | --- | --- |
| A speckled patch that changes on each render | Shape, finish, light, framing and display size | Repeat at higher sample counts. Check the unfiltered pass before committing a texture change. |
| A plain field within a crisp outline | Final camera and material | Check what the surface reflects. Move a diagnostic strip through that direction. Then remove it and test the profile under the intended lights. |
| A shiny surface with the wrong marks | The approved profile and light | Give the cut metal and the polished coat their own directions and roughness. Follow the tool marks around the real curvature. |
| A good close-up that loses its character on a phone | The production frame | Check the width of the major reflection. A feature below one display pixel needs a larger supporting shape or a closer view. |

## Repeat the test

From Studio, use the [renderer setup](../../../composer/RENDERER.md) and run these in sequence with one unchanged build.

~~~powershell
.\run.ps1 -m scenes.edition.qa.patches star-glass
.\run.ps1 -m scenes.edition.qa.patches reading-lamp
node scenes/edition/qa/patches.cjs
~~~

The result is a sheet, a measurement record and the native PNG and scene-linear passes under `.work/observatory-supervision/patches`, grouped by input digest. A new run uses the current builders. The `--early` option on each command needs the archived local snapshot with digest `515c7fc04a8d`. The historical comparison and its [measurements](../../inventory/proofs/ray-samples.json) are included for inspection without that private build directory.
