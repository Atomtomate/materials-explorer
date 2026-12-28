# The shut locker and the size of lint

[Inspect two blind pairs at three sizes](blind/index.html) · [Earlier isolated tests](TRANSITION.md) · [Study handoff](report.json)

**Keep the irregular lint in every reproduction of the harbour.** The narrower range helps identify small points in a separately labelled reduction study. The same geometry should carry through a resize. The [blind reading](../LEDGER.md#a-blind-reading-of-the-dry-locker) favoured the original at full size, was mixed at half size and leaned toward the narrower range at quarter size with low confidence. That is one observer’s preference, recorded before opening the key. The measured gain at quarter size comes with a visible loss of contrast in the largest clump beside the knurled wheel.

**The shut flecks get almost all their light from the Natural group.** The strong native count also reflects the size of the pixels used to measure a fleck. Closing the shutter removes the solar path and still leaves a visible population. The separately tested Pilot shield is outside this frozen comparison.

## What still lights the shut locker?

The shutter blocks all 197 sampled solar directions at every centre. That only tests the path through the slot. Light can still reach the materials through the service opening. The matched closed pair retains the fine volume, turns all eight dawn circuits on and removes only the loose lint on the second print.

For each pass I summed **with lint minus without lint** in the 31 circular apertures centred on points that see the solar centre when open. Each radius is 2.25 pixels. The aperture test counts summed ΔY strictly above 0.025. The native disks contain 492 pixels in total. The minimum separation of their centres is 12.47 native pixels. No two direct disks overlap at either reported gate. The denominator for each fraction is the signed sum of the **Combined** differences across all 31 disks. I retained negative values and weak locations. Removing neighbours closer than six pixels leaves 30 at native size, 25 after reduction.

| Signed ΔY across all 31 closed disks | 1440 native | 720 linear reduction |
| --- | ---: | ---: |
| With lint, Combined | 4.0621233 | 2.1862896 |
| Without lint, Combined | 1.4364153 | 1.4722200 |
| **Difference, Combined** | **2.6257080** | **0.7140696** |
| Natural | 2.6254903 | 0.7136709 |
| Star | +0.00004701 | +0.00000519 |
| Pilot | +0.00016620 | +0.00039201 |
| Cabin | −0.000000094 | −0.000000023 |
| Buoys | 0 | 0 |
| Beam | +0.000000171 | +0.000000270 |
| Near | +0.00000239 | +0.000000836 |
| Far | +0.000000126 | −0.000000004 |
| Watch | +0.00000185 | +0.000000462 |
| Eight powered groups, summed | +0.00021766 | +0.00039873 |
| **Natural fraction** | **99.992%** | **99.944%** |

The separate group images add back to the raw RGB Combined images. Maximum absolute errors are 3.04 × 10⁻⁷ with lint and 2.78 × 10⁻⁷ without. The maximum absolute discrepancy after signed aperture subtraction is 1.07 × 10⁻⁸. All 111 adjacent empty disks stay below 0.025 on the closed subtraction, including each individual group. The adjacent disks use 9-pixel offsets in the native gate and exclude centres within six native pixels of lint. The largest native blank residual is 0.00672, larger than the aggregate powered signal. Even summing the absolute powered contributions across all groups and all 31 locations yields only 0.000304 at 1440. The isolated-centre subset gives 99.990% Natural there and 99.929% at 720.

This supports **natural illumination as the dominant source**. Its pass contains the sun, world and all subsequent scattering and bounces. It cannot separate world fill from reflected sunlight, identify a reflecting surface or precisely rank the very small powered terms. The closed pair uses one seed, 1827. Given the margin and independent checks of aperture contamination and additivity, I stopped at source-family attribution. Tiny signed terms are noise-sensitive. There is no separate lamp-off or second closed seed.

### Reproducing the original pixel counts and comparing the two 720 fixtures

The [fixed angular aperture check](APERTURE.md) holds both the angle and area units constant between 1440 and 720. **The same 26 of 31 pass** at both sizes, for two radii and all four averaging origins. The figures below preserve the original count at a fixed radius in output pixels.

A radius of 2.25 pixels subtends about 0.70 mrad at 1440 and 1.41 mrad at 720. I first averaged each 2 × 2 block in scene-linear RGB and then measured 2.25 pixels at 720 to match the isolated test. The 31 direct detections above the 0.025 signed sum floor drop from **27 to 8**. Their median falls from 0.05056 to 0.01243. Each reduced pixel averages four samples of the original raster, and the larger angular disk includes a different amount of background. Counts at a fixed summed-signal floor depend on gate size.

Compare the same **19 centres** with direct mechanical access in both tests. At the common 720 gate the original 25° isolated shot has two closed detections and a median of 0.00547. The 22.5° harbour has five and a median of 0.01038. The original fixture has a uniform sky and 4.8 sun energy. The harbour has an analytic world, a 6.35 sun, a complete reflecting set, a different seed and different sampling. The remaining shift cannot be attributed to just the azimuth. The first paired subtraction test and this equal-aperture check are distinct from the *single-image* comparison below.

[Signed disk readings](fit_light.csv) · [Pass totals, blank tests and source digests](fit_light.json) · [Frozen harbour geometry and original study](TRANSITION.md#the-two-suns)

## Does the narrower range help in the open locker?

I kept all 234 centres, folds, orientations and materials. The [size treatment](TRANSITION.md#change-the-material-keep-the-projected-area) retains the summed projected area at this camera, before overlaps. It shortens oversized clumps and lifts small ones. It does not conserve mass or brightness. The fine scattering medium stays in all six open frames, including both no-lint controls.

For each seed separately I measured the [original local contrast](TRANSITION.md#local-detection-and-replay-details) in scene-linear Y. A Gaussian average with σ = 0.69 pixel must exceed its 2.5–4.2 pixel background annulus by more than **0.010**. A repeat passes in both seeds. A split passes in just one. These thresholds describe the sampled pictures, without a model of human visual acuity.

| Frame width | Raw repeats of 31, original → narrow | Raw splits | OIDN repeats of 31 | Raw repeats clear of neighbours |
| --- | ---: | ---: | ---: | ---: |
| 1440 | 30 → 31 | 0 → 0 | 20 → 26 | 29 → 30 of 30 |
| 720 | 25 → 28 | 1 → 0 | 18 → 25 | 20 → 22 of 25 |
| 360 | 12 → 18 | 3 → 1 | 11 → 18 | 4 → 7 of 12 |

At 360, seven points newly pass and one is lost. Gains persist among points more than six output pixels from their nearest neighbour. The median absolute contrast change across seeds rises from 0.01007 to 0.01320 at 1440 and from 0.00304 to 0.00447 at 720. It falls from 0.000898 to 0.000807 at 360. The gain in legibility does not establish a general reduction in flicker. Two static seeds cannot test motion.

* **203** retains its place by the screw. At 360 its contrast in the original prints is 0.0872 and 0.0895. Narrowing reduces it to 0.0526 and 0.0570. This difference remains visible.
* **132** has only 91 clear solar probes out of 197. At 1440 the original gives 0.00382 and 0.00338. The narrower treatment produces 0.0212 and 0.0204. Even that treatment falls below the floor at 720 and 360.

The 31 include 15 centres with full solar access and 16 with partial access. The blind window contains all 31. The meter also covers 21 centres with only rim access and 181 in full geometric shade. The survey excludes one hidden centre, ID 148. Forty-two of the shaded centres lie outside the smaller display window. The other populations help distinguish visibility from direct illumination.

| Raw two-seed repeats, original → narrow | 1440 | 720 | 360 |
| --- | ---: | ---: | ---: |
| Full solar disc, 15 | 15 → 15 | 14 → 15 | 8 → 12 |
| Partial disc including centre, 16 | 15 → 16 | 11 → 13 | 4 → 6 |
| Rim only, 21 | 14 → 19 | 9 → 10 | 1 → 1 |
| Shaded, 181 | 65 → 79 | 24 → 21 | 1 → 0 |

No empty backboard test among 283 passed in either seed for any arm, gate or filter. Both no-lint controls also stayed below threshold at all 233 visible centres. These rates apply to this dark recess. With the **separate paired 0.025 test**, 30 → 31 of 31 repeat at 1440 and 26 → 30 at 720.

### What differed from the archive?

The cropped original open prints differ slightly from the archived full-frame ones. The RGB root mean square errors are 0.000281 and 0.000264. One more native direct location passes the local two-seed test in the crop. All 31 classifications agree at 720 and 360. The native one-point treatment advantage is as small as this crop difference. I used fresh matched crops on both sides including the empty controls. One-pixel displacement increases the error to around 0.010. This is consistent with small sampling differences, with no evidence of a shifted camera. No optical conclusion relies on the native one-point gain.

[Individual measurements](fit_open.csv) · [Seed variation, cohort counts and controls](fit_open.json) · [Blind print settings](blind/prints.json) · [Reveal the local key](fit_key.json)

## Separate render contract

The parent’s archived source is `D:/Constellate-render-cache/TideGate/joint/hatch-3/code`. A private copy is in `D:/Constellate-render-cache/TideGate/dust/fit/code`. The [fit runner](fit_render.py) verifies the source manifest against the frozen field frame and calls the frozen `expose.assemble` and `expose.compositor`. The sole variant applies the tested [optional size treatment](sorted_lint.py) after assembly. No parent files, scene definitions, light switches or original evidence change. The full camera gate stays 1440 × 810. Only [496,1344) × [64,656) is traced. This 848 × 592 crop retains all 233 visible clumps and the blank patches. The blind display uses the more central [520,1320) × [232,640) region. Its counts use the guarded render.

The camera, static layout 727, dawn sun at 22.5° azimuth and 8.2° elevation (0.65° disc, energy 6.35), all eight powered circuits, 112 spp, five volume bounces, 36 indirect clamp, AgX Medium High Contrast at +1.75 EV, Blender 5.2.6 LTS and CUDA GTX 980 Ti match the archived hatch. Render seeds are 1827 and 948 for open comparisons. The shut pair uses seed 1827 with light groups enabled. Linear 32-bit Combined and group EXRs are the input to all measurements. The anonymous prints take raw Combined through the same display transform with dithering off. The numerical denoising check separately applies the same colour-only CPU OIDN recipe to each crop **before** reduction. Guided compositor PNGs from the harbour are excluded from both the blind presentation and the meter.

The grouped shut crop and archived no-group frame have RGB RMSE 0.000203 with lint and 0.000198 without. A one-pixel displacement produces over 0.008 RMSE. The largest closed direct-disk difference from the archive is 0.00216 and the same 27 pass. I retained the original evidence separately and ran both open arms and the no-lint controls inside the same border.

The 20 frozen source digests and device helper match the private copy. The frozen `expose.py` SHA-256 is `66c21da05e1afc6fd57f7bb3914d376e8df2322c6db0b1e735a39bc96d1695b8`. The [light report](fit_light.json) records the full manifest, including the unmodified drum and its survey. The [integrity checks](test_fit.py) cover all eight records, 34 rendered files and 12 blind prints. Recomputing both meters from the raw passes reproduced the two CSV files and two JSON reports byte for byte.

### Replay on the same workstation

From Studio run the [shared setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence) to configure `$python` and the Blender wheel. The following checks read the collected evidence. Omit `--cache` if only the published files are available.

```powershell
& $python -B -u -m scenes.tide_gate.dust.test_fit --cache
& $python -B -u -m scenes.tide_gate.dust.test_aperture --cache
```

For new renders the runner expects the exact private copy of the archived `hatch-3/code` tree at `dust/fit/code` in the cache on D. Keep the parent and existing exposures intact. The worker refuses an occupied destination. Point a fresh replay at a separate cache with the same layout. The working directory and first Python path below select the frozen source.

```powershell
$wheel = & $python -B -c "from importlib.util import find_spec; from pathlib import Path; s=find_spec('bpy'); p=Path(s.origin).resolve(); print(p.parents[1] if s.submodule_search_locations else p.parent)"
if ($LASTEXITCODE -ne 0 -or -not $wheel) { throw 'Configure the Blender wheel before replay' }
$env:TEMP = $env:TMP = $env:TMPDIR = 'D:/Constellate-render-cache/TideGate/dust'
$topic = (Resolve-Path scenes/tide_gate/dust).Path
$fit = 'D:/Constellate-render-cache/TideGate/dust/fit/code'
$paths = $env:PYTHONPATH
Push-Location -LiteralPath $fit
try {
    $env:PYTHONPATH = @($fit,$wheel) -join [IO.Path]::PathSeparator
    & $python -B -u -m cycles_device "$topic/fit_render.py" shut shut-air graded graded-repeat
    if ($LASTEXITCODE -ne 0) { throw 'Check the shut and graded exposures' }
    & $python -B -u -m cycles_device "$topic/fit_render.py" standard standard-repeat air repeat-air
    if ($LASTEXITCODE -ne 0) { throw 'Check the standard and empty exposures' }
} finally {
    $env:PYTHONPATH = $paths
    Pop-Location
}
```

To remeasure into the cache, remove both `--collect` flags and stop after the second command below. The full sequence **replaces collected reports and blind prints** in the topic folder. Use it when publishing a reviewed set.

```powershell
& $python -B -u -m scenes.tide_gate.dust.fit_meter --collect
& $python -B -u -m scenes.tide_gate.dust.fit_compare --crop --collect
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.fit_blind
& $python -B -u -m scenes.tide_gate.dust.test_fit --cache
```

### Optional reduction study only

The public builder remains `scenes.tide_gate.dust.module.build(scene, state="field")`. For the alternative on a fresh instance, call the following once after that build and before rendering. It changes only the lint mesh.

```python
from scenes.tide_gate.dust import sorted_lint
sorted_lint.apply(scene)
```
