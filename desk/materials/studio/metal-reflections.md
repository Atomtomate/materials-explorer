# How brass should catch the room

Independent rendering study for [Nocturne’s metal trials](index.html#metals)

The [subsequent lighting experiment](reflections/index.html) compares six settings with the same handled brass. [Measurements and observations](reflections/README.md) include the angled plaque and the moving grip.

**Keep the metal reflective underneath. Give wear a location, a direction and a reason.** The next lighting study should try a room with something interesting for the metal to reflect. The texture study can proceed under the existing window. On this drawer I would use the “In use” shader as the next working model, retain the clean control, and leave the heaviest deposits switched off by default.

## What the four renders reveal

These are the same fittings from a single viewpoint. Compare the left shoulder of the handle, the ribs in its centre, and the large flat space between the screw heads. The [photographs and credits](realbrass.md) give an independent way to judge the result.

| Study | Observation | Decision |
|---|---|---|
| [Clean](plates/coupon-bare.webp) | Bright slivers follow the curving leaves, while the central face is almost one colour. | Keep this control. A broad, flat face under an orthographic camera can reflect almost the same direction across the entire plate. |
| [In use](plates/coupon-touch.webp) | Spots break up the plaque. The ribs on the grip are cleaner than the material around the screw heads. The leaves still reflect a strong white strip. | Best starting point for a working cabinet. Check the nearly white leaf tips and the vertical wipe on the right half of the label under another view. |
| [Stored](plates/coupon-stored.webp) | Dense brown-black spots compete with the engraving area. The grip is still bright. | Useful for an object polished over years and put away. A genuinely untouched fitting needs a separate history for the grip. |
| [Cabinet trial](plates/coupon-rub.webp) | Warmer and darker than “In use”. A comparatively uniform brown field fills the label. | Keep for comparison. The map contains useful locations for wear but its colour and metalness both suppress reflection. |

Use the [full cabinet](index.html#cabinet) to see how “In use” reads across the whole instrument. The [earlier cabinet trial](plates/module-rub.webp) keeps the darker treatment. The controls above change the brass and plaque. Gold, bronze and other parts can still carry their earlier surface effects. The clean view is a control for those two materials only. The change from clean to “In use” introduces bump, varying roughness and deposits together. The change from “In use” to “Stored” isolates the change in coverage much better.

## Which reflection map would help?

The phrase can mean three different things. They belong at different points in the process.

| Input | Coordinates and job | Use here |
|---|---|---|
| HDR panorama or reflection probe | A direction into the room supplies incoming light. A probe approximates the room at one location. | Try a high dynamic range room or build nearby reflecting surfaces for the next lighting pass. |
| Roughness, normal and coverage maps | Coordinates on each part determine how its surface redirects that light and which material is exposed. | Author these now. Lock scratches to the metal as the handle turns. |
| A painted bright stripe | A fixed patch of colour in an image remains there from every view. | Keep the final reflection in each finished still. Exclude it from reusable metal colour maps. |

[The studio renderer](studio.py) already runs Cycles with up to three glossy bounces. Its daytime room contains four rectangular lights and a uniform world. The cabinet can reflect its neighbours, but directions beyond the geometry and lamps meet nearly featureless space. More ray samples reduce noise. They do little for a plate facing a blank wall. A large flat plaque also needs care because a distant panorama can supply nearly constant radiance over it.

For the **next** lighting test I would first put a matte light panel with one dark vertical edge opposite the drawer, just outside the image. Move that edge until the plate catches a broad, gentle transition and one side of the handle reflects darkness. Add one warm bounce surface below. Preserve the existing source direction, wood exposure and contact shadows. Compare against a separately lit HDR room with a similar window. Match exposure on a neutral diffuse card and avoid counting the window twice. Nearby geometry gives distance-dependent changes that a distant environment alone cannot provide.

For a live 3D version, a prefiltered HDR cubemap with a roughness-dependent lookup and a BRDF integration table is a practical approximation. The lookup must follow the reflected view direction, including the perturbed normal. Glossy surfaces need sharp detail, rough ones a wider blur. A single distant map misses near-field parallax and self-occlusion. Keep local shadows or baked visibility for the handle against the board. [Filament’s treatment of image-based lighting](https://google.github.io/filament/main/filament.html) illustrates the approximation errors at grazing angles and between roughness levels.

For this offline **image** viewer, keep the room and material calculations in the renderer. A still carries the finished response. A second camera or grip position needs its own render, including its changed shadow. A screen-space reflection effect cannot recover the window behind the camera or the back of a raised leaf from the front image.

## Separate the alloy from its history

The [Fresnel equations for conductors](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) relate light reflected at the interface to the material’s optical constants. In the common metallic workflow, the base colour of clean metal controls the colour of the specular response. Its roughness controls the spread of reflected light. [Filament’s material guide](https://google.github.io/filament/main/materials.html) explains why intermediate metalness values are useful at transitions between substances.

The [70% copper, 30% zinc sample measured by Querry](https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/master/database/data/other/alloys/Cu-Zn/nk/Querry-Cu70Zn30.yml) supplies a reproducible clean control. From its wavelength-dependent refractive index `n` and extinction coefficient `k`, the air-to-metal reflectance at normal incidence is

~~~text
R = ((n − 1)² + k²) / ((n + 1)² + k²)
~~~

For example, at 560 nm the table gives 0.505 and 2.860. The equation gives about 0.807. Integrating across visible wavelengths under D65 gives approximately **(0.910, 0.778, 0.423) in linear sRGB**, or **(245, 228, 174) in an 8-bit sRGB map**. See the [calibration calculation](reflectance.md). Use the linear values directly on the metal shader, or decode the 8-bit file once. These numbers describe one clean alloy. A finished image will also reflect the room, oxidation, incident angle, exposure and display transform.

I checked the actual [cabinet colour](catalog/library/worked-color.webp) and [response](catalog/library/worked-channels.png) against [the shader](alloy.py). Median channel values across the source colour sheet are 161, 139 and 87 in sRGB bytes, approximately 0.356, 0.258 and 0.095 linear. The source response’s blue channel has median 226. The cabinet plaque maps that through `0.83 × B + 0.04`, with B normalized to 0–1, yielding 0.776 at the median and an upper limit of 0.87. These statistics describe the sheet before the additional edge treatment and rendering. Using that sheet everywhere makes even a wiped patch start too dark and partly diffuse for a clean brass control.

The new “In use” trial avoids this particular ambiguity. Its exposed brass has metalness 1. A separate rough, dark dielectric shader represents opaque grime over a fraction of each patch. Its coverage rises in sheltered or pitted regions and falls near the middle of the grip. Partial coverage is an area mixture. A transparent layer transmits light to the metal below, which requires a different model.

### A reusable material stack

| Component | Authoring choice | What to look for |
|---|---|---|
| Alloy and shape | Keep a clean metal definition per alloy. Model screw slots, edges, ribs and deep cuts in geometry. | Reflections change abruptly around a narrow bevel and disappear in a deep cut. |
| Finish | Give machined surfaces a directional polish. Let the cast ornament remain less ordered. Use a mild local roughness field. | A curved handle catches an elongated band. The plaque can stay quieter without looking painted. |
| Wear | Carry isolated cuts in a height or normal map. Put the finer scratches into roughness. Give a scuff a beginning and end. | One mark may catch the light while a parallel mark goes dark at a different angle. |
| Opaque deposits | Mix the conductor with a separate rough dielectric according to coverage. Give deposits their own roughness. If a crust is thick enough, give it positive relief. | Islands interrupt the metal, with bright exposed margins and quieter gaps. |
| Transparent coating | For waxed or lacquered instruments use a dielectric coat with its own normal and roughness. Reduce coat coverage where it has worn through. | A pale reflection can sit over coloured brass. Account for energy reflected at the upper interface before evaluating the base. |
| Handling film | Add sparse smears as a separate optional change in surface roughness or a thin film. | A recent touch interrupts a reflection locally. Long-term polish can remain underneath it. |

[Khronos’s clearcoat specification](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_materials_clearcoat/README.md) provides a practical model for the transparent case. Thin tarnish and interference colours need their own optical treatment if they become important. The opaque dirt mix here is an artistic approximation. A green photograph alone cannot establish the corrosion chemistry.

Keep the layers individually switchable. The [Canadian Conservation Institute’s notes on brass and copper](https://www.canada.ca/en/conservation-institute/services/conservation-preservation-publications/canadian-conservation-institute-notes/care--brass-copper.html) describe how polishing removes material, how residue can survive in inaccessible areas, and how some instruments have protective coatings. Those observations support different histories on the same desk.

* **Maintained instrument** — Retain parallel machining marks and a few fine wipe arcs. Give the rim an intact coat if the reference shows one. Leave crust and deep pitting off.
* **Daily drawer** — Polish the central ribs, interrupt the polish at individual flutes and leave grime behind collars. Keep a few isolated marks on the plaque. Restrict spotting around its screws so the title stays readable.
* **Stored after use** — Let the earlier rub survive more faintly under broader deposits. A never-used fitting should have its contact mask set to zero.
* **Exposed or neglected fitting** — Reserve stronger colour changes and relief for broken coating, deep grooves and plausible accumulation. The [cast jug](catalog/library/body.png) gives a useful extreme. The [door plate](catalog/library/knocker.png) is closer to our drawer.

### Attach marks to the process that made them

The [current grip registration](hardware.py) correctly keeps marks attached to the rotating part. Its contact multiplier is an axial ramp. The centre retains 14% of the deposit weight, reaching full weight about 28 drawing units from the centre. That is a useful first approximation. It also treats the back and front equally. Multiply contact by an uneven wrap around the barrel so that projecting flutes polish first. Keep grooves darker. Paint around the pivot from its actual axis and use short arcs at the screw recess where a tool might slip.

For the [plate of the real knocker](catalog/library/knocker.png), a pale vertical pass contains many smaller strokes. It crosses a finer set of diagonal cuts. Preserve that hierarchy when extracting masks. The [satin container](catalog/library/satin.png) shows how much uninterrupted metal can remain around two conspicuous scratches. A bevel may be clean because a hand reached it. Its curvature alone cannot explain whether it was touched. Use curvature as a hint and paint contact separately. An occlusion field can help locate shelter but should never bake a second permanent cast shadow into the base colour.

For a turned part, align the machining tangent around the axis. Give a brushed plate a consistent linear tangent and keep cast leaves largely isotropic. The [microfacet model](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) allows directional changes in highlight width. The current comparison uses isotropic roughness. Test anisotropy separately by rotating a single brush direction through 90° and observing whether the highlight changes with it. Avoid a desk-wide directional texture cutting through screws, plaque and handle in one pass.

## Verification before promotion

1. **Texture first.** Keep the camera and current window fixed. Render four successive states with the clean alloy, then varying roughness, then local cuts, then deposits. Keep samples, denoising, exposure and tone mapping fixed. This isolates the source of each improvement. The current clean and in-use pair combines several of these steps.
2. **Check the moving part.** Render the same material with the bail at rest and lifted. A chosen pit must travel with the rib. The reflection should slide across it, and the cast shadow should leave the board where the grip lifts. Repeat at a second camera angle.
3. **Change the room in the next lighting round.** Compare the existing rig, the nearby light and dark panels, and a matched HDR interior. A wide reflection should change gently over the plaque while the raised borders break into narrower highlights. Check the glass, screws and metal together for one consistent window direction.
4. **Reduce to actual size.** Inspect the full cabinet at 560, 360 and 240 CSS pixels, at both 1× and 2× density. At 240 pixels a five-unit feature spans roughly one CSS pixel. Judge the surviving grip silhouette, alternating broad reflections, contact shadow and name readability. Individual pits may vanish. Repeated isolated white pixels or crawling scratches indicate undersampling.
5. **Filter before delivery.** For stills, oversample and average scene-linear radiance before the display transform when available. Compare a denoised render with a higher-sample crop to catch erased cuts. For a live shader, use mipmaps and account for unresolved normal variation in roughness. Simply normalizing an averaged normal loses the width of the reflection. [Olano and Baker’s LEAN Mapping](https://userpages.cs.umbc.edu/olano/papers/lean/) demonstrates how to preserve directional variance across scales.

The current recommendation is provisional. The photographic references establish wear patterns and relative finish. The clean control establishes a defensible starting reflectance. The new wear masks still need the second view and room tests before the brass deserves promotion in the catalog.
