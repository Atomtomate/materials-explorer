# When does lint look like haze?

[Phone strip](phone.png) · [Compare the material and resolution tests](plates/detail.webp) · [Original locker](README.md) · [Scores](transition.json) · [Per-fleck readings](transition.csv)

**Recommendation.** Keep the original geometry in every reproduction of the harbour. Use the higher-resolution raw close-up to show the lint. When noise reduction is necessary, apply it before reduction. The later [integrated study](FIT.md) confirms the benefit of the narrower size range for a separately labelled demonstration of reduction. [Inspect the blind pairs](blind/index.html).

![The same patch and light, comparing original, higher resolution, reduced, denoised, size graded and loose fibre](plates/detail.webp)

## Which flecks survive?

The following are recurring **local contrast** detections in two static frames of the isolated 25° fixture. Full means a clear centre plus all 12 clear rim probes. Partial has a clear centre and some rim obstruction. Rim means a blocked centre but at least one clear rim probe. Shadow has none. These groups describe the original anchors throughout. The direct group is full plus partial. OIDN denotes Open Image Denoise.

| View | Full / 16 | Partial / 10 | Rim / 21 | Shadow / 186 | Direct / 26 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 720 raw | 12 | 7 | 3 | 6 | 19 |
| 720 → 360 | 5 | 2 | 0 | 0 | 7 |
| 1440 raw | 15 | 10 | 12 | 29 | 25 |
| 1440 → 720 | 12 | 8 | 4 | 11 | 20 |
| 720 OIDN | 7 | 2 | 0 | 1 | 9 |
| 1440 OIDN → 720 | 10 | 6 | 2 | 7 | 16 |
| 1440 → 720 then OIDN | 4 | 1 | 0 | 0 | 5 |
| Narrower clumps, 720 | 14 | 9 | 8 | 2 | 23 |
| Loose fibres, 720 | 2 | 1 | 0 | 0 | 3 |

All 19 native direct detections recur in the high-resolution print and survive reduction. Fleck 0 joins them on reduction. Twenty survive every half-pixel bin shift. The horizontal shift changes the number of direct centres crossing the threshold in just one seed from zero to four. This is pixel-grid sensitivity even with the pose fixed. For fleck 203, first-seed local contrast goes from 0.292 at 1440 to 0.153 in its 720 reduction. The angularly normalized paired integral barely changes, from 0.867 to 0.868. A smaller peak can carry almost the same total light.

In the 720 raw print, median absolute contrast changes between seeds are 0.00304 across the 26 direct centres and 0.00092 across the shadowed 186. At 1440 they rise to 0.00897 and 0.00288. After reduction they fall to 0.00212 and 0.00106. Measured against the 0.010 criterion, there are **zero false positives** on the 283 empty backboard tests in either seed for all views. The largest no-lint contrast on that grid was 0.00404. None of the 233 projected centres passes in the corresponding no-lint frames either. The grid samples a dark recess, so these rates do not apply to a bright brass edge.

## Change the material, keep the projected area

The tests use the same material lobes and unchanged fine volume. They match summed projected outline area before overlaps to within 0.01% of 136.27 px² at 720. Matching area does not imply matching mass, self-shadowing, illuminated fraction or total brightness.

**Narrower range.** As a proxy for a felt brake releasing more evenly sized clumps, move each log length halfway toward the median, scale width and fold height in proportion, then restore total area with a single scale. No selection by brightness or distance to the shaft. Centres and orientation stay fixed. Lengths change from 0.38–1.68 mm to 0.61–1.29 mm. All 19 original detections remain. The four originally unstable paired readings, IDs 5, 135, 140 and 216, now also pass the local test in both seeds. The paired test rises from 21 to 26. At 360 the local count improves from 7 to 13. At 720 with OIDN it improves from 9 to 15.

Fleck 203 falls from 0.146 to 0.094 local contrast at seed 173. The direct median absolute variation rises slightly to 0.00342. Two direct centres now cross the local criterion in just one seed, versus one originally. The treatment improves legibility without establishing a general anti-flicker effect. The [follow-up](FIT.md) tests the integrated 22.5° sky.

**Loose fibres.** Split each clump into tapered ribbons with measured-model widths of 18.4–21.9 µm, maintaining the parent orientation and spreading them over approximately 5 mm. There are 4,317 pieces. This deliberately extreme disaggregation tests width and spread together. The original points become small streaks and a few soft specks. Only three of the original 26 centres still stand out in both prints. The others can distribute light beyond their original measurement disk.

Over the common image rectangle [280,639) × [105,284), average lint-only ΔY changes from 0.000096 to 0.000098, but the brightest seed-averaged pixel drops from 0.240 to 0.047. The root of the cross-seed spatial covariance falls from 0.00248 to 0.00093 at pixel scale. Averaging over 24 × 24 cells brings both near 0.0002. This estimates repeatable texture while discounting uncorrelated noise. The ribbons are still clustered. They do not reproduce the continuous shaft on their own. Its measured source is the separate scattering volume, which remains in the no-lint plate.

## Blind test in a fresh scene

The public module stays unchanged. After the usual dust build, apply the following single optional step on the test arm only, before saving or rendering. Leave the original arm alone. The fixed area calibration comes from the isolated camera. The call never consults the active camera, adds no objects and changes only the lint vertices. The geometry test compares those vertices with the actual narrow-range experiment. It also checks field and control visibility with the camera removed.

```python
from scenes.tide_gate.dust import sorted_lint
sorted_lint.apply(scene)
```

The [completed blind comparison](blind/index.html) uses the same 22.5° light, seeds, camera and display settings across treatments. The [fit report](FIT.md) separates the visibility measurements from the recorded aesthetic decision.

## How much cotton is this?

The real material reference is loose textile debris, in a brief puff just after the hoist moved. [González-Pleiter et al., Table S1, specimens 3–5](https://rosal.web.uah.es/pub/Viable%20microorganisms%20on%20fibers%20collected%20within%20and%20beyond%20the%20planetary%20boundary%20layer.pdf#page=13) report three airborne cotton-cellulose examples 16.7–21.9 µm wide and 393–511 µm long. They sampled at altitude. This is a scale reference from three examples. It supplies no particle distribution for a locker. At the close aim distance those widths span about 0.034–0.044 px across a 720 px image. The median original **clump** is 326 µm across, roughly 0.66 px before foreshortening. Fleck 203 measures 1.665 × 0.843 mm. Each diamond stands for multiple fibres.

The model is deliberately concentrated. The 38.25 L gross pocket holds 234 modelled clumps. Even using that whole volume gives about 6,118 clumps/m³. [Dris et al.](https://pubmed.ncbi.nlm.nih.gov/27989388/) measured 1–60 individual airborne textile fibres/m³ indoors. There is no one-to-one conversion between those fibres and a local burst of clumps. In a separate scale check, [Wang et al.](https://acp.copernicus.org/articles/18/2119/2018/) report peak fine-particle scattering around 5,074 Mm⁻¹ during a mineral dust storm. That is 0.005074 m⁻¹, about one sixty-ninth of the model's 0.35 m⁻¹. Different material, averaging volume and spectrum preclude using that as a cotton calibration. The volumetric veil and clump count are artistic choices and should stay confined to the recess.

## The two suns

The isolated 25° test aims down a clear line to the sky. The parent’s frozen [hatch-3 survey](#reproduce-the-extension) (`survey.json`) samples 197 directions per clump across the solar disc **in the assembled scene**. [The local extraction](transition.json) records the source hashes, blocker totals, fleck IDs and directions. The original locker module and frozen copy have identical SHA-256 `4bb5e3248934f6fac57b3dfe6f63f11d20c756d6757f10db60d1c48d42e4ed7b`. The joint survey SHA-256 is `91b87fd463d956eeea1a0d82162417179e11dfdda375803793dc5efebc7665e0`. I used the parent’s survey without rendering its scene.

| Dawn at 8.2° elevation | 25° | 22.5° |
| --- | ---: | ---: |
| Sun centre clears louvre | 26 | 31 |
| At least one sampled ray clears louvre | 47 | 52 |
| Sampled rays clear louvre | 5,457 | 6,096 |
| Sampled rays also clear distant solids | 0 | 6,093 |
| Fleck 203, after louvre / after distant solids | 181 / 0 | 197 / 197 |

Nineteen centres are common to both angles. Seven lose the central ray and twelve gain it. At 25° the water towers intercept 5,390 directions and the gate intercepts 67. At 22.5° just three hit the gate. Shutting the louvre blocks every sampled ray. Fleck 203 projects near (1090, 470) at 1440 × 810. The counts omit attenuation by clouds and secondary light. The material tests below use the original 25° fixture throughout.

In the parent’s `model-3/dawn.png` the dark opening and spool read beneath the blue pedestal and amber gauges. The line remains clear under `model-3/day.png` and the recess is subdued in the earlier `model-2/night.png`. Both [first light](../art/first-light.png) and [water and glass](../art/water-and-glass.png) give priority to the stellar instrument and wet timber. Enlarging dust across the landing would compete with that hierarchy. The compact louvre is the new part.

## Why most shaded fibres still register in the harbour

The parent’s [meter](#reproduce-the-extension) (`measure.json`) and [fibre table](#reproduce-the-extension) (`fibres.csv`) use the same 80 mm pose, with the whole harbour around the locker. Here are the two **paired subtraction** tests. The table excludes the contrast test described below.

| Quantity | Isolated locker | Assembled hatch-3 |
| --- | ---: | ---: |
| Sun azimuth, energy | 25°, 4.8 | 22.5°, 6.35 |
| Gate, samples per pixel | 720 × 405, 128 | 1440 × 810, 112 |
| Cycles seeds | 173, 881 | 1827, 948 |
| Direct centres passing both open subtractions | 21 / 26 | 30 / 31 |
| Direct centres passing the single closed subtraction | 3 / 26 | 27 / 31 |
| Median relative drop for the same 19 centres | 95.0% | 90.6% |
| Fleck 203, first open → closed | 0.8773 → 0.0474 | 3.9642 → 0.3995 |

Each run applied its own 0.025 floor to summed raw ΔY in a 2.25 pixel radius. That disk has half the angular radius at the higher resolution. The integrated sum uses smaller pixels without the area normalization of the equal-budget test below. A fleck covers about four times as many pixels at 1440, and a projected-area size class can therefore change. The two sets of raw sums are **not interchangeable**. More direct illumination, different sky, secondary light, film coverage and the surrounding set also change. The display exposure does not enter either meter.

Subtracting no-lint from lint under a shut louvre asks whether the material is still visible under other light. Blocking the sun leaves the front opening intact. The survey shows no solar leakage. All 31 integrated direct centres were brighter open and 30 showed an open–closed change over their floor. The 181 shadowed locations had a median signed drop of just 0.000080. Of 333 blank tests none reached the floor. No individual contribution from the sky, deck or powered instruments can be isolated from those controls alone.

For the comparison on the common 19, compute (open − closed) / open for each ID within its own run and take the median. Every shared centre dims in both. The 27 closed detections coexist with a large reduction. Fleck 132 is a good counterexample to identifying every geometrically lit fibre by eye. At 25° only four of 12 rim probes clear the louvre, with the centre blocked. At 22.5° its centre is clear but only 91 of 197 sampled directions reach it. It covers 0.201 px² and its two integrated open sums are 0.01565 and 0.00683. The brighter fleck 203 covers 10.316 px² and sees the whole disc.

## Local detection and replay details

The [first meter](NOTES.md) subtracted paired renders to detect even a small contribution. This second test measures contrast **in one image at a time**. It averages scene-linear Y near a projected centre with a Gaussian of σ = 0.69 pixel, then subtracts the mean over a 2.5–4.2 pixel annulus. A repeat needs ΔY > 0.010 at that location in both seeds. The threshold is an inspection aid, chosen on the initial images. It has no visual-acuity calibration. A mask near another clump can measure a neighbour. The no-lint images and a separate grid of 283 empty locations in the recess check false detections. A shadowed clump can still reflect skylight.

The view covers original pixels [224,688) × [16,352), with a margin beyond every clump. The high-resolution border is 928 × 672 within the 1440 × 810 gate, at 32 spp. One 2 × 2 block uses the same nominal 128 camera samples as a native 720 pixel-wide frame. Pixel filters, ray costs and noise correlations can differ. The reduction averages linear RGB. For the half-pixel phase checks the averaging grid shifts one high-resolution pixel and the measurement centres follow it. A two-seed repeat tests static sampling variation. It cannot certify flicker-free animation.

The [Open Image Denoise](https://www.openimagedenoise.org/documentation.html) comparison uses the Blender distribution's CPU RT filter in HDR mode on linear colour alone, independently for each matching crop. No normal or albedo pass. It tests a particular filter and order, so the counts need not transfer to guided denoising in the harbour. The [machine-readable tables](transition.json) include per-group contrast percentiles, median absolute changes across seeds, blank tests and paired residual counts. [One row per projected witness](transition.csv) preserves both scores and no-lint readings.

## Reproduce the extension

Use the [original environment and baseline commands](NOTES.md#replay) first. The follow-up reads the original scratch folder named `plates` under `D:/Constellate-render-cache/TideGate/dust`, its `survey.json`, and the three frozen files `survey.json`, `measure.json` and `fibres.csv` in the sibling `joint/hatch-3` folder. Choose `plates` as the original run name in a fresh cache. Run the following sequentially from Studio. Skip the first two commands when the eight crop files are already available.

```powershell
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.resolution double double-air
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.resolution tuft fibre
& $python -B -u -m scenes.tide_gate.dust.transition all --collect
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.print_detail
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.test_transition --geometry
```

The two Cycles runs use one worker with a queue turn for each crop. The CPU analysis calls the Open Image Denoise 2.5.0 library bundled with Studio’s Windows Blender. The final print uses AgX Medium High Contrast at +2 EV with no display dithering for every panel. Labels occupy separate margins. The phone strip uses nearest-neighbour enlargement of native data. The comparison sheet holds the same angular crop across magnifications. Both prints are for inspection. All scores use the linear images. The original 0 EV frames remain intact. The offline checks in `test_transition` run without Blender when `--geometry` is omitted.
