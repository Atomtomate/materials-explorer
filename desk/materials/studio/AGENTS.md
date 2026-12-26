# Materials Explorer handoff

Start with the [purpose and scope](README.md) and [product roadmap](ROADMAP.md). Use the [implementation plan](workstreams/README.md) for the four parallel workstreams. The [instrument guide](library/README.md) covers the shared gauge and 3D inspector. The [cabinet guide](composer/README.md) includes the complete [verification list](composer/README.md#verification). Keep proposals and implemented behavior distinct.

For work on the roadmap, run `node workstreams/status.cjs` from this directory. Use `--json` for the full checklists or add a stream letter to limit the results. Resume from the relevant [component](workstreams/COMPONENTS.md), [materials](workstreams/MATERIALS.md), [dimensions](workstreams/DIMENSIONS.md) or [scene](workstreams/SCENES.md) record. Check its owner and the [shared decisions](workstreams/INTEGRATION.md).

When handing off a roadmap task, update that card’s status, owner, date, evidence and blocker. Keep the four metadata labels and the `## Work queue` heading so the status command can read them. Record a shared checkpoint in `workstreams/INTEGRATION.md` after the combined test passes.
