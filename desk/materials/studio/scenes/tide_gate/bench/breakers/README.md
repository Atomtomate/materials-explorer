# Torn lengths and returning spray

I would compare this version at dawn and night. Keep it if the lip still reads as one fast bend and the eye can follow broken glints down into a lively, irregular patch of white water. Check the first thinning around rows 247–258 for a horizontal gap. Check the left bank for an opaque patch or a dark knot from stacked layers.

## Install

In a fresh inlet assembly keep all model 10 options. Use the same T3 water receipt throughout. Append the last line to try [the new pass](../../breakers.py).

```python
from . import torrent, breakers

# The dressed cascade, spring, whitewater with crest=False and race are present.
result[tag]['torrent'] = torrent.build(s, result.get('water'))
result[tag]['breakers'] = breakers.build(s, result.get('water'))
```

Omit the last call to recover model 10. In a built scene hide the collection returned by `breakers` and unhide both objects in its `replaced` list for viewport and render. The old meshes are still in the scene. The builder reuses the three existing materials. It adds no light, emission, volume, camera, environment, new colour control or change to the sea.

## Reading the exposures

In the [dawn](../../art/dawn.png), [day](../../art/day.png) and [night](../../art/night.png) studies the middle glints taper into smaller, broken curves. Model 10 has a strong wet exit and a pair of very long, almost parallel bright lines where the painting breaks apart. The contact is smoothest and darkest at night.

The [comparison](measure.cjs) reads the original linear EXRs. It holds a threshold derived from model 9 for all subsequent exposures of that mood. Each window reports the median luminance and the fraction at or above 80% of the original foam median. The connected run counts bright rows from 214 through 319 after a three-pixel horizontal average, allowing a step of one pixel left or two right. A path can join neighbouring streaks. The script also tests thresholds of 70% and 90%.

| Mood | Bright rows 9 → 10 | Lace median 9 → 10 | Foot median 9 → 10 | Left bank median 9 → 10 |
| --- | ---: | ---: | ---: | ---: |
| Dawn | 38 → 105 | .1372 → .1866 | .2092 → .1992 | .1176 → .1138 |
| Day | 41 → 106 | .1776 → .2535 | .3125 → .3043 | .2038 → .1856 |
| Night | 46 → 106 | .0479 → .0580 | .0852 → .0759 | .0562 → .0439 |

Even at 90%, model 10 reaches 105 rows at dawn and night and 106 by day. The earlier conclusion that brighter long marks would help the foot was too optimistic. The main effect was on the upper turn. Other fittings changed between the assemblies, including the ferry and a distant haze curl. The nearby freshwater and spill banks retained their recorded settings. Keep the whole model 10 host fixed for a paired comparison.

```powershell
$joint = 'D:/Constellate-render-cache/TideGate/joint'
node scenes/tide_gate/bench/breakers/measure.cjs "$joint/model-9/night" "$joint/model-10/night" "PATH/TO/TRIAL/night"
```

## Motion and coverage

A copy of the seven [torrent](../torrent/README.md) lengths keeps the first 30 and final two rings of each stream intact. The launch and landing points stay fixed. Differences in lateral discharge speed push the middle sections sideways. Pinching and twisting shorten the chords through the liquid. The remaining optical depth scales with the square root of the diameter fraction, a visual approximation for increasing air load in a narrowing stream. The three closest streams share a more confined trough. Giving them the full drift produced 56 pairs of intersecting faces in the first test.

Each constriction sheds water along its local velocity. Twelve returning groups emerge at the original four impact sites. The [whitewater](../whitewater/README.md) froth and all existing marine haze stay in place. A finely divided fraction spreads into porous groups, with interception decreasing inversely with the square of the expansion. Larger fragments follow the flow farther. The motion uses the closed-form solution of dv/dt = g − k(v − u), with draft u = (−1.64, −.47, .07) m/s and stronger linear drag on finer spray. The assumed drag, grouping and air load are artistic choices. The groups represent unresolved drops and can overlap. This is a posed flow. The cutoffs for accepting spray near the sea may yield different particles at another wave phase.

## CPU checks

From Studio with Blender on the Python path, run [check.py](check.py). The map prints the two interception fields side by side, averaging two by three pixels per cell. It uses projected mesh intersections, the existing air attributes, and the unscattered fraction through each new porous face. Detached fragments count as opaque. This is a coverage test. It omits refraction, indirect light and denoising.

```powershell
python -B -u scenes/tide_gate/bench/breakers/check.py --snapshot "$joint/model-10/code" --map
python -B -u scenes/tide_gate/bench/breakers/check.py --snapshot "$joint/model-10/code" --seconds .731
```

| Interception | Model 10 at 0 s | Breakers at 0 s | Breakers at 0.731 s |
| --- | ---: | ---: | ---: |
| Lip | 24.5% | 24.5% | 24.5% |
| Upper bend | 23.0% | 20.7% | 20.7% |
| Middle folds | 14.9% | 10.1% | 10.0% |
| Lower fall | 10.2% | 15.9% | 16.8% |
| Join | 9.3% | 31.8% | 32.6% |
| Foot | 19.8% | 44.4% | 42.2% |
| Foam | 1.7% | 5.3% | 3.1% |

In each pose all 3,584 protected vertices and their transmission weights match. No tested sightline through row 234 changes. All 1,827 local grille rays stay clear. The longest path above 42% geometric interception falls from 105 to 49 rows at 0 s and 48 rows at 0.731 s. This measures the new water only. The luminance of the assembled fall still needs a photograph.

All seven streams contact the original sheet, froth and waterline foam. The copied lengths have no nonadjacent self-intersections. The three meshes avoid the evaluated barrel, masonry, headland and abutment. Their bounding spheres clear the beam cones by at least 20.52°. At 0 s the new geometry spans (−3.446, 17.305, .062) to (−.071, 21.245, 3.942) m.

At 0 s the treatment adds a net 9,396 active faces, including 266 falling fragments, 711 rising ones and 475 porous parcels. The denser first attempt reached 60% interception at the foot and up to 19 extra transparent faces. Smaller parcels cut this to 44% and 14 extra faces. Among primary paths touching the new fine spray, 95% now cross at most six extra faces. Including held froth the corresponding figure is eight, with local maxima of 16 and 19 in the two poses. These are counts up to the nearest solid or resolved surface. Other transparent geometry and secondary paths can increase the actual cost. No GPU render was run for these checks.
