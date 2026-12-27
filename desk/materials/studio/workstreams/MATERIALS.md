# M · Materials and environments

[Roadmap](../ROADMAP.md) · [Integration](INTEGRATION.md)

**Status** Complete

**Owner** Codex · native_placement

**Updated** 2026-12-27

**Blocked by** None

## Work queue

- [x] M0 Audit the [catalog](../catalog/manifest.json), trace brass and leather inputs and review both lighting studies in the [reference shelf](../library/references.html).
- [x] M1 Draft two standalone manifest proposals under the studio directory. Specify brass and leather in `library/materials/manifest.json` and independent lighting recipes in `library/environments/manifest.json`. Give records stable IDs and versions. Declare surface scale, local mapping, channel meanings and colour spaces. Preserve source IDs, licence, review status and limitations for each input.
- [x] M2 Author brass and leather settings and two recipes keyed to reference IDs. Specify numeric light positions, sizes, temperatures, intensities, fill, exposure and medium density with units. Give the parlour a broad cool window on the left and blue wall bounce. Give the platform warm rear light through steam with a dark foreground.
- [x] M3 Render both swatches under both recipes at fixed exposure. Move the light across brass and rotate a curved leather swatch. Save paired views and resolved settings.
- [x] M4 Bind records to C’s named slots. Exercise D’s condition and shading controls separately. Have S replay locked bindings in the 48 px control, cuff and cabinet wherever the slots occur.
- [x] M5 Add the station panel and signal optic. Check lens colour at zero and full power, coloured spill, independent housing overrides and live inspection under all three lighting rigs.
- [x] M6 Index selectable finishes, fixed stock and lighting from the versioned editors. Verify every binding, inherited default and source link in the Design library.
- [x] M7 Build the window workbench and test both lighting settings with the original panel materials.
- [x] M8 Test the cuff on the oak bench under two measured light directions. Hold the finish, camera and placement fixed, record grey-card gains and keep a bare reference for each light.
- [x] M9 Render and verify named bench and rail placements from an editable design. Preserve the subject, camera and locks while varying the supported position, scene camera and light.

## Acceptance

Reflections follow the light. Grain and wear stay attached as the object turns. Changing environments preserves material IDs, versions and locked values.

After the instrument proof, extend coverage to scaled brick and mortar, reflective and refractive liquids, and volumetric steam and clouds.

## Evidence · 2026-12-27

### M9 · Reusable bench and rail placements

The [placement contract](../library/placement/engine.js) keeps the complete instrument and its own camera. The [Blender worker](../library/trial/placement.py) positions the assembly, including Station's lamp spill, under a rigid parent. It compares every evaluated vertex to the original transformed assembly, checks for contact at the support and frames the result with a separate perspective camera.

The three original fits reproduce the published mesh digests, mount locations and contact measurements. Across seven geometry checks the largest measured contact gap was 0.000037 mm against a 0.005 mm tolerance. The whole ±8 mm bench slide leaves at least 14.8 mm for the cuff and 31.3 mm for Station between the instrument and surrounding props, measured conservatively from their bounding boxes. The rail clamps hold Station at zero offset.

| Edited instrument | Placement | Camera and light | Maximum contact gap |
| --- | --- | --- | ---: |
| Cuff · nickel · 35% | Bench at −8 mm | High · calibrated right | 0.000026 mm |
| Station · nickel and ruby · 78% | Bench at +8 mm | Raised · platform | 0.000015 mm |
| Station · nickel and ruby · 35% | Rail | Raised · inherited | 0.000008 mm |

Both raised views use −8° yaw, 5° elevation and a 238 mm span. The bench and rail keep the same framing around the panel. The original front view remains available. All three edited examples preserve the locked alloy, locked reading and close-up gauge camera.

From Studio, run `node --test composer/qa/placement-renderer.test.cjs` to verify [all ten exact previews](../composer/qa/placement-renderer.test.cjs) without Blender. With local rendering enabled, run `node composer/qa/placement-native.cjs --render` for the [geometry and replay checks](../composer/qa/placement-native.cjs), including cancellation and lease recovery. The [renderer](../composer/placement-renderer.cjs) writes 720 × 480 WebP previews, complete placement documents and their measured reports under `.work/placement-m9/` in this test. Omit `--render` for geometry checks alone.

## Evidence · 2026-12-26

### M8 · Measured keys on the oak bench · 2026-12-26

The [cabinet lighting study](../reflections/README.md) matched grey cards before comparing plaque contrast. The [contact test](../reflections/contact.md) compared a moving shadow against exposed wood. For the cuff, the [bench lights](../library/trial/bench_light.py) use the same methods on the [original oak bench](../library/trial/window.py). A 51.5 × 33.5 mm rectangle at 5100 K moves between two positions, both aimed at the cuff mount `[0, −6, 0]` mm. Azimuth runs from −Z toward +X. Elevation stays at 37.934°. The three fills, sky, exposure of +1.35 EV and seed 23 stay fixed.

| Key position in mm | Azimuth | Nominal Y | Key gain | Matched Y | Estimated bounce Y |
| --- | ---: | ---: | ---: | ---: | ---: |
| Left `[−84, 105, −115]` | −36.146° | 0.07073625 | 1 | 0.07073625 | 0.00083672 |
| Right `[84, 105, −115]` | +36.146° | 0.07079535 | 0.99874495 | 0.07073644 | 0.00089777 |

Run `.\run.ps1 -m library.trial.bench_meter` from Studio. The [meter](../library/trial/bench_meter.py) checks all four light rectangles against the room geometry and places a horizontal 32 mm square 18% Lambert card at the mount with the cuff removed. It averages the central 48 × 48 pixels of each 64 × 64 scene-linear EXR at 96 samples without denoising. The muted key gave 0.02370563 Y. Subtract that from both nominal readings, then divide left by right to obtain the right key gain. A separate zero-bounce pass estimates the direct contribution. The difference between the two matched cards was 0.0003% on Blender 5.2.6 LTS, Cycles CPU. The replay tolerance is 0.5%. The saved powers are Blender light settings for a millimetre-scale model.

The six [bench trial](../composer/bench-trial.cjs) drafts from `node composer/bench-trial.cjs --draft` retained the same cuff, contacts, finish and placement. Each camera stayed fixed across lights. The `high-left-bare` and `high-right-bare` images in `.work/bench/draft/` record the exposed oak under the matching lights. The brass highlight changed sides. The pointer remained visible from both views.

The initial wood probes at X ±35, Z 48 mm stayed in shadow under both keys. At X ±55, Z 45 mm, the left and right patches switched from 0.99 and 0.45 of their bare luminance to 0.47 and 0.99. The control at X 83, Z −48 stayed within 2.1% of its bare value. These preliminary measurements use 9 px radius disks in 900 × 600 drafts, mean luminance after decoding sRGB. They helped select the exposed patches for [D8](DIMENSIONS.md).

### M7 · Workbench under both rigs · 2026-12-26

[The workbench](../library/trial/window.py) uses procedural oak, a gridded window, worn plaster, a brass driver, a loose wheel and a magnifier. Both bench contact probes passed within 0.000022 mm. The matched [daylight view](../../../../output/nocturne/scene-trial/native-window.png) and [steam light view](../../../../output/nocturne/scene-trial/native-window-platform.png) retain the original panel bindings, mounts and framing. Compare the enamel, brass highlights and shadow under the tool.

`node composer/scene-trial.cjs window --draft` and a repeat with `--design ../../../output/nocturne/scene-trial/window.json` produced identical RGB values at all 884,736 pixels on this CPU. The 1,152 × 768 draft used 12 samples and seed 23. Raw Blender metadata included a different timestamp and render time. The comparison establishes repeatability in this setup. It makes no claim across hardware or Blender versions.

The audit passed for 42 assessments and 92 unique files. The [reference shelf](../library/references.html) now provides render previews and editable values for seven deterministic recipes.

Nocturne studio lists `service`, `worked` and `skin` as **Project recipe**, **Trial**. Feed the [brass shader](../alloy.py) linear `worked` data from CC0 inputs. Keep lit views for comparison. Heavy wear competes with lettering. Retain the `skin` tooling mask and remove baked highlights from the hide. Its `hide-hub` input is a generated **Project asset**, **Detail only**.

Repeat from `desk/materials/studio/` in PowerShell.

```powershell
node catalog/audit.cjs
```

### 2026-12-26 · M1

[Eighteen material records](../library/materials/manifest.json) and [three environments](../library/environments/manifest.json) use version 1. The source IDs, licences and review labels match the catalog, and `node catalog/audit.cjs` passed again. Checked both lighting recipe IDs and all nine gauge slot types. The metal maps describe inferred wear. Only the clean brass colour comes from the optical calculation.

### 2026-12-26 · M2

[Stock](../library/materials/stock.py) supplies all 15 slots and [the rig](../library/environments/rig.py) reads the three recipes. [Units and commands](../library/materials/README.md) include source mapping, exposure, smoke density and limitations. The cabinet alone uses the full gilded panel. The cuff samples the same hide in an untooled area. The glass is a thin optical model and the steam bank omits indirect scattering.

### 2026-12-26 · M3

`.\run.ps1 library/materials/swatches.py --full` rendered eleven PNGs and matching JSON receipts to `.work/stock-rig`. Reviewed the two-by-two `swatches.png` sheet at fixed 1.35 EV and nine samples. The bright centre of the crown moved from −4.92 mm to +5.26 mm under the reversed key. After a 26° turn, leather detail correlated 0.397 with object coordinates and 0.010 at fixed pixels. Use `--compare` to recheck the frames.

### 2026-12-26 · M4

`.\run.ps1 library/materials/test_stock.py` verified the sources, six exact key directions and seven locked replays through the JS resolver and Blender scene worker. Brass, leather, reading and gauge slot identities survived all three hosts, separate changes of wear and style, and both reference environments. Inspected `.work/stock-rig/proof.png` and `proofMinimal.png` at 96 × 48 px, `cuff3.png`, `parlourCuff3.png`, `platformCuff3.png` and `cabinet2.png`. The hand and stops read at control size. Tiny type still needs a larger view.

### 2026-12-26 · M5

The [station stock](../library/station/stock.py) adds petrol enamel, a warm opal burner and three coloured glass filters from the [supplemental manifest](../library/station/materials.json). The pressed glass reflects the room and transmits the reflector through a mix of direct and refracted paths. Five disk lights approximate spill at the rim. The filter colours and the power curve are artistic approximations. The [live scene](../library/station/live-scene.js) reuses the gauge mesh and moves it to the instrument socket. Its WebGL pass samples the visible reflector behind the glass and estimates spill from the nearest section of the rim.

Run these checks from the studio directory.

```powershell
node library/station/live-scene.test.cjs --webgl
.\run.ps1 -m library.station.test_optic --render
```

Chromium passed all 36 view, lens and power combinations in the scene tests and rendered all three filters at zero, 40% and full power without reuploading geometry. The original viewer replay passed all 101 readings and 96 adjustments across control, cuff and cabinet. Cycles passed nine material checks and six matched views at 504 × 252 pixels. The files are under `.work/stock-rig/signal-{amber,ruby,green}-{0,1}.png`. Each unpowered lens retained its colour. In the annulus from 16.8 to 20.6 mm, the mean red channel rose by 0.040 for amber on the bench and 0.052 for ruby on the platform. The mean green channel rose by 0.033 for green in the parlour. These are linearised output values on a 0–1 scale.

### 2026-12-26 · M6

The [stock index](../library/collection-stock.js) contributes 17 selectable materials, 13 fixed finishes and seven lighting rigs to the [Design library](../library/collection.js). Shared alloys retain each editor’s controls and local exceptions. The original cabinet can change the timber. The gauge cabinet and station use a fixed board. Amber and ruby gemstones have separate entries from the signal filters. Colour chips show the linear base colours converted to sRGB. Lighting, wear and the original cabinet’s finish recipes can change their appearance.

The index links 16 relevant records in the [42-study catalog](../catalog/index.html). It preserves source, licence and review status, including rejected studies that contributed only an abrasion mask. The source studies remain available for inspection.

From the studio directory, `node --test library/qa/collection-stock.test.cjs` passed [seven tests](../library/qa/collection-stock.test.cjs) covering 155 bindings and 53 selectable combinations of item and host. The checks include shared and local settings, locked conflicts, defaults, source links, and identical results in the offline scripts and CommonJS.
