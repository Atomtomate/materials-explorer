# A break in the dawn bank

[Next experiment for T2](../synthesis/AGENT-GUIDE.md#t2--the-cloud-looks-bright-but-the-sea-goes-dark) · [Shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence)

[Scene brief](../BRIEF.md) · [Component](module.py) · [Handoff](report.json)

[Second series · the frozen harbour at 22.5°](followup/README.md) compares the original bank with opt-in crests. The plates and 25° controls below remain the first series.

**Keep the break.** Adding a billow across the sun made the patch 2.95 times brighter from the pier in the uniform-sky test. Direct light at the corresponding water-level glint fell by 94.8%. [Raw pass measurements](measurements.json)

## Fit in the harbour

![The host's ringed planet above the west shelf, with the sun in the eastern gap](plates/context.webp)

This [placement crop](context.py) uses the coordinating session's [actual vault](../vault.py) and single key. The 22.5° sun clears the billows. The centre rays from the eye and its mirror pass at least 1.056 local radii from every ellipsoid centre. The glint moves to (4.355, 7.114, 0) m. This checks the central rays only. The 32-sample placement image is separate from all measurements below.

Call `scenes.tide_gate.sky.module.build(scene, "field")` once in a clean scene. `control` leaves the distant air clear. The 23 cloud envelopes share a closed mesh and one Volume Scatter shader. No surface, light, emission, sky or camera is added. Dawn, day and night use the same cloud field. The host supplies the planet, rings, solar image, lighting and renderer. Give the camera a far clip beyond the bank.

World-space noise stretches along X. Each ellipsoid clips it to a soft boundary. Peak scattering is 0.13 m⁻¹ **per envelope**, with zero absorption. Densities overlap. The [Henyey–Greenstein phase](https://www.pbr-book.org/4ed/Volume_Scattering/Phase_Functions) uses a forward mean cosine of 0.56. These are artistic choices for a compact harbour. The [Nubis lighting breakdown, pp. 75–85](https://d3d3g8mu99pzk9.cloudfront.net/AndrewSchneider/Nubis-Authoring-Realtime-Volumetric-Cloudscapes-with-the-Decima-Engine-Final.pdf#page=75) shows why the bright sunward edge and the rest of the sky need separate checks. We use one lobe and let Cycles trace the extra paths.

[Verification](verify.py) projects every box corner into the 16∶9 gate. Across the left 63%, the top 27% stays clear. A 36 m sideways camera move at 768 px width would shift two overlapping shelf centres by 62.7 and 50.4 px. This is a geometric parallax check.

For the 25° azimuth and 8.2° elevation key, the full 0.65° disc fits within ΔX/ΔY = 0.45935…0.47330 and ΔZ/ΔY = 0.15260…0.16541. We bound the cone at both ends of each cloud box from the camera and its mirror below Z = 0. Even the closest box clears the enclosing rectangle by 2.23 m along a separating axis. The central reflected ray meets flat water at (4.810, 6.915, 0) m. Ripple slopes and the rest of the harbour can change that path.

## Isolated test

[Study runner](study.py) uses the [Studio transport bench](../../../concepts/transport/bench/run.py). The upper half of the 32 mm frame keeps the common perspective. There is one sun, energy 4.8 and RGB (1, 0.68, 0.385), a uniform linear (0.17, 0.30, 0.56) sky and no planet or painted sun. The first low-sample preview left the default grey Background node active. We rejected that trial, set the node explicitly and test the blue opening against its actual RGB.

[Burley et al., §4.5, figures 11 and 12](https://media.disneyanimation.com/uploads/production/publication_asset/177/asset/a.pdf#page=12) pair a path diagram with equal-time cloud images from two integrators. That comparison motivated separate checks for filled shadows and render time here. We keep the [Cycles null-scattering algorithm](https://docs.blender.org/manual/en/5.2/render/cycles/render_settings/volumes.html) fixed. In the [Blender volume convention](https://docs.blender.org/manual/en/5.2/render/materials/components/volume.html#multiple-scattering), a volume bounce limit of zero retains single scattering.

### The bank's own shadow

![Turning off sun shadows removes the dark pocket in the main billow](plates/unshadowed.webp)

With the volume limit at zero, disabling the sun's shadows raises core Y from 0.505 to 2.047. The core overtakes the thinner lip (1.566) and relief largely disappears. Only the bank can intercept sunlight in this scene. The switch is a nonphysical diagnostic confined to the runner. The field keeps both the shadows within each cloud and those cast by adjacent billows.

### Same droplets, longer paths

| The volume limit is zero | The limit rises to four |
|---|---|
| ![Single scattering leaves a dark pocket below the upper streamer](plates/single.webp) | ![Extra paths lift the core, preserving a warm lower lip and clear aperture](plates/open.webp) |

Look below the top streamer, just left of the opening. The core gains 84% in scene-linear Y and the thinner lip gains 33%. The lip-to-core ratio drops from 1.76 to 1.27. Longer paths fill the darks most strongly, so they also reduce relief. At four, the lip remains warmer than the core (R/B of 1.37 versus 1.21) and the hole returns unaltered sky RGB. These are averages from the original 32-bit Combined pass before denoising, AgX Medium High Contrast at zero exposure or print encoding.

| 768 × 216 sky crop | Core Y | Lip Y | Opening Y | Render time |
|---|---:|---:|---:|---:|
| [Clear control](plates/clear.webp) | 0.291 | 0.291 | 0.291 | 2.46 s |
| Sun shadows disabled, limit 0 | 2.047 | 1.566 | 0.291 | 14.54 s |
| Sun shadows enabled, limit 0 | 0.505 | 0.887 | 0.291 | 14.02 s |
| Open, limit 4 | 0.931 | 1.180 | 0.291 | 17.54 s |
| Closed, limit 4 | 0.933 | 1.181 | 0.858 | 29.20 s |

Blender 5.2.6, CUDA on a GTX 980 Ti, 48 samples per pixel, seed 173. The four-bounce open frame ran first. Relative to the single-scattering frame it took 3.52 s longer. Timings include renderer setup and compositing, excluding the separately recorded wait for the GPU. Shared load and one observation per frame limit the comparison. The closed frame's extra time cannot be attributed entirely to a single billow. These crops cannot establish convergence or predict a full harbour render.

### One extra billow

![The extra volume fills the solar opening with backlit cloud](plates/closed.webp)

The 24th envelope is centred at (187, 395, 65) m with half-extents (30, 26, 22) m. It uses the same density function and material. Four-bounce Y at the opening rises from 0.291 to 0.858. Core and lip stay within 0.3% of the open values. Light scattered towards the viewer makes the hole look brighter when the direct path is obstructed.

| Open, looking straight down | Closed, same receiver |
|---|---|
| ![A broad bright band reaches the centre of the water-level receiver](plates/meter-open.webp) | ![An extra diagonal shadow cuts through the central band](plates/meter-closed.webp) |

This second rig puts a white Lambertian sheet at Z = 0 with black sky and zero total bounces. The sun alone lights it. Up is +Y. Each reading covers 4 × 4 m. The expected clear Y is 4.8 × sin(8.2°) × Y(1, 0.68, 0.385) / π = 0.15837, consistent with the open glint.

| Target at water level | Open Y | Closed Y |
|---|---:|---:|
| Flat-water glint | 0.15837 | 0.00829 |
| First buoy position | 0.15837 | 0.00947 |
| West (−40, 20) m | 0.01184 | 0.01184 |
| East (47, 28) m | 0.01468 | 0.01471 |

The centre loses direct sunlight while the flanks change by less than 0.2%. The sheet measures direct access to the key. It omits sea roughness, Fresnel reflections, caustics, mist and indirect sky light.

## What remains open

Would eight bounces change the core more than changing the seed? Repeat `open` and `eight` with independent seeds before claiming convergence. A second question is how much of the bright path survives the water team's sloped wave normals. The 25° isolated measurements exclude the host's visible disc and aureole, which can reverse the camera-brightness result.

## Reproduce

From `desk/materials/studio` in the nested project, use fresh cache directories. Each render takes its own turn in the Studio queue. These environment variables are local to the PowerShell process.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$scratch = if (Test-Path 'D:/Constellate-render-cache') { 'D:/Constellate-render-cache' } else { $env:TEMP }
$cache = Join-Path $scratch ("TideGate/sky/replay-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $cache -Force | Out-Null
$env:TMP = $env:TEMP = $cache
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.verify --build-only
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.study "$cache/bank" open single closed unshadowed clear --width 768 --samples 48
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.study "$cache/meter" meter-open meter-closed --width 384 --samples 48
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.context "$cache/context"
node scenes/tide_gate/sky/measure.cjs "$cache/bank"
```

The single-directory call inspects the bank. Run the next block only to replace this study’s saved numbers and prints after reviewing the pair. The [measurement script](measure.cjs) verifies hashes and settings. Large raw files stay in the cache.

```powershell
node scenes/tide_gate/sky/measure.cjs "$cache/bank" "$cache/meter" "$cache/context"
if ($LASTEXITCODE -eq 0) { & $python -B -u -m cycles_device -m scenes.tide_gate.sky.verify }
```
