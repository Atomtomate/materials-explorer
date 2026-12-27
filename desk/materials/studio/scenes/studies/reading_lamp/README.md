# Reading lamp · 03 · Writing table

**The lamp keeps its beam on the atlas and its counterweight in frame.** Switch it off to inspect the glass and lining. When a broad window flattens the blue enamel, curve the band and facet the stars. Extra roughness alone blurred the reflection.

**Room handoff** — The Python sources are frozen for the shared bake. `study.build(m)` includes the crowned blue band, struck gilt and worked brass. The default has 72 physical parts and 1,084,116 evaluated triangles. The camera, emission data and area light belong to the room. [Inspect the 18× finish](finish.html) or open the [ceramic control](evidence/finish/dawn-current.webp), [roughness-only plate](evidence/finish/dawn-rough.webp) and [production plate](evidence/finish/dawn-coined.webp) directly.

[Agent guide](AGENT-GUIDE.md) · [Investigation by question](INVESTIGATION.md)

[Open the offline study](index.html) · [Three matched trials and macros](form.html) · [See the pivot at both stops](index.html#view=pivot&ref=raised&frame=lowered) · [Check the room at midnight](index.html#view=night&ref=original&frame=atlas&cut=88) · [Inventory](../../inventory/index.html)

At the observatory window, a long rod used to run out of the picture. Folding that arm down and slightly back brings the weight into view. The default **Atlas** setting retains the familiar curved neck, warm spun brass, slope of the bell and the original pool of light. A blue waist and a thin bright hem separate the opening from the sky. From closer in, follow the brass line from the button at the foot to the scale at the rocker and the row of stars around the shade.

[Whole lamp](evidence/profile-atlas.webp) · [Original lamp](evidence/profile-original.webp) · [Shade](evidence/shade-atlas.webp) · [Friction joint](evidence/pivot-atlas.webp) · [Seat](evidence/foot-atlas.webp) · [Socket](evidence/socket-atlas.webp)

## Inspect and reuse

Open `index.html` directly. **Compare** puts two matched native plates on a draggable divider. Use the arrow keys on the divider for small changes. Compare Raised and Lowered under **Beam**, then enable the aim guide. It connects the centre of the room’s rectangular reading panel to the first curved page it hits. The editor’s separate elevation drawing extends the same ray to the flat desk. These two endpoints differ by the height of the book.

**Edit settings** accepts continuous angle and weight values, shows the moving elevation and saves the flat JSON. **Open JSON** takes either a full record or a partial edit. The viewer offers a native picture only when all four values match an archived example. Custom values are for rebuilding in Blender. Fixed is the unmodified host object, with no component settings. The presets and the local rendering command both read [examples.js](examples.js).

### Integration

The host needs [study.py](study.py), [machining.py](machining.py), [spindle.py](spindle.py), [forming.py](forming.py), [surfaces.py](surfaces.py) and [glaze.py](glaze.py) together. The inspection runner, proof cameras and offline pages stay separate.

Use the function in the host’s existing writing-table section, with the original stock dictionary after the host has added `m['bulb']`. In an isolated process substitute this one call for `reading.lamp(m)`. Leave the host’s table, cup, optics, atlas and lighting construction in place.

```python
from scenes.studies.reading_lamp import study

lamp_root = study.build(m)
```

The call with `m` alone requires no light adapter. It creates no lights, camera or world. It uses the two host data blocks `m['bulb']` and `m['lining']` directly and writes no shared material properties. The unchanged `scenes.trial.lighting.build(m, job)` drives the emission strengths and makes the 52 × 52 mm area source as usual. The root has a distinct name so that `scene.objects['Reading lamp']` remains the host’s area light.

For a **posed** study use the following build **instead** of that default call. Keep the two steps in their respective places in the room builder. [render.py](render.py) shows both passes without modifying or replacing any production module.

```python
lamp_root = study.build(m, {'angleDeg': -12, 'reachMm': 82})
# Finish the rest of the room and let the existing lighting builder run once.
sky_image = lighting.build(m, job)
study.aim_light(lamp_root, bpy.context.scene.objects['Reading lamp'])
```

For nonzero poses the helper parents the original panel to the constrained arm with its original local offset and orientation. It retains the light data and is safe to call again. A zero-angle call leaves the original light free and untouched. If manually animating from the zero pose, set a nonzero arm angle and call the helper once before posing further. A changed angle with no adapter will leave the room panel behind. The push button is modelled in its returned position. The room clock remains the sole power control.

### Component settings

```json
{"angleDeg":0,"shade":"bell","finish":"brass","reachMm":76}
```

| Field | Accepted values | Effect |
| --- | --- | --- |
| `angleDeg` | −12 through +12 inclusive | Right-handed degrees around +Z. Positive lowers the head and raises the counterweight. |
| `reachMm` | 70 through 82 inclusive | Distance along the rod to the centre of the weight. The locknut and two trim rings travel with it. |
| `shade` | `bell`, `cone`, `dome` | Meridional profile between the same rim and socket. Waist, socket and optical centres stay put. |
| `finish` | `brass`, `ink`, `jade` | Rebind only the outer shade field. The pressed ribs, blue star band, trim and lining stay fixed. |

`study.resolve()` returns a fresh complete record. Only native finite numbers in range and the listed strings are accepted. A partial override starts from `DEFAULTS`, independently of previous builds. Unknown fields, boolean numbers, invalid values and non-dictionaries raise `ValueError` before scene allocation. `None` is the omitted-settings sentinel.

## Construction and dimensions

The observatory uses one Blender unit per millimetre, +X right, +Y up, +Z towards the reader. The empty root carries `componentId = nocturne.reading-lamp@1` and the resolved values. Its one moving empty carries `jointId = arm`. Every physical piece has a stable `partId` and primary `slotId`. Use these and the parent, since Blender suffixes display names on duplicate builds. Several turned pieces have further stock slots for individual bands. The plate names in the HTML are study examples, independent of the shared register.

| Piece or attachment | Dimensions and fit |
| --- | --- |
| `foot`, displayed as `Lamp foot` | Centre (526, 0, −54). Ø98 seat, Ø104 widest bead, 41 high to the stem. Switch on a flat annulus at y = 19.5. |
| `stem`, `stem.grip`, `stem.crank` | Ø12.2 shaft. Fluted blue grip from y = 49 to 106. The offset carries the rear cheek 20 mm behind the shaft. |
| `pivot.wheel`, `pivot.pin` | Pivot (526, 270, −54). Ø38.7 outer lip. Ø7.8 shoulder inside an Ø8 bore between two fibre drag faces. |
| `pivot.screw`, `pivot.boss` | Ø8.60 turned head in a recessed seat. A rounded 6.40 × 0.80 mm cut stops before either edge. The floor lies 0.76 mm below the two shoulder probes. |
| `pivot.left`, `pivot.right`, `pivot.tongue` | Fixed shoulders start at ±17° from upright. The moving dog fills ±5°. Their faces meet at ±12°. A local Blender rotation constraint uses the same limits. The lower index reads 4° steps, with long lines every 12°. |
| `balance.rod`, `balance.weight` | Unit direction proportional to (0.54, −0.84, −0.22) before rotation. 106 mm to the finial. 36 mm long bored weight with Ø33.5 outer beads on a Ø7 shaft. |
| `neck`, `socket` | Ø9.18 bent tube with two unions. The socket shoulder and retaining nut capture the shade crown between 33.85 and 35.5 mm along its axis. |
| `shade`, `shade.chasing` | Centre `reading.LAMP` at (440, 230, −70), normal proportional to (0.28, 0.95, −0.14). Ø108.44 rolled rim, 24 shallow ribs, 24 small gilt compass stars. One closed shell with shared inner faces assigned to the lining. |
| `bulb`, `globe.neck` | Ø28 globe centred at `reading.BULB` (435, 233, −67). The glass is cut 11.6 mm above centre. The next ring mates exactly, then offsets to the socket axis. |

### Adjustment and light

At the zero angle the weight centre is 36.97, 40.14 or 43.30 mm to the right of the spindle for [70](evidence/profile-short.webp), [76](evidence/profile-atlas.webp) and [82](evidence/profile-long.webp) mm reaches. The outer setting gives this weight 17.1% more leverage against gravity than the inner one. The friction washers hold any residual imbalance in the design. This comparison uses geometry alone.

The arm rotates the glass, bell, bent neck, indexed wheel, rod and weight as one body. The host panel starts at (428, 215, −67) and aims at (277, 0, 85). Its normal differs from the shade axis. The adapter applies the same pivot rotation to both its centre and orientation. These are geometric measurements on the original atlas meshes. The brightest pixel depends on the paper, ink and reflections.

| Plate | Desk intersection X, Z in mm | First page hit X, Y, Z in mm |
| --- | --- | --- |
| [Raised · −12°](evidence/beam-raised.webp) | 164.29, 134.00 | Left · 212.11, 44.47, 96.21 |
| [Atlas · 0°](evidence/beam-atlas.webp) | 277.00, 85.00 | Right · 307.86, 43.94, 53.93 |
| [Lowered · +12°](evidence/beam-lowered.webp) | 358.12, 56.15 | Right · 371.63, 31.70, 36.22 |

In the final midnight beam views the difference between the sampled left and outer right patches is −18.76, −26.53 and −33.95 luma levels across those three poses. Against the original fixed lamp in the unaltered room, the two page means move by +0.02 and −0.24 at dawn, −0.31 and −0.46 at midnight. These differences come from full-precision samples before rounding. The [meter](meter.cjs) uses a projected 14 × 20 grid on each original page for the room comparisons. The numbers describe displayed luma after tone mapping.

## Checks and measurements

[check.py](check.py) runs in a disposable Blender scene. It makes both lamps in turn and uses the real desk, atlas, porcelain and reading light. Results on Blender 5.2.6 LTS are shown below.

| Measurement | Original fixed | Atlas |
| --- | ---: | ---: |
| Evaluated physical pieces | 21 | 72, including 26 moving |
| Evaluated vertices | 9,500 | 542,706 |
| Right edge margin on the 1672 px gate | −71.83 px | +21.92 px |
| Foot contacts | 64 | 384 |
| Largest vertical error on the actual desk | <0.000001 mm | 0.000002 mm |
| Saucer-foot clearance | 22.769 mm | 22.769 mm |
| Lower bound to cup including its trim | 19.569 mm | 19.569 mm |
| Lower bound to book | 27.234 mm | 27.234 mm |

- Three reaches (70, 76 and 82 mm) at 25 integer angles each, plus six attempted overruns. Every evaluated vertex follows its proper parent. Triangle checks across fixed and moving parts passed, with the two intended stop contacts tested by their mating planes. The smallest sampled interior stop gap was 0.212 mm. The worst right margin was +6.59 px at full extension.
- The pointer clears the moving marks by 0.180 mm. At −12, −8, −4, 0, +4, +8 and +12° the measured centre of each mark met the stationary index within 0.000001°. Maximum measured stop-plane error was 0.000011 mm. The 0.45 mm pointer is supported by a riser under the compression plate.
- A manifold check on the spindle head and axial and lateral ray casts through the slot found a real floor and four walls. The two end probes at ±3.65 mm along the slot both rose at least 0.360 mm above that floor.
- At −12° and 70 mm reach the nearest sampled weight-to-upper-collar gap was 2.417 mm. The rear cheek cleared the ferrule by 0.608 mm. The carrier seats on both drag washers. The bolt has 0.1 mm nominal radial running clearance.
- The panel has 2.232 mm normal clearance to the globe and at least 8.174 mm radial clearance inside the bell. All three profiles were closed and free of detected self-intersections. The globe and neck rings agree, and the end of the glass reaches the underside of the holder.
- The 20 mm socket land backs the full 1.31 mm retaining ring, with at least 0.0186 mm radial clearance. The 3.79 mm bores of the small screw seat and the supporting washer share a contact plane at 15.79 mm. All 96 seat probes reached the backing. Six auxiliary screws have finite slots with floor depths of 0.276 mm on the stops and 0.353 mm on the foot.
- The default kept the two optical locations and the original lighting data. Independent finish, profile, angle and reach tests passed, including repeated complete settings, a fractional angle, the four corner combinations and 44 rejected inputs. All three optional ray guides matched the native beam camera projection.


## Form and finish

[Open all three comparisons](form.html) at the same camera scale. Pick a detail, pan, swap or use the 100% and 200% views. The viewer also opens three separately rendered macro cameras at native size. Everything works from a local file with no network. The optional reading links below lead to external references.

### Shop references

- [Louis Poulsen’s account of the Doo-Wop](https://www.louispoulsen.com/en/c/indoor-lighting/pendants/doo-wop-pendant) describes spinning the shade by hand and finishing the edge with a roll. [Anglepoise’s historical guide](https://www.anglepoise.com/journal/how-to-date-your-vintage-or-current-anglepoise-lamp/) shows how rolled lips and fluted bodies varied between working lamps. Here the blank is spun first, then 24 shallow ribs are pressed into its shoulder. The flutes die out before the band.
- The [brass saucer from Fabrika Edisona](https://f-ed.com.ua/en/plafon-latun-d-120-1/) specifies 0.8 mm stock. This lamp uses that nominal thickness with its own Ø108.44 opening surround. The wall turns out through 240° with concentric radii 1.65 and 0.85 mm. The cut tip and shadow seam remain open beside the skirt. The crown thickens to 1.65 mm at the clamp. These are design choices for the existing gate.
- The [S. Lilley small brass holder](https://www.lampspares.co.uk/sbc-brass-lampholder-with-10mm-base-fixing-1021e/) provides a scale check at 37.5 mm long and Ø23 mm. The custom body here runs 36.6 mm from glass to gland, has a Ø23.52 sleeve and mates to a Ø20.3 crown opening. It makes no claim to a standard thread or lamp fitting.
- A [spun brass base with a turned-in edge](https://antiquelampsupply.com/products/spun-brass-lamp-base-no-wire-hole) is 4 inches across. The study keeps the room’s Ø104 mm footprint. Its contact circle stays entirely within that footprint. The knob, switch and joint take their scale from the gauge and the size of the hand-operated parts.
- In the [Louis Poulsen brass photographs](https://www.louispoulsen.com/en/about-us/materials/brass) a polished dome carries an almost intact image of a room while the adjacent darker lamp spreads a window into a wide soft stroke. The maker distinguishes lacquered, untreated and aged stock. Keep the protected brass broad and quiet. Use a stronger shadow at an exposed joint or a patch of age sealed below the clear layer.
- The [Jaeger-LeCoultre process and reverse photographs](https://press.jaeger-lecoultre.com/reverso-tribute--nonantieme-enamel/) show how a blue enamel field varies in depth alongside exposed gold. The lacquered inner disc looks much more uniform. This is a material comparison only. The lamp uses its own closed, shallow reliefs. [Thompson Enamel’s guide](https://thompsonenamel.com/enameling-help-and-information/) discusses firing on 95/5 gilding metal and the difficulties with ordinary brass. Treat the band as a compatible insert in the design. Its outside and the brass share a continuous mesh. There is no separate hidden substrate, adhesive or firing simulation.
- The [broncolor example of a curved metal housing](https://broncolor.swiss/news/how-to-photographing-a-flashlight) suggested the raking strip experiment. A line source can reveal how a surface distorts a highlight. A broad source can hide that distortion. The comparison uses the original room plus one temporary strip in [finish.py](finish.py). The production lamp adds no sources.

### Two controlled changes

The earlier [whole lamp](review/sparse-profile.webp), [head](review/sparse-shade.webp) and [pivot](review/sparse-pivot.webp) remain as a checkpoint. Changing a solid bead to a hollow curl would confound a density test. A and B therefore sample the **same new** manufacturing profiles, including all six small fasteners, the turned return, crown, fillets and raised gilt. B and C differ in the materials alone.

| Builder | Vertices | Evaluated triangles | What it holds constant |
| --- | ---: | ---: | --- |
| `study.checkpoint` | 93,310 | 185,752 | The earlier sparse pivot, simple bead and first set of shaders |
| `study.coarse` · A | 142,042 | 283,236 | Revised construction at the earlier bend and angular densities |
| `study.dense` · B | 505,266 | 1,009,236 | A’s material graphs and physical dimensions |
| `study.control` · C | 505,266 | 1,009,236 | B’s evaluated geometry and normals |
| `study.build` · production | 542,706 | 1,084,116 | C’s optics, joints and pose, plus the revised shade and gilt |

[density.py](density.py) evaluates curves and modifiers, triangulates the evaluated results and compares all 72 part IDs. It checks matching material recipes on A/B, then matching geometry digests and 57 changed material assignments on B/C. Run `--json` to see the per-part records. Every triplet fixes the camera, lamp settings, light rig, seed 23, samples, denoiser, exposure, output size and encoding. The 1,440 × 960 bench plates use 32 samples and the 1,296 × 864 desk plates use 24. The 19:45 desk view uses the original eye with an 813-pixel-wide region of the 1,672-pixel gate centred at (1313, 513). Cycles samples those rays directly at the higher output density.

| Exposed feature | A | B and C |
| --- | ---: | ---: |
| Neck stations × sides | 65 × 8 | 193 × 64 |
| Peak projected neck error, 194 common probes | 2.135 px | 0.0382 px |
| Crank stations × sides | 41 × 8 | 121 × 64 |
| Peak projected crank error, 23 common probes | 8.898 px | 0.0221 px |
| Outer curl chord sag | 0.05622 mm | 0.00353 mm |
| Shoulder crest chord error | 0.01427 mm | 0.00366 mm |
| Peak normal azimuth error there | 1.053° | 0.174° |

These are geometric deviations measured against the continuous section using evaluated, visible surfaces. The pixel conversions use the 1,440 px head or pivot camera before antialiasing and denoising. The full circumference at Ø108.44 already had 288 samples in A. Its circular sag was only 0.00323 mm, about 0.019 px in the head view. The extra angular resolution matters far more for the rib normals than for the silhouette at that diameter. The centre screw holds at 12,600 triangles throughout.

### Surface construction

The offline [Concepts library](../../../concepts/README.md) suggested [PBR materials](../../../concepts/index.html#concept=pbr), [height](../../../concepts/index.html#concept=height) and [wear](../../../concepts/index.html#concept=wear). Repeat the lookup with `'{"concepts":{"task":"Turned brass machining lines, rolled shade construction, brushed anisotropy, lacquer, wear and relief"}}' | node composer/cli.cjs catalog -`. Here a curl, screw slot or proud star moves the edge and gets geometry. Fine turning, wiping and pitting affect normals and reflectance.

1. **Direction.** Industrial forming and brushing leave direction-dependent reflections as discussed in [Physically Based Rendering](https://www.pbr-book.org/4ed/Reflection_Models). Each turned part has a physical local Z axis. A [radial Z tangent](https://docs.blender.org/manual/en/4.2/render/shader_nodes/input/tangent.html) follows its circumferential grooves. In [Principled BSDF](https://docs.blender.org/manual/en/4.5/render/shader_nodes/shader/principled.html) the quarter-turn sets the long scatter across the grooves. The drawn vertical shaft uses the complementary direction. The bent tube has a polished isotropic film because a single radial axis would break at its elbow.
2. **Layering.** [Brass optical constants](https://refractiveindex.info/?book=metals&page=brass&shelf=3d) establish the conductor model. The warm linear RGB tints here are artistic choices and have no spectral calibration. The [Canadian Conservation Institute](https://www.canada.ca/en/conservation-institute/services/conservation-preservation-publications/canadian-conservation-institute-notes/dezincification-brass.html) discusses protective coatings and tarnishing. A separate IOR 1.49 lacquer layer has its own normal and roughness. Recesses accumulate darker, less metallic deposits. Finger contact clears the crests before the knurl valleys. Shoulder contact wear follows local dimensions at the upper and lower seams.
3. **Scale.** The bell uses principal noise lengths of 0.385 and 0.116 mm in radius and height coordinates with a small transverse drift. The subordinate surfaces use 0.22 and 0.082 mm. These specify field scales and carry no promise that an individual scratch has a measured depth. The dark blue satin scale, glossy fired band, bare metal and steel keep separate lobe widths.
4. **Enamel.** The broad reflections of the earlier [hem](review/close-hem.webp) and [socket](review/close-seat.webp) showed almost no variation. [BYK’s guide to coating appearance](https://media.byk-instruments.com/shop/Misc/Catalog/BYK-Gardner-Product-Catalog-2018.pdf#page=35) illustrates why the local slope of a glossy coat breaks a reflected stripe. I tried two overlapping fields at 0.232 and 0.47 mm. The first glaze looked pebbled. The second keeps 52% of that fine amplitude and retains the raised edge profile. The deposit mask is confined to 0.30 mm of a bead or grip. The comparison pairs on [Form and finish](form.html) leave metal, geometry and lighting alone. The field scales here were chosen by inspection.
5. **Light.** Both room pigments have an amber base even when their emission is zero. That made the [unlit control](review/unlit-amber.webp) nearly monochrome. The Ø28 mm glass has a host-emissive core 0.18 mm below the surface. A and B have a clear envelope. C adds a cool textured outer layer with a small direct path to that core. The reflector keeps `m['lining']` directly on the upper interior around the socket, down to the station at 28.2 mm. The lower surface and mouth have a warmer matte ceramic base. [Dawn](review/unlit-cream.webp) reveals those two different reflectances. [Midnight](review/lit-cream.webp) retains two warm emission levels.

Each local layer reads the corresponding host emission strength with a native Blender `AVERAGE` driver and one `SINGLE_PROP` variable. The target socket path is obtained from the supplied data block. There are no expressions, handlers or writes to the original node trees. Colour is copied once because this room varies the strengths alone. The original area panel still supplies the reading beam. The optics check evaluates both layers after the room lights are built, cycles on, off, half and on, then restores the original gains. This is a frosted-surface approximation without volumetric scattering or refraction through the bulb.

### The dawn reflection

The [star band viewer](finish.html) holds either the light or the finish fixed. Select **Straight** for control C, **Rougher** for +0.095 on base and coat roughness, **Lips** for formed edges and new surface layers, **Crown** for the same shaders with curved enamel, then **Facets** for production. **Early** links to the prior shared-room capture. Use that image as historical context. The matched trials use the host’s original globe, book, cup and light rig.

- **Formed edges and finish.** The 6.42 mm blue field has two narrow polished lips rising 0.072 mm above the brass. The glass falls away from each over a 0.34 mm transition. The pigment has its own normal. The stronger IOR 1.51 coat has independent waviness and roughness driven by the same slow fields. A 1.09 mm interrupted polishing pass under the lacquer varies both roughnesses and the outer normal. Keep the 0.385 and 0.116 mm turning fields.
- **Physical profile.** Raise the centre of the blue by 0.255 mm with a parabola and carry the motifs over that die. The material graphs remain identical to Lips. The reflection now bends across the band even when viewed at 390 px wide. The original room has no inspection strip.
- **Star faces.** Give the eight rays sixteen reflective facets. Keep the dots and diamonds smooth. Measured radial relief is 0.226 mm at a star and about 0.150 mm at its neighbours. All 1,728 buried perimeter vertices sit 0.0471–0.0480 mm below the surface. The two gaps subtend 0.1376 and 0.2735 mm at the crowned centre. The 42 mm camera projects 17 visible-facing intervals to 1.64–8.76 px. The [detail test](check_detail.py) measures those projections before occlusion.

The production difference from C is limited to `shade` and `shade.chasing` geometry and two material slots on `shade`. The evaluated addition of 74,880 triangles includes the two lip profiles, the crown and the struck star faces. The [investigation](INVESTIGATION.md) separates the changes, negative results and measured differences. The [meter](meter-finish.cjs) probes the native view and reduces it to 894 and 390 px in scratch.

### Three levels of inspection

Start at the [478 mm assembly](evidence/profile-atlas.webp), move to the [241 mm head](evidence/form/head-c.webp) and the [83 mm pivot](evidence/form/pivot-c.webp), then open the perspective cameras below. The first three macros are separate 1,320 × 880, 32-sample renders of the assembled object. The horizontal spans and scale bars apply at the target plane. Objects in front of it are larger in projection. The lens remains in deep focus.

| Camera | World target X, Y, Z in mm | Eye offset in mm | Span at target | Inspect |
| --- | --- | --- | ---: | --- |
| [Control C](evidence/form/hem-c.webp) and [final hem](review/hem-final.webp) | 441.4, 235.1, −18.35 | −33, −12, 93 | 42 mm | Compare the earlier rounded stars with the 0.226 mm struck relief |
| [Clutch](evidence/form/clutch-c.webp) | 526, 275.9, −40 | −23, 8, 66 | 43.5 mm | Machined dome and slot, steel seat, wear at the two stop bolts |
| [Socket](evidence/form/seat-c.webp) | 453.3, 276, −76.8 | 38, 44, 104 | 59 mm | Burnished 56-tooth grip, compression shoulders and bent tube entering the gland |
| [Right stop bolt](review/bolt.webp) | 532.93, 283.31, −42.04 | 18, 15, 37 | 12 mm | Inspect the 0.29 mm slot obliquely to see the lit wall meeting the darker floor |

The separate bolt detail and the two enamel pairs use 804 × 536 and 16 samples. The two optical pairs use 1,056 × 704 and 16 samples. Their 198 px region is centred at (1441, 399) on the original gate. Within a pair only the local surface treatment changes.

## Reproduction

Run from `desk/materials/studio` in the standalone checkout. Use the existing Studio maps in `.work`, the installed Node dependencies of `composer` and a Python environment that can import Blender 5.2 as `bpy`. Keep the existing `PYTHONPATH` if Blender is installed separately. No runtime files, textures or saved scenes need copying into the component.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$env:PYTHONPATH = "$((Get-Location).Path);$env:PYTHONPATH"
$env:PYTHONUTF8 = '1'
$env:BLENDER_USER_RESOURCES = Join-Path (Get-Location) '.work/study-reading_lamp/user'
$env:OMP_NUM_THREADS = '2'
$env:OPENBLAS_NUM_THREADS = '1'
& $python -B -m scenes.studies.reading_lamp.check
& $python -B -m scenes.studies.reading_lamp.density --parts
& $python -B -m scenes.studies.reading_lamp.check_detail
node scenes/studies/reading_lamp/meter.cjs
node scenes/studies/reading_lamp/check-page.cjs --screenshots
node scenes/studies/reading_lamp/check-form.cjs --screenshots
node scenes/studies/reading_lamp/check-finish.cjs --screenshots
node scenes/studies/reading_lamp/meter-finish.cjs
```

The geometry test uses fresh in-memory scenes. The two meters decode the WebPs. The three browser scripts check the actual local pages in offline Chromium, including saved values, both comparison guides, keyboard movement, replay, invalid files, JSON downloads and responsive layout. Their optional screenshots include the three CSS width proofs under `.work/study-reading_lamp/page/`.

```powershell
# Quick trials, no changes to the archived plates
& $python -B -m scenes.studies.reading_lamp.render profile-atlas pivot-raised beam-lowered --width 576 --samples 4
# A settings record saved from the browser, with a matching angled panel
& $python -B -m scenes.studies.reading_lamp.render profile-atlas beam-atlas --settings ./reading-lamp-custom.json
# Regenerate all local evidence WebPs in sequence
& $python -B -m scenes.studies.reading_lamp.render all --plates
& $python -B -m scenes.studies.reading_lamp.proof head pivot desk hem-c clutch-c seat-c --plates
& $python -B -m scenes.studies.reading_lamp.finish dawn-current dawn-rough dawn-formed dawn-pooled dawn-coined rake-current rake-formed rake-pooled rake-coined --plates
& $python -B -m scenes.studies.reading_lamp.finish --view whole dawn-production --plates
& $python -B -m scenes.studies.reading_lamp.finish --view part dawn-production --plates
& $python -B -m scenes.studies.reading_lamp.proof hem-final --review
# Optional raw denoising diagnostic, kept in scratch
& $python -B -m scenes.studies.reading_lamp.finish dawn-current --noisy --prefix raw-
node scenes/studies/reading_lamp/meter-finish.cjs dawn-current raw-dawn-current
# Optional paired crops from the full-size PNGs
node scenes/studies/reading_lamp/meter-finish.cjs --crops
& $python -B -m scenes.studies.reading_lamp.proof hem-smooth hem-fired seat-smooth seat-fired bolt-c --review
& $python -B -m scenes.studies.reading_lamp.proof unlit-amber unlit-cream lit-amber lit-cream --review
# Revisit the sparse-pivot checkpoint on the bench without changing a published plate
& $python -B -m scenes.studies.reading_lamp.render profile-atlas pivot-atlas shade-atlas --checkpoint
```

Without `--plates` or `--review` the runners write to `.work/study-reading_lamp/`. Supply a path to your actual JSON in place of `./reading-lamp-custom.json`. The `--plates` commands replace 34 WebPs in `evidence/`, 12 in `evidence/form/` and 11 in `evidence/finish/`. Request a single plate by stem, for example `shade-ink --plates` or `hem-c --plates`. The `--review` commands refresh named comparisons in `review/`. Earlier decision records stay there too. No command enters the shared room queue. The renderer defaults to two CPU threads. It uses Cycles with denoising, seed 23, AgX Medium High Contrast at +1 EV and WebP quality 93 for the main viewer or 96 for the matched trials and macros. Reproducibility means equivalent geometry and settings. Different Blender, denoiser and codec builds may give different pixels.

| Group | Dimensions | Samples | Setup |
| --- | ---: | ---: | --- |
| Lamp | 960 × 720 | 6 | Full orthographic assembly on a dark sweep |
| Pivot and Shade | 1152 × 768 | 8 | Separate close cameras with the same view per comparison |
| Socket | 864 × 576 | 7 | Inspection only, shell and its trim hidden to reveal the holder |
| Foot | 960 × 640 | 8 | Raised inspection camera |
| Beam | 960 × 640 | 8 | Original midnight room, elevated orthographic camera, three arm angles |
| Dawn and Night | 1248 × 702 | 10 | Fixed observatory camera and original rigs at 06:15 off and 00:00 on |
| [2× assembly](evidence/finish/whole-dawn-production.webp) | 860 × 1140 | 12 | Dawn rectangle (1234, 222, 430, 570) on the 1664 × 936 room gate |
| [6× head](evidence/finish/part-dawn-production.webp) | 1608 × 1140 | 12 | Dawn rectangle (1336, 266, 268, 190) |
| [18× band](evidence/finish/dawn-coined.webp) | 1584 × 1188 | 12 | Dawn rectangle (1378, 356, 88, 66) |

All room views use `scenes/model.js`, `lighting.build`, the existing compositor and the original furniture. Both fixed controls are fresh renders with these same settings. The detail views instead use a neutral inspection sweep with their own soft reflections. In the **Socket** view only, the original separate lining, lower trim and shell, or the new shell and applied stars, are hidden. The retaining nut and socket remain in position. No retouching or artificial beam is baked into the images.

## Design log · 27 December 2026

1. **Baseline.** Compared `scenes/frames/0615-off.webp` with the [wrist gauge](../../../../../../output/nocturne/Wrist-instrument.webp) and [station lens](../../../../../../output/nocturne/Station-lens.webp). A fixed disc and featureless end ball were adequate from a distance, but the arm exited the frame. The original socket ended about 16 mm above the nearest bulb vertex. The original separate liner crossed the shade in the baseline audit.
2. **Mechanism.** Kept the contact circle, globe, bell normal and panel. Introduced a bored carrier, fibre faces, fixed lugs and moving tongue. Put the inner enamel on the same closed profile as the outside, then continued the globe through an offset neck. Brought the weight inboard and gave it a lock and travel.
3. **Interference.** The first shortened arm grazed the rear gland from −12° to −8°. A shallower rake relieved it but left too little room by the stem at 70 mm. The final 20 mm crank offset, smaller cheek, trimmed union and rearward rod recover the extreme clearances and the whole right edge. Matched the rod, lock and bore tessellation.
4. **Readability.** A first inspection light left the large slotted screw dark. A strip reflection brightened the screw cheeks while leaving the slot visible. A higher foot angle separated the button from the rim. Smaller surface marks restored a continuous line on the shaft. A slight move to the right in the whole-lamp camera separated the raised weight from the stem. The wider shade close-up now keeps the end cap in frame.
5. **Review and re-cut.** The [first screw](review/flat-head.webp) read as two bright flats separated by a black stripe. The [smaller head](evidence/pivot-atlas.webp) has a turned dome, chamfered lip, vertical walls, rounded ends and a milled floor. In the first trial the floor caught the strip so strongly it appeared raised. Bluing only the floor retained the cut edge and gave the recess a clear centre. The [first bell](review/first-turning.webp) reflected the window in a smooth swath. The [revised bell](evidence/shade-atlas.webp) breaks it with circular tooling and occasional crosswise scuffs. These are design iterations with several changes together.
6. **Marking the travel.** The first ring had graduations beyond the available travel. Only seven marks remain at six o’clock. A red diamond denotes zero, two short gold lines per side indicate 4° and 8°, and silver bars mark 12°. The fixed tip lies closer to the scale to reduce parallax. At [−12°](evidence/pivot-raised.webp) the tongue meets the right shoulder and the nearer silver bar reaches the tip. At [zero](evidence/pivot-atlas.webp) both shoulders are free. At [+12°](evidence/pivot-lowered.webp) the tongue meets the left shoulder and the opposite bar reaches the tip. The head and fixed tip stay still. The foot’s ornamental border is short, evenly spaced and unnumbered.
7. **Application.** Compared three profiles and three finishes with one variable changed at a time. Measured the curved page intersection separately from the desk projection. Rechecked the complete default against the original in both room moods.
8. **Profile and sampling.** The [sparse pivot](review/sparse-pivot.webp) worked at the stops. The bends still used eight sides. The matched A/B tests isolate the smoother sections, shoulder, knurl and return. The upper crank changes visibly in silhouette. In the 241 mm field, the grip teeth are easier to distinguish than the difference between two already smooth circles.
9. **Closer inspection.** The [first coated dial](review/pilot-pivot.webp) looked grey and the bolts read as two bright flats. Made the scale satin, cut all six small heads as turned, finite slots and extended the backing seats. The oblique bolt demonstrates the slot end and floor. Preserved that depth. The dark recess in the [first macro](review/close-clutch.webp) was too uniform around the two stop plates. Added local contact deposits, then softened the two halos independently with a surface field.
10. **Gilt and enamel.** The [earlier stars](review/close-hem.webp) had flat triangulated caps. The revised 96 small solids follow the cone and turn through five rings into shallow crowns. Separated dots from lozenges at the edges. Added fine glaze texture, checked it in the room and reduced the appearance of pebbling by the grip. The flutes keep their own polished crests.
11. **Off-state optics.** A close view from the actual dawn eye revealed the host’s saturated amber base. Compared both lighting states with a pale reflector and a blue-white opal envelope. Kept the upper inner crown, luminous core and original panel. The separate optical control tests preserve the amber alternative for inspection.
12. **Window test.** At 18× the ceramic control still lost the blue under a broad cool reflection. [Roughness alone](evidence/finish/dawn-rough.webp) blurred the window bars. [Formed lips](evidence/finish/dawn-formed.webp) and interrupted polishing kept the turning and added a narrow edge glint. The middle of the blue still looked uniform at 390 px.
13. **Crown and facets.** A [0.255 mm crown](evidence/finish/dawn-pooled.webp) redirected the room reflection across the enamel. Two star centres still looked white. In the [final die](evidence/finish/dawn-coined.webp) sixteen facets on each star carry separate warm and cool highlights. A [strip comparison](finish.html#finish=coined&left=dawn&right=rake) holds this new finish and shape fixed.

### Relationship to the clock study

The [gauge builder](../../../library/components/README.md) set the standard for named parts, physical seats, a readable hand, close fasteners and real travel. On this lamp the functional reading is the red tongue between two brass shoulders. A secondary, moving graduation ring passes the fixed lower index. In the oblique macro view, parallax can shift the apparent mark, so use the saved degrees for precision. The ink-blue fields, gilt divisions and cut steel slots echo the gauge. The larger spun areas remain quiet enough to show the reflection of the room.

Studio’s [Concepts library](../../../concepts/README.md) recommended hierarchy, camera, contact wear and specular reflection. Here the large-scale reading is bell, neck, joint and weight. Fine marks belong on the contact surfaces and edges. The station lens gave a useful check on whether a luminous centre could retain a surrounding rim after bloom. The dark annulus and bright metal bead separate the two in the room.

### Three controlled tests from Concepts

The initial task search returned a shortlist. I checked the [simple and open gauge](../../../concepts/previews/hierarchy.webp), [clean and worn cuff](../../../concepts/previews/wear.webp) and [reflection cards on a pull](../../../concepts/previews/specular.webp), then tested those methods in the same order on the lamp. Reopen the local records and reproduce the controls from Studio.

```powershell
'{"concepts":{"ids":["hierarchy","wear","specular"]}}' | node composer/cli.cjs catalog -
& $python -B -m scenes.studies.reading_lamp.render shade-unbanded shade-atlas pivot-clean pivot-nostrip pivot-atlas --plates
```

In these pairs the lamp is at 0°, reach 76 mm. Camera, seed, geometry and exposure are fixed within each pair. The left plate is a bench intervention. The right uses Atlas. They share the original stock except for the named intervention. The controls have no component JSON and never run in the room.

| Method | Single change from Atlas | What to look for |
| --- | --- | --- |
| [Visual hierarchy](index.html#view=shade&ref=unbanded&frame=atlas) | Match the enamel bands on bell and weight to the surrounding brass. | Look first at 240 px, then follow the star line on the bell at full size. |
| [Wear masks](index.html#view=pivot&ref=clean&frame=atlas) | Zero the oxide mask in local copies of the pivot’s bright brass and steel. Leave tooling and the slot floor intact. | Compare the chamfers and curved cheeks. This is a material test, with no simulation of use over time. |
| [Specular reflection](index.html#view=pivot&ref=nostrip&frame=atlas) | Set only the bench’s 244 × 510 mm nut strip to zero. | Read the screw recess and moving tongue with the same metal and angle. |

These are paired display measurements on the 1152 × 768 WebPs. `node scenes/studies/reading_lamp/meter.cjs --methods` averages Rec. 709 luma coefficients on the encoded 8-bit RGB values after AgX, denoising and compression. The differences describe contrast on the plate, not physical reflectance.

- **Hierarchy.** With both bands in brass, the star line runs into the bright patch on the skirt. The difference between nearby body and waist samples was 16.10 codes. With blue enamel it was 78.26. The blue bands help the edge of the opening and the centre of the weight survive reduction together.
- **Wear.** Restoring the oxide barely moves the mean screw cheek-to-slot difference, from 115.55 to 115.50. The deposits are concentrated in the seats. Nineteen fixed probes on the lower arc beneath each stop bolt fall from 180.72 to 149.15 on the left and 155.17 to 120.10 on the right. The dark edge separates steel from brass. These are display samples near the seam and may include neighbouring surfaces.
- **Specular.** One side of the screw falls into shadow without the strip. The mean cheek-to-slot difference rose from 93.29 to 115.50 codes when the strip returned. I kept the strip on the inspection bench. The room uses the original window rig at both hours.

An independent review at 240 px found the screw slot and moving end marks clear on the pivot plate. At midnight at the same width for the **whole room**, the stem grip nearly merges into the desk. In the bright room a few stars wash out near the highlight on the right. The arm and rim still read against the window, and the star glass holds the main focus. I kept the room exposure fixed.

### Reading at reduced sizes

| Whole plate width | Reading at the desk |
| --- | --- |
| [560 px](index.html#view=profile&frame=atlas&width=560) | The socket bands and cut slot separate. The red push switch is a small accent against the blue deck. |
| [360 px](index.html#view=profile&frame=atlas&width=360) | The fluted grip becomes a blue column, with a bright line at either end. The central screw still has an oblique slot. |
| [240 px](index.html#view=profile&frame=atlas&width=240) | The bell, neck and compact weight remain distinct. The blue strip reads as one line. Use the close-ups for stars, graduations or individual lugs. |

### Limits

The shade-off [socket camera](evidence/socket-atlas.webp) reveals an amber neck between the opal envelope and the metal holder. That short transition retains the host pigment and is hidden inside the assembled lamp from the room eye. At midnight the brightest part of the bulb reaches white. The 12-sample room macros use denoising. Judge small machining marks alongside the 32-sample bench images. The inspection bench sets `World.use_nodes`, which gives a deprecation warning in Blender 5.2.6. Retest the bench helper when moving to Blender 6.

This is a kinematic appearance and clearance study. The sliding fit and threaded seats use nominal geometry. Threads, internal conductors, switch travel, preload, friction forces, torque balance and thermal behaviour are not simulated. The model assumes an internal feed through the pedestal and arm. Applied trim and joined stock can intentionally overlap within a rigid assembly. The motion test checks evaluated surfaces across assemblies at sampled poses and does not prove a continuous manufacturing tolerance. The original panel is broad, so the guide describes aim, not a sharp light boundary. Custom designs have a live scale drawing and need a new native render to judge their reflections.
