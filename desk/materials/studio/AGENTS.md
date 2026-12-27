# Materials Explorer handoff

Start with the [purpose and scope](README.md) and [product roadmap](ROADMAP.md). Use the [implementation plan](workstreams/README.md) for the four parallel workstreams. The [instrument guide](library/README.md) covers the shared gauge and 3D inspector. The [cabinet guide](composer/README.md) includes the complete [verification list](composer/README.md#verification). Keep proposals and implemented behavior distinct.

Use GPU rendering by default for new Cycles work. Run `node composer/cycles.cjs` to see the actual adapter. Use the existing Studio launchers, `.\run.ps1 -m scenes.studies.…` or `python -B -u -m cycles_device -m MODULE …` from this directory. For a new Blender worker, call `cycles_device.configure(scene)` after loading the scene and record its result. Check the [device policy](composer/RENDERER.md#render-device) before starting a comparison. Keep the same device for a whole comparison or a replay. Existing matched CPU series may finish on CPU.

For visual design or critique, consult the [Concepts library](concepts/README.md#design-briefs-over-mcp) before choosing settings, even when the brief names no techniques. Call `catalog` with `{"concepts":{"task":"desired effect or visual problem"}}` through MCP or `node composer/cli.cjs catalog -`. Choose relevant ideas, respect the existing design and locks and use the visual checks. Use `concepts.ids` to refine a combination.

For work on the roadmap, run `node workstreams/status.cjs` from this directory. Use `--json` for the full checklists or add a stream letter to limit the results. Resume from the relevant [component](workstreams/COMPONENTS.md), [materials](workstreams/MATERIALS.md), [dimensions](workstreams/DIMENSIONS.md) or [scene](workstreams/SCENES.md) record. Check its owner and the [shared decisions](workstreams/INTEGRATION.md).

For object investigations, use the [building guide](scenes/studies/README.md). Keep one practical check for the app, a short agent recipe and a separate investigation with intermediate images, measurements and reasons for rejected trials. Use the [topic index](scenes/inventory/AGENTS-API.md) to read detailed evidence only when needed.

When handing off a roadmap task, update that card’s status, owner, date, evidence and blocker. Keep the four metadata labels and the `## Work queue` heading so the status command can read them. Record a shared checkpoint in `workstreams/INTEGRATION.md` after the combined test passes.
