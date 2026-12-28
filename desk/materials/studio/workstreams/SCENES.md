# S · Scene composition

[Roadmap](../ROADMAP.md) · [Integration record](INTEGRATION.md)

**Status** In progress

**Owner** Codex · observatory review

**Updated** 2026-12-28

**Blocked by** None

## Scope

S owns hosts, placement, bindings, serialization and replay. Preserve dial and cabinet v1 documents, commands and previews.

## Work queue

- [x] S0 Check how each existing resolver handles its own saved example and the other model’s input.
- [x] S1 Propose `nocturne.scene@1` under `library/scenes/` in the studio. Use local fixtures for a minimal 96 × 48 px control, a layered instrument on a curved leather cuff and a music cabinet. Reference one saved `nocturne.gauge@1` definition. Give each instance an ID, parent, host socket, `mount.back` frame, local transform, slot bindings and overrides. Record environment, camera, output size, seed and locks. Use local +X right, +Y up, +Z toward the viewer. Keep lengths in mm, rotations in degrees and output pixels separate.
- [x] S2 Validate and round-trip all three fixtures. Reject duplicate IDs, parent cycles, nonfinite transforms and missing versions, sockets or slots. Reject entire patches that violate direct or inherited locks. Report the failing path.
- [x] S3 Replace fixtures with [C’s frames and slots](COMPONENTS.md), [M’s materials and environments](MATERIALS.md) and [D’s settings](DIMENSIONS.md). Align each mount to its socket. Report authored and effective values with sources.
- [x] S4 Allow direct selection, exact edits in any order and pinned side-by-side comparisons. Replay saved JSON and edits through shared UI, CLI and MCP operations.
- [x] S5 Mount the gauge and signal lamp on one station panel. Expose both through the existing editor, live preview, render service and packages. Preserve locks, camera and the separate lens while comparing shared and local finishes. Recheck v1 documents.
- [x] S6 Connect both editors to a single design library. Find a part by name, inspect its controls and compatible designs, then open a variant without changing the original. Check navigation on desktop and phone, offline and through Studio.
- [x] S7 Render the two placements with native geometry independently of AI. Compare both routes and verify the source master, contacts and replay.
- [x] S8 Replay the cuff and Station 3A on the same bench with independent placement, lighting and context cameras. Preserve the source documents and verify the original trial.
- [x] S9 Establish a single observatory with a fixed perspective camera. Resolve Mood into time of day, window light and a reading lamp. Compare and replay the same room in daylight and at night with a lamp-only control.
- [x] S10 Discover, save and replay the same placements through the editor, CLI, HTTP and MCP. Preserve the source design and reject unsupported supports or offsets. Owned independently by Codex · placement integration.
- [ ] S11 Inventory the observatory, review its three focal objects against the gauge studies and verify the accepted versions together under the same lighting. Owned independently by Codex · observatory review.

## Acceptance

All three paths produce identical resolved settings and diffs per host. Switching hosts preserves gauge identity, the 65% reading and locked material versions. Verify pointer legibility at 48 px and flush contact without clipping on both physical hosts.

## Evidence

### S11 · Object register and design review · 2026-12-28

In progress with Codex · observatory review. The [review plan](OBSERVATORY.md) assigns three independent investigations. It records the initial defects, the clock and gauge standard, and the evidence required before changing a detail score. S9 owns the unchanged room and original Mood controls.

The [current table](../scenes/inventory/README.md) accounts for 202 entries in nine groups and 1,863 original Blender objects. User visual feedback and independent reviews are separate from detail and importance. The [review history](../scenes/inventory/README.md#review-history) links the intermediate designs and the five checks for each subject. [Agent queries](../scenes/inventory/AGENTS-API.md) return the same stable method IDs. Review the [combined build](../scenes/edition/RENDERER.md) before approving any increase in detail.

The [room review](OBSERVATORY.md#room-review--28-december-2026) retains the atlas as a control. Compare the [star pair](../scenes/inventory/index.html#item=star-glass&method=figures) in the desk view before checking [a shift in viewpoint](../scenes/inventory/index.html#item=star-glass&method=depth). The [matched brass test](../scenes/inventory/index.html#item=reading-lamp&method=dome) traces the repeated reflections to the shallow ribs. Inspect [the new shoulder](../scenes/inventory/index.html#item=reading-lamp&method=brass) with the lamp off and check the [brightness across the bulb and the ink on both pages](../scenes/edition/qa/MEASUREMENTS.md#can-you-still-read-the-printing) when it is on. Keep the final combined check open until both changes work together.

The [painted Observatory](../scenes/inventory/observatory/TABLE.md) and [Atelier](../scenes/inventory/staged/TABLE.md) have separate cameras, object lists and provisional detail ratings. Follow **Objects** from Mood to inspect the room on screen.

### S9 · The Star Glass · 2026-12-27

Completed by Codex · Star Glass. No blocker. The [first room](../scenes/frames/index.json), its original 36 Mood images and its measured light rig are preserved. [Scenes → Mood](../scenes/index.html) links to the [object register](../scenes/inventory/index.html) and Studio commands. The register takes the current time, lamp and locks plus the comparison in the `mood` fragment parameter. [Build and verification](../scenes/README.md) · [I13](INTEGRATION.md#checkpoints).

The first model lit the chair and shelves too evenly and lost the character of the illustrations. [Compare the dawn painting](../scenes/index.html#time=06:15&ref=06:15,auto&match=paintings) with the second room. It adds 36 [new views](../scenes/atelier/index.json), including a [lamp-only comparison](../scenes/index.html#time=00:00&ref=00:00,off&view=atlas). The initial 36 images remain the control for S11. Both interpretations use the same saved Mood settings. The viewer also includes dawn, afterglow and midnight concept art for visual comparison.

The next round looks at the material and light of the whole room. [Lighting notebook](../scenes/lighting/index.html) · [Recipe for a new comparison](../scenes/chamber/README.md) · [Measurements and rejected studies](../scenes/chamber/INVESTIGATION.md) · [Priorities for later experiments](../scenes/chamber/LIGHTING-RESEARCH.md). The study uses separate files from S11. The original model and its measured lighting still anchor that review.

### S10 · Reusable placement · 2026-12-27

Completed by Codex · placement integration. No blocker. The [placement checkpoint](INTEGRATION.md#checkpoints) coordinates C9, M9, D9 and S10 independently of the observatory.

- Open [Scene placement](../../../../index.html#placements) or `Place in scene` on an edited panel or cuff. The [agent commands](../library/AGENTS-API.md#reusable-scene-placement) accept the same `nocturne.placement@1` document. The original instrument, its locks and its camera remain available under `design`.
- `node --test composer/qa/placement-interfaces.test.cjs` checked six cases across Node, CLI, HTTP and MCP. All three default placements returned matching image bytes and measurements. The tests cover unsupported supports, invalid transforms, locked edits, cancellation of shared jobs and preserving existing output files.
- `node composer/qa/placement-replay.cjs --native` opened all three home links, saved each placement, edited the files through the CLI, followed the links back and restored the original instruments. A custom cuff set to 54% at +4 mm rendered at 720 × 480 with the high camera and light from the right. The saved record matched the render request.
- The [desktop package](../../../../tools/package.cjs) includes the placement engine, ten matching study frames and the Python inputs for custom renders. The file selection was checked in isolation. [Packaged checks](../../../../tools/packaged-check.cjs) cover the three pairings. No installer build was required for this source test.

### S8 · Reuse the window bench · 2026-12-27

The [six-frame comparison](../../../../output/nocturne/bench-study/index.html) passed at 1,536 × 1,024 and 40 samples per pixel. Four views of the cuff and two empty-bench controls had distinct PNG digests. Each report matched its geometry-only check, including the original assembly, contact measurements and camera. Each pair kept either the light or the camera fixed.

The [cuff runner](../composer/bench-trial.cjs) places the [saved cuff](../library/scenes/examples/cuff.json) on the same [oak bench](../library/trial/window.py) as Station 3A. The [trial fixture](../library/trial/bench.json) supplies one rigid parent and two perspective cameras. The [light rig](../library/trial/bench_light.py) moves the key independently. The editor document retains its 65% reading, three locks, seed 23, inherited finishes and original orthographic camera.

The [support check](../library/trial/check_cuff.py) seats 453 gauge vertices against the leather. It compares 223 local transforms and the evaluated geometry, topology and material assignments of all 196 pieces before and after placement. The four strap probes lie at local X = −86 or 100, Y = ±10.4, Z = −29 mm. Turning the parent −90° about X and moving it to [0, −6, 0] mm puts those points at the oak surface. The largest measured gap was 0.000026 mm. All 360,762 vertices cleared the bench within the 0.005 mm tolerance.

From Studio after [renderer setup](../composer/RENDERER.md#set-up-a-fresh-working-copy), run the following commands.

~~~powershell
node composer/bench-trial.cjs --check
node composer/bench-trial.cjs --draft
node composer/bench-trial.cjs --replay .work/bench/draft/high-left.json
node composer/bench-trial.cjs
node composer/bench-trial.cjs --replay .work/bench/high-left.json
node composer/scene-trial.cjs --check --cross
~~~

The six shots are `high-left`, `high-right`, `low-left`, `low-right`, `high-left-bare` and `high-right-bare`. Append a name to select just that shot. Each bare reference measures the mounted assembly first, then hides it for the render. Results go in `.work/bench`, with separate `draft`, `check` and `replay` folders. A report contains the editable document, its source digest, measured seat distances, camera, resolved lighting and PNG digest. Use `--replay REPORT.json --check` to validate the saved setup without rendering.

The [camera checks](../library/trial/bench.py) project every evaluated vertex and sample 1,410 lines of sight per view for obstructions. An additional in-memory check traced all 721,524 sightlines across the two views against 86,552 room and prop triangles. None blocked the cuff within the 0.005 mm tolerance.

The high camera also checks that the centre and four corners of each 8 × 7 mm wood patch are in frame and visible. All 25 rays reached the oak. The [measurements](../composer/qa/bench-readings.cjs) include the two outer patches at X = ±55 mm alongside the inner pair and the control. Replaying `high-right.json` with `--check` preserved the original three landmark records and the full check report byte for byte.

Pixel coordinates start at the upper left. Multiply `projection.worldToPixel` by [X, Y, Z, 1] in world millimetres and divide the first two results by the third. The nominal face, glass, bezel and hand coordinates describe geometry before refraction. Use the images for [legibility and moving-shadow tests](README.md#reusing-the-bench).

The high-left frame and its JSON reproduced byte for byte at both 900 × 600 and 1,536 × 1,024 on the same CPU with Blender 5.2.6 LTS. Different machines or renderer builds may produce different pixels. All four Station setting and light combinations reproduced the 21 checked fields in the [original measurements](../../../../output/nocturne/scene-trial/native.json).

### S7 · Native placement and optional image review · 2026-12-26

[Compare the results](../../../../output/nocturne/scene-trial/index.html) and see the [placement guide](../library/trial/README.md) for editable scene generation. The [runner](../composer/scene-trial.cjs) resolves each original Station JSON through its existing engine. The seat or rail is independent of the light setting. Each 3D file keeps the original orthographic camera and adds a shared perspective view, with 286 mm across the mount plane. The original 147 × 70 mm face occupies roughly half the new frame.

`node composer/scene-trial.cjs --publish` produced six 1,536 × 1,024 CPU renders with 48 samples and seed 23. The four baseline builds have the same 222 evaluated parts, 453,224 vertices, material slots, mount transforms and projected origins. A fresh copper design with a ruby lens, 38% reading and 35% power changes the instrument while retaining both placements. Both original JSON files and their locks remain intact. [Measurements](../../../../output/nocturne/scene-trial/native.json) include RGB and file hashes.

The [reproduction guide](../library/trial/README.md) lists the geometry, archive and UI checks. Both packed Blender builds reopened, all eight comparisons and 40 detail states worked offline at desktop and mobile widths, and the workspace links reached the two masters and two live variants. The archive is self-contained. The normal Explorer still edits only the assembly, light and air. Authored placement is available for this front view via the trial runner.

### S6 · Design library · 2026-12-26

The [library](../library/browse.html) is available from the workshop, cabinet and instrument headers. [Its browser view](../library/browse.js) opens a fresh versioned design and routes individual controls to the matching editor section. When entering from an editor, the return link carries the starting document and selected part or tab. Copying an item link omits the private return document. The cabinet’s **Materials** button still opens the source studies.

`node composer/qa/library-navigation.cjs --live` checked 20 widths, keyboard selection, host filters, a real ruby JSON download, editing, returning to three locked designs and the online route. All 132 assembly control links were also checked at 1440 and 390 px. The [instrument regression](../composer/qa/instrument-layout.cjs) covers a quick change before the browser delivers the toggle event for gauge overrides.

`node composer/qa/library-replay.cjs` and `--live` exercised 200 item and assembly choices and 313 additional preset combinations. Every selected image matched its editor document. The [scene bake planner](../composer/bake-plates.cjs) appended two single-gauge and three station renders for previously uncovered combinations of shared metal and local overrides. Existing preview records and package hashes were unchanged. The inspector shows exact bundled images for the listed combinations. Arbitrary edits can still require the local renderer.

### S5 · Signal panel · 2026-12-26

The [editor](../library/index.html?host=station) and [agent interface](../library/station/AGENTS-API.md) resolve the same `nocturne.station@1` document. The [editor adapter](../library/editor.js) routes complete designs by model, preserves the lamp's local settings within an editing session and respects inherited locks when remounting. The [live scene](../library/station/live-scene.js) reuses the gauge mesh. The [renderer](../composer/station.cjs) isolates station inputs and package metadata while sharing the Cycles queue and verified cache.

`node composer/qa/station-layout.cjs --live --complete` passed offline at 15 widths and through Studio. Checks cover all three pinned studies, the exact 37% power render, scene switching, imports, keyboard navigation, lock conflicts, the inspector, the reference shelf, the gallery and reopening a four-view ZIP. [Editor tests](../library/qa/editor.test.cjs) cover links, conversion, previous lamp settings, and atomic lock failures. All four hosts provide [20 matched comparisons](../library/comparison.html?host=station) each. All seven reference recipes preserve the station host.

The [station image](../../../../output/nocturne/Station-panel.webp), [lens detail](../../../../output/nocturne/Station-lens.webp) and generated four-view archive use 2,320 × 1,160 px and 24 samples. The verifier matched all four images and their sources. The wrist package retained all prior images and design bytes, with three updated source hashes in its manifest. The cabinet package verified unchanged. [I6 and I7](INTEGRATION.md) record the material and lighting measurements.

The lamp is kept in a saved station design. A single-gauge file and the inspector’s GLB contain only the gauge component from that pair. The live preview approximates the optics and mist. Strong combined camera angles can crop a corner of the fixed frame. No blocker remains.

### S4 · Editor and renderer · 2026-12-26

The [instrument editor](../library/index.html) selects a host, frame or tool directly. Use **Finish**, **Light**, **Detail**, **Dial** and **Camera** in any order. The [live browser test](../composer/qa/instrument-layout.cjs) passed with `--live`, including pinning, locks, responsive layouts, a custom job, cancellation, downloads and ZIP replay. [Workspace tests](../composer/qa/workspaces.cjs) passed on disk and over loopback. Both editors retained separate locked designs while switching tabs within the app. [The comparison gallery](../library/comparison.html) opened all 60 matched cases and [the reference shelf](../library/references.html) replayed all seven sources. The generated three-view cuff package passed verification at 2,320 × 1,160 px with no missing or changed files.

The [live mechanism](../library/mechanism/index.html) and [editor preview](../library/live.js) share the authored scene. The [I5 record](INTEGRATION.md) documents the custom lighting, surface and camera checks. The gallery keeps a validated return document in the URL fragment. The reference shelf and gallery tests confirm custom labels and locks survive a round trip. The original lighting and texture studies now open beside the editor.

### S0 · Original compatibility check

Both resolvers preserved their own examples and locks. Each rejected the other document with `WRONG_MODEL`. Repeat in PowerShell from `desk/materials/studio`.

```powershell
@'
const assert = require('node:assert/strict')
const dial = require('./patterns/engine.js'), cabinet = require('./composer/design.js')
const a = require('./patterns/examples/locked.json'), b = require('./composer/examples/asymmetric-wear.json')
for (const [engine, own, other] of [[dial,a,b],[cabinet,b,a]]) {
  assert.deepEqual(engine.resolve(own).spec, own)
  assert.throws(() => engine.resolve(other), e => e.issue.code === 'WRONG_MODEL')
  console.log(own.model, own.locks)
}
'@ | node
```

### S1 · 2026-12-26

[Hosts](../library/scenes/hosts.json) and [schema](../library/scenes/schema.json) define the three versioned mounts. Run `node library/scenes/compile.js --check` to check the saved [control](../library/scenes/examples/control.json), [cuff](../library/scenes/examples/cuff.json) and [cabinet](../library/scenes/examples/cabinet.json). Strict Node comparisons verified that all three resolve without normalization changes. Each has one `nocturne.gauge@1` on `instrument` at `mount.back`, 65% on the scale, the same locked brass and saddle leather, and seed 23. The control proof is 96 × 48 px. Physical hosts use 1,200 × 600 px. A fresh cuff starts at 10° yaw and −18° tilt. Other hosts start at zero. Contact was checked at I3.

### S2 and S3 · 2026-12-26

Run `node --test library/qa/contract.test.cjs`. All 10 checks passed, including reordered instances, duplicate IDs, parent cycles, invalid transforms, missing sockets or slots, incompatible references and versions, and direct or inherited lock failures. The same test compares classic offline scripts with Node for the catalog, schema and all 20 resolved cases.

Each fixture now resolves against [the gauge](../library/components/gauge.json), [the stock](../library/materials/manifest.json), [the rigs](../library/environments/manifest.json) and [the dimensions](../library/dimensions/catalog.json). Rear frame and socket origins and rotations coincide on every host at scale 1. Locked, versioned assignments persist through host swaps. The resolver reports effective values and sources, active parts, pose and camera alongside the complete specification. This verifies placement numerically. The S4 and I4 results cover visual inspection and replay.

### S4 · Agent replay · 2026-12-26

The [agent guide](../library/AGENTS-API.md) describes all 17 shared commands. `node --test composer/qa/scene-interfaces.test.cjs composer/qa/scene-portable.test.cjs` covers the [dispatcher](../composer/operations.cjs), [CLI](../composer/cli.cjs), HTTP service, [MCP tools](../composer/mcp.mjs) and editor import. Seven transport tests and one portable-copy test passed. All three saved hosts resolve identically. The same 20 cases, linked lighting switch, lock failures and graph errors replay across transports. The control image and three-view cuff package have matching digests. A fresh copy without Blender, working maps or an existing cache reopens and verifies the 96 × 48 control package. The editor checks above include pinning.

### S4 · Reference recipes · 2026-12-26

The [seven reference recipes](../library/references.html) preserve the design studies as editable presets with render previews. Five bench studies join the original 27 presets. The window and platform switches keep their single-field patches. `node --test library/qa/contract.test.cjs composer/qa/scene-interfaces.test.cjs composer/qa/scene-portable.test.cjs` passed all 18 tests, including recipe coverage, exact diffs on each host, explicit lighting overrides, lock failures, import and package replay. `node library/scenes/compile.js --check` confirmed the offline bundle. The [shelf test](../composer/qa/reference-recipes.cjs) later verified the seven previews, exact edits and links in the browser.

