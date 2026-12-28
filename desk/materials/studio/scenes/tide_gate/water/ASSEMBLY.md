# Counting the submerged steps

**Geometry correction.** The original `day-layout`, `day-both`, `shelf-both` and `dawn-both` fixtures assigned 40 of 240 tally boxes to the preceding course's XY transform. The comparisons below use registered replacements for those four frames. The untouched base, clear and finish controls stand. [Earlier source](legacy/) preserves the failure. Read the [registration audit](REGISTRATION.md) and [turn test](TURNED.md) for the later findings.

[Original study](README.md) · [Original meter](assembly/meter.json) · [Replacement meter](assembly/aligned/meter.json) · [Opt-in code](shoal.py) · [Crop runner](assembly.py) · [Meter source](assembly.cjs)

## Why does the daylight flight look white?

In the [revised painting](../art/water-and-glass.png), a mint shelf, broad blue edges and long leaves separate the landing from the channel. The [dawn painting](../art/dawn.png) keeps these cues under reflected light. Both are design references. The following evidence comes from the actual harbour assembly. It includes the depth rod, tally marks, sea mist, quay, cliffs, aerial water sheet, sky and all seven study components. There is no separate elevated fog layer.

| Daylight, frozen water | Same surface with the inlet volume disconnected |
| --- | --- |
| ![Bright pale tread faces and a staff on blue-striped stone](assembly/day-base.webp) | ![Colour loss removed, still bright](assembly/day-clear.webp) |

The two crops keep surface normals, moving mesh, bottom, spring and lights fixed. The second removes both absorption and scattering from the inlet. It loses the blue channel and the distant edge is still difficult to locate.

| Depth | Projected cobalt width at x = 870 | Reflection share on stone | Reflection share on mosaic | Raw contrast | Display contrast | Display without volume |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.14 m | 6.42 px | 16% | 8% | .327 | .061 | .058 |
| 0.35 m | 4.93 px | 22% | 32% | .206 | .041 | .041 |
| 0.61 m | 4.01 px | 24% | 40% | .180 | .031 | .031 |
| 0.93 m | 3.48 px | 24% | 57% | .146 | .031 | .033 |

Three effects interact. First, transmitted light on pale stone supplies 1.450 of 1.733 linear luminance on the near step. AgX and denoising put the nearest slab and mosaic at roughly 225 and 199 on an 8-bit display. Second, the returning sky and shore account for 57% of the fourth mosaic's linear luminance. Third, its projected width is only about 3.5 pixels before ripple distortion. The volume reduces the fourth raw contrast from .208 to .146. **Removing it gains only .002 display contrast there**. Keep the water and change the surfaces and spacing.

## Interventions

**Finish** changes optical properties with the original vertex positions. The lightest pale slab pigment falls from (0.92, 0.845, 0.671) to (0.47, 0.58, 0.46) in linear RGB. The new cobalt range is (0.003, 0.009, 0.054) through (0.006, 0.053, 0.138). The inset is muted ochre. Darker marl and shell sand surround the shoulders. These are pigment choices for this light. For submerged specular response, [calcite's two indices](https://www.science.smith.edu/geosciences/petrology/petrography/calcite/calcite.html) divided by 1.333 span about 1.11–1.24. Use 1.16 for a rough stone proxy and 1.14 for the fired glaze. Neither is a measurement of a slab or tile.

Absorption becomes (0.76, 0.145, 0.081) and scattering (0.025, 0.064, 0.10) m⁻¹ in the continuous body. The green extinction is 0.209 m⁻¹. For scale, [Mobley, Table 3.11](https://misclab.umeoce.maine.edu/education/Light%26Water/D%3A/PAPER/Chapter3.pdf#page=53) lists coastal beam attenuation 0.398 m⁻¹ at 530 nm and scattering 0.219 m⁻¹ around 514 nm. Those finite bands do not specify RGB. The stronger red loss and green-blue balance here are art direction. The shader bump distance tapers from 24 mm offshore to 5 mm within 2.72 m of (2.65, 4.88, 0), returning smoothly to its offshore value at 5.2 m. The mesh, wave time, refraction, transparent shadows, spring, global illumination and exposure stay fixed.

**Layout** uses the original finishes. The four edges move from q = (3.23, 4.27, 5.25, 6.10) to **(3.18, 4.35, 5.48, 6.75) m** with `Y = q + 0.18 (X − 0.9)`. The original slope was 0.34. The last corner reaches Y = 7.488 m. This gives up some diagonal slope for a larger gap between the last two bands. A dark 71 mm ceramic strip backs the existing tally. Longer eelgrass follows the seams. Each tread keeps its depth of 0.14, 0.35, 0.61 or 0.93 m. The rod seat stays at Z = −0.35 m and its 0.17 m radius stays clear.

**Both** combines those changes. The test only moves the frozen garden meshes in memory for the new layout. Each level j translates in Y by `new_q[j] − old_q[j] − 0.16 (X − 0.9)`. The tally offset of 0.276 m and vertical placement stay unchanged. No assembly source file is modified.

## What survives in daylight?

| Finish only | Layout only |
| --- | --- |
| ![Two clear bands and a nearly invisible last edge](assembly/day-finish.webp) | ![Larger gaps with washed out joints](assembly/aligned/day-layout.webp) |

![Both interventions, same camera](assembly/aligned/day-both.webp)

| Display contrast | 0.14 m | 0.35 m | 0.61 m | 0.93 m |
| --- | ---: | ---: | ---: | ---: |
| Frozen | .061 | .041 | .031 | .031 |
| Clear inlet | .058 | .041 | .031 | .033 |
| Finish | .201 | .124 | .056 | .006 |
| Layout | .014 | .023 | .031 | .017 |
| Both | .074 | .091 | .064 | .010 |

The finish alone gives the strongest first and second edges. The combined version makes more room between the third and fourth. At column 870 their nominal mosaic centres separate by 18.57 px instead of 11.54 px, but the last band has only .010 display contrast. Two bands are clear and a third is intermittent. I would keep the stronger pigments and sheltered ripples. A longer run alone fails to expose the risers.

## Close view and real glint

| Frozen | Both |
| --- | --- |
| ![Close shelf before](assembly/shelf-base.webp) | ![Four separate mosaic edges in the close view](assembly/aligned/shelf-both.webp) |
| ![Dawn inlet before](assembly/dawn-base.webp) | ![Dawn inlet with sheltered ripples](assembly/aligned/dawn-both.webp) |

At the shelf camera the four display contrasts rise from .015, .057, .002 and .032 to **.160, .120, .144 and .145**. The backing line and each tally row can now be followed. At dawn the original first edge is strong but the next three are disrupted by the reflected harbour. Reflection accounts for 62%, 76%, 78% and 76% of the four original stone readings. After the interventions the contrasts are .168, −.052, −.019 and −.106. Reflection has reversed the tonal order at the last three nominal strips. Their absolute magnitudes would overstate the result. The combined variant is useful close up. It does not solve the inlet on its own.

To try this version, import `scenes.tide_gate.water.shoal` as the water builder in an isolated scene, or invoke `shoal.apply(scene, "both")` once immediately after the original field build. Align the garden meshes with the constants above. To reproduce the tests without touching the parent, run from Studio with the [same environment](README.md#replay).

```powershell
& $python -B -u -m cycles_device scenes/tide_gate/water/assembly.py day-base day-clear day-finish day-layout day-both shelf-base shelf-both dawn-base dawn-both --dest "$work/assembly-replay"
node scenes/tide_gate/water/assembly.cjs "$work/assembly-replay" day-base day-clear day-finish day-layout day-both shelf-base shelf-both dawn-base dawn-both
& $python -B -u -m cycles_device -m scenes.tide_gate.water.test_shoal --archive
```

The renderer reads the frozen source tree and baseline day manifest from the joint cache. The meter's optional `--save` accepts only the four registered replacements and writes them inside `assembly/aligned/`. [Initial tests](test_shoal.py) check all nine historical images, source hashes and the geometry of each variant. [Follow-up tests](test_turned.py) check the replacements and the turn.

## Measurements and revision

The input was `D:/Constellate-render-cache/TideGate/joint/hatch-3/code`. The runner compares every frozen Python source hash with `joint/model-3/day.json`. The SHA-256 of water/module.py is `6116c53f71052573011319d7785c5185c1bef2cd14f5f28f1493c72784dc7779`. The parent previews used 36 samples. The separate replay uses **24 samples, seed 1827, five volume bounces, Blender 5.2.6 LTS, CUDA on the NVIDIA GeForce GTX 980 Ti (Display), AgX Medium High Contrast, 0 EV**. Dawn uses 22.5° azimuth, 8.2° elevation and SUN energy 6.35. Day uses 38°, 37° and 10.4 with every lamp group off. Frozen components, camera and lighting are held within each comparison. No test creates a helper light or changes the parent renderer. The original 25° isolated rig stays separate.

The inlet keeps pixels x = 544…1023, y = 396…575 from the top left of the 1024 × 576 gate. The closer view uses the frozen 38 mm shelf camera. For each step, ray positions come from the [flat-interface projection](METHOD.md). A sample pair uses offsets 0.52 m on stone and 0.123 m on the blue band at 8 mm above the slab. The tally probe sits at 0.276 m. Average three rows over x = 830…910 to the right of the rod. In the closer view, project world X = 2.7…3.7 m at 12.5 mm intervals and drop off-frame pairs. Each layout is reprojected. Moving ripples, inserts, actual occlusion, stone mottling and subpixel mixing are included in these strip averages. They do not measure intrinsic albedo.

For each pass use 0.2126R + 0.7152G + 0.0722B. Raw contrast is the difference of the mean stone and tile luminances divided by their sum. The display proxy uses the same formula on denoised AgX 8-bit code values before WebP encoding. Its purpose is comparing local legibility, not photometry. A negative sign means the tile is brighter than the nearby stone. For the two inlet baseline passes, reconstruct each lobe by multiplying colour by direct plus indirect in linear RGB. The remaining light in those patches is reported as a residual. The glossy fraction includes sky, geometry and direct glints. The transmission fraction also includes light scattered under water.
