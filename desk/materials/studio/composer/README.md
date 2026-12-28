# Cabinet editor

[Open the cabinet](../index.html) · [Surface controls](../index.html?panel=surfaces) · [Illustrated guide](guide.html) · [Getting started](../../../../docs/getting-started.html) · [Developer setup](../../../../docs/development.md)

Adjust the handles, plaque and dial on the music cabinet. Choose **Instrument** to put a gauge on a cabinet or a different object. The header remembers your last design in each editor for this tab.

## Compare the handles

1. Select **Cabinet** and lock **Lighting** at **Window**.
2. Select **Shared hardware** and set **Alloy** to **Copper**. Both handles inherit this field. Pin the design.
3. Select the **Left handle** in the image or assembly. Set **Wear** to `0.75`. The right handle keeps the shared `0.5`. Compare the two designs and inspect the change list.
4. Return the left wear field to inheritance. Lock the left alloy, then try changing the shared alloy. The lock protects the inherited value until you release it.

[Run the same comparison programmatically](examples/compare-handles.cjs) or import the [asymmetric wear example](examples/asymmetric-wear.json) for copper handles with wear of `0.75` and `0.15`, a left grip at 35° and a locked window light. Both examples have offline previews.

## How to explore

| Selection | What changes |
| --- | --- |
| Cabinet | Choose one of four lights, six views and a camera yaw from −24° through 24°. |
| Frame and backing | Choose the tabletop or honey board, hide colour and backing roughness. |
| Shared hardware | Set alloy, wear and roughness for both handles. |
| Individual handle | Override any of the three shared fields independently. Pose the grip from 0° through 80°. |
| Dial and plaque | Set the bezel and plate finishes and edit the two inscriptions. |
| Ornaments | Change the metal, enamel, jewel or construction of the relief. |

The controls follow the current selection. Choose a property to see its variants, then choose a second property for a grid. The initial lighting and shared-alloy grid has twelve precomputed combinations. Sweeps return at most 64 variants in a defined order. Use the local renderer for other combinations or a higher resolution.

The **Model** tab in Cabinet tools groups 13 design dimensions under **Scene**, **Object**, **Surface**, **Presentation** and **Response**. A dimension can document a fixed choice or a capability reserved for later models. Version 1 supports mechanical poses. It has no motion simulation or sound. The **Studies** tab shows [seven rendered instrument recipes](../library/references.html). The [42 material records](../catalog/index.html) describe the available stock. Four material records have direct cabinet assignments. The remaining records retain their research notes, maps, licence and review state.

## Save and reproduce

- A **design** contains every field and the current locks. `null` on a handle finish means inherit. A local value equal to the shared value remains a local override. A copied link includes the specification in its fragment. To move between computers, save the JSON.
- A **recipe** applies a named set of changes. The 14 built-in recipes and locally saved recipes obey locks. Saved recipes live in the current browser and origin. Importing a recipe applies it to the active design. Importing a complete specification or ZIP opens the saved design.
- An **export** includes `design.json`, the reusable surface fields in `recipe.json`, one or more lettered WebP views, `manifest.json` and a reproduction guide. Importing a ZIP reads its first stored design entry and checks its CRC without extracting files. Use the standalone verifier to check the entire package.
- **Preview** defaults to 900 × 540 and five Cycles samples. **Final** defaults to 2,320 × 1,392 and 21 samples. Both use seed 23. The server verifies cached image bytes before reuse. The geometry, effective finishes, camera, settings, stock hashes and renderer version determine the raw render. Lettering is projected afterwards. Different Blender builds, devices and fallback fonts can change the pixels.

New jobs and output files live in `studio/.work/composer`. Use the same `NOCTURNE_CACHE` path in separate processes to share a different local cache. Duplicate requests can share work, while each job ID can be canceled independently. A completed CLI job reports both a local file URI and a digest. Use `--out` to copy the result to a new file.

## Use from an agent

Run the following from `desk/materials/studio/composer`. The first example checks the inherited and local values, renders the comparison from bundled images and exports a package.

~~~powershell
node examples/compare-handles.cjs
node cli.cjs describe
node cli.cjs resolve examples/asymmetric-wear.json
'{"quality":"final"}' | node cli.cjs export examples/asymmetric-wear.json - --out cabinet.zip
node verify.cjs cabinet.zip
~~~

The [agent guide](AGENT-API.md) covers the 17 commands, exact JSON shapes, local HTTP endpoint and stdio MCP server. To print a client configuration with local absolute paths, run `node examples/mcp-config.cjs`. No client settings are changed. The [Concepts library](../concepts/README.md#design-briefs-over-mcp) can suggest techniques, point to controls and show a comparison. The calling agent interprets the brief and chooses the combination.

## Adding a page

The [navigation map](../../../navigation.js) supplies the main bar, object gallery, scene selector and searchable directory. Register the page once in `sections`. Add an object study to the existing object's `pages` list. Give each place one entry in `scenes` with its Lightroom, Scene objects and Notebook addresses in order. Additional experiments belong under `sceneReferences`.

Load [navigation.css](../../../navigation.css), the navigation script and [workspace.js](../workspace.js) in that order before the page scripts. A page with local links needs a single `#mx-context` header. Use `data-mx-link` for a return address that belongs to the page and `.mx-tools` for actions such as Save. The [reading lamp](../scenes/studies/reading_lamp/index.html) also shows how to keep the scene selection when visiting a study.

The [route tests](qa/navigation.test.cjs) check every public HTML file. The browser checks below exercise complete pages, object and scene changes, and recovery when local study files are missing.

## Verification

Run the following in `desk/materials/studio`. The Node suite uses local loopback for service tests. The locked dependencies include Playwright. Browser checks use installed Chrome or Edge on Windows. Set `CHROME_PATH` to a Chromium executable or run `pnpm --dir composer exec playwright install chromium` to provide one elsewhere. The mechanism test needs WebGL 2 and also checks the no-GPU fallback. The full preview audit and render checks need the prepared stock. The launchers support `--check` without opening a window.

~~~powershell
node library/scenes/compile.js --check
node library/station/compile.js --check
pnpm --dir composer test
node composer/qa/editor-actions.cjs
node composer/qa/cabinet-preview.cjs
node composer/qa/library-history.cjs
node composer/qa/release-browser.cjs
node catalog/audit.cjs
node patterns/qa/contract.cjs
node composer/qa/archive.cjs
node composer/qa/scene-plates.cjs
node composer/qa/scene-plates.cjs --station
node composer/qa/station-surfaces.cjs
node library/station/live-scene.test.cjs --webgl
node composer/qa/control-proof.cjs
node composer/qa/comparison.cjs --complete
node composer/qa/reference-recipes.cjs --complete
node composer/qa/mechanism.cjs
node composer/qa/live-view.cjs
node composer/qa/surfaces.cjs
node composer/qa/workspaces.cjs
node composer/qa/navigation.cjs
node composer/qa/object-paths.cjs
node composer/qa/scene-paths.cjs
node composer/qa/study-navigation.cjs
node composer/qa/workshop.cjs
node composer/qa/library-navigation.cjs --live
node composer/qa/library-replay.cjs
node composer/qa/library-replay.cjs --live
node composer/qa/entry.cjs
node composer/qa/layout.cjs --live
node composer/qa/instrument-layout.cjs --live
node composer/qa/station-layout.cjs --live --complete
node composer/qa/live.cjs
node composer/qa/scene-handoff.cjs
node composer/qa/scene-review-ui.cjs
node composer/qa/bench-study.cjs
node composer/qa/bench-ui.cjs
node composer/qa/placement-ui.cjs
node composer/qa/placement-replay.cjs
& '.\Open Studio.cmd' --check
& '.\Open Instrument.cmd' --check
~~~

The [editor actions](qa/editor-actions.cjs) and [Library history](qa/library-history.cjs) checks exercise saving from two tabs, inherited settings, slider undo, navigation and Reset. The [Cabinet preview check](qa/cabinet-preview.cjs) simulates a missing image and checks that a retry requests the original size. The [renderer setup check](qa/release-browser.cjs) uses private fixtures to test retry without downloading stock. The Node suite covers command errors, job cancellation and package replay. Run it on Windows to exercise file replacement while another process reads status.

To check a ZIP you generated in the editor, pass its path to `node composer/verify.cjs`. Generated archives stay outside version control. The [bench study guide](../library/trial/README.md#cuff-on-oak) covers replaying a single frame and rebuilding the image comparisons.

The verifier reports source differences in `local` on success. For instrument and Station packages it also reproduces the design and recipe bytes, render keys and manifest with the installed code. The guide must match a supported template. If those rules change, an intact archive can fail verification in a newer Studio. Recheck it with the original version.

The following checks use the Python interpreter selected by `NOCTURNE_PYTHON` or the system Python. Run each from the same Studio directory after setting up the renderer.

~~~powershell
.\run.ps1 composer/qa/model_test.py
.\run.ps1 -m unittest library.components.test_mechanism
.\run.ps1 -m library.components.test_gauge
.\run.ps1 -m library.components.host_qa
.\run.ps1 library/materials/test_stock.py
.\run.ps1 library/materials/swatches.py
.\run.ps1 library/mechanism/extract.py --check
.\run.ps1 library/mechanism/extract_hosts.py --check
.\run.ps1 -m library.station.test_station
.\run.ps1 -m library.station.test_optic --render
.\run.ps1 library/station/extract.py --check
.\run.ps1 library/qa/test_glb.py
node composer/qa/placement-native.cjs --render
node composer/qa/placement-replay.cjs --native
~~~

The [research notebook](../DESIGN.md) describes the earlier cabinet studies, material limitations and source preparation. The [volume dial](../patterns/README.md) retains its separate `nocturne.volume@1` contract and 90 baked variants.
