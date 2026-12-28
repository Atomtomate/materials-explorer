# T2 paused · 28 December 2026

Resume only on request. No worker or active subagent remains. The queued final daylight control was cancelled before it acquired the GPU. The Studio FIFO reclaims unlocked tickets.

**Last verified choice** — [ledge](followup/README.md), `tight.build(scene, "field", treatment="ledge")` at five volume bounces. The [49 images and 36 pairs](followup/compare.html), [optical transfer](followup/OPTICS.md) and original 25° controls are verified. Preserve them and the public module. Only edit inside this sky folder.

**Optional trial in progress** — [fold.py](fold.py) on locked model 8. Raw work lives at `D:/Constellate-render-cache/TideGate/sky/spire/fold-study`. The optical probe and five matched-series crops are complete. Dawn held the warm rim. The nearly flat shelf shortens from 27 to 9 px, total integrated extinction falls 7.07%. Two blue openings look punched through in daylight. Keep ledge pending review. Exploratory backing estimates in scratch are unverified. No backing treatment was installed. The optional report, archive and comparison checks are unfinished.

**Next step** — from nested `materials-explorer/desk/materials/studio`, follow the environment setup in [fold_study/REPLAY.md](fold_study/REPLAY.md) using the existing scratch root below. Skip the completed probe and frames. Run one command at a time through the shared queue.

```powershell
$root = 'D:/Constellate-render-cache/TideGate/sky/spire/fold-study'
$env:TEMP = $env:TMP = $root
$mod = 'scenes.tide_gate.sky.fold_study'
& $python -B -u -m cycles_device -m "$mod.capture" $root ledge-day-7319
& $python -B -u -m cycles_device -m "$mod.even" "$root/field"
& $python -B -u -m cycles_device -m "$mod.capture" $root ledge-night-1827 fold-night-1827
node scenes/tide_gate/sky/fold_study/archive.cjs $root
```

Check the two daylight seeds, including the 1,984 dense pixels covering the fine filter. Inspect the night seam and arm. Consider a thin physical backing only if needed. Finish the optional README, report and verification per replay instructions. No parent edits, staging, publishing or other-session messages.
