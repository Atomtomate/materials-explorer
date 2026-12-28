# Six rooms for the Nocturne cabinet

[Open the comparison](index.html) · [Check desk sizes](index.html#size) · [Inspect the lights](index.html#sources) · [Next experiment on contact shadows](contact.html)

The [Materials Explorer plan](../workstreams/README.md#reusing-the-bench) uses these measurements and the [joint study](contact.md) to test another assembly. From the Studio directory run `node --test reflections/evidence.test.cjs` to check the published lighting and contact data, images and shadow movement offline. The six setups are research examples. The editor’s [lighting controls](../library/index.html?study=station-light) remain separate.

**The alcove is the starting point for the cabinet.** Its bright window catches the glass and the curves of the handle. Two warm lights keep the centre of the plaque bright as the viewer moves left. For maximum lettering contrast, try the [empty workshop](index.html#workshop/case/alcove). Its broad daylight also softens the shadow under the grip.

Start with [the alcove against the original studio](index.html#alcove/case/control). Drag the divider across the plaque, then switch to **Angle**. Hide the lettering to see the reflection underneath. [Compare the two pump house setups from the side](index.html#alcove/angle/pump) to see how quickly dark brick can take the place of a window in the brass.

## What survives a change of view

The table gives **median contrast** between the dark lettering and the patch of brass behind “Music”. Parentheses give the 10th percentile, where weaker patches begin to affect strokes. Higher values mean stronger separation. Gain is the multiplier applied to the room’s light output.

| Setup | Gain | Front | Angle | What to inspect |
|---|---:|---:|---:|---|
| [Original studio](index.html#control/case) | 1.0000 | 4.08 (3.09) | 3.64 (2.87) | Four rectangular lights leave a quiet grey reflection between highlights. |
| [Light and dark cards](index.html#cards/case/control) | 1.1307 | 6.38 (5.27) | 3.33 (1.37) | The ivory panel and small light brighten the front. The dark flag cuts into the plate from the side. |
| [Empty workshop](index.html#workshop/case) | 0.0967 | 9.57 (8.54) | 6.47 (5.85) | Several windows and a bright floor give the strongest contrast in both views. |
| [Window seat](index.html#sash/case/workshop) | 0.1340 | 7.70 (6.75) | 4.17 (2.03) | Turning the workshop 20° and adding a sideboard, pillar and walnut surface sharpen the pull’s outline. The plate darkens unevenly from the side. |
| [Pump house](index.html#pump/case) | 0.1827 | 4.14 (3.22) | 1.54 (1.02) | A single opening gives crisp glints. Parts of the lettering nearly disappear from the side. |
| [The alcove](index.html#alcove/case/pump) | 0.1764 | 6.03 (5.28) | 4.80 (3.96) | The pump house turns 4°. Linen, walnut, two warm sources and a cool edge light help retain the lettering and raised edges. |

[The measurement script](readings.cjs) samples a rectangle beneath the live label in the full-size WebPs before any type is drawn. It linearises sRGB, computes relative luminance and divides the background luminance plus 0.05 by the luminance of the ink `#211308` plus 0.05. These ratios describe a background patch. They exclude the exact glyph shapes, text shadows, antialiasing and display scaling. Inspect the “M” at 560, 360 and 240 CSS pixels in the desk view before choosing a finish. The desk view uses the front camera only.

## What was held fixed

Each room uses [Brass in use](../catalog/index.html#service), the worn tabletop, the same ornament and the same camera for each corresponding view. The camera is orthographic. Cycles uses a fixed seed, exposure of +1.35 EV and AgX with Medium High Contrast. The browser displays the rendered views with live lettering. It runs offline.

1. [The renderer](render.py) places a flat 18% grey diffuse card at the nameplate before inserting the cabinet. It reads the central 64 × 64 pixels of a 72 × 72 scene-linear EXR at 48 samples, with denoising disabled.
2. The original studio gives a relative luminance of 0.0468324. For each other room the renderer divides this target by the initial reading, scales both world and lamp power, then measures again. All six final readings fall within 0.011% of the target. [The packing check](pack.cjs) allows 0.5%.
3. Rooms using an HDR panorama switch off the original four studio lights. Nearby panels remain visible to reflected light and cast shadows while staying out of the camera image. The [mirror, brass and grey spheres](index.html#sources) show the direction and spread of light. The flat card sets the level.

Matching one diffuse patch leaves colour, reflection direction and local shadow strength free to change. The two hybrid rooms also change panorama orientation. Their comparisons show the combined effect of the setup. [Room definitions](rooms.json) and [measured values, image dimensions and hashes](measurements.json) preserve the exact settings.

## The unresolved shadow

Compare the [resting grip](index.html#alcove/handle) with the [52° lift](index.html#alcove/lift). At rest the barrel hides much of its own shadow and the lower moulding absorbs part of the remainder. Raising the grip reveals a dark patch across the grain. The stronger plaque reflection alone cannot make the feet look seated. The [joint study](joints.md) traces the light paths. The [contact experiment](contact.html) follows up on how the mounting feet and moving handle meet the wood.

## Sources

The two unmodified 2048 × 1024 Radiance RGBE panoramas come from [Poly Haven under CC0](https://polyhaven.com/license). Each file matched its source manifest in size and MD5. The previews were generated locally from the downloaded panoramas.

| Photographer | Source | Local file | Source manifest |
|---|---|---|---|
| Sergej Majboroda | [Empty Workshop](https://polyhaven.com/a/empty_workshop) | [HDR, 6,744,230 bytes](rigs/empty_workshop_2k.hdr) | [Poly Haven files](https://api.polyhaven.com/files/empty_workshop) |
| Greg Zaal | [Pump House](https://polyhaven.com/a/pump_house) | [HDR, 6,818,779 bytes](rigs/pump_house_2k.hdr) | [Poly Haven files](https://api.polyhaven.com/files/pump_house) |

## Reproduce the comparison

Run these commands in PowerShell from `desk/materials/studio`. The [studio build guide](../DESIGN.md) covers the local Blender Python environment, working texture maps and Node tools. The first command selects CUDA. For CPU rendering leave the variable unset.

~~~powershell
$env:CABINET_CUDA=1
& .\run.ps1 reflections\render.py all meter
& .\run.ps1 reflections\render.py all case 2000 15
& .\run.ps1 reflections\render.py all angle 1570 12
& .\run.ps1 reflections\render.py all 'handle,lift' 1250 14
& .\run.ps1 reflections\render.py all balls 760 15
node reflections/pack.cjs
node reflections/readings.cjs
~~~

The last two render arguments give width and samples per pixel. Intermediate PNGs, EXRs and the grey card record go to `.work/reflections/`. Keep each PNG with its `.png.json` receipt. The packer checks the PNG digest, room, panorama, calibration, camera, width and sample count. Recalibrate after changing a room or its panorama, then repeat all five views for that room. To resume, replace `all` in the relevant commands with the room ID, for example `alcove`.

Older attempts without receipts can resume only when the original grey card record, panorama, room settings and view dimensions agree with the published comparison. Check sample counts in the original render log. A legacy PNG alone cannot establish those counts or its original calibration.

Run `node reflections/pack.cjs partial` to inspect available frames in `.work/reflections/preview.html`. This preview uses its own WebPs and leaves the published comparison intact. Full packing creates the WebPs, the 1,120 px desk versions and both offline measurement files. To check the delivered results alone, run `node reflections/readings.cjs`. It verifies the recorded SHA-256 hashes for the HDR files and the 30 rendered views before printing the three contrast percentiles.
