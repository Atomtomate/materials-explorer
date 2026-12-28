# A wet crest and a broken rebound

[The spring](../spring/README.md) opened up the lower fall. At the 1024 × 576 inlet view in model 7c, its last blue fingers almost disappear against the cliff. The [dawn painting](../../art/dawn.png) has a pale curl over the lip and a crosswise fan of spray to the left of the impact.

## Install

In a fresh assembly call the last line after the dressed field cascade and spring. Omit it for the unchanged reference. `impact=False` isolates the crest. `crest=False` isolates the impact.

```python
from . import cascade, spring, whitewater
result = cascade.build(scene, 'field', spillway=True, water=water)
result['spring'] = spring.replace(scene, water)
result['whitewater'] = whitewater.build(scene, water)
```

[The addition](../../whitewater.py) has its own collection. The convex crest intersects the existing free sheet around its perimeter. The centre remains a wet, transmitting surface with irregular patches of entrained air. The foot follows the four open channels down to the actual inlet mesh. Eight angled fans and 247 beads extend over the original rebound. The taller arcs turn towards the left bank.

[Whitecap measurements](https://www.frontiersin.org/journals/earth-science/articles/10.3389/feart.2019.00014/full) distinguish thick breaking foam and thin residual patches. This trial uses varying coverage as a visual approximation. For a nominal interception depth τ, each of two enclosing faces scatters a fraction 1 − exp(−τ/2) and passes the rest straight through. This follows the [exponential attenuation of an unscattered beam](https://ntrs.nasa.gov/api/citations/20190004950/downloads/20190004950.pdf#page=4). The coefficient is an artistic choice. The porous boundary approximation omits true path length and internal multiple scattering. The existing marine atmosphere, submerged plume and lights stay untouched.

## Checks

From Studio with Blender on the Python path, run [check.py](check.py) with the archived model 7c host. Add `--part crest`, `--part impact` or `--seconds .731` to repeat the individual checks.

```powershell
python -B -u scenes/tide_gate/bench/whitewater/check.py --snapshot D:/Constellate-render-cache/TideGate/joint/model-7c/code
```

The geometry check added 5,352 faces across three closed meshes. Their topology and positions matched the separate builds. The crest has no detected nonadjacent intersections with itself. It retains the same points in the second wave snapshot. The lowest new vertex stayed above −0.3 mm at 0 s, well above the plume at −66 mm.

All four tufts intersect the free sheet and the original waterline foam. At 0 s the sheet touches 18, 31, 34 and 18 tuft faces from left to right. The foam touches 29, 36, 50 and 41. The first three tufts also intersect the old rebound jets. The last joins the lower foam directly.

The sightline test uses one beam per pixel in five small regions. For 421 paths that encounter both the original and the proposed lip, the number reflecting into unobstructed sky rose from 87 to 354. Local tests include the arch, cliff and terraces within 40 m, with geometric face normals. The structures block the direct dawn sun. This check estimates which directions can return sky light. It omits clouds, mist, other harbour structures and material roughness.

| Window | Added geometry on sightline at 0 s | Estimated interception at 0 s | At 0.731 s |
| --- | ---: | ---: | ---: |
| Middle blue folds | 0% | 0% | 0% |
| Left gap | 57.7% | 47.3% | 49.3% |
| Falling fingers | 58.1% | 41.4% | 44.0% |
| Original foam | 13.6% | 9.7% | 7.7% |

Interception multiplies the remaining clear fractions up to the first original surface. The probe treats resolved beads as opaque. It predicts coverage only.

## Photo test

Start with both additions. Hold mood, lamp switches, wave time, lens, seed, samples and exposure. Compare a matched inlet pair at normal size. Keep the centre blue, look for a short wet roll under the grille and check whether the falling fingers join the splash. Check at night for an overly bright strip. [Measure](measure.cjs) the same scene-linear EXR windows before and after the change, passing paths without extensions.

```powershell
node scenes/tide_gate/bench/whitewater/measure.cjs D:/Constellate-render-cache/TideGate/joint/model-7c/dawn PATH/TO/CANDIDATE/dawn
```

The script prints the 20th, 50th and 85th percentiles of linear luminance. The median above impact divided by the median on the foam was 0.276 in 7c at dawn and 0.259 at night. The older 6b dawn gave 0.624 under different lighting. Look for an increase from 7c without losing the negative space or the contrast of the middle folds. Actual comparative brightness awaits a matched harbour exposure.

