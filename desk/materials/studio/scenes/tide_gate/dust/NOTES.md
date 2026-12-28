# Measuring light in the hoist

[Next experiment for T7](../synthesis/AGENT-GUIDE.md#t7--a-bright-fleck-might-be-noise) · [Shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence)

[Back to T7](README.md) · [Matched enlargements](inspect.html)

**Choose the matching experiment before replay.** The isolated tests below use the 25° sun. Use the [mounted fixture](FIT.md#replay-on-the-same-workstation) at 22.5° for the harbour. Keep the two seeds paired with their own air controls. For a known spot in a reduced image use the [fixed angular aperture](APERTURE.md#guard-method-and-replay) and express its sum in native pixel areas. For finding a spot in a single image use the local contrast test. Compare the same physical layout at both sizes.

## Does the light cross the air?

Every comparison uses the supplied sun at 25° azimuth and 8.2° elevation, energy 4.8, RGB (1, 0.68, 0.385) and diameter 0.65°. The uniform sky is linear RGB (0.17, 0.30, 0.56) at strength one. An early 480 × 270 framing trial left the reel almost black. I explicitly set the Background shader colour in the final series and discarded that trial from the measurements. The common scene controls its own sky.

The 80 mm close camera is 0.794 m from its target. The plates use Cycles 5.2.6 LTS on the same CUDA adapter at 128 samples per pixel, fixed samples, two volume bounces, unbiased volume sampling, AgX Medium High Contrast and zero exposure. Layout seed 727 stays fixed. The render seeds are 173 and 881. There is no depth-of-field blur, motion blur or glow.

| Region, 4,176 pixels each | Open clear | Open fine dust | Shut clear | Shut fine dust | Change attributable to opening with dust |
| --- | ---: | ---: | ---: | ---: | ---: |
| Lower shaft | 0.000589 | 0.016483 | 0.000587 | 0.001550 | +0.014931 |
| 116 px above | 0.000641 | 0.001769 | 0.000639 | 0.001574 | +0.000193 |

## Which points recur?

All 26 sun-facing centres are visible from the close camera. The open median summed lint signal was 0.10304 on the first seed and 0.11764 on the repeat. With the shutter up, the median fell to 0.00531. Fleck 203 at (545, 235) measured 0.8773, 0.9114 and 0.0474 respectively. A cool reflection or chance speck alone would be a poor way to identify lint.

| Projected area of the folded outline | Centres | Pass both seeds | Pass one | Pass when shut |
| --- | ---: | ---: | ---: | ---: |
| At least 0.5 px² | 12 | 12 | 0 | 3 |
| Less than 0.5 px² | 14 | 9 | 4 | 0 |

The 99th percentile over 222 blank tests was 0.00277, below the chosen floor of 0.025. Halving or doubling that floor changes the repeat count from 21 to 26 or 19. Excluding neighbours within six pixels leaves 19 isolated centres. Sixteen repeat and 14 of those drop below the floor in shade. The count describes image patches, which may contain light from nearby flecks. Reflected light and sky can still reveal fibres beyond the shaft.

One centre is occluded from the close camera. In the shared projection, modelled long-axis spans run from 0.16 to 1.02 pixels, with a median of 0.35. Neither the two seeds nor the static pose establishes motion stability. Keep the light and layout fixed and shift the close view by quarter-pixel steps next. Then compare a moving, rotating strand with the same shutter time to separate sampling noise from changing coverage.

## What the camera is seeing

- **Unresolved dust** fills one dry pocket. A white [Volume Scatter](https://docs.blender.org/manual/en/5.2/render/shader_nodes/shader/volume_scatter.html) shader uses 0.35 m⁻¹ scattering, zero absorption, zero emission and forward anisotropy 0.50. At normal incidence the 389 mm centre chord gives τ = 0.136 and unscattered transmission exp(−τ) ≈ 87.3%. The shape of the beam comes from the opening and shadows. The [WMO definition of haze](https://cloudatlas.wmo.int/en/haze.html) explains how many individually invisible dry particles can appear as a veil. The coefficient here is an illustrative, localized puff.
- **Loose lint** consists of small, folded pieces of diffuse and translucent material. Light can pass through these thin pieces from the sunlit side. None emits. [Lant et al., Table 8](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0265912#pone-0265912-t008) report averages of 3.8 mm long and 23.1 μm wide for cotton fragments lifted from a shirt with tape. At the close focus distance that width spans about 0.05 pixel. The larger modelled pieces stand for clumps frayed from the hoist. The paper does not establish their airborne size or concentration.
- **Condensation** would wet a cold surface or form a liquid aerosol. **Spray** is liquid carried away from an impact or breaking wave. This mechanism assumes a dry service interval under cover. No water droplets, marine mist, steam or ambient particle system belong to the drum.

[Guo et al., Fig. 18](https://sites.cs.ucsb.edu/~lingqi/publications/paper_discrete_media.pdf#page=13) show how discrete grains can change the appearance of a window-lit stairwell. Their enlarged patches motivated a second inspection scale. The solver, particles and values here are independent. The two [Tide Gate paintings](../art/) informed the oak, blue enamel, old brass and compass. Neither painting depicts this new hoist.

## How to read the measurements

[PBRT Fig. 14.2](https://www.pbr-book.org/4ed/Light_Transport_II_Volume_Rendering/The_Equation_of_Transfer) separates attenuated surface radiance from light added along the path. Closing the louvre also darkens the wood. To measure the medium, subtract a clear render from a volume-only render at **each** shutter position, then compare the two differences. This isolates the medium’s net contribution including attenuation and indirect changes. It does not isolate a pure single-scatter pass.

The meter uses the raw, undenoised Combined pass before display conversion. Y = 0.2126 R + 0.7152 G + 0.0722 B in relative scene-linear units. The lower gap determines a sloping strip across the backboard. A parallel strip higher up samples the same board outside the beam. The second test subtracts the matching volume-only plate from the plate with lint. It sums signed ΔY within 2.25 pixels of each projected centre. The sample locations come from the evaluated geometry before any brightness tests. [Individual measurements](witnesses.csv) use top-left pixel coordinates. [The ledger](meter.json) records the strips, camera gate, file digests, fit checks and exposure comparisons.

A centre ray is an indicator of direct lighting. Twelve samples on the 0.65° sun's rim identify edge cases. They do not integrate the solar disc. Nearby blank disks are offset by 9 pixels and kept over 6 pixels away from any clump centre. The detection threshold is the larger of 0.025 summed ΔY and the 99th percentile of the absolute changes at those blanks. This is a practical test at one display scale. It is not a psychophysical threshold.

## Replay

Run from the nested Studio root. Use the same Blender 5.2 environment for the survey and renders. The study has one worker, requests a shared slot per render, pins the selected adapter and keeps large files outside the project. The display WebPs preserve the rendered 8-bit RGB values losslessly. No denoising, glare or painted rays are applied.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { 'python' }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$root = 'D:/Constellate-render-cache/TideGate/dust'
$run = 'replay-' + [guid]::NewGuid().ToString('N')
$env:TEMP = $env:TMP = $env:TMPDIR = Join-Path $root $run
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
if (-not (Test-Path -LiteralPath (Join-Path $root 'survey.json'))) {
    & $python -B -u -m cycles_device -m scenes.tide_gate.dust.survey
    if ($LASTEXITCODE -ne 0) { throw 'Check the survey before rendering.' }
}
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.study $run all
if ($LASTEXITCODE -ne 0) { throw 'Check the matched dust controls before measuring.' }
& $python -B -u -m scenes.tide_gate.dust.measure $run
& $python -B -u -m cycles_device -m scenes.tide_gate.dust.test --geometry
```

The [survey](survey.py), [runner](study.py) and [meter](measure.py) share the fixed dust cache. Each replay uses a new subfolder. Running the survey directly replaces the shared `survey.json`. Check the survey width, camera and clump layout before reusing it for a different build. Keep the 720-wide reference for this replay.

Add `--collect` to the meter command only when replacing the study files. The meter compares input hashes and print settings before collecting. Running `python -B -m scenes.tide_gate.dust.test` with Pillow checks the saved evidence offline without Blender. For denoising and projected size use the [second study](TRANSITION.md).
