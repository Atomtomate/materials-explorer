# Nocturne materials studio

Open the [design library](../library/browse.html) to find components, assemblies, presets, materials and environments across the editors. **Original cabinet** has adjustable handles, plaque and dial. **Gauge cabinet** mounts the same gauge as the cuff, control and signal panel. **Materials** in the cabinet header opens the source studies. **All recipes** includes your local saves.

[Open the cabinet](../index.html) · [Instrument editor](../library/index.html) · [Illustrated guide](guide.html) · [Agent API](AGENT-API.md) · [Renderer](RENDERER.md) · [Study archive](../studies.html) · [Volume dial](../patterns/index.html)

For surface work, open [Edit surfaces](../index.html?panel=surfaces) to see all 19 cabinet settings in one place. [Light direction and wear](../../index.html#moving) opens the two-dial lamp comparison. [Texture maps](../studies.html#textures) opens the colour, height and roughness studies. The last two also have shortcuts below the cabinet image.

Choose **Instrument** in the header to work on the [shared gauge](../library/README.md). Select **Light** for the main light, **Signal** for the lamp on the [station panel](../library/index.html?host=station), or **3D** under the image for [the moving mechanism](../library/mechanism/index.html). The header switch remembers each editor's design in the current tab when session storage is available. Use `nocturne.scene@1` for [single-gauge designs](../library/AGENTS-API.md) and `nocturne.station@1` for [the two-component panel](../library/station/AGENTS-API.md). The original cabinet remains the default.

The music cabinet is the first editable assembly. Its 27 fields describe one physical design in a shared room. Every change has an exact value, and each finish can be traced to the part or shared setting that supplies it. The editor, JavaScript API, CLI and MCP tools use the same [versioned model](catalog.json) and [input schema](schema.json).

The [development roadmap](../ROADMAP.md) links to the four parallel workstreams, their current status and the [shared acceptance test](../workstreams/INTEGRATION.md).

## Open Studio

- **On Windows after setup**, double-click [Open Studio.cmd](../Open%20Studio.cmd). Leave that window open for new render jobs and ZIP exports. A second launch opens the same service. Press Ctrl+C in the original window to stop it.
- **For the gauge or signal panel**, start [Open Instrument.cmd](../Open%20Instrument.cmd) to open the instrument editor using that service. The [offline editor](../library/index.html) includes [seven before-and-after recipes](../library/references.html) and [20 comparisons per host](../library/comparison.html). Gauge GLB export works offline.
- **From disk**, open [index.html](../index.html). You can inspect and edit the design, see 76 bundled previews, compare available variants, save JSON, reopen packages and copy links. A combination without an exact preview offers a link that carries the current design to the renderer. Start the launcher before following it.
- **In a fresh copy**, use the [renderer setup](RENDERER.md) for Node, the locked packages, working maps and Blender. The browser has no third-party runtime dependency. The CLI and MCP server run locally.

For a terminal launch, run the following in `desk/materials/studio`.

~~~powershell
node composer/cli.cjs serve
~~~

Open [Studio on this computer](http://127.0.0.1:47321/desk/materials/studio/index.html). Use `serve --port 0` for another available port and open the printed URL. The service listens on IPv4 loopback. Studio needs no API key or remote image service. Run `node composer/open.cjs --check` to test startup and preview hashes without opening a browser.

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

The [agent guide](AGENT-API.md) covers the 17 commands, exact JSON shapes, local HTTP endpoint and stdio MCP server. To print a client configuration with local absolute paths, run `node examples/mcp-config.cjs`. No client settings are changed. Natural-language interpretation belongs to the calling agent.

## Verification

Run the following in `desk/materials/studio`. The Node suite uses local loopback for service tests. The locked dependencies include Playwright. Browser checks use installed Chrome or Edge on Windows. Set `CHROME_PATH` to a Chromium executable or run `pnpm --dir composer exec playwright install chromium` to provide one elsewhere. The mechanism test needs WebGL 2 and also checks the no-GPU fallback. The full preview audit and render checks need the prepared stock. The launchers support `--check` without opening a window.

~~~powershell
node library/scenes/compile.js --check
node library/station/compile.js --check
pnpm --dir composer test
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
& '.\Open Studio.cmd' --check
& '.\Open Instrument.cmd' --check
~~~

To check a ZIP you generated in the editor, pass its path to `node composer/verify.cjs`. Generated archives stay outside version control.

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
~~~

The [research notebook](../DESIGN.md) describes the earlier cabinet studies, material limitations and source preparation. The [volume dial](../patterns/README.md) retains its separate `nocturne.volume@1` contract and 90 baked variants.
