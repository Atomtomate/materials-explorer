# Repeating the lee experiment

## Optional hook

The control is model 13 assembled normally. No hook is active in the public build. To compare the small alteration, use a fresh scene with the arc causeway, the registered turned stair, quiet ripples, exterior fetch and original glass. Install once **after** `expose.assemble` has finished, including the `--water-bend` operation, before rendering. The extension sees the scene in metres. It does not need the camera or the hour.

```python
from scenes.tide_gate.water.lee import pocket

details = pocket.build(scene)
bpy.context.view_layer.update()
try:
    # Render the same view through the normal host path.
    bpy.ops.render.render(write_still=True)
finally:
    pocket.restore(scene)
    bpy.context.view_layer.update()
```

In a standalone frozen copy that does not contain `lee`, put the parent of the study package (the new water folder) first on `sys.path` after loading the host and use `from lee import pocket`. Keep [pocket.py](pocket.py), [bound.py](bound.py) and [directional.py](directional.py) together. The exact hook is the same. To inspect the two other experiments substitute `from lee import directional as pocket` or `from lee import bound as pocket`. Apply one at a time. The latter is a diagnostic maximum suppression, inappropriate for a production surface.

### Placement

Use the western end of the .122 m dry face at **(4.3300, 6.9314) m** as origin. In plan, the rightward and sheltered unit axes are (1, −1.02) / A and (−1.02, −1) / A with A = √(1 + 1.02²). They give coordinates u and d. The .278 m upper edge, 1.33014 m behind the origin, supplies the width and length scale. The taper uses these four cubic ramp endpoints, in metres.

| Axis | Start | Full effect | Begin recovery | End |
| --- | ---: | ---: | ---: | ---: |
| Along edge u | −.88012945 | .23187055 | 3.07660976 | 4.18860976 |
| Behind face d | 0 | .83400000 | 4.78586432 | 7.00986432 |

The four outer (X,Y) corners are (3.71385, 7.55988), (7.26233, 3.94043), (2.25677, −.96698), (−1.29171, 2.65247) m before clipping by the scene. The factor on local short slopes is `1 − .20 × ramp(u) × ramp(d)`. Beyond this support that input stays at 1. No operation changes the base mesh, optics, heights, open sea, lights, staff, quay, treads or their registration. The whole formula, including the parent taper already present on the short branch, lives in the water material.

All three extensions link new outputs only to previously constant sockets. Removing their own labelled nodes recovers the original graph and socket values. Verified calls return to **226 nodes and 278 links** with graph signature `21e9b8697caaa4995f044d5ac809e728dba8ed90879f87329d36fd4c5123a319`. A clean host build also gives the control. The experiment is tied to this stone profile. If the causeway moves or rotates, recompute its footprint first.

## Frozen host

The exact cache is `D:/Constellate-render-cache/TideGate/water/lee`. Its `model-13` directory contains the private copy of `D:/Constellate-render-cache/TideGate/joint/model-13/code` and the day preflight, full daylight and full dawn reference records. Only the 40-sample daylight reference is used for pixel matching. The 36-sample `day-test.json` is a configuration check. The loaded 95-file scene index has SHA-256 `fd9bde49f1a113d431edff01eac814c3d05544c0430be729c8e039a43e07d698`. Index bytes are UTF-8 lines `name=hash`, sorted by name and terminated by LF.

```text
--fit drift ledge smalt pairedglass kite cartridge
--fittings pivots meridians valve staff buoys stand cleat reader
--craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses boarding race ridge petals departure tracery torrent loggia cleatlight breakers foils causeway limb sight bow belts inspection wetfoot seated outboard fetch crossing moor firstwatch pools whipping
--focus ripple --spectrum quiet --sub 4 --linear-print --water-bend --dawn-key 21 8.2
```

The inlet uses Blender 5.2.6 LTS, CUDA on the NVIDIA GeForce GTX 980 Ti, width 1024, height 576, seed 1827, 40 samples, five volume bounces, indirect clamp 36, exposure 0. Day uses 38° / 37° and no live circuits. A border is a crop of this fixed gate. The main four shots cover X = 548…1023, Y = 380…575. The two light decompositions use X = 744…951, Y = 432…575. The second short-wave phase uses X = 600…1023, Y = 420…575. Each pair uses the same border, seed, samples and denoising.

## Verification

Run the following from the nested `materials-explorer/desk/materials/studio` directory. The first run reads the small checked-in evidence. The second also needs the original D drive cache. Both checks are CPU only.

```powershell
$python = 'D:/Miniconda/envs/myenv/python.exe'
$d = 'scenes/tide_gate/water/lee'
$env:PYTHONUTF8 = '1'
$env:OPENBLAS_NUM_THREADS = $env:OMP_NUM_THREADS = $env:MKL_NUM_THREADS = '1'
& $python -B -u "$d/test.py"
& $python -B -u "$d/test.py" --raw
```

## Rebuild on D

For a fresh measurement, continue from the same directory with the same variables. Leave the original data untouched. The frozen runner always imports the private host above and verifies its revision. The additional copy below supplies the reference files for CPU checks of the new crops. Stop on any error. All four Blender calls are sequential and use the shared GPU queue. The original host calls `cycles_device.configure(scene)` after resetting.

```powershell
$root = 'D:/Constellate-render-cache/TideGate/water/lee'
$dest = Join-Path $root ('repeat-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $dest -ErrorAction Stop | Out-Null
Copy-Item -LiteralPath "$root/model-13" -Destination "$dest/model-13" -Recurse -ErrorAction Stop
$wheel = (Resolve-Path -LiteralPath '../../../../desk/materials/studio/.work/blender').Path
$env:PYTHONPATH = $wheel + [IO.Path]::PathSeparator + $PWD.Path
$env:NOCTURNE_PYTHON = $python
$env:TEMP = $env:TMP = $env:TMPDIR = $dest
$env:CUDA_CACHE_PATH = "$dest/cuda"
$env:OPTIX_CACHE_PATH = "$dest/optix"
$env:MPLCONFIGDIR = "$dest/matplotlib"

function Invoke-LeeStudyStep {
    param([string]$LogName, [string[]]$Arguments)
    & $python -B -u @Arguments *> "$dest/$LogName.log"
    if ($LASTEXITCODE -ne 0) { throw "See $dest/$LogName.log" }
}
Invoke-LeeStudyStep day-pair @('-m','cycles_device',"$d/run.py",'--dest',$dest,'--case','quiet','bound')
Invoke-LeeStudyStep day-lee @('-m','cycles_device',"$d/run.py",'--dest',$dest,'--case','directional','pocket')
Invoke-LeeStudyStep routes @('-m','cycles_device',"$d/separate.py",'--root',$dest,'--cases','quiet','bound')
Invoke-LeeStudyStep independent @('-m','cycles_device',"$d/phase.py",'--root',$dest,'--cases','quiet','pocket')
Invoke-LeeStudyStep forecast @("$d/sweep.py",'--root',$dest,'--forecast','--out','phases.json',
    '--cases','quiet','bound','directional','pocket','--map','quiet','bound','directional','pocket')
Invoke-LeeStudyStep realign @("$d/sweep.py",'--root',$dest,'--shifted','--map','quiet','pocket')
Invoke-LeeStudyStep wind @("$d/wind.py",'--root',$dest)
Invoke-LeeStudyStep corridor @("$d/corridor.py",'--root',$dest)
Invoke-LeeStudyStep daylight @("$d/readout.py",'--root',$dest)
Invoke-LeeStudyStep paths @("$d/route_meter.py",'--root',$dest)
Invoke-LeeStudyStep second @("$d/phase_meter.py",'--root',$dest)
Invoke-LeeStudyStep continuity @("$d/continuity.py",'--root',$dest)
Invoke-LeeStudyStep cards @("$d/reader.py",'--root',$dest)
Invoke-LeeStudyStep later @("$d/reader.py",'--root',"$dest/second",'--cases','quiet','pocket')
Invoke-LeeStudyStep plan @("$d/plan.py",'--root',$dest,'--out',$dest)
Invoke-LeeStudyStep plots @("$d/evidence_plot.py",'--root',$dest,'--out',$dest,'--paths')
```

The scripts keep the raw RGB32 EXRs and 16-bit PNGs on D. The viewer uses verified lossless WebPs made from the high bytes. Plain copies of the untouched PNGs go into the two anonymous decks. Reviewing them does not require the measurement software. The manual observations describe the archived images only. The original file checksums and timings in [evidence.json](evidence.json) identify that specific run. Fresh renders can differ slightly across drivers and devices.

The four main renders took roughly 32.6–35.5 seconds each after removing the shared queue wait. The two diagnostic borders and the two second-phase borders took 28.5–32.6 seconds each. One observation per condition cannot separate shader cost from ordinary variation. The exact added node counts and the queue times are archived.

At 1280 × 1900 in headless Chrome, all four comparison states displayed the same five plates at fixed pixel positions. In each state I compared every displayed RGB value with the corresponding control, treatment, second phase and full-field files. All values matched. The default matches the 20% taper in both panels. I also checked layout at widths 320, 390, 500, 980 and 1040 px. Narrow windows scale the images, so use the native plates for measurements.
