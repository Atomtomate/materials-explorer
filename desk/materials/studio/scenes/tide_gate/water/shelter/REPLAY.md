# Reproduce the shelter test

Run from the nested `materials-explorer/desk/materials/studio` directory. The optics and archive checks use NumPy and Pillow. Plotting also uses Matplotlib. The physical experiment needs the frozen model-9 copy, the local Blender distribution and its shared Cycles launcher. No part of the proof needs a new full-frame render.

## Inspect without rendering

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$d = 'scenes/tide_gate/water/shelter'
& $python -B -u "$d/test.py"
```

Add `--raw` for the source, EXR and numerical audit on the original cache. It reads `D:/Constellate-render-cache/TideGate/water/shelter`, including `model-9/code`, `model-9/day.json`, `model-9/day.png` and `model-9/day.exr`. The archive contains the hashes for all 70 sources used, the sky and camera parameters, beam guards, rays, image measurements and checks on the two added meshes. The archive test also compares the five accepted water sources to their model-9 versions.

## Inspect or remove the prop in a private assembly

```python
from scenes.tide_gate.water.shelter import aerostat

token = aerostat.apply(scene)
# Inspect the real geometry or render the unchanged camera in the normal host.
aerostat.restore(token)
```

The token is a collection. It owns two meshes and nine ordinary opaque materials. Installation is once per scene and the removal call takes only that collection. The optional module makes no render, world, visibility or light changes. The accepted water builder never imports this experiment.

## Rebuild in fresh scratch space

The original private copy preserves the complete frozen sources and all three manifests. Its location is fixed in [harbour.py](harbour.py). Camera, day state, focus, sky, simulation phase, active parts, source hashes and device must match the model-9 day manifest. The exact option lists set by that script are

```text
--fit wall ledge smalt octant kite cartridge
--fittings pivots meridians valve staff buoys stand cleat reader
--craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses ports race ridge petals
--focus chord --spectrum quiet --sub 4
```

The following commands run sequentially. The photo pair uses the same fixed inlet eye. The isolated airship inspection alone uses a separate scene and camera. Each Blender worker configures Cycles immediately after reset and uses the joint GPU queue. No raw file from the first study is overwritten. Stop on any nonzero process exit.

```powershell
$root = 'D:/Constellate-render-cache/TideGate/water/shelter'
$dest = Join-Path $root ('repeat-' + (Get-Date -Format 'yyyyMMdd-HHmmss'))
New-Item -ItemType Directory -Path $dest -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$root/model-9" -Destination "$dest/model-9" -Recurse -ErrorAction Stop
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:TEMP = $env:TMP = $env:TMPDIR = $dest
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = '1'

& $python -B -u -m cycles_device "$d/harbour.py" --dest $dest --render
& $python -B -u "$d/screen.py" --root $dest
& $python -B -u "$d/support.py" --root $dest
& $python -B -u -m cycles_device "$d/inspect_ship.py" --dest $dest
& $python -B -u -m cycles_device "$d/fly.py" --dest $dest --shots ship shadow
& $python -B -u "$d/aircheck.py" --root $dest
& $python -B -u "$d/banks.py" --root $dest
& $python -B -u -m cycles_device "$d/air_run.py" --dest $dest
& $python -B -u -m cycles_device "$d/counts.py" --dest $dest
& $python -B -u "$d/access.py" --root $dest
& $python -B -u "$d/figure.py" --root $dest --out $dest
& $python -B -u "$d/footprints.py" --root $dest --out $dest
& $python -B -u "$d/profile_plot.py" --root $dest --out $dest
& $python -B -u "$d/compare.py" --root $dest
```

`compare.py` without `--save` reports the paired metrics without publishing files into this study. The optional archive writer uses the original cache, original logs and figures. A repeat can have different GPU timings, floating-point roundoff, file metadata and binary hashes. Compare measured quantities. The archived original files remain the reference.

## Data keys

| File or section | Contents |
|---|---|
| `open`, `ship` | Matched 480 × 180 field crops, original combined EXR, eight observation passes and displayed PNG each |
| `shadow` | 736 × 66 crop of possible sea shadow, compared with the archived day |
| `banks.json` | A separate screen for shading in the low mist and alternative placements |
| `aircheck.json`, `air` | Projected shadow in the marine haze and a 304 × 120 daylight crop at its strongest point |
| `inspection` | Separate 720 × 320 view of the physical prop, 40 mm lens, 16 samples |
| `counts.json` | Non-rendering geometry audit before installation, with the prop and after removal |
| `boundary.npz` | Input vertices, normals and triangles checked before and after the field experiment |
| `screen.json` | Off-frame fractions and solar-safe short list |
| `support.json` | Calibration and the wider shelf sample |
| `raycheck.json` | Actual mesh intersections and intervening surface audit |
| `access.json`, `masks.npz` | Registered directions, sail tests, conditional response and spatial arrays |
| [evidence.json](evidence.json) | Compact combined archive, including inputs, hashes, costs, `day`, `distance`, `search` and `access` results |
