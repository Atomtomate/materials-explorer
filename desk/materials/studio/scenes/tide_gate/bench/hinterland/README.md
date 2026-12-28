# Meridian House and the outer pass

Set the environment variable `NOCTURNE_BLENDER_MODULES` to the folder containing the Blender Python module before replay.


The [painted dawn](../../art/dawn.png), [day](../../art/day.png) and [night](../../art/night.png) keep the two signal lamps separate from the shoulders of the pass. Through the ring the ridges cross each other with long oblique faults. The contrast is strongest on the near side and much weaker beyond the narrows. In the accepted model-13 prints, the nearly grey rear surfaces at similar ranges leave very little sense of that crossing.

The [optional fitting](../../hinterland.py) introduces a high blue cirque, a lower divide, and two short wooded spurs divided by water. To the west a nearer ledge anchors the existing pilot station. To the east a projecting round house stands on a battered stone drum between small weather posts. A refractor projects through the copper cupola. Its little cluster and the deep notch toward the outer lantern make the two ends of the skyline distinct. Night light comes entirely from the existing scene.

## Use

In the assembly, after the Ridge call and before collecting the final receipt, insert

```python
from . import hinterland
result['hinterland'] = hinterland.build(s)
```

Include the new module in the frozen code tree. Omit the call for a fresh control. On an existing scene, call `hinterland.build(s, state='control')` to restore the previous two ridges. Reapplying the default reuses the fitted objects. The pass returns an empty receipt if the original Ridge fitting is missing or the two required objects were already hidden independently.

Only the original **Ridge · Pass** and **Ridge · Foreland** change visibility. The pilot station, outer east and west mountains, local lighthouse islands, objective housings and marine volume keep their geometry and settings. No camera, world, field of view, sky, lamp, fog or mask is added or changed. Six closed meshes use passive rough stone, fir, brass and copper materials. The high station is kept to two thirds of the first prototype size to preserve room for a dark cliff face and avoid competing with the gate tower.

## Native inlet measurements

[The check](check.py) compares primary terrain hits in the complete frozen model-13 dawn harbour, with opaque and transmissive solids in front. It excludes volume-only boundaries. The 1,024 × 576 eye and tide are held. These are geometry measurements. Atmospheric brightness, colour through the marine volume, specular hits, multiple scattering and denoising still require a matched render.

| Measurement | Original | Meridian |
| --- | ---: | ---: |
| Near pupil centre to highest ridge within ±5 columns | 18.34 px | 15.54 px |
| Far pupil centre to highest ridge within ±5 columns | 14.64 px | 14.87 px |
| Distinct crest turns across x 720–886, 1.1 px minimum excursion | 9 | 12 |
| Columns with three or four visible landforms across x 716–892 | 0 | 109 |
| Sampled channel depths at the 10th and 90th percentiles of world y | 188.5–257.8 m | 137.4–252.1 m |
| First hits on conifers through the opening | 2 | 203 |
| West pilot station and its immediate masonry | 708 | 647 |
| Eastern observatory and its buttresses | 0 | 1,368 |

The layer count uses terrain in the stocked pass and foreland versus the four new surfaces in the channel window, y 222–303. It excludes the surviving, very small eastern flank and all firs. The western crest above the pilot station stays at row 128.90. The eastern peak reaches 126.22, formerly 136.59. The new skyline naturally covers a little more sky, including any stars in those directions. The atmosphere and sky shader remain unchanged.

Inside the gate the median linear base colours run from (0.011, 0.034, 0.084) on the nearest spurs through (0.014, 0.085, 0.218) on the divide to (0.067, 0.209, 0.573) on the remote cirque. Their median y positions are 137.7, 214.8 and 250.3 m. Sun-facing opportunities use the geometric face normal and a clear ray through the terrain toward the source. At dawn these increase from 0 to 18 in the channel. They fall from 1,449 to 1,032 in daylight and from 4,339 to 2,934 under the moon. The eastern station has a largely backlit dome with 11 such daylight sites and 685 moon-facing ones. The dark layers under the beams and the relative prominence of that silhouette deserve particular review. Material values and angular access are insufficient to predict printed brightness.

## Optical limits

A first test at the scale of the rear mountains put the western shoulder directly in the path of the far throw. A nearer, lower shoulder clears it. An early divide shaded 118 of 588 test sites on the lower far tower at the selected dawn sun. Cutting a saddle into its eastern flank removed that shadow.

| Solar direction | Direct eye | Flat glint | Clear from the locker after internal baffles | Vertical lower bound over the glint corridor |
| --- | ---: | ---: | ---: | ---: |
| 21° / 8.2° | 497 / 497 | 67 / 497 | 12,735 / 12,735 | 4.02 m |
| 22.5° / 8.2° | 490 / 497 | 179 / 497 | 10,865 / 15,372 | 3.08 m |
| 21° / 6.8° | 478 / 497 | 497 / 497 | 17,544 / 17,631 | 1.75 m |

Each count is identical before and after the fitting, ray for ray. The active dawn setting is the first row. The others reuse the same gate geometry and change only the test direction. The test reuses the archive's finite 0.65° disc sampler and original 234-site locker layout. It caches the unchanged part of every path and tests the two horizons independently. For a separate continuous bound the fitted triangles cannot reach any path on the disc from the eye, reflected eye or locker sites. At the selected sun their maximum Z/Y in the relevant corridor is 0.07741 and the minimum solar slope there is 0.13620.

The glint bound covers every potential source-facing ray from 0 ≤ Y ≤ 54 m, −0.25 ≤ Z ≤ 0.25 m and 0.188 ≤ X/(Y + 3.4) ≤ 0.455. On each six-metre strip, a triangle must lie outside the disc's horizontal envelope or below it. The table gives minimum vertical clearance among triangles entering the envelope. This includes tilted water normals that could admit the sun there. The bound makes no claim about the number or brightness of such wave returns.

The centre rays from the gate and near and far light housings first reach the unchanged tide at 18.2981, 59.2149 and 118.2221 m. All 497 samples per spot clear the new land. A separate half-plane test encloses each complete circular cone in plan, using its measured central axis and angular diameter. Every new triangle lies outside a boundary by at least 37.77, 5.51 and 3.54 m respectively, rounded to centimetres. The horizontal bound starts at each lamp exit and omits the physical source radius. The direct and ideal reflected directions to all three light centres and the three current float targets also clear the added land over 79 directions per 0.374° sample disc per view.

At all three dawn keys and day (38° / 37°), no newly obstructed terrain paths were found among 588 proxy sites per tower, 616 sites on the two flags, 49 platform-area sites and 12 buoy sites. The active dawn and day checks have zero changes. At the two secondary dawn keys 21 and 46 of the lower far tower sites respectively gained access. These receiver checks isolate the terrain shadow at the central solar direction. They omit self-shadow, gloss and full finite-disc integration at the receiver.

A second check used the evaluated geometry at the selected dawn sun. It covered 60,107 vertices across the gate, both lighthouse bodies from z 1.75 m up, the staff, the mooring lights and the causeway. The last three and the gate use z ≥ 0 m. No vertex lost its clear path across the terrain. One vertex on the far tower gained it. All 1,564 vertices at the base of the new islands reach 0.30 m into the existing sounding mesh.

## Repeat the checks

Use the nested studio directory with more than 3.5 GiB free virtual memory. Run the scripts sequentially. Both create fresh in-memory geometry only.

```powershell
$env:PYTHONPATH="$pwd;$env:NOCTURNE_BLENDER_MODULES"
$env:TEMP='D:/Constellate-render-cache/TideGate/hinterland'
New-Item -ItemType Directory -Force -Path $env:TEMP | Out-Null
$env:TMP=$env:TEMP
$env:NOCTURNE_DEVICE='CPU'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$py='D:/Miniconda/envs/myenv/python.exe'
& $py -B -u scenes/tide_gate/bench/hinterland/support.py
& $py -B -u scenes/tide_gate/bench/hinterland/check.py
```

[The support test](support.py) checks opposing edge pairs, positive signed volumes and actual triangle contacts or solid containment between components. All 668 pieces, including 176 trees and 54 parts of the house, connect to one of six solid islands. The fitting has 28,167 polygons and 37,820 triangles. The full check validates SHA-256 digests of the archived sources in `joint/model-13/code`, reconstructs the 316 objects and 1,267,097 base faces from `dawn.json` on CPU, and compares the fitting, water, berth and landing receipts. It tests control, installation, restoration and reinstallation. The measured module has SHA-256 prefix `f6c1bed7115b`.

Results in the scratch directory include `support.json`, `verified.json`, `crest.csv` and six text grids. Optional `check.py --quick` uses the landscape and towers and writes `preview.json`. In the full channel grids letters a, b, c and d identify successive terrain objects, ^ marks a fir, T a tower in front of the land and a dot another foreground solid. M marks the observatory in the eastern grid. Blank space has no surveyed land. The grids omit surfaces with sky directly behind them.

## Matched review

Use the same model-13 eye, seed, exposure, wave phase and air. I recommend daylight first. Inspect x 716–892, y 222–303 for the oblique breaks in the pass, x 955–1023, y 92–210 for the telescope against the clouds and x 554–645, y 119–199 beneath the western station. At dawn check the gap beneath both pupils and the water between the new berth and the platform. At night check both shafts against the deeper blues. Keep the treatment only if the channel reads as open water and the instrument on the right remains subordinate to the gate.
