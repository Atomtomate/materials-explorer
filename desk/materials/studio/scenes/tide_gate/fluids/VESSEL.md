# A pressed insert for the twin sights

**Candidate for the harbour test** · [vessel.py](vessel.py) keeps the rounded feet, broad shoulder and two rear reflectors. It removes the long slots and the small mirror in front of the oil. The [arc](candidate.py) stays installed as the reference. The public [instrument](module.py), both [slotted sleeves](DEPTH.md) and their evidence are unchanged. This optional build has passed its structural checks. The final nine views and native small borders are in review.

```python
from scenes.tide_gate.fluids import vessel
record = vessel.build(scene, state="field")
```

Install it once in the fluids position of a fresh host. Only `module.py`, `candidate.py` and `vessel.py` are needed. The call includes the complete pilot circuit. In `state="control"` it removes the two liquid absorption colours while preserving both indices, the raised edges and the six gas pockets. [Reproduction instructions](REPLAY.md) cover the checks, frozen host and numerical controls.

The story of the fitting starts with an apparent success at night that fails badly in daylight. The [gas pocket study](POCKET.md) separates a transmitted image in the bubble from a reflected source on its edge.

## First trial under the pilot

| Inlet | 30° left |
| --- | --- |
| ![Offset oil lens and wire-mounted return](vessel-plates/night-front-polished.webp) | ![Oblique view of the same installed optic](vessel-plates/night-left-polished.webp) |
| [Without the return](vessel-plates/night-front-drawn.webp) · [Earlier arc](plates/host/night-front-arc.webp) · [Slotted 45%](plates/host/night-front-light.webp) | [Without the return](vessel-plates/night-left-drawn.webp) · [Earlier arc](plates/host/night-left-arc.webp) · [Slotted 45%](plates/host/night-left-light.webp) |

The offset glass restores a broad change of light across the face. It reverses direction in the left view. The open lower edge lights the rounded foot. The upper glass turns cooler near the cap, especially over oil. The two liquid lines stay within 2.5 mm of their centre heights. A narrow reflection at inlet columns 317 and 318 reduces the oil colour test to 97.2%. The other three tube views pass across the full measured width.

| Feature | Arc | Slotted 45% | Plain 45% | Pressed | Offset with 90% return |
| --- | ---: | ---: | ---: | ---: | ---: |
| Inlet oil, persistent edge ΔL* | .42 | 28.26 | .33 | .49 | .72 |
| Left aqua, persistent edge ΔL* | 1.32 | 33.64 | 1.56 | 1.49 | 1.49 |
| Inlet oil, broad change ΔL* | +3.57 | +3.57 | +3.66 | +8.70 | +11.82 |
| Left oil, broad change ΔL* | −8.05 | −20.57 | −15.74 | −15.04 | −14.84 |
| Inlet aqua, broad change ΔL* | +5.89 | +7.48 | +7.43 | +12.51 | +12.51 |
| Inlet oil, gas space L* | 71.69 | 52.08 | 51.06 | 33.13 | 32.19 |
| Inlet oil, foot lift ΔL* | 1.22 | 17.17 | 16.98 | 15.66 | 12.34 |
| Left aqua, foot lift ΔL* | .37 | 11.29 | 19.71 | 13.04 | 13.04 |
| Left oil, liquid patch linear Y | .191 | .089 | .081 | .088 | .088 |

The offset trades some of the plain foil’s stronger foot contrast for shape higher in the tube. Even as the left oil patch darkens from .191 to .088, the liquid-to-gas difference is 41.0 ΔE76 and all six scale marks still pass at the 1600 px estimate. See the [plain foil](vessel-plates/night-front-collar.webp), [centred pressing](vessel-plates/night-front-pressed.webp) and [offset alone](vessel-plates/night-front-drawn.webp) at the same eye.

### Does the return earn its place?

| Night treatment | Inlet rim Y | Left rim Y | Inlet fixture pixels | Left fixture pixels |
| --- | ---: | ---: | ---: | ---: |
| [Offset alone](vessel-plates/night-left-drawn.webp) | .047 | .045 | 0 | 0 |
| [Solid mirror](vessel-plates/night-left-return_cell.webp) | .689 | .717 | 488 | 239 |
| [Wire support, 45% reflection](vessel-plates/night-left-splitter.webp) | .197 | .373 | 277 | 65 |
| [Wire support, 90% reflection](vessel-plates/night-left-polished.webp) | .600 | .729 | 316 | 93 |

The solid version produces a useful specular flash but also draws a conspicuous rectangle across the oil from the left. The lightest coating loses too much of the frontal glint. The 90% coating keeps the flash in both views with two fine wire returns. These still show up at close range. The .012 Y difference from the solid mirror on the left is too small to treat as a win at this sample count.

[The optical study](POCKET.md) separates the dark ring, the bright patch inside the gas and the reflection on its edge. The table’s Y readings are from the same **predicted** reflection mask within each view, including the offset-only control. The detected change in the 90% pair lies 1.06 px from its predicted centroid in the inlet and .61 px from it on the left. For the visual cost of the hardware, [fold-meter.cjs](fold-meter.cjs) counts the pixels changing by at least 8 ΔE76 from the offset-only control. The test area extends from the sampled rule to .2 radii short of the oil axis, over 26 mm centred on the return. The inlet region has 2,440 pixels and the left has 1,794. This measures a visible change, without implying every changed pixel is undesirable.

## What moves the light

The [night painting](../art/night.png) puts a dark cobalt space under the cap, short wet glints at the sides and a bright roll at the foot. The [first-light study](../art/first-light.png) keeps the instrument secondary to the main star. A long rigid line inside a tube reads like an extra pointer. A broad pale cylinder can hide the empty space above the liquid. This series tests how much the *physical fitting* can change those cues at fixed source output.

1. The [arc](candidate.py) stays the reference for reading both levels at a slant. The [previous 45% sleeve](DEPTH.md) keeps the fine rule and introduces a rolled outer foot, with a bright line through the oil.
2. The [plain foil](collar.py) retains the same 45% neutral transmission, foot, rolled jacket and displaced stay. It removes all the longitudinal openings and bright folds. The control isolates their combined effect. Its transmission remains a constant thin-film approximation.
3. The [pressed insert](pressed.py) replaces that foil with a solid neutral absorbing lens between the jacket and the existing curved opal light. Its crown thickens toward the top, with a shallow oval at mid-height and two rounded, thinner recesses one-third of the way up. Four short brass straps grip each insert at the panel beads. A scalloped lower edge leaves 6.45–11.55 mm clear above the seat for the illuminated heel.
4. The [offset insert](drawn.py) moves only the broad thickening of the oil lens by −9° around the barrel. The small recesses stay put. This spreads the amber light unevenly across the face. The aqua insert stays as cast.
5. The [folded light path](return_cell.py) adds two short silvered brass mirrors below the low pointer. They can return a small image of the **existing** caged work lamp to the side of the main gas pocket. This is a separate trial of a specular reflection.
6. The [thin collector](splitter.py) keeps those two optical surfaces in place. It exchanges the front blank for a partially reflecting sheet and replaces the two solid supports with .62 mm diameter brass wire and a rear pivot. The aim is to retain a glint without drawing a box over the oil.
7. The [90% coating](polished.py) changes one mixing weight on the same sheet. The [construction test](test_vessel.py) compares evaluated vertex positions, topology, material indices, transforms, shader links and other socket values against the 45% version in five switch and control states.

The receiving glass in steps 3–6 uses index 1.47, roughness .11 and neutral absorption 1550 m⁻¹. The mildest plain section is .315 mm thick and the crown reaches about 1.775 mm. At normal incidence the corresponding internal transmissions are .614 and .064 before surface losses. The right recess of the offset insert thins to .0693 mm at its ideal centre, giving .898 before reflections. This is an optical mock-up. These dimensions and coefficients are authored, with no supplier claim or manufacturing tolerance. The liquid data and chord estimates remain those of the [reference-sample comparison](LIQUIDS.md).

The silvered surfaces use roughness .045. The thinner option splits 45% of the incident weight into a reflective branch and 55% into a straight-through branch on **both** sides. [Edmund Optics shows a 45R/55T pellicle and coating curves](https://www.edmundoptics.com/f/pellicle-beamsplitters/12443/). That is a reference for the split. The curved sheet here is an idealisation. It ignores angle and wavelength dependence, polarisation, double images, substrate losses and weathering. The supplier cautions that humidity affects membrane tension. A real exposed marine fitting would need a separate durability study.

The 90% branch is a design limit with 10% straight-through weight. It retains the same limitations. A 45% reflective collector and the earlier 45% transmitting smoke screen are different tests. The coating acts on a 3.2 mm wide collector beside the rule. The smoke screen covers the two backlights.

A first rectangular support hid samples on two low divisions when viewed from the right. The revised crescent and wire versions leave the sampled sight lines clear. The [mechanical test](test_vessel.py) casts twelve rays per division across all 21 strokes at thirteen viewing positions from −30° to +30°. The middle position uses the original inlet eye. Across those 3,276 paths the new mirror hardware intercepts none. This checks geometric access. Ink contrast and subpixel filtering are tested separately below.

There are no painted highlights, per-eye switches or inputs from the two fill heights in the filter profile. The original wet walls, raised menisci, trapped cavities, lamp mesh weights, pilot, ruby and luminous rule stay fixed. A later control changes the dark inlays on the rule. The same 1.32 mm roll forms the outer glass at the base on both tubes. The inserts are passive, so equal lamp output still permits different amounts of light reaching the viewer.

## How to read the comparison

Each pair uses [the locked hatch-3 scene](CARTRIDGE.md#replay) with the actual working lamp beside the gauge, the original 32 mm inlet camera or the two 30° side views, the same analytic world within each mood and no exposure change. Dawn uses the 22.5° bearing. The pilot and work lamp are on at dawn and night. In daylight the pilot, rule, opal rails, ruby backing and work lamp are all off. The host excludes the distant harbour, water and fog. These are instrument crops, without a new full scene or a claim about the final composited sky.

The private [runner](vessel_host.py) loads the original [frozen host adapter](host.py). For later tests [formed_host.py](formed_host.py) adds only the local T6 imports. Each receipt records the host files and component versions. A mesh digest covers coordinates, topology and the per-face index or emitter weights before and after the fitting. A separate shader readback checks integrated red-channel radiance times emitting area on both panels and the scale. This is .0335509461 when enabled, zero by day. The original pilot core and ruby and the host work lamp are outside this sum and remain unchanged. The check is an RGB source budget. It does not measure watts arriving at the liquid.

Blender 5.2.6 LTS, CUDA on the NVIDIA GeForce GTX 980 Ti (Display), seed 1827, 24 samples, five volume bounces, exposure zero, AgX Medium High Contrast. Each 480 × 608 image is a real border on a 5120 × 2880 gate. The [reading checks](CARTRIDGE.md#reading-test) use raw linear EXRs and denoised AgX prints. Lower-resolution estimates average display-linear RGB at the original parent pixel phase. The new review plates use lossless WebP, checked byte for byte against the decoded 8-bit RGB prints. All numerical measures use the original PNG and EXR data.

The [additional measurements](vessel-meter.cjs) separate the visible cues.

- **Persistent edge** takes 65 rows between 15 mm below the free surface and 17 mm above the foot. It scans straight paths through the central 75% of the projected diameter, allowing an end-to-end drift of .36 radii. For each path it takes the lower quartile of the absolute L* change across two pixels. The largest of those values detects a sharp line continuing through most of the liquid. A brief glint contributes very little.
- **Bright line** tests the same paths. On each row it subtracts the brighter of two flanks at ±.1 projected radii from the centre sample. It takes the greatest lower quartile along a path, floored at zero. This requires a sustained peak above both sides. The check was added after the daylight inlet showed a strong one-sided reflection. The original edge measure is still reported.
- **Broad change across the body** takes the signed right-minus-left difference in L* at ±.4 projected radii. Each patch is .15 radii wide and 3 mm high. The median covers stations 2 mm apart, excluding 18 mm at both ends. This reduces the influence of a single bubble or caustic. The signed difference can reverse with view.
- **Foot** compares the brightest median row in the bottom 13 mm against the row 18 mm up. **Head** is the median across 80% of the barrel width 22 mm above the undisturbed level. These follow the earlier [depth test](DEPTH.md).

These are image measurements for specific engineering questions. They cannot establish perceived depth or human readability on their own.

## Why the first lens fails in daylight

The [night right view](vessel-plates/night-right-polished.webp) has both levels, 100% measured oil and aqua colour and six visible marks at both reduced sizes. The [unpowered view](vessel-plates/day-right-polished.webp) loses all of the oil colour and most of the aqua. The [arc alone](plates/host/day-right-arc.webp) passes both colour tests. These are three captures from the same 30° eye.

There are two effects. First, the roll between the foot and the barrel gives a long, straight glass face a slightly upward shading normal. The neighbouring sections imply half-angles of 2.19° and 3.42° at the ends. That is enough to bring the sky sharply into the reflection of the dark body. Second, ambient light illuminating the white backing can cross the smoke twice. That makes any residual front reflection relatively strong.

[The independent projection](horizon.py) tests the first effect. The frozen sky has a discontinuity at a world direction of z = −.006. Interpolating the two bevel normals, reflecting the camera rays and solving for that direction predicts the two tips of the grey shapes at rows 361.9 and 365.3. On 11 oil columns and 7 aqua columns, six pixels apart, the strongest nearby RGB step falls a median 1.08 and 2.73 pixels from the predicted row. The wider aqua test includes both dry glass and the meniscus. These are pixel-centre tests on the print, with a ±5 row search around the rounded prediction, including the bubbles.

[The barrel control](barrel.py) inserts two loops on the existing outer cylinder 1.2 mm from the ends of its straight section. The diameter, lip geometry and optical insert are untouched. For the predicted edge rays, a radial normal sends the reflected direction to z below −.083. This change tests surface interpolation in isolation.

In the [corrected capture](vessel-plates/day-right-barrel.webp), both liquid edges fall within 1.5 mm of the prescribed heights. Across the predicted edge, the oil’s median downward jump in blue falls from 55 to 0 code values on the 8-bit print. The aqua median changes from 6 to −3. The centre column changes from 41 to 0. The sample pair is five pixels apart, centred on the rounded prediction, with no second edge search. The direct glass reflection has gone. The dark insert still returns too little daylight. The oil passes none of the colour columns and aqua passes only 11%.

### A reflecting insert

[The white insert](frit.py) uses the same cast shape, recesses, hardware and corrected straight barrels. A scattering layer replaces the neutral absorber. This asks whether the same piece can reflect ambient light toward the sight and diffuse the opal when powered.

The first estimate uses a lossless two-flux approximation. For a slab of radial thickness `d` mm and scattering coefficient `S` mm⁻¹, the transmission is `1/(1+S d)` and the reflection is the remainder. [Milošević and Berets, equations 18–20](https://mmrc.caltech.edu/FTIR/Literature/Diff%20Refectance/REVIEW%20OF%20DIFFUSE%20REFLECTION%20%20CONSIDERATIONS%20ASR%2037%20347.pdf#page=7) derive this for a flat scattering sample. Here `S = 5.5` is a design choice. At .315 mm the nominal split is 36.6% through, 63.4% back. At 1.775 mm it is 9.3% through, 90.7% back.

The shader reads the distance between each moulded pair of vertices. It applies the split once at the front face with diffuse transmission and reflection. The rear surface and cut edges pass light straight through. This is a local approximation to an opal layer on the existing shell. It neglects lateral travel, internal absorption and specular interface losses in the insert. It keeps the clear outer jacket and wet faces fully refractive. The host permits three diffuse bounces, which can truncate repeated returns between the white insert and the backing.

The [unlit scattering insert](vessel-plates/day-right-frit.webp) restores 69 of 73 amber columns and 47 of 47 aqua columns. The four misses are columns 310–313, at L* 16.66–19.60. All four have the expected hue and exceed the chroma tests. The scale passes all six marks. The two support rings alone did not prevent the loss of colour. In the actual Blender mesh, the corner normals on the oil barrel span 2.188° to 3.417° in the first version and 0° to 0° with the added rings.

| Day, right eye | Oil Y | Oil level ΔE76 | Amber width | Aqua Y | Aqua level ΔE76 | Aqua width |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Arc | .0544 | 55.41 | 100% | .1048 | 33.01 | 100% |
| Smoke, first roll | .0770 | 10.02 | 0% | .0585 | 20.72 | 12.8% |
| Smoke, straight barrel | .0150 | 16.86 | 0% | .0313 | 25.24 | 10.6% |
| White opal, straight barrel | .0492 | 51.47 | 94.5% | .0889 | 31.99 | 100% |

Y is the raw scene-linear reading 10 mm below the surface, before the print transform. The grey reflection gives the highest oil Y in the table and the weakest level. The width test excludes the effects of that false gain.

At night the [white insert](vessel-plates/night-front-frit.webp) clears all measured colour columns and retains a bright roll at each foot. The problem shifts to the empty space. A strip 12 mm below the caps now reads 32.8 L* over oil and 34.5 over aqua. The [first smoked version](vessel-plates/night-front-polished.webp) gives 13.9 and 15.4. The white insert returns too much light from the upper housing. The [painting](../art/night.png) keeps that space dark enough to show short, warm side reflections.

### Limiting the opal thickness

[The laminated insert](core.py) uses a scattering core up to .60 mm thick. Where the pressing is thicker, two equal skins of neutral absorber fill the remaining depth. Let `d` be the measured wall thickness in mm and `c = min(d, .60)`. The core now uses `S = 8` mm⁻¹. Both skins together have normal-path survival `A = exp(−1.55 (d−c))`, using the smoke coefficient from the first test. Transmission through both skins and reflection back through one skin twice give the same total length in the neutral material under the normal-path approximation.

The diffuse transmission and reflection weights are `T = A/(1+8c)` and `R = A−T`. Both sides have the same weights. The rest is lost. No density is derived from the fill, the eye, the switch or time of day. The geometry puts most of the excess thickness near the upper shoulder. As with the plain opal, this is a surface approximation to the cast insert. Only the liquid and the jacket resolve the actual curved refracting boundaries in this version.

| Mould thickness | White layer T / R | Opal core with smoke T / R |
| --- | ---: | ---: |
| .315 mm | .366 / .634 | .284 / .716 |
| .715 mm | .203 / .797 | .144 / .692 |
| 1.045 mm | .148 / .852 | .087 / .415 |
| 1.775 mm | .093 / .907 | .028 / .134 |

These are weights at one traversal of the passive sheet. The source behind it is the unchanged opal arc. Multiple returns, side angles and illumination of the instrument all affect the final print.

### Keeping the pressed part light

The final insert follows the same profile with extra angular stations near the two recesses and fewer stations elsewhere. The [interpolation check](press_error.py) samples 120,000 positions on each of the two presses using seed 1827. The test starts 12 mm above the lower seat to avoid the scalloped outline. It takes the larger error of the two triangulation directions at each point in angle and height. The reference is the analytic shape at that position, and the weight error is the larger of the absolute errors in T and R.

| Grid per tube | Shell faces | Oil weight error, 95th / largest | Aqua weight error, 95th / largest |
| --- | ---: | ---: | ---: |
| 81 × 97 | 15,712 | .00058 / .02987 | .00058 / .03087 |
| 59 × 49 | 5,780 | .00186 / .01318 | .00182 / .01285 |

The compact shell uses 63.2% fewer faces. Typical errors rise slightly and the largest sampled error drops. Both shifts matter because the thinnest parts can concentrate a small image in a gas pocket. This is a sampled interpolation test in parameter space. It does not bound image error, angular changes in the normal, polygonal chord error or differences introduced by denoising.

At night the compact version differs from the dense, equally inlaid [front](vessel-plates/night-front-stamp.webp) and [left](vessel-plates/night-left-stamp.webp) trials by less than 1 ΔE76 at the 95th percentile in each of the four barrels. Across all four rectangular barrel regions just 10 of 96,945 pixels differ by 5 ΔE76 or more. These are paired denoised prints under one seed, including both the interpolation change and render variation. The [construction test](test_vessel.py) also compares the evaluated vertex positions and topology of the rest of each instrument.

### Which reflections can be mistaken for a second pointer?

| View and fluid | Slotted edge / bright line | Vessel edge / bright line |
| --- | ---: | ---: |
| Night inlet, oil | 28.26 / 14.49 | .87 / .41 |
| Night inlet, aqua | 21.99 / 18.33 | 1.33 / 0 |
| Night left, oil | 27.57 / 13.81 | 1.40 / .68 |
| Night left, aqua | 33.64 / 15.68 | 1.55 / 1.34 |

All figures are ΔL*. In the unlit [front view](vessel-plates/day-front-vessel.webp) the oil has a much stronger one-sided edge at 9.85. It runs 32–33 pixels left of the oil axis, as in the [original arc](plates/host/day-front-arc.webp), which scores 8.32. The bright-line test at that eye gives .22 for both. The distinction matters. A wet reflection along the flank is useful, while a second bright needle through the oil is distracting.

### A wider stroke without a brighter lamp

The [new marks](punch.py) replace the 21 straight dark inlays on the original luminous rule. Their 10 mm pitch, central heights, ink material, radiance of the ceramic and two copper pointers are retained. The head extends .75 mm further toward the oil. It is 5.5 mm long with clipped corners and a height of 4.8 mm for a minor mark or 5.2 mm for a major one. The new inlays cover more of the emitting ceramic. The source budget holds at the emitting surface, while the power escaping past the inlays can fall.

The [sampling check](scale-meter.cjs) keeps the six original points on the scale. It also reads one pixel inward along the same strokes, toward the left of the rule. Separately, it moves the entire reduction grid by 0, .2, .4, .6 or .8 of a pixel along each axis. At 1024 px that covers all 25 integer alignments of a 5 × 5 box on the original print. At 1600 px a pixel is 3.2 original pixels across, so these offsets include fractional coverage. Positions on the instrument stay fixed. A pass requires the original Michelson contrast of at least .25 and a difference of at least 10 L* from the local ceramic. These are engineering checks on the photographs.

| Night at an estimated 1024 px | Inlet, six marks × 25 | Left, six marks × 25 | Inlet, complete sets | Left, complete sets |
| --- | ---: | ---: | ---: | ---: |
| Arc | 132 / 150 | 100 / 150 | 14 / 25 | 14 / 25 |
| Same fitting, straight strokes | 132 / 150 | 122 / 150 | 14 / 25 | 17 / 25 |
| Same fitting, broader ends | 150 / 150 | 150 / 150 | 25 / 25 | 25 / 25 |

The last two rows compare the [rear reflectors alone](vessel-plates/night-left-cove.webp) with the [same fitting and new inlays](vessel-plates/night-left-stamp.webp) before mesh reduction. At the original left alignment the marks pass 5/6 and 6/6 respectively. Moving one pixel inward gives 6/6 for either one. At the original point the average difference rises from 13.84 to 40.21 L*. The gain is tolerance of a small change in alignment. The cost is a much bolder rule, especially in a close view.

## A check against the actual harbour

The [harbour meter](harbour-meter.cjs) reads the coordinating session’s saved original inlet, before this fitting was installed. Both full-scene revisions still use the **arc**. Their receipts have the same two T6 source digests as the original arc pair. The camera, 1024 × 576 gate, zero exposure, five volume bounces, seed 1827 and CUDA device agree. The scene and sampling differ. Model 4 uses 36 samples and dawn at 22.5°. Model 13 uses 40 and dawn at 21°. The isolated rig throughout this study stays on hatch-3/code with dawn at 22.5°.

The meter projects the same patch positions into each full frame. It checks the hashes of the beauty PNG, linear EXR and pilot-group EXR before measuring. The pilot group includes the actual work lamp. It represents the grouped contribution under the renderer's path classification. The readings include the rest of the harbour, so these rows give context for the need to test at real pixel size. They are separate from the matched fitting comparisons.

| Installed arc | Oil ΔE76 | Aqua ΔE76 | Wet oil Y / pilot group | Wet aqua Y / pilot group | Six marks, fixed / inward |
| --- | ---: | ---: | ---: | ---: | ---: |
| Model 4 night | 60.41 | 35.13 | .355 / .347 | .394 / .373 | 5 / 4 |
| Model 4 dawn | 52.13 | 34.07 | .408 / .348 | .432 / .373 | 2 / 2 |
| Model 4 day | 56.14 | 36.34 | .080 / 0 | .123 / 0 | 1 / 2 |
| Model 13 night | 61.39 | 34.79 | .352 / .342 | .394 / .376 | 4 / 4 |
| Model 13 dawn | 59.22 | 32.81 | .368 / .342 | .431 / .375 | 3 / 2 |
| Model 13 day | 60.14 | 32.41 | .050 / 0 | .087 / 0 | 2 / 2 |

Every RGB sample in both daylight pilot passes is zero. In model 13 by day only five of nine aqua columns meet the colour test, although the level itself still separates by 32.81 ΔE76 at dawn and 32.41 by day. Both the colour width and the fine graduations deserve a final look after integration. The isolated 5120 study had predicted 6/6 in all three inlet views at 1024. The full renders explain the separate native control below.
