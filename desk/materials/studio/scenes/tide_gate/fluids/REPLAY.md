# Replaying the sight study

Set the environment variable `NOCTURNE_BLENDER_MODULES` to the folder containing the Blender Python module before replay.


> This experiment is in progress. The paired viewer and final measurements are pending. The steps below describe the intended replay.


Open the viewer from this folder to compare the saved images offline. [The study](VESSEL.md) explains the hardware and reading thresholds. [The pocket note](POCKET.md) covers the ray calculations. This series leaves the original [public report](report.json) and its 36 pictures intact.

## Verify the record without a render

Use PowerShell from the nested `materials-explorer/desk/materials/studio` directory. The working example below uses the machine and Blender environment used for the tests. The checks read the supplemental archive and the earlier studies. The final two lines also reread the retained EXRs and PNGs on D, including the coordinating session’s model 4 and model 13 previews.

```powershell
$py = 'D:/Miniconda/envs/myenv/python.exe'
$t6 = 'scenes/tide_gate/fluids'
$cache = 'D:/Constellate-render-cache/TideGate/fluids'
$blender = $env:NOCTURNE_BLENDER_MODULES
$env:PYTHONPATH = "$blender;$($PWD.Path)"
$env:TMP = $env:TEMP = $env:TMPDIR = $cache
& $py -B -u "$t6/check_vessel.py"
node "$t6/review-data.cjs" --check
node "$t6/vessel-archive.cjs" $cache --check
node "$t6/harbour-meter.cjs" $cache --check
```

The local receipt `vessel.json` includes the host revision, its file digests, the common laboratory settings, per-frame measurements, image hashes and the code dependencies. It references the [original host archive](host-measurements.json) for the camera, crop, switch and lighting within each matched pair. The small and magnified borders also retain their own coordinates. PNG and EXR file digests are receipts of the recorded run. A fresh render can differ in metadata and sampling.

## Check the optional build

The three runtime files are [module.py](module.py), [candidate.py](candidate.py) and [vessel.py](vessel.py). In a fresh host call the following once at the fluids position.

```python
from scenes.tide_gate.fluids import vessel
record = vessel.build(scene, state="field")
```

The call includes the original instrument, the arc and the passive fitting. Leave the other six studies and the work lamp in place. The normal host sets `tidePilot`. The control state removes just the two liquid absorption colours. The isolated test also forces the switch on by day and off at night.

```powershell
& $py -B -u -m cycles_device -m scenes.tide_gate.fluids.test_vessel stamp vessel
```

For the full set of mechanical checks, replace `stamp vessel` with `pressed drawn return_cell splitter polished barrel frit glaze core basin cove stamp vessel`. Each assembly starts in a fresh Blender scene.

## Render a small comparison

The host adapter imports the locked files at `D:/Constellate-render-cache/TideGate/joint/hatch-3/code` read-only. It uses the original 32 mm camera or a 30° side eye. The central inlet and both side views share a 5120 × 2880 gate and 480 × 608 render borders. The actual work lamp and all retained nearby parts are present. This is a local check of the gauge. No full view is required.

Use one Blender process at a time. Run the following sequentially into a fresh folder. The adapter refuses to overwrite an existing crop. Every render enters the installed Cycles queue, including multiple shots issued in one command.

```powershell
$name = 'repeat-' + [guid]::NewGuid().ToString('N')
$run = Join-Path $cache $name
New-Item -ItemType Directory -Path $run | Out-Null
$env:TMP = $env:TEMP = $env:TMPDIR = $run
& $py -B -u -m cycles_device "$t6/formed_host.py" $run vessel night-left night-front
node "$t6/vessel-meter.cjs" $cache $name vessel night-left night-front
```

The regular meter uses the retained arc as the reference. The two paths on its command line identify the evidence root and a subdirectory within it.

For another view, use `dawn`, `day` or `night` followed by a hyphen and `front`, `left` or `right`. Keep the camera and exposure from the adapter. To reproduce an intermediate treatment, read its `dir` and variant suffix in the [series list](vessel-archive.cjs) and give the variant name in place of `vessel`. The two earlier references use the [host](host.py) and [45% sleeve runner](DEPTH.md).

The large gas pocket is a 304 × 224 border at the original eye on a 40960 × 23040 gate. Its optical controls use 64 samples. The native small tests have their own image formation, including the denoiser. The 1600 × 900 gate uses 24 samples and the 1024 × 576 gate uses 36. For example, after the setup above, run these individually into distinct new subfolders.

```powershell
& $py -B -u -m cycles_device "$t6/formed_host.py" "$run/recess" drawn night-front --close
& $py -B -u -m cycles_device "$t6/native_host.py" "$run/normal" vessel night-left
& $py -B -u -m cycles_device "$t6/native_host.py" "$run/small" vessel night-left --small
node "$t6/native-meter.cjs" $cache "$name/small" vessel night-left
```

## Recompute the numerical controls

These commands read the stored raw observations. They have no Blender dependency. The output masks and geometric predictions go into the new run directory. The horizon check requires the two recorded day-right tests.

```powershell
$env:OPENBLAS_NUM_THREADS = $env:MKL_NUM_THREADS = $env:OMP_NUM_THREADS = '1'
foreach ($script in 'pocket','fold_trace','heel_trace','wing_trace','wing_mesh','groove','louvre_trace') {
    & $py -B -u "$t6/$script.py" "$cache/arc1" --save "$run/pocket"
    if ($LASTEXITCODE) { throw $script }
}
& $py -B -u "$t6/press_error.py" --save "$run/pocket"
& $py -B -u "$t6/horizon.py" $cache --save "$run/pocket"
& $py -B -u "$t6/path_figure.py" "$cache/arc1" "$run/pocket/ray-paths.svg"
```

The following checks use the original masks, registered EXRs and prints in the evidence directory. They isolate the recess, work lamp, rear reflectors and inlays respectively.

```powershell
node "$t6/pocket-difference.cjs" $cache blankSpot drawSpot unbored drawn front
node "$t6/fold-meter.cjs" $cache drawSpot polishSpot front --polished --close
node "$t6/rim-meter.cjs" $cache basin1 cove1 basin cove left
node "$t6/scale-meter.cjs" $cache cove1 stamp1 cove stamp left 1024
```

Use the archive's `--check` option for read-only verification. Its separate `--archive` mode rebuilds the study plates and numerical receipt from the original directory layout. The offline index can be regenerated from that receipt with `node "$t6/review-data.cjs" --write`.
