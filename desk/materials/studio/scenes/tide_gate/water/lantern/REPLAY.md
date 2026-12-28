# Replay the inspection lamp

## Use the opt-in module

The shielded fitting uses [visor.py](visor.py) together with its common pressure body in [module.py](module.py). Install once in a clean assembly after the turned stair, indigo returns and Buoys light group are present. Preserve the mood switches. In model-10 each mood gets a new scene.

```python
from scenes.tide_gate.water.lantern import visor as inspection

setting = 8.5 if scene.get("tideMood") == "dawn" else 68.0
record = inspection.build(scene, "field", budget=setting)
```

For the unpowered comparison use `inspection.build(scene, "control", budget=68)` instead. With the fixture still installed, use `inspection.set_state(scene, "control")` to leave the fitting dark or `inspection.set_state(scene, "field", budget=setting)` to re-evaluate the switches. Recalculate `setting` after changing mood in a live scene. The module reads the switches at call time. It does not install drivers or handlers. Remove the fitting once with `inspection.restore(scene)`.

The default 68 reproduces the full-power night and dawn trials. The 8.5 dawn record reuses the same zero-strength dark control. Every energy setting is checked on the actual shader. The two independent day inspections show the original hood straight on and the grille at a three-quarter angle. Only the dock pairs are matched camera comparisons.

Only the milk-glass face has a nonzero emission setting in a powered field. Both objects use the existing `Buoys` group. The module adds no light objects and writes no world, visibility or camera settings. The input `budget` is peak emission strength times opal area in scene units. The field guard checks both `tideBuoys` and an explicit dawn or night mood. All day calls leave the source dark. To reproduce the first broad-beam trial only, import `module as inspection` in a clean assembly. Use just one builder per scene.

## Inspect without rendering

From the nested `materials-explorer/desk/materials/studio` folder, with NumPy and Pillow available, run the following in PowerShell 7. Use the Studio Python environment or set `NOCTURNE_PYTHON` to its executable. Run the first check without the cache, then add `--raw` on a machine that has both original fields.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$env:PYTHONUTF8 = '1'
$d = 'scenes/tide_gate/water/lantern'
& $python -B -u "$d/test.py"
```

Add `--raw` to verify the original cache, frozen inputs, full-bit-depth PNGs, EXR measurements and the spatial tests. The default cache is `D:/Constellate-render-cache/TideGate/water/lantern`. The previous shelter study’s saved mesh and boundary description live in the sibling `shelter` directory on D. The wave check requires those two files and verifies the mesh digest and harmonics. No old images are substituted into a dark or powered exposure.

The [viewer](compare.html) uses local files and standard radio controls. At 1280 × 920 the Chrome screenshots of all seven selected states and the day inspection matched the archived RGB bytes exactly. The layout was also checked at 320, 390 and 500 pixels wide. Small windows scale the images, so use the original plates for measurements.

The archived run passed `test.py --raw` against all 54 image files and both original fields. A separate direct comparison found exact agreement between the high bytes of the nine RGB16 prints and all 2,438,016 channel values in the lossless WebPs. The 76 source files and three input manifests matched the original model-10 folder in both working copies.

## Rebuild the paired evidence

The private copy of `joint/model-10/code`, manifests, full night and dawn references, and associated EXRs are in `lantern/model-10` on D. The runner imports the frozen sources directly from this read-only copy. Each rebuild validates the host’s configured eyes, materials, lights, mesh counts and hashes against its originals. It adds the optional fitting only after the clean assembly. The exact model options follow.

```text
--fit wall ledge smalt octant kite cartridge
--fittings pivots meridians valve staff buoys stand cleat reader
--craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses boarding race ridge petals departure tracery torrent loggia cleatlight
--focus chord --spectrum quiet --sub 4
```

The scripts use the inlet at 1024 × 576 with 40 samples, five volume bounces, seed 1827 and a 520 × 176 border, X = 504…1023, Y = 400…575. The day inspection alone uses a separate underwater eye, 36 samples and a 384 × 224 crop. The day gate first checks the original inlet and all twelve circuit combinations. No full frame is rendered.

Run the commands below sequentially, from the same Studio directory, and stop on any error. The Blender launcher uses the shared queue. The frozen assembly calls `cycles_device.configure` after its reset. A new output directory protects all measured originals. The project and frozen source files stay untouched.

```powershell
$d = 'scenes/tide_gate/water/lantern'
$root = 'D:/Constellate-render-cache/TideGate/water/lantern'
$dest = Join-Path $root ('repeat-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dest -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$root/model-10" -Destination "$dest/model-10" -Recurse -ErrorAction Stop
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:NOCTURNE_PYTHON = $python
$env:PYTHONUTF8 = '1'
$env:TEMP = $env:TMP = $env:TMPDIR = $dest
$env:CUDA_CACHE_PATH = "$dest/cuda"
$env:OPTIX_CACHE_PATH = "$dest/optix"
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = '1'

$frozen = 'D:/Constellate-render-cache/TideGate/joint/model-10'
node scenes/tide_gate/synthesis/groups.cjs "$frozen/night.json" "$frozen/dawn.json" > "$dest/model-groups.json"
& $python -B -u "$d/survey.py" --root $dest
& $python -B -u "$d/refine.py" --root $dest
& $python -B -u "$d/challenge.py" --root $dest
& $python -B -u "$d/plan.py" --root $dest --out $dest
& $python -B -u -m cycles_device "$d/field.py" --mood night --shots dark lit --dest $dest *> "$dest/night.log"
& $python -B -u -m cycles_device "$d/check_mount.py" --inspection --dest $dest *> "$dest/day.log"
& $python -B -u "$d/sight.py" --root $dest
& $python -B -u "$d/registration.py" --root $dest --solve
& $python -B -u "$d/meter.py" --root $dest --mood night
& $python -B -u "$d/louvres.py" --root $dest
$v = Join-Path $dest 'visor'
New-Item -ItemType Directory -Path $v -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$dest/model-10" -Destination "$v/model-10" -Recurse -ErrorAction Stop
Copy-Item -LiteralPath "$dest/refine.json" -Destination "$v/refine.json" -ErrorAction Stop
foreach ($mood in 'night','dawn') {
    & $python -B -u -m cycles_device "$d/visor_run.py" --mood $mood --shots dark lit --dest $v *> "$v/$mood.log"
}
& $python -B -u -m cycles_device "$d/service.py" --dest $v *> "$v/day.log"
$low = Join-Path $dest 'standby'
New-Item -ItemType Directory -Path $low -ErrorAction Stop | Out-Null
& $python -B -u -m cycles_device "$d/visor_run.py" --mood dawn --shots lit --budget 8.5 --dest $low *> "$low/dawn.log"
& $python -B -u "$d/sight.py" --root $v
& $python -B -u "$d/registration.py" --root $v --solve
& $python -B -u "$d/meter.py" --root $v --mood night
& $python -B -u "$d/grille.py" --root $dest --out $dest
& $python -B -u "$d/reading.py" --root $dest --out $dest
& $python -B -u "$d/archive.py" --root $dest --save --out $dest
Copy-Item -LiteralPath "$d/compare.html","$d/README.md","$d/METHOD.md","$d/REPLAY.md" -Destination $dest -ErrorAction Stop
```

Matplotlib is used only for the figures. The original host copy stays the source of the Blender assembly even when `--dest` selects a fresh output directory. The copied manifests in that directory support the numerical checks. The output JSON includes device, queue-inclusive times and file hashes. Replay timings may differ with shared GPU load. The [method](METHOD.md) distinguishes estimates from measured display and energy data.
