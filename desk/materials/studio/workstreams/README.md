# Materials Explorer implementation plan

[28 December handoff · verified work, missing views and where to resume each study](PAUSE-2026-12-28.md)

[Purpose and scope](../README.md) · [Product roadmap](../ROADMAP.md)

[Design library](../library/browse.html) · [Instrument editor](../library/index.html) · [Live mechanism](../library/mechanism/index.html) · [Example gallery](../../../../examples/constellate/index.html) · [Guide](../library/README.md) · [Agent commands](../library/AGENTS-API.md) · [Instrument interface](BUILD.md)

**One reusable instrument in three contexts** is the first milestone. As of 26 December 2026 the same `nocturne.gauge@1` is mounted on a [96 × 48 control](../../../../output/nocturne/Gauge-control.webp), a [curved wrist cuff](../../../../output/nocturne/Wrist-instrument.webp) and a [music cabinet](../../../../output/nocturne/Gauge-cabinet.webp). All three keep the 65% reading and locked brass and leather identities. Construction, ornament, shading, wear and presentation can change independently.

**Two components on a shared panel** is the second milestone. The [station](../library/index.html?host=station) pairs the same gauge with a [signal lamp](../library/station/lamp.json). Compare [shared metal](../library/index.html?study=shared-alloy), [one local override](../library/index.html?study=lamp-alloy) and [the same assembly under two light rigs](../library/index.html?study=station-light).

**Find and reuse a design** is the third milestone. The [library](../library/browse.html) and [agent interface](../library/AGENTS-API.md#find-a-design-before-choosing-a-model) share one index. Find a part, inspect a control and open a variant without knowing the owning model.

The [comparison gallery](../library/comparison.html), [seven editable reference recipes with render previews](../library/references.html) and [3D inspector](../library/mechanism/index.html) run from disk. The [integration record](INTEGRATION.md) carries the current acceptance results and limitations. The [original cabinet](../index.html?panel=surfaces) and [volume dial](../patterns/index.html) still use their respective v1 designs.

## What a design session adds

Start in the [design library](../library/browse.html) or use the [same search from an agent](../library/AGENTS-API.md#find-a-design-before-choosing-a-model). Look for a name, field path or stable ID. Check the compatible assemblies, values and relationships before adding anything. A single part can appear in many designs.

| If the request changes… | Save or extend | Example |
| --- | --- | --- |
| Values for one particular use | An editable design with its exact values and locks | [Saved panel](../library/station/examples/station.json) |
| A combination of values worth applying again | A named preset listing only the fields to write | [Ruby signal in polished nickel](../library/browse.html#item=nocturne.lamp@1&preset=preset.ruby) |
| The surface or optical properties | A material with its source, allowed slots and supported controls | [Ruby glass](../library/browse.html#item=material.ruby) is a lens option. The clear gauge cover is fixed. |
| Light and air | An environment with explicit defaults | [Steam platform](../library/browse.html#item=environment.platform) |
| The hour and lighting of a fixed room | A Mood document with a chosen time and lamp state | [The Star Glass](../scenes/index.html) keeps the desk, books, glass and window in place while the lights change. |
| Construction of an object in a room | An isolated component, an entry in the [object register](../scenes/inventory/index.html) and an independent review | The [three observatory studies](OBSERVATORY.md) test the instrument, reading lamp and open volume in the same room. |
| The support or surroundings | A fitted placement with dimensions and contact points | The [bench and rail](../library/placement/README.md) accept the same Station panel. The bench also accepts the wrist cuff. |
| The physical part, how it fits or how it moves | A versioned component with a defined interface | The [signal lamp](../library/browse.html#item=nocturne.lamp@1) inherits three housing settings and has independent lens and power controls. |
| How two surfaces meet or move against each other | A joint in the assembly using the parts’ local frames | In the [pull study](../reflections/contact.md), the feet stay fixed while the grip swings. A cast shadow follows the pose and light. |
| How several parts fit together | An assembly with named mounts, placements and bindings | [Station 3A](../library/browse.html#item=nocturne.station@1) mounts the existing gauge and lamp. |

### Session handoff

1. **Find a starting point.** Record the closest library ID and the intended use. Try a preset and a change to an existing control. Keep an individual experiment as a design file.
2. **Describe the change.** State what stays fixed, what varies and which assembly uses it. For each new control give a stable path, type, unit, range or options, default, inheritance and lock behaviour. Keep construction detail independent of shading and wear.
3. **Register it once.** Update the owning model and its examples. The [shared index](../library/collection.js) derives entries from the three installed editors. For a new part or stock family, connect its definition and relationships in the index or [stock adapter](../library/collection-stock.js). Keep the [source studies](../catalog/index.html) and [seven references](../library/references.html) linked separately.
   When changing instrument or station definitions, rebuild the affected browser data from Studio with `node library/scenes/compile.js` or `node library/station/compile.js`. Run the same command with `--check` to verify it. For geometry changes, rebuild the relevant [live meshes](../composer/RENDERER.md) with `.\run.ps1 library/mechanism/extract.py` or `.\run.ps1 library/station/extract.py` and check those too.
4. **Prove reuse.** Save a default and a contrasting example. Test one isolated edit, a rejected locked edit and an editor round trip. Replay the browser’s **Agent request** and compare the resulting design. Add the item link, examples and check results to the relevant workstream card.

The library indexes built-in definitions. A local cabinet recipe, downloaded design or rendered image stays separate. Publishing a reusable preset currently means adding it to the owning model’s recipe catalog.

## Scene handoff

**A native render can be the deliverable.** Keep the subject, materials, mounts, camera and light settings reproducible. A person or an external agent may make a separate interpretation when that helps the brief. Only edits expressed through supported controls return to the Explorer.

Start with the [interactive comparison](../../../../output/nocturne/scene-trial/index.html). Use **Workflow** to compare the native and AI versions. **Placement** moves the same panel between two supports. **Lighting** keeps the location fixed. **Design** tests whether a different saved panel can use the scene.

| Test | Result | Boundary |
| --- | --- | --- |
| 1 · Optional AI refinement | Both [source previews](../../../../output/nocturne/scene-trial/index.html#detail) led to plausible placements. The main legends survived. Fine markings and brightness changed. | Treat the [edits](../../../../output/nocturne/scene-trial/prompts.md) as artwork. The 22 locks protect the Explorer documents. They cannot control an image generator. |
| 2 · Native placement | The original gauge and lamp fit both a window bench and a railway railing. Two light presets and a separate copper and ruby design exercise reuse. | The [test runner](../library/trial/README.md) takes a full, front-facing Station design and a setting. The regular editor still controls the instrument, light and air. |

The [offline comparison](../../../../output/nocturne/scene-trial/index.html) includes the original JSON, editable variants and finished renders. The [placement guide](../library/trial/README.md) shows how to generate both editable Blender scenes and package the results. No LLM is required to open, edit or render a native scene. The subject and the surroundings are separate. A local light fixture and its geometry travel with the setting. The shared light and air preset travels with the design.

## Reusing the bench

Use **Place in scene** on a saved panel or wrist cuff, or open [Station on oak](../library/index.html?place=station&support=bench), [Station on the railway](../library/index.html?place=station&support=rail&light=platform) or [cuff on oak](../library/index.html?place=cuff&support=bench). The editor and [agent tools](../library/AGENTS-API.md#reusable-scene-placement) save a single placement with the complete original design. The [wrist cuff study](../../../../output/nocturne/bench-study/index.html) shows why the fit, camera and light have separate controls.

Use the [high view](../../../../output/nocturne/bench-study/index.html?view=high&width=240#size) to judge the pointer and the [low view](../../../../output/nocturne/bench-study/index.html?compare=camera&light=left&width=240#size) to judge clearance. At 240 px the low view with light from the left can confuse a reflection with the hand. The [saved cuff](../library/scenes/examples/cuff.json) preserves its physical scale, three locks, seed, original camera and exact 65% reading across views.

### What the cabinet studies contribute

| Decision | Evidence | Apply to the cuff |
| --- | --- | --- |
| Where parts meet | The [drawer study](../reflections/contact.html#mounts) separates fitted feet, raised scrolls and a moving grip. | Record the supporting surface, named parts, local contact points and clearance with the assembly. The straps rest on the oak. The bezel meets the leather. Neither contact requires a hole in the bench. |
| What a surface retains | The [metal study](../metal-reflections.md) separates alloy, roughness and local wear. [Mounting details](../reflections/contact.md) put compression and residue on the receiving surface. | Hold the finish fixed when testing light. Wear follows the part that carries it. Leather compression is a future hypothesis. |
| How light changes the result | The [six rooms](../reflections/index.html) used matched grey-card levels. The empty workshop gave the strongest plaque contrast in both tested views. The [reading lamp](../reflections/contact.html) made the moving shadow clear. | Test reflection, shadow and legibility separately. Save source direction, size, power, fill, colour, reflectors and any calibration gain. A shadow is a result of geometry and light. |

These are cabinet experiments. Their units are 1/1200 of the case width. The cuff and bench use millimetres. Transfer the measurement method and contact relationships. Keep the cabinet's coordinates, indices, gains and contrast readings local to its study.

### Acceptance sequence

1. **Fit.** The [first check](../library/trial/check_cuff.py) placed the intact cuff face up. Four separate strap probes touched the same oak surface within 0.005 mm. Check the context camera for occlusion before accepting a rendered scene.
2. **Relight.** Keep the camera, surface, exposure, seed and placement fixed. Move one light and record any gain used to match a grey card. Sample the same exposed wood beside the cuff and a clear control patch, with a bare bench reference for each light. A moving shadow should cross the grain while the contact points and wear stay put.
3. **Change view.** Hold the light fixed and test a second camera. Check the gauge, glass highlights and visible gap under the curved cuff at presentation size. Inspect the dial at 560, 360 and 240 px assembly width. Record where detail stops reading. The plaque test measures its background and cannot establish dial readability.
4. **Replay.** Save the setting, support, outer transform, context camera and resolved lighting alongside the original design. Rebuild without an LLM. Verify the source camera, locks, gauge mount and native settings, and rerun Station 3A as the control. Promote only choices a person and an agent can reproduce.

## Work in parallel

Each row links to the live record for that stream. The gauge, signal panel and library milestones have passed their integration checks. For another milestone, agree on one combined result from the [roadmap](../ROADMAP.md) and add the corresponding tasks to the cards. Keep prior evidence and give each stream a local fixture while it waits on shared inputs.

| Stream | Owns | First handoff |
| --- | --- | --- |
| [C · Reusable components](COMPONENTS.md) | Geometry, named attachment points, surface slots and motion | A mountable gauge with a glass cover, pointer and mechanical parts |
| [M · Materials and environments](MATERIALS.md) | Surface definitions, volumes, lighting, reference recipes and provenance | Brass and leather bindings, a window-lit room and a backlit station |
| [D · Independent dimensions](DIMENSIONS.md) | Control meanings, levels, overrides, comparisons and small-screen legibility | A test matrix that varies detail independently of illustration or physical shading |
| [S · Scene composition](SCENES.md) | Instances, transforms, bindings, hosts, serialization and agent replay | One component mounted in three scenes using the same saved definition |

A human or an external agent chooses the values. The Explorer validates them, resolves inheritance and locks, renders and reports exactly what changed. No fuzzy control, prompt interpretation or hidden choice belongs in the generator. Preserve direct selection, non-linear exploration, side-by-side comparisons, exact numeric edits and machine-readable operations.

## Repository scope

The standalone [Materials Explorer repository](https://github.com/Atomtomate/materials-explorer) groups the three design models, shared library, editors, previews and tests. The [example gallery](../../../../examples/constellate/index.html) opens locally. See the [catalog](../catalog/README.md) for stock provenance and the [renderer setup](../composer/RENDERER.md#set-up-a-fresh-working-copy) for local Cycles builds.

## Resume in a fresh session

The [status command](status.cjs) reads the four stream cards and [Integration](INTEGRATION.md) with Node alone. A checkpoint lists dependencies at the end of its task, with the exact spelling and punctuation of `Needs S9, S11.` Run these commands from the repository root.

~~~powershell
node desk/materials/studio/workstreams/status.cjs
node desk/materials/studio/workstreams/status.cjs C --json
~~~

The first command shows owners, verified baselines, implementation counts, next actions and unresolved dependencies. The second gives an agent the complete component checklist and shared checkpoints. Substitute `M`, `D` or `S` to read another stream. The zero-numbered checks record the starting evidence and are excluded from implementation counts.

1. **Pick up work.** Read your stream and its next shared checkpoint. Check the owner before editing. Set your name or session label, the date and `In progress` on your own card. The four working directories are relative to `desk/materials/studio/`.
2. **Work independently.** Use the current card’s scope and a local fixture for any missing dependency. Keep cross-stream decisions in [Integration](INTEGRATION.md) so competing versions of a contract do not accumulate. Coordinate shared-file changes through the scene stream.
3. **Leave a handoff.** Check a task only after verifying its result. End the checklist with a separate level-two heading such as `## Evidence`. Under that heading add a dated entry with the task ID, changed paths, command or visual proof, and any remaining risk. Update the date, owner and blocker. Use `Ready` and `Unassigned` when returning an open task to the pool, `Blocked` with a concrete dependency when no work can proceed, or `Complete` when accepted.
4. **Review together.** Rerun the status command. When a checkpoint has all its inputs, one integrator verifies the combined result, adds the evidence and checks that item in the integration record. A checked set of inputs alone does not establish that the combination works.

For a new worker, start with the roadmap and status report. Pick an open task whose dependencies are satisfied and check its owner. Verify the result and update the same card before handing it back. A completed stream needs no further work unless a new task is agreed.

## Completed test of reuse across different components

The current gauge proves that one component can fit several objects. The station panel pairs it with a signal lamp to test whether two components can share a design decision while each keeps its own function and surface exceptions. Track tasks C5, M5, D5 and S5 on the cards above.

| Stream | Contribution to the same demonstration |
| --- | --- |
| C | Build a lamp with a housing and lens on a named mount. Reuse an existing fastener or bezel where it fits. |
| M | Bind the gauge and lamp housings to one metal. Keep the lens on its own optical material. |
| D | Compare a shared alloy change, an override on one housing and a locked value. List exactly which fields and visible surfaces should change. |
| S | Mount both on one small panel and replay the saved composition through the editor and an agent. Keep the existing single-gauge examples readable. |

**Evidence.** A single shared edit changes both housings. A local override changes only its own binding. The gauge reading, lens, placement and camera remain fixed in both comparisons. Reopening the design preserves those choices. The [lighting study](../library/index.html?study=station-light) reuses the same assembly. [Check the rendered regions](../composer/qa/station-surfaces.cjs) or [compare the Station previews](../library/comparison.html?host=station).

## Starting evidence

At kickoff the cabinet and volume dial were independent versioned models. Reuse across hosts was the central gap. This snapshot records that starting point.

- [Cabinet](../composer/catalog.json) has 27 fields, nine nodes, 14 recipes, 76 bundled previews and local Blender rendering. Seven of the 13 dimensions have controls, five are fixed and sound and touch are unsupported. Its detail control changes ornament relief.
- [Volume dial](../patterns/README.md) has five construction levels, two shading styles, three metals and three light rigs. All 90 combinations have baked views. At 96 × 48 px the pointer is easier to distinguish than numerals. Bright wheels can compete with it.
- [Catalog](../catalog/README.md) has 42 assessments of 92 files. Four records map directly to cabinet edits. The rest include research and rejected trials. Preserve their review and licence information.
- The [reference shelf](../library/references.html) collects seven deterministic, editable design recipes with public render previews. Each recipe opens as an editable design.
