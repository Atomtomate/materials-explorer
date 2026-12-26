# Reuse the gauge in 3D

Open the [mechanism inspector](index.html), set the reading and choose **Save GLB**. Clear **Include 8-second motion clip** for a still model. The file contains the assembled gauge at its authored setting. A reading lock always produces a still model.

## Export from a script

Run these commands from `desk/materials/studio` with Node. The CLI has no package dependencies.

```powershell
node library/mechanism/export.cjs library/scenes/examples/cuff.json --out gauge.glb
node library/mechanism/export.cjs library/station/examples/green.json --out station-gauge.glb
Get-Content -Raw library/scenes/examples/cuff.json | node library/mechanism/export.cjs - --out still.glb --static
```

Supply a [scene specification](../scenes/CONTRACT.md) by file or on standard input. Choose a new `.glb` filename in an existing directory. Success prints one JSON record with `file`, `bytes`, `sha256`, `component`, `reading` and `animationSeconds`. Errors go to standard error and return a nonzero exit code. The CLI refuses to replace existing files.

```js
const I = require('./library/scenes/engine.js')
const GaugeGLB = require('./library/mechanism/glb.js')
const spec = I.create({'gauge.reading': 35, 'gauge.alloy': 'copper'})
const bytes = GaugeGLB.encode(spec, {animation: false}) // Uint8Array
```

For the same API in a browser, load `../scenes/data.js`, `../scenes/engine.js`, `mesh.js`, `preview.js` and `glb.js` in order. The globals are `Instrument` and `GaugeGLB`. The MIME type is `model/gltf-binary`.

Both the inspector and the CLI accept a [station panel](../station/AGENTS-API.md). They validate the entire assembly and extract just its gauge, including the effective finish and reading lock. A station GLB contains no lamp, panel or light rig. Use the editor’s ZIP export to keep the assembly and rendered images together.

## Placement and motion

The self-contained [glTF 2.0 binary](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) uses metres, +Y up, +Z toward the viewer. Attach the root `nocturne.gauge@1` at its rear mounting point. Each named part has its own local pivot. Node extras retain the source angles in degrees, positions in millimetres and joint identifiers. The inspector camera, exploded spacing, host and lights stay outside the asset.

The optional **Reading sweep** runs from the saved reading down to 0, up to 100 and back in eight seconds. It turns the hand and, at construction level 5, the 30-tooth driver and 20-tooth pinion. For a starting reading of 65, the stops occur at 2.6 and 6.6 seconds. At 25 fps the 201 samples occupy frames 0 through 200. `GaugeGLB.readingAtTime(reading, seconds)` gives the continuous value. Round it to the nearest integer for the scene controls. `GaugeGLB.duration` is 8.

The first sample matches the default pose. Playback is up to the importing application. A player may ignore `extras.autoplay = false`, so use `--static` when motion must be absent.

## Fidelity and checks

The mesh comes from the same evaluated triangles as the inspector. Material extras preserve the stock ID, version, slot and wear. Portable metallic and roughness values approximate the finish, with a lightly transparent crystal. Procedural wear, print effects, refraction and studio lighting remain in the [renderer](../index.html). Printable ASCII captions become geometry. Blank or unsupported captions leave the face clear and retain the original text in root `extras.label` with `labelPresent = false`.

```powershell
node --test library/qa/glb.test.cjs
.\run.ps1 library/qa/test_glb.py
```

The Node checks cover all 20 control cases, binary geometry, animation, browser parity and CLI safety. The second command uses the studio Blender environment to import moving and locked models and compare every keyed pose against the independent Python mechanism.
