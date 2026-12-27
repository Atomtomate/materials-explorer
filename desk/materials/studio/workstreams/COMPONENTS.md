# C · Reusable components

[Roadmap](../ROADMAP.md) · [Integration record](INTEGRATION.md)

**Status** Complete

**Owner** Codex · placement_contract

**Updated** 2026-12-27

**Blocked by** None

## Scope

Build a gauge and an independent signal lamp using the [shared coordinate conventions](INTEGRATION.md). C owns geometry, attachment points, surface slot IDs and motion. Keep the existing dial and cabinet builders and their saved previews intact. Work under `library/components/` and `library/station/` in the studio. Use placeholder materials in isolation. Leave material definitions to M, control meanings to D and scene resolution to S.

## Work queue

- [x] C0 Identify candidate parts, embedded host geometry and the current reading.
- [x] C1 Draft `library/components/gauge.json` for `nocturne.gauge@1` with bounds in millimetres and named local attachment frames. Propose `mount.back`, `pointer.pivot` and `cover.seat` for the rear mount, spindle and glass. Declare stable slot IDs `housing`, `face`, `pointer`, `cover` and `movement`. Check that all references resolve and reject duplicate IDs. No renderer or host is required.
- [x] C2 Build the housing, scale, pointer and glass cover as separate parts. Add optional side plates and wheels. Exclude leather backing, stitching, camera, lighting and cabinet offsets. Verify that changing ornament preserves the mount and pointer axis.
- [x] C3 Drive the pointer with a limited revolute joint. Keep decorative gears static. Model one meshing pair of external gears with explicit axes, tooth counts and phase. Check opposite rotation and the tooth ratio. Sweep the pointer through its full range and check clearance from the face and glass.
- [x] C4 Test the same definition with M’s locked bindings, D’s minimal and layered settings and S’s three hosts. Confirm the pointer reads clearly at 48 px, the cuff and cabinet mounts sit flush, and replay preserves identity, reading and locks.
- [x] C5 Mount the unchanged gauge and a separate signal lamp on the [station panel](../library/station/host.json). Check both seats, optical clearance and independent finishes. Export the panel and lamp meshes for the live preview and verify them against the Blender geometry.
- [x] C6 Index editable components, assemblies, presets, stock and environments across the three models. Verify relationships and deterministic new designs in Node and offline browser scripts.
- [x] C7 Check the two locked Station 3A masters in the editor and provide a physical mounting support for the platform.
- [x] C8 Check a second assembly on the original oak bench. Verify all four cuff straps, gauge seating, unchanged local transforms and clearance from the bench plane.
- [x] C9 Define a shared, versioned placement record for Station 3A on the bench or rail and the wrist cuff on the bench. Validate the fit, retain the original design and match only verified offline previews.

## Evidence · 2026-12-27

### C9 · Fitted supports · 2026-12-27

The [placement contract](../library/placement/README.md) keeps the complete original design and validates the three supported fits. The bench allows ±8 mm of horizontal travel. The railing has fixed seats. [Six tests](../library/qa/placement.test.cjs) passed with `node --test library/qa/placement.test.cjs`. They exercised all 176 combinations of named choices and offsets using the two study masters. They checked the ten archived views, source locks, JSON and link replay, invalid pairings, tampered transforms and agreement between Node and offline browser scripts. Draft 2020-12 validation also accepted all 176 records and rejected six incompatible records. This is a contract test. Fresh native renders and the editor round trip are verified separately under I12.

### C8 · Cuff fit on the Station workbench · 2026-12-26

`.\run.ps1 -m library.trial.check_cuff` loads the [saved cuff](../library/scenes/examples/cuff.json), verifies its locks and seats the gauge before placing the whole assembly on the [existing oak top](../library/trial/window.py). The parent rotation is −90° about X and translation is [0, −6, 0] mm. The four probes lie at X = −86 or 100, Y = −35, Z = ±10.4 mm. Each touched a different strap and the bench. Maximum measured error was 0.000026 mm. No evaluated vertex crossed the top by more than 0.005 mm across 196 objects and 360,762 vertices. All local transforms stayed fixed and the gauge had 453 seating vertices.

This [in-memory test](../library/trial/check_cuff.py) covers the support plane. It does not check the view, props, lighting or a rendered replay. See the [combined trial](README.md#reusing-the-bench).

### C7 · Reopen and mount Station 3A · 2026-12-26

`node composer/qa/scene-handoff.cjs` loaded both [Station designs](../../../../output/nocturne/scene-trial/index.html) through the offline editor. All 30 fields agreed with the two documents. The agent rejected all 22 protected fields, including mixed patches, and accepted all eight light and air fields. The editor restored the original bytes after a power change, undo, redo, inheritance, a rig switch and pinned restore.

[Railway supports](../library/trial/railway.py) touch the panel at two rear straps and two lower shelves. The [packed file check](../library/trial/check_packed.py) reopened both completed Blender builds. It verified 453 gauge and 225 lamp contact vertices, 9.730 mm horizontal clearance, a closed amber lens touching only its steel retainer, direct camera sight lines and the same five packed assets. The two settings use the existing component interfaces.

**2026-12-26 · C6** The [Design library](../library/browse.html) uses a [read-only index](../library/collection.js) of 10 components, 5 assemblies, 54 presets, 30 materials and 7 environments. One gauge has four mounting parents. The signal lamp has five controls and one mounting parent. The original cabinet retains separate controls for its built-in parts and shared hardware settings. Its dial remains distinct from the mountable gauge.

`node --test library/qa/collection.test.cjs` passed seven checks. All 79 source recipes mapped once per model. The [tests](../library/qa/collection.test.cjs) verified local links, defaults, inheritance, selected values and 313 compatible item, host and preset combinations. Chrome also round-tripped all 200 permitted item and host combinations from disk and the loopback server. Of 106 entries, 93 can start a design. The remaining 13 describe fixed materials. Browsing and creating a copy require no renderer.

**2026-12-26 · C5** The [station worker](../library/station/worker.py) mounts the original gauge at (−24, 3, 0) mm and [nocturne.lamp@1](../library/station/lamp.json) at (39, 3, 0) mm. In `.\run.ps1 -m library.station.test_station`, 453 contact vertices on the layered gauge and 225 on the lamp sat within 0.0001 mm of the leather. The assemblies cleared each other by 9.73 mm horizontally. The closed Fresnel glass touched only its annular seat at 9 mm. Shared nickel, a copper lamp override, three lens colours and zero power preserved the geometry of each unchanged component. The mounted gauge matched the standalone builder.

The [extractor](../library/station/extract.py) reproduced both preview files byte for byte with `.\run.ps1 library/station/extract.py --check`. The panel uses 60,360 triangles across nine slots and the lamp uses 138,692 across five. `node --test library/station/mesh.test.cjs` checked browser and Node decoding, face orientation, local bounds, seats and glass volume. Cycles review covered a frontal amber panel, an inclined green lamp and copper gauge, and a close view of the unlit ruby optic. The 170 mm frame fits the complete panel in front elevation. Large combined tilt and yaw can crop a corner.

**2026-12-26 · C4** [Host QA](../library/components/host_qa.py) passed with `.\run.ps1 -m library.components.host_qa`. Link replay preserved identity, 65%, three locks and all nine slot bindings. All 225 control contact vertices and 453 vertices on each physical host sat within 0.0001 mm of the backing with no raised geometry in the way. Cuff and cabinet gave identical evaluated component geometry. The 96 × 48 control proof showed a clear upward-right hand and two ivory stops. Lettering is for the larger view.

**2026-12-26 · C3** [The exposed train](../library/components/movement.py) uses 30 and 20 teeth at 9 mm centre distance. The first two test commands in the [component guide](../library/components/README.md#verification) passed. All 101 readings produce the expected angles and −1.5 ratio. The 40 distinct tooth phases showed no interference with each other or the bridge. The swept hand clears the face by at least 0.72 mm and glass by at least 0.52 mm. The left balance stays static.

**2026-12-26 · C2** [The builder](../library/components/gauge.py) and [machining](../library/components/machining.py) modules create geometry under the rear mount only. `.\run.ps1 -m library.components.test_gauge` passed all five levels at both engraving densities. Unchanged parts have identical evaluated vertex hashes. The largest measured envelope was 70.04 × 40 × 14.06 mm.

**2026-12-26 · C1** [gauge.json](../library/components/gauge.json) declares a 72 × 46 × 15 mm envelope, five local frames, nine typed slots, 18 parts and three joint axes. [mechanism.py](../library/components/mechanism.py) validates the definition without Blender. From Studio, `python -B -m unittest library.components.test_mechanism` passed, including duplicate IDs, unresolved references, phase errors and out-of-bounds origins. Host bindings were verified at C4.

The [volume dial](../patterns/source/model.py) embeds leather in `base()` and places static 36-, 22- and 24-tooth wheels in `wings()`. The locked example resolves to 65% at 40.5° clockwise. The [cabinet](../composer/model.py) calls [dial.py](../dial.py), whose bezel includes a crystal profile and whose mesh builder adds a fixed (600, 432) offset.

### Read-only PowerShell checks from `desk/materials/studio`

```powershell
(node patterns/cli.cjs resolve patterns/examples/locked.json | ConvertFrom-Json).bindings | Select-Object volumePercent,pointerClockwiseDeg
Select-String -Path patterns/source/model.py,dial.py,composer/model.py -Pattern 'wheel\(s\*|600\+x|dial.build\(|turn\(.crystal' | Select-Object Filename, LineNumber, Line | Format-List
```
