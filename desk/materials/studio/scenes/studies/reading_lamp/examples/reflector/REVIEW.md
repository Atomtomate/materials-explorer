# Continuous brass shade · assembly note

Use `from scenes.studies.reading_lamp.examples.reflector import study` in a fresh Blender room. At the existing lamp call in 03 · Writing table, use `root = study.build(m)`. The defaults are `{"angleDeg":0,"shade":"bell","finish":"brass","reachMm":76}`. A partial override such as `study.build(m, {"angleDeg":-12})` keeps the other defaults. Retain the original `lighting.build(m, job)`. After lighting a posed lamp, call `study.aim_light(root, bpy.context.scene.objects["Reading lamp"])`. Keep the two original materials and the same panel. This package makes no change to the original study, second fitting, room resolver or edition.

## Choice

The selected recipe is [dressed](study.py). The shoulder turns outward above the rail by 1.001 mm and follows a single convex curve. Its shallow bead clears the original star carrier. The golden finish uses distance along the tool path on a gently eccentric pressing. Four shorter polishing fields cross the circular lathe marks at shallow angles. A clamped second sheet, extended holder, projecting 3.81 mm guard and 0.52 mm opal cover keep the light centre over the atlas. A polished outside and stronger inner diffusion recover the edge at small size. The unlit centre looks darker than the previous etched version.

## Controls

| Key | Default | Accepted values | Effect |
| --- | --- | --- | --- |
| `angleDeg` | 0 | −12 through +12 | Turns the head and weight about the clutch. The three beam proofs show both stops and neutral. |
| `reachMm` | 76 | 70 through 82 | Places the centre of the counterweight along its rod independently of tilt. |
| `shade` | `bell` | `bell`, `dome`, `cone` | Selects the former. The continuous convex draw in the comparison is the default bell. |
| `finish` | `brass` | `brass`, `ink`, `jade` | Selects the exterior metal or enamel. The crossed polish applies to brass. |

Both numerical controls accept finite integers and fractions. The [inherited resolver](../../study.py) rejects booleans, unknown keys, invalid types, non-finite numbers and settings outside the stops before creating any objects. The mechanical limit also constrains a joint moved directly in Blender. The two emission controls belong to the room. No historical trial ID is a lamp setting.

## Loaded sources

The default loads `study.py` here and 31 modules in [parts](parts/). The file stems are

`__init__ ablation aperture blank bowl bulb camber cloth dome drawn dressed edge finish glaze hand meridian milk models outer pearl planish polish press scoop sheet source spin study tooling turn turning`

Keep the [23-module second fitting](../fitting/REVIEW.md) with its 4707801d0309 digest and its [first builder](../../study.py) dependencies. The [measured manifest](evidence/sources.json) lists all 61 lamp source paths relative to `reading_lamp`, grouped by origin. Host scene libraries, Blender and NumPy are required in addition. No test script, image or material file is loaded by the lamp. The study keeps alternative trial builders in the imported modules for faithful replay.

- Reflector, including its wrapper — `66f13667ca9c7c3e71dfbd6b2efee2ee586beaa808e9c6bdd84a8f291dbdbd81`
- All three layers of lamp code — `3ad6dbc4623cd983a6a0df3b6bf4511df598aa12e15a68717db8a99666d52869`

The hashes use normalized LF per Python file. Concatenate sorted lines of the file hash, two spaces, path relative to `reading_lamp` and LF. These values describe a fresh import and build. The render logs and [historical trial checks](source.cjs) separately identify the experiment modules by basename.

## Review

[Open the comparison](index.html#test=result&time=dawn&view=part&cut=50) and switch to midnight. The [dawn](evidence/dawn-part-dressed.webp) and [midnight](evidence/night-part-dressed.webp) head plates use the same registered rays as the [previous daylight](../../evidence/fitting/dawn-part-revised.webp) and [previous powered](../../evidence/fitting/night-part-revised.webp) controls. Use the [die isolation](index.html#test=die&time=dawn&view=part&cut=50) to distinguish the shape from finish changes.

The default evaluates to 75 marked parts and 3,177,046 triangles including converted curves. It retains all 72 earlier transforms and slot IDs. Only `shade`, `bulb`, `globe.neck` and `socket.nut` change geometry. The three additions are `globe.envelope`, `globe.keeper` and `shade.liner`. The foot to saucer gap is 22.77 mm. At zero the shade and bulb origins remain (440, 230, −70) and (435, 233, −67) mm. The minimum measured clearance between the cover and panel plane is 2.319 mm.

This models the lamp's appearance, seating and beam in the existing room. The area source supplies task light separately from the visible emitter. The finish uses a procedural metal and coating, the opal uses scattering interfaces, and the optical and mechanical checks omit spectral, thermal and workshop-tolerance tests. See [the reproduction notes](README.md) and [the experiment record](INVESTIGATION.md).

## Registered checks

- **Whole lamp.** Compare [dawn](index.html#test=result&time=dawn&view=whole&cut=50) and [midnight](index.html#test=result&time=night&view=whole&cut=50) at 2× and at 240 px. The 24-fold component falls from 10.36 to 3.03 Y′ at dawn and from 8.79 to 2.91 at midnight at the smaller width. The luminous area is smaller with a weaker halo and darker shade interior. The four measured patches on the book are between 4.04 and 4.55 Y′ dimmer at night.
- **Brass.** The 18× [dawn](evidence/dawn-flare-dressed.webp) and [night](evidence/night-flare-dressed.webp) exposures use 56 samples and include the [matched crops from the render passes](index.html#test=result&time=dawn&view=flare&cut=50). At native resolution there are a few short bright strokes within and just beside the reflected window. These largely coincide across exposures. The seed was fixed.
- **Room assembly.** The lamp built directly before lighting matches the experimental replay for all 75 evaluated parts and their shader inputs at dawn and midnight. The neutral central ray hits the printed sheet at (307.8629, 43.9439, 53.9327) mm with the lamp on or off.

- **Glass.** Compare [off](index.html#test=result&time=dawn&view=bulb&cut=78) and [on](index.html#test=result&time=night&view=bulb&cut=78) at 18×. In a separate 108 × 100 centre rectangle, 10,800 pixels at or above Y′ 254 become zero under power. The red channel still reaches 255 on [282 of those 10,800 pixels](INVESTIGATION.md#can-one-colour-saturate-while-the-glass-still-looks-round). Native range down the glass increases from 0.06 to 19.24 display levels. Daylight centre luma changes from 176.37 to 137.17.

- **Full room.** The [dawn](index.html#test=result&time=dawn&view=reading&cut=88) and [midnight](index.html#test=result&time=night&view=reading&cut=88) comparisons keep the original furniture. The 24-fold level on the brass is 9.88 → 3.31 at dawn and 8.33 → 3.44 at midnight. At 390 px the rim is about 36 px wide. The earlier, brighter halo is more conspicuous at that size.

- **Task light.** In [the two overhead views](index.html#test=above&time=night&view=beam&cut=50) the upper brass has a clear silhouette and the source is concealed. At neutral the visible effects of shielding include a 10.83% drop in pre-glare linear Y at the target, comparing both powered lamps. The area panel contribution changes by +0.15%. The lamp parts contribute less. The new lamp's [switch ratio](INVESTIGATION.md#does-the-book-still-receive-the-reading-light) is 3.32 at the centre of aim.

- **Stops.** The [fixed-sky comparison](index.html#beam) measures on/off mean radiance ratios of 2.09, 3.32 and 4.55 at the corresponding centre hits for −12°, 0° and +12°. The [fixed patch check](INVESTIGATION.md#do-the-stops-bring-the-light-across-the-atlas) shows how the light distribution moves when holding the three sample positions constant.

- **Lower rim.** The [view from below](index.html#test=result&time=dawn&view=under&cut=50) makes the air gap conspicuously dark. The separation between the two sheets at the widest rolled edge is about 2.30 mm on the plane through the axes. The new, less orange liner remains quite uniform in this view.

## Evidence checks

[Native measurements](evidence/measurements.json) cover 57 unique images in 49 comparisons. The [scale record](evidence/scales.json) covers the 20 registered final views before and after reduction. The offline page was exercised at nine viewport widths, with the six posed switch controls, earlier neutral controls, 25 comparison topics, the complete images and 12 separate pass crops. [The encoding comparison](INVESTIGATION.md#does-compression-bring-the-bands-back) records why the gallery and native PNGs are kept distinct. Use the [read-only commands](README.md#check-the-archived-series-without-replacing-anything) to inspect the local package.
