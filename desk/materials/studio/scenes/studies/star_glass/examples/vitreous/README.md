# Glass over silver

[Inspect the plates](index.html) · [Study controls](../../README.md) · [Investigation](../../INVESTIGATION.md)

[First dial](../../../../inventory/proofs/glass-scale-early.webp) · [Earlier coat](plates/coat-dial.webp) · [Separate glass](plates/enamel-dial.webp) · [Section](plates/section.webp) · [Room](plates/room.webp)

[Open the first comparison at 18×](index.html#first) · [Phone](index.html#first-phone) · [Matched pair](index.html#matched) · [Full room](index.html#observatory)

The most useful test was to remove the cobalt while keeping all the surfaces in place. If the pattern remains on the silver, the outer polish can reflect the room independently of the design below it. The [comparison](index.html#lightpath) uses the **same dial** with and without absorption.

## Why the blue was flat

The first dial in the inventory was nearly black and very even. The subsequent coated version had a real curved face and cut-in numerals. It represented the colour of the polish with Principled Coat Tint over a metallic base. On the [earlier image](plates/coat-dial.webp), follow the two sides of the 0. Both sides see almost the same surface, with one broad blue reflection over the top. At phone size the fine turning disappears.

A silver pattern under a polished transparent surface offers two independent things to follow. The room reflects across the glass. Light that passes through it reaches the cut flanks and returns through different depths of colour. [Fondation Haute Horlogerie](https://www.hautehorlogerie.org/en/watches-and-culture/watchmaking-knowledge/encyclopedia/wonders-of-enamel) describes flinqué work on engraved grounds. [Czapek](https://www.czapek.com/enamel) describes the combination of patterned silver and coloured enamel. [The Met’s gold chapter ring](https://www.metmuseum.org/art/collection/search/194067) shows how a clear reading can coexist with a translucent blue field. Those examples informed the construction. All the tool paths and dimensions in this model were designed for this instrument.

## Where the light travels

1. The outside face is a closed glass ring with a [Glass BSDF](https://docs.blender.org/manual/en/5.0/render/shader_nodes/shader/glass.html), white transmission, multiscatter GGX and index 1.515. It has a slight polish ripple. The silver's turning marks do not alter this outer normal.
2. Colour comes from a homogeneous absorbing medium. [Cycles](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/volume_coefficients.html) uses the channel coefficient `(1 − Color) × Density`. In these millimetre coordinates, the chosen coefficients are **(3.25, 2.035, 1.05)** per mm. The ideal straight return at thickness `t` transmits `exp(−2 × coefficient × t)` before interface losses. [Transmittance](https://pbr-book.org/4ed/Volume_Scattering/Transmittance) depends on the distance along the actual ray. A pixel can include more than one such path.
3. The silver is a second closed solid with its own machined surface. Inside the enamel a ray reaches this silver before it reaches the buried back of the glass. The two solids overlap by 3 µm radially through the field, tapering to zero at the two shared perimeter seats. This small, **intentional numerical overlap** avoids coincident triangles and a false air layer. The active coloured depth ends at the metal. Glass has no tint on the surface, no emission and no buried metallic material. Both the reflected pattern and the exposed blank in the cutaway are the actual silver object.
4. Silver returns the room according to the shape of the cut and an anisotropic finish. The machined pattern has real slopes. Finer tool traces are bump and roughness. The model uses RGB absorption and three optical samples for the exposed silver. The enamel coefficients are design estimates. There is no measured kiln sample or full spectral calculation.

## Controlled observations

The trials below use the original 06:15 observatory with the reading lamp off. The retained room pieces are the original press, book and lamp. The instrument reads 34.6°. The 896 × 640 region starts 362 px across and 18 px down in the 18× camera. A 32 px guard on each side protects the reconstruction at the edges. Blender 5.2.6 LTS, Cycles CUDA, 32 samples, seed 23, six bounces, three glossy and five transmission bounces, fixed sampling, AgX Medium High Contrast at +1 EV and CPU OpenImageDenoise stay the same. The procedural sky is stored as linear EXR when reusing the room. Trials change only the surfaces and section indicated. The inventory image is an older reference. The left image labelled Earlier coat in the main comparison is a fresh control on the same renderer as the new dial.

* [Existing coat](plates/coat.webp) → [first separate layer](plates/plain.webp). The metal was visible but the colour was nearly black. The open pad beside 40 fell from 39.2 to 8.2 in 8-bit display luma. This change introduced the separate solids, index, absorption and metal finish together.
* [First layer](plates/plain.webp) → [clear glass](plates/clear.webp). Set each absorption coefficient to zero. The same pad rose to 131.5 and the brushed background looked pale silver. The white figures lost contrast. The backing did receive light.
* [First layer](plates/plain.webp) → [deep cuts](plates/chase.webp). A 0.031 mm cut produced skinny blue lines over a nearly black ground. Lowering the coefficients from (3.96, 2.29, 0.87) to (2.65, 1.04, 0.21) gave [this result](plates/pale.webp). Even the lighter blue behaved like separate threads on cloth.
* [Straight buried contact](plates/plain.webp) → [index 1.0 refraction](plates/unity.webp). Changing just this interface moved the blue probe from 8.2 to 8.4. The second version also looked too dark.
* [First layer](plates/plain.webp) → [bonded silver](plates/foil.webp). Keep the outside, silver shape, glass absorption and room fixed. The early version traced through a white Transparent BSDF on the buried side to the solid behind it. Give the contact itself the matching silver BSDF. The broad blue returned. This comparison isolated a rendering sensitivity at the buried boundary. It did not establish the precise integrator cause.
* [Bonded silver](plates/foil.webp) → [deep cuts in bonded silver](plates/fret.webp). The 28 passes spread bright lines across the whole ring. They interrupted the counter of the 0. Useful proof of the effect of working the silver, too strong for a readable dial.


### Separate silver and glass

[Silver on the inner boundary](plates/foil.webp) → [two solids](plates/fused.webp). The metallic surface moved to the blank. Its position stayed fixed while the hidden closure of the glass moved 3 µm behind it. The absolute difference between the two lossless images averaged 0.069 of a display step per RGB channel. 99.70% of channel samples were within one step. The largest difference was 33. Both looked alike overall, but only the second construction lets the actual silver take the reflection without copying its shader onto the glass. The cutaway and the chosen dial use the second construction.

### Reading the normal correctly

The earliest wave trials sampled a cut at six points per period, then divided the radial feed per **period** by the measured axial interval per **sample**. That inflated the normal slope by about six. The later narrow field version made the same error at eight points. The geometry was at the stated depth. Its highlights suggested a much steeper cut. Those stages are kept as negative controls. Do not infer the best physical depth from them.

* [Early cut](plates/fret.webp) → [steeper glass return](plates/turn.webp). The top roll changed alone. A narrow bright reflection traced the lip over the number. The buried ridges still dominated the reading.
* [14 µm](plates/silk.webp) → [8 µm](plates/soft.webp). The second version also adjusted metal finish, cobalt and excursion. Reducing the depth alone had already broadened some of the highlights. A smaller setting is not sufficient evidence for a better finish.
* [8 µm](plates/soft.webp) → [rim and markers](plates/soft-all.webp). A gold rim on the marker and a small channel inside it became visible. The lip showed finer brass turning. The full-width engraving demanded too much attention even between the short graduations.
* [Exaggerated 3.2 µm field](plates/reed-all.webp) → [true derivative](plates/true-reed.webp). The second version differentiates both tool advance and cut depth per period. The two turned dividing lines and quiet band under the graduations are common to both.
* [Opposed cutting at 2.2 µm nominal](plates/grain-all.webp) → [16 µm nominal](plates/cross.webp). With the physically computed slopes the shallow tool almost disappeared under the dyed glass. The deeper tool was visible inside the counter of the zero. Opposed courses give wider and narrower cuts. The depth scales with the instantaneous width to maintain the cutter angle.

* [True derivative](plates/true-reed.webp) → [17.5 µm sweeping cut](plates/wave.webp). The open field’s display-luma standard deviation rose from 2.9 to 7.5. The longer, parallel waves still had a textile quality on the phone.

### Cutting the actual blank

[Opposed courses](plates/cross.webp) → [separate metal and blind seats](plates/inset-cross.webp). The new construction replaced the silver skin with the silver solid. The 36 gold markers acquired fitted recesses, each 0.190 mm deep with an eased mouth and a curved base. Each floor has 32 triangles in common with its marker. Both photographs show the dark rim around the gold. On the seated version the edge rolls with the glass.

[Flat under the minute track](plates/inset-cross.webp) → [a 0.145 mm hollow](plates/hollow.webp). Only the underlying silver changes. The surface over the graduations remains cylindrical. A tool traverses from −7.45 to −5.25 mm, then returns to zero depth at −1.47 mm. Two small pads between the short graduations shift from 39.2 and 41.7 to 24.4 and 46.5. The number field stays at 35.0. That broad light return survives reduction better than another line of engraving. This became part of the selected model.

[Four samples per oscillation](plates/barley-lo.webp) → [eight samples per oscillation](plates/barley.webp). A new 288-lobe pattern and 11 courses make shorter cells, similar to a barleycorn. In this pair the same path was cut into both silver meshes, first with 1,152 and then with 2,304 columns. There were 1,230,470 and 1,861,766 evaluated triangles respectively across the fixed equator. The absolute RGB difference averaged 0.35 levels over the plate and 1.01 in the open rectangle at x 569–671, y 243–305. The higher count reduced faceting of the exposed cuts. Both versions looked close at the registered view. Sampling alone was a weak lever for changing the overall surface.

[Denser blank](plates/barley.webp) → [same cut with the hollow](plates/barley-dish.webp). This repeats the minute-track experiment under the shorter, alternating cuts. The paired cuts are easy to see near the lozenge. The lower return gives the marks their own strip of light. The higher detail blank with the hollow has 2,000,006 evaluated triangles across the fixed equator. Part of that total is the closing surface hidden under the silver.

### Light paths

[The original mirror-ray audit](../../../../edition/qa/REFLECTIONS.md) and [sampling study](../../../../edition/qa/SAMPLING.md) concern the earlier instrument. For this test, [paths.py](paths.py) takes the dawn panel transforms from the room and sweeps a local polished normal at 40°. At the shoulder a mirror sees the linen return from 11.3°, the desk sky from 26.4° and the vault from 32.0°. After entering the locally cylindrical lower glass, an ideal reflected ray can reach the same panels at silver slopes starting around 7.7°, 17.3° and 20.3°. At a point inside the numbered strip, 2.1 mm along the spindle, steering a silver facet to around 15–23° can bring the reflected desk sky into view. These are geometric directions only. They omit occlusion, the short lateral travel through the glass and microfacet spread.

The polished return over the numerals removes the last 0.321 mm over an axial run of 0.805 mm. Its local slope reaches 32.1°. At the minute track the long side of the silver hollow reaches about 5.9°. A perfectly smooth reflector at that slope would miss the linen. The actual rough metal admits many directions. The matched render measures the joint effect of this turning and the longer absorption path.

### Polish and absorption

[Ground finish](plates/barley-dish.webp) → [polished glass](plates/barley-dish-polish.webp). The finer surface has long, broken polishing marks near the margin. A larger undulation now modulates the reflection at the upper edge. Small pits are confined to the dielectric normal and roughness. [A description of stoning and firing](https://www.ganoksin.com/article/enameling-applications-and-preparation/) informed the treatment. A separate set of embedded bubbles was unnecessary.

[Polished glass](plates/barley-dish-polish.webp) → [bright-cut silver](plates/barley-dish-bright.webp). The engraved silver carries an attribute derived from how much material was removed. It reduces roughness by up to 0.122 in a cut. The covered silver kept its satin grain. Some areas **darkened** as the lobe narrowed. In this part of the room a better mirror can reflect more of the dark floor.

[Bright-cut silver](plates/barley-dish-bright.webp) → [lighter cobalt](plates/barley-dish-azure.webp) → [clear glass](plates/barley-dish-water.webp). Only the volume absorption changed. On the clear setting the metal showed pink and blue reflections from the room and the ivory almost disappeared into them. The internal cuts remained visible in all three. This is a useful diagnostic when the blue appears painted.

### Silver as a conductor

The first silver trials use a Principled metal. The physically parameterised trial uses [Blender’s Metallic BSDF](https://docs.blender.org/manual/en/5.0/render/shader_nodes/shader/metallic.html) in Physical Conductor mode with multiscatter GGX. The three samples of silver’s complex index are from [Johnson and Christy, 1972](https://doi.org/10.1103/PhysRevB.6.4370) as tabulated in [RefractiveIndex.INFO](https://github.com/polyanskiy/refractiveindex.info-database/blob/main/database/data/main/Ag/nk/Johnson.yml), described by [Polyanskiy, 2024](https://doi.org/10.1038/s41597-023-02898-2).

| Nominal channel | nm | n | k |
| --- | ---: | ---: | ---: |
| R | 659.5 | 0.05 | 4.483 |
| G | 548.6 | 0.06 | 3.586 |
| B | 450.9 | 0.04 | 2.657 |

Both parts of the index are divided by 1.515 at the glass contact. The rear of the blank uses the air values. In the inspection view the renderer returns the exposed sector to the air values, leaving the buried part alone. See [Fresnel reflection](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) and [the shader wiring](silver.py). This k is dimensionless. It is separate from the enamel’s attenuation per mm.

### Tool depth and the tips of the cuts

[Variable depth](plates/barley-dish-bright.webp) → [fixed depth](plates/level.webp). Both setups put the tool 23.5 µm down at the mean width. In the first setup, the tool lifts when neighbouring paths approach. In the second it stays down. A narrow tip then has a steeper polished face. The display-luma standard deviation in the open patch rose from 7.9 to 11.1. A line of small glints replaced part of each soft band.

[Fixed depth](plates/level.webp) → [physical conductor](plates/argent.webp). The conductor changed the open field from 31.7 to 32.9 levels. It preserved the glints. This is a small difference next to changing the actual slope of each cut. The conductor was retained to represent the silver in glass and in air separately.

[23.5 µm](plates/argent.webp) → [16.5 µm](plates/argent-soft.webp). The 16.5 µm cut left the number very clear but lost the tips at reduced size. [20 µm and a lighter cobalt](plates/argent-azure.webp) preserved narrow flashes without crushing the shadows. This last trial changes both the absorption and tool depth. The material itself can be isolated in the [clear](plates/flinque-clear.webp) and [blue](plates/flinque.webp) exposures of the finished dial, with the moving rule in place.

The selected tool makes 288 periods around the ring. Eleven alternating rows cover 6.51 mm. The excursions of 0.218 mm occur in opposing directions, with a 0.105 radian advance from row to row. Each undulation spans eight angular intervals and each row has eight axial intervals. The tool leaves two circular dividing cuts where the field meets the hollow. The roll of the glass, gilded rims of the lozenges and moving rule remain independent of these paths.

### The moving scale

A [pocket sextant at Royal Museums Greenwich](https://www.rmg.co.uk/collections/objects/rmgc-object-43360) has a silver vernier on a brass instrument. That pairing suggested a way to distinguish the reader, where the marks must be dark, from the luminous blue chapter ring. These four patches hold the upper scale at the same early separate-glass setting. They start at x 654, y 392 in the full 18× frame and use 32 samples.

* [Existing carriage](plates/rule-inset-cross.webp). The broad, even insert and the straight cut near the screw looked like the edge of a paper label. The screw had a single broad rim.
* [Turned seats and brass](plates/rule-reading-original.webp). The original insert remains. Each new ferrule has 192 samples around the spindle and 23 axial stations. Two bright edges catch the light independently. The intervening groove and the narrow sheltered strip near the seat stay dark. The screw remains the original blued steel.
* [Ivory trial](plates/rule-reading-ivory.webp). The mottled white surface showed more detail but interrupted the smooth reflection. The median difference across the small roll fell from 11.8 to 5.2 display levels.
* [Satin silver](plates/rule-reading-silver.webp). The roll gives a 19.3-level change, and the directional grain continues under the 10. The register uses an opaque satin metal approximation with a thin surface finish. It is separate from the conductor under the blue glass. The blade, engraved numbers, black graduations, red pointer and handwheel geometry stay fixed. The closer ferrule clears the end face by about 0.059 mm.

## What was measured on the selected assembly

The optional [builder](study.py) selects `flinque`. It combines the `argent-azure` fixed face with the `reading-silver` carriage. The [coated control](plates/coat-dial.webp) and [finished instrument](plates/enamel-dial.webp) share the same 18× room camera, 64 samples, original rig and exposure. [Measure the images](measure.py) or inspect the [per-frame record](evidence.json). The paired trial crops at 32 samples compare one construction detail at a time.

| Test | Result |
| --- | --- |
| Evaluated fixed equator | 82 pieces and 578,222 triangles on the control. 83 pieces and 2,000,006 triangles with separate enamel. |
| Two closed solids | The glass has 856,782 triangles. The silver has 709,632. Both have consistently wound edges. |
| Fitted surfaces | 686,592 corresponding buried triangles, 4,608 common perimeter vertices, measured overlap 2.965–3.034 µm. The only intersecting triangle pairs are at the two shared edge seats. |
| Glass over the field | 20,844 radial rays measured 0.42638–0.69138 mm from the free face to the actual silver. Median 0.51647 mm. |
| [Through the bevels](index.html#trace) | 783 more stations crossing the entire width at 42.55°. The enamel thins to 0.254 mm within 5 µm of each edge. The silver behind it ranges from 0.435 to 0.796 mm. |
| Direct two-pass transmission | At the measured extremes, (6.26%, 17.63%, 40.84%) and (1.12%, 6.00%, 23.41%) in RGB. These are path estimates before Fresnel losses. |
| Tool flanks | 126,720 slopes checked against five-point secants. Largest angular residual 0.292°. |
| Exterior | 36 sector seams with 1,116 checked stations. Peak radius 166.366 mm. Largest outside normal error 0.056°. |
| Settings and fills | 1,152 matching bearing triangles under 36 gold markers. 19,715 matched inlay floor polygons under the numbers and 360 divisions. |
| Vernier | 0.24997 mm between the red index and the black zero. Closest edge of the two screw ferrules clears the end face by 0.05937 mm. |
| Assembly | 574 uniquely identified parts. Both spindle bearings clear by at least 0.3986 mm radially. The lower press, spindle, seal and gasket retain their seats. |
| Motion | At least 0.34996 mm axially between the new fixed ring and reader. The lower bound across the complete 0–50° sweep is 0.29861 mm, with 1.81076 mm at the nearer stop. |
| Reading | At 34.6° the sixth small division agrees with 40° to 0.000007°. |

The [geometry check](check.py) evaluates the meshes after modifiers, checks the active shader connections and cuts the disposable section on request. The [motion check](motion.py) calls the original continuous envelope and seating checks on this assembly. Deliberate contact at the metal interface and at inlay seats is distinct from moving clearance.

## At reading distance

| Image | Field P10–P90 | Field SD | Gap to 40 | Lower return |
| --- | ---: | ---: | ---: | ---: |
| [Earlier coat at 18×](plates/coat-dial.webp) | 36.4–42.0 | 2.1 | 134.6 | −12.4 |
| [Enamel at 18×](plates/enamel-dial.webp) | 23.5–46.8 | 11.4 | 122.1 | +26.5 |
| [Earlier coat at 390 px](plates/coat-phone.webp) | 37.3–41.2 | 1.5 | 125.8 | −12.6 |
| [Enamel at 390 px](plates/enamel-phone.webp) | 24.7–51.0 | 10.3 | 108.1 | +25.7 |

These are display-luma levels on a 0–255 scale. Field is the same open area between 40 and the right marker. SD is standard deviation. The gap is the tenth percentile in the lit part of the 40 minus the ninetieth percentile on that blue field. One foreground mask from the control provides 6,885 samples at full size and 352 at phone size. Lower return is the signed change from a small pad at the bottom of the silver hollow to one nearer the edge.

The busier silver costs some contrast. At phone width the field still separates from the 40 by 108 levels in this test. The next cut does not run beneath the short graduations. Their wider strip of light is easier to distinguish at small scale. These measurements locate visible differences. They do not measure realism.

At [2×](plates/whole.webp) the glints soften and a bright reflection crosses the scale near 70°. At the [normal desk distance](plates/room.webp) the cuts mostly merge. The silver rule, brass and two stars remain distinct. The tenth is for the close view. The whole instrument was also reduced to 560, 360 and 240 px. Median star brightness above its own surround was 192.5 / 199.1, 190.7 / 197.9 and 186.2 / 199.4 levels for the two stars respectively.

## Inspection under the original room lights

At [5×](plates/enamel-joint.webp), the little brass rims around the two screws and the machined paths are visible in the same frame as the two star centres. Compare the [coated control](plates/coat-joint.webp). The [wrist mechanism](../../../../../../../../output/nocturne/Wrist-instrument.webp) provided a useful limit for this amount of detail. Its pale marks stay clear even where the bezel is cut most densely. The [station lens](../../../../../../../../output/nocturne/Station-lens.webp) shows a different finish on the retainer and on the glass. Here the silver receives cuts, the rim has two different turns, and the polished glass carries a broad reflection over both the pattern and the light marks.

The [11.8 mm view](plates/macro.webp) reveals a dark offset of the figure on the engraved metal. The metal sits more than half a millimetre behind part of the figure. The ivory fill is actually recessed in a 0.115 mm pocket. Its outside surface is 0.035 mm below the opening. The [glare test](plates/rake.webp) moves the eye until the original warm strip crosses the face. The strip obscures part of the counter of the zero. This is a useful stress test of the finish, a poor position to read the scale.

The [25 mm intact view](plates/intact.webp) and [bisected view](plates/section.webp) share a camera. The open part of the silver retains its pink and blue room reflections. Its cuts continue behind the glass. The edge of the glass appears narrow because the camera sees the front of the layer and its cut edge together.

### Measuring the glass independently of its reflection

The [interactive gauge](index.html#trace) uses the [same section](qa/profile.py) as the cutaway, taken on the intact meshes. At each station, the first intersections from outside give the glass and the top of the blank. A ray from inside locates the back of the silver. Subtracting these radii excludes the hidden numerical overlap. The slider follows these readings in 20 µm steps. The blue and silver in the drawing identify boundaries and carry no lighting data. Both axes have equal scale.

Between the chamfers this trace reads 0.4264–0.6912 mm. The turned underside of the short divisions has 0.570 mm of enamel at −5.255 mm. The engraved field has 0.558 mm at +2.105 mm. At each end the last 0.18 mm is lapped. The first six readings outside the original 0.30 mm lower bound were all on those two bevels. They remain in the gauge. The [check](qa/profile.py) verifies the bevels and the face separately.

## Reproduce the study

Run the following from the Studio directory with its prepared [Blender environment](../../../../../composer/RENDERER.md). The optional builder wraps the original Star glass. Switch only the call that constructs the mount in a disposable scene. The fixed press and tape still come from the room.

```python
from scenes.studies.star_glass.examples.vitreous import study

# Inside the existing 02 · Star glass collection with the caller's materials.
instrument = study.build(m)
```

All existing settings retain their original meaning. For example, `study.build(m, {"readingDeg": 17.3})` places the reader at 17.3°. Use a fresh assembly for each call. The default `ink` scale gives the new glass and silver. Choosing `brass` intentionally selects the existing solid brass instrument without the separate blank. The `cut` setting accepts `table` and `prism`. Unknown keys and readings outside 0–50° in 0.1° increments fail before geometry is built. No light, camera or shared material is changed by the builder.

```powershell
$study = 'scenes.studies.star_glass.examples.vitreous'
python -B -m cycles_device --probe
python -B -m "$study.check" --section
python -B -m "$study.motion"
python -B -m "$study.motion" --reading 0 --cut prism
python -B -m "$study.motion" --reading 50 --scale brass
python -B -m "$study.paths"
python -B -m "$study.measure"
node scenes/studies/star_glass/examples/vitreous/check-page.cjs

python -B -u -m cycles_device -m "$study.render" coat dial joint
python -B -u -m cycles_device -m "$study.render" selected dial room whole joint
python -B -u -m cycles_device -m "$study.render" selected macro rake patch intact section
python -B -u -m cycles_device -m "$study.render" flinque-clear patch
python -B -u -m cycles_device -m "$study.model"
python -B -m "$study.qa.profile"
python -B -u -m cycles_device -m "$study.render" barley-dish-water patch
python -B -u -m cycles_device -m "$study.render" barley-dish-azure patch
python -B -u -m cycles_device -m "$study.render" reading-silver rule
```

For a standard standalone installation, `.\run.ps1 -m "$study.render" selected dial` also uses the shared device launcher. The commands above expect a Python environment with Studio and its prepared Blender modules on the module path. The launcher selects an available GPU by default and queues each exposure. For an exact series, keep the same backend throughout and check the active device in the log. This series used CUDA. A different renderer, driver or denoiser can produce small pixel differences.

Files go under `.work/study-star_glass/vitreous/live/`. Use the trial name in the [image record](evidence.json) and its view, for example `level patch` or `reading-ivory rule`, to replay an intermediate. The two 18× full images use the 88 × 64 room region at (388, 302). The comparison area in each is 1,584 × 1,152 pixels. The two 390 × 284 images are Lanczos reductions. The 5× pair uses 222 × 194 room pixels at (332, 188). The whole instrument uses a 2× registered gate with an extra 18 room pixels of headroom. The full room keeps the original 1,664 × 936 camera.

The section command is destructive only inside that disposable worker. It cuts and caps the glass at 42.55° and removes its fills and markers on that side. The silver stays in place. Always put `section` last when rendering multiple views. The earlier `coat` version has no separate glass to cut. Only the section and the deliberately repositioned close cameras change the inspection conditions. All the displayed comparisons use original local renders. Full-room and 5× views are encoded as high-quality WebP. The measurement crops, both 18× images, both phone images and the construction views preserve their RGB samples losslessly.

## Open the actual materials in Blender

The optional [model export](model.py) writes `Star-glass-flinque.blend` in the same scratch directory. It preserves any file already at that path. The file reopens with the same geometry, floating-point sky and lighting. All five images are packed. The mesh numerals no longer depend on a font.

After exporting, `qa.profile` writes `profile-data.js` beside the model. Compare it with the [viewer data](profile-data.js). A 32-sample patch rendered after reopening the file in a fresh process differed from the new build by 0.000056 of an 8-bit RGB level on average. No channel changed by more than one level.

Choose **02 · Dial 18×**, **03 · Enamel** or **04 · Instrument** in the scene menu. Each has its own camera but shares the same meshes and materials with **01 · Observatory**. Render with F12. The interactive gates omit the extra 32 pixels of margin used for denoising in the study.

Select the glass in the Outliner and open its material in the Shader Editor. The `Cobalt in the glass` node supplies absorption. Temporarily set its Density to zero and render again. The engraved silver remains. Restore 3.25 before judging the blue. The `equator.silver` object has separate material slots for the silver against glass and the side in air. The `Cut` attribute controls the polish of a cut. The geometry supplies its depth and angle. Removing the glass object by hand will expose an interface calculated for silver against glass. Use the section command to inspect it with the correct index for air.

## Further inspection

The [edge and lettering comparisons](qa/index.html) reopen the same packed room for each test. A straight polish at the lip gave a broader but more uniform streak of light. Rounding just the white fill had little effect on the reading. Giving the opening and inlay the same finer subdivision did make a measurable difference to the form of the [upright of 10](qa/index.html#one). The longest original stroke follows a chord across the curved face. It reaches 88 µm from the ideal profile, even though both solids touch. The recut trial brings the maximum below 0.2 µm on the sampled edges. Its middle shifts six pixels under a 9.9 mm inspection camera.

The [extra views and checks](qa/README.md) include the less successful cuts and a comparison of the room reflection as the glass polish changes. The [combined result](qa/index.html#together) is available separately in the [precision example](qa/precision.py). These experiments run on copies. The study builder and its original packed file keep the reference construction.

## Scope and limits

The colour and polish are design choices for this light. The model omits refraction dispersion, chemical diffusion at the glass–silver interface, individual inclusions, and changes of shape on cooling. The silver optical values approximate bulk metal at three wavelengths. The rest of the hardware uses artist-set Cycles finishes. The contact tolerance and the meshed inspection cut are rendering details. The images supply no tolerance study of a real firing or proof of manufacturability. This is an isolated study. It does not update a packed edition or alter any previously published image.
