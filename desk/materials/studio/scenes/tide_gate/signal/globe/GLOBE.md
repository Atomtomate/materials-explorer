# Blue facets inside the Tide Gate globe

[Opt-in component](../prism.py) · [Raw readings](readings.json) · [Optical transfer at 365 nm](ULTRAVIOLET.md) · [Replay](REPLAY.md) · [First study](../README.md)

**For the original 135 mm envelope, choose Prism.** It keeps the bright ridges thin, exposes the blue heart and preserves about 95% of the original night spill. The [wider option](../size/README.md) tests how far to go beyond this size in the more detailed gimbal. Both leave the original builder untouched.

```python
from scenes.tide_gate.signal import prism
result = prism.build(scene, "field")
```

Select **one** builder. The original [module.build](../module.py) remains the default. The alternative calls it once internally, resets the cut of the same stone and leaves the other four objects and the rest of the scene alone. The field reads `tideMood` and `tideStar` at build time. Either `"control"` or a disabled switch leaves the stone in place with all six emission strengths at zero. Day always does this, even if the switch is set true. There is no helper lamp, persistence, screen glow or exposure change.

## Looking through the glass

The [day](../../art/day.png) and [night](../../art/night.png) paintings have strong blue diamond points and narrow bands of light. In the fitted original, the daylight tips merge with a blue-grey harbour. At night the pale heart connects to the bright ridges. I kept the outline’s eight tips, opened the valleys between them from 40 to 50 mm at the front and gave the centre another ring of blue cuts. The reverse still has 16 triangular faces, area 14,388.9 mm² and active strength 10. Its distance to the ivory remains 116 mm. The cut increases the stone from 128 to 160 faces.

![Two material and geometry controls at fixed exposure](cuts.png)

| Mood · seed 1827 | Mean B − R | Core B − R | Pale share | Face split | Half-width B − R |
| --- | ---: | ---: | ---: | ---: | ---: |
| Day, original | 93.5 | 122.9 | 0.69% | 57.9 | 95.3 |
| Day, prism | **109.0** | **166.2** | 0.90% | **70.4** | **110.3** |
| Dawn, original | 69.2 | 62.2 | 21.58% | 68.2 | 69.8 |
| Dawn, prism | **102.0** | **125.3** | 15.02% | **97.6** | **101.3** |
| Night, original | 78.4 | 66.5 | 20.41% | 76.5 | 79.0 |
| Night, prism | **113.3** | **128.3** | 14.43% | **102.2** | **112.0** |

At dawn and night **no pale pixels remain in the central disc**. In the original cut they occupied 32.0% and 30.5% of that disc. In the half-width check, all eight outer sectors show more blue at dawn and night. Daylight has two exceptions near the scale. The west and southwest means fall from 75.6 and 79.3 to 65.9 and 72.4. The gain is strongest at the core.

The numbers describe the display. They use 4,213 common interior pixels in the two stone silhouettes. B − R measures the blue excess in 8-bit codes. A pale pixel has **all** three channels at least 210. The face split is the difference of median weighted code values on the Ice and Deep cuts. Neither this split nor the pale fraction measures light delivered to the scale. The [recipe](REPLAY.md) gives the smaller display test and the eight outer sectors.

**Two useful counterexamples.** At noon, replacing only the front materials on the original mesh already gives a B − R of 113.1 and a face split of 71.0. This changes tint, transmission and roughness. The wider cut earns its place by increasing apparent area and separating the small centre, while the front materials account for most of the improved daytime blue.

At night, turning **all** emission down to 33% gives B − R of 112.6, almost the prism’s 113.3. But it leaves only .0662 and .0342 of Star blue on the ivory. The prism gives .1899 and .0958. Its central pale share is zero compared with 10.1% for the dimmed original. Use the [full dimming test](../plates/globe-night-dim-on-1.webp) and [daytime material control](../plates/globe-day-paint-day-1.webp) to compare.

## Did the ivory gain light?

| Other seven circuits on, jewel disabled | Original jewel active | Prism active |
| --- | --- | --- |
| ![Dawn without the jewel circuit](../plates/globe-dawn-old-off-1.webp) | ![Dawn with the original](../plates/globe-dawn-old-on-1.webp) | ![Dawn with the prism](../plates/globe-dawn-prism-on-1.webp) |
| ![Night without the jewel circuit](../plates/globe-night-old-off-1.webp) | ![Night with the original](../plates/globe-night-old-on-1.webp) | ![Night with the prism](../plates/globe-night-prism-on-1.webp) |

The independent prism controls are [dawn off](../plates/globe-dawn-prism-off-1.webp) and [night off](../plates/globe-night-prism-off-1.webp). The [two discs](../plates/globe-night-old-on-1-ink.webp) mark the receiver areas.

Each row below compares two **physical exposures** with only `tideStar` changed. The other seven circuits remain on at dawn and night. Subtract the off reading from the on reading in each region of the raw, undenoised Combined pass. Star is the separately sampled light group in the on image, with the same RGB units. The ivory marks are 174 and 224 mm left of centre, both 121 mm behind it. The exterior disc has 193 pixels outside the globe at (710.5, 105.5).

| Exposure | Inner increase | Inner Star | Outer increase | Outer Star | Exterior increase × 10⁶ |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dawn · original · 1827 | .20125 | .20174 | .10338 | .10330 | 2.7 |
| Dawn · prism · 1827 | .19169 | .19215 | .09561 | .09565 | 3.0 |
| Night · original · 1827 | .20040 | .20037 | .10022 | .10055 | 2.8 |
| Night · original · 7643 | .20207 | .20228 | .09945 | .09956 | 3.2 |
| Night · prism · 1827 | .18998 | .18993 | .09581 | .09578 | 3.1 |
| Night · prism · 7643 | .19098 | .19115 | .09402 | .09425 | 3.4 |

**All 303 ivory samples gained blue in each of these six pairs.** Averaging the two night differences, Prism retains 94.7% at the inner site and 95.1% at the outer. The effect of changing seed on the absolute off value at the inner original site is .0233. Paired subtraction cuts that change to .00167. The independent Star reading and the difference agree within .0005 throughout the two discs. These are region means. Two seeds test repeatability without establishing a confidence interval. The exterior change is tiny, measurable and consistent with weak secondary light.

**Will it show in the print?** For Prism at dawn the inner and outer marks gain 29.8 and 18.1 display levels of blue. At night the gains are 20.1 and 10.1 in the first seed, 19.5 and 10.1 in the second. The exterior mean changes by less than .02 of a blue code. At dawn the inner red mean **falls** by 2.1 display levels even as its raw Combined value rises by .0110. The denoised AgX print cannot give a reliable per-channel radiance difference.

In the 1024 × 576 model-3 day frame all eight artificial-light groups were zero in every channel. In the fitted daylight windows the six jewel strengths and the full Star pass are zero. The separate builder test also keeps the entire jewel dark when `tideStar` is deliberately true by day.

### Registration

| Site | Bare centre | Through both surfaces | Glass chord | Assigned pixels | Ink centre error | Mask overlap |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Inner | (355.333, 380.049) | (355.909, 380.025) | 16.675 mm | 153 | 0.031 px | 95.45% |
| Outer | (325.101, 379.039) | (326.020, 379.016) | 17.250 mm | 150 | 0.018 px | 95.42% |

![The measured reduction in raw light on placing two black discs on the ivory](registration.png)

Coordinates use the 2048 × 1152 inlet frame, measured from its upper left. Both masks come from tracing the rays back into the original measuring discs. The [packed samples](sites.json) include every pixel coordinate, the two blue readings, the Star blue value and the registration loss map. All admitted rays hit the ivory before any markings on it. A [smooth concentric sphere solved independently](sphere.cjs) agrees with both mesh centres within 0.004 px. Real optical blur is larger. The two 96-sided absorbing discs sit 50 µm proud of the scale in a separate physical exposure. Compare the predicted masks with the region losing more than half its scene-linear luminance.

The ink reduced Star blue in the 72- and 70-pixel cores by **more than 99.99%**. Combined blue dropped from .591 to .008 and .010. The remaining light includes reflections at the glass. With detection thresholds of 30%, 50% and 70% loss, the worst centroid shift was 0.062 px and the smallest intersection over union was 91.98%. This checks registration in these renders. It does not imply subpixel manufacturing accuracy.

### Which reflections belong to the star?

The [independent 1024 × 576 full inlet frames](provenance.json) separate the origins of the light. At night the pilot accounts for 85.0% of the red in the warm patch on the crescent and 89.8% in the upper hoop glint. The star supplies 0.63% and 0.006%, respectively. Geometry puts all 32 centre rays through the doubled glint region on the brass meridian. Of 112 through the warm patch, 75 meet plain ivory, 11 gilt and 26 enamel. Those paths can include an outer reflection before the nominal first hit.

The [absorbing-metal exposure](../plates/globe-night-old-on-1-metal.webp) replaces the gilt, brass and copper in five meshes by black diffuse material. It holds the illuminators, ivory, glass and geometry fixed.

| Night location | Measurement | Original | Black metal | Fraction retained |
| --- | --- | ---: | ---: | ---: |
| Near ivory, 153 pixels | Star blue | .20037 | .19967 | 99.65% |
| Far ivory, 150 pixels | Star blue | .10055 | .10033 | 99.78% |
| Gilt beside left point, 110 pixels | Star blue | .14875 | .00250 | 1.68% |
| Bright hoop glint, 32 pixels | Combined red | .19589 | .00730 | 3.73% |
| Warm patch, 112 pixels | Combined red | .86693 | .84628 | 97.62% |

The bright gilt stripe depends on metal reflection. Blue still reaches the two matte marks without those reflections. The tiny differences there include changed indirect light and sampling variation, so the percentages cannot isolate an exact multibounce path length.

![Four night exposures with the same moon and camera](lamps.png)

**The isolated circuit.** With [no lamps at night](../plates/globe-night-old-off-1-dark.webp), the warm patch records .1214 red and the hoop glint .0282. With the [star alone](../plates/globe-night-old-on-1-alone.webp), these rise only to .1273 and .0312. Both stay far below their all-lamps values.

| Only Star enabled versus no lamps | Combined blue increase | Star blue | Change in sampled Natural blue |
| --- | ---: | ---: | ---: |
| Inner | .209454 | .201187 | +.008267 |
| Outer | .117233 | .100240 | +.016993 |
| Exterior | −.000366 | .000003 | −.000369 |

The star’s contribution remains within .00083 of its reading with all lamps on. The physical difference by itself would overestimate the outer contribution by about 17%. The moon and sky were unchanged, but their sampled contribution moved. Subtracting the Star and Natural terms from each difference leaves under .000001 in every channel at all seven measured sites. Here only 143 of 153 inner pixels and 124 of 150 outer pixels increased in Combined blue. A matched seed alone cannot ensure identical samples after changing the emitting surfaces.

When **all eight circuits** are changed together, the [dawn shutdown](../plates/globe-dawn-old-off-1-dark.webp) gives .2723 and .2646 blue. Restoring the full [dawn field](../plates/globe-dawn-old-on-1.webp) gives .4378 and .3271. The inner difference .1655 contains .2017 Star, .0034 from the other lamps and −.0397 from the change in sampled Natural. At night the corresponding full-field changes are .2049 and .0918. These shutdowns are useful visual controls. The narrower paired switch tests above are better for quantifying the star itself.

**The warm patch survives without ivory.** Replacing only the scale’s matte surface by [zero reflectance](../plates/globe-night-old-on-1-slate.webp) drops Star blue to .0000016 and .0000003 at the two registered marks. The warm patch still records .724 red, **83.5%** of its original .867.

![Two geometrically possible images of the caged lamp compared with the light in the actual render](mirror.png)

Tracing the [two smooth reflection paths](reflection.py) independently explains this. Of 112 pixel centres in the warm patch, 63 return to the glowing surface of the caged reading lamp from the **outer** wall. Another path through the glass and back off its **inner** surface reaches that lamp at 85 centres. There are 47 in common, so 101 have at least one route. In the 1024 px full view it is 25 of 26.

In the wider 42 × 44 pixel region shown above, mean red on the black-ivory exposure is .043 where neither route reaches the lamp. It is .387 on outer-only routes, .646 on inner-only routes and .880 where both succeed. The independent lower-resolution Pilot pass gives .058, .473, .565 and .912 in the corresponding classes. These [measurements](mirror.json) show where the reflected lamp appears. A centre ray carries no sampling weight here. Roughness, filtering and other paths keep the two reflections from being separable by simple subtraction.

## Fit and clearance

The two wire tips end at **(0, 0, ±373) mm** in the actual housing. In either axial direction the next three intersections are the hollow glass at 382 mm, the outer glass at 398 mm and the brass collar at 400 mm. There is a 9 mm air gap, a 16 mm wall and a further 2 mm air gap. The lower collar hides the lower tip. The ray to the upper tip crosses the bare crown at 64° and reaches the gilt. **Neither tip makes mechanical contact.** The matching [internal retainer and outer seat](../../retainers.py) belong to the coordinating assembly. Neither the frozen third fitting nor the model-4 preview used that later part. Both opt-ins keep the agreed 373 mm limit. The later [model-7c inspection](../size/installed.json) records the first socket surface at 373.05 mm on both axes with zero mesh overlaps against the wires, glass and mounts. Extending a wire straight to the collar would cross the glass.

In 163,289 centre rays within the projected 382 mm inner radius, the original jewel occupies 5,112 and the alternative occupies 6,288, a 23.0% increase. Rays that reach the back wall through the fitted frame and mechanism fall from 116,801 to 115,631, or 71.53% to 70.81%. Count every intercepted path, including a transparent jewel hit, as occupied. This tests geometric clearance up to the back wall. It excludes reflection paths and any estimate of total transparency. The earlier 78.6% used the interior alone and a different raster.

## Conditions and limits

The frozen revision was `joint/hatch-3/code` with `expose.py` SHA-256 `66c21da05e1afc6fd57f7bb3914d376e8df2322c6db0b1e735a39bc96d1695b8`. The [lock](lock.json) covers all 18 participating files plus the device helper. The comparison used the 24-cut glazed globe with 15 droplets, the polar mounts, the rest of the 230-object harbour and its original air. There is no additional elevated mist layer. The optical survey traces just the nearby hardware.

Blender 5.2.6 LTS, Cycles CUDA on the NVIDIA GeForce GTX 980 Ti (Display), 36 fixed samples per pixel, 5 volume bounces, indirect clamp 36, 0 EV, AgX Medium High Contrast. All new exposure plates in this study use the same 576 × 576 inlet crop beginning at (168, 88), lens equivalent to 32 mm over the 2048 px parent. Azimuth/elevation are 22.5°/8.2° at dawn, 38°/37° in daylight, 119°/29° for the moon. Changing the mood changes the sky and directional light. The measurements use full 32-bit scene-linear EXRs. Only the displayed prints use denoising and the view transform. The indirect clamp can suppress rare bright paths, so the numbers describe this render setting.

The [365 nm experiment](ULTRAVIOLET.md) uses SCHOTT N-BK7 as a proxy for the unspecified crown. A direct normal ray through one dry 16 mm wall would retain 89.56% bare or 91.05% through the specified lossless front film. With a fixed opaque edge 520 mm away, raising a parallel source 6° still delivers about 78% of open-beam energy to the lower half of the wider jewel. Raising the edge 54.65 mm blocks every sampled lower ray at that angle and retains 91.2% on top. These results end at the surface. The actual glass composition, absorbed spectrum, yield, charging history and calibrated decay are unknown. The RGB field remains an authored lamp.

The [isolated series](stage1.json) retains the original 25° dawn, 48-sample switch pair, four-cell timing test and two bloom strengths. These do not share illumination or sampling with the fitted tests. Use the same physical pair within a row for each difference. The paintings set the visual direction only.
