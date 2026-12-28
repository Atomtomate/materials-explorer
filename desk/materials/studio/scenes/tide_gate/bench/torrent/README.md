# Air carried out of the weir

The [dawn](../../art/dawn.png), [day](../../art/day.png) and [night](../../art/night.png) paintings have long, bright strokes curving from under the grille. In the model 9 inlet exposures, the median scene-linear luminance at the turn is close to a third of the foam at the foot in all three moods. Most of the brighter marks at dawn and night are low on the fall.

## Compare

Keep the dressed cascade, spring, [whitewater impact](../whitewater/README.md) and [race](../race/README.md) in both views. Add the final line only to the trial.

```python
from . import cascade, spring, whitewater, race, torrent

receipt = cascade.build(scene, 'field', spillway=True, water=water)
receipt['spring'] = spring.replace(scene, water)
receipt['whitewater'] = whitewater.build(scene, water, crest=False)
receipt['race'] = race.build(scene, water)
receipt['torrent'] = torrent.build(scene, water)
```

[The module](../../torrent.py) adds one collection and one passive material. A submerged strand starts under the curved vane at Y = 22.29 m. It meets the sixth of seven streams just under the free surface. The strands rise out of the spring, thin as they accelerate, divide around a wetter core and enter the existing foam. Six shorter tongues turn back over the impact. Their centres follow gravity and their ends taper into the spray.

[Falling jet measurements](https://www.mdpi.com/2073-4441/13/11/1593#sec4dot2-water-13-01593) inform the thinning. The [interception estimate](../race/README.md) now drives the transmission weight under a wet coat with IOR 1.333. The air load varies along and across each channel. Its unscattered fraction at each face is exp(−3fL/(8r)) for bubble volume fraction f, chord L and representative radius r = 0.23 mm. The assumed size, concentrations and coat are visual approximations. The shader substitutes a broad white response for scattering in the bubble cloud. The entire treatment stays the same across moods.

## Geometry and sky exposure

From Studio, run [check.py](check.py) with Blender on the Python path. Repeat with `--seconds .731` to change the receiving wave.

```powershell
python -B -u scenes/tide_gate/bench/torrent/check.py --snapshot D:/Constellate-render-cache/TideGate/joint/model-9/code
```

Both poses pass validation. Three closed meshes have 9,932 faces in total. The first pose spans (−2.978, 18.184, 0.030) through (−0.242, 22.290, 3.975) m. Every descending streamer touches the spring sheet and the existing froth. All six upward tongues touch that froth. All three meshes are clear of the evaluated arch, barrel, cliff and terraces, with zero nonadjacent intersections within each mesh. Intersections between liquid meshes at joins are deliberate. They can add refractive boundaries. The nearest enclosing sphere clears every beam cone by at least 20.52°. Original object topology, positions, material assignments, visibility and scene settings are checked before and after the call.

The first version obscured 497 of the 775 direct local sightlines to the two earlier arcs. Moving the strongest new ribbon into a neighbouring channel and shifting the release points cut this to 27. The earlier brass rim stays clear. The following counts are direct first hits in the inlet crop x 367–539, y 159–380. They omit paths through the new liquid.

| Surface at 0 s | Original | Retained |
| --- | ---: | ---: |
| Barrel and flanges | 4,285 | 4,285 |
| Short wet creases | 132 | 97 |
| Crossing water | 775 | 748 |
| Waterline foam | 1,710 | 1,703 |

New water lies on 35.7% of rays in the turn window and 29.3% in the middle folds. The fractions are 33.9% immediately above impact and 2.5% at the floor. Across all rays in those four windows, average first-face bubble interception is 23.0%, 14.9%, 19.8% and 1.7% respectively.

Of 3,559 new first hits at 0 s, 2,645 reflect toward open sky from their geometric face normals. Only four have front-facing direct access to the dawn sun. At night 3,163 have that access to the moon. These local path tests include solid occlusion by the outlet, headland and planted terraces. They omit clouds, haze, intervening water and more distant buildings. They indicate where a passive glint is possible. They cannot establish brightness or GPU cost.

## Read the paired images

Keep the lens, lamps, sky, sea time, exposure, seed and samples matched. At normal size look for long glints following the turn into a more forceful, irregular, pale rebound. Keep the dark rim and several blue breaks. Reject the trial if the brighter arcs turn into repeated white cords, if the foot becomes a row of solid leaves or if the night lift comes mainly from washing out the shadows.

[Measure](measure.cjs) the same linear EXR regions before and after. Pass paths without extensions. Omit the trial stem to measure the baseline alone.

```powershell
node scenes/tide_gate/bench/torrent/measure.cjs D:/Constellate-render-cache/TideGate/joint/model-9/dawn PATH/TO/TRIAL/dawn
```

| Model 9 | Median turn | Median middle | Median foot | Median foam | Longest upper run |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dawn | 0.1293 | 0.1446 | 0.2092 | 0.3903 | 15 rows |
| Day | 0.1693 | 0.1901 | 0.3125 | 0.5039 | 41 rows |
| Night | 0.0442 | 0.0445 | 0.0852 | 0.1343 | 30 rows |

The run follows connected bright samples in rows 214–273, allowing one pixel left or two right at each step. The wider test extends to row 319. A three-pixel horizontal average suppresses single hot samples. A bright run exceeds 80% of the original foam median, held constant within each pair. The region counts also report dark samples below 40% of that same median. Runs can change strands, so inspect their start and end points against the actual picture. No trial image was rendered for the CPU checks.
