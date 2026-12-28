# A clearer sight across the inlet

[Blind comparison](review.html?blind=1) · [Labelled plates](review.html) · [Glass grades and coatings](GLASSES.md) · [First study](README.md) · [Readings](review/measurements.json) · [Replay](REPLAY.md)

**Choose clear AR first.** At the existing shell construction point, use the following once. This is the same 55° geometry and two-sided anti-reflection treatment as the daylight trial named `day.finish-ar`. The control still builds the original dry, uncoated glass.

~~~python
from scenes.tide_gate.glass.option import build
glass_record = build(scene, "field")
~~~

Leave the standard `glass.module` call out when using this alternative. The two builds own the same shell and dew.

**For the blue beneath the star in the day painting**, [try the cool .080 rear finish](#a-hint-of-foliage-beyond-the-tips) on this same glass. The construction call is `quiet.build(scene, "field", cool=True, roughness=.080)`. It gives the strongest observed daylight outline and softer interruptions behind the arms. The clear version above has the wider set of checks. A [separate single outer facet](#a-narrow-dawn-glint) can catch the low sun from the frozen inlet camera.

The matching helpers are `module.py`, `shoulder.py` and `window.py`. A copy that already contains these three can call `window.faces(scene, shoulder.shape(scene, 55), index=1.23)` for the same field treatment. The [model-5 check](probes/sockets.py) compares geometry, material assignments, node inputs and links between the trial and the option.

**Portable and chart fallbacks.** Import the named module from `scenes.tide_gate.glass`. For a camera that moves off the low-sun reflection, keep `option.build(scene, "field")`. For the 35° chart with the first 1.38 film and only `module.py` and `shoulder.py` available, use `shoulder.shape(scene, 55)`. It keeps all the sampled marks and the brighter left flag but gives up the improvement in glare. Consider `shoulder.shape(scene, 60)` for a wider orbit within the measured angular range. `module.build(scene, "field")` still gives the original 50° glass in the first series. These alternatives are mutually exclusive.

| Hatch-3 | As fitted originally | Clear 55° alternative |
| --- | --- | --- |
| Day | ![Passive blue star through the first glass](review/plates/shift-day.original.webp) | ![Clearer points with the same daylight sky](review/plates/light-day.finish-ar.webp) |
| Dawn | ![Active star behind the first glass](review/plates/light-dawn.original.webp) | ![Same active jewel and lamps through clear AR](review/plates/bench-dawn.pick-ar.webp) |

| Jetty view | Raw edge contrast | Print edge contrast | Blue separation in the print | Median star-pass Y |
| --- | ---: | ---: | ---: | ---: |
| Day, original | .442 | .154 | 37 | 0 |
| Day, clear AR | .471 | .175 | 51 | 0 |
| Dawn, original | .831 | .402 | 67 | .983 |
| Dawn, clear AR | .847 | .425 | 69 | 1.035 |

Daylight makes the distinction easier to see. The original film on both sides gives an intermediate .163 printed edge contrast and 44 levels of blue separation. The lower index strengthens the blue against its immediate surroundings. It also reveals sharper leaves beyond the star. Even [with both walls removed](review/plates/light-day.open-air.webp), the foliage lies in the same sight line. The foreground frame and jewel stay in place while refraction of the background disappears.

At dawn the original jewel emits the same amount in both trials. The pass measures how much of that source reaches these pixels. The two trials within each mood share a fixed camera, light and sample pattern. The [spectrum notes](GLASSES.md) distinguish these field readings from ideal direct transmission.

## What survives at 35°

The [first-path check](probes/contact.py) refracts through the actual triangles using interpolated corner normals. It follows 151 lines per side in 0.25 mm steps from 137 to 310 mm on the smooth-projection chart. Require two adjacent hits to count a band. The original gives 53 right profiles with multiple direct images of the gold ring, one missing and 97 single. Both shifts give 151 single. All left profiles remain single. This geometry can reveal paths too fine to resolve in the print.

Of the 80 nominal tick centres, the first failure in a 28–45° geometric sweep at one-degree intervals occurs at 33° on the original, 39° on the 55° shoulder and 45° on the 60° shoulder. The extra range of 60° has value for a wider orbit. Its cost at the jetty is a smoother rim and six omitted vertex depressions by the wet seats.

## How far to move the cuts

On the bench, **move the start of the lozenges from 50° to 55°**. At a 35° camera orbit this restores all the sampled ticks and keeps the two broken side reflections. Cutting another 5° outwards gains little at this view. Six vertices would enter droplet seats, so the 60° test leaves them spherical.

| Original 50° | 55° | 60° |
| --- | --- | --- |
| ![Split gold ring on the right](plates/angle-field.webp) | ![Unbroken ring and two reflections](review/plates/shift-angle.plus5.webp) | ![The cuts reach the droplet region](review/plates/shift-angle.plus10.webp) |

The [uncut control](review/plates/shift-angle.smooth.webp) keeps the 15 beads. The first four trials keep the same outer coating within 50°. The last changes the coating on both window faces. All share a flat target, dawn key at 25°, shaped sky, two luminous flags and a separate glare strip. The 35° turn rotates the entire camera projection around the centre. This is a separate 544 × 544 bench on the same CUDA device, 32 samples and seed 173.

| 35° right | Ticks L / R out of 15 | Tick contrast L / R | Double bands L / R out of 151 | Chart / glare contrast | Flag Y₉₅ L / R | Flag pixels above Y 2 L / R |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Uncut | 15 / 15 | .895 / .879 | 0 / 0 | .909 / .607 | 2.783 / 2.035 | 652 / 270 |
| 50° | 15 / 10 | .895 / .554 | 0 / 25 | .909 / .607 | 2.761 / 2.035 | 644 / 270 |
| 55° | 15 / 15 | .895 / .878 | 0 / 0 | .909 / .607 | 2.773 / 2.072 | 652 / 296 |
| 60° | 15 / 15 | .895 / .879 | 0 / 0 | .909 / .607 | 2.773 / 1.994 | 657 / 232 |
| 55° with clear AR | 15 / 15 | .919 / .880 | 0 / 0 | .963 / .850 | 2.498 / 2.071 | 487 / 296 |

Both reflections remain visible. With clear AR the left flag loses about 10% of its 95th-percentile luma compared with the original 50° build, while the right gains about 2%. A warmer remnant of the glare strip remains at the upper left of the target. Repeating the original control at the original seed changed only 84 of 295,936 display pixels, by at most one level each.

**Mark visibility.** [Smooth Snell projections](probes/rays.py) hold the sampling locations steady. Take seven samples along each of 15 marks per side at chart radii 152–155.5 mm. Compare with the adjacent two gaps. Tick contrast is the difference of the mean linear lumas divided by their sum. Count a tick when the mark exceeds its gaps by 20 display luma levels out of 255. These are inspection criteria for this print.

**Split images.** Follow 151 radial profiles on each side, spanning ±33.75°. Require red-minus-blue maxima above 40 within 159–166 mm and 169–192 mm, more than two pixels apart, with a valley below 20. The 50° right side gives 25 double profiles with median spacing 5.54 pixels. Moving the threshold to 30 or 50 gives 23 or 24, and still none in either shifted trial. Neighbouring profiles share pixels. Warm reflections can also pass this test, and faint secondary reflections can escape it.

**Agreement on individual scans.** Of the 25 original right-hand splits in the print, 23 fall on the same scan lines as a duplicated direct ray. The other two may include interpolation across the neighbouring split or a warm reflection. Another 30 geometric splits do not pass the print test. Neither method detects a split at 55° or 60° on this view. The [measurements](review/measurements.json) retain the scan numbers and results at all three thresholds.

**Two reflections.** Each fixed window encloses the ideal round-shell reflection of one of the bench flags. The 95th percentile and count above 2 use linear luma before denoising. The [central and glare masks](NOTES.md) exclude the ticks. The full oblique target includes 2,567 bright and 7,513 dark samples, of which 37 bright and 621 dark fall under the strip. This small bright sample makes the glare reading sensitive to exact placement. The bench separates a break in the gold ring from a change in general glare.

## The actual jewel at the jetty

[First light](../art/first-light.png) and [water and glass](../art/water-and-glass.png) give the instrument two broken pale shoulders. In the [day painting](../art/day.png) a small white point sits above the blue star on the right, with a much quieter landscape behind it. These are visual aims. All figures below come from the rendered scene.

| Original 50° | 55° | 60° |
| --- | --- | --- |
| ![Original daylight crown](review/plates/shift-day.original.webp) | ![A dot of sun appears on the upper right](review/plates/shift-day.plus5.webp) | ![Smoother outer edge](review/plates/shift-day.plus10.webp) |

| Daylight | Raw edge contrast | Print edge contrast | Blue separation | Left / right shoulder over 220 | Sun patch over 235 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 50° | .442 | .154 | 37 | 1 / 22 | 0 |
| 55° | .441 | .154 | 37 | 3 / 22 | 11 |
| 60° | .441 | .154 | 37 | 0 / 19 | 8 |

A 55° start uncovers the smooth reflection of the sun at (311.4, 125.3) in the 1024 × 576 parent frame. Only three of the 27 pixel centres within a three-pixel radius exceed raw Y 5. The denoised print spreads the point and saturates its centre. It does not brighten the whole right shoulder. Moving the cuts alone leaves the star almost unchanged.

### How to read the field comparisons

- **Revision.** Use the frozen `joint/hatch-3/code` with all seven components, brass frame, sky and environment. SHA-256 prefixes are `66c21da05e1afc6f` for `expose.py`, `ef3deeba6d376c44` for `signal/module.py` and `bcef4464ca0d28b9` for the public glass. The [receipts](review/receipts.json) keep the full hashes. The [runner](probes/run.py) substitutes just the glass at the existing construction point. It checks the original glass and study against the snapshot. The day crop agrees with `joint/model-3/day.exr` to within 0.000001 in relative median star Y. Denoising can vary with the crop edge.
- **View.** The 288 × 288 border begins at (84, 40), measured from the top left. The inlet camera, AgX Medium High Contrast at 0 EV, 36 samples, seed 1827, 17 total bounces, 14 transmission, 5 volume and indirect clamp 36 match that master. Blender 5.2.6 LTS, Cycles CUDA on a GeForce GTX 980 Ti. The daylight sun is at 38° / 37°, the dawn sun at 22.5° / 8.2°. The chart has its own 25° dawn. Comparisons hold lighting fixed within a mood. In daylight the signal is passive and all eight local RGB passes are exactly zero.
- **Jewel.** The [fixed outlines](probes/measure.py) use the actual asymmetric lengths of the eight arms. Compare the mean luma immediately inside and outside, 3–7 mm from the edge. The 196 inside and 214 outside pixel centres fall on opposite sides in a [ray test](probes/contact.py) of the real jewel. Blue separation is the median of B − R over 705 inner samples minus the median over 495 samples between points. These masks agree with the first-path mesh test. Edges in the print still mix adjacent pixels. The two sides of each arm give a separate measure of how clearly the facets read.
- **Shoulders.** The top sectors span 50–72° from the glass pole. In azimuth the left spans 108–180° and the right 0–72°. A depth check against the actual mounts excludes foreground brass. This leaves 1,649 left and 1,845 right centres on the reference sphere. Counts over 220 refer to luma on the 0–255 print. The narrow three-pixel sun test and the wider shoulder counts answer different questions.

### Physical fit

The inlet test uses the frozen polar mounts, meridians, base, oil reader and pipework. The [mesh check](probes/contact.py) treats the actual inward-facing cavity separately from the outer crown. Triangle winding, finite unit corner normals and the closed shell all pass. The conservative dry gap to the polar mounts rounds to 2.00 mm. The inner wires have at least 8.81 mm of space. The nearest conservative water gap is 17.00 mm at the meridians. The 15 free surfaces retain identical vertex coordinates, positive enclosed volumes and 360 matching contact edges. All stay within 408.1 mm to the reported precision. The [largest bead](NOTES.md#water-against-glass) remains a moment of runoff.

On the inlet print only **56 pixel centres** meet a drop before they meet the reference sphere or a mount. Each of the 15 drops has one to eleven such samples. None exceeds 220 in the dawn control or in the two clear alternatives. Their 95th-percentile luma is 127 in the original print and 129 with clear AR. They read as a few dark irregularities. The [matched wet and dry close-ups](README.md#lower-edge) show the runoff more clearly against the separate bench mist. There is no paired wet and dry field exposure.

### Model-5 seats

The [independent socket test](probes/sockets.py) loads the fitted parts of model-5 only. Each of four contact patches retains the original nine vertex positions and eight triangles, including winding, face and corner normals, material index and smoothing. The retainer check finds zero intersections with the glass, wires or mounts. Both axes sample 373.05, 382, 398, 399.96 and 400 mm from the centre. The pads reserve 40 µm along the axis for the bond. The sockets occupy the earlier wire gap without a hole in the crown. No image here uses the enlarged jewel or a new sky.

## A narrow dawn glint

The smooth pole reflection at 22.5° dawn would be near (341.0, 182.6). Its path to the sun meets brass after 59.5 mm. A small fixed surface at 66.25° from the glass pole, 6.25° in azimuth, catches that same key at (339.9, 174.6). Rays to the eye and sun clear the frame there. Eight such facets follow the compass rhythm. No facet tracks the light.

The first version cut a second bevel per octant to catch the higher daylight sun. It made a broad white block beside a sparkle the 55° glass already had. It also brought back **23 geometrically split profiles**. Reject those inner cuts. A [high-index inlay](inlay.py) on 72 existing faces changed the daylight count above 220 from 2 to 2 on the left and 46 to 47 on the right. Reject that extra treatment too.

The single outer return is available as [turn.build](turn.py). Substitute it once at the same construction point as the clear option. It modifies 32 shoulder vertices, retains the seat triangles and keeps the central coating. Use it only where the low sun is intended to skim the brass.

~~~python
from scenes.tide_gate.glass.turn import build
glass_record = build(scene, "field")
~~~

| Dawn, 22.5° | Left / right over 220 | At the predicted return, over 235 | Edge contrast, linear / print |
| --- | ---: | ---: | ---: |
| Clear AR | 12 / 2 | 0 of 28 | .847 / .425 |
| Clear AR with outer return | 12 / 14 | 10 of 28 | .847 / .425 |

The two rows differ by this one family of outer facets. The strong reflection covers eight centres above linear Y 5. The star pass stays at a median of 1.035. This is a narrow highlight, with some saturation in the print. In the geometric check a 3° change of sun azimuth takes the normal about 1.5° off the required half-vector. A different sky, camera or wire arrangement can miss the glint.

| Clear AR, 22.5° dawn | One outer return per octant |
| --- | --- |
| ![A dark interval above the right-hand hoop](review/plates/bench-dawn.pick-ar.webp) | ![A small white point above the right-hand hoop](review/plates/bench-dawn.trim-clear.webp) |

| 35° chart, one outer return | 35° chart, two returns and satin |
| --- | --- |
| ![A clean ring with narrow upright glints](review/plates/bench-angle.trim-clear.webp) | ![A detached piece of gold to the right of three o’clock](review/plates/bench-angle.finish-cut.webp) |

Both chart prints have 15 / 15 visible ticks on each side and .850 contrast under the glare strip. The single return has **no detected split bands**, with left and right flag Y₉₅ of 2.496 and 2.075. The paired cuts give **21 / 151 right splits** spaced a median 9.15 pixels apart, even with the ticks intact. All 21 lie on scan lines with multiple direct rays. The broad satin patch in the second trial can affect the background and returned rays. The direct geometric test isolates the effect of those cuts on the ring in front of that wall.

### How much light is in the point?

The centre of each test circle was fixed by the geometric reflection or the chosen facet. The numbers below are undenoised linear Y in the three-pixel circle. The median is the useful counterweight to a handful of very bright solar samples.

| Circle | Mean | Median | 95th percentile | Over 5 |
| --- | ---: | ---: | ---: | ---: |
| Day, original, natural point | .260 | .234 | .375 | 0 / 27 |
| Day, clear AR, natural point | 345.60 | .507 | 3021.70 | 3 / 27 |
| Dawn, clear AR, outer return site | .176 | .138 | .508 | 0 / 28 |
| Dawn, one outer return, same site | 49.28 | .199 | 232.39 | 8 / 28 |

The two daylight rows change the cuts and the film together. The shift alone already supplies that point. Three strong samples can dominate the mean. The saturated area after denoising is wider than those samples. This is one seed at the inlet camera. The ray test supports the location, while the peak, area and stability in motion remain open.

## A hint of foliage beyond the tips

The [day painting](../art/day.png) carries blue beneath the long points. Small breaks in the distant hillside show through. On the first satin plate the green ledge disappears and a grey circle forms behind the compass. This happens even with a clear front face.

All trials in this section keep the exact two glass surfaces of the clear AR option. There is no disc behind the star. The [rear treatment](quiet.py) uses the object-space depth of the existing cavity face, a smooth fifth-order interpolation and a return to the original .018 roughness at the rim. It never uses the camera or light direction. The [optional cool colour](tint.py) is an artistic surface filter, peak linear RGB (.68, .78, .90), with the same fade in the straight shadow approximation. This is separate from the [catalogue grade test](GLASSES.md).

**Perimeter.** The strong satin trial has peak roughness .24, fading between 25° and 47.5° from the far pole. The gentler variants spread the change between 8° and 73°. Because the gradient uses depth, equal steps in the shader are unequal steps in angle. [Projecting the actual falloff](probes/measure.py) through the smooth front wall gives a 90–10% transition on the right of 16.0 pixels for satin and 33.9 pixels for the wider fade. At 45° up and right the widths are 16.5 and 35.7 pixels. These describe the projected finish before occlusion, scattering or denoising.

**Visible background.** Sample just beside all eight tips between 90% and 110% of their lengths, .10–.22 radians from each arm. Reject 35 centres where rays hit the tensioners, divisions or ivory, leaving 439. Look above the star at x = 243–273, y = 117–134 and below at x = 202–218, y = 226–240 in the 1024 × 576 parent print. The upper canopy has 558 samples. The lower ledge has 254 after excluding one tensioner. These centre rays clear the original jewel. Nearby pixels can still mix wires, metal and reflected sky.

**Colour and detail.** Report median B − R by the tips. Also count pixels where either blue or green exceeds **both** other channels by more than ten print levels. For texture, subtract a 9 × 9 mean from a 3 × 3 mean of print luma. Compare its standard deviation with clear AR in the same window and use Pearson correlation to check for surviving structure. Denoising, nearby reflections and averaging can affect these readings. The thresholds are local comparison aids.

| Hatch-3 day | Edge, linear / print | Blue separation | B − R by tips | Blue by tips / 439 | Canopy / ledge detail | Ledge correlation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Original | .442 / .154 | 37 | 25 | 261 | 98% / 93% | .996 |
| Clear AR | .471 / .175 | 51 | 19 | 227 | 100% / 100% | 1.000 |
| Satin .24 | .353 / .092 | 53 | 21 | 197 | 100% / 29% | .462 |
| Soft .115 | .416 / .144 | 52 | 19 | 218 | 54% / 38% | .531 |
| Cool .115 | .520 / .215 | 39 | 36 | 304 | 53% / 42% | .511 |
| **Cool .080** | **.548 / .227** | 39 | **35** | **280** | **73% / 50%** | **.757** |

| Clear AR | Satin .24 | Soft .115 |
| --- | --- | --- |
| ![Bright green fragments behind the star](review/plates/light-day.finish-ar.webp) | ![An apparent grey backing with a hard perimeter](review/plates/light-day.finish-satin.webp) | ![Diffuse green patches behind the arms](review/plates/gentle-day.quiet-soft.webp) |

| Cool .115 | Cool .080 |
| --- | --- |
| ![Dark blue behind the top and right points, with the leaves merging](review/plates/gentle-day.quiet-blue.webp) | ![A blue surround with flecks of daylight and interrupted foliage](review/plates/gentle-day.quiet-fine.webp) |

**Take the .080 cool finish into a daylight blind test.** It comes closest to the painting’s blue around the tips while leaving some broken green above and below. The round grey patch is much less conspicuous. The upper branches still cross the wire and the lower foliage remains soft. In the lower window 166 of 254 samples are green by the stated criterion, compared with 162 under clear AR and zero under satin. The colour persists more strongly than the leaf edges.

The gain is mostly **a darker background**. Mean print luma just inside the edge moves from 158.7 with clear AR to 157.2 with the fine cool surface. Just outside, it falls from 111.3 to 99.1. The blue star stands out less by hue alone as the background also becomes blue. The median contrast of the two faces on each arm stays close, .108 with clear AR and .107 with the fine finish. The upper-right daylight point retains 11 samples over 235 and the broader shoulders have 2 left and 22 right over 220.

At the four long tips the fine finish gives median B − R of 56 right, 6 up, 20 left and 27.5 down. The upper tip remains the weakest. The four short tips range from 36 to 73. The [full table](review/measurements.json) records both B − R and B − G for each arm. These are measurements of the **view beside the tips**, including the natural sky and surroundings.

**Sensitivity.** The [independent print check](probes/check.py) tries outer averaging widths of 7, 9 and 11 pixels, each with a 0, 1 or 2 pixel inset to the sample window. The .080 result spans 67–75% of clear detail in the canopy and 36–52% on the ledge. Across all nine settings, both detail and correlation are higher than for the .115 cool surface in each window. At the tips the fine version has 328, 280 and 249 blue samples for thresholds 5, 10 and 15. Clear AR has 257, 227 and 190. The direction of the difference holds across these choices. They all use the same rendered seed.

~~~python
from scenes.tide_gate.glass import quiet
glass_record = quiet.build(scene, "field", cool=True, roughness=.080)
~~~

This replaces the entire glass construction call. Along with the clear option’s three helpers, it needs `quiet.py` and `tint.py`. It keeps both walls of the 55° glass, all 15 drops, their contact faces and all four bonded seats. Keep the treatment fixed between hours if it is adopted. Only the daylight border has been rendered through this particular surface. The clear option remains the portable choice with matched dawn and oblique images.

**Reject** the large .24 patch and the uncoloured .115 version. The latter loses edge contrast relative to the original. The cool .115 version has more blue samples, but the lower foliage merges into a dark ribbon. The .080 version restores some of those interruptions. No trial here changes the sky, jewel, its pump or the daylight switches.

An earlier attempt to tint the far wall with a spatially varying volume hit a CUDA timeout during shadow shading. That attempt produced no image. It is absent from the component and the evidence series. The [glass-grade experiment](GLASSES.md) separately checks homogeneous absorption on CPU, including a deliberately broken cavity control.

**Open check for the joint view.** Compare clear AR with the .080 cool surface through the enlarged jewel at the same camera and sky. At dawn inspect the upper point and the colour of the ivory through the new glass. Hold the rear treatment fixed across hours. The single outer return has matched dawn and chart evidence only. None of the new variants has a matched night image here.
