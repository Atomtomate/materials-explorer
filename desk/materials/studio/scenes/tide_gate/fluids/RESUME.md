# T6 paused at the project owner’s request · 28 December 2026

Set the environment variable `NOCTURNE_BLENDER_MODULES` to the folder containing the Blender Python module before replay.


The public module, arc, sleeves, original report and 36 verified plates remain unchanged. The optional fitting is `from scenes.tide_gate.fluids import vessel` then `vessel.build(scene, state="field")` once in a fresh host. Only module.py, candidate.py and vessel.py are needed. The compact fitting passed construction checks against stamp. Seven of nine hatch-3/code crops are saved in D:/Constellate-render-cache/TideGate/fluids/vessel1 and vessel-plates. All show both levels within 3.5 mm in the independent search. Night and day are complete. Dawn has the inlet only. The worker was stopped while waiting for dawn-left, before any file write. No running work. Leave FIFO tickets to the queue.

## Next step when asked

Run from the nested materials-explorer/desk/materials/studio in PowerShell. Resume only the two missing shots. Use one worker at a time.

```powershell
$py = 'D:/Miniconda/envs/myenv/python.exe'
$t6 = 'scenes/tide_gate/fluids'
$cache = 'D:/Constellate-render-cache/TideGate/fluids'
$env:PYTHONPATH = "$env:NOCTURNE_BLENDER_MODULES;$($PWD.Path)"
$env:TMP = $env:TEMP = $env:TMPDIR = $cache
& $py -B -u -m cycles_device "$t6/formed_host.py" "$cache/vessel1" vessel dawn-left dawn-right
node "$t6/vessel-meter.cjs" $cache vessel1 vessel dawn-left dawn-right
```

VESSEL.md, POCKET.md and REPLAY.md are drafts. Earlier controls through stamp and drawn's 8× bubble crop are complete. The side reflectors selectively lighten the ring, which remains dark. Heavy inlays look bold. Full harbour model 4 and 13 used the arc, with fewer readable marks than downsampling predicted.

Pending after dawn, use `-m cycles_device -m scenes.tide_gate.fluids.test_vessel stamp vessel louvre lozenge`. Louvre and lozenge are **untested in Blender**. See vessel-archive.cjs for exact directory/variant lists. Run formed_host.py on louvre1 and lozenge1 for night-front and night-left. Use --close night-front for blankSpot/unbored, polishSpot/polished, arcSpot/arc, vesselSpot/vessel and optionally louvreSpot/louvre. Use native_host.py with nativeArc/arc and nativeCandidate/vessel for both night eyes, then --small with smallArc/arc and smallCandidate/vessel plus day-front and dawn-front. No new full views.

The archive, viewer index, supplemental vessel-report.json and final recommendation are unfinished. After completing the retained series, generate vessel.json via vessel-archive.cjs --archive and review-data.js via review-data.cjs --write. Check the viewer, check_vessel.py and the replay commands. Keep source files already used by renders unchanged because receipts verify hashes. All heavy evidence and intermediate calculations are under the cache above. No publishing or staging.
