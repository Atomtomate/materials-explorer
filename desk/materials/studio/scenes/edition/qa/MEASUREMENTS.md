# Star Glass measurements

With atlas R, the three studies contain **5,981,560 evaluated triangles**. Their surfaces are the first hit at 259,144 pixel centres in the 1664 × 936 room. The original studies covered 260,123 pixel centres.

| Study | Original triangles | Checkpoint P | Current R | R meshes + curves | R vertices | R visible pixels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Star Glass and mount | 58,680 | 1,819,324 | 1,819,324 | 543 + 30 | 923,064 | 135,658 |
| Reading lamp | 18,908 | 1,084,116 | 1,084,116 | 70 + 2 | 542,706 | 31,619 |
| Atlas | 80,010 | 2,906,664 | 3,078,120 | 20 + 14 | 1,553,106 | 91,867 |
| **Total** | **157,598** | **5,810,104** | **5,981,560** | **633 + 46** | **3,018,876** | **259,144** |

The right gathering (`edges.right`) accounts for all 171,456 additional triangles. Both edge blocks together use 1,575,936 triangles. Relative to P, 132 fewer pixel centres hit the atlas and four more hit the lamp foot. The lamp geometry is unchanged.

Only the replacement builders count here. Blender 5.2.6 evaluated the viewport dependency graph with no render-specific tessellation overrides. Counts include hidden surfaces. Visibility includes glass and excludes steam. These geometric measurements omit material shading, refraction and postprocessing.

## Calibration

Millimetres per native pixel at three first hits, measured parallel to the film plane. The coordinates use the full room’s upper-left origin.

| Surface | Room point | 1× | 2× | 6× | 18× |
| --- | --- | ---: | ---: | ---: | ---: |
| `equator.face` | 431, 333 | 0.61047 | 0.30523 | 0.10174 | 0.03391 |
| `shade` | 1421, 397 | 0.70385 | 0.35192 | 0.11731 | 0.03910 |
| `leaves.right` | 1497, 765 | 0.61355 | 0.30678 | 0.10226 | 0.03409 |

All three rays still reach the same named parts. The right page edge moved from 1,069.688 to 1,068.583 mm in camera depth, changing its room pitch from 0.61419 to 0.61355 mm per pixel. The other two pitches stayed fixed. Each pitch agrees with a projected 10 mm horizontal span to within 0.00004 mm per room pixel. Surface tilt, depth and display scaling affect apparent detail.

## Fit and light

At the default pose, the instrument, lamp, atlas, tea service and loupe produced 75,489 cross-group object pairs. Bounds left 34 pairs for mesh tests. None of those surfaces crossed. The six supports had a maximum desk gap of 0.0000019 mm across 924 sampled base vertices. The lamp and saucer foot circles cleared by 22.7693 mm.

At midnight, switching the lamp on left geometry and framing unchanged. Area power went from zero to 515,000 and the bulb and lining emission strengths rose from zero to 18 and 2.124. The central beam first reached the printed side of a page at each tested arm angle.

| Arm angle | First hit in R | World position in mm (x, y, z) |
| ---: | --- | --- |
| −12° | Left leaf | 210.954, 43.396, 97.128 |
| 0° | Right leaf | 308.341, 44.625, 53.451 |
| +12° | Right leaf | 372.229, 33.097, 35.339 |

These three rays check aim. The fit test covers only the default pose. Exposure across the page and clearances throughout the arm’s travel require separate tests.

## Reproduce

From Studio after [renderer setup](../RENDERER.md), run these checks without rendering. The last line looks up the dial face in the generated part list.

~~~powershell
.\run.ps1 -m scenes.edition.qa.geometry original
.\run.ps1 -m scenes.edition.qa.geometry live
.\run.ps1 -m scenes.edition.qa.combined
node -e "const r=require('./.work/observatory-supervision/geometry-live.json'); console.log(r.studies['star-glass'].parts.find(p=>p.pieceId==='equator.face'))"
~~~

The original room geometry begins `b93df1f1992d`. Checkpoint P has source `46e4f0e192ba` and geometry `421ea996586e`. Atlas R has source `f6f0c36b37a8` and geometry `3fdaac149a69`. The two atlas input changes were `leaves.py` and `profile.py`. Full hashes, material connections, bounds and scale are in the census reports. See [ideal reflections](REFLECTIONS.md) for a separate check on what a surface can reflect.
