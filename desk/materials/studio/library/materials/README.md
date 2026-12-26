# Instrument finishes and lighting

[Materials](manifest.json) · [Light recipes](../environments/manifest.json) · [Source catalog](../../catalog/README.md) · [Renderer setup](../../composer/RENDERER.md)

The [scene engine](../scenes/engine.js) resolves shared defaults and per-gauge overrides before rendering. The Python entry points are `stock.build(values)` and `rig.build(values, center, span)`. They consume that flat set of resolved values. Every slot records its ID, material version and style in Blender. The renderer owns the camera, exposure, seed and scene reset.

## Surface scale

Use millimetres in object space and apply mesh scaling before shading. Surface coordinates turn with each part. An XY projection with Z shear follows the sides. The mapping records specify width and height in millimetres, UV offset and the two Z terms. One unit of Z adds those terms to local X and Y before division by width and height. Mirroring avoids a hard seam on long metal and timber pieces. Leather uses one panel with a clamped border.

- **Alloys.** Bare brass begins at the [calculated normal reflectance](../../reflectance.md) of 70/30 brass. The other metals use approximate linear RGB colours. The linear channels of `rub-data.png` supply height, roughness and retained metal. Lower blue values expose deposits. A fine brush pattern and protected recesses break up reflections as wear grows. The host fittings and gauge casting resolve their controls independently. Steel screws keep a fixed burnished finish.
- **Hide.** Only the packed relief, roughness and gold leaf mask of `leatherwork.png` enter the shader. Pigment, pores, folds and the cut edge are rebuilt locally. The cuff samples the interior grain and the cabinet takes the complete tooling field. A change of dye preserves that layout.
- **Wood and ground.** The sRGB table scan and linear response map provide timber grain and coat. The cuff backdrop borrows fine cuts from its height channel. The control and case use a quieter charcoal ground.
- **Presentation.** Print uses local hatching, ink contours and matte pigment on the same parts. The optical sheet transmits straight through to the hand, with reduced frontal reflection and a grazing highlight. Its model omits lens magnification.

The catalog keeps the original rights and review status. Material variants reference their source recipe by ID. The source photographs supply surface detail. Height, roughness, wear distribution and the non-brass colour choices remain artistic estimates.

## Light placement

A full host span is the unit for placement. A close-up moves the camera only. For azimuth `a` and elevation `e` in degrees, the position relative to the centre is the radius times `(cos(a) cos(e), sin(a) cos(e), sin(e))`. The lamp aims at the centre, so +90° elevation faces the dial and a negative elevation backlights it. Source width is in millimetres and height uses the recipe ratio.

The normalized area light uses Blender watts. Multiply the recipe coefficient by the squared radius in millimetres and the key power multiplier. Each fill uses its own coefficient and the shared fill multiplier. That multiplier also scales ambient light. The millimetre convention compensates for Cycles distance falloff and does not predict actual fixture wattage. Colour temperature uses Blender's Kelvin setting. The three recipes share AgX Medium High Contrast at 1.35 EV.

Density zero omits the medium. Above zero a shallow scattering volume covers 0.23 spans of depth. Local density is the normalized setting times the noise and edge masks times 0.42 divided by span. The volume is clear at the dial centre. Only the directly viewed mist is traced to limit CPU cost. Keep the backdrop open to shadow rays so it admits the rear lamp.

## Repeat the swatch proof

Run from `desk/materials/studio` after the renderer setup. On another workstation use the Python command and paths from the [setup guide](../../composer/RENDERER.md).

~~~powershell
node composer/prepare.cjs
.\run.ps1 library/materials/test_stock.py
.\run.ps1 library/materials/swatches.py --full
.\run.ps1 library/materials/swatches.py --compare
node library/materials/pack-swatches.cjs
~~~

`test_stock.py` compares licence and review metadata with the catalog, checks six lamp directions and replays seven locked documents through the scene worker. The swatch script writes PNGs and matching JSON receipts to `.work/stock-rig`. `swatches.png` pairs the same brass medallion and bent leather sample under parlour light on top and platform light below. The camera covers 106 × 53 mm at 800 × 400 px. Each image uses nine samples and seed 23.

The short run renders those pairs, the reversed window, a 26° turn and clear air. `--full` also covers both styles, clean and worn metal, copper with oxblood, and nickel with forest leather. `--compare` rechecks existing frames. It measures the horizontal position of the brightest 6% of the crown and compares local contrast before and after the leather turns. Individual pixels and correlation values can vary across renderers.

The optional packing command after `--full` updates the three WebP sheets used by the editor. Each contains the metal on the left and the leather on the right, under the same bench light.
