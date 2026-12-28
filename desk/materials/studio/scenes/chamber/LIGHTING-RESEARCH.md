# Where the light goes in the Star Glass

[Room study](README.md) · [First light](../paintings/0615-off.webp) · [Afterglow](../paintings/1945-on.webp) · [Midnight](../paintings/0000-on.webp) · [Clock and lamp](../README.md)

Research for the next studies, 27 December 2026. The observations below concern the **ch10** room before the wick experiment. The proposals have no effect on the installed day. The existing [Concepts library](../../concepts/README.md#design-briefs-over-mcp) informed the order of work, from light and contact through shadows, occlusion, reflections and roughness to the final grade.

**Start by redistributing the light.** In the paintings, the eye can travel from the two stars to the atlas, then out of the window. Smaller lights let us discover the room on a second look. In the new room the brass, vellum and enamel carry detail beautifully, but the brightest marks on the back wall often read as close to us as the desk. At dusk the warm sky spreads across several layers that the painting separates with blue.

**Results from the first experiments.** The [investigation](INVESTIGATION.md) separates tests on the same exposure from independent renders. The [illustrated notebook](../lighting/index.html) retains the alternatives, including the ones that failed. The remaining suggestions below are directions for future studies.

## Give each hour a job

Make a small colour script from the existing prints. A [Pixar production designer describes using this sequence to judge emotional flow](https://www.productiondesignerscollective.org/how-do-you-define-production-design-for-animation/). [Disney lighting artists work from painted colour keys](https://disneyanimation.com/process/lighting/). Painter [James Gurney explains how to group shadows while retaining light inside them](https://gurneyjourney.blogspot.com/2018/05/how-should-i-paint-light-in-shadows.html?m=0).

Read the day in two rows of 18 small frames, one per lamp setting. Then read the automatic day. At 05:45 → 06:15 and 18:30 → 19:15 the switch changes along with the sun. The fixed rows reveal which cue actually made the room feel different. Start in greyscale at about 300 pixels wide, then restore colour. Cover the labels and ask what caught the eye first, where one could read, and which way the hour is moving.

| Moment | What should lead | What can recede |
| --- | --- | --- |
| 06:15 off | A diagonal of low light across the walnut, caught by the brass and broken by the atlas | Individual book spines, distant wicks and the chair seat |
| 19:45 on | A sliver of peach under the blue planet, echoed on the chair and lamp, with the atlas still inviting | Pink across the whole cloud bank, highlights behind the cup |
| 00:00 on | The pair of stars and a warm pool large enough to read by | Two tiny amber signs of life in the shelving and bunk |
| 00:00 off | The stars, cool enamel and the opening into the bunk | The page should lose its primacy without losing its shape |

## First experiments, in order

### 1. Keep the warm corners and shrink the bright marks

At midnight the bright area of each background lantern is roughly an order of magnitude larger in the room than in the painting. This difference is already present in the direct Blender image, which includes glare. The brush pass and reading switch change it very little.

| Existing image | Shelf | Bunk |
| --- | ---: | ---: |
| Midnight painting, lamp on | 2.03% | 0.87% |
| ch10 Blender PNG, lamp on | 22.10% | 10.16% |
| ch10 painted PNG, lamp on | 22.73% | 10.11% |
| ch10 painted PNG, lamp off | 22.71% | 10.12% |

These are shares of each crop above 0.60 relative display luminance. Decode sRGB to linear, then use `0.2126 R + 0.7152 G + 0.0722 B`. From the top left, use fractional bounds `x .468–.504, y .436–.494` for the shelf and `x .048–.086, y .422–.494` for the bunk. Round edges to the nearest pixel and exclude the upper endpoints. The gap persists at 0.50 and 0.70. Composition and fixture sizes differ, so use these figures to locate a distraction. They cannot specify the correct exposure or measure emitted power.

The [bunk lantern](alcove.py) and [shelf lantern](library.py) share a [wick material with emission strength 26](craft.py). The [light rig](shine.py) also illuminates the surroundings independently. The [matched test](../qa/wicks.py) varies only the camera view of the wick at 0, −3 and −5 stops. The [experiment log](INVESTIGATION.md#two-little-flames) and [six views of the lanterns](../lighting/index.html#page=wicks) show why dimming the visible wick alone left the cage white. [Cycles can distinguish camera rays from reflected and indirect paths](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/light_path.html).

**Follow-up test, now tried in the notebook.** Hold the preferred peak and all non-camera rays fixed. Compare uniform emission with a narrow, tapered core fading into the same amber at the perimeter, using the existing wick coordinates. Keep the geometry, point lights and glare fixed. Look for a distinct flame inside a readable cage, a warm patch on the adjacent wood and a clear visual lead for the reading lamp. If the remaining problem is a halo, compare glare on and off from the same linear image. Check the two stars before changing global glare. [Łukasz Żal describes a practical bulb in *Ida* dimmed so far that it struggled to explain the light in the room](https://theasc.com/post/the-film-book/lighting-scenes-ida-with-lukasz-zal-2/).

**Outcome.** The [bunk trial](../lighting/index.html#page=bunk) isolated a second source reflected in the brass. Excluding that light from glossy paths retained 96% of the pillow luminance while bringing the bright area of the lantern close to the painting.

### 2. Give the sunset a cooler foreground

At 19:45, sample the clear pane just left of the distant observatory, across 76.5–78.5% of the image width. The mean red minus blue channel values in the painting run **−72, +84, −75** from upper sky through horizon to cloud. The finished ch10 PNG reads **+37, +20, +3**. These are rounded 8-bit sRGB differences at 30–33%, 39–42% and 45–48% of image height. The landmarks shift between pictures. The useful clue is the reversal from blue to warm and back.

Try a cooler cloud bank first. In [the procedural sky](../trial/air.py), halve only the warm contribution proportional to `shade**1.91` on broad cloud faces. Keep the bright edge term, wind, cloud shapes, distant buildings, planet and [additional cirrus](horizon.py) fixed. In a separate comparison narrow the upper apricot band by reducing the width of `edge_light` from 51 to 34 in sky coordinates. Judge the ring against the planet, the tiny dome and the cool gap below the horizon. Check 05:45 for collateral changes.

The [sky card](../trial/sky.py) is visible to camera and reflections and excluded from diffuse rays. Inspect the glass after either edit. Only then try changing the colour of `Horizon against the armchair` at fixed power to echo the warm strip on the leather. Keep the sun below the horizon at −4°. [Gurney’s study of differing sunlight and skylight colours](https://gurneyjourney.blogspot.com/2014/09/complementary-shadows.html) is useful here. A single blue grade would also cool the flame and the page.

**Outcome.** [Six sky trials](INVESTIGATION.md#a-ribbon-of-sunset) showed that a thinner apricot band alone drained colour. Separate the high sky from the near cloud bank, then let the ridge interrupt the remaining light. [Compare the distant dome](../lighting/index.html#page=dusk).

### 3. Shape the dark side of the room

In the chapel scene of [*Ida*, a black frame outside the shot deepens the side away from the key](https://theasc.com/post/the-film-book/lighting-scenes-ida-with-lukasz-zal-2/). Try the equivalent by subtracting one existing fill. At 06:15 isolate `Sky across the seat` and compare the baseline, −½ and −1 stop. Keep the leather rim and the returning light from the atlas fixed. At midnight run a separate test on `Spill from the west arch`. Retain the fold in the quilt and the opening beyond the brass. Reject a black hole behind the instrument.

If the page still feels flat, isolate the switched `Lamp return` and vary its width at constant power. Look for warm light on the page curl. Let the far edge of the book fall towards blue. Check that the print and both plotted routes remain legible.

**Outcome.** We tried both sources at four gains and checked against separate renders. The [chair](../lighting/index.html#page=fill) changed surprisingly little. The [curtain](../lighting/index.html#page=arch) lost some of its blue. Use this method for quick comparisons, then [verify the result on reflective materials](INVESTIGATION.md#measure-a-fill-before-moving-it).

### 4. Paint one shadow edge with light

The room already casts real slatted shadows. [Pixar’s *Luca* team isolated the penumbra so artists could shape and colour it](https://renderman.pixar.com/stories/stylization-at-pixar). Try this on the 06:15 walnut strip between the press and book. First compare the [linked `Sun on table`](shine.py) at 0.173° and 0.26°, leaving the other beams alone. Does the transition soften without losing the hard contact at the binding?

For a separate colour test, save that source’s direct contribution with and without just the [solar shutters and dividers](bay.py) interrupting it. Where the unobstructed signal is strong, estimate visibility `v` as the blocked to open luminance ratio clamped to 0–1. Use `4v(1−v)` to confine a faint warm tint to partial shade on continuous walnut. Protect object boundaries and deep contacts. This is a proposed approximation of the effect. Reject a traced outline, noise at the edge, or colour that stays behind as the sun moves. Check 05:45 and 07:30.

### 5. Reserve the finest painted highlights for the desk

[DreamWorks’ team on *The Last Wish* combined strong rims with simpler backgrounds](https://blog.siggraph.org/2024/02/crafting-the-enchanted-universe-of-puss-in-boots-the-last-wish.html/). Try this alongside the lighting trials using the existing Blender PNGs and depth and normal guides. No Cycles time is needed. The [brush pass](gouache.cjs) already separates the distant interior, labelled `m === 1`, and makes four passes before the final knife marks. Halve the opacity of only the last, accent pass in that region. Keep every random draw so the nearby marks stay in place.

Look at the books under the ivy, studs in the leather and knots in the curtain at dawn and midnight. Keep the change if the shelf reads as one darker shape first and still rewards a close look. Reject it if the chair merges into the shelving. The same depth range includes the frame of the window, so check that the brass ribs still catch light.

## Follow the remaining symptom

| Symptom | Controlled study | Keep or reject |
| --- | --- | --- |
| The lamp stem or press looks like a continuous gold tube | Use the [reflection study’s method](../edition/qa/REFLECTIONS.md) to trace the current source. Move a dark flag across one reflected strip with shape, roughness and base colour locked. [Broncolor demonstrates how a flag leaves a thin contour](https://broncolor.swiss/news/how-to-shoot-product-photography-electronic-device). Then test strip width alone. | Keep one bright edge beside a dark interval. Reject a third star in the glass or a break in the engraved scale. [Test curvature before roughness](../studies/reading_lamp/AGENT-GUIDE.md) if the strip misses its mark. |
| The atlas floats or the corners look dirty | Verify contact first. The [two occlusion fields](shelter.py) already sample 19 mm at 0.55 and 264 mm at 0.285. Save each separately in one future render and compare bypass, short, long and both on the same samples. The saved combined mask cannot separate them. | Inspect the binding, lamp foot and shelf corners. Current subtraction protects emission and first glossy reflections but can darken direct diffuse light. Try limiting it to `Diffuse Indirect × Diffuse Color`, capped at the available image signal. Reject thick outlines. [Cycles AO costs extra rays](https://docs.blender.org/manual/en/5.2/render/shader_nodes/input/ao.html) and bounce already darkens recesses. |
| The room feels shallow even with a clear foreground | Separate [distance tint](finish.py), [local lamp scatter](../trial/pigment.py) and the [31-slice daylight beam](gouache.cjs). Bypass each alone. The beam already stops at visible surfaces. If depth still feels weak, test one bounded volume at the window, comparing isotropic with mildly forward scattering at constant density. | Seek a lit gap between sash and chair while preserving the ink on the near page and the planet edge. Earlier whole-room mist weakened separation. [Aerial perspective](https://www.nationalgallery.org.uk/paintings/glossary/aerial-perspective) can work by tone alone. [Disney’s volume study](https://disneyanimation.com/publications/a-programmable-system-for-artistic-volumetric-lighting/) and [directional scattering in pbrt](https://www.pbr-book.org/4ed/Volume_Scattering/Phase_Functions) inform the more expensive trial. |

## Spend the GPU time on decisions

[DNEG used light groups for *Ron’s Gone Wrong*](https://renderman.pixar.com/stories/rons-gone-wrong). For this room, start with **one** [Cycles light group](https://docs.blender.org/manual/en/5.2/render/layers/passes.html) containing the fill under test. Save the raw beauty and contribution in [scene-linear OpenEXR](https://openexr.com/en/latest/SceneLinear.html). Preview a gain `g` with `beauty + (g − 1) × group`, upstream of denoising, shelter, glow, AgX and paint. Check unity, then compare a zero-gain preview with a real source-off render to catch unassigned lights, clamping or pass differences. Validate the winning change in Cycles. Moving a source, changing its size or switching the complete reading lamp needs a fresh exposure. The switch also controls emission and local dust.

On the shared 6 GB GTX 980 Ti follow the [GPU policy](../../composer/RENDERER.md#render-device). Work sequentially on one device under a fresh study name. One 2304 × 1296 float32 RGB layer is about 34 MiB uncompressed, before working buffers. This is a storage estimate. Peak device memory and time savings remain unmeasured. Use [drafts at 1344 × 756 and 16 samples](day.cjs) for direction. Repeat finalists at 2304 × 1296 and 48 samples, with a matching control. Hold the camera, geometry, seed 23, AgX Medium High Contrast and +1 EV steady. Change one factor per pair.

Before adopting any change, inspect the direct render and the painted print. Verify the [sun glint](../qa/atelier.test.cjs) at 19:15 against 18:30 and 19:45 in both lamp states in the new room. The earlier test uses the previous glass, so locate the reflection on the current cut. Across [all 36 prints](../trial/prints.cjs) preserve the existing checks on the 0–100 luminance scale. Switching the lamp must change the window by less than 0.3 points and brighten the page by more than 1 point, with more than double the page luminance at midnight. [Occlusion checks](../qa/shading.cjs) separately limit the sky shift to below 0.03 points. These checks protect continuity. The final choice belongs to the room seen at reading distance.

If a real-time preview is ever studied, keep manual exposure through the switch and check for trails after a sudden change. [Epic documents temporal history in volumetric fog](https://dev.epicgames.com/documentation/unreal-engine/volumetric-fog-in-unreal-engine?lang=en-US). The present viewer simply selects saved prints.
