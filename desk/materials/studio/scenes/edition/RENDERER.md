# Rendering the object studies together

The [room](../index.html) supplies the camera, physical dimensions, exposure, seed, sky and reading light. The [object table](../inventory/index.html) records which parts have passed review. This runner composes one room frame using any subset of the three builders. It always leaves the original study and bundled images unchanged.

| Study ID | Original function | Replacement |
| --- | --- | --- |
| `star-glass` | `instrument.mount` | [Armillary instrument with glass over cut silver](../studies/star_glass/examples/vitreous/study.py) |
| `reading-lamp` | `reading.lamp` | [Second lamp fitting](../studies/reading_lamp/examples/fitting/study.py) |
| `atlas` | `reading.atlas` | [Open atlas](../studies/atlas/study.py) |

The table names the exact defaults used together. The original [instrument](../studies/star_glass/study.py) and [lamp](../studies/reading_lamp/study.py) still supply shared parts. The separate comparison pages preserve their earlier designs. The runner admits only the study IDs in the table. A saved design cannot name an arbitrary Python file.

## Check and render

Run in `desk/materials/studio` after [renderer setup](../../composer/RENDERER.md). The source checkout needs prepared stock, Blender 5.2 and the Composer dependencies. The atlas also uses Pillow to print the plates. Set `NOCTURNE_PYTHON` to the prepared interpreter when necessary.

For new renders, `NOCTURNE_DEVICE=AUTO` selects one active GPU through the shared [Cycles launcher](../../cycles_device.py). CUDA is tried first. Automatic selection falls back to CPU when no GPU is available. Use `$env:NOCTURNE_DEVICE = 'CPU'` for a CPU comparison or `'CUDA'` to require that backend. An explicit GPU request fails if it cannot be fulfilled. Geometry checks, viewing and verification of published images work without a device probe.

Each bake pins the backend and card name once. Every rendered frame must produce one matching Cycles event. Room, inspection and [matched comparison](qa/MATCHED.md) receipts share a root `device` containing `backend`, `name`, `helperSHA256` and `launcherSHA256`. These settings belong to a render. They are independent of the scene fingerprint and the geometry census. The denoiser and compositor stay on the CPU.

The working paths remain stable. Switching hardware or drivers saves the previous receipt and its images under the adjacent `history/` directory before committing a verified replacement. Resume with the same device to use the cached frames. Packing rejects a mixture. The original, untagged CPU sets retain their historical hashes and can be verified without a GPU.

The shared GPU queue serializes Cycles exposures across Studio jobs. A missing render event, a device change or a failed queue handler prevents the image entering the cache. Fresh replays compare exact digests. Even one changed RGB level will fail that check. Keep the recorded pixels and their receipts for exact archival comparison.

~~~powershell
node scenes/edition/runner.cjs --only none --check
node scenes/edition/runner.cjs 06:15 off --check
node scenes/edition/runner.cjs 06:15 off --draft --only star-glass,atlas
node scenes/edition/runner.cjs 00:00 on --threads 2 --cache
node scenes/edition/runner.cjs 00:00 off --threads 2 --cache
~~~

Omitting `--only` uses all three studies. Use `--only none` for the original room. Time defaults to 06:15 and lamp to `auto`. The two manual choices are `on` and `off`. Available times come from `node scenes/cli.cjs list`. Each check constructs the actual room and measures its evaluated geometry. It skips sky and lights to save time. Rendering then uses the original lighting code at 1,664 × 936 with 28 samples or 960 × 540 with 10 samples for `--draft`. The runner accepts 1 through 8 CPU threads and defaults to 2.

A new Python process installs the selected builders only while the original room is being assembled. Each must run exactly once and declare its default settings. The original builders are restored before lighting. The unmodified room must reproduce geometry digest `b93df1f1992d716afe93c5d373b144f5a9873226e2f69676cc4bf851b4a4e934`. The six supports must touch the writing surface within 0.005 mm. The lamp and saucer feet must clear each other. These checks complement the individual studies’ articulation, fit, typography and visual tests.

The runner records 15 Python files for the instrument and 29 for the lamp, including the shared parts. The live geometry census checks which files Blender actually imported. The atlas inputs exclude the [saved fit measurements](../studies/atlas/measurements.json). Each run of [fit.py](../studies/atlas/fit.py) prints one JSON report. The saved file combines the results of the four commands listed in it. Repeating those measurements or adding a comparison image leaves the batch valid. Editing any selected input changes its digest. To inspect the exact list before rendering, use `E.planFor(doc).sources.revisions` in the [programmatic example](#programmatic-use).

The [combined measurements](qa/MEASUREMENTS.md) record the actual surface pitches, contacts and beam targets. See the [reflection probe](qa/REFLECTIONS.md) for what the lamp and globe face, and the [matched sample tests](qa/SAMPLING.md) to judge the result at the surface.

## Separate film resolution from sampling

The [quality probe](qa/quality.py) renders the three current defaults together at 06:15. Use the same Blender interpreter as the combined check. Each case starts in a fresh process. Keep the builder sources unchanged between cases.

~~~powershell
.\run.ps1 -m scenes.edition.qa.quality reference
.\run.ps1 -m scenes.edition.qa.quality samples
.\run.ps1 -m scenes.edition.qa.quality spatial
~~~

The reference is 1,664 × 936 at 28 samples per pixel. The samples test quadruples that count. The spatial test keeps 28 samples and doubles both film dimensions **after** building the sky. The latter two have the same nominal number of primary camera samples. Each writes a PNG and a settings report in `.work/observatory-supervision/quality/live` under the source digest. Compare the geometry, source, camera, seed and rig fields before judging a pair. The `paths` and `filter` cases change the bounce limits or filter width respectively relative to the 112-sample frame. None of these probes overwrite the room viewer's images.

## Reproduce a specific result

~~~powershell
node scenes/edition/runner.cjs --replay .work/star-edition/all/final/0000-on.json --check
node scenes/edition/runner.cjs --replay .work/star-edition/all/final/0000-on.json
~~~

The report records the original `nocturne.room@1` document, resolved rig, selected builders and defaults, input digests, renderer version and build, fixed measurements, profile and encoder. A full replay checks all of these and compares the PNG, decoded RGB and WebP digests. Reproduction requires the same sources and rendering environment. The presentation labels and study ratings do not affect the geometry.

The output directory is `.work/star-edition/<subset>/<profile>/`. The subset is `all`, `none` or the IDs in table order separated by `+`. The filename reflects the effective time and lamp. Each render writes `.png`, `.webp` and `.json`. A fresh run replaces the previous working frame for that condition. Copy records and images you intend to archive. Checks and replays use `check/`, `replay/` or `replay/check/` subdirectories.

The default is a fresh run. `--cache` verifies the saved document, source fingerprints, render settings, report, file and pixel digests before using an existing result. Use a fresh replay after changing the local Blender or Python installation. Only one edition job runs at a time.

## Programmatic use

~~~js
const E = require('./scenes/edition/runner.cjs')
const M = require('./scenes/model.js')
const doc = M.create('00:00', 'on')
const options = {only: ['atlas', 'reading-lamp'], draft: true, threads: 2, cache: true}
const report = await E.render(doc, options)
const image = E.stem(doc, options) + '.webp'
~~~

Use this example in an async function. `E.all()` returns the 36 ordinary room documents in the original comparison order. Await each job before starting the next. To reproduce a saved frame in code, pass its original document and options together with `replay: report` and omit `cache`.

## Build the paired day

After reviewing the three designs together, run the following from Studio. The first command checks just the three early comparisons. The second resumes the same sequence, so those first frames are reused.

~~~powershell
node scenes/edition/bake.cjs bake --threads 6 --limit 3
node scenes/edition/bake.cjs bake --threads 6
node scenes/edition/bake.cjs pack --threads 6
node scenes/edition/bake.cjs check
~~~

**Bake.** Use 1 to 8 threads, with 6 as the batch default. The first three frames are first light, midnight with the lamp, and midnight with the lamp off. The remaining entries cover both lamp states at each of the 18 authored times. Only one job runs at once. The limit counts entries from the start, including cache hits. Run the same command after an interruption. Every cache hit must pass the same source, settings, document and image checks as a single frame.

A transient worker failure gets one retry after five seconds. A second failure, bad geometry, invalid settings or changed source stops the run. Resolve the cause and restart. If a builder changes, its old frames fail the source check and are regenerated. Run `bake --threads 6 --fresh` after changing the local Blender or Python installation to bypass all cached images. Retain the same thread count for packing.

**Pack.** The original [mood study](../README.md) must already have its complete frame set. Packing verifies every original and compares the revised frames with those exact times, lamp states, light rigs, camera, registration points, exposure and seed. All 36 reports must agree on geometry, component defaults, source files, render settings and tools. The room camera stays fixed while the studied meshes change. The packer writes a complete candidate in `.work/star-edition/`, checks it, then switches the local `scenes/edition/frames/` directory. A previous local edition stays in the logged scratch directory. The original `scenes/frames/` is read only.

**Check.** Node and the locked Composer dependencies suffice to verify the two bundled sets in a source checkout. No Blender installation, prepared stock or working PNGs are necessary. The verifier checks the image bytes and reconstructs each report digest. It recomputes five brightness samples on the actual encoded frames using the original window, Star Glass, brass, walnut and atlas patches. These are display-referred values on a 0–100 scale. The generated `frames/samples.js` exposes `window.StarGlassStudySamples` in the viewer or `module.exports` in Node. The original measurements remain separate.

The check also compares every recorded study input with its current file, including the selected lamp fitting and vitreous dial. To compare the complete input set, run `node scenes/edition/bake.cjs check --sources` after preparing the local texture maps. It recalculates the room, renderer and study identities without starting Blender. This also catches new atlas inputs added since the last bake. Keep the saved edition with its matching source snapshot when the studies advance.

The portable `frames/index.json` retains the room frame format and marks `edition` as `studies`. It includes the original frame-index digest, shared registration digest, all three source revisions and settings, fixed measurements, and per-frame document, light, image and report digests. Check the original and revised images together before accepting the instrument, lamp or atlas.

### Compare the same pixels

Pass `--passes` to the spatial test to write the unfiltered and denoised linear EXRs before glare. The following commands assume `$case` is the directory containing the three JSON reports. Run from Studio.

~~~powershell
python -B -m scenes.edition.qa.passes "$case/spatial/denoised.exr" "$case/spatial/half.png" --half
node scenes/edition/qa/compare.cjs "$case" --spatial
~~~

The script checks stable inputs, the exact settings difference and image digests. It takes the middle of the same three detail regions, assembles full-size crops and verifies their decoded pixels. A change in RGB values measures a difference between two renders. It cannot say which looks better. Omit `--spatial` to compare only the two sample counts. For a denoising check, render `reference --passes` and run the same Python module on both EXRs without `--half`.

## Native detail views

The [target manifest](inspection/targets.json) lists integer rectangles in the 1,664 × 936 room. Coordinates start at the upper left. Each rectangle is inside the previous one. Multiplying its width and height by the factor gives the delivered image size. The worker keeps the full camera pose, focal length, rig, sky resolution, geometry and seed. Narrowing and shifting the film gate concentrates the rays in the chosen area. Eleven points at three depths are projected through both cameras. The maximum difference must be below 0.1 pixel in the closer view. The extra margin for denoising and glow is removed in integer pixels after rendering.

~~~powershell
node scenes/edition/inspection/bake.cjs bake --threads 6 --limit 3
node scenes/edition/inspection/bake.cjs bake --threads 6
python -B -m scenes.edition.qa.geometry live
node scenes/edition/inspection/bake.cjs pack --threads 6
node scenes/edition/inspection/bake.cjs check
node composer/qa/room-zoom.cjs
~~~

The first command renders the three 18× views at first light. The next command resumes the full set of 18 views. Use the same Blender setup as the full room. For a quick local check use a lower sample count with `bake --samples 12`. Publication requires the same 28 samples as the paired room. Pack only after the 36 reviewed room views are ready. Each close view is a lossless WebP whose decoded RGB bytes match the native render exactly. The 1× view reuses the existing room WebP. The viewer can change study light without changing the saved Mood.

The live geometry census casts a ray onto the graduated scale, spun shade and page edge. It projects ten millimetres parallel to the camera at each point and checks the result against the lens and measured depth. The ruler estimates dimensions at this one depth. For a tilted, curved or distant part it cannot measure length along the surface. The packer checks that the census and both lights use the same room and object settings.

After review, rebuild the inventory with `node scenes/inventory/build.cjs`. Its offline viewer and the agent catalog both use the same target definitions. Run the unflagged browser check against the actual images. The `--fixture` option only exercises layout and controls.

## Tests

~~~powershell
node --test scenes/edition/runner.test.cjs scenes/edition/bake.test.cjs
node --test scenes/edition/inspection/bake.test.cjs
node --test scenes/edition/qa/lights.test.cjs
node scenes/edition/qa/lights.cjs
python -B -m unittest scenes.edition.inspection.test_render
python -B -m unittest scenes.edition.test_render
python -B -m scenes.edition.qa.combined
~~~

The combined check uses the prepared renderer, builds the full room twice at midnight and writes no images. It verifies desk contacts, lamp power, bulb and shade emission, and unchanged geometry between the two light states. It tests surfaces across the armillary, lamp, atlas, tea service and loupe after rejecting disjoint bounds. Steam is a volume. The central reading beam must reach a printed page before any other surface at the default pose and both arm stops. The test reports the page and world coordinates in millimetres.

Run `python -B -m scenes.edition.qa.geometry original` and repeat with `live` for the current designs. The optional `checkpoint` mode reads the three frozen study folders in `.work/observatory-supervision/optics-checkpoint/`. Each run writes `.work/observatory-supervision/geometry-<mode>.json` with source and room fingerprints, per-builder and per-piece counts, millimetre bounds and material connections. Blender evaluates meshes and curves in the viewport graph after applying any render-specific modifier visibility, subdivision and curve resolution settings. The report lists each override. Triangle totals include hidden backs and internal parts. Visible pixels count the first surface hit at each of the 1664 × 936 pixel centres, including glass and excluding steam. This measures geometric coverage before shading, refraction, bump detail or bloom.

The Node tests cover the eight subsets across both profiles and the whole clock, input validation, saved locks and changed or damaged outputs. The batch tests use generated colour patches to check all 36 pairs, cache and retry behavior, mixed revisions and both sample-script interfaces. The Python tests check that selected builders receive the right calls and that a failed import or builder always restores the original functions.
