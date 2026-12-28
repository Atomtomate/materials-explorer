# What changed the light

[Lighting notebook](../lighting/index.html) · [Experiment guide](README.md) · [Research and next tests](LIGHTING-RESEARCH.md) · [Picture records](../lighting/evidence/index.json)

The Star Glass, 27–28 December 2026. **Question** — can this model keep the character of the [dawn](../paintings/0615-off.webp), [afterglow](../paintings/1945-on.webp) and [midnight](../paintings/0000-on.webp) illustrations through a whole day?

At dawn the sun should travel through the room. The press should leave a recognisable interruption in the bright walnut. At night the atlas should invite you to sit down and read. The little lamps deep in the room should wait to be discovered.

![First light in the third study, with a bright track along the desk, a pair of stars in the glass and a smaller reading area](../lighting/evidence/dawn.webp)

## How to read the evidence

- **One render, different outputs.** The extra shading and its bypass use the very same Cycles samples. A light group shows how much radiance came from certain sources before the final grade. It can reveal a path through an opening. It cannot tell us exactly what a separate, denoised render with that source missing would look like.
- **Matched exposures.** A new render is necessary to move a source or change what its light strikes. Hold the model, camera, sample count, seed, device, colour transform and everything outside the question fixed. Inspect a piece of the image that should be unaffected.
- **Design iterations.** The whole room, atmosphere, crystal cuts and early colour treatments evolved together. They show judgement and failure modes. They cannot establish a single cause.

The archive holds small viewing copies. The [archiver](../qa/lighting-archive.cjs) records original PNG digests when rebuilding the archive and verifies the WebP files on every check. It compares the decoded pixels of the lossless light groups too. Measurements below use the original PNGs, except for the source paintings which are the installed WebPs. The paintings are comparisons only. No camera projection or pasted-in picture supplies part of the 3D room.

## Give the light something to hit

In the [previous room](../atelier/0615-off.webp) the eye could find bright gold, a book and a globe. Some of the things that would have interrupted those reflections or cast small shadows were missing. The first large change was to the model.

| Place | Built into this room | What to look for |
| --- | --- | --- |
| West passage | An arch with depth, hanging fabric, a bunk with pillows and a runner, shelving, a suspended oil lantern | A warm room beyond the press, still visible with the reading lamp off |
| Library | Projecting mouldings, books, struts, console, glazed niche, small brass armillary, crystal points, ivy | Light on shelf lips followed by much darker wood, a small highlight on the amber globe |
| Reading chair | Upholstery, brass tacks, carved arm, patterned shawl and fringe | A cool edge at night, without losing the fold over the arm |
| Instrument | A real engraved armillary from the object study, separate crystal shoulders and sight, a star pair and dotted orbit, counterweight and fittings | Two luminous points held inside a much larger dark opening |
| Press and desk | Worn enamel, copper lines, collars, graduated dial, fluted fittings, double hood, printed tape, wood joints | Long divided reflections on the casing and worn lacquer, dark gaps in the feed |
| Atlas and bay | An indigo chart following the curved page, a second spiral wash, louvres and sloping window, distant ridge, domes, thin cloud and solar rays | Readable paper, glass and distant space at the same time |

The previous **p9** stage counted 1,644 pieces and 2,314,283 vertices. The **ch10** stage counted 3,645 and 3,669,357. These are counts from the [geometry check](../trial/evidence.py), including fine parts. These figures help estimate the cost of the new geometry. The camera eye is at (0, 310, 1200) mm with a 37.679424 mm lens. The geometry digest begins `0f7fdf1320a0`. Six measured contacts around the board, cup, lamp and magnifier have a maximum absolute gap below 0.000002 mm. Clearance between the lamp and saucer is 22.7693 mm. These checks cover named contacts only.

**Surface decisions.** Roughness and coloured reflection need different controls. The wax on the desk has broad and narrow breaks along its grain. A separate clear coat breaks up the reflected light. The blue press loses enamel at individual chips. Machined brass and copper have fine wear over longer changes in colour. Turn near-white highlights into interrupted, narrow shapes before increasing saturation. A cold dark interval between two warm marks lets brass read as a curved surface. [Finishes](finish.py) · [Added fittings](works.py) · [Drawing on the pages](atlas.py)

## Find the sun before colouring the wood

[Try the desk angles](../lighting/index.html#page=sun&show=desk-mid) · [Try the library](../lighting/index.html#page=library)

![An early morning test with every candidate beam enabled](../lighting/evidence/desk-all.webp)
![One candidate alone. The light crosses the near rim but breaks at the binding and tape](../lighting/evidence/desk-mid.webp)

These are cropped ch09 trials on a 960 × 540 image gate. Each row of tests assigned the candidate suns to separate Cycles light groups. The combined picture was deliberately too bright. Isolated groups are noisy, particularly in the library. Their job was to locate lit surfaces. The remaining light group collects the other **lamp objects**. It does not collect every emitting material or the sky.

| Desk test, 13 samples | Direction towards source | Trial energy | Decision |
| --- | --- | ---: | --- |
| [Between objects](../lighting/evidence/desk-fan.webp) | (0.45, 0.32, −1) | 390 | Keep. Brings a stripe through the gap just behind the magnifier. |
| [Front rim](../lighting/evidence/desk-mid.webp) | (1, 0.59, −0.143) | 385 | Keep. Crosses the front with interruptions at the press, paper and ribbon. |
| [Slats](../lighting/evidence/desk-slats.webp) | (1, 0.455, −0.647) | 330 | Use more quietly near the edge. |
| [High](../lighting/evidence/desk-high.webp) | (1, 0.89, 1.128) | 350 | Drop. Almost the entire beam misses or is blocked. |
| [Side](../lighting/evidence/desk-right.webp) | (1, 0.67, −0.89) | 355 | Drop. A smaller patch in a place the other beams already reach. |

Directions and powers both varied. Compare footprints here. The selected three sources use respective energy multipliers 221, 196 and 74, scaled by the low-sun control raised to 1.528. The source moves a little with the sun. We linked these lights to the lacquer, grain and joints so that the paper would keep its ink. The atlas and press still cast real shadows. Several sources together suggest the low sun.

For the [library](../lighting/evidence/shelves-all.webp) the five tests all used 57 at 10 samples each. [The slat direction](../lighting/evidence/shelves-slats.webp) through (0.637, 0.816, 1.64) picked out two shelf edges and a panel. [The higher direction](../lighting/evidence/shelves-high.webp) lit much more of the chair. We kept the former and reduced its peak to 34.7. In each case a darker interval behind the bright edge made the edge more useful. [Lighting rig](shine.py) · [Bay and louvres](bay.py)

## Make the switched lamp explain the page

[Try the midnight light groups](../lighting/index.html#page=lamp)

![The paper with multiple trial bounces enabled](../lighting/evidence/atlas-all.webp)

The [main light](../lighting/evidence/atlas-main.webp) reached the page, but missed the lower binding. The [low return](../lighting/evidence/atlas-front.webp) skimmed the page block and the varnish. The [other side](../lighting/evidence/atlas-rear.webp) made a small amber reflection near the cup. A [close return](../lighting/evidence/atlas-spot.webp) coloured too much of the near corner orange. Also inspected [pool](../lighting/evidence/atlas-pool.webp), [fall](../lighting/evidence/atlas-fall.webp), [sheet](../lighting/evidence/atlas-sheet.webp), [old bounce](../lighting/evidence/atlas-bounced.webp) and [remaining lamps](../lighting/evidence/atlas-fill.webp). These came from one 16-sample ch09 trial.

The reading switch now owns the bulb, shade lining, dust in the cone and three powered lights. One light falls on the page, another returns across the binding from (331, 56, 231) mm and the third glances across the rim from (521, 123, −170) mm. Separate lamps remain on in the background. A useful test is to cover the shade, toggle the lamp and judge whether its location can still be inferred from light on the paper and the wood.

## Separate contact, recess and emission

[Switch between the three views](../lighting/index.html#page=joins) · [Bypass](../lighting/evidence/bypass.webp) · [With occlusion](../lighting/evidence/dawn.webp) · [Map](../lighting/evidence/field.webp)

![The open-hemisphere map. Dark creases occur under the lip of the case, at interfaces between pages and under the cup](../lighting/evidence/field.webp)

Once the six contacts passed, we added two **ray-traced ambient occlusion** fields. The short field looks for joinery up to 19 mm away. The longer field reaches 264 mm into recesses. Both use four samples at the shader node. Materials with transparent, glass or volume shaders and the distant sky are excluded. [Shader nodes and compositor](shelter.py) · [Blender’s ambient occlusion node](https://docs.blender.org/manual/en/latest/render/shader_nodes/input/ao.html)

- Record blocked fraction as `1 − AO` in each field. Combine as `0.55 × short + 0.285 × long`. The white areas of the saved map are open. Its pixel value shows one minus the combined blocked fraction.
- Before glow and the display transform, protect visible emission and the first glossy reflection. Clamp that protected sum to the available light per channel. Interpolate from the original to the protected part by the combined fraction. This darkens some direct diffuse light too. Treat it as an artistic adjustment. Full path tracing already supplies some of the darkness.
- The second branch bypasses only that interpolation. The original lighting and cast shadows remain in both. Each branch gets the same glare settings, AgX Medium High Contrast at +1 EV and the same brush recipe and guide. The open-light map is saved separately with a raw transform. The viewer shows the dawn map as a stable guide. The measurements use the actual map for each exposure.

| Finished picture | Books | Chair | Press | Page edges | Saucer |
| --- | ---: | ---: | ---: | ---: | ---: |
| 06:15 off | 13.47% | 16.15% | 16.80% | 42.66% | 17.50% |
| 00:00 on | 9.59% | 17.88% | 12.18% | 40.81% | 23.19% |
| 00:00 off | 9.54% | 18.07% | 11.69% | 45.51% | 29.80% |

These numbers are decreases in mean **display luminance** after linearising sRGB. Only pixels with a mask below 205/255 within a named crop are included. The remainder of each object is outside this calculation. Compute `100 × (1 − with / bypass)` from the two means. At dawn the open sky sample changed by less than 0.01% and contained no sheltered pixels. The [meter](../qa/shading.cjs) gives crop coordinates and separate results for direct and brushed images. No separate short-only or long-only image was saved. That distinction needs another render.

**What to watch.** A large decrease between pages is useful until it produces a uniform dark outline. For a more physical comparison, retain each field in a separate pass and limit the subtraction to diffuse indirect light. Check the paper and chair with the lamp both ways before accepting that extra cost.

## Leave air between visible objects

[Inspect the morning air](../lighting/index.html#page=air) · [Broad volume](../lighting/evidence/mist.webp) · [Direct exposure](../lighting/evidence/direct.webp) · [Painted light](../lighting/evidence/dawn.webp)

A ch08b pass put a 1,784 × 2,131 × 2,390 mm volume near the glass, centred at (518, 231, −1210) mm. Its warm scatter used a density of 0.000011 per mm and anisotropy of 0.541. We could see the light. We lost the separation between the back of the chair, the shelving and the deep side of the arch. We also changed several lamps in the same trial, so it remains an example of a look to avoid.

We kept three different cues for distance.

1. A slight cool tint on the more distant material surfaces grows with depth, limited to camera rays. [Surface treatment](finish.py)
2. A small volume under the reading shade makes a short pool of warm air. This goes out with the lamp. The warm rising steam belongs to the drink.
3. Daylight enters through the opening behind the desk. In the [brush pass](gouache.cjs) a line from the eye towards the visible surface takes 31 samples between 1,710 mm and the nearer of 4,310 mm or 10 mm before that surface. Each sample looks back to the plane of the bay along the light direction. The sill, mullions and rails restrict the light. This is a geometric approximation to the daylight shaft. It does not simulate multiple scattering.

Compare the patch beside the chair arm. At dawn the beam can be visible **behind** the chair. A wash over the whole rectangle of the window would also light the chair itself.

## Preserve a dark centre in glass

[Inspect the cuts](../lighting/index.html#page=glass) · [Early facets](../lighting/evidence/crystal.webp) · [Clearer centre](../lighting/evidence/flint.webp) · [Early sunset reflection](../lighting/evidence/reflection.webp)

The first cut made the facets as important as the opening. The second allowed the dotted orbit to pass behind a clear area while the outer faces caught parts of the bay. The two stars are luminous. A bright reflection at 19:15 can read as a third star, so its apparent size matters. We reduced the sun contribution to the glossy part of the sight and preserved a dark space either side. The [glass study](optic.py) and the [linked sunlight](shine.py) do different jobs. Compare 18:30, 19:15 and 19:45 with the lamp fixed before adjusting either.

The [finish](gouache.cjs) follows depth, surface direction and local values. Wide strokes set the large shapes. Smaller strokes break their boundaries and thin marks pick up selected reflections. The same seeds and the same depth and normal guide keep the marks attached to the room across the day. The solar disk gets separate protection against smearing. The native exposure in the viewer already includes the lens glow, AO and colour transform. It is the image before this brush pass.

## Two little flames

[Try the lamp tests](../lighting/index.html#page=wicks) · [Render](../qa/wicks.py) · [Measure](../qa/wick-meter.cjs)

The research review identified white blocks in the bookcase and at the far bunk. We reopened the same packed ch10 midnight master for every test below, set 1344 × 756 and 20 samples, and retained seed 23, the camera, geometry, glare and CUDA device. Each result here comes directly from Blender. Hold the moonlight, reading lamp and colour transform fixed. Compare the **area** of the bright patch rather than the peak value, since that peak can already be almost white.

| Test | Camera strength | Other rays | Shelf | Bunk |
| --- | ---: | ---: | ---: | ---: |
| [Midnight illustration](../paintings/0000-on.webp) | — | — | 2.03% | 0.87% |
| [Control](../lighting/evidence/wick-0.webp) | 26 | 26 | 23.16% | 10.42% |
| [Three stops down](../lighting/evidence/wick-3.webp) | 3.25 | 26 | 22.48% | 9.51% |
| [Five stops down](../lighting/evidence/wick-5.webp) | 0.8125 | 26 | 21.75% | 8.90% |
| [Equal strength](../lighting/evidence/reflect-all.webp) | 3.25 | 3.25 | 13.52% | 7.70% |
| [Low return](../lighting/evidence/reflect-low.webp) | 3.25 | 0.244 | 8.53% | 7.63% |
| [Tapered core](../lighting/evidence/reflect-core.webp) | 0.119–3.25 | 0.244 | 2.18% | 5.63% |

**Read the causal pairs.** At −3 stops, almost the whole shelf rectangle was still white. Starting at that same camera strength and reducing only the emission along other paths brought back the metal cage. Those paths include the polished reflector as well as other indirect light. In the last pair we kept that lower return and the same peak, changing the shape of the visible emission. This picked out a fine flame in the library. It did much less for the bunk.

For the first six 3D tests the atlas control moved by less than 0.007 points and the star crop by about 0.010 points out of 100. In the [research brief](LIGHTING-RESEARCH.md) the two crops, three luminance thresholds and full-size control show the difference at room size. The middle threshold here is 0.60, using linearised sRGB. Composition differs between the painting and the model. The fractions are a way to diagnose the scale of a distraction, never a request to match the painting pixel for pixel.

### Why the second lantern stayed bright

[Open the bunk study](../lighting/index.html#page=bunk) and follow the blanket below the hanging lamp.

| Matched midnight test | Shelf bright area | Bunk bright area | Pillow luminance |
| --- | ---: | ---: | ---: |
| [Tapered wick](../lighting/evidence/reflect-core.webp) | 2.18% | 5.63% | 2.5652 |
| [Emission alone](../lighting/evidence/reflect-emit.webp) | 1.70% | 3.38% | 2.5350 |
| [Also turn off the nearby area light](../lighting/evidence/reflect-without.webp) | 1.70% | 1.09% | 1.0955 |
| [Restore that light but exclude it from glossy paths](../lighting/evidence/reflect-shield.webp) | 1.70% | 1.09% | 2.4271 |

The first change removes diffuse and glossy responses from the flame itself. The second isolates the nearby source called `Bunk lantern`. Turning it off cleared the glare on the bars but left a cold, dark pillow. The third uses the full source energy, 272,440 in this rig's millimetre convention, with `visible_glossy = False` for that light. This preserves **96%** of the pillow luminance of the emission-only trial while giving the lantern the same small bright patch as switching the area light off. This is the preferred compromise for the next rig. Glare and the point lights stayed fixed throughout. The pillow patch covers x 4.0–6.3%, y 51.9–53.3% on the 0–100 luminance scale. On the full-size image also check the falloff on the nearby shelving.

**General lesson.** When a tiny practical lamp competes with the subject, inspect four contributions separately. A luminous surface can still reflect another light. Its emission also bounces back from the housing. The fixture may reflect a second source used to light the room. Glare then broadens what remains. Lowering exposure everywhere would lower the light on the paper too.

## A ribbon of sunset

[Compare the skies](../lighting/index.html#page=dusk). In a fixed 19:45 lamp-on crop from the same unlit ch10 room, keep the geometry, camera and the light sources still. Change just the procedural sky. Look above the horizon, along the ridge and down into the near clouds. A warm band that erases the distant buildings makes a poor horizon.

| 20-sample trial | Upper pane | Ridge | Cloud | What happened |
| --- | ---: | ---: | ---: | --- |
| Painting for reference | −72 | +84 | −75 | Warmth between two cool planes |
| Original sky | +34 | +20 | +3 | Warm from top to bottom |
| Halve warmth on the cloud face | +34 | +20 | −8 | Weak separation |
| Narrow the warm band from 51 to 34 | +7 | +3 | +1 | Lost colour across the whole interval |
| Cool both sides and move the warm band | −130 | +38 | −68 | Found the colour reversal, lost the dome |
| Reveal the ridge over broken light | −63 | −12 | −106 | Very deep blue below the ridge |
| Narrow the last streaks | −73 | −17 | −94 | A slimmer warm gap with a readable silhouette |

The numbers are mean red minus blue on the 0–255 display scale. The [meter](../qa/sky-meter.cjs) samples the same narrow part of the window in each image. The painting uses a different placement of the peaks. The last two measurements through the middle land partly on the cold ridge itself. Optimising that number alone would favour the washed-out silhouette. Inspect a wider strip and keep the dome legible.

The last trial uses a 10.1-unit line broken with two frequencies of wind, an upper cooling weight of 0.866 and a foreground shadow weight of 0.881. The warm cloud tips are allowed to keep some of their colour. Check the neighbouring times whenever changing the amount of afterglow. The sky is also visible in reflections.

## Measure a fill before moving it

[Chair at first light](../lighting/index.html#page=fill) · [Arch at midnight](../lighting/index.html#page=arch) · [Light group experiment](../qa/fill.py) · [Image comparison](../qa/fill-meter.cjs)

Each trial opens the physically packed room at its own hour. One 32-sample exposure saves the noisy scene-linear image and an isolated source in a multilayer OpenEXR. Preview the image minus a fraction of that source at full power, half a stop down, one stop down and zero. Apply identical denoising with albedo and normal guides, then glare and display conversion. The extra occlusion treatment and the brush are bypassed. Take a second exposure with the source actually switched off.

| Crop | Replay at full power | Mean change when switched off | Mean error of off preview | 95th percentile error | Largest channel error |
| --- | ---: | ---: | ---: | ---: | ---: |
| Chair, 06:15 | 0 | 1.59 | 0.89 | 3 | 75 |
| Arch, 00:00 | 0 | 1.72 | 0.80 | 3 | 59 |

Differences are absolute errors per display channel in 8-bit codes. The means include every pixel in the crop. Both sources have relatively little influence. A low average can hide a substantial error on a stud or thread. Use the preview to decide what deserves a second exposure. Re-render a final choice, particularly around bright metal.

- **Chair.** Turning off the entire sky panel takes the leather from 9.35 to 8.90 and the shawl from 26.13 to 24.99 in linearised display luminance on a 0–100 scale. Keep the sky return. Change where the cloth lies and the angle of the highlights to show the arm.
- **Arch.** Removing the spill takes the curtain from 0.667 to 0.572 and the pillow from 4.89 to 4.62. Keep the cool spill for the folds of the curtain. Judge the lantern glare independently.
- **Limits.** Changing a light’s contribution leaves the other paths available in this image. A physical black flag can block light arriving from several directions, move shadows and change the reflections. That needs a separate experiment.

## Repeat a comparison

With the original cache and the matching sources, run these from Studio. Use a fresh cache or study name for a new design. The wick and fill trials write disposable files to the study’s research directory. The inspection commands leave the installed room alone.

```sh
node scenes/qa/shading.cjs ch10 3
python -B -u -m scenes.qa.wicks ch10
python -B -u -m scenes.qa.wicks ch10 --reflector
python -B -u -m scenes.qa.wicks ch10 --flame
python -B -u -m scenes.qa.wicks ch10 --diffuse
node scenes/qa/wick-meter.cjs ch10 --diffuse
python -B -u -m scenes.qa.fill ch10 chair
node scenes/qa/fill-meter.cjs ch10 chair
python -B -u -m scenes.qa.fill ch10 arch
node scenes/qa/fill-meter.cjs ch10 arch
```

The old sky crops can be measured again with `node scenes/qa/sky-meter.cjs ch10 1945-on afterglow twilight` in the original cache. Omit the last two names for a fresh comparison of a finished study against the painting.

Without a renderer or private cache, the [notebook](../lighting/index.html) and the [research brief](LIGHTING-RESEARCH.md) are complete reading copies. Check the historical images and exercise the UI separately.

```sh
node scenes/qa/lighting-archive.cjs
node scenes/qa/lighting.cjs
node scenes/trial/lighting-book.cjs
node scenes/qa/lighting.cjs --portable
```

The optional `--archive` switch recreates the saved evidence from the original named historical trials. It replaces the existing archive. It is unnecessary for a new room or an ordinary review. The early tests share enough information to inspect the outcome and set up another experiment, but their earlier in-progress model revisions are not a reproducible build.
