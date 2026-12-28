# Amber light on the channel

The [night painting](../../art/night.png) keeps the windows legible over a broken golden reflection. In the archived `model-8` night pass, the Cabin group contributed mean scene-linear Y of 0.363411 at the windows but only 0.011989 on the channel. The Natural contribution on the same water was 0.038727. These are measurements from [the pass reader](compare.py).

## Install after the observation car

Use one [cabin treatment](../../cabin.py) after [launch.replace](../../launch.py), before the host assigns light groups. Set `mode` to `"windows"` or `"ports"`. Omit the call for the original. `cabin.restore(s)` also removes the optional fixtures and restores the original material strengths in place.

```python
from . import cabin
result[tag]["cabin"] = cabin.build(s, mode, gain=2.4)
```

| Mode | Window multiplier | Boarding lamps | Sum of area × emission Y |
| --- | ---: | ---: | ---: |
| Original | 1 | None | 0.456766 |
| Windows | 2.4 | None | 1.096240 |
| Ports | 1.6 | Four recessed fittings | 1.096239 |

The two trials have equal integrated RGB at the source to within 0.000001 per channel. This budget sums each luminous face once, including faces hidden by a shade. The measurements have no photometric calibration. The Cabin group continues to include the unchanged running lights, which are outside the budget. The cabin circuit, daylight shutdown and unlit ferry control are respected. Neither treatment adds a light object.

**Windows** is the smaller intervention. It leaves all geometry intact and brightens every individual window together. **Ports** uses two thirds of the same budget at the windows and one third on the boarding side. Each cast shoe is seated below the chine. Three amber openings behind dark vanes face out over the water. Across the 118 mm depth the vanes fall 15.5 mm and sweep aft by 46 mm. The collective source area in the recesses is 0.034056 m². Geometry screens the faces from the quay. No shader checks ray type. Blue paint, brass inlay and cabin glazing keep their original materials.

## CPU sightline check

From Studio with the Blender package on the path, use [check.py](check.py). It imports the archived launch, wake and tidal mesh and the new cabin treatment. Neither run renders.

```powershell
$archive = 'D:/Constellate-render-cache/TideGate/joint/model-8'
python -B -u scenes/tide_gate/bench/cabin/check.py $archive
python -B -u scenes/tide_gate/bench/cabin/check.py $archive --guards
```

The first probe sampled each of 12 luminous inserts on a 15 × 15 grid. The inlet eye at 1.64 m and the same eye lowered to 1.10 m saw zero of 2,700 points. An eye mirrored in the mean water plane saw 2,394. All four shoes intersected the hull, with no intersections between emissive faces and hull. Passive casings occupied 106.56 px² of an 845 px² hull check, or 12.6% of that rectangle, with zero exposed source hits. The second probe verified active dawn, daylight off, disabled night and unlit ferry control. Reversal recovered the original source values and object, mesh and material counts.

The next table sums projected source Y over direct and reflected paths. It uses 4 × 4 samples per pixel and ignores the transmission loss of the panes. The inlet witness spans x = 576…654 and y = 339…347. The reflection witness spans x = 590…632 and y = 397…439, all inclusive in the 1024 × 576 gate.

| Geometric measure | Original | Windows | Ports |
| --- | ---: | ---: | ---: |
| Direct window area, px² | 237.69 | 237.69 | 237.69 |
| Direct projected source Y | 283.16 | 679.58 | 453.05 |
| Flat mirror projected source Y | 143.73 | 344.95 | 966.30 |
| Moving sea projected source Y | 102.50 | 246.01 | 388.66 |

The flat mirror overstates the advantage. Reflecting rays about individual T3 facets reduces the visible port aperture from 68.63 to 20.94 px². The facet estimate still favours ports by 58% over windows for the selected channel patch, while the direct window area stays fixed. It omits Fresnel weighting, fine normal texture, sky, fog, indirect paths and denoising. The mist and actual highlights must be judged from the field comparison.

## Field comparison

Supply the original frame stem first, followed by trial stems. The [standard-library reader](compare.py) reads raw, uncompressed 32-bit Cabin and Natural EXRs beside each frame JSON. A crop is acceptable when it encloses the complete witness. The crop from (565,330) to (660,462) covers all four witnesses at 1024 px wide.

```powershell
python -B -u scenes/tide_gate/bench/cabin/compare.py "$archive/night" "$windows/night" "$ports/night"
```

Inspect the channel mean and 95th percentile together. Check the wider channel to catch a shifted reflection. Look for an increase in the blue hull witness that would indicate unwanted spill. In the image, check whether the helm, dark mullions and cool crown remain distinct and whether the four new shoes stay discreet. Check `differentSettings` before attributing a difference to the treatment.
