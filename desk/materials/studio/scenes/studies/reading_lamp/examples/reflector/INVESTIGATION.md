# The turned shade

The broad brass above the blue stars looked like a texture pulled tight over too few faces. We separated the reflection of the room from the tool marks on the metal. The light source has its own controls below. The [viewer](index.html) uses local WebPs. Measurements in this record use the native PNGs unless specified otherwise.

## What stays fixed?

The reference is the [second fitting](../../examples/fitting/REVIEW.md), source `4707801d0309`. Versions named `revised` here always refer to that fitting. The first object, the fitting, the edition and the original frame sequence are separate. No stage data is replaced by this example.

- A new isolated Blender 5.2.6 LTS process builds the same writing table, sky, lights and camera. Each 6× view uses the registered rectangle `[1336,266,268,190]` of a 1664 × 936 reference, rendered at 1608 × 1140 with a fresh 32 px guard on each side. The largest of 11 camera checks in the first pair is below 0.001 px.
- Both times use native Cycles, the same CUDA device, seed 23, 28 samples for the 6× pairs, denoising, AgX Medium High Contrast, +1 EV and indirect clamp 7. A longer path is a separate control. No object-specific lighting, exposure, retouching or artificial vignette enters these plates.
- The room switches between 06:15 OFF and midnight ON. Different hours are separate comparisons. Compare A and B at each hour before interpreting the change with time.
- The 6× brass meter projects six nominal parallels at heights 7.5, 11, 15, 19, 22.5 and 25.5 mm onto the original view. It samples 600 azimuths across the front 120° per parallel and three adjacent axial offsets per azimuth. Its 10,800 display readings are bilinear samples in fixed screen locations. They are correlated. They do not measure light power.
- For each centre trace `brass.cjs` removes a linear trend, applies a Hann window and measures the 24th angular harmonic, eight periods in this sector. The reported amplitude is the root mean square across six traces in 8-bit display luma Y′. It is a clue to repeated ribs. A broad edge or other scene structure can also contribute. A lower value alone does not select a finish.

## Does the cavity change the outside?

Compare [the second fitting](../../evidence/fitting/dawn-part-revised.webp) and [the new optical stack](evidence/dawn-part-opal.webp) while holding the original brass. In the 10,800 shoulder samples, the mean absolute Y′ difference at dawn is 0.002 at native size, 0.003 at 894 px and 0.004 at 390 px. At both ends of that first comparison the native ripple reads 11.042. The controlled dome tests at dawn therefore reproduce the visible problem in the earlier lamp.

At [midnight on the fitting](../../evidence/fitting/night-part-revised.webp) and [midnight on the opal](evidence/night-part-opal.webp), the corresponding differences are larger at 3.296, 3.294 and 3.330. The metal is still the same but the illuminated interior has changed. Its reflection, indirect light and glare can all affect the outside. A night comparison that changes the diffuser as well as the shoulder is an assembly comparison. Use the same interior on both sides to isolate the finish.

## What do longer paths change?

The paired [dawn control](evidence/dawn-part-opal.webp) and [longer paths](evidence/deep-dawn-part-opal.webp) keep exactly the same geometry, camera, shaders, sky and sample count. Repeat at [night](evidence/night-part-opal.webp) and [night with longer paths](evidence/deep-night-part-opal.webp). Cycles limits in total, diffuse, glossy and transmission order change together from **6 / 2 / 3 / 5** to **16 / 8 / 8 / 12**. See [Blender’s light path settings](https://docs.blender.org/manual/en/5.2/render/cycles/render_settings/light_paths.html).

| Time | Mean absolute change, Y′ | 95th percentile | 24-fold amplitude | Mean change at 894 px / 390 px |
| --- | ---: | ---: | ---: | ---: |
| 06:15 OFF | 0.084 | 0.580 | 11.042 → 11.049 | 0.092 / 0.089 |
| 00:00 ON | 0.104 | 0.474 | 9.384 → 9.383 | 0.129 / 0.131 |

**Observation.** The bright bars and dark dips still follow the same tracks above the blue band. The midnight glass gives a different result. At the centre, the 36 × 34 px patch at (534, 867) moves from 246.24 to 247.55 Y′. A separate 20 × 10 px patch of the lining at (330, 822) rises from 124.78 to 130.48 Y′.

**Interpretation.** The first reflection on the outside already reaches plenty of light at ordinary depth. Extra bounces do change the cavity, so the outside result cannot be generalized to the glass or lining. Retain the original path limits for the room. This test changes several bounce limits at once and leaves the indirect clamp in place.

## Why does the window turn back on itself?

Turn on the [reflection plot](index.html#test=depth&time=dawn&view=part&cut=50) below the comparator. At 19 mm, a section of the original bell has 192 evenly spaced vertices over the visible 120°. The denser blank has 576 there. Follow ideal reflected directions from the actual eye using the smooth normals read back from Blender. A reversal means that successive changes in reflected azimuth switch sign. The [numerical traces](evidence/rays.js) include all six heights.

| Blank | 7.5 mm | 11 mm | 15 mm | 19 mm | 22.5 mm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Original ribs | 0 | 15 | 16 | 16 | 16 |
| Same die, denser | 0 | 15 | 16 | 16 | 16 |
| Smooth die | 0 | 0 | 0 | 0 | 0 |
| Fine ribs | 0 | 16 | 32 | 32 | 32 |

The original shoulder carries a radial term `a × (cos(24θ) − 0.4)`. At its greatest, `a` is 0.36 mm. The term is shallow compared with a 40 mm radius. Its derivative is steep enough to turn a normal about 10° off the meridian. A mirror ray can then visit one part of the window more than once. At 19 mm the original sends 41% of adjacent steps backwards, accumulating 246.7° of reverse travel. With narrower ribs the count doubles but total reverse travel falls to 80.2°. This is why a count and a picture are both needed.

This is a geometry diagnostic in the spirit of [McNeel’s reflection continuity tests](https://docs.mcneel.com/rhino/8mac/help/en-us/commands/zebra.htm). It makes no prediction of which ray reaches a light first or how bright it is. There is no bump, lacquer, roughness, obstruction or weighting by radiance. At 25.5 mm the reflected direction passes near the axis and azimuth is a poor guide. The smooth version has two sign changes there, so the plot does not treat the whole bell as monotonic.

## What holds the glass?

The [second fitting at dawn](../../evidence/fitting/dawn-part-revised.webp) has a pale return and an optical cover with little visible support. The [first opal at dawn](evidence/dawn-part-opal.webp) gives the cover a separate keeper. The [powered control](../../evidence/fitting/night-part-revised.webp) reaches Y′ ≥ 254 for all 1,224 sampled centre pixels. The [powered opal](evidence/night-part-opal.webp) reaches that threshold in zero pixels. Yet its face still reads as a cut-out. Headroom alone fails to describe a curved globe.

The first opal is an engineering control. A holder moves between axes 6.476 mm apart. A 0.25 mm annular ledge supports a 0.52 mm glass wall. A separate 0.54 mm inner pressing shares the top clamp and rolls away from the aperture. The original crown and source still carry the room’s two emission materials. Their night multipliers remain 1 and 0.118. Neither the glass nor the lower lining adds its own emission.

A clear glass exterior over an inner diffuse transmission layer was suggested by the construction of [flashed diffusing glass](https://www.edmundoptics.com/f/opal-diffusing-glass/11914). The clear face has IOR 1.49 and roughness around 0.062. The mean mix weight of the translucent lobe on the back face is 0.63. These are rendering parameters, not measured properties of this particular shade. At dawn the cover looks smoked. It is useful for diagnosing reflections but is an unconvincing white bulb. The independent room checks also found almost constant brightness across parts of the liner.

The one-piece pressed return was a separate construction test. Its preliminary self-overlap query reported eight triangle pairs. Inspection found shared vertices in the flagged pairs. That warning does not prove a through-wall intersection. It also offers no independent inner lip or distinct spun thickness. The later optical trials use the clamped insert instead.

## Does more geometry help?

Compare the [405,504-triangle shade](evidence/dawn-part-opal.webp) with the [771,840-triangle shade](evidence/dawn-part-dense.webp). These are evaluated loop triangles of the shade only. Between 4 and 34.5 mm, the denser surface has 1,728 samples around each ring and 120 intervals up the shoulder. The original has 576 and 40. Both follow the original cubic meridian and its 24 lobes. The added point attribute is unused by this control’s finish. Other parts and the optical insert keep their sampling.

`parts/mapping.py` compares each possible quad diagonal midpoint with its generating surface and projects the normal component through the room camera. It checks front-facing cells before occlusion. This is a sampled error estimate, with no claim of a continuous silhouette bound.

| Blank | Largest sampled normal miss | 6× projection | 18× projection | 95th percentile normal angle out of the meridian |
| --- | ---: | ---: | ---: | ---: |
| Original | 13.22 µm | 0.1144 px | 0.3432 px | 9.241° |
| Denser | 1.53 µm | 0.0132 px | 0.0397 px | 9.242° |
| Smooth die | 1.22 µm | 0.0106 px | 0.0318 px | 0.222° |
| Narrow ribs | 1.53 µm | 0.0132 px | 0.0395 px | 3.539° |

**Image result.** The denser die changes the six sampled arcs by a mean 0.906 display levels, 2.675 at the 95th percentile. The mean is 0.868 at 894 px and 0.732 at 390 px. The repeating component stays at 11.042 → 11.122. The white window repeats in the same places and the brown fold to its right remains clear. Higher sampling protects fine curved highlights at macro scale but does not cure this visual defect by itself. The test holds the material graph fixed. Any geometry-driven node in that graph is allowed to respond to the denser surface.

## Does the brush stretch?

Yes. The [original mapping](evidence/dawn-part-opal.webp) has no photograph wrapped around the bell, yet the procedural brush can stretch just as much. For the long roller field, the old three coordinates before the small phase drift are `(z − 0.24r, 0.19 × (0.048x + 0.052y), 0.123r)`. The middle term is a projection onto one direction, which can almost stop changing as the metal turns. The [coordinate trial](evidence/dawn-part-metric.webp) remaps six groups of tool fields, retaining the original die and shader responses. For the long roller the coordinates become `(s, x/6, y/6)`, where `s` is distance in millimetres along each meridian. The other five groups use aspect scales from 4.7 to 13. The small random phase and oblique passes are retained as tool variations.

`parts/mapping.py` compares the largest and smallest local scales of that unperturbed long roller field, using orthogonalized differences along the mesh. The face weights estimate camera coverage before occlusion. The median aspect ratio falls from 89.90 to 6.02, and the 95th percentile from 395.25 to 6.08. For the nominal 1.48 mm noise scale the median distance for a unit change along a parallel falls from 82.34 to 8.81 mm. This is a mapping estimate, independent of any claim about visible line lengths in a noisy surface.

**Observed at 6×.** The shorter broken brush marks are easiest to see where the large white patch turns brown on its right edge. Mean absolute change is 3.846 Y′ in the native sample, 3.551 at 894 px and 2.818 at 390 px. The 24-fold amplitude stays at 11.042 → 11.064. Correcting a genuine texture problem leaves the wider bands almost unchanged. The shoulder still needs a shape test.

**Method.** The [Blender Principled model](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) supports distinct lower and coat normals. The importance of directional roughness and spatially varying brushed metal is also discussed in [Dong and colleagues’ measured-metal study](https://www.cs.cornell.edu/projects/metalappearance/). The field lengths here are choices for this lamp. They were not measured from those samples.

## Which real lights make the stripes?

At the same dawn camera, `parts/window.py` intersects the mirror directions with the actual light rectangles and the first evaluated room mesh. It selects the nearest geometric hit in front of a vertex. The diagnostic ignores rough scattering, glass transmission, material visibility and any light beyond that first hit. “Outside” means that none of those tests found a surface. A ray count is not an energy fraction.

The plots in [the comparator](index.html#test=mesh&time=dawn&view=part&cut=50) use [projected ray positions from Blender](evidence/windows.js). On the photographs, cyan marks the broad `Desk sky` rectangle. Amber marks the narrow `Rim.001` source on the right. Hide the paths to see the rendered streaks. The lines show where the corresponding geometrical mirror rays go. They are drawn by the viewer, never by the metal shader.

| Blank at 19 mm | Rays on sky source | Separate sky intervals | Rays on narrow source | Separate narrow intervals |
| --- | ---: | ---: | ---: | ---: |
| 576 around, original | 31 / 192 | 2 | 11 / 192 | 3 |
| 1,728 around, same die | 91 / 576 | 2 | 31 / 576 | 3 |
| 576 around, emboss removed | 31 / 192 | 1 | 13 / 192 | 1 |
| Smooth die, 1,728 around | 90 / 576 | 1 | 39 / 576 | 1 |
| Fine ribs, 1,728 around | 75 / 576 | 1 | 61 / 576 | 2 |

The original narrow source is sampled in three runs around native x = 788–798, 814–825 and 854–861. Removing only the radial emboss joins them into a single run. Roughness, actual shading normals and the light behind other parts blur or displace those edges in the finished exposure. The ray test supports an explanation for the broad bands without claiming to reconstruct the beauty pass.

## How are the bars measured?

The room inspection chose five 10 × 32 px strips at top y = 688 and centres x = 754, 777, 803, 839 and 859. [The independent reader](readings.cjs) uses those positions on every 6× head. Call their display lumas A to E. The two signed depths are `(A+C)/2 − B` and `(C+E)/2 − D`. A value near zero means little dip at that position. A negative value means the former trough is brighter than its flanks. Moving a reflection elsewhere can also reduce this statistic. Check the full photo, the harmonic test and the mask positions.

| Dawn trial | First dip | Second dip |
| --- | ---: | ---: |
| Reference | 85.35 | 66.45 |
| Same die, denser | 85.22 | 68.72 |
| Coordinate correction | 78.69 | 62.47 |

The same reader checks the glass down six 24 × 8 px rows at x = 532 with tops y = 855, 869, 883, 897, 911 and 925. Across the glass use five 16 × 10 px cells at y = 880, starting at x = 479, 509, 539, 569 and 599. The first powered opal has a range of 1.45 down and 0.50 across, against 0.09 and 0.07 in the second fitting. Moving those rows into the metal of the keeper or over the lower limb spuriously inflates the spread.

## How was the surface treatment chosen?

A practical reference is the maker’s [Beat Light Brass press sheet](https://momastudio.pl/pliki/Lampa-wiszaca-Beat-Fat-mosiezna-Tom-Dixon.pdf). The specification distinguishes the forming marks inside the shade from a brushed and clear-lacquered outside. [Factorylux’s making account](https://www.urbancottageindustries.com/blogs/blog/making-factorylux-light-shades) provides a second example of shaping a rotating metal disc. The lamp here has its own profile, stock gauges, tests and tooling. No reference photograph is part of the render.

In Studio’s Concepts catalogue the useful separation is `normals` for the physical or small-scale surface direction, `textures` for the brush coordinates, `roughness` for the width of the reflection, and `specular` for which part of the room it sees. The optic uses `transmission` and `frost`. The paired `emission` and `bloom` checks matter because a clipped bulb can lose detail before image encoding. These are inspection methods. No global shader, probe light or catalogued asset has been copied into the room.

## What does an unribbed shoulder change?

The [first smooth satin plate](evidence/dawn-part-cut.webp) is a combined design trial against [the original brass](evidence/dawn-part-opal.webp), both with the first opal. The [live comparison](index.html#test=sweep&time=dawn&view=part&cut=50) uses the same camera. The exterior changes from a 24-lobed pressing to a continuous cubic meridian through the eleven gauges. The sheet keeps a gentle 0.038 mm threefold and 0.019 mm sevenfold radial departure instead of the deep embossing. Roller and polishing strokes follow distance along the curve. A separate lacquer layer has its own normal and a tinted transmission.

| Display width | 24-fold amplitude before / after | Mean red minus blue before / after |
| --- | ---: | ---: |
| 1,608 | 11.04 / 4.18 | 56.9 / 30.4 |
| 894 | 11.02 / 4.05 | 56.8 / 30.3 |
| 390 | 11.26 / 3.95 | 57.1 / 30.7 |

**Observation.** The bars coalesce. At the two fixed dips the original 85.35 and 66.45 Y′ fall to 30.78 and −18.99. The negative second reading means that this location is now lighter than its neighbours. The patch in the middle is nearly white and the right edge of the reflection has a visible turn. The [night trial with the same exterior and a disk emitter](evidence/night-part-cutdisk.webp) has a particularly clear angle in this highlight. It is not a one-variable pair with the first opal.

**Decision.** Keep as evidence of progress. It gives up too much colour and lacks the changing pressure of a hand polish. The residual ripple is a screening measurement, not a way to choose the richest metal. Changes to the embossing, the coordinates and the finish need their own comparisons.

## Can changing only the shape remove the stripes?

[Same brass, different die](index.html#test=die&time=dawn&view=part&cut=50) holds the material, vertex count, face connectivity, lighting, camera, seed and exposure. Compare [the denser ribbed pressing](evidence/dawn-part-dense.webp) to [the smoother pressing](evidence/dawn-part-plain.webp). The profile through the eleven stations and the radial term change together. Both meshes evaluate to 771,840 triangles. The metal stays on the original shader, which means that some 24-fold colour and polish variation still follows the old tooling angle.

**Observation.** The 24-fold amplitude drops from 11.122 to 4.384. At 894 px it moves from 11.11 to 4.39 and at 390 px from 11.37 to 4.12. The two fixed dips move from 85.22 / 68.72 to 46.07 / −21.71. The average signed difference R − B remains 56.97 / 57.76. This is a simple warmth indicator in the displayed image. It is not a colourimetric measure of saturation. The narrow highlights stop repeating across the right side. A faint shadow remains near the crown and the large right-hand window still bends. The long nearly horizontal grain is especially obvious over the warm white patch.

**Interpretation.** The original metal can reflect a much cleaner window when the former changes. The loss of colour in [the earlier satin finish](evidence/dawn-part-cut.webp) is a separate problem. This trial leaves the projected brushing, so it remains a diagnostic. In particular it does not isolate a change in axial curvature from a change in embossing.

## What does the satin comparison rule out?

Each column uses one mesh throughout. The two rows use different coats. This makes the loss of gold colour much easier to diagnose. The die change across each row also changes tessellation. A separate [dense control](index.html#test=die&time=dawn&view=part&cut=50) keeps tessellation fixed.

| At 06:15 OFF | Original ribs, 405,504 triangles | Smooth die, 771,840 triangles |
| --- | --- | --- |
| Original burnishing | [11.04 ripple, +56.9 red minus blue](evidence/dawn-part-opal.webp) | [4.38 ripple, +57.8 red minus blue](evidence/dawn-part-plain.webp) |
| Plain satin | [10.05 ripple, +29.2 red minus blue](evidence/dawn-part-sateen.webp) | [4.18 ripple, +30.4 red minus blue](evidence/dawn-part-cut.webp) |

**Observation.** Compare [both finishes on the first die](index.html#test=satin&time=dawn&view=part&cut=50). The lacquer loses its warmth and the window still splits. Then compare [both on the smooth die](index.html#test=blank&time=dawn&view=part&cut=50). The large reflection stays intact under both approaches. The leading warm impression is still the earlier burnish. Ripple is the measured amplitude at 24 cycles per turn. The warmth indicator is the signed R − B mean over 3,600 centre samples, in 8-bit display codes. Neither predicts visual quality in isolation.

**Interpretation.** Work on the normal of the formed sheet to address the large-scale streaks. Keep the warmth of the earlier lacquer. Also check the length of visible tool marks at 18× before retaining a less directional polish. A broader lobe by itself is a poor way to hide a physical bend.

## How long are the visible strokes?

Material coordinates alone cannot say how the camera sees the work. [Dong and colleagues](https://www.cs.cornell.edu/projects/metalappearance/) report the importance of spatial variation in brushed metals. The [microfacet chapter in Physically Based Rendering](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) shows how the choice of direction affects a specular reflection. Here the grain runs around the lamp axis and the broader scatter crosses those grooves. The small-scale relief belongs in the shader. The main changes of direction belong in the metal.

[The grain reader](grain.cjs) places 11,820 short three-point samples in each direction on nominal chords between 11 and 22.5 mm, over azimuths 1° to 53°. At each location it measures the absolute difference between the centre and the average at equal distances on either side, then takes the median. A constant or a linear ramp along the sample gives zero. The test samples the same screen locations even when the shape changes. It measures **visible variation**, including any surviving noise, filtering and reflected structures. It does not recover the surface roughness in micrometres.

| Finish and shape | 0.21 mm either side, along / across | 0.46 mm either side, along / across | 0.78 mm either side, along / across |
| --- | ---: | ---: | ---: |
| [First brass](evidence/dawn-part-opal.webp) | 0.445 / 0.818 | 1.380 / 1.654 | 3.584 / 2.357 |
| [Same die, denser](evidence/dawn-part-dense.webp) | 0.457 / 0.823 | 1.430 / 1.697 | 3.637 / 2.445 |
| [Finite mapping](evidence/dawn-part-metric.webp) | 0.461 / 0.806 | 1.406 / 1.717 | 3.420 / 2.313 |
| [Smooth and burnished](evidence/dawn-part-plain.webp) | 0.352 / 0.827 | 0.528 / 1.552 | 0.932 / 2.119 |
| [Smooth and satin](evidence/dawn-part-cut.webp) | 0.330 / 0.593 | 0.485 / 0.917 | 0.809 / 1.095 |

On the pressed bell the 0.78 mm sample sees more change **along** the grain than across it. The bright reflected bars run in the other direction. Removing that relief cuts the along-grain signal by about three quarters while retaining much more variation across the spinning. Satin weakens the across-grain signal too. Inspect both at the intended size. A larger ratio need not mean a better image.

## Do those samples really land on glass?

[The first-hit test](parts/spots.py) casts through the pixel centres of the same 6× gate used by the image reader. The count is geometric. Pixel filtering and glare can still mix light across edges.

- All 1,224 centre rays hit the bulb in the fitting and the separate glass in the opal. All 3,672 hit glass in the wider body rectangle. The five 16 × 10 columns also land entirely on glass.
- In the first of the six rows, starting at (532, 855), **two of 192 rays hit the retaining ring**. All other rows are clear. Keep those historic numbers for comparison. Move the first row down three pixels to (532, 858) for the corrected measurement. Every corrected row now has 192 glass hits. The powered spread stays 1.4454 for the opal. For [the disk pilot](evidence/night-part-cutdisk.webp) 3.7168 becomes **3.4249**.
- A separate 12 × 6 test patch labelled `right` in early scratch measurements includes nine keeper rays. Do not rely on that patch to judge falloff. The five full columns are more reliable.
- The three 20 × 10 lining patches at x = 330 and y = 822, 850, 878 contain just the reflector. The 10,800 shoulder probes hit material slot 3 on the shade. These checks cover the fitting, opal and later arc trial at the home stop.

For a separate size check, [the limb reader](limb.cjs) solves for the lower perspective tangent to the 12.4 × 10.12 mm semi-axes of the opal dome. Its centre sits 3.68 mm below the source plane. At 25 x positions, 470.5 to 590.5 in 5 px steps, it measures Y′ eight native pixels inside and outside that tangent. Each side averages three vertical samples, 1.5 px apart. Report the median absolute gap. At the 390 px reduction those two groups sit about 3.9 px apart. Do not apply these coordinates to the previous bulb or to a different camera.

## What changes when the disk replaces the round source?

The [first opal](evidence/night-part-opal.webp) encloses a radiant core of radius 7.65 mm. A [downward face](evidence/night-part-cutdisk.webp) has an emitting radius of 8.14 mm and keeps the host’s source centre, switch and colour. At night the signed falloff increases, but the glass is still very even. The average of the centre drops from 246.24 to 237.80 Y′. At dawn its bright reflection still looks smoked. The satin exterior in that pilot also changes, so use the paired test on one exterior to isolate the core.

A new guard projects 3.81 mm below the same disk. [A quadrature check](parts/aperture.py) integrates the cosine-weighted projected solid angle of the unobstructed source over the inner envelope, using 156 radial and 156 angular samples. It approximates the guard by a circular opening. The axial result 0.8580 per unit radiance agrees with πr² / (r² + d²), where r = 8.14 mm and d = 13.28 mm. At 75° around the globe, the direct contribution relative to the pole falls from **0.756 to 0.323** with this guard. This predicts a steeper light gradient. It excludes the glass response, indirect illumination, camera and glare. Compare against the actual lit result.

## Does the etched face give the globe volume?

Compare [the disk under clear glass](evidence/dawn-part-cutdisk.webp) with the [first etched opal](evidence/dawn-part-faircovehand.webp). The second has a mean fraction of roughly 0.46 for the satin face, leaving a clear refracting component. The firing texture affects both lobes. The pressing curves back in towards the aperture, growing steeper near the rim. It stays clamped at the same upper land. The shoulder and its burnish also change between these assemblies. This is a joint appearance test.

**Observation.** The glass centre moves from 120.84 to 151.59 Y′ at dawn. The three lining samples at x = 330 now run 160.60, 154.01 and 139.67 in place of 162.94, 163.47 and 161.71. The rolled edge reads more clearly but the lower silhouette of the globe almost vanishes. At 390 px, the median gap across the lower limb falls from 59.58 to 5.85 Y′.

The [powered comparison](index.html#test=return&time=night&view=part&cut=50) shows better modelling of the lining. Across the [etched cover](evidence/night-part-faircovehand.webp), the five means span 2.83 Y′. The corrected downwards reading is 3.52, compared with 3.42 through [the clear cover](evidence/night-part-cutdisk.webp). The new glow retains colour but still reads as a cut-out. Try a mechanical guard at the emitter before making the glass rougher.

The outer bell here is a fairing trial. A polynomial in a chord-aligned frame keeps the two end positions and incident tangent lines. The fit penalizes fast changes in curvature while following the intermediate tools. Both versions model a clear finish. The second mixes in exposed metal with a complex index of refraction at worn spots. The [burnished pass](parts/hand.py) on the second assembly deepens colour. Adjusting the top profile does not resolve the bent reflection low on the shoulder.

## Can polishing remove the hook?

Take [one die with the satin finish](evidence/dawn-part-cut.webp), then [the same die with more buffing](evidence/dawn-part-lapped.webp). Both have the same alloy and film tint. Before local wear and scratches, the base roughness expression is `0.185 × polish + 0.173` for satin and `0.185 × polish + 0.121` after buffing. The film roughness intercept drops from 0.088 to 0.043. The maximum nominal anisotropy drops from 0.456 to 0.369. Undercoat bump distance changes from 0.016 to 0.011 mm. This simulates a finishing operation affecting several variables together.

**Observation.** The reflected area sharpens but the hook remains. The left side retains a colour close to silver. The 24-fold amplitude rises from 4.18 to 5.70 although the relief is identical. This is a useful negative control for the ripple meter. It also picks up changes in reflected edges.

**Decision.** No benefit for this problem. The [pair](index.html#test=buff&time=dawn&view=part&cut=50) suggests a separate test of how quickly the turning tool leaves the bottom rim.

## Where does the reflection bend on a smooth bell?

A turning tool has to move outwards to meet the existing blue rim. The return is visible in the long, narrow light at the right. [The ray test](parts/bend.py) takes the evaluated smooth vertex normals along each horizontal ring. A path counts only if it hits the rectangular area source `Rim.001` before any room surface or nearer area light. The screen position of the centre is halfway between that ring’s first and last such samples. The [saved coordinates](evidence/returns.js) retain both edges.

| Trial | Contributing rings | Unblocked paths | Height of farthest-right centre | Screen centre (x, y) |
| --- | ---: | ---: | ---: | --- |
| First satin | 47 | 1,484 | 13.00 mm | 874.90, 756.13 |
| Fair curve | 42 | 1,365 | 12.96 mm | 873.88, 756.26 |
| Early return | 55 | 1,709 | 7.90 mm | 907.05, 808.26 |

The first fairing changed the shoulder beside the collar but barely shifted the bend. The replacement [angle profile](parts/drawn.py) turns through a 3.91 mm arc just above the band. It reaches a minimum tool angle of 8.35° relative to the axis. The radius is integrated from the angle along the arc. A search fixes the endpoint and direction beside the socket. The largest positive difference at any of the old intermediate gauges is +1.65 mm in radius at height 15 mm. The greatest reduction there is 0.49 mm at 33 mm. The original boundary circles stay in place.

On the first fairing, the narrow light travels from y = 789 to 756 before tracking further up. The later profile takes the lower part to y = 808 before heading up, and the low end itself sits at y = 801. The line can still turn back. It does so much closer to the enamel. These are geometric paths. They cannot say how much of a bright hook will remain after reflection from scratches and lacquer.

## What scale of working survives the spin?

The [mesh reader](parts/gauge_arc.py) uses the new die with 1,728 samples per full interior ring and 160 intervals along the tool path. Compare the axial and angular centre of each high-resolution quad with both possible diagonal midpoints. The two boundary bridges to the 576-way upper and lower rings are excluded. The sampled maximum error normal to the smooth die is 0.000463 mm, or 0.0041 px at 6× and 0.0123 px at 18×. This measures the form before adding any hammer marks.

On this fuller die, retaining the old near-singular projected brush coordinate would be worse. Its calculated median aspect ratio rises to 155.4. The finite six-to-one field is 6.014 at the median and 6.064 at the 95th percentile. The nominal 1.48 mm noise pitch spans 8.88 mm around the parallel. These values refer to that one unperturbed mapping only.

The [light planishing trial](parts/planish.py) leaves shallow overlapping tool impressions. The positions are local to the metal. The row spacing is 1.42–1.91 mm and the contact radius is 1.76–2.34 mm. A first pass at full strength on the earlier cut gave a maximum displacement of 39.4 µm. The self-overlap query raised one shared-vertex warning, with no non-adjacent crossing. Reducing the stroke factor to 0.84 eliminated the flag. On the later blank there are 2,785 generated strikes before masking at the lands. At 0.84 the absolute change in position is 0.78 µm at the median, 10.15 µm at the 95th percentile and 28.83 µm at most. Corresponding points on a nominal 0.8 mm wall now lie 0.771–0.802 mm apart. This is a material-coordinate spacing, not a global nearest-surface bound. The change in the local normal reaches 1.73° but is only 0.30° at the projected-area median.

The process interpretation is inspired by [hand planishing](https://wiki.dtonline.org/index.php/Planishing), not a process simulation or a measured historic finish. The comparison asks whether a real, small variation of shape breaks up the reflected field at the useful scale.

## Can the ribs be kept?

Compare the [broad stamp](evidence/dawn-part-sateen.webp) and the [fine ribs](evidence/dawn-part-flute.webp), both with satin lacquer, on the registered 06:15 OFF view. Each trial has 24 repeats. The peak radial term changes from a full cosine of amplitude 0.36 mm to a narrow 0.142 mm ridge. The latter uses a seventh power on a shifted cosine and has 0.032 mm of lower-frequency runout. The shoulder also receives the continuous spline and the higher sampling from the smooth blank. Use the other [fixed-die comparison](index.html#test=mesh&time=dawn&view=part&cut=50) to judge the size of the sampling effect.

**Observed.** The 24-fold component falls from 10.05 to 4.65 Y′ at native size, and from 10.14 to 4.58 at 390 px. At the two fixed dips, 63.23 / 46.65 becomes 27.37 / −16.93. Fixed-frame mean red minus blue changes very little, from 29.22 to 29.59. The fine lines are easiest to see where the top of the window meets the less reflective brass. The narrower light still splits.

**Decision.** Keep as a counterexample. Its lower amplitude alone could suggest a good solution. The [side-by-side images and incidence plot](index.html#test=ribs&time=dawn&view=part&cut=50) reveal sharp fingers in the reflection, desaturated gold and the lower hook.

## Does a real guard give the glass some depth?

On the [same satin exterior at night](index.html#test=disk&time=night&view=part&cut=50), the open disk changes the corrected vertical span from 1.45 to 3.42 Y′. Switching from clear to partly etched glass barely changes this span. The open face leaves too much direct light near the holder.

For [the guarded trial](index.html#test=radius&time=night&view=part&cut=50), extend the returned edge of the source plate by 3.81 mm. Its bore intercepts some high-angle paths to the upper side of the glass. The downward face remains centred on the original light. Both images use the same etched surface, closing ring and inner sheet. The exterior shoulder changes as well, so comparisons have a small secondary source of variation from indirect light.

**Observed at 00:00 ON.** The six corrected glass readings move from 226.59, 227.95, 229.20, 230.11, 229.23, 227.18 to 209.17, 217.14, 224.39, 227.17, 226.45, 224.21. Vertical span increases from 3.52 to **17.99 Y′**, horizontal span from 2.83 to **14.00**. None of the 1,224 central samples reaches 254. The [powered lamp](evidence/night-part-arcguard.webp) finally shows a darker shoulder under its keeper. The lower half is still pale. At 06:15 OFF, the centre changes very little, 151.59 to 151.36, and the [lower edge](evidence/dawn-part-arcguard.webp) still merges into the bowl. At 390 px the median absolute edge difference is just 5.93 Y′.

**Decision.** Preserve this guard while testing how much of the incident light the daylight cover returns. The new angle of the *outer* wall concentrates the bright window at the foot of the metal. Its remaining hook is a separate form problem.

## Can the warmth be kept without the flutes?

Compare [the satin finish](evidence/dawn-part-arcguard.webp) and [the restored burnish](evidence/dawn-part-arcgold.webp) on the same early-return die. The metal below the glaze uses the earlier [alloy reference and two-way toner](../fitting/metal.py). The coating and substrate normals carry different amounts of the roller impression. Six compressed coordinate systems now follow the meridian, and the two 24-fold tint signals are held at their circumferential mean. This changes a *finish*, including the tint and roughness. The finer test of coordinates alone was [the mapping control](index.html#test=maps&time=dawn&view=part&cut=50).

**Observed.** The same 910,080-triangle shade has a display R−B difference of 46.30 with the satin preparation and 55.61 with the restored burnish. The proportion of near-white samples falls from 3% to 1%. At a 0.46 mm separation the across/along luma-difference ratio in the metal moves from 2.58 to 3.47. The wide window shows some underlying grain again. A thin, upright nick appears between the two bright rectangles. It is already present in the noisy pass. It is also visible after filtering and bloom.

**Decision.** Retain the warm stock as the control for the next shape. Its remaining white angle above the band still calls attention to the return. Compare [the coatings together](index.html#test=alloy&time=dawn&view=part&cut=50).

## Does more scatter separate the daylight cover?

The [etch versus milk trial](index.html#test=frost&time=dawn&view=part&cut=50) leaves the outer shape, bowl, keeper and 3.81 mm projecting guard fixed. The second glass uses one thin scattering interface under an IOR 1.49 Fresnel reflection. Its inward boundary passes light with a small loss. This is a thin-shell approximation. The alternative uses a refracting outer face mixed with a white etch, then a second, diffusely transmitting flash on the protected inner wall.

**Observed.** The [pressed milk](evidence/dawn-part-arcshield.webp) has an appealing small glint on the right and a brighter centre. The glass-only centre moves from 151.36 to 158.46 Y′. The corrected spread down the cover drops from 30.82 to 26.66. Across its lower edge, the native absolute separation improves from 6.51 to 7.70, then falls from 5.93 to 3.30 when viewed at 390 px. The actual downward step changes sign. In the unchanged exterior mask the rendered mean absolute difference is 0.001 Y′.

**Decision.** Preserve this daylight pilot but try leaving more of the outer face clear to pick up the room and concentrating the white scatter on the inside. A bright reflection by itself is insufficient to separate pale glass from an enamelled lining.

## Does the denoiser create the streaks?

Read a real 322 × 139 px piece of the shoulder at (623, 651) in [the burnished 6× image](evidence/dawn-part-arcgold.webp), at 06:15 OFF. The crop includes the end of the broad window, the narrow light, their intervening upright nick and a sliver of rim. The three float passes come from one 28-sample Cycles exposure. All three are transformed once using the same +1 EV AgX Medium High Contrast. No extra bloom, noise or sharpness is applied.

| Same native pixels | Local neighbour contrast | Mean absolute change from previous |
| --- | ---: | ---: |
| [Before denoising](evidence/signal/dawn-part-arcgold-noisy.webp) | 11.791 | — |
| [After denoising](evidence/signal/dawn-part-arcgold-clean.webp) | 1.027 | 9.971 |
| [After the room glow](evidence/signal/dawn-part-arcgold-glow.webp) | 0.997 | 1.228 |

Local contrast is the mean absolute difference between each interior pixel and its four direct neighbours averaged together. These [values](evidence/signal/dawn-part-arcgold.json) use display Y′ on the PNGs before WebP encoding. Applying the studio transform to the final float pass reproduces the saved native crop to a mean absolute difference of 0.275 Y′. The [full-pass reader](parts/sensor.py) and [crop reader](signal.cjs) preserve the separate steps.

**Observed.** Filtering has a large effect on high frequencies. At 28 samples the unfiltered surface is too noisy to tell how much real texture is lost. Both broad windows and the upright mark already exist in the unfiltered image. The room glow has a much smaller effect on this patch. The existing finish includes a sparse handling mark with characteristic scales 0.14, 4.8 and 6.4 mm along local X, Y and Z. It is worth substituting one finite, oblique wipe before deciding whether that mark belongs.

## Why release the shoulder at the enamel rail?

The first two splines kept the engraved rail *and* the diameter of the first measurement station. That second constraint forces the 1.65 mm lead above the rail to climb at 44.47° from the axis. The neighbouring edge slopes at 20.56°. A recessed return is therefore already built into the side of the lamp before the dome begins. Moving the turn lower preserved this geometry and left a small bright corner by the band.

The [convex test](parts/camber.py) leaves the rail, roll, star carrier, bearing face and tilt mechanism untouched. It allows **1.001 mm more radius at h = 4 mm**. The first land follows the 20.56° rail tangent, and the wall turns in one direction to 74.64° at the upper seat. For the broad version the largest change from the original eleven stations is 1.80 mm in radius. The round alternative comes in by 2.82 mm just under the crown.

The [low bead](parts/edge.py) still has 24 intervals. A smooth 0.048 mm rise between the two circles replaces the old stamp. The pressing comes back to the slope of the adjacent metal at each end. Its reverse follows the local normal. [Edge rolling](https://toledometalspinning.com/what-is-beading-and-edge-rolling) and [spinning design guidance](https://www.lgspin.com/what-is-metal-spinning/special-considerations) informed this detail. This is a geometric study. It does not simulate material thinning, work hardening or springback.

**Fresh checks.** The shortest sampled distance to the reverse at the bead lies between 0.79944 and 0.80000 mm. The tightest fitted radius across the bead is 2.712 mm. The smooth wall above it has radii from about 36.9 to 157 mm. With 160 intervals along the outside and 1,728 around the intermediate rings, the [quad-centre error test](parts/gauge_press.py) gives a maximum 0.288 µm on the broad blank, about 0.0025 px at 6× and 0.0075 px at 18×. The roller field with a target ratio of six to one has a median aspect ratio of 155.0 before correction and 6.021 after. The 95th percentile falls from 1,531.7 to 6.062. These estimates concern the sampled field, excluding the bead, boundary fans and optional planishing.

Using the [evaluated normal test](parts/bow.py), the same narrow panel is visible on 38 rings of the broad version with 1,202 direct paths. Its first visible centre is at (871.23, 821.46) in the 6× image. That is also the farthest right. The top of the strip is at (819.17, 719.14). The maximum sideways distance from a straight line between those endpoints falls from 92.22 px on the early return to 3.38 px. The rounder alternate gives 4.77 px over only 32 rings. Neither new profile has a positive rightward excursion from the start. The earlier, apparently smaller hook actually had **91.90 px** of excursion. Its corner simply moved closer to the enamel. These are geometric predictions. Look for independent confirmation in the photographs.

## Does light planishing change the picture?

Compare the [unworked blank](evidence/dawn-part-arcgold.webp) and [the struck one](evidence/dawn-part-arcgoldtaps.webp) with the same warm stock, geometry density and optical assembly. Only the tiny displacements applied after turning differ. The stored contact field on the struck blank is unused by this finish. The 0.84 scale limit follows the [shape and collision checks](#what-scale-of-working-survives-the-spin).

**Observed.** The sampled display patch changes by 1.058 Y′ on average, with 95% of absolute changes below 3.571 Y′. At a 0.46 mm gauge, the median along-grain difference grows from 0.591 to 0.683 Y′ and the across-grain difference from 2.050 to 2.154 Y′. Short breaks are visible along the right-hand window. The narrower reflection still turns above the enamel. Both plates retain the conspicuous upright nick. Its signed contrast across a 17 px line near x800 changes from 40.62 to 34.74 Y′.

**Decision.** Leave this as a [small-scale working option](index.html#test=pressure&time=dawn&view=part&cut=50). The body shape needs to do the large-scale work. The test did not make a strong case for applying every mark in the room.

## Does the convex curve work in the room?

[Compare the early return and the continuous draw](index.html#test=curve&time=dawn&view=part&cut=50) with the same warm burnish on both. Both outer sheets have **910,080 evaluated triangles**. Their optical parts, guard and components below the upper rail are identical. The direct illumination, seed, camera, sample count, path limits, transform, denoiser and glow are held fixed. The same mapping follows the new tool travel. That repositions some small features.

**Observed at 06:15 OFF.** On [the earlier shell](evidence/dawn-part-arcgold.webp), the reflection doubles back over the roll. On [the new one](evidence/dawn-part-broadgold.webp) it meets the rail in a single sweep. At full size the mean absolute change on the metal is 19.56 Y′, 19.43 at 894 px and 18.93 at 390 px. Red minus blue remains close, 55.61 and 54.92. The sampled proportion above 250 Y′ drops from 1.0% to below 0.05%. At 390 px the 24-fold amplitude drops from 4.20 to 3.09. The centre of the adjacent glass changes by less than 0.001 Y′ at native size. The lower outline of the unlit glass is still weak.

**Independent image check.** The room review identified a line through x = 830. Average 16 successive 12 × 8 px tiles centred at y = 688 to 808. For each tile find the difference between its mean and the weaker of the two brightest values above and below it. On [the matched curve change](index.html#test=curve&time=dawn&view=part&cut=50) the largest interruption drops from 73.51 to 1.13 Y′. With the local [bilinear resampling test](sizes.cjs) the same comparison is 69.23 to 0.84 at 390 px and 66.61 to 0.82 at 240 px. Small-size results depend on the filter and rounding of the test areas. The interruption is clear even where the fine grain can no longer be evaluated.

**Decision.** Keep the continuous draw and the earlier warm brass. The [measured paths](evidence/sweep.js) and the image agree. The brightest parts of the brass could still lose fine detail. Check that using a higher-resolution gate through the same eye. A tall, faint mark above the right edge of the enamel is a separate finish question.

## Which marks belong to the spinning tool?

Surface metrology distinguishes the *lay*, the direction of a pattern, from the height or spacing of roughness. The [NIST Surface Finish Metrology Tutorial](https://www.nist.gov/sites/default/files/documents/calibrations/89-4088.pdf#page=42) and [Mitutoyo’s examples of lay](https://www.mitutoyo.com/webfoo/wp-content/uploads/Surface_Roughness_Measurement.pdf#page=7) show why a concentric process and crossed finishing strokes should be checked separately. Neither specifies a finish for this lamp. The study uses visual and numerical comparisons, with no measured specimen or BRDF.

**First observation.** The top of the right-hand window on [the convex brass](evidence/dawn-part-broadgold.webp) still carries parallel, slightly soft streaks. There is also one fainter upright mark just above the band. It is the strongest local vertical score in the small scan region. Check these at native resolution. At 390 px the individual score is hard to separate from the rail.

**Diagnostic.** The [line reader](score.cjs) takes a 17 px line beside the right window and subtracts the mean of similar lines shifted 3 px each way. A scan over 5 near-vertical slopes checks for another mark nearby. The brightest such line measures 39.54 Y′ on the earlier return, 33.31 after planishing and 9.09 on the convex exterior. On that last shell the peak starts at (782, 782), with a horizontal shift of 0.1 px per row. These locations were chosen after looking at the earlier images. They describe a particular visible feature. They are unsuitable as estimates of physical roughness.

One position generator remains from the old finish, an object-aligned contact with scales 0.14 × 4.8 × 6.4 mm used under the oxide, roughness and normal layers. Its strokes can run almost vertically across the broad reflection. Isolate that field first. For comparison with circular marks, estimate local contrast at a nominal 0.46 mm gauge on the same arcs. On the convex blank the median along / across values are 0.780 / 3.341 Y′, a factor of 4.29. The separate [grain reader](grain.cjs) samples fixed nominal positions so that the later same-shape test can use exactly those points.

## Can an extra toner recover the gold?

Both studied assemblies carry the same 0.84-strength planishing on the earlier return. The [burnished reference](evidence/dawn-part-arcgoldtaps.webp) uses the fitting’s earlier stack. The [second finish](evidence/dawn-part-arcguardtapsamber.webp) instead places a thin amber layer on the satin preparation. The [trial coating](parts/glaze.py) attenuates the three colour channels through an effective return path of twice the film depth. Depth ranges from 1.95 to 9.75 µm. The RGB absorption constants of 3.15, 13.7 and 33.1 per mm are design choices. The model omits the angle dependence of path length. This comparison changes an entire finish stack.

**Observed.** Mean display R−B is almost identical, 55.49 versus 55.28. Mean luma falls from 149.62 to 137.81. Samples above 250 Y′ rise from 1.1% to 3.0%. The amber trial has more orange in the rightmost cheek and a whiter, less transparent centre. The narrow light bends conspicuously.

**Decision.** Leave this as a [negative colour control](index.html#test=amber&time=dawn&view=part&cut=50). The mean colour cannot tell how the metal reads across a curved window. Prefer the earlier burnish with the geometric change.

## How long is a finishing stroke on a curved surface?

Keep the [convex former](parts/camber.py), its shallow ridge, metal and glaze recipes, circular feed and glass fixed. The [cloth comparison](parts/cloth.py) changes the coordinates of four finishing fields. The 0.385, 0.116 and 0.55 mm machine passes continue around the spindle. This is a polishing test. It leaves the metal’s principal anisotropic tangent intact.

The cloth makes a shallow sweep across the lay. In a local frame the centre of a pass follows `u = s + (r B / k) cos(k a + p s + phase)`. Here `s` is millimetres of tool travel, `r` the local radius, `a` the angle around the shaft and `k` an integer. The integer closes the stroke without a seam. The radius factor bounds its angular change per millimetre of circumference by `B`. A shared, low-amplitude drift remains in the shader. The two other coordinates are the local X and Y divided by the nominal length-to-width factor.

The [field reader](parts/grainfield.py) uses the evaluated sheet and the same distance attribute as Cycles. These are projected-area-weighted medians over the camera-facing body from 6.15 to 31 mm high. The angle describes a line of constant `u` relative to the tangent around the sheet. The measurement omits jitter, fractal noise, occlusion and illumination.

| Field | Earlier local ratio | Revised local ratio | Earlier angle | Revised angle |
| --- | ---: | ---: | ---: | ---: |
| 1.09 mm polish | 5.03 | 3.84 | 0.02° | 8.00° |
| 0.083 mm scuff | 12.63 | 8.68 | 6.29° | 11.83° |
| 1.48 mm roller | 6.02 | 3.31 | 0.02° | 3.44° |
| 1.06 mm cloth | 4.83 | 3.19 | 3.14° | 12.23° |

This is a way to test shorter crossed contact on an otherwise round, turned blank. The microscopic scuff is below a pixel at 6×. Judge the wide tool marks at 6× and the small ones at 18×. The angle and ratio alone cannot show whether the finish has improved.

## Does the shape read under power?

[Switch between 06:15 OFF and 00:00 ON](index.html#test=arc&time=night&view=part&cut=50) in a comparison of the early return with amber satin and the new convex draw with the restored burnish. Both carry the 3.81 mm source guard and the same etched surface. This controls the optical assembly. To isolate *only* the dome shape use the [matched dawn pair](index.html#test=curve&time=dawn&view=part&cut=50).

**Observed.** At midnight the [earlier white hook](evidence/night-part-arcguard.webp) turns into a [single sweep of reflected light](evidence/night-part-broadgold.webp). The crown still catches blue from above. The sample on the brass becomes a little darker, from 66.05 to 57.65 Y′. R−B increases from 11.12 to 14.20. Both changes remain visible on the 390 px check. The centre of the glass is 221.1318 and 221.1310 respectively, with a corrected span of 17.99 in both. The keeper stays distinct in silhouette against the warm lip.

**Decision.** Keep this convex draw in the remaining trials. A weak, upright score just above the stars and the length of the brushed strokes around the rightmost window deserve separate checks. The dark upper shoulder is easier to assess at dawn. The night view is most sensitive to the shape of the pale window.

## Does the longer score belong to the spinning tool?

The window takes a single path across [Broadgold](evidence/dawn-part-broadgold.webp). A near-vertical hairline remains near (783, 791), a little above a star. It follows neither the circular cut nor the window. Closing the exposure or adding roughness would affect both the whole reflection and the unmarked brass.

**Test.** Trace the old material graph to a 3D noise field with scales 0.14, 4.8 and 6.4 mm along object X, Y and Z. The [replacement](parts/pearl.py) uses a 0.14 mm field with nominal 1.17 mm tangential reach and a shallow curved lead. Width, mask, duty and relief stay fixed. [The reader](score.cjs) tests five shallow slopes over 17 consecutive rows in the same patch. Compare the candidate centreline to two lines 3 px away. Look at both the maximum and the 95th percentile. A maximum can jump from one feature to another.

**Observed in the two complete assemblies.** The strongest response in the scan drops from 9.09 to 3.66 Y′ and moves to (891, 716). The 95th percentile moves only from 1.28 to 1.24. At the [new dome](evidence/dawn-part-pearlwipe.webp) the long upright score has gone but circular turning still crosses the reflection. The 10,800 shoulder samples move by only 0.14 Y′ on average. The [240 px test](sizes.cjs) still shows a rounded flank. At this size the new handling mark itself is too small to judge. These two assemblies also differ in their diffuser. The [isolated wipe](index.html#test=polish&time=dawn&view=part&cut=50) keeps the diffuser fixed. The upright response still drops from 9.09 to 3.66. With just the diffuser changed, [the control](evidence/dawn-part-pearl.webp) leaves the score in the same place and at the same strength.

## Which part of the opal should carry the frost?

[The earlier convex assembly](evidence/dawn-part-broadgold.webp) still loses its lower glass edge against the liner. Keep the 0.52 mm wall, bore, guard, keeper and bowl unchanged. In the [pearl trial](parts/pearl.py) reduce the nominal matte share on the outside from 0.46 to 0.235. Shift the inner diffuse mixture from 0.63 to 0.56 transmission. The clear part of the front sees the room. The white inner coating returns light as well as diffusing transmitted light. These are shader weights, with no measured optical density.

**Observed trade-off at dawn.** The [polished example](evidence/dawn-part-pearlwipe.webp) separates a small glint on the right, a wider reflection below centre and a distinct edge at the keeper. The 36 × 34 px centre is darker, 151.34 → 137.47 Y′. The corrected six-strip span grows from 30.81 to 36.06. The [apparent lower edge](limb.cjs) now has 20.60 rather than 6.46 Y′ absolute contrast at native size, 19.55 rather than 7.01 at 894 px and 22.39 rather than 5.62 at 390 px. The polished cover still takes on some warm colour from its surroundings. It reads a little smoky in the off state.

**Isolated optical check.** [Change just the glass](index.html#test=opal&time=dawn&view=part&cut=50). The centre reaches 137.4686 Y′ with the old wipe and 137.4684 with the new one. The lower edge contrast agrees to the recorded precision at all three sizes. The mean absolute change across the metal is 0.001 Y′ between the two cover treatments with the same wipe.

**Under power.** [The midnight pair](index.html#test=cover&time=night&view=part&cut=50) uses the same lamp stimulus and 3.81 mm projecting guard. Its central mean rises from 221.13 to 225.53 Y′ with no pixels reaching 254 in the sample. Within the glass, the corrected downwards span goes from 17.99 to 19.46 Y′. The six [strip means](readings.cjs) on the polished lamp are 211.98, 221.81, 228.15, 231.18, 231.44 and 229.47. The lower half is still fairly uniform. The edge falls away gently without losing the shadow at the top. The keeper, guard and mouth are all distinguishable in the [night frame](evidence/night-part-pearlwipe.webp). At the same time the strongest upright response on the brass drops from 14.13 to 4.18 Y′.

**Choice.** Retain this opal. The darker unlit colour is the main cost. The previous fully clear and diffuse milk trials missed opposite ends of this balance. This is a polished, opal-coated lamp in warm reflected light, with no view-facing colour mask.

## Can the final brush direction be measured from the picture?

[The lay test](lay.py) projects 78 small patches onto the evaluated convex brass at heights 9, 12, 15, 18, 21 and 24 mm and azimuths 3.5° to 51.5° at 4° intervals. Each 2.4 mm patch has a 21 × 21 grid with a local correction for radius. Subtract a fitted quadratic within each patch to suppress the broad light gradient. The principal direction of the remaining gradients gives the angle of the marks relative to a circular cut. A synthetic test checks four known directions. The reading includes any surviving material structure, reflected edges, sampling and filtering. It cannot identify an individual scratch.

The right side covers 42 patches from 27.5° outwards. In the two dawn exposures the median absolute direction there is 3.66° on Broadgold and 3.57° after redirecting the single score and changing the cover. The median residual RMS is 2.30 and 2.31 Y′. Removing the score alone was never likely to correct a sense of wide, parallel streaks. This is the reason to test [several shorter finishing passes](#how-long-is-a-finishing-stroke-on-a-curved-surface).

**Same lamp, shorter polish.** [Swap the two exterior finishes](index.html#test=turning&time=dawn&view=part&cut=50) with the polished cover and new holding ring fixed. The evaluated sections of Broadgold, Pearlwipe and Dressed are identical. In this last pair only the coordinates of the four finishing fields change. There is no new layer of marks, colour adjustment or light.

| Native 6× at 06:15 OFF | Earlier wipe | Crossed polish |
| --- | ---: | ---: |
| 78 patches, median absolute angle | 3.02° | 5.81° |
| 42 on the right, median absolute angle | 3.57° | 7.66° |
| Right, median directional coherence | 0.712 | 0.677 |
| Right, median residual RMS in Y′ | 2.31 | 2.78 |
| Fine contrast ratio across / along at 0.46 mm | 4.29 | 3.22 |
| Dark interruption in the right window in Y′ | 1.13 | 1.06 |

**Observed.** The shoulder [before](evidence/dawn-part-pearlwipe.webp) has nearly straight strokes through much of the main reflection. More of the brushwork in [the new polish](evidence/dawn-part-dressed.webp) wraps around the narrow window as the brass curves away. The median deviation grows, yet most of the fine cuts are still circumferential. The mean absolute change over the 10,800 shoulder samples is 4.08 Y′. The mean red-blue difference barely changes, from 54.90 to 54.57. The hold-out glass sample changes by 0.0003 Y′. The new surface has slightly more mottling on the warm edge. The scan for a narrow score now reports 4.66 instead of 3.66 at its strongest point, well below the original 9.09.

**Choice.** Use Dressed. The crossings keep the colour and the broad reflection while avoiding a long parallel smear. At 390 px the colour transition carries much more of the effect than the individual marks. Use the fixed 18× crop to check the mottling. The angular readings describe this finish under this camera and light.

## What changed on the finished lamp?

**Dressed** is the [separate entry point](study.py). It keeps the second fitting’s mechanism, star carrier, bearing diameters and room anchors. A continuous brass shoulder replaces the repeated flutes. The brush follows distance along the curve. Only the finishing passes cross the circular lay. Inside, a separate returned liner and a ceramic socket support the flashed cover and a guarded disk. [The section data](evidence/section.js) come from actual intersections with the evaluated assembly. The light centre remains 6.476 mm off the shade axis in that section.

**The exterior.** The 6× [second fitting](../../evidence/fitting/dawn-part-revised.webp) and [Dressed](evidence/dawn-part-dressed.webp) are at 06:15 OFF. Both are 1,608 × 1,140 px at 28 samples, seed 23, AgX Medium High Contrast at +1 EV and the same Cycles CUDA backend. The two dark slots in the broad window measure 85.35 and 66.45 Y′ on the earlier lamp. At the same positions on the new dome the values are 21.26 and −18.07. The negative value means that the second dark slot has become part of a bright slope. Remaining dark bands include real separations between lights, so these two values alone would be a poor design target.

On the same six calibrated arcs, the 24-fold component falls from 11.04 to 3.33 Y′. The [size check](sizes.cjs) repeats the measurement after reducing the entire head gate. It rescales both coordinates to the actual integer image dimensions. The older [brass-only comparison](brass.cjs) uses the horizontal scale in both axes, so small-size values can differ slightly.

| Width of complete 6× gate | Earlier ripple | Dressed ripple |
| ---: | ---: | ---: |
| 894 | 11.09 | 3.28 |
| 560 | 11.08 | 3.17 |
| 390 | 10.96 | 3.07 |
| 360 | 10.99 | 3.11 |
| 240 | 10.66 | 3.10 |

The warm window runs to the enamel in all five reductions. At 240 px the overall shape and the broad glint survive, while the tool marks and the facets of individual stars become difficult to judge. Inspect those at native scale.

**Assembly.** [The census](verify.py) compares evaluated vertex positions, polygon and loop data, sharp flags, smoothing, material indices, transforms and slot identities, including curves after conversion. All 72 earlier part identities are present. 68 are identical under this test. The changed parts are the shell, socket nut, source and offset neck. Three separate parts support the new optics. Total triangle count is 3,177,046. The shade alone accounts for 910,080. Building again with explicit defaults gave the same fingerprints. This comparison checks the geometry. The [in-room audit](hostcheck.py) also checks the material slots, node inputs, links, power and first page hit after assembly.

**Under power.** [The midnight pair](index.html#test=result&time=night&view=part&cut=50) uses the same scene light and exposure as its own control. The earlier brass catches several narrow bars. Dressed shows a blue crown and two warmer sweeps. The 24-fold amplitude falls from 9.08 to 3.07 Y′ at native size, 9.26 to 2.90 at 390 px and 9.14 to 2.98 at 240 px. The [last change to the brush alone](index.html#test=turning&time=night&view=part&cut=50) increases the median absolute direction over the right-hand patches from 4.47° to 6.82°, against 3.57° to 7.66° at dawn.

The centre of the glowing glass moves from 254.91 to 225.53 Y′ with no change to the 18.0 emission control. In a 36 × 34 px sample the number of pixels at or above 254 falls from 1,224 to zero. The corrected downwards span goes from 0.09 to 19.46 and the horizontal span goes from 0.07 to 14.40. The lighter lower part of the glass still varies less than the area near the holder. At 390 px the difference between the centre and two adjacent liner patches becomes 123.68 Y′ instead of 14.83. The [small-size test](sizes.cjs) uses 36 × 20 px areas centred at (544, 890) on the globe and at (371, 860) and (720, 940) on the liner, all in 6× coordinates. It bilinearly samples the same areas after reduction. This is a wider comparison than the [local edge test](limb.cjs).

## What survives a close inspection of the brass?

The [earlier dome](evidence/dawn-flare-fitting.webp) and [the new polish](evidence/dawn-flare-dressed.webp) are 1,440 × 1,080 px Cycles exposures through the same eye. Move to (1,433, 351) on the 1,664 × 936 camera and take an 80 × 60 px field at 18 times the linear density. Both runs use 56 fixed samples, seed 23, a 32 px guard on every side before the crop, denoising, the room glare and +1 EV in AgX. The guard keeps the filter from starting at the displayed border. The same part of the window can be seen in the 6× head. These are native renders, with no sharpening or upscaling.

**At dawn.** The old sleeve of metal has several almost parallel light and dark bars. Small pips and circular cuts are present, including thin upright marks. Dressed gives a gentler silhouette below the collar. The returning reflection widens smoothly as the brass curves away. The centre has fine concentric strokes interrupted by short glints. The right edge is warmer and more mottled. The star carrier and its transverse silver details below are unchanged. At 390 px the step from one bar to the next still dominates the earlier image, while the tool marks on the revised shade become a much finer texture.

**Separation of scales.** The [fixed arc test](grain.cjs) uses nominal positions common to both shapes. The ratio of local contrast across the circular grain to that along it at a 0.095 mm half-step is 3.12 → 3.94. At a 0.46 mm half-step the ratio rises from 1.53 to 2.85. This does not contradict the reduction from 4.29 to 3.22 measured when changing only the finishing strokes at 6×. These are different comparisons at different spatial resolutions. The original pressed ribs spread a lot of variation in the direction along the cut. In the [local patch test](lay.py) on the actual Dressed blank at 18×, the median angle relative to the tangent is 4.43° at dawn with a median coherence of 0.693. The finest cuts are still strongly circular.

**Separate image passes.** Use the [unfiltered](evidence/signal/dawn-flare-fitting-noisy.webp), [denoised](evidence/signal/dawn-flare-fitting-clean.webp) and [post-glare](evidence/signal/dawn-flare-fitting-glow.webp) shoulder from the earlier exposure. Compare [unfiltered](evidence/signal/dawn-flare-dressed-noisy.webp), [denoised](evidence/signal/dawn-flare-dressed-clean.webp) and [post-glare](evidence/signal/dawn-flare-dressed-glow.webp) on Dressed. Crops are 966 × 417 px at (123, 423), corresponding to the earlier 6× filter test. The broad bands appear on the first fitting before filtering. The denoiser removes most noise plus some fine signal, and the glow mainly affects the brightly lit area. In the original crop the mean absolute change after denoising is 5.78 Y′ and after glare 1.38. The new crop gives 7.12 and 0.87. The mean absolute discrepancy between the view-transformed post-glare sidecar and the delivered PNG is below 0.28 Y′ in both crops.

**Bright flecks.** Some sparks show at the edge of the large window. The [fleck test](flecks.cjs) reports a positive difference over 16 Y′ between a pixel and the mean of the four neighbours 3 px away along the axes. This is a description of a visible mark, with no implication of a measured physical pit or a rendering error. At dawn the patch at (1,015, 672), 152 × 244 px on the warm side, contains 21 such pixels on the old fitting and 108 on the new lamp, 0.057% and 0.291%. Each has exactly four isolated pixels with no other bright excursion in its immediate eight neighbours. In the middle at (397, 468), 279 × 280 px, the bright counts are 342 → 690, including 36 → 38 isolated pixels. Most of the increase lies in small groups along tool marks. The 390 px comparison shows no continuous bright seam.

**At midnight.** Compare the [earlier bell](evidence/night-flare-fitting.webp) and [Dressed](evidence/night-flare-dressed.webp) at [the same 18× gate](index.html#test=result&time=night&view=flare&cut=50). The old dark divisions remain visible even at 390 px. The spun bell has a soft blue shoulder, a single broad reflection and an amber turn to the right. At 0.095 mm the contrast ratio across and along the arcs is 3.64 → 3.82, at 0.46 mm it is 1.54 → 2.81. The latter difference survives reduction to 390 px at 1.37 → 3.19. These ratios reflect the combination of curvature, tool direction and light.

The right patch at night has 118 → 135 bright pixels (0.318% → 0.364%), of which 25 → 14 are isolated. In the middle the counts are 354 → 520, including 36 → 74 isolated. On the new lamp, 87.0% of the right-hand dawn excursions reappear within one pixel at night. Moving the sample positions sideways by −18, −12, +12 and +18 px gives 2.1% on average. The corresponding figures for the middle are 82.5% and 6.0%. The glints tend to stay in place as the lighting changes. That supports the reading of short broken tool marks. The camera and seed are identical, so this test cannot exclude residual sampling noise. The fine marks diminish with image size and I kept them. The 18× test uses the [same approach at dawn](index.html#test=result&time=dawn&view=flare&cut=50).

**Night passes.** The [comparison page](index.html#test=result&time=night&view=flare&cut=50) includes all twelve 18× crops under “Follow one reflection through the denoiser”. In the [earlier exposure](evidence/signal/night-flare-fitting.json) the mean absolute changes were 5.49 Y′ after filtering and 0.47 after glare. On [Dressed](evidence/signal/night-flare-dressed.json) those figures are 5.60 and 0.03. At midnight the final broad sweep in this part of the metal is almost unchanged by glare. The difference between the transformed final pass and the delivered PNG is about 0.28 Y′ in both cases.

## Does the dome still read with the whole lamp in view?

Use the [daylight desk](index.html#test=result&time=dawn&view=whole&cut=50) and [midnight desk](index.html#test=result&time=night&view=whole&cut=50). Both real 2× exposures cover an 860 × 1,140 px portrait from (1,234, 222) in the room. Open **Full frame**, choose a width, then press **V** with the image in focus or use the two buttons to alternate plates. Each uses 28 samples, AgX Medium High Contrast at +1 EV and seed 23. Nothing in the lamp stand, counterweight, cup, book or window has moved.

**Observation.** At [dawn on the first fitting](../../evidence/fitting/dawn-whole-revised.webp), the patches on the right can look like vertical facets. On [the new head](evidence/dawn-whole-dressed.webp) there is one broad window, a small warm return and a dark roll just inside the rim. The socket and rim now separate the darker globe from the liner. At [midnight on the older lamp](../../evidence/fitting/night-whole-revised.webp), repeated stripes still show even at 240 px and the whole opening appears luminous. On [Dressed](evidence/night-whole-dressed.webp) the brightest area is confined to the globe, with a much darker lip and a noticeably weaker halo. The shoulders retain some cool reflected sky. The azimuthal amplitude below was measured on the same arcs in actual 2× renders, after reduction where specified.

| Width of portrait | Earlier dawn | Dressed dawn | Earlier midnight | Dressed midnight |
| --- | ---: | ---: | ---: | ---: |
| 860 px | 10.89 | 3.14 | 9.05 | 2.94 |
| 560 px | 10.82 | 3.17 | 9.09 | 2.90 |
| 390 px | 10.56 | 3.11 | 8.96 | 2.90 |
| 360 px | 10.60 | 3.20 | 8.94 | 2.93 |
| 240 px | 10.36 | 3.03 | 8.79 | 2.91 |

The [size test](sizes.cjs) reports the 24-fold component in Y′ levels over 255. This is specific to the earlier die. It is not a measure of general image quality. Fine cuts on the brass disappear on the smaller images. The continuous reflection and distinct lamp opening remain visible.

**Cost in apparent brightness.** In [the four paper patches](parts/meter.py), native dawn means on the new lamp differ by less than 0.01 Y′ from the earlier lamp. At midnight the corresponding changes are 189.58 → 185.12, 203.73 → 199.19, 211.54 → 207.06 and 182.64 → 178.60. The printed page remains legible but loses a little warm light. Six pixels beyond the rim, a narrow strip on the dark mullion falls from 47.01 to 8.35 Y′. At 42 px it falls from 18.23 to 6.68. This is a material and source change at a fixed camera and exposure. The original task panel remains enabled. Distinguish the changed appearance of the halo from the light reaching the page by switching the lamp alone with the sky fixed.

## Where does the globe meet the holder?

The [second fitting by day](../../evidence/fitting/dawn-bulb-revised.webp) and [the new head by day](evidence/dawn-bulb-dressed.webp) are independent 1,476 × 1,080 px exposures. They use 28 samples, a width of 82 room pixels at 18× and the same eye and light as the corresponding 6× images. The crop starts at (1,360, 383) on the original sensor. It deliberately cuts into the right edge of the glass to keep its seat and the far left of the rim at the same scale. The full outline is visible in the [wider head comparison](index.html#test=result&time=dawn&view=part&cut=50).

**By day.** The ring now curls under the bead on the glass. Its front carries a short blue reflection and a bright lower edge. The far left of the lip has a warm shadow in the space between the two returns, with a much darker line along the bottom. The long streak across the first liner has gone. A broad region of the new pale liner still looks quite uniform, particularly left of the glass. The unlit cover reflects a soft window and a lower rectangular glint. Its darker, warm tint is the cost of the polished face and internal white layer.

**Samples.** The independent [native meter](parts/meter.py) places a 108 × 100 px rectangle at (1,169, 496). In the dawn comparison its mean falls from 176.37 to 137.17 Y′ and its standard deviation rises from 8.11 to 13.92. A second 108 × 100 patch on the liner at (584, 425) rises from 119.92 to 152.96. In the new lamp's scene-linear pass the mean on the cover goes from 0.1281 before denoising to 0.1290 afterwards, then 0.1291 with glow. The old 18× glass control has only the display image. Do not divide two displayed Y′ numbers to infer a change in energy.

[The size check](sizes.cjs) maps the previous six downward samples and five transverse samples onto the glass. Multiply each 6× pixel boundary by three and subtract (432, 2,106). This test keeps the first row at y = 858 in the old coordinates to exclude the keeper. The new native dawn span is 39.16 down and 31.66 across, compared with 23.66 and 24.98. At 390 px the new spans are 39.10 and 31.63. This measures a distinct contour and reflection. A smooth central field can still look flat between the sample positions.

**Under power.** Compare [the old luminous opening](../../evidence/fitting/night-bulb-revised.webp) with [the guarded source](evidence/night-bulb-dressed.webp) or [move the divider](index.html#test=result&time=night&view=bulb&cut=78). All 10,800 pixels in the earlier centre reach Y′ ≥ 254 with a mean of 254.91. On Dressed the mean is 225.53, the standard deviation is 4.50 and none of these pixels reaches the threshold. The downward range rises from 0.06 to 19.24 and the range across the glass from 0.02 to 13.40. At 390 px the new values are 19.20 and 13.45. The lifted surface above the glass casts a soft shadow around the top. The lower part remains quite even. The ellipse of the lip and the narrow line of the retaining ring have distinct reflections.

On Dressed the new mean on the cover is 1.0242 in the unfiltered linear pass, 1.0268 in the denoised image and 1.0880 after glare. The expanded scene values and comparison in the final display transform distinguish bright glass from a clipped centre. A few parts of the metal still carry narrow, very bright highlights. The liner at the same fixed position changes from 240.36 to 104.50 Y′. This is a deliberately different optical stack under the original 18.0 / 2.124 emission drivers. The original lining material remains on the inner crown of the outer sheet. The closer pale sheet receives light in the cavity. The shield and cover intercept much of the source near that surface. This physical change reduces the diffuse glow around the fitting.

## Can one colour saturate while the glass still looks round?

The earlier clipping test uses a high weighted brightness, Y′ ≥ 254. A warm patch can stay below that threshold even when one channel reaches its last code. Measure the channels individually on native display PNGs. For this test use [the same centre rectangles](sizes.cjs) before scaling. The [6× reader](readings.cjs) also reports this for the rejected prototypes. Counts below are independent. Do not add across channels.

| Midnight native view | Pixels | Y′ ≥ 254 | R = 255 | G = 255 | B = 255 |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2× second fitting | 132 | 132 | 121 | 121 | 101 |
| 2× spun bell | 132 | 0 | 2 | 0 | 0 |
| 6× second fitting | 1,224 | 1,224 | 1,132 | 1,132 | 964 |
| 6× first opal | 1,224 | 0 | 1,132 | 0 | 0 |
| 6× downward disk | 1,224 | 0 | 1,131 | 0 | 0 |
| 6× etched guard | 1,224 | 0 | 0 | 0 | 0 |
| 6× spun bell | 1,224 | 0 | 35 | 0 | 0 |
| 18× second fitting | 10,800 | 10,800 | 9,888 | 9,888 | 8,848 |
| 18× spun bell | 10,800 | 0 | 282 | 0 | 0 |

**Interpretation.** The first opal cover recovers green and blue range but leaves red at 255 over most of the centre. The [guarded, etched lamp](evidence/night-part-arcguard.webp) is below the limit for each channel in this 6× sample. [Dressed](evidence/night-part-dressed.webp) trades a small number of full red values for a clearer contour when unlit. At 18× that fraction is 2.61%. The new lamp avoids a broad white disc. It does not preserve every red code. A 255 count depends on the view transform, quantisation, dither and encoding. It cannot establish where the radiance itself was clipped. Use the linear passes to examine that question independently.

## How much remains at room width?

The [earlier room at dawn](evidence/dawn-reading-fitting.webp) and [the new head at dawn](evidence/dawn-reading-dressed.webp) are 1,664 × 936 camera renders. Both use the normal desk, original atlas, original planetarium and matching lamp pose. Only the lamp study differs. These are isolated lamp tests in the room. A combined edition can change nearby reflections. The camera registration residual is below 0.0002 px here. The samples, seed, denoiser and display transform are the same as the two desk portraits.

The earlier bell has two tall dark streaks around the small rectangle of light. They divide the right side into what look like facets. The revised lamp has a wide pale centre and an amber turn by the window. At the native room width the [24-fold component](sizes.cjs) at dawn falls from 9.88 to 3.31 Y′. At 894 px it falls from 9.63 to 3.10. The mean level on those arcs changes from 146.54 to 142.80 at native size. The broad bands were reduced much more than the overall brightness.

In the 390 px room, the entire mouth spans only about 36 px. The star points, brush marks and contact details are lost. The warm outer edge, dark line around the bowl, blue inlay and turned shape still register. There are too few pixels for a reliable estimate of eight repeating bars on the test arc here. The [size check](sizes.cjs) stops reporting that estimate below an arc width of 64 px. The signed difference between the centre and adjacent liner samples at this width is 42.08 → −23.00 Y′. The darker glass remains distinct. This difference is sensitive to interpolation at such small sizes.

At midnight the [earlier shade](evidence/night-reading-fitting.webp) attracts the eye with a very bright opening and a broad glow. The [new lamp](evidence/night-reading-dressed.webp) is more restrained. Two soft brass reflections and a thin blue strip remain visible against the window. The warm area on the book is still clear. At 390 px the new glass is just a small patch of peach inside the lip. The older version is easier to identify as switched on at a glance. I kept the second sheet and the lit globe because the lamp retains its shape at larger sizes and the warm desk remains legible.

At native width the 24-fold amplitude is 8.33 → 3.44 Y′ at midnight. At 894 px it is 8.13 → 3.26. The mean reading on those arcs falls from 72.31 to 57.91. The difference between the centre and liner on the 390 px room goes from 16.07 to 128.62 Y′. These are native room recordings reduced as a whole. Separate [dawn](index.html#test=result&time=dawn&view=reading&cut=88) and [midnight](index.html#test=result&time=night&view=reading&cut=88) links place the divider on the lamp.

## Does the book still receive the reading light?

The two hours in the window comparison have different skies. To isolate one switch keep the room at midnight. Compare the [lamp off](evidence/atlas-dark-beam-dressed.webp) and [lamp on](evidence/atlas-night-beam-dressed.webp) with the neutral arm, same physical camera, 1,440 × 960 pixels, 32 samples, seed 23, AgX Medium High Contrast at +1 EV and CUDA. The camera now looks down onto the table. The brightest mark on the right of the dome is still present when the lamp is off. It belongs to the surrounding light. The overhead view also exposes the top socket, the cup behind the pool of light and the far side of the book.

**Method.** [The switching fixture](../fitting/switch.py) runs the room resolver at midnight twice, changing only the reading light. [The host check](hostcheck.py) independently verifies that building this example directly before room lighting yields the same 75 evaluated parts and material inputs as the experiment. [The meter](parts/meter.py) adds output sockets only. It saves unfiltered and denoised linear RGB, linear RGB after glare, and two Cycles light groups. `Panel` is the room's existing area source. `Lamp` groups the bulb, neck and shade plus the new cover and liner where present. The controls remain 18.0 for the source, 2.124 for the inner crown and 515,000 for the broad panel in the scene's millimetre convention. All three are zero in the dark control. These values have no calibrated conversion to electrical watts.

**Point of aim.** Cast the central ray from the panel to the curved atlas. Map that first hit into the overhead sensor. [The page check](paper.cjs) requires matching hit coordinates and projected rays for the two power states. It compares 29 × 29 px squares centred on (515, 731), (697, 676) and (820, 670), corresponding to the two stops and the neutral position in order of increasing x. It reads the same three fixed positions on each image. The centre of the beam does not have to be the brightest part of the reflected image. Paper tilt, printed ink and the other room lights affect the measurement.

**Neutral result.** At the neutral hit on the right leaf, the denoised mean linear Y before glare rises from 0.0964194 to 0.3196680, a factor of **3.3154**. After glare the values are 0.0964194 and 0.3196733. Before denoising they are 0.0959122 and 0.3179814. The central ray still touches (307.8629, 43.9439, 53.9327) mm with or without power. The shoulder reflections show the blue strip and the same two broad sweeps in both images. Only the powered view has the strong warm patch on the printed page.

The two light group signals at that spot on the powered lamp are 0.2213084 from the area panel and 0.0013315 from the lamp parts, compared with zero in both groups when switched off. Their sum differs slightly from the observed change on the unfiltered image. The room contribution was sampled separately in each exposure, and the denoiser acts on the whole image. These measurements are reflected radiance in the camera. They are neither an incident lux measurement nor an independent simulation of a bulb lighting the atlas on its own.

**Earlier fitting.** [Slide between the two brass domes](index.html#test=above&time=night&view=beam&cut=50) in a 456 × 276 pixel crop starting at (734, 32). This is a second view of a curved surface under room lighting. The earlier brass shows several thin light and dark bars, especially on the right. The smooth reflection on the spun bell survives the change of viewpoint. Compare the earlier images [without](evidence/atlas-dark-beam-fitting.webp) and [with power](evidence/atlas-night-beam-fitting.webp) to distinguish the reflected lights from the bright underside.

| Mean linear Y on a 29 × 29 patch | Left | Neutral hit | Right |
| --- | ---: | ---: | ---: |
| Earlier fitting, switched off | 0.11454 | 0.09637 | 0.11878 |
| Spun bell, switched off | 0.11456 | 0.09642 | 0.11885 |
| Earlier fitting, on | 0.25037 | 0.35849 | 0.56000 |
| Spun bell, on | 0.23143 | 0.31967 | 0.48912 |
| Earlier panel contribution | 0.11602 | 0.22097 | 0.36410 |
| New panel contribution | 0.11632 | 0.22131 | 0.36477 |
| Earlier lamp parts | 0.02034 | 0.04032 | 0.07071 |
| New lamp parts | 0.00045 | 0.00133 | 0.00218 |

These four pictures all keep the arm at 0°. Left, neutral and right refer to sample positions on the page. The first four rows are denoised before glare. The last four are light group readings on the powered image. The panel power, transformation, page hit and projection are identical. Its measured contribution at the central patch rises by 0.15%. That small difference can include sampling variation. The parts of the lamp contribute much less because the luminous surfaces are shielded. The total on image there falls by **10.83%**. The increase from switching the lamp on falls by 14.83%. These two percentages have different denominators. The earlier on to off ratio was 3.7201, compared with 3.3154 on the new lamp. I kept the original panel unchanged. Recovering a brighter halo by increasing it would change the illumination of the book as well.

## Do the stops bring the light across the atlas?

Try [the three positions](index.html#beam). Select −12°, 0° and +12° and use **Off** and **On** at each angle. All six images share the midnight desk, overhead view, physical panel size and output settings. Each on image uses the same lamp power. The marker is the first page hit by the central ray. Open its image to see the plate without the marker. At 0° a second selector changes to the earlier fitting with the same pose and switch state.

| Pose | First hit in mm | Page sample before glare, off → on | Ratio |
| --- | --- | ---: | ---: |
| −12° [off](evidence/raised-dark-beam-dressed.webp) · [on](evidence/raised-night-beam-dressed.webp) | Left leaf (212.11, 44.47, 96.21) | 0.11445 → 0.23938 | 2.09 |
| 0° [off](evidence/atlas-dark-beam-dressed.webp) · [on](evidence/atlas-night-beam-dressed.webp) | Right leaf (307.86, 43.94, 53.93) | 0.09642 → 0.31967 | 3.32 |
| +12° [off](evidence/lowered-dark-beam-dressed.webp) · [on](evidence/lowered-night-beam-dressed.webp) | Right leaf (371.63, 31.70, 36.22) | 0.11848 → 0.53886 | 4.55 |

**Observation.** At the raised stop the pool extends across the left constellation. At the lower stop the spiral page and the saucer brighten. The first table uses a different patch at each angle. To check motion with fixed samples, compare the light group of the broad source alone.

| Angle | Left square | Middle square | Right square | Right divided by sum |
| --- | ---: | ---: | ---: | ---: |
| −12° | 0.12402 | 0.20750 | 0.28806 | 46.49% |
| 0° | 0.11632 | 0.22131 | 0.36477 | 51.93% |
| +12° | 0.09591 | 0.20681 | 0.41462 | 57.80% |

**Reading.** The central hit moves across the gutter. The right square gets progressively brighter, and the left gets darker. In this geometry the right sample is brighter than the left at every angle, even with the central ray on the left leaf. The source subtends a broad angle from the book. Distance, angle and the printed surfaces affect what the camera sees. Three squares cannot establish the fraction of total energy reaching each page.

**Assembly check.** [The numerical result](evidence/beam.js) includes each matched hit, the projected point and all five channels at all three patches. The [in-room check](hostcheck.py) independently compared a fresh build before lighting to each experiment, including the three powered poses and the neutral off state. The same 75 evaluated parts and material inputs passed. Off and on target the same sampled point within each pair. The hinge, weight, opening and task panel turn together. No other light was repositioned.

## What does a view from below reveal?

Compare [the earlier shell](evidence/dawn-under-fitting.webp) and [the new one](evidence/dawn-under-dressed.webp) or [move the divider](index.html#test=result&time=dawn&view=under&cut=50). The [inspection camera](parts/pilot.py) aims at (438, 232, −69) mm from an offset of (−76, −139, 122) mm. Its 128 mm horizontal field at the target is rendered at 1,120 × 997 with 28 samples. The lamp is off under the same dawn sky. This camera is below the fitting. It cannot be obtained by zooming the original window image.

The earlier white bubble projects from an amber neck with little indication of how the glass stays in place. In the new view the socket, projecting sleeve and lip give the glass a defined seat. The broad lining is lighter and less orange, though quite even. A narrow bright edge picks out its curl. There is a pronounced dark ring under the outside of that curl. The two rolled sheets leave a real gap. No stripe was painted into that recess. The recess reads almost black at the top and still looks dark at 360 px. This diagnostic is deliberately severe. In the normal oblique room view the ring appears as a narrow shadow.

[The section check](geometry.cjs) intersects each side of the main brass wall with a horizontal radius through every saved liner station below −3.45 mm in the shade frame. The widest part of the liner reaches r = 49.113 at h = −5.100 mm. The first wall of the outer brass is then 2.303 mm further out. Among these stations the smallest radial separations are 2.2942 and 2.2943 mm on the two sides. This is a sample on the plane through the axes. It does not bound the minimum clearance of the complete surfaces. The separate [fit test](verify.py) leaves 3.923 mm of radial aperture reserve against the task panel and 2.319 mm from its plane to the cover on this default.

The new gap puts the cut edges inside the fitting. The two curls turn in opposite directions and the 0.54 mm liner attaches at the upper crown. The retaining ring overlaps the glass bead by 0.25 mm. Inspect **Inside the lamp** on the comparison page for separate views of the lower edge, glass seat and top nut.

## Does compression bring the bands back?

The [camera record](evidence/measurements.json) indexes 57 plates, including six reused fitting controls. All 49 registered comparisons passed the camera, light, rendering and source checks in [the packer](pack.cjs). The two ray-depth pairs deliberately change the bounce limits and the power comparisons change the reading light. The measurements retain those differences explicitly. Eight power studies use 32 samples and four shoulder macros use 56. The other 45 use 28. All run on the same queued CUDA backend. The largest saved registration residual is 0.00241 px or less. The [pass check](passes.cjs) also verifies the twelve extracted 18× crops against the hashes of the parent passes.

[The size record](evidence/scales.json) stores the native results for 20 final camera plates. Each of the two lamps appears by day and night in the room, whole lamp, head, brass and glass cameras. [The independent recomputation](scales.cjs) reopens their WebPs, reduces each to the same widths and compares the same registered measurements. The two lower views are outside this test. Only use the direct PNGs for channel counts or for sub-code differences.

- The largest movement of the 24-fold level after encoding is 0.36 Y′ on the earlier dawn room at 894 px. This is small next to the measured change of 6.53 at that width. The decision to replace the earlier die survives compression.
- The largest shift of the glass-to-liner measurement is 4.02 Y′ on the 360 px midnight room. This sample spans only a few final pixels. Tiny features on the opal cannot be assessed there.
- At native 18× the red-at-255 count on the new glass is 282 on the PNG and 388 on the WebP. The mean is 225.53 → 225.61 Y′. On the earlier cover, blue-at-255 changes from 8,848 to 10,296. Both versions keep the same counts for Y′ ≥ 254 as their PNGs. High-code counts in individual colour channels are far more sensitive to the encoder than the broad shape of the reflection.

These measurements compare derivatives of the same renders. They do not estimate rendering uncertainty. A second seed would be needed to measure sampling variation.

## Does the measuring apparatus change the image?

The earlier [second fitting](../../fitting.html#motion/atlas) has its own six switch exposures without our five extra EXR outputs. [The cross-check](transfer.cjs) compares the camera, light, settings, sampling, first hit, panel position and projection in both studies. All six agree. There are also two neutral duplicates of the *same* fitting captured in the reflector experiment with light groups enabled. These test the extra measurement passes and the separate replay together.

**At 0° with the earlier fitting.** In the original 1,440 × 960 PNG comparison, 143 of 4,147,200 colour channel values differ on the off image and 179 on the on image. The largest difference in either pair is one level out of 255. This supports a negligible effect in the displayed neutral frame. The image files are not identical, and this one comparison cannot isolate measurement code from ordinary render variation.

**Changed head.** In the original PNGs at −12°, 0° and +12°, mean display Y′ for the powered samples changes from 178.30 to 174.11, 187.03 to 182.58 and 206.91 to 202.96. In the corresponding dark controls the mean changes by less than 0.05. [See the independently recorded page hits](../../INVESTIGATION.md#is-the-brighter-atlas-a-result-of-changing-the-sky). These differences are consistent with the earlier observation of a slightly dimmer lit page at 2× and with the separate measurements of the panel and the visible lamp.
