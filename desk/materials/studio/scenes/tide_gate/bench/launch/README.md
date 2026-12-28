# Amber saloon and runner crests

The [dawn](../../art/dawn.png), [day](../../art/day.png) and [night](../../art/night.png) paintings keep the roof silvery above a much smaller band of warm windows. In the 1024 px harbour checks `model-6b/dawn.png` and `model-5/day.png`, the lit car looked almost continuous from sill to eaves, while the unlit dome read clearly. The lift struts already pass through the water. At their leading edges the broken crests could leave a visible gap. These observations informed an optional change to the launch.

## Fit once

Call from [the harbour assembly](../../expose.py) in the ferry branch, before the host assigns light groups. The receipt under `launch` records the resulting cabin face count, while the ferry receipt describes the original hull and cabin build.

```python
from . import ferry, launch

craft = ferry.build(scene, "field", broken=True, water=water)
craft["launch"] = launch.replace(scene, water)
```

All four switches default to true. For one change at a time, disable the other three. Build a fresh ferry per case. Omit the call for the original.

| Switch | Intervention | Look for |
| --- | --- | --- |
| `banks` | Four inward amber boxes with dark backs, shaded tops and a brighter upper edge | Warm separated patches and room for the arch to turn blue |
| `glazing` | A thin window, a more reflective crown and dark sleeves over alternating brass ribs | Sky on the roof and some brass still catching light |
| `fittings` | Walnut seating, pilot's binnacle and small helm | Interrupted silhouettes across the lower windows |
| `contact` | A pair of low breaking lips on each runner, retaining the existing [spindrift](../../spindrift.py) | A continuous transition from metal to water with no white stripe spanning the hull |

The [host ferry](../../ferry.py) supplies the cabin circuit and its day and control guards. The existing navigation lamps stay in place. The optional treatment changes emissive surfaces within the same observation car. It creates no light objects. The crown and window model uses the transmitted fraction `(1−F)/(1+F)` for two equal interfaces. This sums the internal round trips as a geometric series before a constant coating share of 42% on the crown and 4.4% on the panes shifts energy to reflection. Tint and coating shares are art direction. The approximation omits thickness, dispersion and lateral ray displacement. It uses no camera or ray-type overrides.

## Numerical check

From Studio with the Blender package on the path, run `python -B -u scenes/tide_gate/bench/launch/check.py`. Add `--isolate` in a separate run for the four individual switches. These [checks](check.py) never render. The full treatment passed daylight, night with the circuit disabled, lit night, lit dawn and unlit dawn control. The cabin vertices were identical across lighting states. No active emissive surfaces remained in day, off or control. The original Cabin light group survived and no other meshes were replaced.

| Observation car at dawn | Original | Full treatment |
| --- | ---: | ---: |
| Active face area including hidden backs, m² | 1.994125 | 0.379234 |
| Sum of area × linear emission Y | 3.851845 | 0.456766 |
| Visible emitting area through clear openings, px² | 603.50 | 270.75 |
| Visible emitting area in flat reflection, px² | 507.00 | 190.75 |
| Occupied horizontal width in flat reflection, px | 71.5 | 44.5 |

The separate controls also passed. Changing the boxes alone explains most of the reduction. Moving them inboard allows the fittings to interrupt more of their projected area. This test can detect the dark ribs but leaves out the silvering's effect on the glass.

| Independent switch | Direct area, px² | Flat reflection, px² |
| --- | ---: | ---: |
| Boxes alone | 318.75 | 229.00 |
| Glazing and sleeves alone | 587.25 | 490.25 |
| Seating and helm alone | 593.25 | 506.00 |

The relative budget weights each face by its shader strength and linear RGB luminance. It has no photometric calibration. The area test traces 2 × 2 samples per pixel at the [inlet camera](../../BRIEF.md) resolution of 1024 × 576, omitting transmitting panes. It counts first hits on cabin sources. A mirrored eye supplies the geometric comparison for flat water. This excludes waves, fog, glass attenuation, reflections from other parts and exposure. Inspect the combined harbour proof for actual brightness and colour.

The [tidal mesh](../../water/module.py) samples 124 × 95 mm cells around the launch. The crossing test follows each swept strut to the common swell, then compares the result with both possible cell diagonals. At 0 and 0.57 s all four crests overlap their respective strut meshes. The largest offset from either surface interpolation was 0.627 mm. The small crest shape is posed. No fluid dynamics are inferred.
