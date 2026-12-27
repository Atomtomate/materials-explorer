# Renderer setup for developers

[Desktop app instructions](../../../../docs/getting-started.html#render) · [Development overview](../../../../docs/development.md)

These instructions apply to a source checkout. The cabinet, instrument and station share a local service and queue. Each uses its own scene and rendering code.

## Cabinet

The browser can display the bundled views without Blender. New combinations, larger views and final renders use the local Cycles worker. The [design engine](design.js) resolves shared settings, locks and the camera before [model.py](model.py) builds the scene. The worker produces an unlettered PNG. Node encodes the image and places the two inscriptions at the projected positions. Editing the text can therefore reuse an existing render.

## Set up a fresh working copy

Run the following PowerShell commands in `desk/materials/studio`. Use Node 22 or later, pnpm and a 64-bit Python 3.13 interpreter. The tested setup uses Python 3.13.1, bpy 5.2.6, NumPy 2.5.5 and Sharp 0.35.6.

~~~powershell
pnpm --dir composer install --frozen-lockfile
node composer/prepare.cjs
$env:NOCTURNE_PYTHON = (Get-Command python).Source
& $env:NOCTURNE_PYTHON -m pip install --target .work/blender "bpy==5.2.6" "numpy==2.5.5"
~~~

The pip step is for a fresh environment. Skip it if those modules are already installed in the selected interpreter or in `.work/blender`. The Node launcher includes this private directory in `PYTHONPATH`. It uses `NOCTURNE_PYTHON` when set, then `python` on Windows or `python3` elsewhere. Set the override in the shell that starts Studio.

Installation can require a network connection. Preparing stock and rendering use local files.

## Render device

New renders default to `AUTO`. [The device selector](../cycles_device.py) asks Cycles for a usable card, in order of CUDA, OptiX, HIP, Metal and oneAPI. It picks one card, preferring a non-display board. If no card is available it uses CPU. CUDA came first in the matched Star Glass test on this workstation. The selector makes no changes to saved Blender preferences. Denoising and compositing stay on the CPU.

```powershell
node composer/cycles.cjs
node composer/qa/cycles-native.cjs
```

The first command reports the selection. The second runs a fresh cabinet, gauge, station and placement render in a separate cache, checks the adapter at render time and reads each image back. The normal Studio worker, plate bakers, scene trials and `.\run.ps1` use the shared policy. For a separate Python study with Studio and bpy on the import path, launch `python -B -u -m cycles_device -m scenes.studies.atlas.render …` or `python -B -u -m cycles_device path/to/study.py …`. The launcher reapplies the choice after a factory reset or opening a packed file and logs a `CYCLES_DEVICE` record. A frozen study run directly without a launcher can still use its historical settings.

Set `$env:NOCTURNE_DEVICE='CPU'` for a CPU control, `'GPU'` to require acceleration or `'CUDA'`, `'OPTIX'`, `'HIP'`, `'METAL'` or `'ONEAPI'` to require a specific backend. Unavailable explicit requests fail. Reset with `Remove-Item Env:NOCTURNE_DEVICE`. For compatibility, a nonempty `CABINET_CUDA` requests CUDA when `NOCTURNE_DEVICE` is absent.

On a virtual Mac, automatic selection uses the CPU. A virtual display adapter can advertise Metal and still time out while compiling a Cycles render. Physical Macs can use Metal as before.

Studio and study processes using the launcher share one GPU queue per user. Each frame takes a turn in arrival order, including between frames of a long batch. Scene preparation can overlap another exposure. Studio shows the wait and the CLI logs `CYCLES_SLOT`. Closing a running worker frees its slot through the operating system. Other workers skip cancelled tickets. CPU controls and device probes do not take a slot. Processes started before the change keep their original code.

Keep one backend throughout a matched series. The render receipt records the backend. Cache keys and export verification include it. A published CPU preview remains usable offline with `AUTO`. A new native job resolves its device before rendering. If a render fails after selection, for example when out of memory, free resources or start a separate CPU series. Jobs never silently mix devices midway.

The renderer records the bpy wheel version found under `.work/blender`. If no private wheel is present, it expects 5.2.6. Before accepting a job, [worker.py](worker.py) compares that exact version with the imported `bpy.app.version` tuple. A mismatch stops the worker with `BLENDER_VERSION` before it reads any requests. Check the private wheel first, then the interpreter selected by `NOCTURNE_PYTHON`. A system installation also has to match the expected version.

On macOS or Linux, use the same first two commands, then run the following in a shell with Python 3.13 installed.

~~~sh
export NOCTURNE_PYTHON="$(command -v python3.13)"
"$NOCTURNE_PYTHON" -m pip install --target .work/blender "bpy==5.2.6" "numpy==2.5.5"
node composer/open.cjs --check-renderer
node composer/open.cjs --home
~~~

On Windows, run the same final two Node commands after the PowerShell steps. The first makes a new image and checks the result. The second opens the app.

## Rebuild or check the working maps

`node composer/prepare.cjs` validates the 21 source assets against [reviewed SHA-256 values](../catalog/reviewed.json). It decodes existing maps, checks their dimensions and creates only missing maps. An invalid existing map stops the command. Back up any custom maps before using `node composer/prepare.cjs --force`, which replaces all eleven. Stop active renders before replacing stock.

The preparer runs the existing recipes under a unique temporary directory inside `.work`. This keeps intermediate boards and comparison plates out of the original studio. Only validated PNGs go into `.work`. The recipes use the installed Sharp package or the project's existing fallback. The full source names, terms and review notes are in the [catalog](../catalog/README.md).

| Working PNGs | Source and interpretation |
|---|---|
| `wood`, `woodwork`, `leather`, `leatherwork`, `oxide` | [Stock recipe](../stock.cjs) uses earlier generated project textures of walnut, oak, leather and a grip. The recipe adds procedural tooling, chips, gilding and wear. The wood pair supplies the original base and the abrasion field. |
| `timber`, `timber-maps` | [Worn tabletop](../blend.cjs) combines the photographed Poly Haven table by Dimitrios Savva and Rico Cilliers with fine detail from Rob Tuytel's fine-grained wood and the studio damage map. Wood species is unspecified. |
| `grain-joiner`, `grain-joiner-maps` | [Honey board](../inlay.cjs) uses ambientCG Wood092 and the finer pores of Wood066. This recipe also reads two separate board trials which remain in scratch. |
| `rub-color`, `rub-data` | [Handled brass](../handled.cjs) estimates pits and polish from [four Cleveland Museum of Art photographs](../realbrass.md). The fine colour detail serves the gilt and bronze accents. Height, roughness and deposit coverage are inferred. |

## What the controls do

* X points right, Y up and Z toward the viewer. One drawing unit is 1/1200 of the case width. The orthographic camera, light rig and geometry share these coordinates. The yaw control moves the camera around the selected view centre.
* Alloy affects the main casting. The dial pointer, gilt beads, copper collars, dark recesses and steel axles retain their assigned materials. Copper and nickel use approximate linear RGB conductors. The original [brass study](../reflectance.md) supplies the brass colour. These are artistic surface models with no physical calibration.
* Wear interpolates from clean metal through the in-use pattern at 0.5 to stored metal at 1. Surface roughness shifts the clean conductor beneath the deposit layer. The plate rim stays more polished than the inscription field. Contact polish and the surface texture follow each rotating grip.
* Leather roughness shifts the local grain map. The original hide already contains strong highlights. Pressing the ornaments compresses their meshes to 1.5 units of relief and Cycles retraces their shadows.
* Each generated object carries `nocturne_component` and a stable `nocturne_id` such as `handles.left.grip` or `ornaments.right.jewel`. These are Blender object properties. PNG and WebP files contain the rendered view.

## Verify the renderer

On Windows run `.\run.ps1 composer/qa/model_test.py`. On a fresh setup using the interpreter chosen above, run the following commands.

~~~powershell
$env:PYTHONPATH = "$pwd;$pwd\.work\blender"
$env:BLENDER_USER_RESOURCES = "$pwd\.work\user"
& $env:NOCTURNE_PYTHON -B -u composer/qa/model_test.py
node composer/cli.cjs new | node composer/cli.cjs render - '{"width":720}' --out .work/probe.webp
~~~

Use a new output name for each CLI probe. The [integration tests](qa/model_test.py) check all 81 selectable grip angles against the fixed mounting mesh, the original builders, stable IDs, independent materials and repeated renders with another design in between. The geometry test covers the modeled pivot assembly. It makes no claim about fabrication tolerances.

Run `node composer/qa/live.cjs` separately to test the real job queue with Blender. It starts independent CLI processes with a shared temporary cache under `composer/.work`. It cancels jobs while queued, while waiting for the renderer and during rendering. It also checks that two concurrent 720-pixel requests render once, that changing lettering reuses the same underlying pixels, and that artifact hashes and process exits are valid. The script removes its temporary cache. The normal Node test suite can run without Blender.

Preview renders use five samples per pixel and final renders use 21. Both use seed 23, eight threads when using the CPU, denoising and the AgX view transform. Fixed inputs make scene generation reproducible. Different Blender versions, devices and denoisers can change individual pixels. Compare rendered pixels within a tolerance and use the recorded content hashes to verify individual files.

## Refresh the bundled previews

This maintenance step writes `composer/plates` and `composer/previews.js`. Use the Python environment above. The planner records the renderer build, effective design, camera and render settings in a per-frame key. It checks prior PNGs against `.work/composer-seed/inputs.json`, queues changed or damaged frames under new names and resumes an interrupted batch. Publication keeps stable design IDs. Packing rejects an outdated plan or a changed verified PNG. Run the sequence again after changing any renderer input.

~~~powershell
node composer/bake.cjs plan
if ($LASTEXITCODE -ne 0) { throw 'Preview plan failed' }
$expected = node -p "require('./composer/store.cjs').build().bpy"
if ($LASTEXITCODE -ne 0) { throw 'Could not identify the Blender build' }
Get-Content .work/composer-seed/requests.jsonl | & $env:NOCTURNE_PYTHON -B -u -m cycles_device composer/worker.py $expected
if ($LASTEXITCODE -ne 0) { throw 'Preview rendering failed' }
node composer/bake.cjs pack
~~~

The worker consumes one trusted, resolved job per line until end of input. Each `NOCTURNE` progress record includes the job ID, a stage and a percentage. Blender also prints its own log lines. Use the public CLI or agent API for design requests so the schema, locks and inheritance are applied before rendering.

## Instrument

The [scene engine](../library/scenes/engine.js) validates and resolves a `nocturne.scene@1` document. The [instrument worker](../library/scenes/worker.py) builds one [gauge](../library/components/gauge.py) on the selected host, binds its surface slots, adds the light rig and makes the chosen crop. The caption is part of the 3D build. The [scene renderer](scene-renderer.cjs) uses a separate build record and verifies cached image bytes. The [exporter](scene-export.cjs) includes the complete specification and a digest for each view.

From `desk/materials/studio`, use the following sequence after preparing the local stock. The last command checks the 172 scene identities, all 60 comparison cases, the seven reference patches, 84 cuff samples, image sizes, digests and render keys against the current local build.

~~~powershell
node library/scenes/compile.js --check
node composer/bake-instrument.cjs
node composer/qa/scene-plates.cjs
~~~

Run `node library/scenes/compile.js` without `--check` to rebuild browser data after editing source definitions. For an interrupted image batch, rerun the baker to reuse verified cached renders. `--cached` publishes available cases without invoking Blender, and `node composer/qa/scene-plates.cjs --partial` checks an intermediate pack. Keep the final audit in full mode. The ±180° azimuth samples share one image. The single-gauge index contains 172 entries and 171 distinct WebP files.

The live viewer and [GLB exporter](../library/mechanism/GLB.md) use a separate compact mesh. After changing component geometry, regenerate it with `.\run.ps1 library/mechanism/extract.py` and check it with `--check`. The live renderer approximates Cycles with WebGL 2. Inspection-only camera motion and spacing never change scene cache keys.

The [editor preview](../library/live.js) loads [host geometry](../library/mechanism/extract_hosts.py) on demand. Rebuild the three host packs with `.\run.ps1 library/mechanism/extract_hosts.py`, then run it again with `--check` for a byte comparison. The [scene adapter](../library/mechanism/host-view.js) shares the gauge, physical camera frame and resolved material bindings with the scene engine. The GPU uses simplified reflection, shadows, surface grain and mist. [Live view tests](qa/live-view.cjs) check that intermediate frames cannot enter the saved-image or ZIP paths.

## Station panel

The [station renderer](station.cjs) uses the same job queue, process lock and output settings. Its [worker](../library/station/worker.py) mounts the existing gauge and a separate lamp. The cache key includes the model, camera, resolved values, rendering settings and hashes of the station geometry and materials. The package also records the three instances and the code used to resolve the design.

Run these commands from `desk/materials/studio`. For a validation-only run, omit the bake command.

~~~powershell
node library/station/compile.js --check
node composer/bake-station.cjs
node composer/qa/scene-plates.cjs --station
node composer/qa/station-surfaces.cjs
~~~

The 119 entries in the [station bake list](bake-station.cjs) include the four camera views, all three saved examples, 20 construction studies, seven reference recipes, lens and power combinations, and samples for each control. Run `node composer/bake-station.cjs --list` to inspect it. `--cached` can publish previously rendered cases. Use `node composer/qa/scene-plates.cjs --station --partial` to check an intermediate index.

Both scene bakers include compatible [library](../library/browse.html) choices after the original cases. They reuse existing images when effective settings match. A shared metal with a local preset can need a separate image. Run `node composer/qa/library-replay.cjs` to check every browser selection, agent replay and image together.

After changing the definitions, regenerate the browser data and example documents with `node library/station/compile.js`. For geometry changes, rebuild the two station mesh packs with `.\run.ps1 library/station/extract.py`. The [live adapter](../library/station/live-scene.js) reuses the gauge mesh, its motion and the common WebGL viewer.
