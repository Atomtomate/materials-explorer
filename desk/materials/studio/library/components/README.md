# Nocturne gauge

[Definition](gauge.json) · [Scene contract](../scenes/CONTRACT.md) · [Component checks](../../workstreams/COMPONENTS.md)

The [builder](gauge.py) adds one instrument to the current Blender scene. Pass the flat values from the scene resolver and the materials from [stock](../materials/stock.py). The host supplies the backing, lighting, camera and placement.

```python
from library.components import gauge
from library.materials import stock

instrument = gauge.build(values, stock.build(values))
instrument.parent = host
gauge.set_reading(instrument, 65)
```

The root empty carries `componentId`, `construction`, `ornament`, `reading` and `pointerClockwiseDeg`. Each direct child has a stable `partId` and `attachmentId`. Find moving parts by `jointId` and their geometry by `pieceId` and `slotId`. Blender can suffix object names when several gauges share a scene. Use the custom properties for lookup.

## Mount and controls

One local Blender unit is one millimetre. +X points right, +Y up, +Z toward the viewer. Put the host's contact surface at `mount.back`, the root origin. The 40 mm case and four optional support feet touch z = 0. Reserve the full 72 × 46 × 15 mm envelope including the side key and convex glass. All attachment coordinates in [gauge.json](gauge.json) are local to the root, with right-handed XYZ Euler angles in degrees.

| Construction | Parts |
| --- | --- |
| 1 | Enamel face, fitted case and rim, label, stops, luminous hand and glass |
| 2 | Graduations |
| 3 | Numbered scale, split-head screws, knurling, counterweight and jewel |
| 4 | Side plates with bolted inspection covers |
| 5 | Inspection covers removed, with a balance, winding stem, bridges and two exposed gears |

Dense ornament adds separate engraved parts. The shared joint locations and functional meshes stay fixed. Print and physical treatments use the same geometry. The label accepts up to twelve single-line characters and can be empty. Glyph coverage follows the bundled [Cinzel font](../../../../../assets/games/wow/fonts/Cinzel.ttf) and its [licence](../../../../../assets/games/wow/fonts/OFL-Cinzel.txt).

## Motion

The dial maps integer readings 0–100 to −135° through +135° clockwise from twelve o'clock. The default 65 gives 40.5° clockwise, a local Blender Z rotation of −40.5°. The parent of the hand has a local rotation limit and turns at `pointer.pivot`. The two sides of the curved crystal meet at `cover.seat`.

The right-hand driver and pinion have 30 and 20 teeth with 0.36 mm module, a 20° pressure angle, 0.026 mm total backlash and a 9 mm centre distance. The [involute profile](mechanism.py) places a tooth on local +X. The two phase angles in the definition apply at reading 50. The driver follows the hand with its fixed offset. The pinion turns −1.5 times the driver's angular change. This is a kinematic model. The exposed left balance and spring are stationary and no torque or friction simulation is performed.

## Verification

Run from `desk/materials/studio`. The first test requires only Python. The Blender geometry test creates disposable scenes with placeholder materials. The three-host test also uses Node, the saved scene examples and the prepared Studio material maps.

```powershell
python -B -m unittest library.components.test_mechanism
.\run.ps1 -m library.components.test_gauge
.\run.ps1 -m library.components.host_qa
```

The geometry test measures the evaluated hand's cylindrical envelope against the dial, bezel and underside of the glass for all ten construction and engraving combinations. It checks all 101 input readings, tests the 40 distinct gear phases for intersecting solid stock and compares unchanged parts across engraving and shading changes. The host test reopens scene links, rejects locked edits, compares resolved and built part IDs, verifies bound materials, ray-checks each contact vertex against the backing and checks for intersections with raised hardware.
