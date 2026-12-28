# Twin sights at the Tide Gate

[Next experiment for T6](../synthesis/AGENT-GUIDE.md#t6--the-colour-is-clear-but-the-level-is-ambiguous) · [Shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence)

[Opt-in cartridge and frozen host trial](CARTRIDGE.md) · [Glass depth and passive sleeve](DEPTH.md) · [Measured liquid proxies](LIQUIDS.md) · [Original optical table](OPTICS.md)

**Recommendation for the assembled host.** Use the [curved cartridge](candidate.py) for general reading. Its fitted scale passes all 54 stroke checks at the 1600 px estimate, compared with 21 for the public fitting. The [45% sleeve](DEPTH.md) improves the foot and refraction in two night views, with some distracting striping. Keep it optional. The public builder and the original evidence below remain unchanged.

The tall tube on the right holds amber oil. The smaller aqua column stops 63 mm lower. Follow the dark vertical line in the empty part of each tube to the meniscus. It bends out of view in the liquid. The lower red window has five flutes. The two copper pointers mark the centres of the levels.

| No liquid dye | Working fluids | Pilot group off |
| --- | --- | --- |
| ![Undyed liquids](plates/control.webp) | ![Amber oil and aqua liquid](plates/field.webp) | ![Same dawn, backlight off](plates/off.webp) |

## Use in the scene

Call `scenes.tide_gate.fluids.module.build(scene, state="field")` once. `control` removes only the two liquid absorption nodes. The emitter group follows `tidePilot` (default true) with a second guard allowing only dawn and night. Day leaves every surface in place, even when the group switch is true. Keep at least four transmission events for the jacket and liquid, six for a ray through one bubble, with margin for reflections. The isolated test allows twelve. The module leaves all scene settings to the caller.

The tangent envelope in millimetres is U 53–297, V −328…−216, world Z 1227–1537. The inlet meets (53, −260, 1264) at radius 9. The 64 mm oil tube has a 56 mm bore and a free surface centred at Z 1421. The 42 mm aqua tube has a 36 mm bore and a centre at Z 1358. The central scale has 10 mm divisions. It indicates height only.

The whole scene also connects the separate [reading lamp](../frame.py) to the pilot circuit. That lamp is absent from these isolated measurements. Its contribution will enter a whole-scene pilot comparison.

## What changed at dawn?

The camera, sun, sky, exposure and fluid boundaries are held fixed in this row. The [optical tests](OPTICS.md) separate absorption, refraction and surface frost with an independent optical table. All numbers below come from the original scene-linear samples before denoising and AgX.

| Sample | Clear Y | Dyed Y | Dyed Y, pilot off | Pilot on / off |
| --- | ---: | ---: | ---: | ---: |
| Oil | .682 | .286 | .025 | 11.3× |
| Aqua | .675 | .288 | .029 | 10.0× |
| Ruby | .117 | .116 | .009 | 13.5× |
| Opal | 2.534 | 2.534 | .020 | 124× |
| Scale | .156 | .156 | .156 | 1.00× |

Dye removed 94.9% of the oil patch's blue signal and 96.9% of the aqua patch's red. The two dyed patches end up close in brightness while their colours separate. With the pilot off, the levels still show against the gas space. The scale sample hardly changes. This test demonstrates illumination along the two sight lines. It gives little evidence of spill onto the scale. The illuminated rails, warning backing and button approximate one distributed lamp circuit.

An early test used uniform illumination with the warning backing as bright as the opal core. The ruby became pale pink, and the backlit glass hid the shift of the dry wall. I reduced the warning brightness, put a bright slit behind the ribs and added a dark wire behind each bore. The final rig also sets the sky through a Background node explicitly. The early test changed several things and is excluded from all measurements.

## What survives a change in geometry?

| Flat liquid surfaces | No trapped air | About 30° left |
| --- | --- | --- |
| ![Central levels unchanged, contact lift set to zero](plates/flat.webp) | ![Same oil with all six pockets removed](plates/solid.webp) | ![Side view with exposed backlight](plates/angle.webp) |

With the same centre elevations and both menisci flattened, Y in the oil rim sample rises from .336 to .517 and in the aqua rim from .439 to .620. The dark rims come from the shape of the liquid boundary. Removing the six cavities raises Y over the largest bubble from .156 to .281. The oil patch farther up changes by less than .0001. These samples are tied to the projected coordinates in [study.py](study.py).

**Viewing limit.** From the left, the aqua backlight is visible beside its tube. The aqua patch drops from .288 to .018 and the oil patch to .135. The levels remain visible, but the colour separation weakens. A useful next test would compare a curved reflector behind the aqua column at equal source power. The [45° flat-slab test](OPTICS.md#rendered-checks) isolates a different effect, the displacement of an edge by refraction.

## Native gate

| Dawn | Day, switch requested | Night |
| --- | --- | --- |
| ![Native dawn](plates/native.webp) | ![Native daylight](plates/native-day.webp) | ![Native night](plates/native-night.webp) |

These are 150 × 190 pixel render borders at 1600 × 900. Both levels separate from the empty glass. The larger air pockets survive at dawn, but counting the six bubbles or reading the small night graduations requires a closer view. The daytime ruby is dark and oil looks brown. See [measurements.json](measurements.json) for the pixel coordinates, linear readings, frame parameters and source fingerprints. The [measured reference calculation](LIQUIDS.md) estimates how real samples would compare at the two bore diameters.

## Reproduce

From `desk/materials/studio` in the nested project, use PowerShell and a fresh scratch directory. The study runs one worker. Each frame takes its turn in the Studio queue. The original sensor is 36 mm, lens 32 mm, horizontal fit. Only a 600 × 760 border of a 6400 × 3600 gate is rendered for the main comparisons. The physical stand-in is a cobalt block and a dark sill. Dawn follows the shared sun and sky. Day and night use the isolated rig's illustrative keys.

```powershell
$py = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { 'python' }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$scratch = if (Test-Path -LiteralPath 'D:/Constellate-render-cache') { 'D:/Constellate-render-cache/TideGate' } else { [IO.Path]::GetTempPath() }
$out = Join-Path $scratch ('fluids/replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $out | Out-Null
$env:TMP = $env:TEMP = $env:TMPDIR = $out
& $py -B -u -m cycles_device -m scenes.tide_gate.fluids.test
if ($LASTEXITCODE -ne 0) { throw 'Check the rig before rendering.' }
& $py -B -u -m cycles_device -m scenes.tide_gate.fluids.study $out all
if ($LASTEXITCODE -ne 0) { throw 'Check the scratch exposures before measuring.' }
node scenes/tide_gate/fluids/measure.cjs $out field control off square slant
```

[study.py](study.py) reuses the [controlled bench](../../../concepts/transport/bench/run.py) and calls `cycles_device.configure` after every reset. Each scratch JSON records the device, version, samples, seed, source hashes and image hashes. Timings include time in the queue. The series uses Blender 5.2.6, CUDA on the GTX 980 Ti, seed 173, 48 samples, fixed exposure 0 and AgX Medium High Contrast. The charts use a black world and white target. They share the instrument's colour management.

To regenerate the small files locally, run `node scenes/tide_gate/fluids/measure.cjs $out --publish` after the full batch. It checks matching devices and sources, meters the original EXRs, verifies the comparisons and writes only the local WebPs and `measurements.json`. Use `& $py -B -u -m cycles_device -m scenes.tide_gate.fluids.test --archive` to check the handoff against the sources and prints. No raw image or Blender cache belongs in this folder.
