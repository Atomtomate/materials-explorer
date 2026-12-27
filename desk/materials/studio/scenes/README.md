# Scenes · The Star Glass

[Open the room](index.html) · [Dawn and midnight](index.html#time=00:00&ref=06:15,auto) · [The painting at dawn](index.html#time=06:15&ref=06:15,auto&match=paintings) · [The first model](index.html#time=00:00&ref=00:00,auto&match=frames) · [Only the lamp](index.html#time=00:00&ref=00:00,off&view=atlas) · [The last sun](index.html#time=19:15&lamp=off&ref=18:30,off&view=glass&cut=33) · [Explorer](../../../../index.html)

How does a room feel different at another hour when the objects stay exactly where they are? This study takes the desk, brass press, star glass, atlas and ringed planet from the two Constellate paintings and builds them again in 3D. The clock relights a single 3D room. A perspective camera looks across the desk. Glass, Window and Atlas crop the same image.

## Try it

1. Drag the clock between **First light** and **Midnight**. Try **Play** to step through the 18 observations. The slider follows those observations, which are closer together around dawn and dusk.
2. Choose **Compare**. A on the left stays fixed. The controls adjust B. Drag the divider or focus it and use the arrow keys. The A menu can hold any of the 36 images. **Swap** brings A into the controls.
3. Choose **Isolate the lamp**. At the same hour, compare the light falling on the paper and the reflection on the brass. **Inspect light** shows five matching samples from both images. Without a comparison it shows the other lamp state automatically.
4. Save the settings with **Save design**. Use **Save full image** for the current room. When browsing the source directly from disk, **Open full image** lets you save from a new tab. **Copy study view** keeps the crop and divider in a local address. **Copy agent request** copies a Studio request for the current design or pair. A local address only works where those files exist.

Select **Painting** to put an illustration in similar light on the left. The gallery below the clock pairs the three pictures with first light, afterglow and midnight. Dawn and midnight are the original illustrations. Afterglow is a later concept study. Drag the divider to either edge to study a whole image. **First model** follows the current time and lamp on both sides. **Swap** applies when comparing two lighting states of the new room.

The images and controls work directly from disk. No renderer is needed to explore them. Escape closes a dialog, leaves the expanded view, pauses playback or ends a comparison.

**Objects** opens the [scene inventory](inventory/index.html) with the same time, lamp and locks. Use **Mood** to return to the comparison. The [object studies](../workstreams/OBSERVATORY.md) compare changes to the armillary instrument, lamp and atlas in their own version of the control room. The expressive room uses the lamp and atlas builders as recorded at staging time. Its crystal, press, paper feed, sky and lighting are specific to this composition. Later object edits cannot move anything in an already rendered day.

## What Mood owns

One version of the room holds the furniture, camera, lens, surface maps, seed and exposure fixed. Mood supplies the light at an authored time. The relative sizes of the sun and planet and the timing of the sky are fictional. There is no system clock, calendar, latitude, weather input or exposure compensation.

| Saved field | Choices | Default | Effect |
| --- | --- | --- | --- |
| `mood.time` | 18 exact local times in HH:MM | `06:15` | Sun bearing, elevation, intensity and temperature, the sky and its return light, shelf lights and the automatic lamp |
| `mood.lamp` | `auto`, `on`, `off` | `auto` | Auto switches off at 06:15 and on at 19:15. A manual setting holds across the whole day. |

A lock protects the authored control and its effective state. With Auto locked at midnight, the clock can move to 05:45. A move to noon would switch off the lamp and is rejected. To hold the lamp on throughout the day, choose On and then lock it. Changing a lock never changes the lighting. Loading another document opens that document with its own locks.

The [room model](model.js) defines the clock once for the viewer, CLI and renderer. One saved design looks like this.

```json
{
  "model": "nocturne.room@1",
  "scene": "nocturne.star-glass@1",
  "mood": { "time": "00:00", "lamp": "auto" },
  "locks": ["mood.time"]
}
```

Open [First light](examples/first-light.json) or [Midnight](examples/midnight.json) from the viewer to try the automatic schedule. The [lamp off](examples/lamp-off.json) and [lamp on](examples/lamp-on.json) designs lock the same hour. They differ in one setting.

The room is separate from the [instrument assembly](../library/scenes/engine.js) and its [fitted placements](../library/placement/README.md). Their saved versions are unchanged. This first study has no prop editor or interchangeable rooms. If the scene grows, keep the fixed subject separate from the settings that relight it. A new light control should have a matched comparison that moves only that control.

## Agent handoff

For a design brief, first consult the [Concepts library](../concepts/README.md) with the desired visual effect. For this room use the existing Studio commands over the CLI, MCP or local Studio HTTP interface. `describe` lists the optional `roomModel`. Supply `{"model":"nocturne.room@1"}` to `catalog` for the supported hours, switches and examples. The catalog of assemblies remains independent.

Run these examples from `desk/materials/studio`. In PowerShell, each command below is a single line. Choose new filenames when saving.

```powershell
node composer/cli.cjs new '{"model":"nocturne.room@1"}' --out first-light.json
node composer/cli.cjs patch first-light.json '{"mood.time":"00:00"}' --out midnight.json
node composer/cli.cjs lock midnight.json '["mood.time"]' --out fixed-night.json
node composer/cli.cjs patch fixed-night.json '{"mood.lamp":"off"}' --out lamp-off.json
node composer/cli.cjs resolve midnight.json
node composer/cli.cjs diff lamp-off.json fixed-night.json
node composer/cli.cjs link first-light.json
```

The result of `resolve` gives the original light rig, effective lamp and source, the frame path relative to Studio and five image readings. The additional `atelier` field identifies the displayed interpretation by its geometry and WebP hashes. Read `atelier.preview` and `atelier.relativeLuminancePercent` for the expressive room. The top-level `preview` and `relativeLuminancePercent` stay tied to the first model. A separate `revised` field, when installed, belongs to the object register. `diff` returns the changed values, lights, locks and frame paths with a local comparison URL. It uses A as a visual reference and keeps B's locks. `schema`, `validate` and `sweep` also work. A sweep of the two axes produces 54 designs sharing 36 rendered states. Invalid edits and protected changes are rejected as a unit. The room does not enqueue jobs on the placement or cabinet renderer.

## How to read the light

The window, star glass, brass collar, walnut and atlas each use a fixed **96 × 48 px** patch. Their image brightness is the mean of `100 × (0.2126 R + 0.7152 G + 0.0722 B)` after decoding each sRGB channel to linear light. The [sampler](trial/sample.cjs) reads the actual WebP displayed in the study, after colour management, optical bloom and compression. The values describe relative luminance in the image. They cannot tell you the illuminance at a physical desk. Small changes in a dark patch can come from sampling and compression.

The [print index](atelier/index.json) and the [first model’s index](frames/index.json) record the renderer, common geometry, camera and support checks, source fingerprints and each frame’s design and hashes. Each set has 36 full-room WebPs at 1664 × 936. The same patches can contain different objects across versions. With a concept painting pinned, Inspect light shows the current 3D room with the lamp both ways, since measurements at the same coordinates on the illustration would be misleading.

## A brief reflection at sunset

Choose **Follow a reflection**. At 18:30 there are two white stars. At 19:15 the broad, flat face of the glass reflects a small amber sun above them. The reading lamp is off in both frames. Move ahead one step to 19:45 and the reflection disappears. The [optical check](qa/atelier.test.cjs) uses the camera, the measured centre of the crystal and the sun direction to predict where the highlight should fall. It verifies both lamp settings in the displayed images.

## How the new room is made

The original paintings suggest a place that someone uses. The reading glass is tipped on its rim beside an open book. A short breath of steam escapes alongside the newly printed star chart. Worn gold and chipped enamel catch the sun at different angles. A folded throw, the lit bed alcove, a plant trailing over the shelves and a much smaller observatory across the clouds add a second and third distance to the view.

The [staging script](trial/atelier.py) builds this room in millimetres. Each observation reopens a packed, unlit scene, then changes the light rig and evaluates the sky and reflected colour. The [surface shaders](trial/pigment.py) add chips, a spectrum on curved paper, illuminated dust under the lamp and dappled colour on wood and stone. The sky is procedural. The distant planet, its rings, the clouds and the outpost are on a backdrop designed for this camera. Its light is art directed.

Cycles renders a separate physical image for every hour and switch position. The [brush renderer](trial/brush.cjs) uses depth and world-space normals from the fixed camera to guide tapered strokes. It preserves the atlas engraving with a finer brush. The strokes use the same seeds throughout the day. The comparison art is never sampled by these stages. The browser displays the finished observations. It performs no 3D rendering or interpolation between the paintings.

## Rebuild the first model

Use the [source setup](../../../../docs/development.md) with the Studio Node dependencies, Python 3.13, NumPy and Blender Python 5.2. The reference build used Blender 5.2.6 LTS. Select the Python executable using `NOCTURNE_PYTHON` if needed. Run from `desk/materials/studio`. The rendering scripts and tests are source tools. They are excluded from desktop packages.

```sh
node composer/prepare.cjs
node scenes/cli.cjs list
node scenes/cli.cjs new 06:15 | node scenes/cli.cjs check -
node scenes/cli.cjs new 00:00 | node scenes/cli.cjs render - --draft --blend
node scenes/cli.cjs replay .work/star-glass/studies/draft/0000-on.json --check
node scenes/cli.cjs replay .work/star-glass/studies/draft/0000-on.json --blend
```

- **Check** rebuilds the meshes and verifies the supports and projection without rendering. The contact test covers the press foot, both atlas boards, lamp, saucer and magnifier on the walnut top. It also checks clearance between the circular feet of the lamp and saucer. This is a bounded contact test.
- **Render** builds one image and a local reproduction report under `.work/star-glass/studies`. Draft uses 960 × 540 and 10 samples per pixel. Final uses 1664 × 936 and 28 samples. Both keep the same exposure and AgX look.
- **Replay** verifies the input fingerprint and resolved light rig, rebuilds the room and compares the fixed evidence. A full replay also compares decoded RGB and reports any difference. Use the same binary, backend, device and prepared maps for exact comparisons.
- **--blend** packs four stock maps and the high dynamic range sky in a portable Blender file. Reopening checks the sky, geometry and external dependencies. A separate render from the packed file can differ slightly at channel rounding boundaries. Manual Blender edits stay in that file.

To regenerate the first model, run `node scenes/cli.cjs bake` and then `node scenes/cli.cjs pack`. Bake resumes verified frames in a private working folder. Pack verifies the complete set before replacing the bundled previews, samples and index. These are native renders. No source painting, AI model or remote image service is needed to reproduce them.

## Rebuild the expressive room

The atlas additionally uses Pillow and the project’s Cinzel typeface. Use the same Studio setup as above. The default cache is `.work/star-glass`. Set `STAR_GLASS_CACHE` to a local working directory to place the packed room, proofs and offline build on another drive. Choose a fresh name when changing the model or light shaders. This example uses `north`. New sets prefer a GPU and fall back to CPU when no active card is found. Check `node composer/cycles.cjs` first. Use `--device GPU` to require acceleration or `--device CPU` for a CPU control. A resumed set keeps the backend from its first exposure. See [render device](../composer/RENDERER.md#render-device) for the other overrides and the study launcher.

```sh
node scenes/trial/stage.cjs freeze north
node scenes/trial/stage.cjs inspect north
node scenes/trial/atelier.cjs north scenes/examples/first-light.json --draft
node scenes/trial/prints.cjs bake north --masters --limit 3
node scenes/qa/plates.cjs --proof north
node scenes/qa/plates.cjs --process north
node scenes/trial/prints.cjs bake north --masters
node scenes/trial/prints.cjs pack north --masters
node scenes/trial/prints.cjs check
node scenes/qa/packed.cjs --atelier north
```

- **Freeze** saves `prints/north/Room.blend`, packs the maps, reopens it and verifies its geometry. Freeze copies the two object builders and the engraving font before invoking Blender. It verifies those copies and the common sources before and after the build. A saved stage continues to use its original lamp and atlas if the independent studies change.
- **Proof** accepts a saved design. An equivalent automatic or manual setting reuses the same physical frame. The first-light render provides the depth and normal guide. A single proof of another hour builds that guide first if needed.
- **Bake** starts with dawn, midnight and the lamp-off control. `--limit` counts from the beginning of that sequence. Omit it to resume the complete day. Each job records the room, light sources and checksums. `--masters` also saves two editable lit Blender files before the brush pass. Opening one in Blender shows the 3D scene, and rendering it gives the underlying Cycles picture.
- **Review** the two anchor views before rendering the other hours. `--proof north` compares the original paintings, the first model and the new prints. `--process north` shows the Cycles image directly above the finished print. Both sheets are in `prints/north/screens` in the cache. With `bake north --masters --limit 19`, the complete automatic day and a second midnight lighting state are available. At that point run `node scenes/qa/sequence.cjs --proof north` and `node scenes/qa/details.cjs --proof north` to check the day and the three focal objects before finishing all the manual lamp states.
- **Pack** checks every source, light pair, geometry digest, image and measurement before replacing the bundled `atelier` set. A changed brush renderer requires a new print pass. Bake can reuse the physical renders. **Check** verifies the installed set independently of the cache.

When the original two object studies have moved on, a trusted, saved stage keeps the same room available. Keep its matching `Room.blend` and `Room.json` together in a fresh `prints/NAME` directory under the cache. Run `node scenes/trial/stage.cjs inspect NAME` before using the lighting commands. This checks file identity, the common room sources and the lighting code. A mismatched source set should be rebuilt in a new directory. You can also open a lit master directly in Blender without the source tools.

## Verification

```sh
node --test library/qa/observatory.test.cjs composer/qa/observatory-interfaces.test.cjs scenes/qa/atelier.test.cjs
node scenes/qa/frames.cjs
node scenes/qa/sequence.cjs --atelier
node scenes/qa/plates.cjs
node scenes/qa/details.cjs
node scenes/qa/viewer.cjs
node scenes/qa/viewer.cjs --server
node scenes/trial/portable.cjs
node scenes/qa/viewer.cjs --portable
```

The sequence check lays out all 18 automatic observations in one contact sheet under `.work/star-glass/screens`. The [desk check](qa/details.cjs) uses the [same film rectangles](edition/inspection/targets.json) as the object studies for the glass, lamp and open atlas. It keeps the original pixel scale from the viewer. Five lighting states and ten measured patches make it possible to spot a lost edge or a highlight that distracts from the book. This check is separate from the inspection camera’s higher-resolution views.

The optional portable build creates `.work/star-glass/portable/The Star Glass.html` with local fonts, licence notices, both sets of 36 frames and the three comparison paintings. It contains the viewer and omits the independent object and concept libraries. Browser checks use the repository's [headless test helper](../../../../tools/browser.cjs).

With the native bake still available, verify the full PNGs and replay both anchors. The packed-file check reads only the two locally generated copies. The last step renders from each reopened file independently and reports exact equality and maximum channel error.

```sh
node scenes/qa/frames.cjs --native
node scenes/cli.cjs replay .work/star-glass/bake/final/0615-off.json --blend
node scenes/cli.cjs replay .work/star-glass/bake/final/0000-on.json --blend
node scenes/qa/packed.cjs --render
```


## Time Cycles on the same view

The viewer only decodes the rendered WebPs. To compare render devices for the next physical build, time one verified, packed first-light master in a disposable Python process. These examples use the default cache. With `STAR_GLASS_CACHE` set, supply the corresponding path to the master.

```sh
python -B -u -m scenes.qa.devices .work/star-glass/prints/north/final/0615-off.blend CUDA CPU OPTIX CUDA
node scenes/qa/timing.cjs atelier-0615-off-1664-CPU-1 atelier-0615-off-1664-CUDA-0 atelier-0615-off-1664-OPTIX-2 atelier-0615-off-1664-CUDA-3
```

Omit unsupported devices and keep the numeric suffixes in the original run order. The comparison tool takes the CPU file first. One Blender load is shared across the devices. The timer measures the render, CPU denoising, compositing and saving. It excludes preparing the room, the additional brush pass and compressing previews. The report compares RGB results and records device setup and load times separately. Keep one backend and set of sampling controls across a visual comparison. Different devices can produce different pixels at the same seed.
