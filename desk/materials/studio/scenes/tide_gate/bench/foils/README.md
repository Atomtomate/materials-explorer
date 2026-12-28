# Water rising behind the runner heels

I compared the archived `joint/model-10` day, dawn and night inlet frames with the three paintings in [art](../../art). The long traces are clear, and the water below the near struts is nearly level. This is most obvious against the night water. The forward pads are pale in daylight. A short change of direction at the contact is a more specific cue to motion than extra spray spread over the wake.

## Optional fit

In the ferry branch, after `tracery.build`, use the following.

```python
from . import foils
result[tag]["foils"] = foils.build(s, result.get("water"))
```

Omit this call on a fresh build or use `foils.restore(s)` before removing tracery. The [module](../../foils.py) adds one 496-face mesh to the launch collection and shares three passive materials with the existing wash. It leaves the original four contact collars, lines of foam, lights and sea untouched.

The root is the intersection of each swept strut centreline with the local T3 grid. The first 24 mm of the curved trail supply the aft flow direction. The opposing component along the strut axis sets the upward deflection. Velocity varies across the sheet, from a wet foot to a lip of aerated foam. Each strip starts 3.5 mm below the local sea on the trailing side of the foot. The open top has unequal break-up times. Seven beads leave each near sheet, four each far sheet. All trajectories use standard downward acceleration in the boat frame. The chosen speeds describe a single pose. This is a geometric spray study, with no attempt to infer actual ferry speed or lift.

## CPU check

Use the Studio Python path with bpy installed, the read-only model-10 folder and an existing scratch directory. Omit `--map` to skip the text maps.

```powershell
$study = 'D:/Constellate-render-cache/TideGate/joint/model-10'
$maps = 'D:/Constellate-render-cache/TideGate/foils'
python -B -u scenes/tide_gate/bench/foils/check.py $study --map $maps
```

[check.py](check.py) loads the archived boat, observation car, recessed lamps, turn, tracery, three light directions and camera. It instantiates the original water grid in a bounded patch around the launch. The new module is loaded from this tree. Evaluated meshes are tested in world space with double-sided BVH intersections. Only the launch and the sea are present.

* All four sheets intersect the sea, the runner crests and the existing wake. No sheet or bead intersects a runner, hull or lamp. The minimum measured vertex distance is 4.27 mm to the runners and 311 mm to the hull. The airborne vertices range from 93 to 238 mm above the local water.
* A first trial with longer flights covered 1.00 px² on one far strut and 2.48 px² on the other at the 1024 gate. Shorter flights with more outward drift removed those overlaps. The revised first hits cover **zero sampled pixels of solid launch geometry**. They occupy 74.95 px² in total, including 51.27 px² over open water. The remaining area falls over existing foam. Of the total, 39.78 px² rise at least five pixels above the associated water crossing.
* Removing the study recovers the original data references, counts, flags, light group, camera, world and exposure. A second removal is a no-op.

The same set of subpixel rays supplies 8 × 8 samples per 1024 pixel and 4 × 4 per 2048 pixel. Pixel counts below require at least half the pixel to have a first hit on a new sheet or bead. The ranges regroup the sample grid at 64 placements for 1024 and 16 for 2048. They test sensitivity to pixel placement without moving the boat or camera.

| Contact | Sheet height | Area at 1024 | Area at 2048 | 1024 count and range | 2048 count and range |
| --- | ---: | ---: | ---: | ---: | ---: |
| Aft near | 17.76 cm | 24.61 px² | 98.44 px² | 22 (17–26) | 104 (98–106) |
| Aft far | 13.43 cm | 10.81 px² | 43.25 px² | 12 (6–12) | 44 (40–48) |
| Bow near | 16.16 cm | 25.09 px² | 100.38 px² | 24 (22–28) | 101 (99–106) |
| Bow far | 12.54 cm | 14.44 px² | 57.75 px² | 15 (10–16) | 60 (57–64) |

## What to check in the paired render

Dawn has direct paths to all four sheets. In daylight the hull blocks the direct sun at both near sheets. At night the far pair lies in the shadow of the boat. In a 24-direction uniform upper hemisphere test with local geometry, the visible near aft and near bow surfaces retain 47% and 37% of the unoccluded diffuse and translucent response. The far pair retains 33% and 26%. These geometric tests omit the rest of the harbour, sky distribution, indirect paths, specular response, pixel filtering and denoising. They cannot establish final colour or brightness.

I recommend trying this small addition in the harbour. Inspect daylight contrast and the separation between the two rear flicks at final size. Reject the addition if it reads as suspended dots, obscures the gold at the feet or gathers into a pale continuous line. Keep the underlying tracery in either case.
