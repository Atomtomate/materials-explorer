# Do the findings hold in the harbour?

[Conclusions](README.md) · [First measurements](INVESTIGATION.md) · [Coordinator’s ledger](../LEDGER.md) · [Case guide](AGENT-GUIDE.md)

| Study | Comparisons | How to repeat |
| --- | --- | --- |
| [T0 · Whole view](#common-baseline) | [Sun streak](#did-opening-the-gate-brighten-the-harbour) · [Cabin and work lamp](#can-a-hidden-source-give-itself-away) · [Clock](#can-the-clock-light-the-deck-without-flooding-the-locker) · [Tenth view](#where-did-the-new-night-light-land) · [Lens](#which-light-puts-a-halo-around-the-buoy) | [T0 instructions](AGENT-GUIDE.md#t0--two-things-look-different-at-once) |
| [T1 · Mist](#t1--breaks-in-the-sea-smoke) | [Far marker](#which-bank-makes-the-far-marker-easier-to-read) · [Ferry](#can-one-sightline-control-a-whole-hull) · [Banks](#where-did-the-mist-move) · [Cliff](#what-moves-if-the-amount-of-mist-stays-fixed) · [Dawn transfer](#does-the-new-bank-dim-the-amber-lamp) · [Beam on water](#does-the-gate-light-reach-the-water) | [T1 instructions](AGENT-GUIDE.md#t1--the-ferry-disappears-in-front-of-a-bright-ribbon) |
| [T2 · Clouds](#t2--the-cloud-edge-and-the-solar-disc) | [Sun access](#does-the-ray-that-grazes-billow-12-actually-lose-light) · [Receiver](#how-much-shadow-does-one-extra-cloud-cast) · [Wave reflection](#which-part-of-the-reflection-can-we-trust) · [Boundary](#what-produced-the-line-through-the-original-tall-cloud) · [Self-shadow](#can-the-cloud-deepen-its-own-shadow-without-becoming-more-opaque) | [T2 instructions](AGENT-GUIDE.md#t2--the-cloud-looks-bright-but-the-sea-goes-dark) |
| [T3 · Stairs](#t3--counting-four-submerged-steps) | [First placements](#corrected-stair-placements) · [Turn](#what-changes-when-the-stair-faces-the-observer) · [Indigo faces](#did-darkening-the-risers-help) · [Shelter](#does-shading-the-reflected-sky-reveal-another-step) · [Inspection lamp](#can-the-inspection-lamp-reveal-all-four-steps) · [Sky isolation](STAIR-LIGHT.md#does-excluding-the-sun-isolate-the-sky) · [Light access](#can-we-restore-missing-light-by-adjusting-absorption) | [T3 instructions](AGENT-GUIDE.md#t3--a-submerged-edge-is-missing) |
| [T4 · Glass](#t4--edge-reflections-and-the-scale) | [Absorption](#did-the-glass-really-turn-amber) · [Shoulder](#which-part-needs-to-move) · [Glint](#can-the-glint-be-restored-without-splitting-the-ticks) · [Rear treatment](#does-a-sharper-edge-mean-more-blue-light) · [Blind trial](#which-part-of-the-selected-glass-does-the-work) | [T4 instructions](AGENT-GUIDE.md#t4--glare-hides-the-compass-points) |
| [T5 · Jewel](#t5--blue-facets-and-the-fitted-signal) | [Excitation](#which-face-actually-receives-the-pump) · [Ivory](#testing-the-fitted-jewel-on-the-ivory) · [Switches](#can-switching-off-more-lights-give-a-poorer-measurement) · [Warm mark](#which-light-paints-the-warm-patch) · [Kite](#did-the-larger-kite-improve-the-edge) · [Bevel](#does-a-dark-bevel-help-at-half-size) · [Projected samples](#how-many-pixels-are-on-the-ivory) | [T5 instructions](AGENT-GUIDE.md#t5--the-star-shines-but-the-scale-appears-unlit) |
| [T6 · Gauges](#t6--reading-the-aqua-column-from-the-side) | [Side view](#the-first-left-hand-night-pair) · [Curvature](#is-curvature-responsible) · [Sleeve](#did-the-stronger-sleeve-lose-colour-or-light) · [Oil bubble](#why-is-the-oil-bubble-dark) · [Reflected lamp](#does-the-lamp-appear-where-the-mirror-predicts) | [T6 instructions](AGENT-GUIDE.md#t6--the-colour-is-clear-but-the-level-is-ambiguous) |
| [T7 · Lint](#t7--fine-suspension-and-individual-fibres) | [Shutter](#does-the-shutter-have-to-extinguish-a-fibre) · [Resolution](#matching-the-aperture-across-resolutions) · [Processing](#when-does-a-fleck-disappear-in-processing) · [Fibre sizes](#which-fibres-should-be-checked-in-a-new-scene) | [T7 instructions](AGENT-GUIDE.md#t7--a-bright-fleck-might-be-noise) |

The first round asked whether each effect exists in its own fixture. This round asks which changes improve the assembled view without losing another useful signal. The coordinator decides which variants to use. The checks below specify how to tell the explanations apart. A proposal remains open until the matching evidence is linked.

## Common baseline

The [air study](../air/reach/lock.json) and [signal study](../signal/globe/lock.json) identify the same 18 harbour sources. The signal lock also includes the renderer adapter. All 19 digests matched the frozen `joint/hatch-3/code` copy when checked. The [day, dawn and night receipts](harbour.json) in `model-3` share that set of 18 sources, a 1024 × 576 inlet camera, 36 samples and seed 1827. The crop studies choose their own cameras and sample counts.

- **Day** has zero local light energy, including the new watch circuit. The daylight view can test the silhouette and material of the unlit star.
- **Dawn** gives mean Star blue 0.2113 and 0.1003 on the predicted ivory regions, a ratio of 2.11. The nearer region wins at all three mask sizes. This preserves the direction found in [the earlier fittings](INVESTIGATION.md#does-the-jewel-still-reach-the-scale-through-the-shell). A separate source toggle below tests the fitted star at night.
- **Night** gives 0.2059 and 0.0992 at the same sites, a ratio of 2.07. The [separate switch-off check](INVESTIGATION.md#can-a-preview-predict-an-actual-switch-off) belongs to an earlier fitting.

**Why do the lamps look stronger after dark?** Their summed contribution to the raw frame is almost unchanged. The natural background falls to about one ninth of the dawn value. The eight groups consequently account for 46.6% of the night image, up from 8.9% at dawn. The fraction is computed over the entire image before the display transform. It is neither electrical efficiency nor a measurement of visibility on the path.

| Frame | Natural mean Y | Sum of local means | Local share | Absolute residual of raw group sum |
| --- | ---: | ---: | ---: | ---: |
| Dawn | 0.38040 | 0.03736 | 8.94% | 2.29 × 10⁻⁸ |
| Day | 0.46835 | 0 | 0% | 4.22 × 10⁻¹⁰ |
| Night | 0.04288 | 0.03737 | 46.56% | 6.33 × 10⁻⁹ |

The [raw group check](groups.cjs) weights the absolute channel differences before averaging. A change to the ratio across moods is descriptive. These three frames vary sun, sky and local switches together.

From Studio run `node scenes/tide_gate/synthesis/track.cjs --host "$frozen"` with `$frozen` pointing to the Studio root of the frozen copy. If the result differs, compare the affected files and identify the revision before pooling results. Do not copy the scene into a topic folder or silently switch to a newer version.

## Combined changes

The [model-4 check](revised.json) of the [joint assembly](../inventory/joint/README.md) combines `wind`, `crown`, `shoal`, `rim55`, `prism` and `cartridge` with revised fittings. This is a check for losses after assembly. Use the individual pairs below to identify a cause. The day frame still has zero output in every local group. At dawn the local share is 8.98%, close to 8.94% in the baseline. Yet the Star group’s whole-frame Y falls by 27.5%, from 0.00403 to 0.00292. At the two fixed scale coordinates mean Star blue changes only from 0.2113 and 0.1003 to 0.2071 and 0.1004. The star’s contribution across the view and its effect on the markings are different goals. At night, local sources account for 48.12% of the image. Natural Y falls from 0.04288 to 0.04036 while the local sum stays near 0.0374. Confirm the exact visible ivory area after the cut has changed.

### Did opening the gate brighten the harbour?

In the [fifth assembly](trials.json) the natural-light mean rises to 2.66 times its value in the fourth. The median pixel gets **28% darker**. To locate the change I measured the [raw Natural pass](glint.cjs) inside a box around the streak on the water. It occupies 2.72% of the image, at x = 840–927 and y = 330–511. Sun position, energy, lens, seed and sampling are unchanged.

| Dawn, 1024 × 576 | Natural mean Y | Median Y | Share of total natural Y in the box | Mean Y outside |
| --- | ---: | ---: | ---: | ---: |
| Third assembly | 0.3804 | 0.1579 | 29.6% | 0.2751 |
| Fourth | 0.3798 | 0.1456 | 34.3% | 0.2563 |
| Fifth | 1.0110 | 0.1052 | 76.0% | 0.2498 |
| Sixth, revised lamp (`model-6b`) | 1.1296 | 0.2243 | 68.7% | 0.3635 |
| Seventh, turned stair (`model-7c`) | 0.9294 | 0.1367 | 71.9% | 0.2684 |
| Eighth, footlight and screen (`model-8`) | 0.9275 | 0.1363 | 72.1% | 0.2664 |
| [Ninth](diagnostic.json) | 1.0345 | 0.1395 | 74.7% | 0.2691 |
| [Tenth](inlet-10.json) | 1.0326 | 0.1386 | 74.8% | 0.2670 |
| [Coast 11](coast-11.json), 22.5° | 1.0324 | 0.1389 | 74.9% | 0.2668 |
| [Twelfth](inlet-12.json), 21° | 1.2692 | 0.1374 | 65.6% | 0.4493 |
| [Thirteenth](inlet-13.json), 21° | 1.0166 | 0.1307 | 56.3% | 0.4567 |

In the fifth view the 590 brightest pixels alone carry 77.2% of the total. The projected solar disc itself carries only 0.47%. I chose the rectangle after seeing the image. [Two other extents](glint.json) place 74.2–79.3% of the total in that part of the frame. The masked region includes sunlight and sky in the water, and some nearby objects. It identifies where the mean changed. It cannot isolate solar photons or predict how bright the streak looks after display conversion.

**Does the same explanation work on a new view?** Keeping the box fixed in the [sixth assembly](../LEDGER.md#fourth-review-and-a-failed-registration) gives a different result. The increase in frame mean is 0.1186. Of that, only 0.0081 comes from the box. **93.2% of the increase is outside it.** Mean Y there rises by 45.5%. The western sky, low cloud, materials and fittings all changed. The raw day check still gives zero in all eight local groups. At night their share is 43.56%.

In the [seventh version](turned.json), local sources account for 3.76% at dawn and 45.97% at night. Their combined mean Y stays within 0.000005 of 0.03629 in both. The fixed rectangle still holds 71.9% of natural Y at dawn. The shift in light share again comes mostly from the background. The stair, wall mist, cloud and signal assembly all changed. These two exposures use one scene revision.

**What changed in the eighth night view?** In [the next readings](screens.json), the local mean falls from 0.03629 to 0.03285. The Pilot group alone falls from 0.01704 to 0.01360. All other local groups together change by less than 0.00001. These are frame totals divided by pixel count. Check what happens on the [deck and rope](../LEDGER.md#a-lamp-has-to-illuminate-something) before reading a lower total as a weaker working light. The eighth `day-test` receipt checks assembly only. The subsequent day exposure uses the same scene sources as dawn and night. All eight powered groups give zero in every channel of every daylight pixel.

The [coordinator’s arm comparison](../LEDGER.md#third-review-and-transfer-to-the-gate) explains why that region deserves attention. The new eastern arc clears 984 of 997 directions from the camera, up from 224, and 348 from the eye mirrored across flat water, up from five. The nested arm, high sky, cloud bank and other fittings changed together in these frames. To attribute the difference to the arm, change the arm alone at fixed wave phase. Keep the same box and repeat the pair on another seed. Test other wave phases separately. Only facets with the appropriate slope reflect a given part of the solar disc toward the observer. The [Cox and Munk sun-glitter study](https://userpages.umbc.edu/~martins/PHYS650/Cox%20and%20Munk%20Glint%20paper.pdf#page=1) explains why flat-mirror access cannot predict that distribution.

**A fixed box at a different bearing.** The original rectangle covers a different part of the solar streak at 21°. In the twelfth and thirteenth frames the sun stays at 21° / 8.2°. Mean Natural Y falls by 0.253 overall. The box’s contribution falls by 0.260 and the rest of the picture offsets 0.007 of that fall. Multiple fittings and the glass changed. For the effect of the sun alone use the [four fixed-geometry exposures](../SUNLIGHT.md#is-the-extra-light-visible-from-the-dock).

#### Did the new water treatment cause the drop?

The [extra dawn frame](bendpair.json) gives a way to separate the changes. Keep the earlier water treatment while moving from model 12 to model 13. Mean Natural Y falls from 1.26923 to 1.01986. Then keep model 13 and change the water treatment. The mean falls to 1.01655. That final change accounts for **1.31% of the total drop** in this order.

At the stair the answer reverses. For each [projected stone patch](../bench/angle.cjs) the median moves less than 1.5% between assemblies under the old treatment. Switching the water in model 13 lowers those four medians by **13.9%, 9.3%, 12.1% and 15.4%**. Discarding the brightest 5% and comparing the remaining means gives losses of 9.1–11.9%. Flat projections include some reflections and mixed surfaces.

The [paired check](bendpair.cjs) holds the new harbour, camera and dawn fixed. It changes several parts of the calculation together. The old treatment uses a straight path for shadows, a wave concentration map and an absorption correction. The new one uses the [glass surface for shadows](../bent.py) with both corrections disabled. To isolate the shadow choice, add the uncorrected `ripple` state with the old straight shadow path. One seed cannot establish convergence.

#### Does a higher local share mean a brighter lamp?

No. In the [thirteenth harbour](inlet-13.json) compare the two water calculations at each hour. The values below come from all nine unfiltered passes. All six exposures use 40 samples per pixel and seed 1827. The seventh receipt, `day-test`, checks assembly only.

| Hour | Water calculation | Natural mean Y | Eight local groups, mean Y | Local share |
| --- | --- | ---: | ---: | ---: |
| Dawn | Earlier · chord | 1.01986 | 0.03457 | 3.28% |
| Dawn | Revised · ripple | 1.01655 | 0.03453 | 3.29% |
| Day | Earlier · chord | 0.37705 | 0 | 0% |
| Day | Revised · ripple | 0.36315 | 0 | 0% |
| Night | Earlier · chord | 0.04178 | 0.03456 | 45.27% |
| Night | Revised · ripple | 0.04080 | 0.03453 | 45.83% |

At night the local contribution falls by 0.10% while Natural falls by 2.34%. That gives the local lights a **larger fraction of a dimmer total**. Each daylight circuit stays zero in every channel. Across the six exposures the largest weighted mean absolute discrepancy between the [group sum](groups.cjs) and Combined is below 5.39 × 10⁻⁸. This checks the arithmetic. The [coordinator’s print comparison](../MANIFOLD.md#which-treatment-reaches-the-harbour) finds a deeper blue channel with the refracting surface. The two water treatments both leave shadow caustics off. For the reason, see the [four grey cards](STAIR-LIGHT.md#which-segment-of-the-path-absorbs-the-light).

#### Which measurements belong to the published pictures?

The [larger set from model 13](desk-13.json) uses the same scene sources as the 1,024-wide `ripple` frames above. The three original PNG digests also match the source images listed for the [published plates](../review.js) at the time of this review. Their 1,152 × 648 exposures use 48 samples per pixel and seed 1827. The earlier ones use 40.

| Larger exposure | Natural mean Y | Local mean Y | Local share |
| --- | ---: | ---: | ---: |
| Dawn | 1.03489 | 0.03464 | 3.24% |
| Day | 0.35983 | 0 | 0% |
| Night | 0.04075 | 0.03469 | 45.98% |

The [fixed box around the dawn reflection](glint.json) carries 55.07% of Natural Y here and 56.29% in the smaller exposure. Both support the same broad conclusion about where the light goes. Width and sample count changed together. Neither the agreement nor the difference isolates resolution. For the [star’s rim](#does-a-dark-bevel-help-at-half-size), the reduced prints instead reuse precisely the same exposure.

### Can a hidden source give itself away?

The [ninth harbour](diagnostic.json) combines the deeper blue stair, shoulder bevel, revised star, mist, falling water and new lamp openings. It uses 40 samples per pixel on the same scene sources in all three moods. Every local group is zero by day. Together they account for 3.12% at dawn and 43.60% at night. The fixed reflection box holds 74.69% of natural Y at dawn. The [seventh review](../LEDGER.md#seventh-review--the-ninth-harbour) treats this as a diagnostic view. The following comparisons isolate two light fittings.

**Light under the cabin.** The [three boat exposures](../LANDING.md#under-the-cabin) keep the total source output fixed. The windows-only treatment puts 0.03002 Cabin Y into the central water patch. Four hidden slats raise it to 0.11579. Three recessed ovals give 0.04947. On the lower hull the slats produce 266 pixels above 0.20 of Cabin Y. The ovals produce none. The [threshold sweep](lamps.json) gives the same conclusion from 0.10 to 0.80. Even at 0.80 there are 196 bright pixels and a run of 12 with the slats. Hiding a lamp from the camera leaves open a route via a reflective hull.

**Light across the flowers.** Adding side openings to the downward slots shifts the [work lamp’s contribution](../LANDING.md#under-the-work-lamp) on 2,622 flower pixels from 0.00817 to 0.04165 mean Y. On the rope the change is only 0.00805 to 0.00817. The source budget stays fixed within this series. The side openings redistribute it.

I [paired the same flower pixels](lamps.cjs) before and after the change. The 263 largest positive changes account for **84% of the added Pilot signal** before losses. In the complete linear image 1,573 of 2,622 flower pixels rise and the median change is just 0.00004. In the processed print 2,464 rise, with a median change of 5.06 codes. The denoising and display steps were applied together. Neither that count nor the small positive differences establish how many flowers receive a direct ray.

#### Can the clock light the deck without flooding the locker?

The [board and clock](../LANDING.md#a-board-opposite-the-signal) add two new sources on Pilot. The [matched night pair](board.json) keeps both objects in place, unlit and lit. Mean linear Y rises by 0.02645 on the flowers and 0.00143 on the planks. The print gains 9.93 and 1.29 codes respectively. The locker material gains 1.92 codes, but the separate 5,720-pixel interior window gains only 0.03, with a median change of zero. That window brightens by 0.27% in raw Y. The [direct-ray screen](../bench/board.py) found no open paths to the sampled fibres. The small residual at the window cannot establish a contribution at any particular fibre. Check individual sites before transferring the shutter result to a new lighting arrangement.

#### Where did the new night light land?

In [the tenth view](inlet-10.json) Pilot carries 20.5% more frame-averaged Y at night than in the ninth, while Cabin carries 24.1% less. All local lights together supply 44.88% of the night image and 3.31% at dawn. The [reflection box](glint.json) still contains 74.85% of natural Y at dawn. The three views share 40 samples per pixel and seed 1827. The sum of the nine light groups matches the full linear image to within 0.00000005 mean absolute Y in each.

The two assemblies use the same `wall` label for **different air fields**. Their source digests match [C](../air/reach/trials/C/receipt.json) in the ninth and [D](../air/reach/rays.json) in the tenth. The landing, water discharge and local fittings changed too. To attribute the new light to the clock or to the boat, use the individual switches and footprints above. The whole view checks how the results coexist.

#### Which light puts a halo around the buoy?

Keep the scene fixed and change only [light spread in the camera](../LENS.md). In a ring 14–24 pixels from the nearest buoy, the mean display value at dawn rises by 42 levels. The extra brightness could easily be mistaken for a stronger signal.

| Model 10 · 1,188 pixels around the buoy | Clear | 12% spread | Natural share of incoming light | Buoys share |
| --- | ---: | ---: | ---: | ---: |
| Day | 129.61 | 140.89 | 100% | 0% |
| Dawn | 101.80 | 143.85 | 72.5% | 27.1% |
| Night | 50.76 | 78.19 | 4.8% | 94.0% |

Clear and spread are means from the display prints. The shares use *only light moved into the ring from outside it* in the unfiltered linear passes. Other circuits supply the small remainder. I [spread the ring mask](spill.cjs) with the same symmetric filter and used the resulting weights to trace the contributions back to the source pixels. Running the filter in the forward direction gives the same linear ring mean.

At dawn the [reflection box](glint.json) alone supplies 65.7% of incoming light from outside the ring. It still supplies 61.3% after denoising. At night the corresponding shares are both about 1%. A similar [night comparison](spill.json) attributes 95% of the light entering the work lamp ring to Pilot and only 34% entering the star ring to Star. Those rings have different radii.

**Day gives the clearest warning.** The buoy circuit is off. With 12% spread the ring’s linear mean *falls* from 1.121 to 1.075, even though 937 pixels brighten. The brightest 12 pixels in the clear image lose 0.0725 Y averaged over the ring. The remaining 1,176 gain 0.0264. The median rises and the display mean rises. A visible halo can come from the camera even when a lamp emits nothing. [Talvala and colleagues](https://graphics.stanford.edu/papers/glare_removal/) measured this kind of internal light transport in real cameras. The four widths here belong to the simulation. No lens was calibrated.

## Harbour tests and findings

### T1 · Breaks in the sea smoke

[Measurement protocol](../air/reach/PROTOCOL.md) · [Harbour crop runner](../air/reach/harbour.py) · [First air controls](INVESTIGATION.md#t1--why-the-ferry-and-the-ribbon-can-both-stand-out)

**What does the unmodified mist cost?** In the [day inlet control](../air/reach/REPLAY.md), seed 1827 at 24 samples, adding T1 to the open channel almost doubles the dark hull’s Y from 0.0543 to 0.1067. Hull contrast falls on both sides, from 0.927 to 0.851 at port and from 0.829 to 0.770 at starboard. The background differs between sides. Combining them gives 0.898 → 0.820.

The far stripe suffers more than the nearer two. At four times the linear sampling, its contrast falls from 0.781 to 0.435, a 44% loss with the original mist. The block estimate gives 0.800 → 0.444. In the inlet image itself the two windows have just **three pixels each** and imply only a 31% loss, 0.847 → 0.586. Use the closer sampling to test the light path and the native image to judge whether a viewer gets the information. Magnifying the native image cannot substitute for the higher sampling.

**What improves at higher sampling?** In the [fourfold daylight pairs](../air/reach/STRIPES.md#what-survives-at-fourfold-scale), the white and blue regions of the far band each cover 60 pixels. Substituting just the camera transmission along each ray would leave contrast near 0.79 on both seeds. The original mist gives 0.435 and 0.432. The blue strip gains far more than that attenuation model predicts. Added light matters, including changes to the light on the paint itself.

Replacing the original mist with wall D increases that contrast by **0.0335 and 0.0330**. I [substituted the two paint readings](scope.cjs) one at a time and averaged the two possible orders. The white readings contribute +0.0349 and +0.0533. The blue readings offset those gains by 0.0014 and 0.0203. In a [four-by-four reduction](scope.json) the net gains shrink to 0.0104 and 0.0115. This separates the terms of a contrast calculation. A smaller output image or a new exposure can give different results.

#### Which bank makes the far marker easier to read?

The answer at night depends on the gate light. The [matched cases](stripes.json) use 1,536-pixel framing, seed 1827 and 24 samples. The white and blue paint windows each span three pixels in a single row. Contrast is white minus blue divided by their sum.

| Far band at night | Original mist | Wall D | Change with D |
| --- | ---: | ---: | ---: |
| Beam off, raw | 0.376 | 0.584 | +0.208 |
| Beam on, raw | 0.295 | 0.225 | −0.070 |
| Beam off, print | 0.350 | 0.379 | +0.029 |
| Beam on, print | 0.272 | 0.070 | −0.202 |

The [Beam group](../air/reach/BEAM.md) explains the reversal. With D it contributes 0.06992 Y at the dark blue mark and only 0.01363 at the white. Removing that group arithmetically gives 0.622 contrast. The actual off exposure gives 0.584. Use the actual switch pair for a close decision.

At dawn with Beam on, D raises [print contrast](../air/reach/STRIPES.md) from 0.015 to 0.073. The [linear calculation](stripes.cjs) instead falls from 0.506 to 0.149 and the block estimate from 0.583 to 0.230. The gain applies to the processed print. The narrow window and single seed leave the paint contrast at finer sampling open.

#### Can one sightline control a whole hull?

The [fitted ray survey](../air/reach/PATHS.md#is-equal-depth-at-one-point-enough) puts the original mid-hull bearing on a brass inlay. Lowering the drift leaves that ray’s direct transmission at 92.63%. Across 2,299 dark enamel pixels the mean instead falls from 95.67% to 92.10%, while the cabin bearing rises from 91.38% to 98.64%. This strengthens the case for changing the scattering direction at fixed density when testing angular effects. Moving the drift changes coverage across the ferry.

For the [angular test](../air/reach/PHASE.md), the scattering weights at g = 0.68 and 0.87 are equal at 17.496°. At the fitted 22.5° bearing, 2,220 of the 2,299 enamel directions favour the broader lobe over the entire solar disc, 26 favour the narrower one and 53 cross the boundary. This predicts single-scatter weight. Which directions actually admit light is a separate check.

**Does mist explain why one strand sits in shadow?** At dawn the [997-direction survey](../air/reach/rays.json) gives the first low strand just 12 clear directions. A point 1.23 m away on the far white band’s bearing has 449. The estimated cloud transmission along the open rays is unity for both. In the wall trial, 0.96% and 37.05% of the green direct term reach those points. That factor of 38.6 breaks down into 37.4 from the fraction of the disc visible and 1.033 from the mean survival of the remaining rays. The harbour geometry explains most of the difference. These are two points in space, before light scatters towards an observer.

#### Where did the mist move?

The [wall trial](../air/reach/WALL.md) reshapes the two banks near the gate. The build check preserves the other nine. The daylight target for version D, set after viewing C, was to lower the outer crest by 15–20 pixels near the first lantern. **The planned brightness-weighted reading missed that target.** The crest drops 10.3 pixels, from row 446.9 to 457.2. The inner crest rises by 4.1. The two sides of the lantern no longer peak on nearly the same row.

The median outer row drops 18 pixels, but that gives a dim column as much influence as a bright one. I [held the six column weights fixed](banks.cjs) and changed only their peak rows. With C’s weights the drop is 9.6 pixels, with D’s it is 10.2. The difference between the planned and median readings mainly reflects which columns carry the most light, even when the weights stay fixed. The [peak locations](banks.json) come from 8 × 6 pixel cells. The decimals describe the averages. Keep the same bank version across moods and use a Beam switch pair at night.

#### What moves if the amount of mist stays fixed?

At the right cliff, [drift F](../air/reach/SHORE.md) reshapes each column while preserving its vertically integrated extinction. The line of sight crosses those columns at an angle. Compare [wall D](../air/reach/shore/F/D-1827.webp) and [drift F](../air/reach/shore/F/F-1827.webp) against the same [open channel](../air/reach/shore/F/open-1827.webp).

The positive response over the 64 × 72 pixel window changes by only 0.29%. Yet in **all 16 columns** the bottom 16 pixels gain a larger share. In 15 the centre of light moves down. The mean drop is 4.55 pixels. I [rebuilt those centres](review.test.cjs) from the [four-pixel cell readings](../air/reach/shore/F/metrics.json). Counting every pixel in the unfiltered images instead, the gains and losses average +0.03078 and −0.02852 Y over the same window. Most of the change cancels in a signed mean. F gives a softer, lower daylight bank. D has the stronger crest and the tested night beam. The daylight crop cannot choose between them across all three hours.

**Did F darken the brass?** In the small rectangle over the eyelet the mean falls by 0.05372 Y. The [surface check](../air/reach/SHORE.md#does-f-darken-the-brass) finds distant stone through the hole. I [regrouped the 208 pixels](../air/reach/shore/eyelet.json) by their centre and sixteen subpixel probes. The 77 clear views of the background account for 76.4% of net darkening. The 41 mixed edges account for 23.0%. The 90 solid metal pixels account for only 0.7%. A foreground window can mostly measure the change behind it.

#### Can one change help the ferry and hide the buoy?

Yes. In the [resolved marker test](../air/reach/PHASE.md#what-the-resolved-marker-shows), increasing the phase parameter from 0.68 to 0.87 in three banks helps the ferry at both hours. At the distant marker the white–blue contrast rises by 0.085 and 0.097 by day but falls by 0.082 and 0.122 at dawn on the two seeds. At dawn the blue stripe’s Natural Y more than doubles on both. The smaller viewing angle to the sun sends more scattered light down that sightline. These crops use the 22.5° sun. The 21° comparison is geometric only.

#### Does the new bank dim the amber lamp?

In the [night pair](../air/reach/TRANSFER.md#what-survives-at-night) Buoys Y at the nearest core stays 5.16769 as bank D changes to F. The right-hand background brightens. That costs **0.052 stops** of separation using mean luminance and **0.203 stops** using medians. Against the upper half alone the loss is 0.148 stops. At [the earlier dawn](../air/reach/TRANSFER.md#what-survives-in-the-dawn-shadow) it costs only 0.006 stops against the full right flank. The [four readings](../air/reach/transfer/metrics.json) hold the other lights on. The source remains visible.

The [new 21° sun](../LEDGER.md#ninth-review--finding-the-sun) is a larger change for this bank. In the [same geometry](../air/reach/shore/sunbreak.json) the fraction of F’s outer optical depth with a clear solar path rises from 3.52% to 9.02% at 8.2° elevation. The change between D and F is just 0.22 percentage points at 22.5° and 0.51 at 21°. The inner window goes from 5.87% to 41.40% in both. These fractions describe clear directions weighted by mist along the view. They omit the light scattered toward the eye. Repeat the image pair before transferring either contrast cost to the new bearing.

#### Does the gate light reach the water?

In the [matched Beam pairs](../air/reach/BEAM.md), the seven other circuits stay on. At night the mean Beam contribution to 222 water pixels inside the cone is 0.02233, against 0.00659 on 205 pixels outside. At dawn the means are 0.02261 and 0.00716. One pixel at (1378, 495) carries more than a quarter of the inner sum at each hour.

[Removing the brightest 5%](beam.json) in each region, rounding up, leaves 0.01231 inside and 0.00140 outside at night. Dawn gives 0.01228 and 0.00157. The [trim](beam.cjs) tests whether the order depends on a few glints. Retain the full sums for energy accounting. The outside window can still receive reflected light. At dawn 64 outside pixels rise by more than 0.005 on switching, yet only 31 have that much in Beam itself. Use both measurements before assigning a rise to the source. These two hours repeat the seed and wave phase.

### T2 · The cloud edge and the solar disc

[Harbour fixture](../sky/followup/fixture.py) · [Solar test](../sky/followup/admitted.py) · [Original cloud results](INVESTIGATION.md#t2--where-the-cloud-sends-the-light)

#### Does the ray that grazes Billow 12 actually lose light?

The [visibility sweep](sun.json) showed that 3,369 of 6,093 admitted rays could encounter cloud. Using the full radial fade instead of the peak throughout the chord gives a tighter lower bound of 0.8653 on mean direct cloud transmission across the admitted directions. The original, coarser bound was 0.8177. Neither bound predicts the mean.

The [CPU density calculation](../sky/followup/optics.py) then evaluates the actual procedural shader inputs. All 6,093 values in the saved per-ray array were 1 at the tested resolution. Mean transmission was also 1 at 32, 128 and 384 midpoint samples per intersected chord. The camera, its mirror and the central water site each returned 1 across 16,384 sampled directions. This supports an effectively clear path in these samples, despite the [geometric overlap](INVESTIGATION.md#what-else-moves-when-the-locker-gets-sunlight). Other shadows and the rest of the marine layer are outside the calculation. The [diffuse receiver](../sky/followup/receiver.py) tests the consequence at the surface.

I repeated the [separating-plane check](../sky/followup/cone.py) for the [first rearrangement](../sky/cumulus.py) and the [later ledge](../sky/tight.py). Both give minimum margins of 6.13 m at 22.5° and 6.43 m at 25° for the protected bundle, including the 4 × 4 m water neighbourhood. Enlarging the physical 0.325° radius to 0.35° for [the visible rim](../sky/followup/OPTICS.md#does-the-cloud-intercept-the-dry-beam) reduces the margins to 5.95 and 6.30 m. Solid structures still obstruct the locker at 25°. A [separate bound](STAIR-LIGHT.md#could-an-omitted-cloud-explain-the-reversal) covers the displaced sun over the stair.

The [two-seed depth test](../sky/followup/OPTICS.md#four-five-or-eight-volume-bounces) separates the high core from the fold. Allowing eight volume bounces instead of five raises the high core of the ledge by 0.60% and 0.58% on the two seeds. The lower fold gains 3.26% and 3.18%. Even on one bank the correction depends on the part being read. For a new outline report both relief along the bank and sunlight admitted through the gap. A volume envelope can touch a ray with little density along it. Separate disc access through solid geometry, integrated cloud transmission, the reflected path off water and brightness seen by the camera.

#### How much shadow does one extra cloud cast?

It depends where you put the meter. The [22.5° receiver](../sky/followup/OPTICS.md#what-reaches-a-matte-receiver) is a white surface under the low sun, with a black sky and no other illumination. Filling the original gap with [one extra lobe](../sky/followup/slot.py) cuts direct light by **84.5% at the mirror point** and by **73.0% at the raised tile**. At a spot that was already in deep shade, (−13, 5, 0) m, the extra loss is only 16.8% of its previous reading. The six baseline measurements agree with the independent density calculation within 0.40 percentage points.

To see how representative those sites are, I [divided the surrounding plane](tiles.cjs) into half-metre squares. After excluding the frame and raised-tile margins, 225 of 1,844 squares receive less than half their clear-sky reading under the original cloud bank. With the gap filled that rises to **1,587**. The wider mean falls 63.0% relative to the original. The [other seven grids](tiles.json) shift the grid by half a cell or use metre squares. The loss ranges from 63.0% to 64.4% across the eight grids, which sample the same image. With the fitted ledge every retained square reaches over 99% of its clear value.

This is direct light on a matte plane. A ripple can send the reflection somewhere else. The earlier 25° study used a different receiver and solar direction.

#### Which part of the reflection can we trust?

Use the [actual waves](../sky/followup/OPTICS.md#what-survives-on-real-waves) with the original opening at 22.5°. Compare the same seed before and after the cloud changes. The streak covers 986 pixels. The other window sits where a perfectly flat sea would return the sun.

| Mean reflected light lost | Seed 1827 | Seed 7319 |
| --- | ---: | ---: |
| Bright streak, extra cloud over the opening | 86.06% | 87.45% |
| Flat-mirror window, same change | 87.34% | 11.21% |
| Bright streak, revised ledge with opening clear | 0.025% | 0.014% |

In the clear-sky control the brightest five samples in the flat-mirror window carry 87% of the total on one seed and 4.5% on the other. The [nine local comparisons](../sky/followup/measurements.json) are steadier. Their median change in glossy Y when the cloud closes the opening is −0.02448 and −0.02462. The large relative difference at a single window is a poor estimate of how the streak changes. The glossy pass combines direct and indirect reflection. Its agreement with the matte measurement on the scale of the loss does not make the measurements interchangeable.

**Does the receiver represent the mirror?** In the original gate the two water paths admit no common directions on an 84,569-direction grid. With the [nested arm](../sky/followup/OPTICS.md#transfer-to-the-later-nested-arm), they share 27,581. That covers 97.8% of what reaches the fixed receiver and 93.4% of what reaches the ideal mirror. The exact centre of the sun clears neither. These are geometry tests on two gates. They do not predict the reflection of a wave.

#### What produced the line through the original tall cloud?

A narrow horizontal line runs across the fifth assembly. On row 39, columns 872–917, the [raw Combined measurement](../sky/followup/accept.cjs) finds a *dip* in median Y against the average of row medians on 37, 38, 40 and 41. It is 22.1% at dawn, 41.3% by day and 39.4% at night. In the nearby interval 923–939 the same measure stays within 1.1% of zero in all three. I checked the [three source frames](trials.json) independently. Two adjacent billows shared boundary planes.

**Can we isolate the boundary error?** The [white-background transmission experiment](../sky/followup/OPTICS.md#why-the-crest-was-cut-in-two) removes direct light and further scattering. I checked the saved density field and reread the two 384-sample crops with the [transmission meter](../sky/followup/inspect.cjs). Across 90 pixels beyond the shared face, the field predicts 0.44928 transmission. The original boundary gives 0.81705. The tightened boundary gives 0.44914. Clear sky gives 1.000 in both. The mean is now close, but the mean **absolute error per pixel** there is still 0.01126. Over the whole crop it falls from 0.02588 to 0.00627. A nearly exact mean can hide local errors.

In the [night repair series](../sky/followup/README.md) at the same seed, `watch-spire-night-5-1827` reproduces the 39.4% dip. The ledge reduces it to 7.7%, the tighter bank to 5.7%. The clear sky gives 0.08%. The neighbouring row reference also gets brighter with the tighter bank, from 0.0593 to 0.0705. A smaller dip alone cannot establish that the revised cloud preserves its shape and illumination.

**Do the stars account for the difference?** Excluding the 17 samples brighter than five times the median clear sky in this window changes the deficits to 39.7%, 11.7% and 5.8% for the original, ledge and tight variants. I repeated the mask at 3, 10 and 20 times the median. The order stays the same. In the matched dawn crops, without masking stars, the ledge reduces the original 22.1% dip to 0.20%. The [fifth review](../LEDGER.md#fifth-review-in-all-three-dimensions) takes the ledge into the assembled test. The [sixth review](../LEDGER.md#sixth-review--the-light-that-reaches-the-observer) accepts the boundary repair. The sharp feature at row 58 farther right also appears in the [density calculation](../sky/followup/README.md) with no coincident boundaries there. Do not smooth every short notch as though it had the same cause.

#### Can the cloud deepen its own shadow without becoming more opaque?

In the [daylight ledge comparison](../sky/followup/OPTICS.md#the-shadow-survives-sky-fill), opacity toward the eye stays at 94.34% on the underside. The estimated share of sunlight reaching first interactions falls from 38.07% to 12.65%. Omitting two rear lobes from the *shadow calculation alone* restores 34.99%, recovering 88% of that loss. The coarser integration also gives 88%. These are first-scatter estimates.

The [complete render](shadow.json) gives a smaller change. The underside loses 43.3% in linear Y and 16.08 levels in the print. The rim loses 2.4% and 0.28 levels. I [shifted each window](shadow.cjs) up to three pixels in either direction. Across all 49 placements the underside still loses 34.9–49.5% in Y, while the blue sky control moves by less than 0.05%. The placements overlap and check location sensitivity only. The new shape also weakens the contrast against the brass, especially at night on the original gate. Check the actual mechanism again after changing the arm.

### T3 · Counting four submerged steps

[Surface model](../water/module.py) · [Harbour crops](../water/assembly.py) · [Lighting calculation](../bench/photons.py) · [First tread results](INVESTIGATION.md#t3--what-the-colour-of-the-shelf-can-tell-us)

**Can we recover the stair by clearing the water?** The [assembled day pair](../water/assembly/meter.json) changes the inlet volume alone. The spring, wave phase and boundary remain in place. The two crops use the same viewing scale.

| [Harbour water](../water/assembly/day-base.webp) | [Inlet volume removed](../water/assembly/day-clear.webp) |
| --- | --- |
| ![Bright stair bands and depth rod in the inlet](../water/assembly/day-base.webp) | ![The lower paving becomes paler while bands are still close together](../water/assembly/day-clear.webp) |

At the fourth edge, clearing the volume increases raw stone-to-tile contrast from 0.146 to 0.208. On the displayed image the same metric changes from 0.0307 to 0.0326. In the first edge it even falls slightly, from 0.0613 to 0.0584. A change to the medium alone does little to separate the four bands in the print.

The [fixed flat-water projections](../water/assembly.cjs) shrink in nominal width from 6.42 px to 3.48 px along the sampled line. The pass split provides a second clue. At the fourth edge, stone minus tile in the transmission passes is +0.4232 in Y. The glossy difference is −0.1781, cancelling about 42% of that separation. At the first edge, the glossy difference instead adds 0.2157. These 81 sites per tread sample a wavy surface using idealised projections. Pass differences describe the image within those masks. They do not measure an optical coefficient.

**Does repainting help every step?** The [unchanged-layout test](../water/ASSEMBLY.md#what-survives-in-daylight) gives the best mean to the finish with the weakest last edge. These are signed display contrasts from four sampling bands, with equal weight per step.

#### Corrected stair placements

The [registration audit](../water/REGISTRATION.md) found that 40 of 240 ceramic blocks moved with the preceding step. The four affected readings below use [replacement images](../water/assembly/aligned/meter.json). I checked their hashes, remeasured the raw and display values and compared the masked areas with the [old versions](../water/legacy/README.md). Mean absolute differences inside the marker boxes range from 5.93 to 12.22 display codes. Outside them they stay below 0.17. All 16 sampled edge contrasts keep their signs and change by less than 0.000274. These strips lie at least 52.9 pixels from the projected boxes. That explains why the edge comparison survives. The old images remain unsuitable for judging the marks.

| Day trial | Mean over four steps | Weakest edge | Third-to-fourth spacing |
| --- | ---: | ---: | ---: |
| Original | 0.0411 | 0.0307 on step 4 | 11.54 px |
| Finish | 0.0966 | 0.0056 on step 4 | 11.54 px |
| [Layout, corrected](../water/assembly/aligned/day-layout.webp) | 0.0214 | 0.0140 on step 1 | 18.57 px |
| [Both, corrected](../water/assembly/aligned/day-both.webp) | 0.0598 | 0.0103 on step 4 | 18.57 px |

**Does the finish work equally well on the two layouts?** On the original layout it raises the four-edge mean by 0.0555 and lowers fourth-edge contrast by 0.0251. On the wider layout the mean rises by 0.0385 and the fourth falls by 0.0065. The average improvement is smaller here, but so is the loss on the last step. The first step alone gains 0.140 on the original and 0.060 on the wider flight. The trial changes liquid coefficients and surface materials together. Repeat the fourth edge with a material-only change at several wave phases before attributing the result to the pigment. A single projected line cannot decide whether a person can count four steps across the whole visible span.

**Can a reflection reverse a comparison?** In the [corrected shelf view](../water/assembly/aligned/shelf-both.webp), all four displayed contrasts lie between 0.120 and 0.160, compared with 0.010 to 0.091 at the inlet. The original fourth edge looks much stronger if we use the raw mean alone. [Reprojecting the 81 positions](shelf.cjs) shows that the five brightest distinct pixels contribute **94.2%** of the original fourth stone sample. Its mean Y is 22.11, against a median of 1.08. Each measurement uses three rows per position. Some positions revisit the same pixel.

Using the two sample means gives fourth-edge contrast 0.912 → 0.356, suggesting a loss. Using the two medians gives 0.075 → 0.383. The **displayed** value rises from 0.032 to 0.145. The [median check](shelf.json) shows why the original fourth step needs a second statistic. Preserve bright paths in energy measurements. The repaired run gives the same direction of change for all three statistics. This 576 × 324 camera samples a different part of each step from the inlet camera.

**Which side is darker?** In the [corrected dawn view](../water/assembly/aligned/dawn-both.webp) the contrasts are +0.168, −0.052, −0.019 and −0.106. In this test negative means the sampled tile is lighter than the stone. Averaging the signed values would cancel edges that have reversed polarity. Report the order at each depth, and check the number of visible strokes independently.

#### What changes when the stair faces the observer?

The [turned flight](../water/TURNED.md#what-survives-real-waves) exposes the vertical faces beneath the mosaic. The tile and face give different clues. By day, the third tile almost disappears against its tread at 0.018 display contrast. The face below it gives 0.128. On the fourth step at dawn the face reaches 0.431, yet the adjacent sun streak runs across its reference patch. In the [shelf image](../water/assembly/aligned/shelf-turned.webp) I can trace four steps. In the [day inlet](../water/assembly/aligned/day-turned.webp) and [dawn inlet](../water/assembly/aligned/dawn-turned.webp) I cannot count all four reliably. A dark band without a legible lower boundary can merge with deeper water. Compare locations and both boundaries before interpreting a high number.

#### Did darkening the risers help?

The [indigo facing](../water/SMALT.md) makes the vertical strips darker. The relevant question for counting is whether a lighter tread separates *each pair* of strips. In each of ten 18-pixel blocks the [meter](../water/smalt_meter.cjs) takes the weakest contrast across those six boundaries. This checks treads two to four against the four upright faces. It leaves out the top tread. I [paired the block scores](review.test.cjs) before applying a cutoff.

| View | Stone | Indigo | What clears 0.05 in the print? |
| --- | --- | --- | --- |
| Dock, seed 1827 | [3 of 10](../water/assembly/aligned/day-turned.webp) | [3 of 10](../water/assembly/smalt/day-smalt.webp) | Blocks 5–7 in both |
| Dock crop, seed 2899 | [2 of 10](../water/assembly/smalt/repeat-stone.webp) | [3 of 10](../water/assembly/smalt/repeat-smalt.webp) | Blocks 5–6, then 5–7 |
| Shelf, seed 1827 | [9 of 14](../water/assembly/aligned/shelf-turned.webp) | [12 of 14](../water/assembly/smalt/shelf-smalt.webp) | Three more blocks clear the cutoff |

At the dock, **all ten scores improve on each seed**, in both linear light and the print. The median display gains are 0.031 and 0.036. Yet the only blocks that pass in either indigo print occupy the same narrow interval, columns 830–883 in the parent. The seventh block on stone sits just above the cutoff on one seed and just below it on the other. The [measured changes](../water/assembly/smalt/meter.json) support a darker, more distinct edge and leave a continuous count of four at the dock unresolved. The crop and full exposure use different borders. Compare changes within each pair.

**Would bringing the stair closer help?** The [translation test](../water/APPROACH.md#what-did-the-crop-settle) moves the landing 120 mm nearer and 55 mm to the left. The deepest face gains contrast, 0.120 to 0.165, but the shared visible span falls from 187 to 163 columns. Within the same eight blocks, the [printed count](../water/assembly/aligned/approach-meter.json) falls from three to one. The linear count stays at three. The original turn and indigo faces remain the coordinator’s choice.

#### Does shading the reflected sky reveal another step?

In [model-9 daylight](../water/shelter/README.md), a blue airship just above the frame intercepts 12.34% of sampled mirror directions, or 7.41% weighted by Fresnel reflectance. Direct glossy luminance over the flight falls 8.54%, total glossy just 2.27%. The [stair under open sky](../water/shelter/open.webp) is the control for [the sheltered stair](../water/shelter/ship.webp). The earlier three-block result used a different harbour.

**All ten local display scores rise. The same six blocks still pass.** In the [fixed sections](../water/shelter/evidence.json), blocks 2, 4–7 and 10 clear 0.05 in both images. Both have eight passes in linear light. At display cutoffs of 0.04 and 0.06 the two images still [agree on every passing block](review.test.cjs), with seven and five passes respectively. Slide the 18-pixel window one column at a time and the passing positions rise from 82 to 99 of 163. The longest run extends from 59 positions to 67. Adjacent windows share 17 columns.

There is a visible cost. On [the mist below the gate](../water/shelter/profile.png), a 60 × 3 patch loses 16.64 luma codes. I would keep the open sky. The ship buys a little more room for the eye to follow the same steps while casting a shadow on a subject of the air study. The dawn check was geometric only.

#### Can the inspection lamp reveal all four steps?

| [Grille in place, lamp off](../water/lantern/compare.html) | [Lamp on at night](../water/lantern/README.md) |
| --- | --- |
| ![Dark submerged bands and an amber buoy reflection](../water/lantern/night-dark.webp) | ![A blue patch across the lower steps, strongest left of the amber reflection](../water/lantern/night-lit.webp) |

**The strongest gain is on the deepest tread.** With the model-10 camera, water, grille and other lights fixed, its contrast against the face below it rises from 0.364 to 0.555 on the print and from 0.299 to 0.606 in linear light. The first three displayed contrasts fall. The mean gain across 37,813 flight pixels is 0.01323 in raw Y and 0.01326 in the Buoys group. The [open hood](../water/lantern/METHOD.md) also changes the tint and aperture. Use only the powered and unpowered versions of one fitting for a switching claim.

The familiar six gaps pass in 8 → 9 of ten printed sections and 7 → 7 before processing. To include the top step, [follow the waves](../water/lantern/registration.py) and require all seven gaps to exceed 12 display codes and all four tread medians to exceed 55. On the fixed grid, the first condition improves from 1 to 4 of 14 sections. **None clears both conditions.**

**What did the grid miss?** I [moved the 18-pixel window](lantern.py) one column at a time across the very same prints. Of 246 eligible positions, none passed both conditions in the dark. With power, 13 passed, starting at parent columns 743–755. They all overlap. The original grid starts at 740 and 758 in this area, missing this one narrow interval. [Changing the width](lantern.json) to 12, 24 or 36 pixels finds the same small region. The lamp can reveal local detail. A reliable count along the whole stair remains unproven.

For a new wave phase reproject the eight surfaces before testing this interval and the rest of the stair. At the old dawn bearing, reducing the setting from 68 to 8.5 cut the largest mean increase in a 12 × 8 patch from 58.9 codes to 10.7. Recheck the new 21° dawn for clipping and changes to the depth staff. Leave the fitting dark by day.

#### Can we restore missing light by adjusting absorption?

On the [turned landing at dawn](STAIR-LIGHT.md#which-paths-clear-the-harbour), straight and refracted paths agree on 88.7% of the rays tested at the third step. Most of the agreement is shared shadow. Of the rays that do get through after bending, 97.3% reach sites where *every sampled straight path* is blocked. A second grid gives 97.0%. Shortening the optical path can brighten light that gets through. It cannot supply an absent path. These figures measure geometric access at a flat surface.

**Does the water make every deeper step darker?** The [direct-light calculation](STAIR-LIGHT.md#does-the-deeper-step-always-get-less-sun) finds that at dawn the fourth step receives about 20% more direct light per unit area than the third. More rays reach it through the harbour before water loss takes its share. Without solid blockers under flat water, the fourth receives about 14% less. The reversal depends on the [sun’s position](STAIR-LIGHT.md#what-happens-when-the-sun-moves). At a lower sun angle, changing only the azimuth from 21.75° to 22° changes a 6% advantage into a 5% deficit.

**What if the light reaches the stair but we still cannot see it?** The [camera filter comparison](STAIR-LIGHT.md#can-a-filter-reveal-the-stair) tests reflection at the last water crossing. In all eight comparisons of the stone against its inlay or vertical face, the upright setting gives the largest mean difference on the print. On the fourth mosaic the mean **raw** contrast instead favours the crossed setting. Neither changes how much light reaches the stone.

**Can we see the pattern from the waves?** On the earlier shelf, short waves strongly increase the [spatial variation of direct light](STAIR-LIGHT.md#where-do-ripples-concentrate-the-light) at midday. With the low dawn sun the deepest plane shows the reverse. In [two daylight renders](STAIR-LIGHT.md#does-the-pattern-reach-the-camera) with different seeds, the second step shows the largest median change on adding the map, 8.78 and 8.85 display codes. The pattern repeats at that fixed wave phase. The edge can still be hard to read.

**Viewing test.** Project the near and far edge of each tread into the original inlet frame. Compare their pixel spacing with the width of the marking. If the clear reference already merges the last two marks, test projection or edge width before increasing transmission. Hold wave time and the key fixed for a comparison of markings. A tally needs the correct number of strokes and a visible gap to the adjacent step. Test concentration of direct light on the receiver separately, conserving the incident flux and checking the flat limit.

#### Can calmer water make the steps harder to see?

Yes. The [wind shelter trial](../water/lee/README.md) compares ten sections with seven stone-to-face differences each. In the transmitted light alone all **70** have the intended sign with either wave treatment. Adding the first-surface reflections reverses **3** with the original ripples and **16** when the short waves disappear. Even counting only changes from at least +0.05 to at most −0.05 in linear Y gives 1 versus 12. The reflected share of the reading grows only from 69.4% to 72.3%. Where those reflections fall explains the loss of edges better than the small shift in average brightness.

**What the lamp fixes.** At [21° dawn](../OPENINGS.md#the-submerged-inspection-light), going from off to full adds about 13.7 display levels at the deepest step but only 0.08 at the upper one. The two deepest means move closer together. The coordinator kept the original ripples and the full lamp at dawn and night. The separate [visitor camera](../water/RESUME.md) has yet to demonstrate four readable courses.

### T4 · Edge reflections and the scale

[Shell trials](../glass/probes/run.py) · [First glass results](INVESTIGATION.md#t4--contrast-can-improve-while-the-chart-darkens)

**How much of the star’s blue can the wall absorb?** A central ray from the jewel crosses one 16 mm wall. A ray showing the distant background through the pole crosses two. At 460 nm, [N-BK7](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/SCHOTT-N-BK7/c/glass-SCHOTT%20N-BK7%C2%AE) retains 99.55% internally on one crossing, compared with 94.80% for [N-SF11](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/N-SF11/c/glass-N-SF11). The corresponding two-wall figures are 99.10% and 89.88%. These are [glass references](../glass/GLASSES.md). The locked design has no bulk tint.

As a check, raising the 10 mm catalogue values to the power 1.6 instead of raising the 25 mm values to 0.64 changes each one-wall estimate by only 0.031 percentage points. At green, including the two bare surfaces changes the story more. First-pass power through one wall is 91.46% for N-BK7 and 83.36% for N-SF11. The single-face reflection rises from 4.24% to 8.05%. Use the one-wall calculation for the central jewel and keep the natural background in a separate pass.

#### Did the glass really turn amber?

The [split-material calibration](../glass/GLASSES.md#a-cavity-that-turned-amber) gave 26.55% blue through a nominal 16 mm flint wall where the ray prediction was 94.80%. Applying the corresponding attenuation rate to a uniform path gives an equivalent thickness of about **398 mm**. This only diagnoses the scale of the discrepancy. In this fixture, copying the same shader into a second material slot made the renderer continue absorption into the cavity. With one material shared across the shell, transmission is 94.7985% against 94.7977% predicted.

With the [corrected chart](../glass/review/measurements.json), raising the index with absorption held at zero lowers contrast under glare from 0.494 to 0.333. Adding flint absorption at the high index lowers the star’s blue another 5.26%, yet the contrast changes by less than 0.001. The interface accounts for most of the contrast loss in this test.

#### Which part needs to move?

Shifting the start of the [24 cuts](../glass/shoulder.py) from 50° to 55° while holding the chart at a 35° camera orbit restores the right-hand ticks from 10/15 to 15/15. At a 40-code threshold, 25 of 151 scan lines had two bands. None do after the shift. Moving to 60° gains no more ticks. Right-hand contrast at 55° is 0.8784, almost the smooth shell’s 0.8786. The [oblique chart](../glass/REVIEW.md#how-far-to-move-the-cuts) tests this particular sightline.

The [harbour crop](../glass/REVIEW.md#the-actual-jewel-at-the-jetty) supplies a separate constraint. The displayed star edge stays near 0.154 for all three shoulders. In a 451-pixel region near the sun reflection, raw mean Y jumps from 0.411 to 21.05 at 55°, while median Y changes only from 0.260 to 0.271. A concentrated glint can dominate the mean without spoiling the central star. Repeat the glint with another seed before treating its intensity as stable.

**Is the blue jewel easier to recognise?** With the shoulder held at 55°, the [daylight finish trials](../glass/review.html) give three distinct effects. These readings come from the [same edge and flank windows](../glass/probes/measure.py) at seed 1827. The blue difference is in display codes.

| Surface treatment | Raw edge contrast | Display contrast | Blue difference |
| --- | ---: | ---: | ---: |
| Original film, outside only | 0.441 | 0.154 | 37 |
| Original film on both front faces | 0.456 | 0.163 | 44 |
| Lower-index film on both | 0.471 | 0.175 | 51 |
| Lower-index film and satin rear | 0.353 | 0.092 | 53 |

At fixed two-face coverage, the lower-index design changes both index and thickness, from 1.38 at 99.64 nm to 1.23 at 111.79 nm. Roughening the rear to 0.24 gives two more blue codes yet roughly halves the displayed edge contrast. Look at the outline and internal facets alongside colour. These RGB trials cannot supply a UV transmission curve.

The [open-air control](../glass/review/plates/light-day.open-air.webp) illustrates a harder ambiguity. With the shell removed, the raw edge contrast is lower than with the clear coated window, 0.418 versus 0.471. The display reverses their order, 0.216 versus 0.175. The cliff is still behind the jewel when the shell is gone. Check the backdrop and the display transform before adding a stronger film.

#### Can the glint be restored without splitting the ticks?

In the [dawn return trial](../glass/REVIEW.md#a-narrow-dawn-glint), brass intercepts the reflection expected from the smooth pole. Eight small outer faces offer another route. At the predicted return, 10 of 28 pixels now exceed 235 in the print, up from zero. The display contrast at the star edge changes from 0.42485 to 0.42461. The separate double-bevel trial reintroduces 23 split profiles. These results belong to a 22.5° sun. Move the sun or eye to check the useful range of the single outer return.

#### Does a sharper edge mean more blue light?

In the [daytime rear-finish trial](../glass/REVIEW.md#a-hint-of-foliage-beyond-the-tips), changing from the clear treatment to the cool 0.080 finish raises print contrast from 0.175 to 0.227. The dark edge in linear Y drops 20.1% and the bright edge drops 1.7%. The edge stands out more because its surround darkens. The separate blue difference falls from 51 to 39 codes and the ledge retains half its original local variation. This finish uses a tinted surface. Keep it separate from the bulk absorption experiment.

#### Which part of the selected glass does the work?

After the [blind review](../LEDGER.md#after-opening-the-key) I [rechecked all twelve prints](rear.py) in model 9. Two changes can be tested independently. The cool rear surface combines a tint and a roughness of 0.080. The second change adds one bevel per octant. The 55° shoulders stay in place.

| Fixed cut | Day, edge | Night, edge | Dawn, edge | Dawn, eastern glint |
| --- | ---: | ---: | ---: | ---: |
| Clear | 6.13 | 98.34 | 53.43 | 152.6 |
| Cool rear | 21.05 | 107.06 | 68.08 | 153.3 |
| Bevels | 6.13 | 98.33 | 53.43 | 255.0 |
| Both | 21.05 | 107.06 | 68.07 | 255.0 |

**The rear separates the points. The bevel catches the sun.** Edge here is inside minus outside mean luma on the two [contour strips](../glass/blind9/measure.py), in display codes. With both changes, the daylight interior loses 1.33 codes while the exterior loses 16.26. The difference increases at every point in all three views. Beyond the tips, a separate patch looks bluer even as its mean blue falls from 173.23 to 168.20. Red falls further, from 114.29 to 91.38.

The glint is the maximum over just 11 pixels at 22.5° dawn. Both bevel peaks reach the display ceiling. These [measurements](rear.json) leave their relative radiance unresolved. The coordinator chose [both features](../glass/cool_return.py) for all hours. The other reviewers preferred the quieter clear choices at night. Keep T5’s adjacent RGB distances separate from these strip means.

#### Does the glint survive the new sun?

**Yes, in the tested crop.** I [registered the two 16-bit prints](aim.py) by full sensor coordinates after the blind review. The same nine of eleven centres exceed 220 at 22.5° in model 9 and at 21° in [the fitted model-12 trial](../glass/aim12/README.md). None of the 71 neighbouring centres exceeds 220 in the new view.

Apparent size and brightness tell different stories. In the [same eleven pixels](aim.json) the raw median Y is 39.0 in the earlier sample and 217.7 in the later one. Eight then nine printed values reach white. The host, bearing, border and sample count changed together. A peak at 255 conceals that difference.

On the model-12 geometry alone, an ideal mirror misses the new sun by at least 1.45° from its centre, outside the 0.325° radius. A [rough surface](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) distributes reflection across directions. The [single-scatter model](../glass/aim12/meter.py) gives about 30% of its former response at 21° on the same host. This calculation omits the surrounding scene. Test the two bearings in the same complete assembly before attributing any change in rendered radiance to the bearing.

### T5 · Blue facets and the fitted signal

[Excitation study](../signal/globe/ULTRAVIOLET.md) · [Globe fixture](../signal/globe/rig.py) · [First signal results](INVESTIGATION.md#t5--three-meanings-of-glow)

**How much of a 365 nm beam could cross one wall?** The [T5 calculation](../signal/globe/uv.py) starts from [SCHOTT N-BK7](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/SCHOTT-N-BK7/c/glass-SCHOTT%20N-BK7%C2%AE). The reported internal transmissions through 25 and 10 mm imply 98.13% and 98.09% through 16 mm using exponential attenuation. With both boundaries included, the calculated normal-incidence first crossing gives 89.56% bare, 91.05% with the idealised film and 90.17% with an absorbing film proxy.

The proxy’s gain is just **0.62 percentage points** over the bare wall. It uses [optical constants tabulated for a 44 nm evaporated MgF₂ film](https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/main/MgF2/nk/Rodriguez-de%20Marcos.yml) at the scene’s 99.64 nm thickness. Substituting its real index at fixed thickness costs 0.60 points relative to the design. Adding its extinction coefficient costs a further 0.28. This is a material sensitivity calculation, with no measured coating on the fictional vessel. The [directional trace](../signal/globe/beam.py) gives a more important constraint.

#### Which face actually receives the pump?

For the wider cut, all 10,122 rays reaching the stone from the dawn key and all 10,305 from the day key cross bare glass. The front film has no leverage over that first pass. Transmission on those paths averages 89.54% at dawn and 89.55% by day. Relative to the [bare stone at each angle](../signal/globe/ULTRAVIOLET.md#what-actually-crosses-a-wall), delivery is 72.67% and 86.27%. That ratio changes partly because the stone itself presents a smaller area to the day beam.

At equal incident beam irradiance, multiply those ratios by the corresponding projected areas of 15,398 and 13,205 mm². The effective collecting areas are about 11,190 and 11,392 mm². The day advantage then shrinks to **1.8%**. The coarser 144 × 144 grid yields 2.4%. The small net change hides a redistribution. Above the midline the effective area rises 19.5%, from 6,041 to 7,218 mm², while below it the area falls 18.9%, from 5,148 to 4,174 mm². The same directions of change occur on the coarser grid. This comparison assumes equal irradiance normal to the two collimated 365 nm beams. The scene provides no measurements of solar UV or charging efficiency.

The planned blade also needs an angle check. With a level front beam the blocked lower half receives zero direct delivery. Raising that source by 6° restores 78% of the lower half’s blade-free value. Both directions keep the top fully exposed. A bright lower half under a tilted beam would be weak evidence of stored light.

#### Testing the fitted jewel on the ivory

The `night-old-off-1 → night-old-on-1` [exposures](../signal/globe/run.py) differ only in the star source, with the remaining seven circuits on. In a 576 × 576 crop from a 2048 × 1152 frame at 36 samples and seed 1827, the two predicted ivory circles of radius 0.26% of parent width contained 88 pixels each. The on-minus-off blue gains were 0.19699 and 0.09982. The lit frame’s Star group gave 0.19712 and 0.10043. Across the three [original radii](INVESTIGATION.md#does-the-jewel-still-reach-the-scale-through-the-shell), the measured difference ratio stayed between 1.97 and 2.00. The [local comparison spot](../signal/globe/frames.cjs) at (710, 105) changed by only 0.000003 in blue. The corresponding dawn pair gives gains of 0.19963 and 0.10306. Its near-to-far ratio stays between 1.93 and 1.95 across the same three radii. Both pairs preserve the ordering from the earlier isolated controls.

**Does the revised star keep the light on the ivory?** At night the [prism pair](witnesses.json) gives gains of 0.18673 and 0.09538 at the same fixed circles, 5.2% and 4.4% below the original. At dawn its gains of 0.18714 and 0.09498 are 6.3% and 7.8% lower. In both moods the near patch still gains about twice as much as the far one. The [prism variant](../signal/prism.py) changes the facet geometry, surface properties and emission strengths together. A [switch test](witnesses.cjs) isolates the effect of turning on that particular source. It cannot apportion the change among those design choices.

**Which change repeats?** At night on seed 7643, the prism again gives a lower near gain, 0.19376 versus 0.20379, with a much smaller loss farther away. Across both seeds and all three radii the reduction at the near spot stays between 4.9% and 6.0%. At the farther spot it ranges from just 0.03% to 6.4%. The evidence for a roughly 5% cost is much stronger near the star.

**Do the traced marks agree?** The [fitting study](../signal/globe/GLOBE.md#did-the-ivory-gain-light) followed the actual mesh to 153 inner and 150 outer ivory pixels. Blue rose at every one of the 303 pixels in all six pairs. Across the two night seeds the prism retains 94.7% of the original near gain and 95.1% of the far gain. That agrees with the near result from the smaller circles. The outer estimate is more sensitive to the aperture. The 303 neighbouring pixels describe the area covered. The independent repetition is the second seed.

#### Can switching off more lights give a poorer measurement?

In the [four night exposures](../signal/globe/readings.json) of the original cut, subtract the star-off from star-on at the outer mark twice, first with the other seven circuits off, then with them on. All four use seed 1827 and 36 samples.

| Other circuits | Blue gain in the image | Blue attributed to the star | Change in natural blue |
| --- | ---: | ---: | ---: |
| Off | 0.11723 | 0.10024 | +0.01699 |
| On | 0.10022 | 0.10055 | 0.00000 |

The apparent loss of 0.01701 on lighting the harbour almost vanishes after accounting for the difference in the sampled natural field. The two Star readings differ by just 0.00031. A common seed did not keep the sky estimate fixed in the isolated pair. [Check both differences](review.test.cjs) before attributing a physical interaction to the lamps. One set of four exposures cannot measure the uncertainty in either subtraction.

#### Which light paints the warm patch?

The [pilot lamp supplies 85% of red](../signal/globe/GLOBE.md#which-reflections-belong-to-the-star) in the warm patch at harbour resolution. Making the ivory black in the enlarged view extinguishes almost all the blue spill on the two marks, yet 83.5% of the patch’s red remains. The [reflection trace](../signal/globe/mirror.json) finds a path from the lamp via one or both glass walls at 101 of the 112 pixel centres. This is a count of available paths. It cannot divide the observed brightness between the two reflections.

#### Did the larger kite improve the edge?

In the [size experiment](../signal/size/REPLAY.md) the two stones have equal total outward RGB budgets. Five of the six face radiances changed. Keeping the original radiances on the larger cut would raise outward blue by 7.19%. Compare the two complete designs at the same budget.

**Light delivered.** The [night switch pairs](kite.json) from the model-4 camera give blue gains of 0.18650 and 0.09825 on the inner and outer ivory marks with the prism, then 0.18776 and 0.09563 with the kite. The 32 inner and 38 outer pixel centres are identical between cuts. Both stones light the marks. The [second seed](../signal/size/repeat.json) reverses the outer difference in Star blue, from −0.00229 to +0.00074. Widening the stone has no consistent effect there.

**Would redirecting the same light help?** The [two-seed night switch](../signal/size/README.md#repeating-the-night-comparison) gives 0.18862 / 0.09726 on the inner and outer marks for the prism, 0.18965 / 0.09640 for the uniform kite and 0.20318 / 0.10084 for the split rear. Redistributing the rear emission improves both readings on both seeds. In the first print the extra blue amounts to only 0.78 and 0.76 codes. Preserve the uniform case as the comparison for a change of size.

**Separation of faces.** The kite covers 497 new pixel centres. I [restricted the comparison](kite.cjs) to 335 Ice and 328 Deep centres belonging to the same material in both cuts, with all four axial neighbours inside both stones. The difference of median printed lumas rises from 45.67 to 57.20. Requiring those neighbours to share the same face material leaves just 14 and 17 centres and reverses the order, 96.98 to 92.51. The broader sample supports stronger separation. The small interior sample limits that claim.

**Silhouette.** With the local glass, mount and jewel sources unchanged from model 7c to 8, median RGB distance over 490 edge crossings falls from 42.74 to 32.40 display codes. The 354 distinct inner pixels move by a median of 7.48, the 361 outer neighbours by 27.33. Keeping the old centres and substituting only the new neighbours numerically gives 32.16. This arithmetic explains how much the surround can change the score. It cannot isolate a particular wall or lamp. For the [passive edge experiment](../signal/edge/REPLAY.md), use the ninth view’s own baseline of 31.64, with 86 crossings below 15.

#### Does a dark bevel help at half size?

It depends on which part of the edge matters. The [passive finish trial](../signal/edge/README.md) keeps the geometry, lighting and emission fixed in model 9. On both daylight seeds the cobalt rim is **darker** than its neighbours and cuts the number of weak crossings by about half. The pale rim is lighter.

Several crossings share an inside pixel. I [counted each centre once](bevel.cjs) and asked how often *every* direction to the background is weak. Here weak means a distance below 15 in 8-bit RGB. There are 354 boundary centres and 490 neighbour pairs.

| Daylight, 1,024 wide · seeds 1827 / 7643 | Kite | Pale | Cobalt |
| --- | ---: | ---: | ---: |
| Weak crossings | 86 / 92 | 70 / 72 | 41 / 46 |
| Centres with any weak neighbour | 79 / 88 | 69 / 70 | 38 / 44 |
| Centres with only weak neighbours | 38 / 41 | 32 / 36 | **5 / 4** |

At 512 wide the [second check](bevel.json) compares median colour difference in Oklab. Each output pixel covers four samples. Classify it as stone if at least two of the four fall inside. **Pale leads on all 16 daylight comparisons** across both seeds, four grid positions and two averaging methods. The lowest Pale median is 0.0799. The highest of the alternatives is 0.0737. I averaged either the display codes directly or their [linearised sRGB values](https://www.w3.org/TR/css-color-4/#color-conversion-code) before converting to Oklab. These two methods reuse the same prints.

The mask matters more than that choice of average. Require three stone samples instead of two and Pale leads in 10 of 16 comparisons. Under the original two-sample rule, Cobalt leads in five of eight night comparisons on the one night seed. The weak native edge and the typical half-size edge are different targets. Review both at the intended size before carrying the finish into a later fitting. None of these colour distances measures a viewer’s ability to identify the star.

#### How many pixels are on the ivory?

The [coordinator’s samples](../LEDGER.md#eighth-review--the-tenth-harbour) started on a 2,048-pixel-wide view. Project the [153 near and 150 far positions](../signal/globe/sites.json) onto the 1,024-wide view and they occupy just **49 and 44 distinct pixels**. Some receive more weight than others. I [preserved those weights](ivory.cjs) to reproduce the ledger and then removed them to check the conclusion.

| Tenth harbour · Star blue | Near | Far | Near ÷ far | Distinct pixels only | Native 32 and 38 centres |
| --- | ---: | ---: | ---: | ---: | ---: |
| Night | 0.19759 | 0.10140 | 1.95 | 1.95 | 1.98 |
| Dawn | 0.21097 | 0.10128 | 2.08 | 2.02 | 2.13 |

The near mark carries roughly twice the blue in all three readings. In the [three small circular apertures](ivory.json), the ratio ranges from 1.85 to 2.23 at night and 2.04 to 2.12 at dawn. The narrowest aperture reverses which hour gives the larger ratio. The glass, shoulder and jewel sources match between the ninth and tenth versions. The masks come from the earlier registration. These are source contributions on camera paths through the assembly, including reflections. Use the actual switch pairs for the separate question of whether the jewel lights the ivory.

### T6 · Reading the aqua column from the side

[Gauge study](../fluids/study.py) · [First gauge results](INVESTIGATION.md#t6--colour-blur-and-the-reading-line)

**Measured references.** The [sample calculation](../fluids/LIQUIDS.md) extrapolates the relative channel losses of the fresh lubricant in [Lopez et al., Table 5](https://www.mdpi.com/1424-8220/18/7/2015) from a 1 mm cell to the 56 mm oil bore. At the centre, blue transmission relative to red is 0.164, or 0.135 with the alternative reflection correction. The designed oil gives 0.0099. The rendered amber is a much stronger filter than this reference. The two estimates test interface assumptions and cannot bound all real oils.

At 36 mm, [Prahl’s methylene blue data](https://omlc.org/spectra/mb/mb-water.html) for a 10 µM solution predict 0.0407 transmission at 614 nm versus 0.0228 for the designed aqua. The [reference script](../fluids/liquid_proxy.py) samples three wavelengths. The tube walls, bore, path direction and lighting still matter when reading the image.

#### The first left-hand night pair

In the [stock](../fluids/plates/host/night-left-stock.webp) and [curved](../fluids/plates/host/night-left-arc.webp) views the aqua reading rises from 0.00474 to 0.24518. Oil rises from 0.04761 to 0.19092. The original upper portion of the aqua tube already produced a strong light-to-dark transition. A test based on finding the level alone would have missed the loss of colour in the dark column.

| Stock cartridge | Curved backing and lit scale |
| --- | --- |
| ![Backlight visible beside the aqua tube, with dark liquid and a dim scale](../fluids/plates/host/night-left-stock.webp) | ![Aqua and amber fill the two lower tubes against the brighter scale](../fluids/plates/host/night-left-arc.webp) |

At the detailed crop size all six sampled ticks pass the [study’s separation test](../fluids/host-meter.cjs) with either arrangement. At a simulated 1600 px gate the count rises from four to six. At 1024 px neither version passes any tick. The two smaller sizes use the parent pixel footprint in the detailed print. They are estimates pending a native render. A pass requires both signed contrast of at least 0.25 and a lightness difference of at least 10. These are screening criteria for this instrument.

**Does the left-hand failure come from the viewing angle?** The two oblique views have almost the same aqua Y with the arc, 0.2452 at left and 0.2443 at right. Yet the specified 1,024-wide grid gives zero visible graduations at left and six at right. I [shifted the sampling grid](registration.cjs) across one pixel in 80 × 80 equal increments, holding each high-resolution print fixed. Each trial moves the grid by the same amount at every mark. The unshifted counts reproduce the study’s meter.

| Night view | Original grid, stock → arc | Mean count over [6,400 alignments](registration.json), stock → arc | All six with arc | None with arc |
| --- | ---: | ---: | ---: | ---: |
| Left | 0 → 0 | 0.92 → 4.42 | 54.7% | 11.4% |
| Front | 1 → 6 | 1.17 → 5.17 | 41.9% | 0% |
| Right | 2 → 6 | 1.12 → 4.89 | 58.7% | 2.0% |

At 1,600 pixels the arc passes all six marks at every tested alignment from all three positions. Halving the grid density changes the mean by at most 0.026 marks in either size. The percentages describe a grid sweep. A human reading test would require separate evidence. The 1,024-wide result is sensitive to pixel placement. For a stronger test, require the gaps above and below a stroke to pass separately. At 1,024 pixels the all-six rates with the arc fall to 45.8%, 31.0% and 53.5% for left, front and right. At 1,600 pixels they remain 100% in this sweep. I averaged square areas of decoded display pixels. A [renderer’s reconstruction filter](https://pbr-book.org/4ed/Sampling_and_Reconstruction/Image_Reconstruction) can change the result. Render at the intended size and shift the projected marks by a fraction of a pixel before changing the lamp again.

**Do the lighting conditions change the diagnosis?** For all [18 gauge exposures](../fluids/host-measurements.json), the unshifted counts agree with the study. The [six dawn and day pairs](registration-light.json) again give six out of six at every tested 1,600-pixel alignment with the arc, even with separate checks on each side. At dawn on the left, its default 1,024-pixel alignment fails every mark, yet 3,473 of 6,400 alignments pass all six. By day at the front it passes all six on the default grid and only 2,427 of 6,400 overall. A single grid can make the same design look unusually good or unusually poor.

The new design can also improve reading when it darkens a liquid. In the front daylight view, wet aqua Y falls from 0.19088 to 0.12215 while the mean number of separated marks rises from 0.54 to 5.10 at a simulated 1,024 pixels. In the dawn view from the right, aqua Y rises from 0.00934 to 0.25262 and the mean count improves from 0.81 to 4.92. The colour and the fine markings need separate checks.

The [new cartridge](../fluids/CARTRIDGE.md) maintains the total emitted power budget in scene units. It reallocates about 5.3% to the rule and changes backing curvature, emission profile, stroke width and illumination together. This pair can assess the package. To isolate curvature, first match power on each backing, keep the old rule and use a common profile. Then test the rule at fixed backing geometry.

#### Is curvature responsible?

From 30° left, only 11.1% of [horizontal rays](../fluids/intercepts.py) across the aqua tube reach the original flat strip through liquid. Bringing it closer takes that to 89.3%. Bending the same length at that distance *reduces* coverage to 81.8%. Widening the arc to 102° gives 100%. On the right, the corresponding values are 10.4%, 82.1%, 79.7% and 100%. Proximity explains much of the recovered coverage on its own.

**Does this extend above the liquid?** I [traced all four interfaces](bore.cjs) directly. The filled cases reproduce the six published views, including the oil tube. Above the aqua fluid the same wide panel covers only **60.8% from the left, 73.0% from the front and 60.4% from the right**. Some rays now undergo total internal reflection on their first encounter with the glass–air wall. In this ideal section the fraction is 1 − 18/21, or 14.3%. Others pass through but miss the arc.

For a uniform panel of unit radiance, [direct readings](bore.json) from the left including the four [Fresnel transmissions](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) give 0.508 above and 0.879 below, **before dye absorption**. I propagated the two polarisation components separately, then averaged them. Quadrupling the 20,000 sample count changes any coverage or transmission estimate by less than 0.00004. These horizontal paths exclude the meniscus, bubbles, housing, reflections and actual lamp pattern. Check the gas space separately when testing a sleeve. Keep the liquid edge and the projected marks in view.

#### Did the stronger sleeve lose colour or light?

The [sleeve](../fluids/DEPTH.md) puts slotted filters and openings in front of the curved lamps. The unfiltered lamp output is fixed. On the night view from 30° left, all three versions pass the study’s level-edge test. They differ greatly in how much of each bore shows the intended liquid.

| At night from the left | Oil columns passing | Aqua columns passing |
| --- | ---: | ---: |
| [Arc alone](../fluids/plates/host/night-left-arc.webp) | 72/72 | 47/47 |
| [16.5% sleeve](../fluids/plates/host/night-left-sleeve.webp) | 16/72 | 24/47 |
| [45% sleeve](../fluids/plates/host/night-left-light.webp) | 71/72 | 47/47 |

I [separated the four requirements](sleeves.cjs) on the original prints. **Lightness alone eliminates 55 of 56 failed oil columns and 22 of 23 failed aqua columns** behind the dense sleeve. Every sample has the expected hue. Even lowering the L* cutoff from 20 to 15 rescues only nine oil and eight aqua columns. The 45% sleeve retains the counts above over the full [15–25 range](sleeves.json) in that view.

At [dawn from the front](../fluids/plates/host/dawn-front-sleeve.webp) **all 16 aqua failures instead come from low chroma**. The identical pass/fail test can diagnose different problems. A useful next comparison is the same front dawn view with the 45% filter, keeping the slots, glass and lamps fixed. The lighter filter has so far been tested at night.

#### Why is the oil bubble dark?

The [camera trace](../fluids/POCKET.md) predicts total internal reflection from 0.681 to 1.0 bubble radii, measured by closest approach in the oil. Within that region the reflected ray can still meet the lamp. From the front, just 2.26% of rays in the 0.681–0.90 band reach the panel, against 79.49% in the outer tenth. In the [same two bands](../fluids/pocket-meter.cjs) the observed Y values are 0.043 and 0.295. Turning away from the backlight can produce a dark band beside a bright rim within one reflection regime.

A **different** bright ring can form after one bounce *inside the gas*. With the assigned oil index of 1.46945, a parallel beam gives this forward path at 0.611 radii, inside the critical radius. [Senegačnik and colleagues, figure 3](https://pmc.ncbi.nlm.nih.gov/articles/PMC8027904/) observed comparable positions in PEG and water under collimated illumination. The [gauge trace](../fluids/pocket.py) omits this internal bounce. Its lamp is extended. At 1,600 pixels the gap between the two predicted radii spans only about 0.2 vertical pixels on the main pocket. The distant view cannot establish that the internal ring appears. In a close-up, cover a narrow sector of the opal panel and check whether darkening follows the predicted reflected rays in both views.

#### Does the lamp appear where the mirror predicts?

The [wire support](../fluids/VESSEL.md) aims a reflection of the existing work lamp at the oil bubble. I used the predicted footprint and [shifted it](collector.cjs) five pixels each way in a 3 × 3 grid on the original 5,120-wide night view. The centre gained 0.150 to 0.684 in linear Y. The largest increase among the 48 neighbouring readings was under 10⁻⁸. The area weights span just 0.92 pixel in the inlet and 0.84 from the left, distributed over six and three pixels respectively.

| Change from the offset lens without a mirror | Inlet ΔY | Left ΔY | Changed fixture pixels, inlet / left |
| --- | ---: | ---: | ---: |
| [Solid mirror](../fluids/vessel-plates/night-front-return_cell.webp) | +0.642 | +0.671 | 488 / 239 |
| [Wire, 45% reflection](../fluids/vessel-plates/night-front-splitter.webp) | +0.150 | +0.328 | 277 / 65 |
| [Wire, 90% reflection](../fluids/vessel-plates/night-front-polished.webp) | +0.553 | +0.684 | 316 / 93 |

These [paired readings](collector.json) separate a local glint from the cost of the new fitting. The wire with 90% reflection changes fewer surrounding pixels than the solid mirror at **all four** ΔE76 thresholds tested (4, 8, 12 and 16). The table uses 8, in patches of 2,440 and 1,794 pixels. A change can be desirable. Only the two wire cases hold support geometry fixed. One seed at 24 samples cannot rank the two brightest left views. Check the actual viewing size before calling this tiny return visible.

### T7 · Fine suspension and individual fibres

[Assembled locker](../bench/locker.py) · [Isolated controls](INVESTIGATION.md#t7--the-shutter-darkens-more-than-dust) · [Fleck IDs and admitted rays](sun.json)

**Shutter pair.** In the assembled [22.5° locker](../bench/locker.py), closing the shutter took shaft Y from 0.01983 to 0.00283 (−85.7%). The equal strip above went from 0.00250 to 0.00223 (−10.8%). I measured Combined before display in the two [projected strips](../bench/locker.cjs), 17,712 pixels each, at 1440 × 810, seed 1827 and 112 samples. The isolated 25° shaft fell 90.5%. The difference in percentages mixes a new field, a different sun direction, window placement and a change of scale. Attribute the change within each pair to the shutter.

**Does opening the shutter brighten the timber, the fine suspension or the individual fibres?** Using the same [six harbour controls](../bench/locker.py) gives the following shaft means. The last column subtracts the closed value from the open value before rounding.

| Contents of the locker | Open Y | Closed Y | Gain from opening |
| --- | ---: | ---: | ---: |
| Clear air | 0.0008372 | 0.0008366 | 0.0000006 |
| Fine suspension alone | 0.0197911 | 0.0027923 | 0.0169988 |
| Suspension and 234 fibres | 0.0198277 | 0.0028321 | 0.0169956 |

The mean response to opening is already present with the suspension alone. Adding the fibres changes it by about −0.000003, far too small to interpret from a single seed. Individual fibres can still give bright points. The empty locker is a useful control for the claim that the shutter simply brightens the surface behind the shaft.

#### Does the shutter have to extinguish a fibre?

No. At the 31 visible sites with a ray to the sun’s centre, 30 show a repeatable opening response but only three fall below threshold with the shutter closed. An illuminated particle can scatter other light after direct sun is blocked.

For each [projected site](aperture.json), first subtract the suspension-only image with the same shutter position. Sum Y in a 2.25-pixel radius. Require both open seeds to exceed 0.025. The last column also requires the weaker open value to exceed the closed value by more than 0.025. [Recalculate the counts](aperture.cjs) from the eight verified exposures.

| Solar access | Sites | Both open readings above threshold | Also falls to threshold or below when shut | Also dims by more than 0.025 |
| --- | ---: | ---: | ---: | ---: |
| Sun centre | 31 | 30 | 3 | 30 |
| Solar rim only | 21 | 19 | 4 | 8 |
| No sampled direction | 181 | 103 | 4 | 1 |

The last two columns test separate conditions on the repeatable sites. Removing overlapping apertures leaves 29 of 30 centre sites with a repeatable excess and three going dark. Doubling the threshold raises the original count going dark from three to 13, while the excess count changes only from 30 to 29. The size of the decrease is more informative here than complete darkness. Only one closed seed exists. The mounted camera and pixel footprint differ from those in the isolated 25° experiment.

**What lights the fibres behind the shutter?** The [fitted light groups](../dust/fit_light.json) sum to 2.62571 in the paired lint-minus-suspension signal over the 31 centre sites. Natural contributes 2.62549, or 99.992% of the signed total. The powered groups together contribute 0.000218. In the [individual records](../dust/fit_light.csv) none of these sites has an absolute net powered contribution above 0.00013. This isolates a weak role for local lamps in the tested crop. Natural includes the sky and indirect sunlight. Separate those two paths before assigning the remainder.

#### Matching the aperture across resolutions

The original sum above 0.025 gives 27 sites at full width and eight at half width. Each reduced pixel averages four original pixels. Keeping the same numerical floor on an unscaled sum silently raised it fourfold. Multiplying by the represented area alone restores 26. The original radius of 2.25 output pixels also covered twice the angle after reduction.

With [equal angular apertures and fractional edge pixels](../dust/APERTURE.md), **the same 26 of 31 sites pass at both sizes** on two radii and all four alignments. Fleck 216 was just above threshold with the native whole-pixel mask. Weighting the boundaries moves its signal from 0.02518 to 0.02295. Natural still supplies at least 99.94% of the signed sum. These counts require knowledge of the positions and a matched frame without lint. They say little about spotting fibres by eye in one image.

**Does 26/31 transfer to the new dawn?** The [197-direction survey](../bench/wetfoot/README.md#cpu-check) of 234 lint fibres with the brass sight fitted gives 24 centres open to the solar axis at 21°, down from 31 at 22.5°. Yet the number of admitted directions through the whole harbour **rises** from 4,311 to 5,049 out of 46,098. The [repeat](openings.json) gives 21.88 and 25.63 equivalent fully illuminated fibres respectively. The 97-direction [gate test](../SIGHT.md#four-receivers) gives 21.65 and 25.61. A centre can lose sunlight while other fibres gain a larger share of the disc. Recheck the matched open and shut images at the new bearing before reporting a fleck count.

#### When does a fleck disappear in processing?

In the [isolated resolution trial](../dust/resolution.py), a 720-wide exposure at 128 samples competes with a 1,440-wide one at 32 samples per pixel and the same framing. The [local contrast measure](../dust/transition.py) asks how many of 26 direct sites exceed their immediate surround by 0.010 linear Y in **both** seeds, 173 and 881. The earlier paired test subtracts a separate no-lint picture and integrates over an aperture. It can detect light that no longer forms a distinct point.

| Processing of the same high-resolution pair | Sites with a repeatable local peak |
| --- | ---: |
| Full resolution | 25 / 26 |
| Average each 2 × 2 block | 20 / 26 |
| Denoise first, then average | 16 / 26 |
| Average first, then denoise | 5 / 26 |

I matched [site IDs](../dust/transition.csv) across the four possible starting positions of the 2 × 2 blocks. Twenty pass at every offset, and only one additional site passes at any offset. All five sites that survive denoising last also survive denoising first. The 16-to-5 difference persists at thresholds of 0.0075 and 0.0125. By comparison, the native 720-wide frame gives 19 before denoising and nine after. These thresholds describe local image structure. An aperture-specific claim still requires the separate shutter test.

#### Which fibres should be checked in a new scene?

At fixed projected outline area, the [narrower size distribution](../dust/TRANSITION.md#change-the-material-keep-the-projected-area) retains the original 19 detections at 720 pixels and adds sites 5, 135, 140 and 216. **All four additions disappear after denoising.** The filtered count still improves from nine to 15 because more of the original sites survive. Splitting the original clumps into loose fibres leaves just three repeatable peaks though the mean contribution changes little.

At the harbour’s 22.5° bearing only two of the four additions, 5 and 216, retain a centre path to the sun. Sites 135 and 140 receive just 40 and 68 of the 197 sampled directions. Keep them separate from the direct centres. Include 203 to check the largest glint.

**Does narrowing the range of sizes help at the fitted bearing?** Try the [two blind pairs](../dust/blind/index.html) before reading the [coordinator’s assessment](../LEDGER.md#a-blind-reading-of-the-dry-locker). For each of 31 centres I checked whether a weighted peak exceeds its surrounding ring by more than 0.010 linear Y on **both** seeds, 1827 and 948. This [local difference](../dust/fit_compare.py) measures a different property from the subtraction of the air-only frame above. None of the 283 blank positions passed twice in either design or processing state.

| Parent width | Original → graded, before filtering | Original → graded, after filtering |
| --- | ---: | ---: |
| 1,440 | 30 → 31 | 20 → 26 |
| 720 | 25 → 28 | 18 → 25 |
| 360 | 12 → 18 | 11 → 18 |

At 720 pixels the [three additional peaks](../dust/fit_open.csv) are 5, 131 and 216. All three fall below threshold on at least one seed after filtering. The seven additional filtered peaks lie elsewhere. Thus the original observation about *which flecks survive* repeats in a different arrangement.

That apparent improvement also depends on the threshold. In the [same raw table](aperture.cjs) at 720 pixels, raising it to 0.040 gives 11 → 17, while 0.080 gives 4 → 3. At site 203, the weaker of the two seed readings falls from 0.209 to 0.133. The narrower distribution adds moderate peaks at the cost of the brightest. The [mounted study](../dust/FIT.md) retains the irregular arrangement in the harbour at all sizes. Keep any reduction demonstration labelled separately. The coordinator’s blind reading records one observer’s preference.

## Recording a result

For each question link the trial and control, identify the revision, and give the reading on a target and on its control. State the view and one quantity that could still change the interpretation. Report conflicts with the first study. The [coordinator’s ledger](../LEDGER.md) is the source for adoption and the next assignment.
