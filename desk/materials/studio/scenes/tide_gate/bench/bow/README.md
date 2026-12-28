# A right-hand brass meridian

At the inlet camera the original inclined meridian passes close to the left edge of the glass, in front of the ivory crescent. The paintings show a separate brass sweep on the opposite quarter. The [optional fitting](../../bow.py) turns the whole graduated ring to the right while keeping the star and its suspension clear.

## Installation

Call this after the inventory with the meridians selected.

```python
from . import bow
result["bow"] = bow.build(s)
```

The bearing is −1.10 rad in the signal's local horizontal plane. The original is +0.803 rad. Call `bow.restore(s)` to return the same carrier to its prior inventory mesh. The live study reference follows the selected mesh, and the original reference remains untouched. Restore the bow before removing the fitted inventory.

No object, lamp, material, face or vertex is added to the visible scene. One copy of the 16,436-face carrier remains in memory for reversal. Only the inclined turning and its fittings move, spanning 4,512 vertices in faces 6,384 through 10,463. The cast alloy, machined profile, turning coordinates, cobalt enamel, scales, keepers, studs, slotted screws, equatorial wires and gear retain their original finishes. The two polar seats stay fixed.

## Geometry

[check.py](check.py) loads the local instrument from the frozen eyepiece-1 modules, including the octant crown and kite rose. It uses the actual inventory replacements for the pivots, meridians, base, valve and reader. It checks the bonded polar sockets. The rotating group has no intersections with the other circle, equator, rear gear, glass, droplets or T5 internals. It meets only the same two carriers as before, the polar mounts and the enamel stand. There are no non-manifold or inconsistently wound edges.

The original workshop tick probe uses a hard-coded +0.803 rad inclined axis. This bench repeats the radial seating check at the actual bearing. All 96 marks enter the enamel, with a least recess of 0.447 mm and least visible projection of 0.836 mm. All 35 gear pegs bridge both rails. The equator keeps a 2.0444–2.0448 mm gap over 720 radial stations. The original carrier data, study reference, counts and camera state are recovered on removal.

## Optics

[light.py](light.py) samples 2 × 2 camera rays per pixel at the 1024 × 576 inlet gate with `--fine`. It traces the two crown boundaries using the archive's index 1.52, Blender triangles and interpolated corner normals. It separately follows the first reflection from the outer crown. Of 2,060.5 px² of rose and 6,771.75 px² of scale available with the movable bow absent, the new bow directly obscures zero samples. The ideal first-surface reflection of this band over the visible ivory falls from 441.25 px² to zero. Neither orientation produces a sampled reflection of the band on the rose.

The incoming light probe samples the projected signal on a 4 mm grid. Five directions represent each source, one central and four at 85% of the disk radius. The values below are percentages of projected rays reaching each receiver relative to the same fixed instrument with the inclined ring omitted. The direct shadow path follows the transparent straight shadow rays of the T4 shader. The accompanying geometric check refracts at each interface by Snell's law.

| Source | Direct to rose, old → new | Refracted to rose, old → new | Direct to scale, old → new |
| --- | ---: | ---: | ---: |
| Dawn 21° / 8.2° | 87.86 → 100% | 87.84 → 100% | 100 → 100% |
| Day 38° / 37° | 97.45 → 100% | 97.45 → 100% | 99.99 → 100% |
| Moon 119° / 29° | 100 → 99.65% | 100 → 99.65% | 100 → 86.56% |

The moon is the important tradeoff. The inclined band's shadow on the scale deserves a night proof. A preliminary centre-ray comparison gave 94.12% moon access to the gem at −0.98 rad. At −1.21 rad the ring's reflection appeared over 8 px² of the rose. The chosen −1.10 rad keeps both clear sight and nearly all moon access to the gem.

### Sky and edge

At y 160–205 px the visible bow moves from x 118–127 to x 293–301. Its mean projected width is 6.96 px. Of 1,920.25 px² of visible new brass and enamel, 552 px² have an ideal reflection into the upper hemisphere unobstructed by local geometry. Of those, 43 px² point into the narrow openings in the high sky, compared with 22 px² before. These checks use the angular widths of the archived `high_air` openings and omit the irregularity of their edges. The closest sampled specular returns are 12.33° from the dawn sun, 1.08° from the moon and 0.58° from the day sun.

The `--bevel` experiment broadens the two exterior chamfers in the probe only. It catches more of the broad opening behind the observer, but leaves the narrow return almost unchanged, reduces mean projected width to 6.64 px and slightly reduces the visible sky area to 545.25 px². The recommended fitting keeps the stock profile.

The tests measure geometry and angular access only. They omit the surrounding city, foliage, clouds, participating media, surface roughness, spectral films, interreflection and actual radiance. A clear ray can still be dim. Compare the full harbour proof at final size for competing highlights on the brass, contrast on the moonlit ivory and the separation between the right-hand arc and the star.

## Reproduction

From Studio, use a single CPU worker with its Blender Python path. The probe reads eyepiece-1 and the adjacent coast-11 night record. The optional module and these tests are the only live study code. The runs require no rendering or GPU lease. Use a D-drive temporary folder and check free virtual memory before starting.

```powershell
$study = 'D:/Constellate-render-cache/TideGate/joint/eyepiece-1'
python -B -u scenes/tide_gate/bench/bow/check.py $study
python -B -u scenes/tide_gate/bench/bow/light.py $study --survey
python -B -u scenes/tide_gate/bench/bow/light.py $study --fine
python -B -u scenes/tide_gate/bench/bow/light.py $study --fine --bevel
```
