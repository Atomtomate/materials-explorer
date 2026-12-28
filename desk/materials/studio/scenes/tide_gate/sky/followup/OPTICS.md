# Which changes are optical?

[Inlet comparison](compare.html) · [Methods and bounds](METHOD.md) · [Replay](REPLAY.md) · [Machine-readable readings](measurements.json)

The controls below use the original `hatch-3` freeze except where **model 5** is named. Distances are in metres. EXR measurements are scene-linear. Pixel coordinates start at the upper left of a 1,024 × 576 frame.

## Why the crest was cut in two

Two adjacent upper billows, 29 and 30, had overlapping front and top faces. The box pair in the highest crest shares part of the plane y = 321 m, which projects near x = 887, row 41. Across the 42 volumes the [exact plane check](boundary.py) identifies 28 coincident face pairs on 23 object pairs. The [replacement shell](../tight.py) has 96 shared vertices, 50 outward faces and zero such contacts. It contains the entire ellipsoid. Moving the ten lobes for `ledge` preserves this result.

[Toggle only the envelope](compare.html#chord-spire-day-0-1827|chord-tight-day-0-1827). In this isolated transmission test the scattered paths see black. A white camera miss has weight one. The density prediction samples the underlying shader independently of either mesh. Across 6,144 pixels the mean absolute transmission error fell from 0.02588 to 0.00627.

| Aperture or control | Density prediction | Original boxes | Trimmed shells |
| --- | ---: | ---: | ---: |
| Clear sky | 1.0000 | 1.0000 | 1.0000 |
| Before the common face | 0.5582 | 0.5586 | 0.5597 |
| Across the common face | 0.4493 | 0.8170 | 0.4491 |
| In the line at rows 38–40 | 0.2111 | 0.5385 | 0.2086 |
| Just underneath | 0.1448 | 0.1440 | 0.1444 |
| Deeper in the crest | 0.0910 | 0.0911 | 0.0903 |

The localized excess transmission disappears when only the envelope changes. This is strong evidence for an intersection problem in this setup. The comparison cannot identify the precise implementation error inside the renderer. Finite pixel filtering, sampling and shader evaluation differences still affect agreement. The slight residuals include differences of both signs.

The enclosing distance summed over the camera's intersected volumes fell from 21.448 to 12.410 m per ray in the harbour border. Counting overlaps just once gives 14.756 to 9.457 m. Both statistics include misses and ignore nearer harbour surfaces. The daylight render interval fell from 128.455 to 48.761 s on this machine. On the [isolated dawn sky at 96 samples](compare.html#depth-spire-dawn-5-7319|depth-tight-dawn-5-7319), the same swap took 150.583 and 31.440 s, with a 0.012% difference in high-core Y. In the 96 × 64 transmission test the denser mesh was slower, 34.481 versus 27.807 s. The geometric saving does not guarantee a proportional time saving.

## Night stars and a second mark

[Matched model-5 night](compare.html#watch-spire-night-5-1827|watch-ledge-night-5-1827) · [Bare stars](compare.html#watch-clear-night-5-1827|watch-ledge-night-5-1827) · [Matched model-5 dawn](compare.html#watch-spire-dawn-5-1827|watch-ledge-dawn-5-1827)

The original whole picture and a matched border both reproduce the defect. Across x = 872…917, compare the median of row 39 with the mean of four nearby row medians. At night, masking 17 bright samples identified in a cloud-free render leaves a marked difference. The clear sky's brightest sample at (811, 2) stays at Y = 1.00115 in all four cases. The stars near (881, 36) and (908, 40) attenuate behind the cloud.

| Model-5 crop | Row deficit | Excluding stars | Longest masked run over 20% dark | Seconds |
| --- | ---: | ---: | ---: | ---: |
| Night, clouds hidden | 0.08% | 0.28% | 1 px | 9.99 |
| Night, original crests | 39.40% | 39.70% | 11 px | 98.84 |
| Night, trimmed shell only | 5.68% | 5.78% | 3 px | 29.86 |
| Night, staggered lobes | 7.69% | 11.71% | 3 px | 43.32 |
| Dawn, original crests | 22.09% | — | — | 92.75 |
| Dawn, staggered lobes | 0.20% | — | — | 34.66 |

The shorter line at **x = 951…957, row 58** survives the shell change. On the shifted bank it measures 38.1% dark over six linear pixels and 13.6% over seven print pixels relative to the dimmer row at ±2. The bare star field shows a slight rise instead. The [support test](fringe.py) excludes 41 of the 42 lobes for every direction across the entire seven-by-five pixel window. Only billow 36 can contribute direct extinction. The other nearest support stays at local radius 1.023 or greater. Although 85 of 875 sample rays also touch the empty shell of billow 35, those two shells have no coincident faces.

| Independent calculation | Row 56 | Row 58 | Row 60 |
| --- | ---: | ---: | ---: |
| Opacity, 512 steps at each pixel centre | 35.65% | 24.98% | 45.91% |
| Opacity, 25 subrays per pixel and 512 steps | 35.77% | 25.97% | 46.06% |
| Smoother density at the same centres | 47.49% | 52.52% | 64.29% |
| Single-scatter gain toward moon centre, sr⁻¹ | 0.00742 | 0.00466 | 0.01247 |

The short mark follows an actual depression in the field. This explains why the shell repair leaves a small notch. Its exact print contrast also depends on lighting, pixel sampling and denoising.

## The shadow survives sky fill

[Hold the hull and change the layout](compare.html#harbour-tight-day-5-1827|harbour-ledge-day-5-1827). The [first-scattering estimate](relay.py) samples 25 fixed directions per window. It integrates in 0.25 m Y increments and uses 96 points on each sunward chord. In the underside patch, x = 861…882 and y = 106…113, opacity stays at 94.34%. Daylight reaching the first interactions falls from 38.07% to 12.65%. Omitting just lobes 26 and 28 from the shadow calculation raises that value to 34.99%. At dawn, the same sightlines hold at 17.16% for both layouts. The upper rim receives 68.56% and 68.49% in daylight.

In the complete day render the underside falls from Y = 2.145 to 1.216, a 43.3% drop. The rim falls by 2.4% from 2.818 to 2.751. The resulting rim-to-underside ratio rises from 1.31 to 2.26. The full view includes the sky and higher scattering orders. The same geometry still looks softer and less blue in shadow than [the daytime painting](../../art/day.png).

There is a tradeoff at the brass. At 471 fixed mechanism pixels and 581 nearby reference pixels, the signed median luminance contrast falls from 0.687 in the 23-billow control to 0.565 in `ledge`. The new blue opening is dimmer than the previous white backdrop. It is the separation of silhouettes and the open space around the moving parts that favour the new arrangement. In the later nested arm view, the last five columns of metal clear 10% cloud by 3 px and 50% cloud by 7 px. The needle has 2.83 px to the 50% edge and some faint overlap. The lower orbital ornament still crosses the cloud at its edge.

The local contrast check pairs each metal sample with its valid four-pixel neighbours in the clear mask. Each pair is equally weighted. The 642 sample pairs are correlated. This local measure avoids interpreting bright specular strokes as uniformly dark metal.

| Original harbour | Median absolute contrast in linear Y, original → ledge | Median absolute printed difference out of 255, original → ledge |
| --- | ---: | ---: |
| Day | 0.688 → 0.556 | 63.3 → 57.1 |
| Dawn | 0.736 → 0.665 | 80.2 → 81.9 |
| Night | 0.430 → 0.287 | 33.4 → 18.8 |

Linear contrast here is the absolute difference divided by the sum in each pair. The displayed metric is the absolute difference in weighted RGB code values. Low night contrast on narrow brass elements is the principal visual cost on this freeze. The later nested arm has different geometry. The figures above do not transfer to its metal.

On the [western side](compare.html#west-base-day-5-1827|west-ledge-day-5-1827), one tuft crosses the planet's left limb behind the observatory. The chosen patch rises from Y = 0.401 to 1.369. The foreground signal window changes by 0.81 code values. On centre rays in the upper 144 rows, before any nearer harbour object intervenes, 84.25% of the projected planetary disc and 86.07% of the projected ring area retain cloud opacity below 10%. The separate eastern ring window from x = 616…771 and y = 14…80 is entirely clear.

## Four, five or eight volume bounces?

[Original bank, five to eight](compare.html#depth-base-dawn-5-7319|depth-base-dawn-8-7319) · [Ledge, five to eight](compare.html#depth-ledge-dawn-5-7319|depth-ledge-dawn-8-7319)

The dawn sky rig holds the camera, physical source, planetary sky, visible solar image, density, HG mean cosine 0.56, 96 samples, 17 total bounces, exposure, device and seed fixed within each comparison. The only change is the volume limit. The table averages seeds 1827 and 7319. The original core is at x = 799…828, y = 134…165. The staggered bank has its upper core at x = 864…887, y = 54…81 and a lower fold at x = 838…853, y = 77…90. Compare the rows within a bank. The two main core windows sample different material.

| Bank | Limit | Main core Y | Printed core, 0–255 | Lower fold Y | Sky beside opening Y | Mean s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | 4 | 1.12843 | 209.15 | — | 1.37340 | 19.67 |
| Original | 5 | 1.14641 | 209.80 | — | 1.37363 | 21.15 |
| Original | 8 | 1.16577 | 210.50 | — | 1.37384 | 21.31 |
| Ledge | 4 | 1.28502 | 214.15 | 1.33845 | 1.29556 | 34.84 |
| Ledge | 5 | 1.29456 | 214.40 | 1.37621 | 1.29556 | 27.34 |
| Ledge | 8 | 1.30220 | 214.58 | 1.42055 | 1.29556 | 31.13 |

In the original core, four to five gives 1.49–1.69% extra Y, then five to eight gives 1.64–1.73%. In the staggered bank, five to eight adds 0.58–0.60% at the crest and 3.18–3.26% in the fold. The latter is 1.09 code values on the print. In all six rows the centre of the opening averages Y = 26.42629. The adjacent sky gains less than 0.03% per step in the original bank and stays unchanged at the reported precision in the new one.

Keep **five** for the shared composition. Use **eight** when examining shadow fill closely. This small, repeatable difference remains unresolved by a judgment based on the opening alone. Neither two seeds nor a finite bounce limit can demonstrate convergence. The anomalously high four-bounce time on the shared machine illustrates why these timings cannot establish a speed advantage for five over four.

## Does the cloud intercept the dry beam?

At 22.5° the [original survey](admitted.py) admits 6,093 louvre rays over 52 fleck centres. Of those rays 3,369 cross the ellipsoid of billow 12. With the actual field, 32, 128 and 384 steps per chord all give unit ballistic transmission at each sampled direction. The highest signed value before the body clamp at 384 steps is −0.143. The shutter still determines whether any particular fleck is illuminated.

The following conservative bounds use peak density and the radial mask. They deliberately ignore holes in the noise field. The first three means integrate all directions of the physical disc before any metal occlusion.

| Original 23 billows | Mean transmission floor | Worst-ray floor |
| --- | ---: | ---: |
| Camera, entire 0.65° sun | 99.50% | 84.99% |
| Fixed water point, entire sun | 99.22% | 81.89% |
| Reflected eye, entire sun | 99.10% | 80.25% |
| Admitted 6,093 louvre rays | 86.53% | 37.35% |

Taking every possible origin within the locker prism and every ray of the physical disc lowers the guaranteed minimum to 29.57%. For `ledge`, [supporting planes](cone.py) exclude all nonzero density for this entire prism, both eyes, and the 4 × 4 m neighbourhood of the fixed water point. The minimum positive separation is 5.95 m at 22.5° and 6.30 m at 25°, even using a 0.35° angular radius that includes the visible rim. This leaves the **cloud** contribution to direct transmission at one. Solid objects, local haze and glass have their own effects.

An extra control billow would leave a mean factor of 0.263 over those louvre rays, with a range of 0.132 to 0.454. This is a density calculation. The meter and the complete harbour address different parts of the light path.

## What reaches a matte receiver?

[Compare a clear sky and the original bank](compare.html#meter-clear|meter-base) · [Add one billow over the break](compare.html#meter-base|meter-plug)

This 22.5° test has the frozen directional source, black world, a white plane at sea level and a raised white tile. It excludes the gate. The louvre-height tile is a proxy. The expected clear Y is 0.20951 from the source energy, colour, solar elevation and Lambertian response. Across the six windows the clear test agrees within 0.022%. The water patch is 0.5 m square around (4.333, 7.167, 0), within 6 cm of the central flat-mirror point. Each entry is relative to that window in the clear control.

| Receiver | Original field prediction | Original render | Ledge render | Original plus one |
| --- | ---: | ---: | ---: | ---: |
| Raised tile at (−1, −0.5, 1.02) | 100% | 100% | 100% | 26.98% |
| Water patch | 100% | 100% | 100% | 15.53% |
| (−3, 0, 0) | 99.99% | 99.99% | 100% | 28.12% |
| (−6, 0, 0) | 99.77% | 99.76% | 100% | 32.25% |
| (−10, 0, 0) | 94.93% | 94.77% | 100% | 55.99% |
| (−13, 5, 0) | 36.06% | 35.67% | 100% | 29.70% |

The maximum disagreement between the independent prediction and the original render is 0.39 percentage points. Near the opening, the direct-light cost of the extra billow is 84.47% at water level and 73.02% on the raised tile. This differs from the original 25° bench with its other light direction and receiver footprint. These are isolated transmission ratios. A wave need not reflect that particular portion of the sky into the eye.

## A bright edge can surround a much dimmer source

[Sky and visible disc](compare.html#depth-base-dawn-5-1827|depth-plug-dawn-5-1827) · [Behind the original gate](compare.html#harbour-base-dawn-5-1827|harbour-plug-dawn-5-1827)

The [extra billow](slot.py) sits at (165, 398, 63) with radii (23, 21, 17) m. These dawn comparisons use the same seed, 1827, and five volume bounces. The isolated sky uses 96 samples per pixel and the full harbour uses 36. Each line compares an open break with a filled one.

| Same image window | Linear Y | Change | Printed level out of 255 |
| --- | ---: | ---: | ---: |
| Sky alone, solar patch | 26.426 → 8.641 | −67.3% | 252.8 → 250.7 |
| Sky alone, next to the sun | 1.373 → 1.814 | +32.1% | 217.6 → 225.3 |
| Harbour, solar patch | 5.010 → 1.688 | −66.3% | 158.5 → 154.9 |
| Harbour, same adjacent patch | 0.1909 → 0.1901 | −0.4% | 112.0 → 111.7 |

The 11 × 11 solar patch spans x = 883…893 and y = 152…162. The adjacent 16 × 17 patch is x = 861…876 and y = 139…155. The first patch includes intensely bright paths compressed near white on the print. In the second patch a brightening visible in the bare sky almost vanishes behind the foreground. In the [earlier 25° exercise](../README.md) the **visible sun was absent**, and the camera saw the brightened cloud itself. Its 2.95-fold increase there and the solar patch's loss here describe different light paths. None is a direct meter on the sea.

## Three views of the original sun

![Original gate masks with a lower-rim enlargement](sightlines.svg)

The 361 grid contains 84,569 physical-disc directions. Their camera, fixed-point and flat-reflection masks have zero pairwise intersection on both tested grids. That is a sampling result. It cannot prove a zero-area intersection at arbitrarily small scales. The full metal assembly blocks all three central rays. The original cloud medium leaves every sampled ray open.

| Path | Uniform geometric share | Weighted share | Weighted share with gap filled |
| --- | ---: | ---: | ---: |
| Visible sun from the eye | 22.573% | 21.564% | 5.823% |
| Direct light at a fixed point | 0.350% | 0.338% | 0.035% |
| Ideal flat reflection | 0.315% | 0.326% | 0.036% |

The two visible paths use the soft painted solar profile. The horizontal point uses the vertical direction cosine within the physical disc. The percentage denominator is the full unobstructed source under each weighting. These fractions exclude indirect paths, the broad aureole, local mist and real waves. The [actual wave comparison](compare.html#ripple-base-dawn-5-1827|ripple-plug-dawn-5-1827) keeps the harbour's water shader and emitter settings fixed.

## What survives on real waves?

[Clear and cloudy at seed 1827](compare.html#ripple-clear-dawn-5-1827|ripple-base-dawn-5-1827) · [Repeat at seed 7319](compare.html#ripple-clear-dawn-5-7319|ripple-base-dawn-5-7319)

The bright streak lies above the ideal flat reflection in this view. The camera, finite sun, gate, lamps, waves, mist and other components remain installed. At 64 samples per pixel the hottest rays make the arithmetic mean unstable between seeds. With a clear sky, the mean in the flat-point window changes from 1.973 to 0.260 between seeds. Its median changes only from 0.194 to 0.190. The brightest five samples supply 87.2% of the first mean and 4.5% of the second.

| Clear air → original bank | Seed 1827 | Seed 7319 |
| --- | ---: | ---: |
| Change in streak glossy Y | +0.0327 (+0.069%) | +0.0296 (+0.072%) |
| Change in flat-point glossy Y | +0.0388 (+1.98%) | +0.0372 (+15.16%) |
| Change in channel glossy Y | +0.0841 (+1.54%) | +0.0831 (+1.72%) |
| Brighter channel tiles | 60 / 60 | 60 / 60 |
| Channel median combined Y | 0.394 → 0.501 | 0.396 → 0.504 |

This supports a brighter surrounding channel with the original bank and a nearly unchanged direct streak when the opening is clear. The paired absolute changes are more stable than the flat-point percentages. Glossy here combines the colour-weighted direct and indirect passes. These observations cannot isolate a particular light or establish a caustic gain.

[Replacing the original bank](compare.html#ripple-base-dawn-5-7319|ripple-ledge-dawn-5-7319) gives a channel median Y of 0.441 at both seeds. The mean glossy streak falls by 0.025% and 0.014%. Channel glossy Y falls by 0.0435 and 0.0416, remaining above the clear sky. The printed channel loses 4.1 and 4.4 code values on average. These are small, repeatable changes in the surrounding reflected light. The principal streak survives.

[Close the break at seed 1827](compare.html#ripple-base-dawn-5-1827|ripple-plug-dawn-5-1827) · [Repeat at seed 7319](compare.html#ripple-base-dawn-5-7319|ripple-plug-dawn-5-7319)

| Original bank → one extra cloud | Seed 1827 | Seed 7319 |
| --- | ---: | ---: |
| Glossy Y lost in the streak | 86.06% | 87.45% |
| Combined streak median Y | 0.933 → 0.523 | 0.951 → 0.508 |
| Near-white print area of streak | 68.3% → 11.8% | 64.7% → 5.5% |
| Mean printed level of streak | 243.1 → 218.9 | 242.4 → 199.6 |
| Glossy Y lost in the flat-point window | 87.34% | 11.21% |
| Median change across its nine glossy tiles | −0.02448 | −0.02462 |
| Channel median combined Y | 0.501 → 0.412 | 0.504 → 0.415 |

All 20 streak tiles and all 60 channel tiles lost glossy Y at both seeds. The near-white count requires each printed RGB channel to be at least 240. The flat-point arithmetic fraction still swings widely, even though its tile medians agree. Keep the break for the broad light on the ripples. Use the matte control to estimate the direct-light penalty independently. Neither the ratio on a particular bright pixel nor the brightness of the surrounding cloud gives that quantity.

## Transfer to the later nested arm

![Model 5 nested arm, three path masks and their shared water directions](transfer.svg)

**The earlier non-overlap is specific to the original arm.** The fixed receiver stays at (4.35525, 7.11450, 0) m. Each perfect reflection point moves with its incoming direction. The two sets of directions now overlap strongly, even though neither water path admits the exact centre of the sun. The camera does admit the centre.

The [separate replay](transfer.py) reproduces the SHA-locked `joint/model-5/sun.json` and its frozen `bench/sight.py`. The two isolated arms give 224 and 984 clear eye rays respectively, and 5 and 348 clear incident mirror rays, out of 997. The full assembly reproduces the latter pair. All 30,835 admitted locker directions from 52 origins clear the assembled model. The same 0.35° cloud separation test gives at least 5.95 m for both the frozen `spire` and the proposed `ledge`. There is no new rendering in this test.

| Full nested assembly | Directions in disc | Camera | Fixed point | Flat mirror | Both water paths | All three paths |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Golden spiral | 997 | 984 | 334 | 348 | 326 | 319 |
| 181 grid | 21,265 | 20,973 | 7,090 | 7,428 | 6,941 | 6,758 |
| 361 grid | 84,569 | 83,408 | 28,208 | 29,525 | 27,581 | 26,860 |

On the fine grid, 627 directions reach only the fixed point, 1,944 only the flat mirror and 54,417 neither. The overlap represents **97.78% of admitted fixed-point directions and 93.42% of admitted mirror directions**. Replacing the arm alone accounts for the change in these physical-disc counts. Beyond the physical radius, the rest of the assembly trims a further 205 samples of the camera's soft rim.

Weighting the water directions by vertical cosine gives 33.08% of unobstructed horizontal direct light. Weighting by the painted solar profile gives 99.13% at the eye and 34.56% in the ideal reflection. The return fan excludes every one of the 1,283,740 tested triangles once the open sea is removed. The unfiltered 997-ray replay agrees on every decision. These geometric shares precede wave slopes, glass transmission, scattering, the broad aureole and Fresnel weighting. The real-wave measurements above use the earlier gate. They cannot be applied to this revision as a predicted brightness.
