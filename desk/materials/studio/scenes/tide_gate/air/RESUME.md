# T1 paused on the project owner’s request · 28 December 2026

Set the environment variable `NOCTURNE_BLENDER_MODULES` to the folder containing the Blender Python module before replay.


No active worker or agent. Stopped the sole T1 process while waiting in the FIFO. Leave shared tickets alone. Resume only on request.

The original seven plates and public module are intact. Prefer `drift.build(scene, "field")` at all hours. Its control restores wall D. [D/F day](reach/SHORE.md), [dawn and night](reach/TRANSFER.md), [beam](reach/BEAM.md), [phase](reach/PHASE.md) and [two-seed 4× stripes](reach/STRIPES.md) are measured. The 21° checks were geometric only. No new variants. The transfer and shore checks passed. The fitted report remains in testing with the interim 18-inlet ledger.

Only the first native crop, `day-open-float-off-1827-24`, completed. Resume the 11 missing small crops in one worker from nested `materials-explorer/desk/materials/studio`. Preserve the existing D: cache and frozen hatch-3 host.

```powershell
$s='scenes/tide_gate/air/reach'
$c='D:/Constellate-render-cache/TideGate/air/reach'
$py='D:/Miniconda/envs/myenv/python.exe'
$env:PYTHONPATH="$env:NOCTURNE_BLENDER_MODULES;$PWD"
$env:TEMP=$env:TMP=$c
$env:OPENBLAS_NUM_THREADS='1'
$env:OMP_NUM_THREADS='2'
$todo=@(node "$s/cases.cjs" | Where-Object { $_ -match '-float-' -and !(Test-Path "$c/final/$_-24.json") })
if ($todo.Count) { & $py -B -u -m cycles_device "$s/harbour.py" "$c/final" @todo --wind "$s/../wall.py" }
```

After successful completion follow [Replay](reach/REPLAY.md). Run meter `--float`, print_raw, full meter `--save` with `--other=$c/attempts/B/frames` and `--rays=$c/rays.json`, then influence.cjs `$c --save`. The phase archive is already saved. Inspect native versus 4× and raw versus denoised prints, finish STRIPES and the fitted README, update reach/report.json, run verify.test.cjs and verify_transfer.cjs, check_view, original test_air, tracker, catalogue and status. Edit only air/. No staging or publication.
