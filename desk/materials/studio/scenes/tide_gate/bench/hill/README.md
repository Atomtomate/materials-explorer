# The keeper’s stair

The [optional hill fitting](../../hill.py) adds shutter rails to the open copper roof, hoods over the occupied windows, bearings for the armillary and a stair beside the clock. Folded sprays grow from the existing pines. The clock face and telescope stay passive.

## Install

In a fresh harbour build, call this once after the city, gardens and spillway terraces. Keep the existing Watch group if collecting source passes.

```python
from . import hill
result['hill'] = hill.build(s)
```

Omit the call for the original city. For a matched deeper recess use `hill.build(s, 'control')` instead. Both treatments retain the same four arched cases, glazing area, fixed bars and light switch. Only the glass and opaque backing travel within each reveal. In either treatment the pane mesh carries `tideCircuit='Watch'` and joins the Watch light group when available. The switch requires both a true `tideWatch` and a dawn or night `tideMood`. There are no lamp objects, atmospheric changes or visibility tricks.

## Geometry check · 28 December 2026

From Studio with bpy on the Python path, run `python -B -u scenes/tide_gate/bench/hill/check.py`. The [check](check.py) creates temporary scenes in the process and writes `D:/Constellate-render-cache/TideGate/city/round3/check.json`. It never starts Cycles. The test covers a forced-on day, occupied dawn and night, unoccupied night, group assignment, the two tower pupils, the clock dial, telescope objective, dawn solar disc and builds without pines or city.

Visible fractions use 25 × 39 midpoint samples clipped to each arch, tracing toward the shared camera through the original city, spring parapet, [spillway plantings](../../spillway.py) and proposed geometry. The last column estimates visible projected area for a 1024 × 576 view. It accounts for distance and angle.

| Pane | 224 mm recess | 68 mm recess | 68 mm visible px² |
| --- | ---: | ---: | ---: |
| Clock oriel | 27.3% | 55.4% | 61.1 |
| Keeper stair | 60.4% | 58.6% | 47.1 |
| Upper pier | 82.3% | 88.1% | 16.0 |
| Lower pier | 80.9% | 90.5% | 16.4 |

The original low pier opening was completely behind rock. Raising it above the spring line recovered the view. In front of the keeper’s first low window, the plants reduced 75.6% visibility to 0.4%. Raising the stair and shifting its window east cleared most of the obstruction. The shallow case doubles the visible area at the oblique clock bay. The nearly frontal stair sees a small loss because its bars overlap a different portion of the pane. All four shallow openings remain above 53% on moving the eye 0.25 m either way along X.

**Budget.** Three meshes, 13,804 triangles, four new materials, 672 sprays and 0.9103 m² of added glass. The existing [Watch windows](../../city.py) retain about 343 of 400 projected px². The new panes add 141 px² at strength 2.4 and a warmer tint. The ratio of summed face area times strength to the old Watch mesh is 5.97%, counting even hidden faces in that mesh. This ratio measures model inputs. Emission strength is zero by day and with Watch off.

**Directional check.** Visible projected area with a clear ray to the [key direction](../../vault.py) is roughly 1%, 7% and 55% on the new fittings at dawn, day and night respectively. The two-sided foliage estimate is 29%, 89% and 77%. The test uses face centres and locally opaque occluders. It omits the full garden, weather, foreground, shader response and indirect transport. Only the assembled harbour print can establish colour, legibility through mist and whether the fine highlights survive sampling.

## Sources

The [dawn](../../art/dawn.png), [day](../../art/day.png) and [night](../../art/night.png) paintings guided the glazing, copper dividing lines, sparse watch lights and irregular foliage. The assembled comparisons were `joint/model-6b/dawn.png` and `joint/model-5/{day,night}.png` under the external TideGate cache. The existing [city](../../city.py), [joinery](../../joinery.py), [thin foliage](../../quay.py) and [spillway](../../cascade.py) provide the local dimensions and materials. No image enters the geometry or shading.

