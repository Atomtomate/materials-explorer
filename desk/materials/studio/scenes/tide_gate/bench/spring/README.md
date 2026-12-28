# A free sheet at the spring

In the [dawn](../../art/dawn.png) and [day](../../art/day.png) paintings, a broad, bright lip curves over a blue hollow and breaks into white spray. The first assembled versions kept six or seven similar gaps through most of the fall. This trial keeps the crest joined, opens the lower sheet in a few places and lets the rebound carry the wider silhouette at the foot.

## Install

In the [harbour assembly](../../expose.py), use the existing T3 water receipt. Run the last line only for this treatment.

```python
from . import cascade, spring

receipt = cascade.build(scene, 'field', spillway=True, water=water)
receipt['spring'] = spring.replace(scene, water)
```

Omit `replace` for the dressed reference. For a matched material control, use `spring.replace(scene, water, state='control')` instead. Only the bubble mask on the main sheet switches off. The four old mixed batches remain in the file, hidden in the viewport and render. The vane, abutments and terrace builders stay in place. The two retained foam meshes use the original 11,276 points, 10,858 faces and materials exactly.

## Reasoning

[Rectangular falling-jet measurements](https://www.mdpi.com/2073-4441/13/11/1593#sec4dot2-water-13-01593) show a shrinking clear core and a roughening boundary. The posed sheet follows the 0.903 s fall and thins with speed. [Thin-sheet breakup](https://doi.org/10.1017/jfm.2020.1016) suggests the shape of the rims and short threads between openings. Those simulations concern micrometre films. Here the tears, blue transmission tint and bubble coverage are artistic choices. The pose does not conserve discharge or simulate a bubble size distribution.

[Guided Bubbles and Wet Foam](https://alexey.stomakhin.com/research/siggraph2022_whitewater.pdf#page=9) distinguishes suspended air and surface foam. Here the existing underwater plume and surface foam remain separate. Falling spray leaves the torn rims. Rebound starts at the moving sea. A cluster can read as a single bead.

## Geometry checks

Run [check.py](check.py) from Studio with Blender on the Python path. To test against the archived host, append `--snapshot D:/Constellate-render-cache/TideGate/joint/model-6b/code` to each command.

```powershell
python -B -u scenes/tide_gate/bench/spring/check.py
python -B -u scenes/tide_gate/bench/spring/check.py --state control
python -B -u scenes/tide_gate/bench/spring/check.py --seconds .731
```

In Blender 5.2.6, the 0 s field and control returned the same vertex digest across the five replacement meshes (`48e821b31941ce01…`). The check probes only the old and new bulk water along +Y at 5 mm intervals. It counts gaps wider than 30 mm and measures all empty width inside each silhouette. Spray is excluded.

| Height | Previous gaps | New gaps | Previous empty width | New empty width |
|---|---:|---:|---:|---:|
| 3.43 m | 2 | 0 | 6.5% | 0% |
| 2.70 m | 6 | 2 | 14.9% | 7.5% |
| 1.85 m | 7 | 3 | 19.9% | 31.6% |
| 0.94 m | 6 | 3 | 18.7% | 41.6% |
| 0.37 m | 6 | 3 | 18.3% | 46.2% |

The three airborne meshes have 29,674 faces. At 0 s they span (−3.791, 17.653, −0.047) to (0.159, 22.351, 4.068) m. Blender found zero nonadjacent face intersections in the sheet. At 0 and 0.731 s the terminal rims sit 12 mm below the interpolated sea, with at most 1.12 mm difference to either triangulation. The nearest new point stays at least 19.5 and 40.1 mm above the plume, respectively.

## Photographic review

Hold the lens, sea time, mist, seed, samples and exposure per mood. Compare the dressed version, clear control and field side by side. At dawn inspect the bright outer edge against the bank. At day look for dark transmitted folds between irregular white streaks. At night check that the spray fades with illumination. Confirm the ferry clears the rebound and the lower sheet still reads as one spring. These image checks remain with the harbour renderer.

