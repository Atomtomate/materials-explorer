# D · Independent design dimensions

[Roadmap](../ROADMAP.md) · [Integration](INTEGRATION.md)

**Status** Ready

**Owner** Unassigned

**Updated** 2026-12-26

**Blocked by** None

## Scope

D owns control meanings, overrides and comparisons. Preserve both version 1 models. Leave geometry to C, materials and lighting to M, and scene replay to S.

## Work queue

- [x] D0 Compare detail in the [dial engine](../patterns/engine.js) and [cabinet model](../composer/design.js).
- [x] D1 Draft `library/dimensions/catalog.json` under the studio directory using the dial as a fixture. Define five construction levels by their parts — plain hand and stops, graduations, numbered scale, solid plates, exposed wheels. Keep ornament density (sparse or dense engraving), realism (`print` or `physical` shading), condition (wear) and presentation (framing and lettering) independent. Specify types, defaults and allowed values.
- [x] D2 Test defaults and explicit overrides with local fixtures. Report authored values, effective values and their sources. Reject invalid or locked changes atomically. Show that changing wear preserves brass and changing framing preserves the assembly.
- [x] D3 Generate a deterministic 5 × 2 × 2 comparison in construction, ornament and realism order. Lock brass and bench lighting. Hold wear, presentation, seed and the 65% reading constant. Use C’s gauge and M’s bindings for visual checks once available.
- [x] D4 Review all 20 variants at 96 × 48 px. Record failures by case ID. Give S the accepted settings for replay in the control, cuff and cabinet.
- [x] D5 Compose a signal panel with a reusable gauge and lamp. Verify shared stock, independent finish overrides, lamp state, lock protection and agreement across the editor and agent interfaces.
- [x] D6 Search and inspect the shared Design library through Node, CLI, HTTP and MCP. Return an editable design and exact changes without requiring the caller to identify its model. Check invalid requests, locks and compatibility with earlier copies.
- [x] D7 Measure visual drift in two AI scene edits. Compare registered panel features and distinguish appearance from exact state.
- [ ] D8 Compare moving shadows, reflections and gauge readability on the cuff. Probe fixed wood patches across lights and inspect two cameras at the target sizes.

## Acceptance

Two runs yield the same 20 unique cases in the same order. In paired comparisons, engraving preserves functional parts and shading preserves geometry. At 48 px high the pointer direction and scale endpoints remain clear without numerals. Flag wheels that compete with the pointer. Never simplify a saved design silently.

## Evidence · 2026-12-26

### D8 · Starting evidence for the next trial · 2026-12-26

`node --test reflections/evidence.test.cjs` checks the [lighting](../reflections/measurements.json) and [joint](../reflections/contact-readings.json) records, grey cards, both HDR sources, 53 WebPs and two browser data files. Raising the grip 52° under the lamp brightened the exposed strip by 5.72×, darkened the upper moulding by 83.6% and left the control effectively unchanged. The [recorded figures](../reflections/shadow.json) come from PNGs before WebP encoding. The offline test separately checks the direction of change and control stability in the delivered views. These measurements describe the cabinet. Check the [cuff](README.md#reusing-the-bench) independently.

### D7 · Inspect optional AI refinement · 2026-12-26

The [two unretouched edits and close-ups](../../../../output/nocturne/scene-trial/index.html#detail) use the supplied 900 × 450 previews. `node composer/qa/scene-fidelity.cjs --control` matched all 284,000 sampled pixels per original. Running without the flag gave the [measurements](../../../../output/nocturne/scene-trial/fidelity.json). Four screw centres aligned each panel to within 0.42 px RMS. Estimated pointer changes were −0.3° on the bench and +0.1° on the railing, below the roughly 1° measurement uncertainty.

The major inscriptions remain readable. Small scale markings, screw slots and other fine features were redrawn. In the platform edit, measured brightness around the amber ring rose from 119.0 to 152.4 on a 0–255 scale. Resampling and lighting can both change pixels. Neither image establishes a numeric reading or physical power. Use the original design or a checked native build for those claims.

### D6 · 2026-12-26

The [dispatcher](../composer/operations.cjs) and [MCP schema](../composer/mcp.mjs) extend `catalog` within the existing 17 commands. [Search for the lamp, inspect its preset and create a ruby panel at 40% power](../library/AGENTS-API.md#find-a-design-before-choosing-a-model). The host supplies the starting values. The response includes a replayable patch, effective changes, a complete editable document and its editor URL. Use `patch` on an existing design to retain its locks.

`node --test composer/qa/library-interfaces.test.cjs` passed five checks. All 106 records preserved their data through JSON. All 200 selectable item and host combinations reopened exactly from their URL and replayed from the reported changes. Node, CLI, loopback HTTP and MCP agreed on search results, item details, example designs and invalid choices. Thirteen fixed materials allow inspection only.

Host and model filters scope each search result’s `editable` flag while `selectableHosts` preserves every available destination. A timber search confirmed that the station and gauge cabinet use a fixed board and the original cabinet offers a choice. The dispatcher rejected extra search, item, design and edit keys. Simulating each missing dependency in a fresh CLI process hid the optional library parameter in help and returned `UNKNOWN_FIELD` at `/library`.

`node --test composer/qa/interfaces.test.cjs composer/qa/scene-interfaces.test.cjs composer/qa/portable.test.cjs composer/qa/scene-portable.test.cjs composer/qa/station-portable.test.cjs` passed all 28 earlier checks. Copies without the full library retain their installed models, commands and packaged exports.

### D5 · 2026-12-26

The [signal panel engine](../library/station/engine.js) composes the original gauge and a lamp in `nocturne.station@1`. Its [30 controls](../library/station/schema.json) include five lamp fields. [Run the shared-metal and lock proof](../library/station/AGENTS-API.md). Copper reached the panel hardware and both housings. A later brass edit left a locked nickel lamp at 90% behind its ruby lens. A locked inherited lamp alloy rejected an atomic edit to shared metal and gauge reading.

`node --test library/station/engine.test.cjs` passed six checks. Browser scripts and Node agree on three saved examples, 20 comparisons and seven reference recipes. The independent Draft 2020-12 validator accepted each example. The exact decimal stops avoid floating point errors in schema implementations. Checks against 36 live scenes matched the material IDs, filter colour, lamp power, socket coordinates and camera.

The [adapter suite](../composer/qa/scene-interfaces.test.cjs) exercised all 17 commands through Node, CLI, HTTP and MCP. The default four-view ZIP was byte-identical across adapters. Its raw images verified, and the editor importer recovered all three instances. The three individual archive checks use exact bundled images when present. During a partial bake each missing view is reported as pending. The [cabinet-only](../composer/qa/portable.test.cjs) and [two-model](../composer/qa/scene-portable.test.cjs) offline copies retained their installed models, defaults and published exports with the shared adapters and no station files.

### D4 · 2026-12-26

[Compare the 20 controls at actual size](../library/comparison.html?host=control&size=actual) or open the [pixel proof](../../../../output/nocturne/Control-proof.png). `node composer/qa/control-proof.cjs` reproduced 20 unique 96 × 48 WebPs from the bundled cases. The brightest ray through the middle of the dial measured 40° clockwise in each case, against an authored 40.5°. Averaged hand brightness was 194 on a 0–255 scale. Both stops reached 200 or more. We reviewed each case at actual size. No cases lost the direction or either stop. The open wheels attract more attention and engraved text needs an enlarged view. Use level 1 with sparse ornament for a quiet control, and keep the selected level on a host change. The three stored examples share the 65% reading and locked brass and leather.

Run in PowerShell from `desk/materials/studio`.

```powershell
@'
const d = require('./patterns/engine.js')
const c = require('./composer/design.js')
const base = d.create({'trim.alloy':'brass','scene.light':'bench'}, ['trim.alloy','scene.light'])
const rows = d.sweep(base,['dial.detail','view.style']).map(d.resolve)
console.log(new Set(rows.map(r => r.id)).size, rows.every(r => r.bindings.volumePercent === 65))
console.log(c.catalog.facets.find(f => f.id === 4).paths)
console.log(c.sweep(c.create(), ['ornaments.relief']).map(s => s.values['ornaments.relief']))
'@ | node
```

The dial yielded 10 unique IDs, all at 65%. Cabinet detail controls only `ornaments.relief` (raised or pressed). Neither model exposes independent ornament density. The D4 record covers the subsequent 20 cases.

### D1 · 2026-12-26

The [dimension catalog](../library/dimensions/catalog.json) defines 25 flat fields across 13 facets. Five reference presets joined the original 27 recipes, bringing the total to 32. Each field lists its targets, type, default and bounds or choices. Compared the construction and shading values against `patterns/engine.js` with Node strict assertions. Both match the five dial levels and two treatments. The new engraving choices are separate from construction. See D4 for the final 48 px review.

### D2 and D3 · 2026-12-26

`node --test library/qa/contract.test.cjs` passed all 10 checks. The [engine](../library/scenes/engine.js) validates every numeric stop and reports authored, effective and source changes separately. Direct writes to a lock, changes to its inherited value, invalid edits and duplicate keys all fail atomically with a path. Explicit local overrides survive later changes to the shared stock or rig.

`Instrument.matrix()` produces the same 20 unique controls twice, with IDs from `1-sparse-physical` through `5-dense-print`. The real component supplies the active part IDs and joints. The real manifests supply the brass and bench values. Each pair preserves the same functional parts when engraving changes and all parts when shading changes. The test holds the reading at 65%, wear at 0.5, camera at full front, target at 96 × 48 px, lettering at VOLUME and seed at 23. See the [case order](../library/dimensions/catalog.json). D4 records the measured result.
