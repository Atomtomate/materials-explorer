# Under the tide gate

[Next experiment for T3](../synthesis/AGENT-GUIDE.md#t3--a-submerged-edge-is-missing) · [Shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence)

[Report](report.json) · [Measured values](measurements.json) · [Method and references](METHOD.md) · [Shared scene](../BRIEF.md)

The [frozen harbour comparison](ASSEMBLY.md) tests the opt-in [shoal](shoal.py) with the actual rod, tally marks, shore and 22.5° glint. The [turned flight](TURNED.md) gives the later orientation, risers and staff transform. The results below keep the earlier 25° fixture for reproducibility.

See the [registration correction](REGISTRATION.md) before reusing the four earlier assembly crops that moved the garden. The isolated plates below and their measurements are unaffected.

The [passive indigo return](SMALT.md) tests whether the shaded faces themselves can carry the count under reflected sky. The turned builder and the glaze are separate opt-ins. The public builder remains the original inlet.

**Final dock placement.** Keep the [registered turn](TURNED.md) at the original grid origin (0.9, 0). The [translation search and render](APPROACH.md) found less shared visibility nearer the dock. The indigo return improves the shelf and strengthens the blue edge at the dock. A reliable count of four is confined to the close-up.

Follow the cobalt band from the first submerged slab toward the channel. The deepest band is visible under a flat, lossless surface and nearly disappears in the rippled inlet. The fourth tread is 0.93 m down. Beyond the stonework the bed falls to 11.6 m.

| Flat, no bulk loss | Tidal inlet at dawn |
| --- | --- |
| ![Open sight through the water](plates/control.webp) | ![Limestone steps, broken glints and a fading blue edge](plates/field.webp) |

The two views above are a design comparison. In the same near-shelf rectangle the raw linear RGB mean changes from (0.185, 0.168, 0.182) to (0.122, 0.163, 0.186). The red reduction includes changes in reflection and the light reaching the slabs. The following tests separate those causes.

## How much gets through?

![Direct light through equal paths of four media](plates/paths.webp)

Read **0.14, 0.93, 3 and 5 m** left to right. At 3 m, the raw target readings were as follows.

| Row from top | 650 nm | 550 nm | 450 nm |
| --- | ---: | ---: | ---: |
| Clear reference | 100% | 100% | 100% |
| Pure water | 36.06% | 84.41% | 97.27% |
| Pure water with dissolved matter | 32.87% | 60.10% | 27.98% |
| Designed inlet, RGB proxy | 19.79% | 69.77% | 78.90% |

Only absorption is active. Across the 36 non-reference readings the largest absolute difference from Beer–Lambert transmission was 0.000000413. This checks coefficients and metre scale. The displayed colours approximate three wavelengths. [Pope & Fry](https://indico.nikhef.nl/event/5120/contributions/20059/attachments/7839/10911/PopeFry_AppOpt_1997.pdf#page=9) supply the pure-water absorption. The dissolved-matter row uses [Berau river-mouth measurements](https://ris.utwente.nl/ws/portalfiles/portal/313350827/wiwin.pdf#page=54) in an exponential model. The inlet values are art direction.

| Pure water with molecular scattering | Same scattering with dissolved colour |
| --- | --- |
| ![Pure-water shelf](plates/pure.webp) | ![River-mouth approximation over the same shelf](plates/mouth.webp) |

Carry the same two absorption spectra to the fixed, flat inlet and hold the molecular scattering constant. Here the near patch drops from 0.1815 to 0.1631 in linear blue. The difference is much less dramatic than on a 3 m luminous target. Most of the visible masonry is shallow and the sky still reflects.

## Which step goes missing?

| Absorption only in the inlet | Same extinction, including scattering |
| --- | --- |
| ![Dark water with all attenuation assigned to absorption](plates/loss.webp) | ![Still teal inlet with a brighter channel](plates/still.webp) |

Both use extinction (0.572, 0.225, 0.204) m⁻¹ in the main inlet. Redistributing some loss to scattering lifts channel luminance from 0.1508 to 0.1719, **14.0%**. The fourth edge gains contrast from 0.021 to 0.059 as more light reaches the view. Equal direct transmission can give different bottom visibility. The [coefficient ledger](METHOD.md) separates this test from the ideal refracted ray and the dissolved colour comparison.

The original single patch on each step gave uneven contrast because the limestone, ceramic and small stones vary. A second check averaged **13 tile centres** along each band and the matching limestone samples. The original probes are retained in the [ledger](measurements.json). Both checks use a still surface.

| Depth | Clear contrast | Inlet contrast | Fraction of clear contrast |
| ---: | ---: | ---: | ---: |
| 0.14 m | 0.191 | 0.140 | 73% |
| 0.35 m | 0.180 | 0.100 | 56% |
| 0.61 m | 0.175 | 0.061 | 35% |
| 0.93 m | 0.200 | 0.059 | 30% |

Most of the contrast loss occurs by the third edge. The last two readings are close enough that their ordering needs a second seed. For a fine navigational mark, use the first two treads. The rod sits on the second.

## Does the boundary move?

| 0 s | 0.47 s |
| --- | --- |
| ![Bright path at the first phase](plates/field.webp) | ![Mosaic and reflections through the next ripple](plates/drift.webp) |

With the composition fixed, the sun reflection changes from a compact disc in still water to a broken track. Across the rightmost 32% of this crop, **215** pixels exceed linear luminance 1 in still water, **6,375** in the first ripple and **6,558** in the second. The count measures the spread of highlights at 32 samples per pixel. It cannot establish total energy. In the shelf region left of the solar track, the median absolute change between wave phases is 0.0209 in scene-linear luminance, including sampling noise.

## What makes the pale streak?

| Same impact waves, no aeration | Submerged scattering added |
| --- | --- |
| ![Striped witness in the quiet channel](plates/quiet.webp) | ![The pale plume rises to the left of the witness](plates/spring.webp) |

Over the anchor, linear luminance rises from 0.1633 to 0.2144 (**31.3%**). On the nearer reference patch it moves from 0.1391 to 0.1373 (−1.3%). That small change could be sampling noise. The striped test post crosses the moving interface in both frames. All spray, mist and the cascade are absent. The tracer represents entrained air and cannot establish a salinity map.

## Can native caustics explain the moving lines?

| Sun at zenith | Sun 12° away from zenith |
| --- | --- |
| ![Nearly black flat reference and two moving bands](plates/focus.webp) | ![Restored flat reference and displaced caustic bands](plates/tilt.webp) |

The top strip is flat. Translating the middle strip's geometric wave by 87.5 mm produces the bottom strip. Under both suns the column traces shift **40 pixels in a 1.4 m gate**, exactly the expected displacement. The overhead flat strip unexpectedly averages only 0.0095 in linear luminance. Tilting the sun raises it to 0.3706. Thin dark notches remain in the wavy strips, whose means of 0.3431 and 0.3433 are about 7% below the oblique flat control. This supports tracking position only. The [native solver](https://docs.blender.org/manual/en/5.2/render/cycles/object_settings/object_data.html#caustics) also omits volume transport in this calculation. No such approximation is added to the integrated inlet.

## Use in the common scene

Call `scenes.tide_gate.water.module.build(scene, "field")` once. The optional `scene["tideWaterTime"]` is a time in seconds, default 0. The `"control"` state keeps the stair, seabed and 1.333 index with a flat boundary, zero bulk coefficients and no spring. Both states leave the global lighting and renderer alone. The parent depth rod reaches the limestone at Z = −0.35 m. The freshwater tracer passes through (−3.9, 19, 0) m after the impact at (−1.17, 19, 0) m.

The [early trial](plates/trial.webp) had a flat-looking glare stripe, dark uncalibrated fill and bare steps. It prompted an explicit sky background for the isolated tests, smaller-scale normal variation, incised stone joints, a star rule and shingle. Its crop and samples differ from the final frames.

## Replay

From `desk/materials/studio` in the nested project with Blender 5.2 on the Python path, use the Studio queue. These are small isolated crops. Each frame takes a separate turn.

```powershell
$scratch = if (Test-Path -LiteralPath 'D:/Constellate-render-cache') { 'D:/Constellate-render-cache/TideGate' } else { [IO.Path]::GetTempPath() }
$work = Join-Path $scratch ('water/replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $work | Out-Null
$env:TEMP = $env:TMP = $env:TMPDIR = $work
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { 'python' }
& $python -B -u -m cycles_device -m scenes.tide_gate.water.run field control paths focus still loss spring quiet drift pure mouth --width 640 --samples 32 --dest $work
if ($LASTEXITCODE -ne 0) { throw 'Check the base exposures before running tilt.' }
& $python -B -u -m cycles_device -m scenes.tide_gate.water.tilt $work
if ($LASTEXITCODE -ne 0) { throw 'Check tilt and its focus reference before measuring.' }
node scenes/tide_gate/water/measure.cjs $work
& $python -B -u -m cycles_device -m scenes.tide_gate.water.test --report
```

Append `--save` to the measurement command to rebuild the local WebPs and ledger. Without it, the meter checks the raw files and prints the readings. The test checks the archived report, geometry, switches and plate hashes. [Run source](run.py) · [Tests](test.py)

For a short replay of the caustic position, render `focus` first and run `tilt` in the same folder. The latter reads `focus.json` and verifies its inputs. To compare the assembled stair, follow the [harbour controls](ASSEMBLY.md). Their camera and sample count differ from the isolated study.
