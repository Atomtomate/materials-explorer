# Water leaving the brass lip

At 1024 × 576, the broad white cap in model 8 obscures the fine dark rim seen in model 7c. The [dawn study](../../art/dawn.png) also suggests a stream bending out over the water. Start with the two arcs. Their paths carry the eye into the foam while the space between the six short creases leaves the brass visible.

## Trial in a fresh assembly

```python
from . import cascade, spring, whitewater, race

receipt = cascade.build(scene, 'field', spillway=True, water=water)
receipt['spring'] = spring.replace(scene, water)
receipt['whitewater'] = whitewater.build(scene, water, crest=False)
receipt['race'] = race.build(scene, water)
```

[Race](../../race.py) creates a separate collection. Omit the last line to keep just the [spring](../spring/README.md) with the model 8 [impact](../whitewater/README.md). Use `carry=False` on the last line for the short creases alone or `entrained=False` for exactly the same geometry in clear water. To recover the old cap, omit the last line and remove `crest=False`.

## Flight and light

The creases rise out of the free sheet and tuck back in. Two threads leave the sheet with different velocities, narrow as they accelerate and enter the third and fourth impact clusters. They follow gravity for 0.894 and 0.919 s at the original wave phase. The smaller one lifts 9 mm before descending. Their endpoints follow the sampled receiver height. The sill at (−1.92, 21.60, 4.00) m and main impact at (−1.17, 19.00, 0.00) m are unchanged. [Measurements of falling rectangular jets](https://www.mdpi.com/2073-4441/13/11/1593#sec4dot2-water-13-01593) inform the thinning. This is a posed branch of the flow with deliberate interpenetration at the joins. It approximates discharge and can introduce extra refractions where the wetted surfaces cross.

Use the [pure water extinction samples](../../water/optics.py) at 650, 550 and 450 nm. For a chord of length L and bubbles of radius r filling fraction f, the sphere count per volume is f divided by 4πr³/3. Multiplying by the projected disc area gives an interception coefficient 3f/(4r). Each boundary represents half a chord, so the scattered share is 1 − exp(−3fL/(8r)). The [direct beam attenuation law](https://ntrs.nasa.gov/api/citations/20190004950/downloads/20190004950.pdf#page=4) is applied separately to the clear fraction. The chosen 0.55 mm radius, local bubble loading and diffuse split are artistic approximations. The material uses the short chord estimate even on oblique rays and the glass tint affects reflections slightly. It omits volume transport inside a cloud of bubbles.

At 550 nm the area-weighted direct fraction through two equal faces at normal incidence, including Fresnel losses, is 0.959 for the clear creases and 0.958 for the clear arcs. With bubbles those values become 0.637 and 0.747. Light scattered back toward the viewer can still brighten an edge.

## CPU checks

From Studio with the Blender module on the Python path, run [check.py](check.py). Repeat with `--short`, `--clear` or `--seconds .731` to isolate the controls or advance the receiver.

```powershell
python -B -u scenes/tide_gate/bench/race/check.py --snapshot D:/Constellate-render-cache/TideGate/joint/model-8/code
```

The check uses the locked eye and 32 mm lens with evaluated local meshes, including bevels, cliffs, the abutment and the four tufts. The table counts the nearest extra surface in front of the held geometry, one ray at each pixel centre. The crop is x 367–539, y 159–380. The metal count covers rows 199–221. The lip covers x 402–489, y 211–224. Scatter is the mean first-surface bubble weight across all lip rays, including zeros. These figures predict obstruction and coverage only.

| Treatment at 0 s | Clear barrel rays of 1,423 | Extra lip hits of 1,232 | Mean lip scatter |
| --- | ---: | ---: | ---: |
| Model 8 cap | 1,174 | 725 | 0.1747 |
| Six creases | 1,423 | 129 | 0.0216 |
| Creases with arcs | 1,423 | 239 | 0.0326 |
| Clear control with arcs | 1,423 | 239 | 0.0000 |

At 0.731 s all 1,423 metal rays remain clear and 238 rays hit the new water at the lip. At both times each tuft touches both the old sheet and the old foam. All eight streams touch the sheet, both long arcs touch their target tufts and neither new mesh crosses itself, the other mesh or the four tested solids. Together they add 3,328 faces spanning (−2.829, 18.845, 0.039) to (−0.417, 21.314, 4.011) m at 0 s. The clear and aerated mesh digests match.

In both poses the three lamp exit sightlines are clear. Spheres enclosing the new geometry miss every full beam cone by at least 20.47°. The direct disc and planar reflection directions across dawn, day and night have at least 19.01° and 33.96° clearance respectively. This bound omits wave slopes and indirect paths.

## Photo test

Keep lamp switches, wave time, lens, seed, samples and exposure matched within a mood. At dawn check the exposed gold against the grille and follow the larger arc from (416, 213) through (446, 247) into (479, 364). The smaller one crosses from (441, 218) through (467, 248) toward (495, 364). Both disappear briefly into the sheet before the foot. At night check whether the arcs refract too much dark rock or read as parallel cords. Compare `carry=False` if they compete with the larger blue folds. The [EXR window measurement](../whitewater/measure.cjs) can compare crest and foam brightness in the assembled views. No render is required for these geometry checks.
