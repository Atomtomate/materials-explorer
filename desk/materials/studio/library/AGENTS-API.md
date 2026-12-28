# Instrument commands

[Scene contract](scenes/CONTRACT.md) · [Editable fields](dimensions/catalog.json) · [Complete schema](scenes/schema.json) · [Cabinet commands](../composer/AGENT-API.md)

Use `nocturne.scene@1` for the shared instrument. The Studio CLI, local HTTP endpoint and MCP server expose the same [commands](#command-reference). Search the Design library across models or pass a model to work within one catalog. Commands on a saved document read its model. Ordinary `new`, `describe`, `catalog`, `schema`, `references` and recipe lookups default to the original `nocturne.cabinet@1`. The [earlier volume dial](../patterns/README.md) retains its own CLI.

For a gauge and signal lamp together, choose `nocturne.station@1`. The [station commands](station/AGENTS-API.md) show how to change both metal housings, protect the lens, override one finish and export four views.

## Start with the desired effect

For a visual brief, use `catalog` with `{"concepts":{"task":"Keep a tiny gauge readable despite glare","host":"cuff"}}` before choosing values. The [Concepts library](../concepts/README.md#design-briefs-over-mcp) suggests techniques, combinations and visual checks. Swap `host` for `spec` to check against saved locks. Use `concepts.id` to inspect an example and `concepts.ids` to refine the combination. This discovery step creates no design or job.

## Find a design before choosing a model

The [browser library](browse.html) uses the same IDs and values. Expand **Agent request** on a result for a complete `catalog` request. Each field lists its accepted options for the default host. Use `control.hostOptions?.[host] ?? control.options` to account for other hosts. For example, the lamp close-up is available on the signal panel. Numeric fields specify a minimum, maximum, step and unit where applicable.

Use Node.js 22 or newer and run from `desk/materials/studio`. Install the locked dependencies in `composer` with `pnpm install --frozen-lockfile` on a fresh checkout. The model and command metadata work offline. See [renderer setup](../composer/RENDERER.md) for new images.

Pass `library` to `catalog` without an outer `model`. Start with a literal search, inspect the lamp and its preset, then create an editable panel with the ruby lens at 40% power.

```powershell
'{"library":{"kind":"component","q":"signal lamp"}}' | node composer/cli.cjs catalog -
'{"library":{"id":"nocturne.lamp@1"}}' | node composer/cli.cjs catalog -
'{"library":{"id":"preset.ruby"}}' | node composer/cli.cjs catalog -
'{"library":{"id":"nocturne.lamp@1","design":{"preset":"preset.ruby","changes":{"lamp.power":0.4}}}}' |
  node composer/cli.cjs catalog -
```

| Value of `library` | Result |
| --- | --- |
| `{}` or search filters | `kinds`, `hosts`, `models`, `count` and compact `items`. Combine `q`, `kind`, `host`, `model`, `tag`, `uses` and `usedBy`. Every word of `q` must occur as a case-insensitive substring. Other filters take exact values. |
| `{"id":"nocturne.lamp@1"}` | Full item with controls, host defaults, compatible presets, hosts, links and both directions of use. For example, searching with `{"uses":"nocturne.lamp@1"}` finds assemblies containing the lamp. Links inside an item start from the `library/` directory. |
| `{"id":"nocturne.lamp@1","design":{}}` | A new `spec`, its `host`, the item `id`, a flat `changes` patch, a `diff` and an absolute editor `url`. Include `design.host` to choose a selectable host, `design.preset` for a related preset ID and `design.changes` for final edits. |

In a search result, `hosts` lists every assembly using the item and `selectableHosts` lists every assembly where you can choose it. The `editable` flag respects the search’s host and model filters. For example, `{"kind":"material","host":"station","q":"material.wood"}` finds the panel’s fixed timber with `editable:false`. The same timber is selectable in `cabinet-editor`. Inspecting by ID reports editability across the entire library.

`changes` reports the authored differences from that host’s defaults. A preset item’s own `changes` preserves its literal writes, including resets that already match defaults. The returned `diff` also shows effective changes from inheritance and, on instrument and station designs, their source changes. The host `cabinet` mounts the shared gauge. `cabinet-editor` opens the original cabinet.

```js
const {execute} = require('./composer/operations.cjs')
const find = library => execute('catalog', {library})
const [lamp] = find({kind:'component', q:'signal lamp'}).items
const result = find({id:lamp.id, design:{preset:'preset.ruby', changes:{'lamp.power':0.4}}})
const spec = execute('lock', {spec:result.spec, locks:['lamp.lens']})
console.log(result.changes, result.diff.effective, execute('link', {spec}).url)
```

Use the same parameters for the MCP `catalog` tool or send `{"method":"catalog","params":{"library":{"q":"lamp"}}}` to `POST /api/studio`. On portable copies, look for the `library` key under `methods.catalog.params` in CLI help. A value of `false` means the parameter is optional. Copies without the library omit the key and their CLI returns `UNKNOWN_FIELD` at `/library` if asked for it.

An item with no selectable host, such as `material.face`, returns `NOT_EDITABLE` at `/library/id` on a design request. Choosing an unavailable host for an otherwise selectable item, such as `material.wood` on `station`, returns `INVALID_VALUE` at `/library/design/host` with the allowed hosts. An unknown ID returns `UNKNOWN_ID` and an incompatible preset returns `INCOMPATIBLE_PRESET`. A failed edit returns no partial design. Continue on an existing document with `patch` to respect its locks.

## Inspect the observatory

The [Star Glass room](../scenes/index.html) has a fixed camera. Use [Mood](../scenes/README.md#agent-handoff) to set an exact time and lamp state. Use [the object register](../scenes/inventory/AGENTS-API.md) to find a particular object or part, its role, the verified level of detail and any remaining gap.

~~~json
{"method":"catalog","params":{"model":"nocturne.room@1","objects":{"minImportance":4,"underTarget":true}}}
~~~

## Reusable scene placement

Use `nocturne.placement@1` to fit a complete instrument to one support. The saved `design` retains its model, inputs, seed, camera and locks. Each placement adds a support, a fitted transform, a scene camera and a light. The editor, CLI, HTTP and MCP use this same record.

| Design | Support | Camera | Light |
| --- | --- | --- | --- |
| Station 3A | [`bench`](index.html?place=station&support=bench) or [`rail`](index.html?place=station&support=rail&light=platform) | `front`, `raised` | `design`, `parlour`, `platform` |
| Wrist cuff | [`bench`](index.html?place=cuff&support=bench) | `high`, `low` | `left`, `right` |

Run this example in PowerShell from `desk/materials/studio`. Replace the first file with a saved instrument to discover its choices. Use new output filenames each time. In Windows PowerShell 5.1, set both pipeline encodings to UTF-8 before passing non-ASCII labels to or from Node.

~~~powershell
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
node composer/cli.cjs catalog --design library/scenes/examples/cuff.json
node composer/cli.cjs new --design library/scenes/examples/cuff.json --out cuff-oak.json
'{"camera":"low","light":"right"}' | node composer/cli.cjs patch cuff-oak.json - --out cuff-low.json
node composer/cli.cjs diff cuff-oak.json cuff-low.json
node composer/cli.cjs link cuff-low.json
node composer/cli.cjs render cuff-low.json --out cuff-low.webp
~~~

For Node, run from the same directory. Send the same method names and parameter objects over HTTP or MCP.

~~~js
const {execute, placementModel: model} = require('./composer/operations.cjs')
const choices = execute('catalog', {model}).choices
const oak = execute('new', {model, example:'station', values:{support:'bench'}})
const rail = execute('patch', {spec:oak, changes:{support:'rail', lateralMm:0}})
const frame = execute('resolve', {spec:rail})
const comparison = execute('diff', {a:oak, b:rail})
~~~

Pass `{model, design}` to `catalog` to filter by the saved design. In `new`, supply either `design` or `example`. Patch `lateralMm` in 1 mm steps from −8 to +8 on the bench. Set it to zero when moving a shifted panel to the fixed brackets. Patching the camera alone preserves the support and lighting.

Check `oak.design.locks` before combining placement and instrument edits. The Station example locks all 22 design fields outside `environment.id`, `light.*` and `medium.*`. Writing `gauge.reading` rejects the whole patch with `LOCKED` at `/design/values/gauge.reading`. For an editable reading, supply your own unlocked panel or use `example:'cuff'`. The cuff example locks `materials.alloy`, `materials.leather` and `gauge.alloy`.

`resolve` returns the fitted transform, camera and lighting plans, original assembly and matching preview path, if any. Only Station with `light:'design'` uses the embedded lighting. Named Station presets and both cuff lights supply their own settings. `diff` separates placement and design changes.

Save the JSON and render a separate 3∶2 WebP. Choose `width` of 720, 900, 1200 or 1536 pixels in the render options. A matching `preview` can use a bundled frame. New settings and `final` quality require the [local renderer](../composer/RENDERER.md). For an instrument recipe, sweep or ZIP export, use the embedded `design`. See the [JavaScript contract](placement/README.md) for validation, defaults and links.

## First replay

```powershell
'{"model":"nocturne.scene@1"}' | node composer/cli.cjs describe -
node composer/cli.cjs resolve library/scenes/examples/cuff.json
node composer/cli.cjs link library/scenes/examples/control.json
```

The [cuff](scenes/examples/cuff.json), [control](scenes/examples/control.json) and [cabinet](scenes/examples/cabinet.json) examples carry the same 65% reading and locked brass and leather. Use a single patch to move the instrument from the cuff to a cabinet and face the camera forward.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
'{"scene.host":"cabinet","scene.yawDeg":0,"scene.tiltDeg":0}' |
  node composer/cli.cjs patch library/scenes/examples/cuff.json - |
  Set-Content -Encoding utf8 mounted.json
node composer/cli.cjs diff library/scenes/examples/cuff.json mounted.json
node composer/cli.cjs link mounted.json
```

Changing only `scene.host` preserves the view and angles. The `control`, `cuff` and `cabinet` recipes do just that. The `small-control`, `layered-cuff` and `cabinet-dial` recipes also set construction and engraving, reset `scene.view` to `full` and write the host’s default yaw and tilt. These are 10° and −18° on the cuff and 0° and 0° on the other hosts.

## Compare two settings in Node

The shared dispatcher accepts an operation and one object. All keys in `values` and `changes` use the flat dotted names in the catalog.

```js
const {execute} = require('./composer/operations.cjs')
const model = 'nocturne.scene@1'
const spec = require('./library/scenes/examples/cuff.json')
const windowLight = execute('recipe', {spec, id:'parlour'})
const backlight = execute('recipe', {spec, id:'platform'})
const delta = execute('diff', {a:windowLight, b:backlight})
console.log(delta.effective)
console.log(execute('resolve', {spec:backlight}).environment)
console.log(execute('link', {spec:backlight}).url)
```

Both scenes keep the supplied host, camera, lettering, wear and reading. The environment result gives the rig version, reference ID and seven resolved settings. Overrides for individual light and medium fields survive a rig switch. Apply `rig-defaults` first to restore inheritance for all seven.

## Find and try the seven reference recipes

Use `references` with `model` set to `nocturne.scene@1` or `nocturne.station@1` for the seven [recipe comparisons](references.html) and their recipe IDs. Each `file` names a bundled cuff or signal panel WebP relative to Studio. Omitting `model` selects the cabinet and returns the cuff images without recipe IDs. The next two examples reuse `execute` and `model` from the preceding example.

```js
const startPoint = execute('new', {model})
for (const ref of execute('references', {model})) {
  const [id] = ref.recipes
  const preset = execute('recipe', {model, id})
  const trial = execute('recipe', {spec:startPoint, id})
  const diff = execute('diff', {a:startPoint, b:trial})
  console.log(ref.file, preset.name, preset.changes, diff.effective)
}
```

| Recipe ID | Instrument changes | Lighting behavior |
| --- | --- | --- |
| `skybridges` | High, broad light through haze | Bench with a 170 mm source, 5,300 K and 0.18 density |
| `lenses` | Dial close-up, solid plates, dense engraving, local brass and print shading | Restore bench defaults |
| `terminal` | Copper numbered dial, sparse engraving, physical shading and the label “3A” | Restore bench defaults |
| `platform` | Warm backlight through steam | Switch to platform and keep manual overrides |
| `parlour` | Broad cool window light | Switch to parlour and keep manual overrides |
| `canal` | Numbered scale, dense engraving, no caption and physical shading | Bench with a low right key, 3,100 K and 0.08 density |
| `watches` | Remount the instrument on the cuff (Station keeps its panel), set the full view at −15° yaw and 18° tilt, expose the movement and use sparse engraving, a nickel case, brass fittings and worn oxblood leather | Restore bench defaults |

The five bench studies write all seven lighting and medium fields. `skybridges` and `canal` set numbers. The other three restore inheritance with nulls. The two dedicated rig switches write only `environment.id`. Every recipe leaves the reading alone. A direct write to any locked field blocks the whole patch, including an explicit reset to a default that is already in place.

The `reference` field on a recipe is its stable study ID. A resolved environment reports a reference only for the `parlour` or `platform` rig. The five bench studies therefore have a null environment reference. Save the recipe ID alongside the design if you need to repeat the same edits later.

## Reproduce the comparison

To reproduce the control study, use the base values, locks and axis order supplied by `describe`.

```js
const {matrix} = execute('describe', {model})
const start = execute('new', {model, values:matrix.values, locks:matrix.locks})
const cases = execute('sweep', {spec:start, axes:matrix.axes})
const id = row => matrix.axes.map(key => row.values[key]).join('-')
console.log(cases.length, id(cases[0]), id(cases.at(-1)))
```

The 20 cases run from `1-sparse-physical` to `5-dense-print`. A sweep returns documents. Rendering is a separate choice. For a smaller comparison use an object such as `{"gauge.reading":[0,65,100],"gauge.ornament":["dense","sparse"]}`. A sweep visits fields in catalog order and keeps the order of explicitly listed values. Duplicate values, empty axes, locked changes and products above 64 are rejected.

## Command reference

A question mark marks an optional parameter. `spec`, `a` and `b` are complete saved documents. The CLI accepts inline JSON, a filename or `-` for standard input. Commands on a single design also accept a bare specification. Its two-argument forms are `patch SPEC CHANGES`, `lock SPEC LOCKS`, `sweep SPEC AXES`, `diff A B`, `render SPEC OPTIONS` and `export SPEC OPTIONS`.

| Command | Parameters | Result |
| --- | --- | --- |
| `describe` | `model?` and at most one of `path`, `component`, `asset` | Model and command index, field samples, component definition or material record. |
| `catalog` | `model?`, `library?`, `concepts?`, `design?`, `objects?` | Model catalog. Pass `library` or `concepts` alone for a cross-model search. Use `design` with the placement model and `objects` with the room model. |
| `schema` | `model?` | JSON Schema for complete specifications. |
| `references` | `model?` | Seven Studio-relative WebP paths. Instrument and Station include recipe IDs. The cabinet default returns cuff images without recipe IDs. |
| `new` | `model?`, `values?`, `locks?`, `design?`, `example?` | New document using explicit inputs and defaults. Placements require exactly one of `design` or `example` and take locks from the design. |
| `validate` | `spec` | Validated document in canonical order, including checks across the graph and settings. |
| `resolve` | `spec` | Authored specification, effective values, sources, instances, materials, environment, mechanism, camera, output and seed. |
| `patch` | Either `spec` or `model`, plus `changes` | Atomic change to a saved document or to the selected model’s defaults. |
| `lock` | `spec`, `locks` | Entire lock list replaced. An empty array removes locks. |
| `sweep` | `spec`, `axes` | Ordered variants from field names or arrays of explicit choices. |
| `diff` | `a`, `b` | Changes in authored values, locks, effective values and sources. Both documents need the same model. |
| `recipe` | `model?`, either `id` or `name` and `changes`, plus `spec?` | Named recipe. With a target spec, returns the edited document. |
| `link` | `spec` | Editor file URL that includes the full scene and locks. |
| `render` | `spec`, `options?` | One WebP image job. |
| `export` | `spec`, `options?` | One ZIP job for the requested views. |
| `status` | `id` | Job progress, receipt or error. |
| `cancel` | `id` | Cancel a queued or running job. |

`describe` with `component:"gauge"` includes attachment frames, slots, parts and joints. An asset such as `brass` exposes its inputs and limitations. Only records marked `selectable` supply executable changes. Looking up a recipe preview leaves the scene unchanged.

A locked write fails even when the value is unchanged. For example, a locked, inherited `gauge.alloy` prevents `materials.alloy` from changing the gauge to copper. The error reports `LOCKED` at `/values/gauge.alloy`. A local override can instead be authored before locking the gauge. Use `null` to resume inheritance after unlocking. No edits from a failing patch take effect.

## Jobs and transports

For the instrument, choose `quality` of `preview` or `final` and a width of 96, 720, 900, 1,200, 1,600 or 2,320 px. Height is half the width. Preview defaults to 900 × 450 px. Final defaults to the saved output size. The 96 × 48 control is reduced from a 900 px source at the selected quality. An export also accepts a nonempty `views` array drawn from `full`, `gauge` and `movement`. A lock on `scene.view` blocks additional views.

```powershell
'{"width":96}' |
  node composer/cli.cjs render library/scenes/examples/control.json - --out control.webp
'{"views":["full","gauge","movement"]}' |
  node composer/cli.cjs export library/scenes/examples/cuff.json - --out cuff.zip
```

CLI jobs wait for completion. Use `--job-id` for an initial ID on standard error. The optional final `--out FILE` copies the result to a new file and preserves existing files. Success is JSON on standard output. Failures are JSON on standard error.

**HTTP** uses the loopback service started with `node composer/cli.cjs serve --port 0`. Use the printed origin to POST JSON to `/api/studio` with `Content-Type: application/json`. For example, send `{"method":"new","params":{"model":"nocturne.scene@1","values":{"scene.host":"control"}}}`. The response wraps the output in `result` or the issue in `error`.

**MCP** uses the stdio command `node` with the absolute path printed by `node -p "require.resolve('./composer/mcp.mjs')"`. Pass the same parameter objects as tool arguments. The server returns JSON text and structured content. Array results use `specs` for sweeps and `references` for recipe previews. Tool failures, including rejected argument objects, set `isError` and return `structuredContent.error` with `code`, `path`, `message` and optional `allowed` values. The JSON text carries the same error. Handle protocol errors such as an unknown tool separately.

Send a single argument object with distinct property names. The MCP SDK parses the message before the tool can inspect it. Use the CLI or HTTP endpoint to validate the original JSON bytes, including duplicate names.

The Node dispatcher, HTTP and MCP return job IDs immediately. Poll `status` with the ID until `complete`, `failed` or `canceled`. Keep the initiating process open until the job finishes. The receipt includes byte count and SHA-256. A cached receipt can be checked against the exact image bytes. Rendering again on another device or software build can change pixels.

## Verify the handoff

The ZIP begins with `design.json` and `recipe.json`. It includes a WebP for each requested view, a manifest and replay instructions. Import the ZIP in the editor to recover the complete scene. To transfer finishes, extract `recipe.json` into the Studio directory and run this Node example. The file’s `id` identifies the saved recipe. Omit it when applying `name` and `changes` to a target of the same model. A locked write rejects the whole recipe.

```js
const {execute} = require('./composer/operations.cjs')
const {model, name, changes} = require('./recipe.json')
const spec = execute('new', {model, values:{'gauge.reading':40}})
const finished = execute('recipe', {spec, model, name, changes})
console.log(finished.values)
```

```powershell
node composer/verify.cjs cuff.zip
node --test library/qa/contract.test.cjs composer/qa/scene-interfaces.test.cjs composer/qa/scene-portable.test.cjs
```

The verifier checks the archive in memory. Compare its SHA-256 and manifest key with the export receipt. Its `local` report lists changed or absent code, maps or renderer inputs separately. The tests exercise all three documents, the 20-case comparison, rejection of invalid graphs and locked changes, a 96 × 48 control and the three-view ZIP. The transport tests use a temporary loopback server. A portable-copy test repeats the control export without private maps or a local Blender runtime.
