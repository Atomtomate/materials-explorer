# Glass bench notes

[Next experiment for T4](../synthesis/AGENT-GUIDE.md#t4--glare-hides-the-compass-points) · [Shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence)

[Results and images](README.md)

## What the camera measures

[Study runner](study.py) · [Meter](measure.cjs) · [Readings and projections](measurements.json) · [Checks](test.py)

A flat, self-lit eight-point chart stands in for the jewel at the centre. Its points reach 135 mm. A warm vertical strip straddles the dark backing and a bright point in reflection, deliberately putting the chart under stress. The matched [ZEISS photographs](https://www.zeiss.co.uk/photonics-and-optics/photography/blog/technical-article-on-t-coating-and-reduction-of-reflections-in-lenses.html) suggested the contrast test. All imagery and readings here come from this bench.

The camera uses a 32 mm lens with a shifted square crop of the common 36 mm gate. The angle pair orbits that entire frustum 35° about world Z through the centre. The detail pair tightens the crop at the same eye. A blue sky with a warm horizon, two silhouette cards and a bounded scattering volume stand in for the harbour. The sun follows the dawn brief. Two fixed side reflections describe the cuts. The test chart, windows, mist, sun and camera belong only to the bench.

[The meter](measure.cjs) reads ungraded 32-bit Combined EXR samples before denoising. It projects rays onto the bare target, omits the bars, ticks and a 4 mm border around each point, then computes linear luma Y with weights (0.2126, 0.7152, 0.0722). Contrast = (mean ice − mean navy) / (mean ice + mean navy). For the glare subset it reflects the incoming ray analytically off the smooth outer sphere and tests whether it lands inside the inset strip. Selection never uses brightness. Each view holds those pixels fixed across states. The resulting contrast includes reflections in this particular setup. The harbour’s moving light sources and the jewel can give different readings.

All plates use Blender 5.2.6 Cycles, CUDA on the same GeForce GTX 980 Ti, 544² pixels, 32 samples, seed 173, 14 maximum bounces, 12 transmission, 2 volume, no adaptive sampling or clamping. The print uses OIDN and AgX Medium High Contrast at zero exposure. A 400 px, 12-sample scout exposed a reversed sky gradient. We corrected the bench before the complete series.

## A check away from the pole

A 35° camera orbit changes what falls across the star. The ray through the centre of a sphere still arrives normally. For incidence, slide the ray sideways instead. Let `b` be the shortest distance between the incoming camera ray and the centre. On concentric surfaces [Snell’s law](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) conserves `n r sin θ = b`. The straight segment in the glass has length `√(R² − (b/n)²) − √(r² − (b/n)²)` for exterior R and cavity r. The [independent calculation](optics.py) uses a smooth, bare shell in air at n = 1.52, with no bulk loss.

| b | Outer incidence | Glass to first cavity encounter | Direct power through that wall |
| ---: | ---: | ---: | ---: |
| 0 mm | 0° | 16.00 mm | 91.67% |
| 135 mm | 19.83° | 16.43 mm | 91.61% |
| 300 mm | 48.92° | 18.55 mm | 88.09% |
| 380 mm | 72.70° | 20.85 mm | 34.01% |
| 382 mm | 73.70° | 20.93 mm | 0% |

These are products of two scalar Fresnel transmissions. There are no repeated reflections, roughness, facets or focusing in this calculation. Beyond b = 382 mm the first encounter with the cavity totally reflects. The rim can look dark without a dye. The background across the hollow centre crosses a second wall.

The [quarter-wave condition](https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings/) gives 550/(4 × 1.38) = 99.64 nm. For **one interface** at 550 nm the ideal unpolarized reflection falls from 4.26% to 1.26% at 0°, from 5.30% to 2.07% at 45°. This wavelength calculation is independent of the RGB renders. It cannot predict their patch brightness.

## Water against glass

The 15 free surfaces have no base faces. Each of the 360 rim edges meets a triangle of wetted glass. At the join the relative index is 1.52 / 1.333, using a rounded [visible index of water](https://iapws.org/public/documents/cMTlA/rindex.pdf#page=3). Normal reflection at this join is about 0.43%. An intervening air film would add separate glass–air and water–air reflections. All 15 footprints remain in the dry mesh for a stationary control. The outermost water vertex reaches 408.1 mm.

[The test](test.py) integrates the largest cap and subtracts the convex seat. The mesh contains 1.274 mL of water. With density 998 kg/m³, g = 9.81 m/s² and the local outward normal n, the downslope component `ρVg√(1 − n_z²)` is 8.64 mN. For a rough scale, take [ordinary water at 20 °C](https://iapws.org/public/documents/CH-L9/Surf-H2O-2014.pdf#page=4), γ = 72.74 mN/m, and a 14.4 mm contact width. With a locally flat surface, shape factor k = 1 and even the maximum cosine difference of two, the [Furmidge estimate](https://pure.mpg.de/rest/items/item_3676105_2/component/file_3710218/content#page=27) gives just 2.09 mN of retention. Treat this cap as water on its way down. Shape, sag and spacing are drawn for visibility. We have no measured advancing or receding angles and have not simulated the flow.

For the close pair, take the nearest projected midpoint of a bead’s radial rise. The inner sample is within 3.1% of image width of that point. The surround is 4.8–6.9% away. This gives 9,696 and 16,705 pixels respectively. The masks measure local image changes. They include areas outside the beads. The 95th percentile of absolute luma change is 0.354 near the beads and 0.000072 in the surround. The ledger also gives the mean, which is sensitive to rare glints.

## Reproduce

From `desk/materials/studio` with bpy 5.2.6 on the import path and Studio’s Composer dependencies installed. Reserve a fresh output directory for each run. Each frame takes a separate turn in the shared queue.

~~~powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$scratch = if (Test-Path 'D:/Constellate-render-cache') { 'D:/Constellate-render-cache' } else { $env:TEMP }
$out = Join-Path $scratch ("TideGate/glass/replay-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:TMP = $env:TEMP = $out
& $python -B -u -m scenes.tide_gate.glass.optics
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.test --geometry-only
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.study $out all
node scenes/tide_gate/glass/measure.cjs $out control cut film field angle-bare angle-field edge-dry edge-wet
~~~

The explicit case names above keep the meter in inspection mode. To replace the eight prints and ledger after review, omit all case names. That call also checks the study sources and the changed quantities in each pair.

~~~powershell
node scenes/tide_gate/glass/measure.cjs $out
if ($LASTEXITCODE -eq 0) { & $python -B -u -m cycles_device -m scenes.tide_gate.glass.test }
~~~
