# Reflections at 18×

## Atlas R and checkpoint P

The [room with atlas R](MEASUREMENTS.md) gave the same reflection statistics as checkpoint P across **13,215 samples** of the lamp and globe. All five regions’ hit counts, direction percentiles, example paths and shader connections matched. Only the source and geometry digests differed between the two reports. The probe does not sample the paper finish or predict changes in indirect light.

| Visible region in R | Samples | Median incidence | Main result | Clear panel |
| --- | ---: | ---: | --- | ---: |
| Lamp blue band | 1,549 | 30.8° | World 1,355 | 861 |
| Brushed bell above band | 6,256 | 46.8° | World 4,122 | 1,460 |
| Numbered blue dial | 4,553 | 19.5° | Floor 3,826 | 248 |
| Recessed bronze strip | 352 | 17.9° | Floor 186 | 40 |
| Rounded gold borders | 505 | 25.2° | World 281 | 198 |

R uses source `f6f0c36b37a8` and geometry `3fdaac149a69`. P used source `46e4f0e192ba` and geometry `421ea996586e`. Both runs used the same first-light rig, camera, crop rectangles and sample grid.

## What changed since the earlier finish study?

Compared with the earlier source `7ccbabdba8ca` and geometry `297a111e01c7`, the bronze strip’s mirror directions spread farther. In R, 40 of 352 rays cross the Linen return light before reaching a mesh. The blue dial still mostly faces the floor. On the lamp band, 109 paths cross Linen return and 19 cross Strip. These paths can overlap the larger panels. Geometry changes affect which samples hit each finish.

| Visible region | Main result | Earlier → R share | Clear panel, earlier → R | 90% cone, earlier → R |
| --- | --- | ---: | ---: | ---: |
| Lamp blue band | World | 88.8% → 87.5% | 57.8% → 55.6% | 55.6° → 56.5° |
| Brushed bell above band | World | 65.8% → 65.9% | 23.3% → 23.3% | 54.9° → 54.9° |
| Numbered blue dial | Floor | 98.5% → 84.0% | 0.1% → 5.4% | 17.5° → 22.5° |
| Recessed bronze strip | Floor | 95.5% → 52.8% | 0.6% → 11.4% | 13.4° → 29.2° |
| Rounded gold borders | World | 54.0% → 55.6% | 38.1% → 39.2% | 113.5° → 115.5° |

The new dial models cobalt over turned silver. The lamp has a formed band, coined stars and a lapped metal finish. An ideal ray can reveal a change in surface shape. It cannot predict how the two layers scatter light, how a fine scratch breaks up a highlight or whether a star reads as stamped. Compare the rendered views under both lights for those judgments.

## Earlier measurements only

**At first light, 98.5% of the blue dial’s ideal mirror rays reach the floor.** The blue lamp band looks in a wider range of directions, but most of those rays miss the room geometry and reach a uniform blue background. Both surfaces have limited reflected detail to work with.

| Visible region | Rays | Median incidence | 90% cone | Most common geometry result | Clear panel |
| --- | ---: | ---: | ---: | --- | ---: |
| Lamp blue band | 1,556 | 29.4° | 55.6° | World 88.8% | 57.8% |
| Brushed bell above band | 6,256 | 46.9° | 54.9° | World 65.8% | 23.3% |
| Numbered blue dial | 4,544 | 18.8° | 17.5° | Floor 98.5% | 0.1% |
| Recessed bronze strip | 337 | 17.9° | 13.4° | Floor 95.5% | 0.6% |
| Rounded gold borders | 520 | 25.8° | 113.5° | World 54.0% | 38.1% |

A clear panel means a front-facing area light intersects the mirror ray before the first mesh. Panels can overlap. Of the blue band rays, 832 crossed **Desk sky**, 777 crossed **Vault** and 710 crossed both. None reached the textured sky plane. The brushed bell also sampled the east screen, ribs, rafters and sky.

The dial looks down toward the reader. Its floor hits have median coordinates (525, −735, 1584) mm. The middle 80% of their Z values span 1431–1719 mm, behind the camera at Z = 1200 mm. To test reflected contrast, vary the floor in this off-camera area while holding the finishes and lights fixed.

## How to read the test

The [probe](reflections.py) uses the three defaults in Blender 5.2.6 at 06:15 with the automatic lamp off. It samples every 12th pixel in both directions in the native [18× views](../inspection/targets.json). Camera occluders, lettering and applied stars exclude covered samples. Incidence is measured from the normal. The cone is the half-angle around the mean mirror direction containing 90% of rays.

Rays reflect once from interpolated mesh corner normals, starting 0.002 mm above the triangle face. Blender independently checked three primary and reflected paths per region. All five finishes have connected bump and roughness controls. This geometric test omits shader perturbations, roughness spread, steam, refraction, indirect light and radiance. The sun is hidden from glossy rays. Panel counts indicate possible paths. Brightness also depends on the light and the material response. Four grazing samples in R reflected below the geometric surface and remain flagged in the totals, one on the brushed bell and three on the rounded borders.

Run from Studio after [renderer setup](../RENDERER.md). The JSON report in `.work/observatory-supervision/reflections-<source prefix>.json` includes the rig, material names, individual hit counts and sample rays. Replaying the earlier test with `--snapshot` requires the private `reflection-probe` archive and its matching scene runner.

~~~powershell
.\run.ps1 -m scenes.edition.qa.reflections
~~~
