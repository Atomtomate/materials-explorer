# Nocturne volume dial · version 1

[Open the study](index.html) · [Design decisions and research](guide.html) · [Input schema](schema.json) · [Catalog](catalog.json) · [Recipe examples](references.json) · [Preview manifest](manifest.json)

This offline study demonstrates programmatic control of one static instrument. It has four independent inputs and 90 baked images. No service, inference step, browser automation, API key or package installation is needed for normal use. Open `index.html` in a desktop browser or run the CLI with Node.js 20 or later from this directory. The CLI and the web page both call [engine.js](engine.js).

## Agent quick start

```powershell
node cli.cjs help
node cli.cjs catalog
node cli.cjs validate examples/locked.json
node cli.cjs patch examples/locked.json examples/window.json | node cli.cjs resolve -
node cli.cjs sweep examples/locked.json examples/vary.json
node cli.cjs link examples/locked.json
node cli.cjs render examples/locked.json dial.webp
```

The example keeps copper and realistic shading locked. The patch changes only the light. The sweep produces all 15 combinations of lighting and construction detail. The link opens the exact saved values and locks on this machine. The browser address represents the initial design. Download the current JSON to save subsequent edits. The render command writes a verified copy of the bundled WebP to a new file and refuses to overwrite an existing one.

For direct programmatic use, require the module from Node. The browser exposes the same API as `window.Nocturne`.

```js
const dial = require('./engine.js')
const base = dial.create({'trim.alloy':'copper','dial.detail':3}, ['trim.alloy','view.style'])
const windowLit = dial.patch(base, {'scene.light':'window'})
console.log(dial.diff(base, windowLit))
console.log(dial.resolve(windowLit).plate)  // plates/physical-copper-window-3.webp
const cases = dial.sweep(base, ['scene.light','dial.detail'])
const links = cases.map(dial.link)
```

## Document contract

```json
{
  "model": "nocturne.volume@1",
  "values": {
    "trim.alloy": "copper",
    "scene.light": "bench",
    "dial.detail": 3,
    "view.style": "physical"
  },
  "locks": ["trim.alloy", "view.style"]
}
```

| Path | Type and allowed values | Scope |
| --- | --- | --- |
| `trim.alloy` | `brass`, `copper`, `nickel` | Satin, polished and darkened decorative trim. Independent fasteners, enamel and leather stay fixed. |
| `scene.light` | `bench`, `window`, `lamp` | Whole scene. Physical rendering switches lights. Illustration switches tint and shading direction. |
| `dial.detail` | Integer 1–5 | Plain face, graduated scale, numbered instrument, engraved side plates, exposed movement. The lettering and assembly follow the level. |
| `view.style` | `physical`, `print` | Lit surfaces or illustrated bands on the same modeled geometry. |

Use `new` or `create()` when defaults are wanted. Validating an existing document requires the complete version, all four values and an explicit locks array. The decoder rejects unknown names, duplicate JSON object keys, duplicate locks, unsupported versions and out-of-range values. There is no automatic conversion from a string to a number. The lock list and keys always use catalog order.

| CLI command | Result |
| --- | --- |
| `catalog`, `schema`, `references` | Available fields, JSON Schema, or seven rendered instrument studies. |
| `new [VALUES [LOCKS]]` | Complete document with versioned defaults and any supplied values. |
| `validate SPEC` | Canonical complete document, or a structured error. |
| `patch SPEC CHANGES` | New document. Any write to a locked field rejects the entire patch, including a write of the existing value. |
| `locks SPEC LOCKS` | Replace the list of protected fields without changing values. An empty list unlocks all. |
| `resolve SPEC` | Stable ID, relative image path, relative link, renderer bindings and 13 design properties with their status. |
| `sweep SPEC AXES` | Every combination across the named, unlocked fields in catalog order. Other values and locks remain unchanged. |
| `diff SPEC OTHER_SPEC` | Changed values and changes to locks. |
| `link SPEC` | A machine-local file URL with the complete configuration in its fragment. |
| `render SPEC OUTPUT.webp` | Verified image bytes at a new path and a JSON receipt with the image ID and SHA-256 digest. |

Each input argument can name a UTF-8 JSON file, supply an inline JSON object or array, or use `-` for stdin once. Changes and initial values are objects keyed by exact paths. Locks and sweep axes are arrays of paths. Run `node cli.cjs help` for the argument list. Stdout carries JSON results. Errors on stderr include a code, path, message and, where useful, allowed values. Exit codes are 0 for success, 2 for invalid input and 1 for I/O or runtime errors. There is no hidden session state. The browser tracks undo, redo and a comparison pin for the current session only.

## Reproducibility boundary

The preview ID joins `view.style`, `trim.alloy`, `scene.light` and `dial.detail` with hyphens, as in `physical-copper-window-3`. The manifest records the model version separately and binds each ID to the SHA-256 digest of its image. Locks constrain future edits and do not affect pixels. The CLI verifies the digest before copying the file. A fresh Blender build can differ across versions or hardware. Archive the manifest and plate set with the contract for exact replay. Publish changed assets under a new model version.

The physical shader uses artist-chosen base colors and roughness values. They are illustrative, without measured reflectance data. Procedural textures vary local roughness around these inputs. The camera, assembly, letterforms and 65% reading are fixed by the model. The exposed wheels are static geometry. No audio or haptics run. The **Recipes** panel previews seven wrist cuff studies. Its [comparison shelf](../library/references.html) shows the starting design and the effect of each recipe. The `references` command reports the same `id`, caption and facet tags. `file` and `stationFile` point to the existing cuff and signal panel WebPs relative to `patterns/`. Browsing these examples leaves the dial unchanged.

## Maintenance and tests

The runtime contract is defined in `engine.js`. `catalog.json`, `schema.json`, the reference index and example inputs are generated by `node source/pack.cjs --contract`. The catalog supplies the Blender builder with its bindings. The original 3D geometry and procedural shaders live in [source/model.py](source/model.py).

```powershell
node qa/contract.cjs
node qa/interactions.cjs
node qa/layout.cjs .work/layout
```

The first test uses Node alone. The other two use Playwright and local Chrome. Set `CHROME_PATH` to an alternative executable path if needed. The layout test captures screenshots in the specified review directory. The repository includes local fonts. The tool works from disk with no web server.

To rebuild the plates, run these commands from this directory with a Python environment containing Blender's `bpy` 5.2.6 module and a Node environment with Sharp 0.35.6. The model uses the installed Georgia font. Set `NOCTURNE_GEORGIA` to the font path on another system. The optional Blender runtime installed for the adjacent studio can be included through `PYTHONPATH` at `../.work/blender`.

```powershell
node source/pack.cjs --contract
python source/model.py .work/frames physical '*' '*' 54321
python source/model.py .work/frames print '*' '*' 54321
node source/pack.cjs .work/frames
node qa/contract.cjs
```

For one plate, use `python source/model.py .work/frames physical copper window 3`. The builder skips existing PNGs. Use an empty frame directory for a fresh run. The packer rebuilds WebPs from newer PNGs and writes a manifest only for a complete set. Keep the approved release separate from experimental rebuilds.
