# Replay the harbour study

[Findings](README.md) · [Protocol](PROTOCOL.md) · [Camera and material lock](lock.json) · [All case names](cases.cjs)

## Try the candidate

The public [module](../module.py) retains its original field and control. In a separate build, use the [wall module](../wall.py) **in the T1 slot only**. Start with an empty slot for each run. Keep [wind.py](../wind.py) beside it.

```python
from scenes.tide_gate.air import wall
receipt = wall.build(scene, "field")
```

For the equal-quantity control, `wall.build(scene, "control")` calls the Wind B field. With a regular package import, `wind.build(scene, "control")` calls the original field. Each build uses only Blender, the Python standard library and its sibling modules. T1 has no emitters. It never switches a host lamp.

For a separate cropped A/B with the frozen harbour, [harbour.py](harbour.py) selects the original field, no T1, or a custom field using the names `original`, `open` and `wind`. Custom fields use the same raw names in **separate** folders. The driver appends the chosen T1 last on every build. The host runs its own setup, light groups and compositor. The script refuses mismatched source digests and existing exposure names.

## Read the evidence

Work from the nested `desk/materials/studio`. [The local comparison](look.html) can be opened as a file. It reads the saved prints and [selected readings](readings.js) without a server. Select a mood and a pair before hiding labels. Revealing the labels retains their order. Use the A and B buttons to compare prints in the same position. [Beam switch](look.html#beam) compares the gate lamp with itself switched off at fixed T1. [Far buoy](look.html#stripe) has its own seed and denoising controls. At night, select **Gate Beam off and on** to follow the two bands through the switch at fourfold scale. Open removes T1 only. The outer haze from the scene remains.

```powershell
$study = 'scenes/tide_gate/air/reach'
$frozen = 'D:/Constellate-render-cache/TideGate/joint/hatch-3/code'
$cache = 'D:/Constellate-render-cache/TideGate/air/reach'
node --test "$study/verify.test.cjs"
node "$study/cases.cjs"
node "$study/meter.cjs" "$cache/final" "--rays=$cache/rays.json" "--other=$cache/attempts/B/frames"
node "$study/context.cjs" (Join-Path $cache '../../joint')
node "$study/proofs.cjs"
node "$study/angles.cjs"
node "$study/glint.cjs"
node "$study/influence.cjs" $cache
node scenes/tide_gate/synthesis/track.cjs --host $frozen
```

The first two commands use only the saved project files. The meter needs the original EXRs on D. It checks hashes for all ten linear passes and the PNG of each exposure. For a single frame omit `--other` and append the complete tag, for example `day-original-scope-off-1827-24`. With no flags the meter only reads. The context command checks the coordinating session's previews separately. It requires the exact [archived context](context.json).

## Fresh run

Run the [shared launch instructions](../../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence) in this Studio session to set `$python` and `PYTHONPATH` and verify the Blender wheel. If the wheel lives in an older checkout, include only its `.work/blender` directory in `PYTHONPATH`. Keep the frozen directory read-only throughout.

```powershell
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '2'
$work = Join-Path $cache ('replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $work | Out-Null
$env:TEMP = $env:TMP = $work
& $python -B -u -m cycles_device "$study/check_wind.py"
& $python -B -u -m cycles_device "$study/check_wall.py" "$work/map.json"
& $python -B -u -m cycles_device "$study/pathcheck.py" "$work/rays.json" --root $frozen --wall "$study/../wall.py"
```

For just the two day crops use the command below. Each frame takes its own turn on the shared queue. The prefixes describe mood, medium, crop, Beam switch and seed. Samples default to 24 and become the final suffix of every file name. These are border renders with the original inlet perspective.

```powershell
& $python -B -u -m cycles_device "$study/harbour.py" "$work/pair" day-original-inlet-off-1827 day-wind-inlet-off-1827 --root $frozen --wind "$study/../wall.py"
node "$study/meter.cjs" "$work/pair" "--rays=$work/rays.json"
```

For the earlier proof use its archived file as an explicit field override. These two prints belong to a separate comparison. They cannot enter the final archive by accident.

```powershell
& $python -B -u -m cycles_device "$study/harbour.py" "$work/proof" day-wind-inlet-off-1827 dawn-wind-inlet-on-1827 --root $frozen --wind "$study/trials/A/wind.py"
node "$study/meter.cjs" "$work/proof"
```

For the complete set pass all case names to one worker, or run consecutive subsets in a single fresh folder. The 45 primary exposures include three moods, four isolated Beam switches, and the distant buoy by day and at dawn at two seeds and two scales. Eight of these exposures repeat the buoy at night at the larger scale, including another matched Beam switch at each seed. Five additional Wind B exposures supply the wall control and two more Beam switches.

```powershell
$cases = @(node "$study/cases.cjs")
$wind = @($cases | Where-Object { $_ -match '-wind-inlet-' })
& $python -B -u -m cycles_device "$study/harbour.py" "$work/final" @cases --root $frozen --wind "$study/../wall.py"
& $python -B -u -m cycles_device "$study/harbour.py" "$work/control" @wind --root $frozen --wind "$study/../wind.py"
node "$study/meter.cjs" "$work/final" "--rays=$work/rays.json" --float
& $python -B -u -m cycles_device "$study/print_raw.py" "$work/final"
node "$study/meter.cjs" "$work/final" "--rays=$work/rays.json" "--other=$work/control"
```

`--float` and the raw print step write only inside the scratch folder. The second pass through AgX uses the original noisy samples. It performs no extra scene render. To replace the project archive intentionally, append `--save` to the final meter command. That writes the WebPs, readings, rays and metrics. The ordinary commands above preserve the archive. For a browser check, run `node "$study/check_view.cjs" $work`. It uses local Playwright and either Chromium or installed Chrome. To verify the original seven plates use `& $python -B -u -m cycles_device -m scenes.tide_gate.air.test_air`.

## Fitted angular control

The separate [broad HG override](broad.py) preserves the **original** low banks. It changes only the three g values that were varied on the earlier bench. The custom module uses the same driver's `--wind` argument, so the raw names in the separate `broad` directory contain `wind`. The [angle meter](phase.cjs) verifies the source hash, the three changed parameters and the paired controls before naming each archived plate `broad`. It expects sibling directories `broad` and `final` with `rays.json` in their parent.

```powershell
$angles = @(node "$study/phase.cjs" --cases)
& $python -B -u -m cycles_device "$study/harbour.py" "$work/broad" @angles --root $frozen --wind "$study/broad.py"
node "$study/phase.cjs" $work
```

The six extra crops share the primary series' original controls. Only `--save` on this second meter writes to the project’s `angles` folder. To inspect the existing cache use `node "$study/phase.cjs" $cache`.

The [pixel sensitivity check](influence.cjs) reads all 24 fourfold captures, including the angular controls. Use `node "$study/influence.cjs" $work`. It reports a pooled contrast, 5% trimming at each end of each band and the full range from omitting any one pixel. This check followed the variable second dawn control. It never replaces the full-band primary readings. After saving the main and angular ledgers, `--save` verifies every receipt against them before archiving the individual Y, Beam and Natural samples.

## Earlier wall and right-bank trials

The [spacing comparison](look.html#walls) retains all five Wind B controls. With the case names from the full run, repeat them in a separate folder using the archived C source and its adjacent Wind B companion.

```powershell
& $python -B -u -m cycles_device "$study/harbour.py" "$work/wall-C" @wind --root $frozen --wind "$study/trials/C/wall.py"
node "$study/meter.cjs" "$work/wall-C" "--rays=$study/trials/C/rays.json"
```

In the original scratch directory, `node "$study/attempt.cjs" "$cache/attempts/C"` checks the C archive against its own rays and the open frames. The earlier, two-shot A proof uses the same command with `A`. These archival tools write to the project only with an explicit `--save`. `proofs.cjs` checks the extra viewer labels and hashes.

The [right wall](look.html#shore) uses a smaller day-only border, so the two sides of the comparison have identical denoiser context. For a fresh replay, first produce the D dawn inlet receipt above. Use one fresh work folder and keep the three companion modules together on D. The CLI profile reads its own copy of the E or F module in that process only. The following example repeats seed 1827.

```powershell
$bank = Join-Path $work 'shore'
$dawn = Join-Path $work 'final/dawn-wind-inlet-on-1827-24.json'
& $python -B -u -m cycles_device "$study/shore.py" $bank --cases D open --seeds 1827 --root $frozen
foreach ($tag in @('E','F')) {
    $trial = Join-Path $bank $tag
    $folder = Join-Path $trial 'scenes/tide_gate/air'
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
    Copy-Item -LiteralPath "$study/shore/$tag/drift.py","$study/../wall.py","$study/../wind.py" -Destination $trial
    Copy-Item -LiteralPath "$trial/drift.py" -Destination $folder
    $paths = $env:PYTHONPATH
    try {
        $env:PYTHONPATH = "$trial;$paths"
        & $python -B -u -m cycles_device "$study/check_drift.py" $dawn "$trial/audit.json" --paths "$work/rays.json"
    } finally { $env:PYTHONPATH = $paths }
    & $python -B -u -m cycles_device "$study/shore.py" $bank --cases $tag --seeds 1827 --root $frozen --drift "$trial/drift.py"
    node "$study/shore.cjs" $bank "--variant=$tag"
}
& $python -B -u -m cycles_device "$study/cliff.py" "$bank/cliff.json" --trial "E=$bank/E/drift.py" "F=$bank/F/drift.py" --root $frozen
& $python -B -u -m cycles_device "$study/eyelet.py" "$bank/eyelet.json" --root $frozen
node "$study/eyelet.cjs" $bank --replay
```

The saved case directories are also readable without Blender. Use `node "$study/shore.cjs" "$cache/shore" --variant=E` or change the letter to inspect a different proof. The project keeps the [first audit](shore/E/audit.json) and each matched print together, even after another variant is selected.

The cap meter binds its readings to the three exact saved receipt hashes. For the existing evidence run `node "$study/eyelet.cjs" "$cache/shore"`. In a fresh replay `--replay` checks the same material fingerprints, camera, neighbours and exposure without requiring the same queue timing. It disables saving.

## Carry F through the two lit hours

Use the [local profile](../drift.py) in a clean T1 slot at every hour. Keep the two sibling files next to it.

```python
from scenes.tide_gate.air import drift
receipt = drift.build(scene, "field")
```

In another clean build, `drift.build(scene, "control")` restores the measured D field. In the [transfer test](TRANSFER.md) the two new prints share D's frozen neighbouring parts and eight lights. They have their own directory. The transfer meter checks the same D and F materials as the earlier daylight bank. D and open controls come from the full-width inlet **crops** in the primary archive, never from a second fit.

```powershell
& $python -B -u -m cycles_device "$study/harbour.py" "$work/transfer" night-wind-inlet-on-1827 dawn-wind-inlet-on-1827 --root $frozen --wind "$study/../drift.py"
& $python -B -u -m cycles_device "$study/sunbreak.py" "$bank/sunbreak.json" --paths "$work/rays.json" --root $frozen
node "$study/transfer.cjs" $work --replay
node --test "$study/verify_shore.cjs" "$study/verify_transfer.cjs"
```

The dry sun queries do not render or change the frozen key. Use `node "$study/transfer.cjs" $cache` for the original receipt check. Only `--save` writes its matching plates, metrics and viewer readings. That flag cannot be combined with `--replay`.
