# Wind folds · reproduce the comparison

> This experiment is in progress. The paired viewer and final measurements are pending. The steps below describe the intended replay.


Paired views · Results and limits · [Optical and image tests](METHOD.md)

## Try it in a private host

Keep [module.py](../module.py), [cumulus.py](../cumulus.py), [spire.py](../spire.py), [tight.py](../tight.py) and [fold.py](../fold.py) together. Only the last file is new to this experiment. Keep the existing host world, light switches, camera, sample count and five volume bounces. Choose **one** route.

If the host already builds the exact 42-billow `ledge`, run this once before capture. The material is shared across its shells. This is the route used in [capture.py](capture.py).

```python
import bpy
from scenes.tide_gate.sky import fold

record["parts"]["sky"] = fold.refit(
    scene.collection.children["sky • Rising cloud"],
    record["parts"]["sky"],
)
bpy.context.view_layer.update()
```

For a clean assembly use the following in place of its sky call.

```python
from scenes.tide_gate.sky import fold

record["parts"]["sky"] = fold.build(scene, "field")
```

`fold.build(scene, "control")` leaves the distant air empty. The comparison here holds the unmodified ledge as its material control. Include the five source files in any private source manifest. No changes to the common host's fitting choices are needed for the in-place route.

## Inspect offline

Run from the nested `materials-explorer/desk/materials/studio`. Node and the installed Studio dependencies suffice for archive verification. The page itself works directly from disk. Its first four pairs are lossless WebP copies at 8 bits per channel for display. The final three are numerical diagrams. The input record describes the 32-bit EXRs and 16-bit PNGs used for measurement.

```powershell
$study = 'scenes/tide_gate/sky/fold_study'
node "$study/verify.cjs"
node "$study/detail.cjs"
node scenes/tide_gate/sky/followup/verify.cjs
```

## Generate fresh evidence

The [loader](fixture.py) uses the read-only `model-8` code, plus `day.json`, `dawn.json` and `night.json`. It checks their three hashes, all 63 host sources and four local cloud dependencies before importing. `day-test.json` is an earlier setup check. The reference used here is the completed day render. The raw comparison also needs the three matching full-frame EXRs and PNGs. The chamber test and original 25° bench are separate.

These PowerShell commands use the shared workstation layout. Keep a single worker. The optical probe uses Blender's CPU fields without rendering. Each requested border takes its own Studio FIFO turn. All intermediate files go into a new private folder.

```powershell
$python = 'D:/Miniconda/envs/myenv/python.exe'
$env:NOCTURNE_PYTHON = $python
$wheel = (Resolve-Path -LiteralPath '../../../../desk/materials/studio/.work/blender').Path
$env:PYTHONPATH = (@($wheel, $PWD.Path, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:PYTHONIOENCODING = 'utf-8'
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = '2'
$env:T2_MODEL8 = 'D:/Constellate-render-cache/TideGate/joint/model-8'
$root = Join-Path 'D:/Constellate-render-cache/TideGate/sky' ('fold-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
$env:TEMP = $env:TMP = $root
$study = 'scenes/tide_gate/sky/fold_study'
$mod = 'scenes.tide_gate.sky.fold_study'
& $python -B -u -m cycles_device -m "$mod.probe" "$root/field"
if ($LASTEXITCODE -ne 0) { throw 'Optical check failed' }
& $python -B -u -m cycles_device -m "$mod.even" "$root/field"
if ($LASTEXITCODE -ne 0) { throw 'Equal-integral comparison failed' }
& $python -B -u -m cycles_device -m "$mod.capture" $root ledge-dawn-1827 fold-dawn-1827
if ($LASTEXITCODE -ne 0) { throw 'Dawn pair failed' }
& $python -B -u -m cycles_device -m "$mod.capture" $root ledge-day-1827 fold-day-1827 fold-day-7319 ledge-day-7319
if ($LASTEXITCODE -ne 0) { throw 'Day pairs failed' }
& $python -B -u -m cycles_device -m "$mod.capture" $root ledge-night-1827 fold-night-1827
if ($LASTEXITCODE -ne 0) { throw 'Night pair failed' }
node "$study/archive.cjs" $root
node "$study/viewer.cjs" $root
```

To repeat only one crop, pass its single tag to the capture command after the probe. Existing frames are protected. The raw archive check requires all eight. The viewer test uses the local Composer Playwright package and Chrome. It inspects the installed archive and saves desktop and mobile screenshots in the supplied scratch folder.

The raw archive command above is read-only. Adding `--archive` explicitly regenerates the optional study's plates and measurements. Run verification again after regeneration. Neither path writes to the original or ledge archives.
