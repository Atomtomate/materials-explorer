# Station 3A placement test

Open the [comparison](../../../../../output/nocturne/scene-trial/index.html) to review both settings offline. The native path takes a versioned Station design and a named setting. It makes no calls to an image model, service or LLM.

## Try a design

From `desk/materials/studio`, use the existing [renderer setup](../../composer/RENDERER.md#set-up-a-fresh-working-copy). A JSON file from the [Instrument editor](../index.html?host=station) must describe `nocturne.station@1` with the full view and zero yaw and tilt. The test refuses other framing. Pick the setting separately. The saved design supplies the light, air, camera, materials, mounted components and seed.

~~~powershell
node composer/scene-trial.cjs window --design ../../../output/nocturne/scene-trial/ruby-window.json --draft --blend
node composer/scene-trial.cjs platform --design ../../../output/nocturne/scene-trial/ruby-window.json --draft
~~~

Both examples deliberately keep the same cool daylight in different places. Substitute your own saved JSON. Omit the setting to run both. Omit `--draft` for 1,536 × 1,024 at 48 samples, or use `--check` for geometry checks without rendering. `--blend` also saves the editable scene. A supplied design needs no handoff ZIP. The [runner](../../composer/scene-trial.cjs) prints the stem for each custom result in `.work/scene-trial`. The report, PNG and optional Blender file share that stem. Save a copy of the results you intend to edit as rerunning the same job replaces its working files.

## Generate editable scenes and archives

From `desk/materials/studio`, run the following after completing the [renderer setup](../../composer/RENDERER.md#set-up-a-fresh-working-copy). The PowerShell wrapper uses `$env:NOCTURNE_PYTHON` when set and otherwise finds `python` on PATH.

~~~powershell
node composer/handoff.cjs
node --test composer/qa/scene-trial.test.cjs
node composer/scene-trial.cjs --draft --blend
~~~

The first command generates the original five-file handoff ZIP in `output/nocturne`. The last builds both editable scenes under `.work/scene-trial`. Use camera 02 for the setting. Camera 01 retains the original camera parameters. To test geometry without rendering, use `--check`. Add `--cross` to test both lighting presets in both settings.

For a full archive, the following commands overwrite the generated comparison assets and package them with the saved designs, renders and editable scenes.

~~~powershell
node composer/scene-trial.cjs --publish
.\run.ps1 -m library.trial.check_packed
node composer/qa/scene-review.cjs --pack
~~~

The [geometry check](render.py) compares evaluated vertex positions, transforms and material slots before and after placement. Each support has contact probes with a 0.005 mm tolerance. The [packed file check](check_packed.py) reopens both generated scenes and verifies the dependencies, visibility and original design bytes. Compare decoded RGB hashes on the same renderer build.

The [optional image edits](../../../../../output/nocturne/scene-trial/index.html#detail) have separate [appearance measurements](../../composer/qa/scene-fidelity.cjs). The [saved JSON](../../../../../output/nocturne/scene-trial/window.json) supplies the exact state. Changes made in Blender stay in the Blender file.

## Next test · cuff support

`.\run.ps1 -m library.trial.check_cuff` checks the four ends of the [wrist cuff](../scenes/examples/cuff.json) against the original oak bench. It only builds geometry in memory. The Station command still accepts Station designs only. The [next trial](../../workstreams/README.md#reusing-the-bench) describes the separate light, visibility and replay checks.
