# Saved instrument scenes

[Control](examples/control.json) · [Cuff](examples/cuff.json) · [Cabinet](examples/cabinet.json) · [JSON Schema](schema.json) · [Field catalog](../dimensions/catalog.json)

A `nocturne.scene@1` file contains all 25 editable fields, locks, both instances, the shared stock, the selected environment, the camera, the target image dimensions and seed 23. A document can be replayed with Node or by loading `scenes/data.js` and then `scenes/engine.js` as classic scripts. The browser global is `Instrument`. There is no network request or local storage dependency in the engine.

## Make one change at a time

Run in Node from `desk/materials/studio`.

```js
const I = require('./library/scenes/engine.js')
const cuff = require('./library/scenes/examples/cuff.json')
const moved = I.patch(cuff, {'scene.host':'control'})
const front = I.patch(cuff, I.hostChanges('control'))
const changed = I.patch(front, {'materials.wear':0.76})
const local = I.patch(changed, {'gauge.wear':0.12})
console.log(I.diff(front, changed))
console.log(I.resolve(local).sources['gauge.wear'])
console.log(I.link(local))
```

The first edit keeps both authored angles. The second explicitly frames the control head-on. Both preserve the gauge, reading, lettering and finish. On this control the gauge inherits shared wear until the final edit sets local wear on the housing and oiled movement. Use `null` on a local finish or lighting field to restore inheritance.

| Operation | Effect |
| --- | --- |
| `create(values={}, locks=[])` | Complete a new document with explicit defaults. A new cuff starts at 10° yaw and −18° tilt. Other hosts start at 0° for both. Supplied angles take precedence. |
| `parse(text)` and `canonical(doc)` | Read JSON with duplicate-key checks, then validate the entire saved scene. The result always lists the host first. |
| `resolve(doc)` | Return the authored `spec`, effective `values`, `sources`, instances, materials, lighting, camera, output, seed and mechanism. |
| `patch(doc, changes)` | Validate a flat set of changes, apply all of them together and rebuild the graph. Every edit returns a new frozen document. |
| `hostChanges(id)` | Return an explicit patch for the selected host, its full view and its default angles. |
| `locks(doc, keys)` | Replace the whole lock list. Use an empty array to unlock everything. |
| `recipe(name, changes)` | Validate and name a reusable patch. Apply `recipe.changes` with `patch`. Built-in recipes live in `catalog.recipes`. |
| `samples(doc,key)` and `sweep(doc,axes)` | Choose representative settings or enumerate up to 64 combinations. Field order comes from the catalog. Explicit lists keep their value order. |
| `matrix()` and `matrixId(doc)` | Produce the 20 control cases and identify each combination of construction, engraving and shading. An ID labels a study row only. |
| `diff(a,b)` | Compare authored values, locks, effective values and their sources in catalog order. |
| `link(doc)` and `fromHash(hash)` | Encode the complete document for the library editor and decode its `#spec=` fragment. |

A plain `scene.host` change preserves all other authored settings, including a close-up and any manual angles. The `control`, `cuff` and `cabinet` recipes perform just that edit. For a minimal control or a layered mechanism choose the explicit `small-control`, `layered-cuff` or `cabinet-dial` preset. Each of these also sets the view, angles, construction and engraving. A preset leaves the reading and material choices intact.

## How a scene resolves

The 25 dotted names in `values` form the editing interface. References and transforms in the rest of the document capture the result. The schema describes the structure and individual fields. For fractional steps it lists the allowed numbers in `enum` so validators can accept values such as `0.58` without testing decimal divisibility. Use `canonical` for the additional checks across fields. It rejects a dangling parent, a repeated ID, cycles, an unknown component version and stale snapshots such as an old binding after a hand-edited alloy change. Import an intentional change by applying a patch to a valid scene. Errors carry `issue.code`, `issue.path`, `issue.message` and sometimes `issue.allowed`. Paths use JSON Pointer escaping.

- Each scene has a root `host` and one `gauge` child. Both physical hosts and the control expose an `instrument` socket. The child always refers to [nocturne.gauge@1](../components/gauge.json) and its `mount.back` frame. The component definition owns the parts and kinematics. Each scene saves just the references, placements, bindings and explicit overrides.
- All [host frames](hosts.json) use +X right, +Y up, +Z toward the viewer. Scale is uniform. Apply it first, rotate around X, Y and Z in that order using right-handed degrees, then translate in millimetres in the parent frame. The socket and rear mount share an origin and orientation. Version 1 accepts only this seated placement. The cabinet adapter translates the 1,200-unit drawing around the old dial centre (600, 432) and divides by six to reach millimetres.
- Each binding records an ID and version from [the material manifest](../materials/manifest.json). Host hardware uses `materials.alloy`. Housing uses `gauge.alloy`, which inherits from `materials.alloy` when null. Wear and roughness follow the same rule. Other gauge slots are fixed, including the glass cover. Hidden parts keep their bindings. The shared leather and metal are also recorded on the root document, even in a control with no strap.
- In the [Cycles materials](../materials/stock.py), `materials.wear` weathers host hardware, exposes fibres on the leather face and fades the cabinet's gold tooling. It leaves the separate `leatherEdge` cut surface unchanged. That surface still responds to dye and leather roughness. `materials.leather` selects the dye for the cuff strap, cabinet backing or both [Station saddles](../station/panel.py) under the gauge and signal lamp.
- [Environment records](../environments/manifest.json) supply the seven numeric light and medium defaults. `bench`, `parlour` and `platform` switch the environment. The latter two name the corresponding recipe studies. Each explicit light or medium override survives the switch. To compare the complete rigs, first apply `rig-defaults`. A resolved receipt includes the rig version, reference ID and all seven effective settings.
- [Seven reference recipes](../AGENTS-API.md#find-and-try-the-seven-reference-recipes) have before-and-after views in the [recipe shelf](../references.html). Inspect `catalog.recipes.filter(r => r.reference)` for the exact writes. Five studies select the bench and explicitly set or restore the lighting fields. Their study ID is attached to the recipe. Only the two dedicated light rigs also carry that ID on the resolved environment.
- A directly authored source is its field name. An inherited gauge source is the corresponding shared name. A light source such as `environments/bench@1/values/light.power` identifies the exact rig record. The renderer receives effective values with no nulls.
- A locked field rejects even a direct write of its current setting. An edit elsewhere is rejected if it would change a locked effective value. For example, locking inherited `gauge.alloy` blocks a change to the shared alloy. Locking a local copper override still permits a different metal on the host. Patches, recipes and sweeps all use these rules.

The [Station engine](../station/engine.js) shares the gauge catalog's ranges and steps. Its own `checked` function validates options and numbers and delegates captions to the gauge engine. Station's `create` then resolves the common fields through a gauge scene. When changing a shared rule, test both engines.

## Framing and comparison

The orthographic camera looks at `centerMm`. Its horizontal field is `spanMm`. The direction from target to camera is `[sin(yaw) cos(tilt), sin(tilt), cos(yaw) cos(tilt)]`. The renderer also rotates the frame by `rollDeg`. The full cuff has −7° roll. The dial close-up is common to all hosts. Movement framing centres on the right plate at levels 4 and 5, and the rim at levels 1 to 3. It never adds a missing wheel or changes the lighting scale.

The control has a 96 × 48 px target. The two physical hosts have 1,200 × 600 px targets. Preview width and export quality are separate job options. A smaller output never removes parts.

```js
const cases = I.matrix()
console.log(cases.map(I.matrixId))
const first = I.resolve(cases[0])
console.log(first.mechanism, first.environment)
```

The catalog fixes construction order from 1 to 5, then sparse and dense engraving, then physical and print shading. Brass, leather and bench settings are locked. Reading stays at 65%, wear at 0.5 and seed at 23. The first case is `1-sparse-physical` and the last is `5-dense-print`. The mechanism lists active parts, the functional subset and rotations about +Z. Positive readings turn the hand clockwise from the start stop. At 65% it is 40.5° clockwise from vertical. The two wheel angles include their assembly phases. Hidden wheels keep their poses.

## Verify or refresh the offline files

From the studio directory, verify the published browser bundle, schema, examples and replay tests.

```powershell
node library/scenes/compile.js --check
node --test library/qa/contract.test.cjs
```

After an intentional change to the five inputs in [source.js](source.js), run `node library/scenes/compile.js` to regenerate the offline files. Rerun both checks. The classic-script test compares the full catalog, schema and all 20 resolved scenes to Node, including when both older models are already loaded.
