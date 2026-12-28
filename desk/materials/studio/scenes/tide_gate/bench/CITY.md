# The high waterworks

The [native city](../city.py) uses the [shared camera](../BRIEF.md) and [water and glass painting](../art/water-and-glass.png). The main copper roof has a real opening cut between raised seams. Its dark lining sits inside the radius of the shutters, so the telescope crosses the lip in silhouette. The clock stands farther inland, with a second smaller observatory down one terrace. Parapets, pines and the rocks at the edge of the bay fall away in front of the aqueduct.

## Placement

The projection uses 32 mm on a 36 mm horizontal gate, a forward slope of 0.012 and pixels counted from the upper left of the 1672 × 941 painting. These are construction points. The visible edges can shift with perspective, coverage and mist.

| Landmark | Pixel X | Pixel Y |
| --- | ---: | ---: |
| Main dome crown | 592 | 56 |
| Small dome finial | 677 | 170 |
| Clock centre | 738 | 185 |
| Armillary finial | 754 | 49 |
| Aqueduct deck at the gate | 1055 | 329 |
| Revised spillway lip | 722 | 348 |

The spillway receives a flat backing face at Y = 22.35 m. The outer walks reach the two gate piers at Y = 65 m with their stone tops at Z = 9 m. The coastal ranges recede beyond Y = 110 m on each side. The nearest edges leave X/Y from 0.2079 to 0.4168 free of city geometry. The two lighthouse rays pass through that gap.

## Check

Run the [local check](city-check.py) from Studio with bpy on the Python path.

```powershell
python -B -u -m cycles_device scenes/tide_gate/bench/city-check.py
python -B -u -m cycles_device scenes/tide_gate/bench/city-check.py --control
```

The field uses six mesh objects and 25 materials. The control removes the nine stone pines to isolate their silhouettes. The land, shrubs, buildings and bridges remain fixed. The same geometry and passive surfaces serve every time of day. The stone and metal colours are artistic choices in linear RGB.

The check writes JSON outside the project under `D:/Constellate-render-cache/TideGate/city/`. Pass `--crop` for one 480 px wide dawn view with the shared device policy. This limited check leaves out the sea, the copper spillway, the central gate, atmospheric layers and foreground instruments. The rock joints and foliage are intended for the fixed harbour view.

## Result on 28 December 2026

Both Blender runs passed mesh validation, both lighthouse rays, 28 sightlines to the spring arch and nine probes of the backing face. The check also verified that each mesh edge stays on one side of the open channel. The field has 99,404 triangles and the control has 84,752. None of their materials emits light.

At 480 × 405 px in the isolated dawn crop, the tilted hoops, clock hands, telescope collar and aqueduct openings remain distinct. The blue shadow on the cliff dominates the lower part of the frame. The pale vertical face of the clock catches the warm sun on the right. The rectangular bed in the middle is exposed here. Its front sits 46 mm behind the face of the bronze backplate in [the spillway model](../cascade.py). Check that junction and the apparent depth of the distant ridges in the full harbour assembly with mist.
