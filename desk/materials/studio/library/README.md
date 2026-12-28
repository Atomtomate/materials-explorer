# Instrument editor

[Open the editor](index.html) · [Inspect the mechanism](mechanism/index.html) · [Compare designs](comparison.html) · [Recipe shelf](references.html) · [Agent commands](AGENTS-API.md)

One gauge fits a small control, a curved wrist cuff, a music cabinet and a [station signal panel](index.html?host=station). Choose an object above the image. Select a part or inspector tab to edit it directly. The default cuff shows the open movement at 65%.

## Start where you need to work

The [design library](browse.html) is shared by the cabinet and instrument editors. Search by name, ID or control path. Expand a control to inspect its range and inheritance. **Edit this control** takes you to the matching part or inspector tab. Choose an assembly and a preset, then use **Open in editor** for a fresh design or **JSON** for an editable file. **Return to design** restores the original values, locks and selected part or tab. A copied item link excludes that document.

| I want to… | Start here |
| --- | --- |
| Try an existing variant | Find the [signal lamp](browse.html#item=nocturne.lamp@1), select **Ruby signal in polished nickel** and open the editor. Expand **Agent request** to reproduce that selection programmatically. |
| Adjust metal, leather, wear or roughness | Open [Instrument](index.html) and choose **Finish**. The gauge inherits shared metal settings until you override them. |
| Change the signal lamp | Choose [Signal panel](index.html?host=station), then click the lens or select **Signal**. Set its colour and power or give the housing its own alloy, wear and roughness. |
| Direct the main light or change the air | **Light** controls azimuth, elevation, power, source size, temperature, fill and medium density. Choose an environment below the image for a starting rig. |
| See an instrument in a setting | Choose **Place in scene** on a Station panel or wrist cuff, or [open a fitted example](#place-an-instrument). |
| Reduce the detail while keeping the finish | **Detail** separates five construction levels, sparse or dense ornament, and physical or print shading. |
| Turn the hand or inspect the wheels | **Dial** controls the reading and caption. Use **Live mechanism** for interactive 3D, an exploded view and GLB export. |
| Frame the object or isolate the movement | Use the view buttons above the image or **Camera** for numeric angles. |
| Compare one change | **Pin to compare** keeps a baseline while you edit. The [gallery](comparison.html) holds the reading and light fixed for 20 combinations per host. **Return to design** restores your settings. **Open in editor** opens the selected study. |
| Find the earlier cabinet tools | Choose **Cabinet** in the header or open [Edit surfaces](../index.html?panel=surfaces) directly. [Light direction and wear](../../index.html#moving) and [Texture maps](../studies.html#textures) open the earlier studies. |

Use the arrow beside **Objects** to switch between **Instrument** and **Music cabinet**, or open the [gallery](../objects/index.html). Each editor remembers the most recent design within the tab when session storage is available. Explicit links and imported files take priority. Save the JSON for a permanent copy. The instrument scene and the [original cabinet](../composer/README.md) have separate contracts. Choosing the cabinet *host* inside Instrument keeps the gauge scene open.

## Place an instrument

Open [Station on oak](index.html?place=station&support=bench), [Station on the railway](index.html?place=station&support=rail&light=platform) or [cuff on oak](index.html?place=cuff&support=bench). To use your own design, open it in the instrument editor and choose **Place in scene**.

1. Choose a support, camera and light. The bench allows a slide of up to 8 mm either way. The rail fixes the panel to its brackets. For a cuff, use the high view to read the dial and the low view to inspect contact with the wood.
2. Select **Save JSON** to keep both the placement and the instrument. Use **Open** to reload it, **Share** to copy a link, or **Back to instrument** to edit the original with its own camera and locks.
3. Check the preview label. The editor uses a bundled render when the settings match. Other previews show an estimate or a diagram. Use the [local renderer](../composer/RENDERER.md) to generate a new WebP.

The [agent commands](AGENTS-API.md#reusable-scene-placement) use the same file. The [original studies](trial/README.md) explain the fit tests and how to rebuild their comparison images.

## See what one edit changes

Each link opens the editor with the original on the left and the edited design on the right. Small screens stack the two views. The difference list separates direct edits from the settings that inherit them.

| Open a comparison | What to look for |
| --- | --- |
| [Shared brass to copper](index.html?study=shared-alloy) | The panel trim and both housings change. The amber lens stays at 75% power and the hand stays at 65%. |
| [Nickel on the lamp only](index.html?study=lamp-alloy) | The gauge and panel stay copper. Choose **Inherit** next to **Alloy** to reconnect the lamp. |
| [Window light to backlit steam](index.html?study=station-light) | A change of environment updates seven inherited settings. Both mounts, materials, lens, reading and camera stay fixed. |

The [station model](station/AGENTS-API.md) adds five lamp settings to the gauge controls. While switching hosts in this editor, the lamp keeps its local settings and locks. A locked inherited finish can block a return until the shared value matches again. Saving a single-gauge design omits the detached lamp. Save the panel to keep both parts. The 3D inspector and GLB export isolate the gauge.

## Follow one design

1. Open [the worn nickel recipe](references.html?reference=watches). Compare the cuff before and after the edit, then inspect the settings and choose **Apply in editor**. When either view of a custom design is missing, the shelf labels both renders as default examples. The change table still uses your design unless a lock blocks the entire edit.
2. Select **Pin to compare**, change one finish or switch environments, and inspect the differences. A lock protects the authored field and its effective value. If one change would break a lock, the whole edit is rejected.
3. Use **Inspect in 3D** below the image or **Live mechanism** in **Dial** to carry the settings into the [inspector](mechanism/index.html). Drag around the face, click a percentage or type an exact reading. Choose **Orbit** or hold Shift while dragging. The arrow keys move one point, Home and End go to the stops, and Space runs or stops a sweep.
4. Choose **Use in editor** to bring back the reading and construction. Inspection angles, zoom, separation, selection and animation playback leave the saved camera and mechanism pose alone. **Reset** returns to the design that entered the inspector.
5. Choose **Export** in the editor for a saved scene or rendered package. In the inspector, **Save GLB** writes the assembled gauge with named parts and pivots. A reading lock suppresses motion. See [the 3D guide](mechanism/GLB.md) for static export and scripting.

## Offline and rendered views

Opening [index.html](index.html) directly works without a server. The bundled images cover 291 exact instrument configurations. The 172 single-gauge cases include 60 comparison cases and 84 single-field samples for the cuff. The 119 station cases include 20 comparison cases and 99 samples across all 30 controls. Cases overlap when settings produce the same result. Both models include all seven recipe comparisons.

The station’s **Detail** tab varies the construction and ornament of the gauge. **Signal** controls lens colour, power and the lamp housing. The lamp keeps the same geometry across the 20 studies. **Camera** changes the viewing angle. Extreme combinations of tilt and yaw can crop the panel corners.

While a slider or dial moves, or when an exact image is missing, **Live 3D** shows an estimate using the same settings. The editor loads only the geometry needed for the current host. In a pinned comparison, both sides use live shading if either lacks a render. Releasing the control commits one change. The original settings remain intact if a lock blocks the edit. The service replaces the estimate with an exact view once rendered. Without WebGL 2 the editor keeps the controls and any available rendered images. It never silently substitutes a nearby view.

For a new image, [enable local rendering](../../../../docs/getting-started.html#render). To move an offline design into the app, select **Continue with this design** in the rendering settings.

The live editor and inspector use WebGL 2 and compact meshes extracted from the Blender builders. Their lighting, glass, grain, wear and steam are approximations. The cabinet uses simplified ornament and fixed enamel colours. Printable ASCII labels are available as geometry. Other labels stay in the design, with a notice when absent from the model. The inspector can still save a GLB without WebGL 2. Use the Cycles render to judge the finish. Image and ZIP exports always use rendered views.

Preview uses 900 × 450 px and six Cycles samples. Final uses 24 samples, normally 1,200 × 600 px for the physical hosts and 96 × 48 px for the control. A 96 px output is filtered down from a 900 px source. Seed 23, lighting and the selected camera remain explicit. New renderer versions, hardware or settings can change individual pixels.

## Inspect the evidence

| Case | Saved input | Output |
| --- | --- | --- |
| Minimal control | [Control JSON](scenes/examples/control.json) | [96 × 48 render](../../../../output/nocturne/Gauge-control.webp) · [20 at actual size](comparison.html?host=control&size=actual) |
| Wrist cuff | [Cuff JSON](scenes/examples/cuff.json) | [2,320 × 1,160 render](../../../../output/nocturne/Wrist-instrument.webp) · [Export three views](AGENTS-API.md#jobs-and-transports) · [Save a gauge GLB](mechanism/GLB.md) |
| Cabinet | [Cabinet JSON](scenes/examples/cabinet.json) | [1,600 × 800 render](../../../../output/nocturne/Gauge-cabinet.webp) |
| Station panel | [Amber](station/examples/station.json) · [Ruby](station/examples/ruby.json) · [Green](station/examples/green.json) | [2,320 × 1,160 render](../../../../output/nocturne/Station-panel.webp) · [Lens detail](../../../../output/nocturne/Station-lens.webp) · [Export four views](station/AGENTS-API.md#compare-move-and-replay) |
| Recipe studies | [Seven recipe records](../patterns/references.json) | [Compare before and after](references.html) · [Window light and steam](index.html?study=station-light) |

The control, cuff and cabinet share the same 65% reading and locked brass and leather. The station starts at that reading with the finishes unlocked for editing. Construction determines which parts and bindings are visible. The control omits the physical backing. Full streets, vehicles, garments and people remain outside the [current scope](../ROADMAP.md).

## Deterministic use

Start with the [17 agent operations](AGENTS-API.md) and choose the [single-gauge](scenes/CONTRACT.md) or [station](station/AGENTS-API.md) model. Both use the same [gauge](components/README.md), [base stock](materials/README.md) and [light rigs](environments/manifest.json). A caller chooses fields and values. Each model resolves inheritance, validates locks, reports sources and computes diffs for the editor, Node, CLI, HTTP and MCP.

Run in `desk/materials/studio`. These commands inspect a locked example, save an animated model and verify a local ZIP. Choose unused filenames for the exports.

~~~powershell
node composer/cli.cjs resolve library/scenes/examples/cuff.json
node library/mechanism/export.cjs library/scenes/examples/cuff.json --out my-gauge.glb
node composer/cli.cjs export library/scenes/examples/cuff.json --out my-cuff.zip
node composer/verify.cjs my-cuff.zip
~~~

For reproducible checks and rebuilds, see [Studio verification](../composer/README.md#verification), [rendering](../composer/RENDERER.md) and [the integration record](../workstreams/INTEGRATION.md).
