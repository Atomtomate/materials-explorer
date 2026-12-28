# Native placement tests

To edit a placement, start with [Station on the bench](../index.html?place=station&support=bench), [Station on the rail](../index.html?place=station&support=rail&light=platform) or [cuff on the bench](../index.html?place=cuff&support=bench). The [placement commands](../AGENTS-API.md#reusable-scene-placement) take the same saved JSON. The procedures below reproduce the original studies and their measurements.

Compare [Station 3A on two supports](../../../../../output/nocturne/scene-trial/index.html) or the [wrist cuff on the same oak bench](../../../../../output/nocturne/bench-study/index.html) offline. Both use native geometry and lighting. The Station runner takes a versioned panel design and a named setting. The [cuff test](#cuff-on-oak) replays one fixed design under controlled conditions.

The [bench materials](window.py) also serve the observatory. Its `scenes/trial/workshop.py` uses `oak`, `alloy` and `glazing`. Atelier and the object studies import `Finish`. The first model fingerprints the whole file, so an edit to `window.py` also prevents reuse of an existing Atelier stage. Keep the matching sources for replay.

## Check the saved Station comparison

From `desk/materials/studio`, run `node composer/qa/scene-review.cjs --check`. It reads the saved designs, images, measurements, fonts and renderer inputs, including the four prepared working maps. It checks packed scenes when present. It runs offline without Blender and writes nothing.

The original CPU comparison belongs to revision `115b46b`. Its complete records must match that revision. The check recognizes the paired device-selection changes to the runner and render script and still checks the other sources. A newly published trial must match the installed sources and report a single concrete Cycles backend across all six frames.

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

For a full archive, the following commands overwrite the generated comparison assets and package them with the saved designs, renders and editable scenes. After a new publication, running `scene-review.cjs` without flags refreshes the comparison records and fonts. Adding `--pack` also writes the ZIP. Both writing modes refuse the original CPU records.

~~~powershell
node composer/scene-trial.cjs --publish
.\run.ps1 -m library.trial.check_packed
node composer/qa/scene-review.cjs --pack
~~~

The [geometry check](render.py) compares evaluated vertex positions, transforms and material slots before and after placement. Each support has contact probes with a 0.005 mm tolerance. The [packed file check](check_packed.py) reopens both generated scenes and verifies the dependencies, visibility and original design bytes. Compare decoded RGB hashes on the same renderer build.

The archive includes font notices. A standalone `.blend` also contains Cinzel. If you send the Blender file separately, include [Cinzel’s copyright and licence](../../../../../assets/games/wow/fonts/OFL-Cinzel.txt) with it. The [OFL FAQ](https://openfontlicense.org/ofl-faq/) covers images rendered with a font.

The [optional image edits](../../../../../output/nocturne/scene-trial/index.html#detail) have separate [appearance measurements](../../composer/qa/scene-fidelity.cjs). The [saved JSON](../../../../../output/nocturne/scene-trial/window.json) supplies the exact state. Changes made in Blender stay in the Blender file.

## Cuff on oak

Open [Cuff on oak](../../../../../output/nocturne/bench-study/index.html) and choose **Light direction**, **Camera angle** or **Cast shadow**. Compare either light against the empty bench. **Dial detail** enlarges the original render. **Actual size** shows crops at 560, 360 and 240 CSS pixels across the entire cuff. **Open cuff in editor** restores the [instrument](../scenes/examples/cuff.json) and its three locks.

The [test setup](bench.json) rotates the whole cuff onto the original [Station bench](window.py). It leaves the instrument camera alone. A separate perspective camera frames the scene. The [key light](bench_light.py) moves between two positions, with power adjusted to match an 18% grey card. The [measurements](../../../../../output/nocturne/bench-study/readings.json) include the sampled oak patches, frame projections, reflected brightness and projected size of the lettering.

### Replay one frame

After [renderer setup](../../composer/RENDERER.md#set-up-a-fresh-working-copy), run these commands from `desk/materials/studio`. Use a frame record from the study for `--replay`. The original design alone has no placement or second camera.

~~~powershell
node composer/bench-trial.cjs --replay ../../../output/nocturne/bench-study/high-left.json --check
node composer/bench-trial.cjs --replay ../../../output/nocturne/bench-study/high-left.json
~~~

The first command checks fit, visibility, camera, light and saved settings without rendering. The second writes a new PNG and record in `.work/bench/replay` and reports whether the PNG bytes match. Both expect the recorded design, fixture and renderer build. Use the same Cycles CPU setup for image comparisons. Different builds or machines can produce different pixels.

### Rebuild the comparison

~~~powershell
.\run.ps1 -m library.trial.check_cuff
.\run.ps1 -m library.trial.bench_meter
node composer/bench-trial.cjs
node composer/qa/bench-readings.cjs
node composer/qa/bench-readings.test.cjs --local
node composer/qa/bench-study.cjs --publish
node composer/qa/bench-study.cjs
node composer/qa/bench-ui.cjs
~~~

The first two commands independently check contact and light calibration. The [runner](../../composer/bench-trial.cjs) writes four cuff frames and two bare controls in `.work/bench`. The measurement step prepares twelve actual-size crops and two extra crops for the 240 px glare test. `--publish` replaces only local study assets in `output/nocturne/bench-study`. The last two commands check the bundled evidence and the offline viewer in a local browser.

For a quick preview, add `--draft` to the runner and readings commands. Use `--draft` in place of `--local` and `--publish` for the measurement test and study builder. Open `.qa/nocturne/bench-study/index.html` at the repository root or run `node composer/qa/bench-ui.cjs --draft`. Drafts use 900 px and six samples. Final frames use 1,536 px and 40 samples.
