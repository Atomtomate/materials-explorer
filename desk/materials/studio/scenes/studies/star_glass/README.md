# Star glass · The transit vernier

**Separate vitreous enamel over silver** · [Compare the first dial, coat and glass at 18× and phone size](examples/vitreous/index.html) · [See the cutaway](examples/vitreous/plates/section.webp) · [Build and reproduce](examples/vitreous/README.md) · [Integration status](examples/vitreous/REVIEW.md)

The optional `examples.vitreous.study` builder makes the blue dial in two solids. Its `flinque` setting uses the same three controls as this study. The builder on this page retains the earlier coated dial.

**Ready for integration · 27 December 2026, 19:09.** The default builder includes the raised blue chapter ring, polished marker facets, silvered lower roll and finer carriage grain shown in the [registered 18× proof](plates/register18.webp). The [flat fired scale](plates/fired-register18.webp) and [first glaze](plates/glaze-register18.webp) remain available for comparison. No lighting changes are needed.

[Practical recipe](AGENT-GUIDE.md) · [Investigation](INVESTIGATION.md) · [Open the offline comparison](index.html) · [Object inventory](../../inventory/index.html) · [Upper assembly](study.py) · [Geometry checks](check.py) · [Physical references and optical model](PHYSICS.md)

The observatory's twin-star recorder now has a sliding index that reads tenths of a degree. Look at [the whole upper machine](plates/transit.webp), then [the scale](plates/vernier.webp). The short stroke above the red point sits past 34°. Six intervals along the little rule, its line meets 40° on the large ring. The setting is **34.6°**. This is a local reference setting for comparing transits. The pair is an illuminated display, independent of the index and of the room clock.

## Integration

Use the existing model, material dictionary and section context from Studio. Replace **only** the call to `instrument.mount(m)` at the point where the upper assembly belongs. The builder does not create its own collection.

```python
from scenes.trial import instrument, workshop
from scenes.studies.star_glass import study

# In the host's fresh process. The host already has its materials in m.
with workshop.section('01 · Cobalt press'):
    instrument.casing(m)
    instrument.tape(m)
with workshop.section('02 · Star glass'):
    root = study.build(m)
```

The room, renderer, original instrument, casing, tape, camera, lights, material properties and shared register are unchanged. `study.build(m, {"readingDeg": 13.5})` is a valid partial override. Resolve and validate before building with `study.resolve(settings)`. The return value of `build` is an identity empty. Its children belong to the calling section. The 573 geometric objects carry stable `partId`, `pieceId` and `slotId` properties. The root carries `componentId = nocturne.star-glass.transit@1` and the three values. The one moving parent has `jointId = equator.slide`. Use these properties for lookup even if Blender adds suffixes to names.

### Independent controls

All settings are local to the upper component. None is inherited. Unknown keys, wrong types, non-finite numbers, off-step readings and unsupported options raise `ValueError` before object creation. There is no mount, light, star power or press override.

| Flat key | Type and allowed values | Default | What changes |
| --- | --- | --- | --- |
| `readingDeg` | Number, 0 to 50°, step 0.1° | 34.6 | One rigid rotation of the 19-piece carriage. No other part moves. |
| `scale` | String, `ink` or `brass` | `ink` | The fixed dial's blue ground and pale figures become turned brass with dark markings. Geometry stays put. |
| `cut` | String, `table` or `prism` | `table` | Only the crystal mesh changes. The table cut has a clear central window out to 42° and two rows of 16 sectors. The prism starts at 33° with 20 sectors per row. Both use the same crown glass, polished bevel and reverse-painted sky materials. |

| Replay | Single change from Transit | Inspect |
| --- | --- | --- |
| [Transit](examples/transit.json) | Default | [Index, windows and pair](plates/transit.webp) |
| [West](examples/west.json) | 0° | [Two zero lines together](plates/west.webp) |
| [East](examples/east.json) | 50° | [Right limit near the stop](plates/east.webp) |
| [Brass](examples/brass.json) | Brass scale | [Grazing reflection over the ticks](plates/brass.webp) |
| [Prism](examples/prism.json) | Prism cut | [Highlights split at facet boundaries](plates/prism.webp) |

[Original](plates/original.webp) calls the unchanged stock builder. It is the comparison control and has no transit settings. The page works from disk. Select a saved design and **Compare** to slide between two plates. **Edit a copy** unwraps the two arcs as a schematic, tracks the coincidence and exports the exact flat JSON. **View render** appears only on a saved match.

## Construction and measurements

One Blender unit is one millimetre. +X is right, +Y up, +Z toward the viewer. `instrument.BASE` stays at (−315, 0, −12) and `instrument.CENTER` at (−299, 339, −12). The star centres remain at offsets (−27, −2, 30) and (59, 29, 30) with radius 5.95. The two luminous sighting beads, reticles, paths and inclusions are optical artwork inside a closed double skin. A dielectric wall with index 1.51680 has two refracting boundaries, a selectively absorbing interior and a clear air cavity. The clear face uses a quarter-wave coating. [Optical model, source measurements and limitations](PHYSICS.md).

| Part identity | Fitted design | Evidence from evaluated triangles |
| --- | --- | --- |
| `seat`, `globe` | A socket over the 18 mm spindle seats on the final press seal at Y 204. A cap lands at Y 229. A saddle bridges the 16 mm offset. A gasket at Y 234 carries a ground flat on the 107 mm outer radius. Inner surface scaled by 102/107. Both walls have a plane cut at the foot. | 512, 36 and 96 ray probes respectively, maximum absolute gap 0.000000 mm at reported precision on both cuts. Spindle to socket ≥ 0.397 mm. |
| `yoke`, `clamp` | A fork off the socket reaches the shoe at the lower end of the blue arc. A radial sleeve joins the equator to that arc. The enamel sits between machined brass lips. | The original yoke crossed Armilla.001 and .004 in 94 and 22 polygon pairs. No face crossings between the revised yoke and any of the four hoops. The web and trim clear the main dial by ≥ 1.525 mm. The projecting north cap is checked separately for intersection. |
| `hoop.4` through `hoop.1` | Four pairs of half hoops at nominal outer radii 120, 126, 132 and 139 mm. All terminate on the same pair of stepped hubs. | Outward radial lower bounds, including the formed edges, are 9.481 mm from glass, then 2.502, 2.144, 1.598 mm between neighbours and 1.981 mm to the yoke. |
| `bearing`, `crown`, `poise` | Opposed journals along normalized (−.723, .083, .681) with shoulder stations 116 and 141. A six-turn thread leads to a winding head with twenty milled lands. Three gilt fingers hold the central garnet. A curved stay leads from the blind end to the pendant counterpoise. | Each 3.8 mm journal clears its 4.2 mm bore by ≥ 0.398 mm. Each hub seats eight arc ends, all clear of the pin. The crown, inner cage and weight are fixed in this study. |
| `equator`, `guide`, `vernier` | Dial body from radius 159 to 166. The numbered crest adds 0.366 mm. A bronze T rail beneath it is captured by two return lips. Eleven ticks on an ivory register face a 360-division scale. | The nominal 0.30 mm running space gives a continuous mesh lower bound ≥ 0.298 mm. At either software limit the swept sector is ≥ 1.810 mm from its stop body. |

[The 18× experiment](index.html#finish) isolates three decisions. Open the [fired control](plates/fired-register18.webp), [roughness-only trial](plates/finish-rough.webp) and [light probe](plates/finish-fired-strip.webp) before crediting the finish. The [section audit](check_roll.py) checks 1,116 shared knots across 36 seams, all 19,715 fixed pocket floor polygons, 36 diamond contacts and both sides of the 0.115 mm bronze cove.

### Why the travel clears

The equatorial axis is normalized (−.26, .903, .365). Project +Z perpendicular to it for the zero direction. Rotate about the centre by `readingDeg − 26°` using the right-hand rule. Main tick k is at k − 26°. Sliding graduation i is at readingDeg − 26° + 0.9° × i. At 34.6° the sixth line is exactly 5.4° beyond zero. The measured tick centroids for the five settings agree with their intended angles to within 0.001°.

The sweep in [check.py](check.py) encloses all moving vertices in the sector between the two extremes. It excludes unrelated fixed triangles only when a sector plane separates them by at least 1 mm. For the rest, each triangle is bounded in cylindrical radius and axial height. Projection onto a plane normal to the centroid ray bounds its minimum radius from below, even between vertices. The farthest vertex bounds the maximum. These coordinates stay constant during the rotation. Distances between the bounding rectangles give a conservative lower bound for **every** intermediate angle. The separate replay test validates 501 allowed values and compares complete evaluated meshes at the saved settings. It does not claim 501 separate renders.

The connectivity check reaches 404 fixed mesh objects from the socket and 19 from the moving carriage. It excludes the 150 optical elements. Deliberate overlaps remain within fixed assemblies at cast junctions, the socketed ends, applied trim and screw heads. This object-level test does not certify individual fasteners for manufacturing. The thread is modeled geometry. The study does not simulate preload, tolerance stack, torque, dynamic balance, a coupled drive train or tape actuation.

## Design log · 27 December 2026

1. **Stock audit.** Used [the original room at first light](../../frames/0615-off.webp), [the source instrument](../../trial/instrument.py) and [the matched bench control](plates/original.webp). The bent supporting wire for the transit cut through the globe. The large dial had no positive mounting link, the yoke intersected two hoops, and the spindle met the glass in 28 face pairs. The original 240 marks were 1.5° apart. The room's strong point was the silhouette of the two stars, blue bow, crown, counterpoise and low sloping dial.
2. **First rebuilt assembly.** [Workshop pilot](plates/pilot.webp), 700 px at five samples. Separated the hoop radii, enlarged the legible scale, replaced the crossing wire with a curved stay outside the glass, and moved the initial fork clear of the spindle. The two stars read, but broad reflections looked like extra lights and the bronze slider blended into the hoops. A surface audit also found raised lettering and an isolated crown wire.
3. **Bearing and reading pass.** Replaced the through-stock pin with bored hubs, half hoops and captured shoulders. Recessed the glyph bases, seated the wire and added safety abutments. [First register close-up](plates/pilot-register.webp), 870 px at seven samples, confirmed the coincidence at 40° and showed the clipped second star at the top. Both pilot files document superseded geometry or framing. Their exact historical builders are not retained.
4. **Optical and contact pass.** Narrowed the clear belt, recovered the cuts at both poles and used a symmetric reflection ramp on the two wall surfaces. Thinned the transit line so the individual minute points have room. Fitted a bright shoe at the blue arc, rolled the fork inlay edge and made the red point wider against an ivory insert. Raised the detail sightline to isolate the reading. Retested the closed surfaces, both shoulders, outer and inner clearance, all settings and shared materials.
5. **Room correction.** The first full-room pass made the distant side of the equator and the lines in the panelling read through the stars. A translucent blue wash now fades in over the rear cap. Its local mix rises from zero at a depth of 26.1 mm behind the centre to 40% at 71.1 mm. The near side, reticles and star powers stayed unchanged. [Saved checkpoint](plates/first-build.webp).
6. **Room-scale redesign.** The 960 px pilot still looked like a smooth marble on wire hoops. The two independent reviews identified weak depth at the rim and an undersized bearing. [The next trial](plates/mapped-early.webp) added a blue celestial field, warm angular figures and a stepped garnet cheek. The broadest hoop now has real open slots between its two rails, and engine turning runs across the upper land of the main dial. The new cheek spans about 39 px at room width, roughly twice its previous projected width. The first map was too busy and three narrow rows of cuts gave it a frosted edge.
7. **Cut-glass checkpoint.** Broadened the cuts into two staggered rows. The model now forms each facet from a low edge at radius 105.15, an inset bevel and a polished plane. The clear face keeps the primary pair visible. A mottled layer coats the concave rear wall. The two gold constellations follow an 82 mm sphere behind the pair. A faint grid at radius 95 sits among the dust. Moving the right-hand figure inboard and reducing the field cleared most of the overlap. In the last local correction the seeded field retained 264 of its 311 flecks. All retained vertices kept their previous positions. [Preserved bench view](plates/cut-checkpoint.webp).
8. **Physical tests.** The angular mix in the early table let 98.51% of the front shader pass straight through at normal incidence. Kept the five-millimetre wall and luminous pair in place. Tested mesh density first, then refraction with volume absorption and then the thin film. The uncoated window glare obscured the upper constellation. Changed the rendering of the two star cores in a separate pass. Replaced general polishing on metal with object-local machining frames.
9. **Magnification.** The initial ivory numerals sat above the black band. Rebuilt both faces over 39 cut letterforms and 371 graduated pockets, with the paint below the lip of each recess. Added the lathe frame to both cheeks of every slotted screw and refined the cutting pitch. Tested the jewel with a transparent red body over its existing stepped seat.

10. **Blue scale and upper lip.** Saved the [last complete bench build](plates/fired-transit.webp), [reading](plates/fired-vernier.webp), [25 mm detail](plates/fired-dial.webp) and [registered 18× view](plates/fired-register18.webp). Adding roughness alone blurred the wire highlights and left the three measured blue zones less than one luma level apart. Traced the mirror direction at 40° and put a strip light there for one diagnostic image. The final rig retains the original room lights. See [the recorded light and profile experiments](INVESTIGATION.md) and [the new reference materials](PHYSICS.md#a-light-that-misses-the-blue-scale).

11. **Lower rule and lozenges.** The [first blue glaze](plates/glaze-register18.webp) left the ivory portion flat and the upper lozenge orange. Tested four polished shoulders, then retained the finer grain on the pins and screw lands. The [small ivory roll](plates/register18.webp) now curves through the lower three figures without moving the reference stroke. The completed upper has 1,819,324 evaluated triangles and all 573 identities. Check the [5× camera](plates/register5.webp) and the [whole instrument](plates/transit.webp).

### First controlled method trials

The following comparisons preserve the earlier optical checkpoint. The local Concepts catalog was queried again for the second brief before setting the treatments. The method IDs below are the catalog IDs. The study renderer can remove a treatment for inspection. This diagnostic switch is outside the three production controls.

| Treatment | Controls | Revised | What to inspect |
| --- | --- | --- | --- |
| `height`, `specular` | [Bench](plates/method-transit-without-facets.webp) · [Room](plates/method-detail-without-facets.webp) | [Bench](plates/method-transit.webp) · [Room](plates/method-detail.webp) | Compare a continuous surface with the physical lands and their optical finish. The cut shoulder separates the wide lower-right highlight into dark blue facets and bright bevels. Relief and finish both changed. |
| `hierarchy`, `noise` | [Bench](plates/method-transit-without-quiet.webp) · [Room](plates/method-detail-without-quiet.webp) | [Bench](plates/method-transit.webp) · [Room](plates/method-detail.webp) | The rightmost gold point is now legible above the 50–60° marks. A soft window reflection is still visible behind it. |
| `wear`, `roughness` | [Uniform gilding](plates/method-crown-without-wear.webp) | [Burnished lands](plates/method-crown.webp) | A touch finish on 21 visible pieces. The light crests and darker valleys separate the flutes on the winding head. All meshes remain identical. |

Pairs use the same view, lights, station, sampling and encoding. The bench proofs are 736 × 736 at eight samples. The room proofs use the same 396 × 324 border of the native 960 × 540 gate at nine samples. The crown proofs are 846 × 564 at ten samples. The two glare and sky comparisons use the same revised image. For the little gold figure on the right, `check_views` measures the average absolute contrast between adjacent pixels in fixed windows. It fell from 33.42 to 21.86 on the bench and from 32.08 to 31.17 in the room. The measure includes the gold lines and the window reflections too. It describes local activity and cannot establish legibility on its own. `check.py` compares the evaluated deltas, including vertex containment after masking the flecks. The two early pilots and the historical checkpoints above document design evolution. Multiple variables changed across those images.

### Comparison with the clock and gauge studies

The [wrist mechanism](../../../../../../output/nocturne/Wrist-instrument.webp) uses the contrast between a dark dial, a light hand and a ruby pivot to make the reading survive ornate edges. The [station lens](../../../../../../output/nocturne/Station-lens.webp) makes the retaining hardware legible against a bright optical centre. This study borrows the stepped seats, eased screw slots, small red accents and alternating satin and polished edges. Its hierarchy is different. The binary and cobalt meridian come first, the moving ivory rule second. The crown only locks the cage visually. The moving vernier is the functional demonstration, in place of the gauge's meshing train. The gauge's 48 px test conveys hand direction. Here tenths require the detail view or the saved value.

The initial Studio Concepts choices were `pbr`, `contact` and `specular`. The two inspection rigs test the metal against enamel, the seated shadow under the fork and the way bright bars move across the reading. The plate series uses AgX, Medium High Contrast, seed 23 and a fixed 425 mm horizontal field at the centre for whole-instrument comparisons. The bench uses selected first-light panels, a slate backdrop and two local returns at +0.65 EV. The [room view](plates/room.webp) uses the production camera and the complete 06:15 lamp-off rig from [model.js](../../model.js), +1 EV. The two contexts intentionally have different lighting.

## Reproduce from Studio

Use an already prepared Studio checkout, Blender 5.2.6 Python modules, Pillow with WebP, NumPy, Node and the installed Studio test browser. See [renderer setup](../../../composer/RENDERER.md). This session used a local Python 3.13 environment and the already installed Blender runtime. Run these PowerShell lines in `desk/materials/studio`. Stop at the end of this first block to check the model, saved images and viewer. The last two Python checks read the existing plates. They cannot certify the appearance of an edited builder.

```powershell
$python = (Get-Command python).Source
$blender = (Resolve-Path '.work/blender').Path
# Substitute the installed Studio Blender module root when kept elsewhere.
$env:PYTHONPATH = "$((Get-Location).Path);$blender"
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONIOENCODING = 'utf-8'
$work = New-Item -ItemType Directory -Force -Path '.work/study-star_glass'
$env:TEMP = $work.FullName
$env:TMP = $work.FullName
$env:BLENDER_USER_RESOURCES = Join-Path $work.FullName 'user'

& $python -B -m scenes.studies.star_glass.check
& $python -B -m scenes.studies.star_glass.check_physics
& $python -B -m scenes.studies.star_glass.check_roll
& $python -B -m scenes.studies.star_glass.check_dial
& $python -B -m scenes.studies.star_glass.check_views
node scenes/studies/star_glass/check-page.cjs
```

### Make a temporary rendering

Use the [shared device launcher](../../../composer/RENDERER.md#render-device). It queues GPU work and reports the active card. The first example works from defaults. The second uses a file exported from the study page. Both write to scratch.

```powershell
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render transit --width 700 --samples 5
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render transit --settings .work/study-star_glass/star-glass.json
```

### Replace published plates

These commands overwrite the named WebPs used by the app. Run them only when replacing a comparison set. Match the backend of the existing series or start a separate series. A change to a selected builder also changes the [combined room inputs](../../edition/RENDERER.md#check-and-render).

```powershell
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render transit collet dial vernier crown seat knurl crystal opal --samples 32 --threads 4 --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render original west east brass prism --samples 32 --threads 4 --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render room --samples 24 --threads 4 --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render room --joint --threads 4 --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render room --register --threads 4 --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render transit room crown --proof --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render transit room --proof --omit facets --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render transit room --proof --omit quiet --plates
& $python -B -u -m cycles_device -m scenes.studies.star_glass.render crown --proof --omit wear --plates
```

The [physical test notes](PHYSICS.md) cover the separate variants and how to reproduce them. The command with `--settings` assumes the exported file exists. Without `--plates` the renderer saves PNGs under `.work/study-star_glass`, including `custom-full.png` for new settings.

The local `--plates` option re-encodes the named study WebPs at quality 94. The first five commands leave the method proofs intact. The last four combine `--proof` and `--plates` to replace all eight `method-*.webp` comparisons. The historical pilots stay intact. The room render uses a disposable, freshly prepared room and replaces its local copy of collection 02. It never writes to the original frames directory.

The six whole instruments use 1152 × 1152 and the eight close bench views use 1152 × 768, all at 32 samples. The room plate uses 1664 × 936 at 24 samples. The 18× registered comparison uses the supplied 12-sample inspection condition. Set `NOCTURNE_DEVICE` to `CPU` to replay an existing CPU series through the launcher. Compare the original and revised rooms for framing, clearances and legibility. GPU and CPU sampling, denoising and image compression can affect individual pixels.
