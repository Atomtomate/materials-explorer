# Which patches of a submerged stair can the sun reach?

[Conclusions](README.md) · [Reading the edges](HARBOUR.md#t3--counting-four-submerged-steps) · [Sunlight maps](../SUNLIGHT.md) · [Turned landing](../water/TURNED.md) · [Repeat a measurement](AGENT-GUIDE.md#t3--a-submerged-edge-is-missing)

Three different measurements help answer this. First, can a ray from the sun reach the stone? Then, how do waves concentrate the light? Finally, can the observer see a change? The first test uses the turned landing. The wave maps and display comparisons below keep their own earlier geometries. Use each comparison within its stated revision.

## Which paths clear the harbour?

[Compare the paths on the map](../index.html#detail=routes) · [Light transport model and limits](../FOCUSING.md#which-rays-reach-the-sun)

The [harbour test](../bench/occult.py) starts at a sampled point on a tread. It picks a direction on the solar or lunar disc and checks for obstacles twice. One trace follows a straight line. The other bends once at a flat water surface according to Snell’s law. The stone, the source direction and the solid obstacles stay fixed.

**A ray can be missing even where most of the picture agrees.** On the third tread at dawn, these two tests agree on 55,246 of 62,257 rays, or 88.7%. Almost all that agreement consists of rays that hit an obstacle on both paths. Only 191 of 7,135 clear refracted paths also clear the harbour in a straight line. With the sun higher by day that fraction rises from 2.7% to 67.7%.

| Third step at dawn | Refracted path clear | Refracted path blocked |
| --- | ---: | ---: |
| Straight path clear | 191 | 67 |
| Straight path blocked | 6,944 | 55,055 |

**Could another part of the solar disc illuminate the same spot?** I [regrouped the samples by location](access.cjs). For each location I checked whether *any* of its straight paths were clear. The percentages below count the fraction of all clear refracted rays that reach a location where **none** of the sampled straight paths are clear. A location can contribute several rays. The denominator is neither area nor received energy.

| Step | Dawn, Sun 8.2° | Dawn, second grid | Day, Sun 37° | Night, Moon 29° |
| --- | ---: | ---: | ---: | ---: |
| 1 · 0.14 m | 35.18% | 34.76% | 5.12% | 3.21% |
| 2 · 0.35 m | 90.68% | 91.85% | 21.24% | 9.33% |
| 3 · 0.61 m | 97.32% | 96.98% | 31.43% | 15.05% |
| 4 · 0.93 m | 92.02% | 92.38% | 41.21% | 19.16% |

On the third tread at dawn, **1,317 of 4,789 sites** have no straight access yet receive at least one refracted ray. These sites account for 6,944 of the 7,135 open refracted paths. On the second tread, some lost directions have a clear straight neighbour at the same site, so the count falls from 6,732 missing directions to 6,647 without that alternative.

A [concentration multiplier](../focusing.py) or a [shorter absorption path](../chord.py) can change the weight of an existing direct path. Multiplying zero gives zero. At these sites the experiment needs to route light along the bent path to test the missing contribution. Compare straight and bent access at fixed depth and extinction first. Then apply the attenuation on each actual water segment. Keep indirect and sky illumination separate. Do not calibrate an absorption coefficient by making up for a misplaced shadow.

**Can an absorption adjustment rescue the image?** In the `tidal-3` dawn shelf test at 896 × 504, 56 samples, seed 1827, the [shorter segment](../FOCUSING.md#a-separate-test-of-the-length-of-the-water-path) lifts mean Y in the first projected band from 0.16561 to 0.16681. On the third and fourth the values stay at 0.11599 and 0.09259 to five decimals. After adding redistribution, the first falls to 0.16546. The median absolute display change for the latter adjustment is just 0.072 code in the first band and zero in the others. Even the 95th percentile stays zero on the two deeper bands. These [fixed camera masks](../bench/mosaic.cjs) can include reflected sky. The small response agrees with limited access in a straight line. The image alone cannot identify what caused it.

**Scope.** The [counts and source digests](access.json) come from the same grids checked by the [coordinator’s reader](../bench/traces.cjs). Dawn uses a 121 × 47 grid and 13 directions per accepted site, then 133 × 59 and 17. Position jitter and angular sampling change together. Both grids sample a finite disc and can miss a narrow opening. The test treats solids, even thin transparent ones, as blockers. It omits volume boundaries, wave normals, Fresnel loss, clouds, light intensity, bounce and the viewing path. No percentage here predicts image brightness. To repeat from Studio, pass the joint cache directory to `node scenes/tide_gate/synthesis/access.cjs`.

## Does the deeper step always get less sun?

**At dawn, the fourth step receives about 20% more direct light per unit area than the third.** The [direct-light calculation](../bench/sunbed.py) follows the refracted route to horizontal planes 13 mm above the nominal treads, with the finite disc, solid blockers and channel-dependent extinction. These readings omit light scattered back into the beam, diffuse sky, lamps, surface colour and the trip to the camera. They are relative model irradiances.

| Direct light only | Step 1 | Step 2 | Step 3 | Step 4 | Fourth ÷ third |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dawn, level water with no solid blockers | 0.3572 | 0.3197 | 0.2809 | 0.2423 | 0.862 |
| Dawn, level water with harbour | 0.0675 | 0.0400 | 0.0326 | 0.0330 | 1.013 |
| Dawn, harbour with quiet waves | 0.0964 | 0.0424 | 0.0326 | 0.0391 | 1.199 |
| Day, harbour with quiet waves | 4.455 | 3.589 | 2.791 | 2.191 | 0.785 |
| Moon, harbour with quiet waves | 0.2514 | 0.2216 | 0.2032 | 0.1797 | 0.885 |

**Where does the reversal enter?** At dawn the third and fourth planes start with similar surface contributions, 0.628 and 0.642, relative to unobstructed light on a horizontal surface in air. After excluding waves and solid blockers on the air side the figures are 0.126 and 0.189. Excluding submerged obstacles leaves 0.0684 and 0.0958. Water loss narrows the difference to 0.0496 and 0.0594. The deeper plane loses a greater fraction on the underwater path. Its advantage comes chiefly from having more light available at the start of that path. The stages remove contributions in order, so freeing one blocked path need not deliver its full weight to a tread.

**How sensitive is this to sampling?** All [eight grids](incident.json) use a pitch of 8.75 mm. The reported interior excludes a 52 mm margin in the local coordinates. Including the whole footprint gives a fourth-to-third ratio of 1.182 in the main dawn run. Using the seed and sample density of the two flat controls gives 1.220 in the interior with waves. A 22 mm height test gives 1.199 on another seed. This checks the sign for the recorded wave field. It does not show how often the effect occurs at other wave phases. Run `node scenes/tide_gate/synthesis/incident.cjs "$joint"` to [check the binary grids](incident.cjs) against the frozen scene.

### What happens when the sun moves?

Changing only the bearing by a quarter of a degree can reverse which step receives more direct light. The [six directions](bearings.json) use a 0.65° source, the same quiet waves and a 13 mm offset. At each direction I [checked the binary grids](bearings.cjs) again with five border widths. The first direction reproduces the earlier dawn check byte for byte in the light grid, although the scene sources changed. Compare directions within this series.

| Azimuth | Elevation | Step 3 | Step 4 | Fourth ÷ third, 52 mm margin | Range over 0–104 mm margins |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 22.50° | 8.20° | 0.0323 | 0.0394 | 1.220 | 1.199–1.237 |
| 21.00° | 8.20° | 0.0754 | 0.0682 | 0.905 | 0.893–0.913 |
| 21.75° | 6.35° | 0.0548 | 0.0582 | 1.061 | 1.053–1.061 |
| 22.00° | 6.35° | 0.0563 | 0.0535 | 0.951 | 0.926–0.965 |
| 21.00° | 6.80° | 0.0778 | 0.0783 | 1.007 | 0.966–1.046 |
| 18.50° | 5.60° | 0.0815 | 0.0700 | 0.859 | 0.852–0.865 |

At 6.35° elevation the reversal survives all five margins. At 21° azimuth and 6.80° elevation the apparent 0.7% advantage changes sign when the edge is included. Treat that one as unresolved. Even at the original 22.5° bearing, **65% of the third plane and 61% of the fourth** lie below a thousandth of the reference horizontal sunlight. A larger area mean can coexist with a dark majority. These six positions test sensitivity at fixed wave phase. They give no estimate of the fraction of a morning for which the reversal persists.

**How stable is the close call?** With a [second seed and four times the launches](bearing-repeat.json) the 21° by 6.80° comparison gives a ratio of 1.002 at 52 mm, ranging from 0.963 to 1.044 with the margins above. Keep the tie. The other repeated directions give 0.905 at 21° by 8.20° and 0.857 at 18.5° by 5.60°.

The [wave-horizon check](../bench/crest.py) treated one unresolved path as blocked in each 21° repeat, out of more than 1.6 million. A conservative check sends all of that path’s power onto the smaller interior. Bound the surface projection by the maximum slope factor, set transmission to one and divide by the launches per cell and interior cell count. This gives less than 0.000012 added mean Y, below the 0.00016 gap even in the closest repeat. Border choice matters more here. Run `node scenes/tide_gate/synthesis/bearings.cjs "$joint" 2100-820 2100-680 1850-560` for these three repeats.

### Could an omitted cloud explain the reversal?

The sunbed calculation leaves out the harbour’s 42 cloud volumes. I [tested that omission](clearance.py) at all six bearings. For each one, the starting box includes every sampled water column from the lowest possible trough to the highest possible crest. I enlarged the sun’s angular radius from 0.325° to 0.35°. **Every ray in those cones clears every cloud’s density boundary.** The smallest separating margin is 4.89 m, at 18.5° and 5.6°. For the two bearings a quarter-degree apart it is 7.74 m and 7.21 m.

The [density graph](../sky/module.py) sets extinction to zero outside the scaled unit sphere of each billow. Following the [cloud study’s method](../sky/followup/cone.py), I found one plane per billow that leaves the entire ellipsoid on one side, all eight corners of the launch box on the other and every direction of the enlarged disc pointing away from the cloud. The [252 plane checks](clearance.json) store the geometry and the chosen directions. The [independent test](review.test.cjs) reconstructs the planes and checks every margin.

Direct obstruction by this fitted cloud bank cannot explain the change of order. The [surface mist test](#does-the-sea-smoke-block-the-same-rays) treats a separate layer. The bound assumes the measured bank, those launch limits and straight paths through air.

### Does the sea smoke block the same rays?

I [replayed the six sun positions](mist.py) before changing any attenuation. The three stored colour grids on each of four steps match the original values exactly at their saved precision. This leaves 1,122,214 recorded arrivals after the wave and solid checks. Each arrival includes the position at the surface and direction to the sun. Several records can come from the same launch.

**Only the patch near the gate beam is in the way.** Of the eleven fitted T1 boxes it is the only one hit by any of these paths. At 21.75° and 22° azimuth, 8,192 and 2,520 paths enter its box. All miss the occupied ellipsoid. At 18.5° and 5.6°, 215,410 enter the box and 112,614 exceed an optical depth of 10⁻¹⁰. With that mist the third step loses 0.149% of its direct Y and the fourth loses 0.235%. Their ratio moves from 0.85910 to 0.85836. The [graph evaluation](../air/reach/pathcheck.py) used maximum step lengths of 20, 10 and 5 mm. The three estimates agree to five decimal places in the [readings](mist.json).

**Could a missed filament reverse the result?** At the quarter-degree pair, even replacing the gate patch by its largest permitted density profile preserves the ordering at a 52 mm margin. In [the fitted material](../air/wind.py) the density cannot exceed 0.015 times the square of one minus squared radius, in coordinates scaled by (1.75, 3.50, 3.05) m. It vanishes beyond radius one. The largest chord integral for a fixed direction is the central one. Integrating that profile gives an optical depth at most 0.015 × 16 ÷ (15 q), where q is the ray speed in those scaled coordinates. The [bound over the disc](review.test.cjs) leaves at least 95.36% transmission. Even applying the entire permitted loss to just one step leaves the first ratio above 1.011 and the second below 0.998. This covers the recorded paths in wall D. Other wave phases and air placements require new checks.

### What about the air beyond the gate?

This layer changes *how much* direct light reaches the steps. It barely changes *which one wins*. The [distant aerosol](../port.py) starts at Y = 104.5 m, well behind the local mist. With both layers included, steps three and four lose about 15% of their mean direct Y at the original 22.5° bearing, and about 25% at the lowest sun. Near the reversal these losses agree to within 0.15 percentage points between the steps.

| Sun azimuth / elevation | Step 3 loss | Step 4 loss | Fourth ÷ third before air | With both air layers |
| --- | ---: | ---: | ---: | ---: |
| 22.50° / 8.20° | 15.13% | 15.16% | 1.220 | 1.220 |
| 21.00° / 8.20° | 15.31% | 15.43% | 0.905 | 0.904 |
| 21.75° / 6.35° | 22.23% | 22.36% | 1.061 | 1.059 |
| 22.00° / 6.35° | 22.21% | 22.36% | 0.951 | 0.949 |
| 21.00° / 6.80° | 20.66% | 20.76% | 1.007 | 1.006 |
| 18.50° / 5.60° | 24.57% | 24.77% | 0.859 | 0.857 |

The [paired calculations](horizon.json) use a 52 mm margin. At 21.75° the ratio stays above 1.051 over the five tested margins. At 22° it stays below 0.964. At 21° and 6.8° the sign still depends on the margin. A fourfold repeat at another seed gives a ratio of 1.001, ranging from 0.962 to 1.043 as the margin changes.

**Method.** The [path calculation](horizon.py) applies extinction to each surviving ray before accumulating the image. In the outer layer the weight is one up to 13 m altitude, fades smoothly to zero by 42 m and remains zero above. I integrated that cubic through the box, checked against 512 midpoint samples on every 500th arrival, and used the [Cycles 5.2 volume weights](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/svm/closure.h#L1122-L1150) for the three colours. For the gate patch I integrated the clipped polynomial with a four-point Gaussian rule on each polynomial segment. Of 112,690 geometric crossings at the lowest bearing, 112,614 exceed the numerical test’s optical-depth threshold. The two calculations agree within 0.000000001 in normalized mean Y across all four steps and five margins.

These are corrections to the **direct component** in the stated forward model. They keep the same solids, refraction and extinction in water. They omit light scattered back into the paths, additional reflections, diffuse sky fill and the return to the observer. The scene’s full brightness can change differently.

## Does excluding the sun isolate the sky?

On the [first harbour control](../LEDGER.md#two-routes-to-the-same-stone), the patch intended to lose direct sun actually grew brighter. An important check is to compare **the same card at the same position** across the switch. Comparing left with right in only one picture also changes where the observer looks.

I remeasured the [two-card experiment](../bench/uniform.py) on CPU. The first state lets both cards receive the sun. The second excludes the right card from the sun’s receiver list. The [paired readings](cards.json) below are the resulting changes on the same 48 × 48 right-hand patch at 80 samples and seed 1827. Each row keeps the same material, sky and twelve amber emitters through the switch.

| Surface above the cards | Sky ΔY | Sun ΔY | Full image ΔY |
| --- | ---: | ---: | ---: |
| No surface | +0.00014 | −0.10077 | −0.10061 |
| Clear slab, straight shadow paths | +0.09117 | −0.08775 | +0.00354 |
| Clear slab, glass paths throughout | 0 | 0 | 0 |
| Slab with inlet medium, straight shadow paths | +0.07150 | −0.03841 | +0.03319 |
| Slab with inlet medium, glass paths throughout | 0 | 0 | 0 |

With straight shadows the sky group brightens in **all 2,304 right-hand pixels** in both wet cases. The left card gains 0.00436 and 0.00267 sky Y respectively. Subtracting these shifts still leaves +0.08681 and +0.06884 on the right. With inlet water the complete image gains light in 2,232 right-hand pixels and all 36 non-overlapping 8 × 8 means. Reassigning the same total among output groups could not produce that increase.

With the glass path intact, [the decoded linear Y arrays](cards.cjs) stay identical when the link changes. This is a useful negative control. It does **not** make the excluded card a sky-only reference. A sun contribution remains. The [link](https://docs.blender.org/manual/en/latest/render/lights/light_linking.html) specifies the receiver. Here the material separately sends shadow rays through 81% [straight transparency](https://docs.blender.org/manual/en/dev/render/cycles/render_settings/light_paths.html), while other rays use glass with index 1.333.

**Which settings matter?** For the clear slab the side-to-side sky difference was +0.08385 with the right card excluded. It persisted at +0.09158 with the amber fixtures removed. It fell to −0.00329 with the light tree disabled and −0.00017 with a uniform sky. The flat-sky run also changes the environment sampling resolution. Treat it as a different environment setup.

The [second series](cards.json), seed 954 at 126 samples, crosses the [light tree](https://docs.blender.org/manual/en/latest/render/cycles/render_settings/sampling.html) with the presence of the amber fixtures while keeping the exclusion. Enabling the tree increases the right-minus-left sky difference by 0.08963 without the fixtures and 0.08505 with them on the clear slab. In the inlet medium the changes are 0.07151 and 0.06708. With glass throughout the changes stay within 0.0015. The amber sources are unnecessary for this pattern. The second series changes seed and sample count together. Pair each setting with a both-cards frame before inferring how the link interacts with the sampler. Keep the map separate from the complete image for now.

**Does setting a light factor to zero remove that path?** The [four flat-sky runs](influence.json) set transmission, specular, diffuse or volume to zero in turn. Across all five surfaces, every decoded RGB value in the sky, source and combined passes was identical between these four runs. Blender 5.2 [exposes these four controls together for EEVEE](https://github.com/blender/blender/blob/blender-v5.2-release/scripts/startup/bl_ui/properties_data_light.py#L189-L215). In this Cycles test the settings give no evidence of separation. A different switch for transmission visibility also left the sky unchanged in two earlier comparisons. Up to two of 8,192 pixels changed elsewhere by at most 0.0000124 per channel. The [receipts](influence.cjs) show a script change too, so those small differences cannot be assigned to visibility alone.

## Can the light map replace the missing paths?

The [harbour check](../RETURN.md) covers a 64 × 28 patch of the second step at **21° / 6.8°**. Keep it separate from the [selected dawn](../LEDGER.md#ninth-review--finding-the-sun) at **21° / 8.2°**. On the first CPU pair, excluding the stair tops raises sky Y by 0.014371 and lowers Sun Y by 0.000054. Excluding a distant triangle instead leaves all 1,792 sky values unchanged. With the light tree disabled the exclusion of the steps also leaves all sky values unchanged. Neither pair determines the correct absolute sky level.

**A second test removes the straight shadow shortcut.** The unfiltered sun splits into a component whose paths include both diffuse and transmitted rays and a remainder. The components recombine to within 10⁻⁹ in mean absolute Y. But the first component includes other paths that satisfy those conditions. Replacing it with the direct map raises the mean image Y by 0.00553 while **1,119 of 1,792 pixels darken**. The median change is −0.00270. The [pixel comparison](rebound.json) uses the same scene, CPU, seed and 80 samples.

**Would a single gain fix this?** I [normalised the removed and added light](rebound.cjs) to the same total, then summed the positive differences. At pixel scale 53.7% of the light would still have to change position for the images to agree. Even after summing into 8 × 8 tiles, including partial tiles at the edge, 35.7% would have to move. A multiplier cannot fix that spatial mismatch in this frame. Check another seed before estimating how much of it would persist.

This supports the coordinator’s decision to keep the calibrated maps as separate measurements. The [two air layers](horizon.json) change total incident light as well. A correction averaged across a whole tread cannot tell us what belongs in a particular camera patch.

## Which segment of the path absorbs the light?

The [four-card test](../MANIFOLD.md) found a problem with shadow caustics in the absorbing sea. Two parts of the light path change independently here. Move the lamp farther away and the path in **air** grows. Move a card deeper and the path in **water** grows. In this calculation, the loss assigned to the incoming light followed the distance in air.

I checked this a second way. The first calculation takes red and blue in the same picture. Instead, [compare each channel with itself](dilution.cjs) before and after diluting the absorber to 4% strength. This cancels a fixed colour bias in the lamp, surface or sensor. For a homogeneous, non-scattering liquid, [exponential transmittance](https://www.pbr-book.org/4ed/Volume_Scattering/Transmittance) gives the length that would explain the observed loss.

```text
inferred incoming length = −ln(full signal / dilute signal) / (full coefficient − dilute coefficient) − card depth
```

The last term removes the known vertical return to the eye. Use raw values, take the logarithm *at each pixel* and average last. A separate solve for the incident angle at the flat boundary gives the geometric distances to the lamp centre.

| Lamp distance from origin | Card depth | Incoming water | Incoming air | Inferred from red |
| ---: | ---: | ---: | ---: | ---: |
| 6 m | 14 cm | 0.145 m | 6.176 m | 6.176 m |
| 6 m | 93 cm | 0.958 m | 6.113 m | 6.113 m |
| 24 m | 14 cm | 0.143 m | 24.040 m | 24.040 m |
| 24 m | 93 cm | 0.948 m | 24.000 m | 24.000 m |

These examples use 24 samples per pixel. The [six pairs](dilution.json) include the 12 m lamp, two intermediate depths and a second run with a different seed and 37 samples. Across 72 comparisons of channel, card, lamp and run, each based on 768 pixel pairs, the largest mean absolute error against the air segment was below **0.138 mm**. The smallest against the water segment exceeded **5.15 m**. This measures agreement within one synthetic setup in Cycles 5.2.6. Both calculations reuse the same CPU images.

**Does the graphics card make a difference?** In the [three CUDA repeats](../MANIFOLD.md#graphics-check), I [checked all three colour ratios](graphics.json) at full concentration. On the 6 m and 24 m lamps, every card mean recovered from red/blue, red/green or green/blue agrees between CPU and GPU to within 0.0011 mm. With the 8.2° sun, all three channels were zero at the same 3,072 sampled pixels on both devices. Changing the device leaves the failure in place. Both use the same renderer.

**Where to check next.** The 5.2 source [copies the active media to the shadow path](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/integrator/shade_surface.h#L199-L218). The [caustic intersection](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/integrator/intersect_mnee.h#L62-L76) sets up the final segment to the lamp. [Shadow shading](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/integrator/shade_shadow.h#L184-L195) checks for an active volume. One possible explanation is that the air segment inherits water as its medium. Log the endpoints and active medium on both sides of each interface to test that explanation. Until then keep the [coordinator’s decision](../MANIFOLD.md) to leave shadow caustics off for this sea. Moving the boundary or adjusting absorption to compensate would confound later material comparisons.

## Can a landing shade a step we can still see?

The [four landing profiles](../bench/strand/README.md) all leave the same 34,321 inlet pixel centres looking at the stair. Yet the shortest profile, `raked`, blocks **267 of 1,534** straight sun paths to the first tread at 6.8° elevation and **330 of 1,052** at 8.2°. Both use 21° azimuth. With flat refraction it loses only 16 of 2,356 at the lower elevation. Choosing a profile from the camera outline alone would miss this difference.

In the [independent repeat](strand.json), the longer `slip` obstructs zero paths in these counts and in four samples of waves and sunlight. Its maximum rise per unit run is 0.08303 against a minimum solar slope of 0.08662. That geometric guarantee covers straight rays from *q* ≤ 9.28 and *z* ≥ −0.14 m in the four tested discs. The deeper and bent paths rely on sampling.

A cost appears in the water. In the surveyed crop the landing covers 119 reflected directions to the nearest float and replaces another 69 with its own reflection. Together that is **6.1% of 3,097**. All 131 potential glints on the three lamp mantles survive the silhouette test. Whether they stay as bright needs a matched image pair.

### What changes with the wider landing?

The later [Arc and Shell tests](../bench/causeway/README.md#shadow-cost-on-the-four-submerged-treads) use a different geometry from `slip`. The [repeat](openings.json) at 21° / 8.2° shows the cost of Arc. Of the previously open sun paths to visible points on the first step, it closes **191/644** using straight rays and **59/1,015** with flat refraction. Shell closes none of these. It still blocks 17 straight paths to hidden points of step two. With the actual waves the estimate for Arc is a 1.43% loss of first-step power and 0.30% over all four. Counts and power have different weights, domains and treatments of refraction.

**The first float can have more space and a smaller light.** In [the next fit](../bench/causeway/MOORING.md), moving the mark outwards increases the smallest gap over Arc from two pixels to 27. The projected lamp area after glass transmission falls 41%, from 222.77 to 131.15 square pixels. Mean transmission stays close to 90.1%. The lamp appears smaller because it is farther away. The intervening water now allows 41 reflected rays to the mantle in a strip where none did before. This geometry does not establish how bright those reflections will be.

### Does seeing more sun put more light on the stone?

At 21° / 8.2° the [brass sight](../SIGHT.md#four-receivers) increases the visible solar disc from 38 to 107 near-white pixels. Two surveys of direct light on the stair find gains below **0.05%**. The reflected sightline over flat water stays at 277 of 2,049 gate directions. The pilot, the reflection and the four submerged treads see different parts of the gate.

## Can a filter reveal the stair?

A filter changes the light reaching the eye. Above I asked whether sunlight reaches the stone. The [camera experiment](../GLARE.md) keeps the illumination fixed and varies only the first crossing of the water toward the camera. It compensates for the loss of unpolarised light by one stop. Compare the two orientations with the split neutral model at the same compensation.

**What to expect at the dock.** In the [four stone areas](../bench/angle.cjs) the mean angle of incidence for a level surface ranges from 77.0° to 80.7° from the normal. For the component polarised in the plane of incidence, the [mean Fresnel reflectance](glare.cjs) is 26.6%, 23.6%, 19.5% and 15.4% from the first step to the fourth. These are reflection coefficients at an interface. They cannot tell us the fraction of a picture that comes from the sky.

At 77°, the two polarisation components reflect about 15% and 36%. In the simplified model let the effective values in the reflected and transmitted branches be *A* and *B*. The observation is *B + R(A − B)*. If both are equally bright, rotating the analyser changes nothing. If the stair branch is brighter, reducing the reflected fraction makes the image **brighter**. Neither case alters the lighting of the step.

[Fougnie and colleagues](https://pubmed.ncbi.nlm.nih.gov/18319991/) found favourable conditions for reducing skylight near a 45° viewing angle from the vertical. The dock has a much more grazing view. [Mobley’s windblown surface study](https://pubmed.ncbi.nlm.nih.gov/26192522/) includes polarised illumination and repeated interactions between facets. Both can matter here. The scene approximation starts with unpolarised branches and resolves a single crossing at the shading normal.

**What did the three dawn crops show?** In all eight stone-to-mark comparisons, the upright setting gives greater separation both in median linear contrast and in the mean display difference than the neutral or crossed settings. The fourth mosaic illustrates how a bright reflection can reverse a ranking.

| Fourth tread against its mosaic | Neutral | Upright | Crossed |
| --- | ---: | ---: | ---: |
| Linear contrast, using means | 0.404 | 0.374 | 0.497 |
| Linear contrast, using medians | 0.109 | 0.141 | 0.094 |
| Mean separation in display codes | 12.10 | 14.68 | 9.95 |
| Linear contrast after a shared bright-pixel exclusion | 0.097 | 0.121 | 0.079 |

For the last row, I excluded the union of the brightest 1% in each of the three images, with identical locations excluded from all settings. Selecting bright pixels only in neutral favours the other two images wherever a hot sample moved. The shared exclusion restores the median ranking in six of eight regions. Both comparisons on the second step remain sensitive to the estimator. Use the exclusion to test sensitivity. Preserve the highlights in the source.

**Check the average before reading a difference as polarisation.** In the [raw records](glare.json) the mean of the crossed pair differs from neutral by only 0.71% in the glint corridor. The absolute pixel differences total 18.78% of neutral Y. At the fourth stone the two errors are 10.91% and 24.62%. On dry oak and the staff the absolute ratios stay below 0.00001%. A large discrepancy on a few water pixels makes an individual sparkle a poor quantitative probe. This is one seed at 80 samples, cropped from 1,792 × 1,008.

For the three original crops use `node scenes/tide_gate/synthesis/glare.cjs "$joint/lenses-1" dawn`. Compare the crossed average with neutral **in linear light**. Separately compare neutral with ordinary water at the same roughness. Splitting a rough glass closure can itself change a reflection.

## Where do ripples concentrate the light?

**Receiver calculation.** At midday, adding short ripples to the swell concentrates direct sunlight strongly on all four planes. At dawn the same change *reduces* the spread on the deepest tread. A single “more ripples means more contrast” rule fails here. The table gives spatial standard deviation after each tread’s mean has been set to one. The final column compares the two fine-wave patterns at dawn. [Source solver](../bench/photons.py) · [Sampling and checks](../bench/flux.py) · [Eight runs and receipts](ripples.json)

| Depth | Day, swell | Day, swell + ripples | Dawn, swell | Dawn, swell + ripples | Dawn correlation across seeds |
| --- | ---: | ---: | ---: | ---: | ---: |
| 0.14 m | 0.041 | 0.625 | 0.450 | 1.139 | 0.9997 |
| 0.35 m | 0.078 | 0.904 | 0.528 | 0.760 | 0.9974 |
| 0.61 m | 0.116 | 0.786 | 0.458 | 0.467 | 0.9859 |
| 0.93 m | 0.180 | 0.596 | 0.716 | 0.368 | 0.9575 |

Each run used 16,629,860 launch samples and an 8.75 mm grid. Seeds 609 and 907 repeat the fine-wave estimate at the same instant. On the last dawn tread, the mean absolute difference between the two fine maps was 0.0835. The small increase on the third tread and the large reduction on the fourth should be checked over wave phases before generalising. The dawn and day sun directions and disc sizes differ.

A flat surface still gives a small spatial spread, 0.008–0.024. Before rescaling, the flat means on the four planes agree within 0.000024 with the [independently integrated Fresnel transmission](ripples.py), 0.58188 at dawn and 0.96111 by day. Run `python -B scenes/tide_gate/synthesis/ripples.py` from Studio. Add the cached `joint/maps-r2` directory to check the original records.

The original `maps-r2` calculations redistribute direct light within each plane. Setting each mean to one discards differences in total flux between treads. The model omits crest shadows, bulk extinction, secondary paths and the path back to the eye. [Hieronymi and Macke](https://os.copernicus.org/articles/8/455/2012/os-8-455-2012.html) studied the importance of short waves near the surface under ideal focusing conditions. Their results motivate this comparison. They cannot establish the brightness of this stair.

**Can the waves shade one another?** Yes at dawn in the mathematical wave field. For the day key, the greatest possible rate of rise toward the sun is bounded above by 0.471, below the shallowest solar ray’s slope of 0.746. At dawn the slope comparison alone is inconclusive.

A [separate horizon test](crests.py) checks for another crest between each launch point and the sun on the 13-wave surface at time zero. Along a line toward the sun, a farther point screens a nearer one if its height minus horizontal distance times the tangent of elevation is larger. I summed the projected, Fresnel-weighted contributions that reach each receiving plane before interpolation, smoothing or normalisation.

| Fraction of counted weight screened by another crest | 0.14 m | 0.35 m | 0.61 m | 0.93 m | All planes pooled |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sun centre, 2 × 6 mm sampling | 3.20% | 4.03% | 2.15% | 5.47% | 3.53% |
| 12 directions across the disc, 4 × 12 mm | 3.19% | 4.04% | 2.14% | 5.47% | 3.53% |

The [sensitivity results](crests.json) give 3.53% pooled with six disc directions too. The bottom and top points of the solar disc give 4.10% and 3.04% separately. These describe weights used in the approximate map. They do not predict a 3.53% change on the printed stair. For a sharper test, apply the visibility mask before normalising and compare the resulting spatial patterns at the same wave time. To repeat this CPU calculation with NumPy, run `python -B scenes/tide_gate/synthesis/crests.py`.

**Does the 3.53% estimate carry over?** The later wave sets have 26 terms and use the revised tread positions and 0.18 skew. The six-direction horizon check gives **0.171%** of raw weight behind a crest in [quiet, revision 7](maps-r7-dawn-quiet.json), and **0.471%** in [lee, revision 8](maps-r8-dawn-lee.json). The fine-grid centre-ray check gives 0.171% and 0.467%. These are estimates for the wave fields as recorded, before smoothing or scaling. The change from revision 2 mixes layout and wave changes. Comparing 7 and 8 keeps the same layout. To repeat, pass the matching dawn report to `crests.py --brief` at wave time zero.

## Does the pattern reach the camera?

In [the shelf view](../bench/shallows.py) with the fine waves present, adding only the concentration map at 896 × 504, 48 samples, seed 1827 produces median absolute display-code changes of 3.93, 5.57, 3.43 and 2.50 from the first to fourth step. The open-water control has median zero and a 95th percentile of 0.72. This is the `tidal-1/day-ripple → day-focus` comparison. The pattern changes the picture most on the second tread in this view. The [receiver-coordinate calibration](../bench/receiver.cjs) found maximum X and Y errors of 1.70 and 1.58 mm, under one fifth of the 8.75 mm map pitch. That test checks where the lookup lands. It says nothing about whether the surface model predicts the right intensity. A brighter pattern can distract from the edge, so this does not establish improved readability.

**Is it just sampling noise?** In [the second daylight series](pattern.json) at 1152 × 648, 80 samples, I compared the signed change at each pixel on seeds 1827 and 948. The [calculation](pattern.cjs) uses the same fixed areas on both runs. Median absolute changes in display codes are 4.35, 8.78, 7.92 and 5.07 on the first run, then 4.35, 8.85, 7.85 and 5.28. Even on the fourth step, 16,183 of the 18,195 pixels with a nonzero change in both runs agree on the sign. Only 90 of 13,041 open-water pixels changed in both runs and just 46 agreed on the sign. The spatial pattern repeats at this wave phase. Fixed masks can include a different surface where the ripples bend a ray.
