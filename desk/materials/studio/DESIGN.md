# Nocturne

The [lighting comparison](reflections/index.html) tests the brass under two HDR interiors, the original room and three arrangements with nearby panels. See the [render settings, measurements and limitations](reflections/README.md).

The [contact study](reflections/contact.html) fits the two pulls and nameplate into the walnut front. Compare the same mounting under two light directions, hide the metal to inspect the moving shadow, or remove it to see the seat. The [construction notes](reflections/contact.md) explain how to reuse the fixed, raised and moving parts.

[Cabinet editor](index.html) · [Studio guide](composer/guide.html) · [Studies](studies.html) · [Metal study](index.html#metals) · [Board comparison](index.html#boards) · [Materials catalog](catalog/index.html) · [Desk scale](index.html#scale)

The [music cabinet editor](index.html) has a versioned design specification, shared and per-part finishes, camera controls, mechanical poses and editable lettering. The six lighting setups and fitted joints above remain separate experiments. Their measurements inform the [next placement test](workstreams/README.md#reusing-the-bench). The [setup and reproduction notes](composer/README.md) cover the offline previews, local rendering, export and programmatic tools.

The original [study viewer](studies.html) preserves the tests of one shared room, a real gap under each ornament and materials with a history. Its camera, light and surface settings select rendered plates. The default is **Brass in use**.

For ongoing work, see the [shared roadmap](ROADMAP.md), [integration checkpoints](workstreams/INTEGRATION.md) and [seven editable reference recipes with render previews](library/references.html). The [example gallery](../../../examples/constellate/index.html) links the cabinet, cuff and dial.

## What the tests changed

The earlier workshop showed why the [composed plate](../plate/index.html) works at rest, how [cast relief](../relief/index.html) and [live shading](../light/index.html) improve shadows, and how the silhouette of the [engraved mount](../engraved/index.html) survives reduction. For the new case the [moths](chasing.md), [pulls](hardware.md) and [star glass](dial.md) live in a single model. Press a wing flat or lift the grip to see what the contact shadow contributes. Turn uses thirteen discrete views of the original case. The four light studies use the original stock. They serve as a baseline for later work.

**Metal.** The [independent report](metal-reflections.md) and [clean alloy calculation](reflectance.md) distinguish the reflection of the room from roughness, deposits and wear. Compare clean, handled and stored brass under the same window. Use the darker [photographic trial](catalog/index.html#worked) to judge the loss from putting photographic brightness directly into the metal. The [older green mix](catalog/index.html#patina) fails on the grip. The source photographs remain available for [brass](realbrass.md), [copper and gold](copper-gold.md), and [steel and leather](other-checks.md).

At 560 px, small deposits and broken highlights separate the three surface histories. At 360 px, the bright central rib and the gap under the pull matter more. At 240 px, heavy spotting interferes with the small word on the plaque. Keep a quiet area for the name. The texture round held lighting fixed. The [six-room comparison](reflections/README.md) then tested nearby light and dark surfaces and HDR environments with the same brass finish.

**Timber.** Neither the enlarged smoked mix nor the [procedural walnut](catalog/index.html#cut) matches [photographed black walnut](realwalnut.md) or [Purdue’s five boards on page 4](https://extension.purdue.edu/extmedia/FNR/FNR-278-W.pdf#page=4). The default uses [one continuous photographed tabletop](https://polyhaven.com/a/wood_table_worn) of unspecified species. The stain retains the direction of the pores. A second sample contributes fine abrasion only. Follow the same knot through the three registered strips in the board comparison. All three strips showing mounted drawers use the earlier salt brass for consistency. The [highboy and other veneers](otherwood.md) demonstrate the limits of enlarging a small photographic detail.

The [reuse guide](catalog/README.md) explains the 42 assessments, map channels, licences and repeatable file checks. Appearance is evaluated against photographs at different scales and exposures. The generated hide still exaggerates shine. The historic alloys, surface roughness and actual depths of the cuts are unknown. The knob, glass and enamel are original modeled interpretations.

## Study archive and reproduction

Open studies.html from disk. No server, shaders or remote files are needed in the browser. The module at 1,120 px costs about 358 KiB. Its 2,320 px source view costs about 1.1 MiB. All archived views and comparison plates together use about 32.3 MiB. The reusable source library occupies a separate 208 MiB, plus about 2.2 MiB of thumbnails. These are research costs. The catalog and alternative views can stay outside the working desk.

The scene uses Blender’s Python module 5.2.6 under Python 3.13, Cycles, AgX, local Node and the project’s Sharp and Chrome tools. The PowerShell wrapper uses `$env:NOCTURNE_PYTHON` when set and otherwise finds `python` on PATH. It uses the studio’s local `.work` build folder. New Cycles work uses a detected GPU by default and falls back to CPU if no supported GPU is available. Run `node composer/cycles.cjs` to see the selection. See [render device](composer/RENDERER.md#render-device) for exact replays and overrides. Run the following from the studio directory to regenerate the working stock and new views using the saved catalog.

~~~powershell
node stock.cjs
node brass.cjs
node veneer.cjs
node blend.cjs
node inlay.cjs
node handled.cjs
.\run.ps1 bake.py 'touch,bare,stored' 2320 13
.\run.ps1 bake.py 'rub' 2320 21
.\run.ps1 bake.py 'coupon-touch,coupon-bare,coupon-stored,coupon-rub' 1760 19
node pack.cjs touch bare stored rub coupon-touch coupon-bare coupon-stored coupon-rub
node boards.cjs
node catalog/audit.cjs
~~~

The three arguments after bake.py are a comma-separated view list, pixel width and sample count. Other names are in [pack.cjs](pack.cjs). Run boards.cjs after packing the blend, joiner and burl controls. Each re-render may differ slightly by renderer, device and denoising. The audit deliberately flags changed views for reinspection. The portable maps and photos are already present, and rebuilding the catalog has its own instructions in [the guide](catalog/README.md).

Offline Chrome checks in .work exercise keyboard and pointer controls, routes, map decoding, all review pairs, alternatives and widths from 328 to 3,440 px. The scale test uses both 1× and 2× raster density. These are desktop browser emulations. They do not measure performance on physical Android hardware.
