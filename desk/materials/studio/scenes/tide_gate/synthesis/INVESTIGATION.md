# How much light gets through?

[Findings](README.md) · [Harbour follow-ups](HARBOUR.md) · [Instructions by experiment](AGENT-GUIDE.md) · [Original brief](../BRIEF.md) · [Coordinator’s ledger](../LEDGER.md)

**Scope.** These are measurements of rendered scenes, calculations from the model and questions for the next trial. The scene depicts a fictional harbour. Unless stated otherwise, Y is the relative luminance proxy `0.2126 R + 0.7152 G + 0.0722 B` in scene-linear RGB. A unit here has no assigned lux or cd/m² value. Use the linked plates for inspection and the raw readings for arithmetic. The colour transform, compression and denoising can all change the display. See [Blender’s colour workflow](https://docs.blender.org/manual/en/4.5/render/color_management.html).

## From the observatory to the harbour

The [indoor lantern test](../../chamber/INVESTIGATION.md#two-little-flames) already separated the appearance of a source from its job. Turning off the nearby area light reduced the bright area of the bunk from 3.38% to 1.09% but lowered the pillow reading from 2.535 to 1.096. Excluding that light from glossy paths retained the 1.09% patch and brought the pillow back to 2.427. Those are display measurements in a different scene. The useful precedent is to check a **receiver** alongside the glare. The glossy-path exclusion was an artistic choice in the room.

### Can a darker mark stand out more clearly?

In the [indoor instrument](../../studies/star_glass/INVESTIGATION.md#did-a-thin-film-solve-the-glare) the answer is yes. Compare the diagonal line below the window reflection in the upper half of the glass.

| [Clear cover](../../studies/star_glass/plates/physics-detail-refraction.webp) | [Cover with a film](../../studies/star_glass/plates/physics-detail-coating.webp) |
| --- | --- |
| ![Bright window reflection overlaps the upper gold zigzag](../../studies/star_glass/plates/physics-detail-refraction.webp) | ![Darker window reflection and a clearer upper gold zigzag](../../studies/star_glass/plates/physics-detail-coating.webp) |

In a three-pixel band across the line, mean display luma falls from 200.8 to 182.1. The neighbouring strips fall farther, from 178.9 to 115.3. **The difference more than triples, from 21.9 to 66.8 codes.** I picked this small segment after inspecting the prints. Moving all three bands up or down one row preserves the gain. At the [original glare patch](../../studies/star_glass/check_views.py), median luma drops from 168.2 to 66.1. Neither reading measures the power transmitted through the cover. The [T4 controlled chart](#t4--contrast-can-improve-while-the-chart-darkens) tests the same idea in a simpler setting.

Two other object studies show why it helps to identify the feature before choosing a reading.

- On the [frosted reading lamp](../../studies/reading_lamp/INVESTIGATION.md#why-keep-the-window-on-the-frosted-glass), the revised bulb’s window reflection gains separation from its flank, 3.24 → 6.91. Both patches darken. A short vertical comparison across the same window reverses sign, +2.56 → −1.68. Record where a reflection falls before treating a local difference as a change in gloss.
- On the [paper atlas](../../studies/atlas/INVESTIGATION.md#what-did-the-paper-treatment-change), enabling thin-wall scattering alone darkens a lit margin by 2.92 codes and brightens the shadow of a lifted edge by 1.68. Their difference shrinks from 20.45 to 15.85. A remote patch on the loupe changes by just 0.025. The effect belongs to this sheet and this light. Replacing the complete stock also changes the texture and relief.

The [independent readings](room.json) use the six original WebPs. The [meter](room.cjs) reads the published patches, plus the diagonal above, in display codes from 0 to 255. Translating each published target by up to two pixels in both directions preserves the sign of its change. These small shifts test placement only. The WebPs share display conversion and compression. Do not use these differences to calibrate the material coefficients.

### Controls for a new material

The [fourteen introductory comparisons](BENCH.md) use simpler fixtures. [Inspect their paired images and meters](../../../concepts/transport/index.html#view=table). Their job is to identify a mechanism worth testing. A result from a chart does not set the density of the harbour or the output of the signal.

| Earlier test | Mechanism to carry forward | Check it here |
| --- | --- | --- |
| Extinction, airlight, phase | Paths with the same direct survival can deliver different amounts of light to the eye. | T1 hull and ribbon, T3 fixed-extinction water |
| Clouds, condensation, dust | A cloud core, a spray plume and a resolved fleck need different controls. | T2 diffuse plane, T3 underwater tracer, T7 shutter |
| Absorption, transmission, frost, water | Separate internal loss, boundary reflections, image shift and blur. | T3 path cells, T4 strip, T6 liquid chart |
| Emission, bloom, fluorescence, afterglow | Source strength, nearby illumination, image spread and stored energy can vary independently. | T5 ivory, halo comparison and timing cells |

## T0 · What survived assembly?

[Case instructions](AGENT-GUIDE.md#t0--two-things-look-different-at-once) · [Harbour comparison](HARBOUR.md#common-baseline) · [Decisions](../LEDGER.md)

The [first harbour receipts](fittings.json) are a useful failure record. Dawn had ten parts including the seven components, with no port, frame or quay. Night added the port and frame. The first day file described a build with switches off and no image. Treat these as separate fittings. The coordinator observed glare across the stair at dawn and weak separation between the tower beams and sky at night. A direct morning-to-night subtraction would mix geometry, lighting, sample count and resolution.

The [group check](groups.cjs) reads the original undenoised EXRs and verifies each against the [host receipt](../expose.py). In each pixel and channel it subtracts the sum of all groups from Combined. It takes absolute values **before** the RGB weights and spatial mean. The average errors were 1.54 × 10⁻⁸ at dawn and 3.71 × 10⁻⁹ at night. This checks coverage of the rendered light. A wrongly named group could still sum correctly. A [light group](https://docs.blender.org/manual/en/4.5/render/layers/passes.html#light-groups) includes the paths from its sources through the rest of the scene.

The [first complete day exposure](assemblies.json), 960 × 540 at 28 samples, had zero RGB contribution in every pixel of Star, Pilot, Cabin, Buoys, Beam, Near and Far. The Natural group accounts for the image to a weighted mean absolute residual of 4.55 × 10⁻¹⁰. The revised night rig introduced the Watch circuit and an extra lamp on the pilot feed. The coordinator distinguished the amber and blue beams in this revision. Both the moon and the local lights changed. A comparison between revisions cannot isolate the cause. The [interactive preview](../bench/layers.cjs) uses a separate display check. With all eight groups present, the revised night preview differed from its original image by 0.39 codes on average on a 0–255 scale. The following test asks how much of that accuracy survives a change of state.

### Can a preview predict an actual switch-off?

In [two night exposures](switches.json) the 17 source file hashes, camera, moon, seed, 28 samples, 896 × 504 frame and render settings matched. All eight local groups were on in one and exactly zero in every channel of the other. The [raw check](switches.cjs) compares the Natural pass of the lit exposure with Combined from the unlit exposure. The [coordinator’s print check](../bench/validate-mix.cjs) compares the interactive all-off preview with the separately rendered unlit print. Both use the same seven rectangles.

| Region | Lit Y | Unlit Y | Natural in lit frame | Mean absolute difference in Y, Natural vs unlit | Mean / 95th percentile of absolute display error, in codes |
| --- | ---: | ---: | ---: | ---: | ---: |
| Whole frame | 0.08558 | 0.04836 | 0.04790 | 0.00957 | 2.25 / 8 |
| Instrument panel | 0.42964 | 0.03360 | 0.03374 | 0.00609 | 2.41 / 8 |
| Ferry cabin | 0.19215 | 0.05037 | 0.04890 | 0.01781 | 4.87 / 17 |
| Water | 0.05916 | 0.03211 | 0.03121 | 0.01203 | 4.01 / 13 |
| Clear sky | 0.02665 | 0.02665 | 0.02664 | 0.00111 | 0.71 / 2 |

The frame means of Natural and unlit differ by less than 1%, but the mean of the absolute pixel errors is about 20% of unlit mean Y. Positive and negative errors cancel in the first statistic. In the print, discrepancies concentrate more around the cabin and water than the clear sky. Use the switches to locate important sources. Check a separate render before judging a fine edge or a faint reflection. Changing the set of sources can change path sampling even at a fixed seed. The test includes rendering variation and, for the print, denoising and display processing. It cannot apportion the error among them.

### Does the new watch light stay off by day?

The [landscaped harbour](harbour.json) adds the gardens, high windows and a marked stair. In its 1024 × 576 day frame, all eight local switches were off and every local group sample was zero, including Watch. Natural accounts for the frame to a mean weighted absolute channel error of 4.22 × 10⁻¹⁰ at 36 samples. This is a separate check from the seven-circuit result. The host’s [source receipts](../expose.py) distinguish the revisions. The `sourceSet` digest compares sorted path and hash pairs across exposures.

### Does the jewel still reach the scale through the shell?

The [isolated study](../signal/README.md) identified two plain ivory patches. In the fitted image, [tracing the near glass wall](transfer.py) under a smooth-sphere approximation predicts that the original bare camera rays miss the intended centres by 0.97 and 1.53 mm. The check solves for a new ray to each mark with [Snell’s law](https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) at both boundaries. It uses radii 398 and 382 mm and index 1.52. With index one, the calculation must return the bare sightline.

| Fitting | Source of blue measurement | Near, −174 mm | Far, −224 mm | Near / far |
| --- | --- | ---: | ---: | ---: |
| No shell, dawn, 576² crop | Difference of matched on and off Combined images | 0.2079 | 0.1018 | 2.04 |
| Shell, dawn, 800 × 450 | Star group alone, 14 and 14 pixels | 0.2064 | 0.0996 | 2.07 |
| Shell and frame, night, 832 × 468 | Star group alone, 15 and 16 pixels | 0.2018 | 0.1013 | 1.99 |
| [First complete dawn](assemblies.json), 960 × 540 | Star group alone, 20 pixels per patch | 0.2003 | 0.1111 | 1.80 |
| Revised night, 896 × 504 | Star group alone, 17 and 18 pixels | 0.2026 | 0.1023 | 1.98 |
| [Landscaped dawn](harbour.json), 1024 × 576 | Star group alone, 24 and 22 pixels | 0.2113 | 0.1003 | 2.11 |
| [Landscaped night](harbour.json), 1024 × 576 | Star group alone, 24 and 22 pixels | 0.2059 | 0.0992 | 2.07 |

For the inlet the predicted centres from the top left are (0.173784, 0.329882) and (0.159188, 0.329006). Circular masks have radius 0.26% of full width. At radii of 0.19% and 0.32%, the nearer region remains stronger in each lit assembly listed above. A sky patch centred at (0.48, 0.065) stays below 5 × 10⁻⁹ in mean Star blue across the three radii. See [the underlying counts](fittings.json).

**Conclusion.** The near-to-far pattern survives in the fitted **image**. These measurements do not identify a percentage loss through the glass. The two methods, lights and views differ. The analytic shell omits roughness, mesh interpolation, frame occlusion and secondary paths. A controlled film × star comparison and a local irradiance probe would separate illumination of the ivory from visibility through the shell.

### What else moves when the locker gets sunlight?

The coordinator’s [sightline sweep and blocker test](../bench/paths.py) found 26 open centre rays inside the isolated locker at 25°. In the assembled model the water tower geometry blocked all 26. At 22.5° the 31 locally open centre rays also clear the external geometry. This is the reason to keep the isolated and integrated bearings separate.

| Dawn at elevation 8.2° | Ideal flat-water reflection, X and Y in m | Normalised image position | Closest cloud radius on eye / mirrored centre ray |
| --- | --- | --- | --- |
| 25° bench | (4.810, 6.915) | (0.9153, 0.7707) | 1.511 / 1.493 |
| 22.5° harbour | (4.355, 7.114) | (0.8689, 0.7659) | 1.064 / 1.056 |

The mirror construction predicts a shift of **74.3 px left and 4.3 px up** at 1600 × 900. This estimates where to check the stair. It does not locate a glint on moving waves.

The same bearing change affects the marine layer. For a collimated key on the mid-hull ray the [phase calculation](transfer.py) gives weights of 5.83 and 4.31 times isotropic at 25° for g = 0.68 and 0.87. At 22.5° the weights become 6.70 and 5.57. The narrower lobe still gives the smaller value here, but the reduction shrinks from about 26% to 17%. Toward the third lamp at g = 0.87 the weight instead rises from 28.15 to 33.23 across bearings. These are angular factors for the relevant banks, conditional on illumination. They omit occlusion, other banks, multiple scattering and sky fill.

The [25° cone test](../sky/verify.py) clears the whole disc. At 22.5° the centre rays still clear every ellipsoid, but the 22.2° ray is only 0.297° away from the centre, within the 0.325° angular radius. Its closest radii in [Billow 12](../sky/module.py) are 0.978 and 0.969. Both enter the possible cloud volume, where a radius of one denotes the boundary. The textured density can still be zero there. This is a counterexample to **geometric clearance of the entire disc**. A change in illumination requires a separate measurement at this bearing.

## T1 · Why the ferry and the ribbon can both stand out

[Case instructions](AGENT-GUIDE.md#t1--the-ferry-disappears-in-front-of-a-bright-ribbon) · [Harbour comparison](HARBOUR.md#t1--breaks-in-the-sea-smoke) · [Session report](../air/report.json)

[High drift](../air/plates/control.webp) · [Phase only](../air/plates/angle.webp) · [Height only](../air/plates/height.webp) · [Low drift and new phase](../air/plates/field.webp) · [Meter readings](../air/measurements.json)

The chosen mid-hull ray has optical depth 0.07659 and direct survival 92.63% at either height. At the higher drift, changing the phase parameter from 0.68 to 0.87 alone raises the dark-hull contrast from 0.417 to 0.517 while the ribbon Y rises from 0.550 to 1.125. Lowering that drift at 0.87 takes the readings to 0.525 and 1.046. A narrower forward lobe can reduce the veil in one direction while adding light in another. See the [angular calculation](../air/OPTICS.md) and [phase conventions](https://www.pbr-book.org/4ed/Volume_Scattering/Phase_Functions). The [harbour survey](HARBOUR.md#t1--breaks-in-the-sea-smoke) shows why the equality at this one ray cannot be generalised across the hull.

The fourth cell, lowering the drift while keeping the original phase, separates the two tasks. Hull contrast changes by +0.100 with phase at the higher drift and +0.105 at the lower one. Cabin window contrast changes by +0.169 with height at the original phase and +0.135 at the narrower phase. The most useful first adjustment depends on which part is hidden. To recover the hull, test phase. To recover the cabin, test height. The difference between the two phase effects on the hull is only 0.006 at this seed. No repeatability claim follows from it.

The [no-air control](../air/plates/clear.webp) makes one distinction clear. Both estimators put the last stripe near 0.815 without marine haze and below 0.190 in the field. The narrower question of whether the revised mist improved that stripe over the original mist is less secure. Its signed contrast changes from 0.251 to 0.173 using the median of blocks, yet from 0.182 to 0.190 with whole-window means. The few sampled rows cannot support a firm direction from that pair alone. A phase parameter by itself also cannot identify the droplet population. [Jendersie and d’Eon](https://research.nvidia.com/labs/rtr/approximate-mie/) describe the extra angular structure of scattering by particles.

At night, turning on the [isolated spotlight](../air/plates/beam.webp) raises the 33 × 9 px shaft reading from 0.00756 to 0.01172. The [comparison strip](../air/plates/unlit.webp) above it stays near 0.00560. The block estimate gives a 55% increase. Whole-window means give 46%. Both support a local response to the added light. Only that warm spot is off in the `unlit` case. The real gate projects a blue-white beam from a different position. Its axis crosses 12.70 m of the bank’s geometric support, which by itself cannot predict brightness.

## T2 · Where the cloud sends the light

[Case instructions](AGENT-GUIDE.md#t2--the-cloud-looks-bright-but-the-sea-goes-dark) · [Harbour comparison](HARBOUR.md#t2--the-cloud-edge-and-the-solar-disc) · [Session report](../sky/report.json)

[Single scattering](../sky/plates/single.webp) · [More paths](../sky/plates/open.webp) · [Extra billow](../sky/plates/closed.webp) · [No sun shadows](../sky/plates/unshadowed.webp) · [Settings](../sky/README.md)

With the cloud fixed, raising the Cycles volume limit from zero to four raises core Y from 0.505 to 0.931 and lower lip Y from 0.887 to 1.180. The lip-to-core ratio falls from 1.76 to 1.27. Additional paths fill the dark interior disproportionately. Removing sun shadows at the lower path limit takes the core to 2.047. That is a diagnostic of occlusion, a different intervention from increasing scattering depth.

The pair took 14.02 and 17.54 seconds excluding the queue. One 48-sample trial per condition cannot establish a typical cost. Adding one billow at fixed path depth raises the sky-facing opening from 0.291 to 0.858. The [equation of transfer](https://www.pbr-book.org/4ed/Light_Transport_II_Volume_Rendering/The_Equation_of_Transfer) explains how extra light scattered into the camera can accompany less direct sunlight at the surface.

The [host placement crop](../sky/plates/context.webp) was made against an earlier version of the harbour sky. Its [source hashes](../sky/measurements.json) identify that fitting. The host’s `vault.py` has since changed. The crop can document placement at 22.5° but cannot verify the current look.

The sky test omits the visible solar disc and aureole. A cloud across the actual bright disc could change the camera result. The [open](../sky/plates/meter-open.webp) and [closed](../sky/plates/meter-closed.webp) meter cases resolve that ambiguity. A white diffuse plane replaces the water, with a black world and no indirect bounces. In a 4 × 4 m patch at the calculated glint site, Y falls from **0.15837 to 0.00829** when the billow closes the gap. That is a 94.8% reduction. At the first buoy it falls 94.0%, while the western check stays at 0.01184. The [ledger](../sky/measurements.json) gives the patch bounds. This is the 25° fixture. Comparing the direction of change across the two rigs is meaningful. Dividing the sky brightness by the plane reading would mix different observables.

## T3 · What the colour of the shelf can tell us

[Case instructions](AGENT-GUIDE.md#t3--a-submerged-edge-is-missing) · [Harbour comparison](HARBOUR.md#t3--counting-four-submerged-steps) · [Session report](../water/report.json)

[Clear](../water/plates/control.webp) · [Harbour](../water/plates/field.webp) · [Length cells](../water/plates/paths.webp) · [Measurements](../water/measurements.json) · [Method](../water/METHOD.md)

The strongest absorption result comes from a black-surround fixture with no reflective boundary. At 3 m, the 450 nm proxy retained 100% in the open control, 97.27% in pure water and 27.98% after adding dissolved colour. This verifies the exponential model for those inputs. The pure-water sample uses [Pope and Fry, Table 3](https://indico.nikhef.nl/event/5120/contributions/20059/attachments/7839/10911/PopeFry_AppOpt_1997.pdf#page=9). The other case adds [a Berau river-mouth estimate](https://ris.utwente.nl/ws/portalfiles/portal/313350827/wiwin.pdf#page=54). [Twardowski et al.](https://misclab.umeoce.maine.edu/documents/Twardowskietal2004.pdf) show that the fitted slope depends on wavelength range. Three sampled values are inadequate for predicting an arbitrary spectrum.

**Does the chart result carry to a stair?** In [pure water](../water/plates/pure.webp) versus [added dissolved colour](../water/plates/mouth.webp) the [runner](../water/run.py) holds molecular scattering, a flat interface and isotropic phase fixed. First-tread contrast falls from 0.169 to 0.157. Fourth-tread contrast falls from 0.108 to 0.043, a 60.4% loss. At the same time the near rectangle loses 6.4% of Y and the channel just 1.5%. The edge is more sensitive than either broad average in this fixture. Those windows contain different mixtures of bottom and reflected light. The experiment adds dissolved absorption alone and omits the sediment and biology of the real estuary.

The [loss-only](../water/plates/loss.webp) and [scattering](../water/plates/still.webp) controls keep total extinction fixed. Replacing some absorption with scattering raises channel Y from 0.1508 to 0.1719. On the fourth step, stone-to-edge contrast rises from 0.0208 to 0.0593. On the first it changes little, from 0.1429 to 0.1402. Scattering can therefore recover some contrast in this setup, even though the direct path retains the same fraction. This does not establish a general visibility benefit.

On the [still surface](../water/plates/still.webp), a single sample at each tread gives an uneven sequence of 0.093, 0.057, 0.135 and 0.073. Averaging the stone and edge readings over 13 selected tile centres on each tread gives 0.140, 0.100, 0.061 and 0.059. The corresponding clear readings are 0.191, 0.180, 0.175 and 0.200. The strongest conclusion is the loss by the third step. The small ordering difference between steps three and four deserves a repeat. These are different surface sites in one render, not independent samples of rendering uncertainty.

In the actual shelf rectangle, the clear and field readings change from (0.1851, 0.1684, 0.1818) to (0.1224, 0.1626, 0.1865). Those pixels also include sky reflection, redistributed light, moving surface normals and bottom return. The field coefficients were chosen for the scene. The straight shadow approximation at dawn travels about 7.01 times the depth in water versus 1.49 times for an ideal refracted incident ray. Fitting a material coefficient to the shelf pixels would conflate those paths.

After [0.47 s of wave motion](../water/plates/drift.webp), the near patch Y falls from 0.1558 to 0.1450, or 6.9%, while the channel patch rises 0.7%. In the wider [comparison window](../water/measure.cjs) the median absolute pixel difference is 0.0209 and the 90th percentile is 0.0602. Surface motion and the fine normal texture change together. Keep the wave time fixed when comparing water chemistry and sample several times when judging legibility.

In the [quiet](../water/plates/quiet.webp) and [aerated](../water/plates/spring.webp) spring pair, the impact waves stay fixed. Adding only the underwater tracer raises Y over its anchor from 0.1633 to 0.2144 (+31.3%). A second patch nearby changes from 0.1391 to 0.1373 (−1.3%). The net change between patches is +0.0528 in Y. This supports a local contribution from below the surface with no airborne spray or cascade. In the full harbour the air, surface and submerged plume can all brighten the same patch. Use a separate switch for each. The model uses six volumes with an added scattering coefficient. In a [three-dimensional study of actual bubble-cloud optics](https://pubmed.ncbi.nlm.nih.gov/19582089/), Piskozub and colleagues varied bubble concentration, distribution, cloud geometry and surrounding water. That work supports checking the shape and location of the return. The 31.3% result belongs to this rendered tracer.

In the separate [focusing fixture](../water/plates/focus.webp), shifting a sinusoidal crest 87.5 mm moved the pattern by 40 pixels as predicted on the 1.4 m, 640-pixel gate. However, the flat strip averaged Y 0.0095 versus about 0.373 on the two wavy strips. The [repeat at 12° from vertical](../water/plates/tilt.webp) reproduced the 40-pixel displacement. The flat strip recovered to 0.3706. The wavy strips now measured 0.3431 and 0.3433, about 7.4% below the flat value. The shift is reproducible in both cases. The energy comparison remains unresolved. This single-interface fixture omits coloured water and cannot validate the amplitude of the harbour’s [separate concentration maps](HARBOUR.md#t3--counting-four-submerged-steps).

## T4 · Contrast can improve while the chart darkens

[Case instructions](AGENT-GUIDE.md#t4--glare-hides-the-compass-points) · [Harbour comparison](HARBOUR.md#t4--edge-reflections-and-the-scale) · [Session report](../glass/report.json)

[Plain shell](../glass/plates/control.webp) · [Treated shell](../glass/plates/field.webp) · [Masks](../glass/measure.cjs) · [Report](../glass/report.json)

The bright and dark chart readings under the strip fell from 3.141 and 1.064 to 2.854 and 0.710. The darker area lost a larger fraction of its signal, so `(bright − dark)/(bright + dark)` rose from 0.494 to 0.602. Over the whole chart the gain was smaller, 0.919 to 0.941. Cutting the outer rim alone left both central metrics unchanged at the precision inspected. The [cut](../glass/plates/cut.webp) and [film](../glass/plates/film.webp) controls attribute the frontal gain to the 99.64 nm film. Adding the 15 beads at the edge left central contrast unchanged to three decimals. The 24 cuts do change the rim, where 24.2% of pixels moved by more than 0.1 in absolute Y.

**How representative is an average glint?** An [independent projection](rim.cjs) selected rays passing 310–380 mm from the globe centre and compared the plain shell with the cut shell. In [44,251 pixels](rim.json) the mean absolute Y difference was 0.766, the median 0.0174 and the 95th percentile 0.614. The 20 largest differences accounted for **75.7% of the sum**. Excluding them in a sensitivity check reduced the mean to 0.186. Keep the original result. A second seed helps distinguish stable highlights from rare sampled paths. [Buisine, Delepoulle and Renaud](https://diglib.eg.org/server/api/core/bitstreams/667856b1-32c6-4cd6-a288-1b246e526ae1/content#page=1) discuss the sensitivity of per-pixel averages to unusual light paths. The sensitivity check here operates across completed pixels. It cannot identify which paths caused the extremes.

The same film change at a [35° orbit without film](../glass/plates/angle-bare.webp) and [with film](../glass/plates/angle-field.webp) raises strip contrast from 0.498 to 0.607. The strip mask contains 621 dark pixels and only 37 bright pixels. Retain the direction as evidence from a second view, but repeat the small bright sample before claiming the exact gain is angle-independent. Some outer ticks split despite the gain in central contrast.

On a smooth radius of 398 mm, the 135 mm central test area subtends local incidence angles of at most about 19.8° by the impact parameter. A 35° camera move can change which reflection crosses that chart while leaving the centre close to normal incidence. [Thin-film interference](https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings/) concerns a particular angle and wavelength. A chart contrast ratio is a different measurement.

The [dry](../glass/plates/edge-dry.webp) and [wet](../glass/plates/edge-wet.webp) close views separate a striking local glint from a change across the chart. In the [bead windows](../glass/measurements.json), 16.85% of pixels changed by more than 0.1 in absolute Y. Only 0.51% did so in the surround. The median near the beads was 0.00088, the 95th percentile 0.354 and the mean 0.285. This skew makes the mean a poor description of a typical pixel. The windows include background and the pixels are spatially related.

The largest bead is better read as a passing splash. Its [mesh volume and slope](../glass/NOTES.md) imply 8.64 mN of downslope weight. The simple retention estimate at shape factor one reaches just 2.09 mN even with the largest possible difference of contact-angle cosines. This is a scale check using [water surface tension](https://iapws.org/public/documents/CH-L9/Surf-H2O-2014.pdf#page=4). The [contact-line model](https://pubmed.ncbi.nlm.nih.gov/40314311/) and assumed shape factor limit predictions of sliding on real glass.

## T5 · Three meanings of glow

[Case instructions](AGENT-GUIDE.md#t5--the-star-shines-but-the-scale-appears-unlit) · [Harbour comparison](HARBOUR.md#t5--blue-facets-and-the-fitted-signal) · [Session report](../signal/report.json)

[Unlit](../signal/plates/control.webp) · [Lit](../signal/plates/field.webp) · [Narrow bloom](../signal/plates/bloom-fine.webp) · [Wide bloom](../signal/plates/bloom-wide.webp) · [Measurements](../signal/measurements.json)

**Illumination.** All 469 sampled ivory pixels gained blue in the shell-free dawn pair. The two empty sky means stayed fixed. The 2.04 near-to-far ratio is close to 2.15 for the [flat rear face alone](../signal/README.md#why-leave-a-gap). The full render includes the other facets, shadows and indirect paths.

**Image spread.** Both bloom prints use the same rendered input. Increasing strength from 0.19 to 0.94 raised the number of sky pixels gaining at least five display codes from 977 to 14,847. Near blue before compositing remained 0.4779.

**After switch-off.** In [four isolated cells](../signal/timing.py), the prompt source reaches zero at the first 1 ms sample. The stored side retains 99.70%, 49.71% and 6.18% of its initial blue emission at 1 ms, 5 s and 60 s. The masked side emits zero. These are ratios of emitter-pass sums. The [model](../signal/clock.py) gives 6.21% at 60 s with 80% weight on the fast term. Giving the terms equal weights instead yields 15.53% with the same time constants.

[Wu et al., Fig. 8](https://www.mdpi.com/2079-4991/13/17/2457) report specific phosphor lifetimes under 365 nm excitation. Their caption and text give different charge times, two and five minutes. The weights, RGB response and excitation mask here are illustrative. No visibility duration follows. For an actual material trial measure the empty shell and the instrument background as well as transmitted excitation. [SCHOTT TIE-36, §§5–7](https://media.schott.com/api/public/content/b3353bba1dcd4cce803083fe20d504f2?v=76562838#page=11) discusses weak fluorescence near detector limits.

## T6 · Colour, blur and the reading line

[Case instructions](AGENT-GUIDE.md#t6--the-colour-is-clear-but-the-level-is-ambiguous) · [Harbour comparison](HARBOUR.md#t6--reading-the-aqua-column-from-the-side) · [Session report](../fluids/report.json)

[Undyed](../fluids/plates/control.webp) · [Dyed](../fluids/plates/field.webp) · [Normal chart](../fluids/plates/square.webp) · [45° chart](../fluids/plates/slant.webp) · [Interfaces](../fluids/OPTICS.md)

Both levels survive dye removal in the close crop. With dye, the oil patch loses 94.9% of blue and the aqua patch 96.9% of red, with Y values 0.2864 and 0.2877. The dyes distinguish the columns by hue. With geometry and dawn light fixed, changing from [pilot off](../fluids/plates/off.webp) to [pilot on](../fluids/plates/field.webp) lifts the oil and aqua readings by factors of 11.3 and 10.0. The scale stays at 0.156 to three decimals. The evidence supports a backlight for the columns, with little measured spill onto that scale. The tubes have different widths. The [reference mineral oil index](https://tsapps.nist.gov/srmext/certificates/archives/1922.pdf#page=2) does not establish hydraulic oil colour.

**Which part is the level?** With the centres fixed, [flattening the two menisci](../fluids/plates/flat.webp) raises the upper rim readings from 0.336 to 0.517 and 0.439 to 0.620. The bulk samples change by at most 0.00001 at reported precision. Removing [six oil pockets](../fluids/plates/solid.webp) raises the largest bubble location from 0.156 to 0.281, with similarly little change in the remote oil patch. Follow the line across the full tube before identifying a local dark mark as the liquid surface.

The [left-hand view](../fluids/plates/angle.webp) exposes the backlight beside the aqua tube. Aqua Y falls from 0.288 to 0.018 while oil falls from 0.286 to 0.135. The scale changes only from 0.156 to 0.153. Direction matters enough here that a change in dye would be premature. A curved reflector at fixed source power is a useful next control. In the complete harbour the pilot circuit also drives the work lamp. A change there cannot be attributed to the backlight alone.

**Can we find the level at the original size?** These are 150 × 190 crops from the 1600 × 900 isolated view. The tick marks on the middle scale are much harder to follow at night. Scale Y changes from 0.349 by day to 0.047 at night, while both columns brighten. A level edge and a scale reading are different tasks.

| [Day](../fluids/plates/native-day.webp) | [Dawn](../fluids/plates/native.webp) | [Night](../fluids/plates/native-night.webp) |
| --- | --- | --- |
| ![Brown oil and dark blue water](../fluids/plates/native-day.webp) | ![Pilot behind both liquids and two bright menisci](../fluids/plates/native.webp) | ![Lit columns with faint graduations](../fluids/plates/native-night.webp) |

A [strip test](levels.cjs) uses five columns about X = 110 and 67, omitting the scale, labels and pointers. For each candidate boundary Y = 62…137 from the top it compares two adjacent four-row means, scoring `|above − below|/(above + below)`. The strongest raw luminance changes occur at rows **76 and 108** in all three moods. The [projected centre heights](../fluids/measurements.json) are 76.89 and 108.42. These rows are image coordinates. They cannot establish a calibrated height in millimetres.

There is a useful failure. Using weighted WebP codes, the upper edge of the aqua tube wins at row 62 at dawn and night. Including the fittings also defeats the raw detector. Moving the first eligible row to 70 after observing this failure recovers 76 and 108 on the prints. With central strips three, five and seven pixels wide and two to six rows on each side, the guarded print results stay fixed. Raw daytime aqua ranges from 107 to 108. See the [complete comparison](levels.json). The guard was chosen on this image. A future test should project the cap mask from geometry before measuring an unseen view.

The independent flat chart fixes both thicknesses at 50 mm. The face-on dyed/clear ratios agree with the single-pass inputs to within 0.00053 per channel. At 45°, internal lengths become 57.04 and 58.98 mm. Measured line shifts are 22.58 and 18.68 mm. The path lengths differ despite equal thickness. Internal reflections can also alter a ratio to a clear reference, as in the [parallel slab analysis, Eq. 1.46](https://catalogimages.wiley.com/images/db/pdf/9781119506317.excerpt.pdf#page=27).

At normal incidence, frosting the rear face drops bar contrast from 1.000 to 0.556 while broad white Y falls only from 0.919 to 0.909. At 45° those contrasts are 0.994 and 0.024. These readings depend on the receiver, bar width and viewing direction. An integrating measurement would be needed for total transmitted flux.

## T7 · The shutter darkens more than dust

[Case instructions](AGENT-GUIDE.md#t7--a-bright-fleck-might-be-noise) · [Harbour comparison](HARBOUR.md#t7--fine-suspension-and-individual-fibres) · [Session report](../dust/report.json)

[Open](../dust/plates/field.webp) · [Closed](../dust/plates/closed.webp) · [Meter design](../dust/README.md) · [Survey](../dust/survey.py)

At 25°, raising the opaque shutter drops mean Y in the shaft from 0.01659 to 0.00157. The comparison strip above it changes from 0.00180 to 0.00160. That localises the effect of the opening. The [shutter controls](../dust/measure.py) separate three contributions. With neither volume nor lint, the opening adds 0.000002 to mean Y. With the fine volume alone, its effect increases by 0.014931. Adding modelled fibres on top changes the effect by another 0.000079. This assigns **99.46% of the shaft change to adding the volume first**. These are differences between renders in a specified order, including interactions. Individual fibres still matter for bright points.

For each [projected centre](../dust/witnesses.csv) the [study meter](../dust/measure.py) sums the change from adding lint inside a 2.25 px radius. It uses two open seeds, 173 and 881, and one closed seed, 173. The threshold is 0.025 summed ΔY, above the 99th percentile of 222 blank measurements (0.00277). A [second check](flecks.py) asks how many bright sites both recur and fall back below threshold with the shutter closed.

| Access to the 25° sun in the isolated model | Measured sites | Above threshold on both open seeds | Also at or below threshold when closed |
| --- | ---: | ---: | ---: |
| Sun centre | 26 | 21 | 18 |
| Rim sample only | 21 | 8 | 6 |
| Neither centre nor sampled rim | 186 | 23 | 0 |

Repeatability alone admits many sites without a sampled direct ray. The closed comparison helps distinguish a response to the aperture from steady light on a fibre. Four centre-ray sites, IDs 48, 93, 140 and 229, lie within 4.5 px of another measured site. Removing those potentially overlapping windows leaves 18 of 22 recurring and 16 of 22 also falling below threshold when closed. The [owner’s stricter 6 px exclusion](../dust/NOTES.md) leaves 14 of 19. At 4.5 px, the count of 16 becomes 17 at a 25% lower threshold and stays 16 at a 25% higher threshold. Only the open exposures have a repeat. These are counts of image windows on one fixed layout.

The isolated geometry survey counts 26 of 234 centres seeing the direct sun and 16 of those clearing every sampled rim direction. Twelve rim probes cannot integrate the solar disc. The host’s [finite-disc check](../bench/solar.py) sampled 197 directions per fleck. At 22.5°, 52 flecks cleared at least one direction, 31 saw the centre and 15 cleared all 197. At 25° none cleared the assembled harbour. For the revised bearing, 3,369 of 6,093 geometrically clear rays intersected a possible cloud envelope. Of the 26 centre-ray sites in the isolated test, all 26 have at least one path past the harbour geometry at 22.5° but just 11 clear all 197. The [angular sweep](sun.json) also contains a 22.6° trial. It still gives 52 flecks with some access but only 11 with full sampled access, even as the centre count rises to 33. More unobstructed centre rays need not mean more fully exposed flecks. The ray test bounds possible exposure. It cannot count photographed flecks.

[Lant et al., Table 8](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0265912#pone-0265912-t008) measured garment fragments lifted with tape. They give a size reference, without establishing an airborne concentration for this locker.

## Reproduce the independent checks

From the nested Studio directory, the first two commands use only the repository. The last needs the original uncompressed [host](../expose.py) receipts and EXRs in an external cache. Use a matching run directory for subsequent checks.

```powershell
python -B scenes/tide_gate/synthesis/transfer.py
node scenes/tide_gate/synthesis/track.cjs
$dir = 'D:/Constellate-render-cache/TideGate/joint/fitting'
node scenes/tide_gate/synthesis/groups.cjs "$dir/dawn.json" "$dir/day.json" "$dir/night.json"
```

For the first complete assemblies, pass `model-1/dawn.json`, `model-1/day.json` and `model-2/night.json` from the directory above `fitting`. For the night pair set `$dir` to the `model-2` directory and run `node scenes/tide_gate/synthesis/switches.cjs "$dir/night.json" "$dir/night-unlit.json" "$dir/layers/night-unlit.json"`. This reads the coordinator’s saved print comparison alongside both sets of raw light groups. [Transfer calculations](transfer.py) use the current component parameters. The [first fitting readings](fittings.json) preserve the original receipt digests and should remain historical if later sources change. [The case guide](AGENT-GUIDE.md) gives the comparison sequence for each experiment.

For the level test pass the original gauge proof directory to `node scenes/tide_gate/synthesis/levels.cjs`. It reads the three native EXRs and their saved WebPs using Studio’s Composer dependencies. For the rim test pass the directory containing the original glass `control` and `cut` receipts and raw EXRs to `node scenes/tide_gate/synthesis/rim.cjs`. For the solar survey, `python -B scenes/tide_gate/synthesis/flecks.py PATH_TO_SUN2_JSON` verifies and extracts the clear directions by fleck. The saved extraction retains the digest of the original survey. Run `python -B scenes/tide_gate/synthesis/flecks.py` without arguments to recompute the comparisons from that extraction, the [isolated meter](../dust/meter.json) and the site table.
