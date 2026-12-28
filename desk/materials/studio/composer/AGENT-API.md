# Nocturne cabinet API

For Station 3A on a bench or rail, or a cuff on the bench, see [reusable scene placement](../library/AGENTS-API.md#reusable-scene-placement). A placement wraps an existing design and adds a fitted support, scene camera and light.

For the shared gauge on a control, wrist cuff or cabinet, use the [instrument scene API](../library/AGENTS-API.md). The same CLI, HTTP and MCP commands accept `nocturne.scene@1` for that model. Use `nocturne.cabinet@1` or omit the model on discovery and creation for the original cabinet documented below.

The Materials Explorer uses one versioned specification for the editor, CLI, local HTTP endpoint and MCP tools. A specification carries its own inputs and locks. Every edit returns a new specification.

Use Node.js 22 or newer. Run the examples in `desk/materials/studio/composer`. On a fresh checkout install the locked dependencies with `pnpm install --frozen-lockfile`. The catalog, editor and design operations work without Blender. See [Renderer setup](RENDERER.md) for rendering combinations outside the bundled previews.

## First design

For a visual brief or critique, start with the [Concepts library](../concepts/README.md#design-briefs-over-mcp) even when the designer names no techniques. Try `{"concepts":{"task":"The handles look detached and the shadows are too harsh.","host":"cabinet-editor"}}` with `catalog`. Inspect the proposed controls with `describe` before editing. A saved design can replace the host via `concepts.spec`.

Run `node examples/compare-handles.cjs` for a [complete example](examples/compare-handles.cjs) with bundled previews. It changes both handles to copper, locks the light and adds wear to the left handle. It checks the diff and prints two comparison image URLs, a ZIP URL and an editor link. If the required previews are unavailable, the example stops before requesting a render.

Start with `node cli.cjs describe` for a short index of paths, components, recipes and selectable assets. These PowerShell commands save a cabinet with copper handles, set the left handle to 35 degrees and inspect the effective values. The first line preserves Unicode labels in Windows PowerShell 5.1 pipelines.

```powershell
$OutputEncoding = [Console]::OutputEncoding = [Text.UTF8Encoding]::new($false)
'{"model":"nocturne.cabinet@1","changes":{"materials.hardware.alloy":"copper","handles.left.angleDeg":35}}' |
  node cli.cjs patch - | Set-Content -Encoding utf8 design.json
node cli.cjs validate design.json
node cli.cjs resolve design.json
node cli.cjs link design.json
```

Sweep both fields to compare all twelve lighting and shared alloy combinations offline. The result contains specifications only.

```powershell
'["scene.lighting","materials.hardware.alloy"]' | node cli.cjs sweep design.json -
```

The 35° copper design has no bundled preview. Complete [renderer setup](RENDERER.md) before running either command below. Both need Blender and prepared materials on a fresh checkout.

```powershell
node cli.cjs render design.json --job-id --out cabinet.webp
'{"views":["cabinet","left","dial"]}' | node cli.cjs export design.json - --out cabinet.zip
```

The same operations are available directly from Node.

```js
const {execute} = require('./operations.cjs')
const base = execute('new')
const spec = execute('patch', {
  spec: base,
  changes: {'materials.hardware.alloy':'copper', 'handles.left.alloy':'nickel'}
})
const {values, sources} = execute('resolve', {spec})
console.log(values['handles.right.alloy'], sources['handles.right.alloy'])
// copper materials.hardware.alloy

const locked = execute('lock', {spec, locks:['handles.right.alloy']})
const variants = execute('sweep', {
  spec: locked,
  axes: {'handles.left.angleDeg':[0,35,80], 'scene.lighting':['window','lamp']}
})
console.log(variants.length) // 6
```

## Command reference

For the [observatory](../scenes/README.md#agent-handoff), use `catalog` with `{"model":"nocturne.room@1"}`. The room supplies its own time and reading lamp settings. Use `resolve` for one frame or `diff` to open a pair with a divider. All 36 combinations have offline images. Native room generation is a source tool.

When comparing with the painting, use `resolve.atelier.preview` for the room the Mood viewer shows and `atelier.relativeLuminancePercent` for its five readings. The same fields appear in each item of `diff.frames`. The top-level `preview` and readings remain the first model. A separate `revised` field, when present, belongs to the object register. Compare a pair within one version to isolate a lighting change. All three use the same time and lamp controls.

Use the [object register](../scenes/inventory/AGENTS-API.md) for a study or component. For example, `{"model":"nocturne.room@1","objects":{"id":"atlas","guide":"recipe"}}` gives the open-book construction guide. Choose `"guide":"index"` to find intermediate trials and request a single section only when the design question calls for it.

Each command accepts one JSON parameter object. Keys marked `?` are optional. All field names are flat dotted paths. A complete `spec` has `model`, `values` containing every field, and a `locks` array. The model identifier is `nocturne.cabinet@1`.

| Command | Parameters | Result |
| --- | --- | --- |
| `describe` | `model?`, one optional selector `path`, `component` or `asset` | Short index, field definition and samples, component controls or asset record with map hashes |
| `catalog` | `model?`, `library?`, `concepts?`, `design?`, `objects?` | Model catalog. Pass `library` or `concepts` alone for a cross-model search. Use `design` with the placement model and `objects` with the room model |
| `schema` | `model?` | JSON Schema for complete specifications |
| `references` | `model?` | The cabinet default returns seven wrist-cuff WebPs with Studio-relative paths and no cabinet recipes. Specify the [instrument or station model](../library/AGENTS-API.md#find-and-try-the-seven-reference-recipes) for matching recipe IDs |
| `new` | `model?`, `values?`, `locks?`, `design?`, `example?` | Default specification with supplied values and locks. Placements require exactly one of `design` or `example` and take locks from the design |
| `validate` | `spec` | Validated specification in canonical field order |
| `resolve` | `spec` | Canonical spec, effective values, source paths and camera |
| `patch` | Exactly one of `spec` or `model`, plus `changes` | Atomic edit of the input specification or model defaults |
| `lock` | `spec`, `locks` | Replaces the lock list. An empty array removes all locks |
| `sweep` | `spec`, `axes` | Up to 64 specifications |
| `diff` | `a`, `b` | Deltas for authored values, locks and effective values |
| `recipe` | `model?`, `id` or both `name` and `changes`, plus `spec?` | Named recipe. Supplying a spec returns the edited specification |
| `link` | `spec` | Local editor file URL in `url` |
| `render` | `spec`, `options?` | Single labelled WebP job |
| `export` | `spec`, `options?` | ZIP job containing one or more views |
| `status` | `id` | Job progress and available outputs |
| `cancel` | `id` | Requests cancellation for that job |

The [catalog](catalog.json) gives each field's type, default and allowed options or numeric bounds and step. Use `describe` with `{"asset":"plain"}` to see provenance and map digests. Only records with `selectable: true` supply an executable `changes` object. The asset review status is independent of selectability. Example images provide visual documentation.

Handle metal, wear and roughness inherit the corresponding `materials.hardware.*` value when set to `null`. To restore inheritance, patch that local field back to `null`. A lock blocks writes to its field and edits elsewhere that would change its effective value. A recipe respects the same locks. Labels accept one line of up to 18 Unicode code points. An empty string hides the label.

An `axes` array selects catalog samples, including the current value. An object such as `{"handles.left.wear":[null,0,1],"scene.yawDeg":[-12,12]}` selects explicit values. The engine enumerates fields in catalog order, preserves the order of each explicit list and rejects duplicate or empty lists.

## CLI and transports

Use `node cli.cjs METHOD [PARAMS]` with a JSON filename, an inline JSON object or `-` for standard input. Commands on a single design also accept a bare specification. The short positional forms are `patch SPEC CHANGES`, `lock SPEC LOCKS`, `sweep SPEC AXES`, `diff A B`, `render SPEC [OPTIONS]` and `export SPEC [OPTIONS]`. Standard output contains one JSON result. Errors go to standard error and set a nonzero exit code.

Start the loopback HTTP server with `node cli.cjs serve`. The default port is 47321. Use `--port 0` to request an available port. Send a JSON POST to `/api/studio` on the printed origin with a body such as `{"method":"describe","params":{"component":"dial"}}`. Responses wrap the result in `result`, or an issue in `error`.

For MCP use the stdio command `node` with the absolute path to `mcp.mjs` as its sole argument. Run `node -p "require.resolve('./mcp.mjs')"` to get that path. The server exposes the same commands and accepts the parameter objects directly. It returns JSON text plus `structuredContent`. The two array results use the keys `specs` for sweep and `references` for references.

Send a single argument object with distinct property names. The MCP SDK parses each message before the tool sees it. Repeated keys collapse to the last value and the SDK drops `__proto__`. Use the CLI or HTTP endpoint to check the original JSON bytes for duplicate names.

For a failed tool call, including an argument object rejected by the input schema, check `isError` and read `structuredContent.error`. The JSON text carries the same `code`, `path`, `message` and optional `allowed` values. Handle protocol errors such as an unknown tool separately. For example, changing a shared alloy while its inherited left handle is locked can return

```json
{"error":{"code":"LOCKED","path":"/values/handles.left.alloy","message":"handles.left.alloy is locked and inherits from materials.hardware.alloy."}}
```

## Jobs and packages

Render options accept `quality` (`preview` or `final`) and `width` (720, 900, 1120, 1600 or 2320). The default preview is 900 by 540. The default final is 2320 by 1392. Export also accepts a nonempty `views` array drawn from `cabinet`, `dial`, `left`, `right`, `ornament` and `plaque`. Each view must be unique. Omitting `views` records the current view. With `scene.view` locked, only that view can be exported.

HTTP, MCP and Node return a job immediately. Poll `status` with its `id` until `complete`, `failed` or `canceled`. Running jobs report `stage` and `progress`. Keep the initiating process open until completion. The CLI waits for completion. Pass `--job-id` to print the initial job ID on standard error for use with `status` or `cancel` in another process. Use `--out FILE` to copy a finished WebP or ZIP to a new file. Existing files are preserved.

A completed job reports the local `file`, its file `uri`, byte count and `sha256`. For a render, `url` points to the underlying image without lettering for use in the editor. `labelledUrl` points to the finished image. Both HTTP paths are relative to the local server origin. Processes sharing the same cache can inspect the same jobs.

The ZIP starts with the original `design.json`, followed by `recipe.json` containing all surface fields, labelled images under `views/`, `manifest.json` and reproduction instructions in `README.md`. Import the ZIP or the design JSON in the editor to resume. To apply the material recipe, pass its `name` and `changes` to `recipe` with a target spec.

Archive dates and entry order are fixed. Reproduce the same settings, renderer build, inputs and fonts to compare bytes. The manifest includes render and image digests, material sources, map hashes, label placement and camera values. Latin lettering uses the bundled EB Garamond font. Non-Latin glyphs use system fallback fonts, so results can vary across computers.

## Check a saved ZIP

Run `node verify.cjs cabinet.zip` locally. This optional, read-only command accepts a Nocturne ZIP of up to 100 MiB. It checks stored entries and CRCs, validates the design, material recipe and replay instructions, then checks each WebP’s dimensions, digest and view order. It also checks camera projections, lettering and render keys against the recorded settings and provenance when the required code versions match. The check runs without extraction or rendering.

On success the command prints one JSON receipt with `ok: true`, the ZIP `sha256`, manifest `key`, settings and views. Compare the digest and key to a trusted export receipt to establish that this is the same package. `rawVerified` lists the views whose underlying image digest could be checked against an unlettered view, a matching bundled preview or a verified local cache entry. The ZIP carries the finished images.

The `local` object reports `changed` inputs, `missing` files and `skipped` version-dependent checks separately. Local drift alone leaves the exit code at zero. A malformed archive or failed consistency check returns a nonzero exit code and a JSON error on standard error.

The previous [volume dial](../patterns/README.md) keeps its own `nocturne.volume@1` contract and CLI. Cabinet operations enforce their own model version.
