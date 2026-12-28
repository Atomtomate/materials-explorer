# Replay the cloud comparisons

Everything runs from the **nested** `materials-explorer/desk/materials/studio`. The current public component stays in [module.py](../module.py). The alternatives import it by relative path. Keep `module.py`, `cumulus.py`, `spire.py` and `tight.py` together.

## Swap in one bank

On a private copy of the host, omit `sky` when assembling and add the chosen bank once before capture. The default `field` adds volumes. The `control` call adds nothing.

```python
from scenes.tide_gate.sky import tight

args.without = list(dict.fromkeys([*args.without, "sky"]))
scene, record = expose.assemble(args, mood)
record["parts"]["sky"] = tight.build(scene, "field", treatment="ledge")
bpy.context.view_layer.update()
```

The example assumes the caller already imported bpy and the intended expose module. Include all four cloud inputs in the caller's manifest. The host's pre-intervention object count excludes the new bank. In this study each frame records the original pre-intervention scene, then `field`, `studySource` and the separate geometry build time. For a blind comparison keep the same host, light switches, camera, sample count and seed for each exported pair.

For a private replay that already built the exact 42-billow `spire` in `model-5`, use the following once before capture. The retained material and all user light switches stay as built. This is the route used in [watch.py](watch.py). The assertions require the original transforms. Do not combine the two routes.

```python
from scenes.tide_gate.sky import tight

record["parts"]["sky"] = tight.refit(
    scene.collection.children["sky • Rising cloud"],
    record["parts"]["sky"], treatment="ledge",
)
bpy.context.view_layer.update()
```

| Treatment | Callable for a clean scene |
| --- | --- |
| Clear | `module.build(scene, "control")` |
| Original | `module.build(scene)` |
| Layout | `cumulus.build(scene, treatment="layout")` |
| Firmer edge | `cumulus.build(scene)` |
| Two crests, smooth | `spire.build(scene, treatment="towers")` |
| Two crests, cellular | `spire.build(scene)` |
| Same two crests inside a tighter boundary | `tight.build(scene)` with [tight.py](../tight.py) alongside the three inputs |
| Rear lobes staggered under the same lighting | `tight.build(scene, treatment="ledge")` |

The [plug control](slot.py) adds one billow to the original 23 at (165, 398, 63) m with half-extents (23, 21, 17) m. Its density parameters come from the original mesh material. The position is `render.PLUG`. Use the separate `slot` runner below so that only this extra lobe gets a trimmed hull, avoiding a shared face with billow 13. It is absent from both drop-ins.

## Check the archive

The first command needs Node and the installed Studio dependencies. It checks all local source and print digests, the comparison menu, pair constraints and the numerical controls. The other commands inspect or verify component builds. No archived files are written.

```powershell
$study = 'scenes/tide_gate/sky/followup'
node "$study/verify.cjs"
node "$study/sets.cjs" pairs
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:PYTHONIOENCODING = 'utf-8'
$env:T2_HATCH = 'D:/Constellate-render-cache/TideGate/joint/hatch-3'
$env:T2_MODEL3 = 'D:/Constellate-render-cache/TideGate/joint/model-3'
$env:T2_MODEL5 = 'D:/Constellate-render-cache/TideGate/joint/model-5'
$root = Join-Path 'D:/Constellate-render-cache/TideGate/sky' ('replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $root | Out-Null
$env:TMP = $env:TEMP = $root
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.verify
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.contract
```

The Python and wheel paths describe the shared workstation. The environment assignments apply to that PowerShell process. Replays use the read-only `hatch-3` folder, including its `survey.json` and `code/scenes/tide_gate` tree. [The loader](fixture.py) verifies the survey hash, its complete host manifest and the original cloud source before use.

## Generate a fresh series

Keep a single worker. Only the render commands request GPU turns. Each image takes its own turn through the Studio queue. These scripts refuse to overwrite existing frame records.

```powershell
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.admitted "$root/rays"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.visibility "$root/rays"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.optics "$root/rays" "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.disc "$root/rays" "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.disc "$root/rays" "$root/fine" --size 361
& $python -B -u -m scenes.tide_gate.sky.followup.diagram "$root/analysis"
& $python -B -u -m scenes.tide_gate.sky.followup.diagram "$root/fine"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.opacity "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.spacing "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.fringe "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.faces "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.cost "$root/analysis"
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.relay "$root/analysis"

$names = (node "$study/sets.cjs" render) -split ' '
foreach ($name in $names) {
    & $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.crests "$root/frames" $name
    if ($LASTEXITCODE -ne 0) { throw "Stopped on $name" }
}
$cases = (node "$study/sets.cjs" meter) -split ' '
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.receiver "$root/frames" @cases
$cost = (node "$study/sets.cjs" cost) -split ' '
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.cost "$root/frames" @cost
$closed = (node "$study/sets.cjs" slot) -split ' '
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.slot "$root/frames" @closed
$watch = (node "$study/sets.cjs" watch) -split ' '
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.watch "$root/frames" @watch
node "$study/accept.cjs" "$root/frames" @watch
& $python -B -u -m cycles_device -m scenes.tide_gate.sky.followup.transfer "$root/transfer"
& $python -B -u -m scenes.tide_gate.sky.followup.atlas "$root/transfer"
node "$study/measure.cjs" "$root/frames"
node "$study/inspect.cjs" $root analysis
node "$study/archive.cjs" $root
```

For a narrow replay pass a panel after `render` in the names command. The choices are `harbour`, `west`, `depth` or `ripple`. A single tag such as `harbour-spire-day-5-1827` also works. The last two numbers represent the volume limit and seed. [The complete list](sets.cjs) contains all comparisons. Inspect selected pairs with [measure.cjs](measure.cjs) by passing the tags after the frame directory. The archive check expects the entire set.

[The comparison page](compare.html) works offline. Its address after choosing a pair contains both tags. The optional marks identify actual measurement areas. To smoke-test it with the installed Composer Playwright package and Chrome, run `node "$study/viewer.cjs" $root` after setting the local scratch and temporary paths. This checks both slider directions, direct links, test-area guides and the mobile layout. It writes two screenshots to scratch. Adding `--preview` tests available raw PNG pairs from scratch in place of the archived WebPs.

The [source cross-check](host.cjs) accepts the scratch root and the coordinator's `model-3` directory. It compares the new control under a render border against the corresponding full-frame EXR region after checking source and camera settings. The complete raw archive check uses the three `model-3` frame records, their EXRs and the original `dawn-Natural.exr` and `dawn-Buoys.exr` to locate the real streak. The offline verification command uses only the archived record.

Only an explicit `--archive` after the scratch directory on the archive command replaces the local **second** series of WebPs and measurements. The fine diagram and transfer atlas commands accept the same flag for their SVGs. The original controls, plate paths and readings live one directory above. Timings depend on the machine and other work. The queue delay is separate from the recorded render interval.
