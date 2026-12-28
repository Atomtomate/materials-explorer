# A ring that tells the hour

[Open the brass sight](index.html#detail=sight&zoom=disc) · [Watch the reflection](index.html#detail=sight&zoom=glitter) · [Compare the four dawn skies](index.html#detail=passage&marks=stone) · [Read the locker by itself](LOCKER.md)

**Keep the aperture for the new dawn.** A solar bearing of 21° at an elevation of 8.2° sends nearly twice the original direct light to the submerged stair. The right arch obscured the sun from the observer at that setting. We cut an opening where the arm crosses the line to the sun. Now the pilot can tell when the sun is aligned. The water still catches the reflection between the buoys.

## Design

The centre of the brass throat is at (26.02982, 64.41, 12.10677) m. The sight looks along a unit vector of approximately (0.35470, 0.92404, 0.14263). The observer stands at (0, −3.4, 1.64) m. At the middle of the opening the 0.65° sun subtends a disc of radius 0.41627 m. The 0.563 m bore allows a nominal margin of 0.143 m through the depth of the housing.

The [housing](sighting.py) replaces a real length of the [astronomical arm](transit.py). It adds 2,761 faces to the gate and no emitters. No part is hidden from the camera. Around the throat, all 2,049 sampled radial directions at each tested radius up to 0.55 m see through it. The rings tested from 0.56 m through 0.85 m are closed. The outer lip and chamfer bring the clear radius slightly inside the nominal bore.

## Four receivers

| Check | Solid arm | Brass sight |
|---|---:|---:|
| Gate only, visible directions across the sun | 575 / 2,049 | 2,049 / 2,049 |
| Gate only, directions to the mirrored eye on a level sea | 277 / 2,049 | 277 / 2,049 |
| Complete opaque scene, visible directions | 26 / 97 | 97 / 97 |
| Complete opaque scene, reflected directions | 15 / 97 | 15 / 97 |
| Solar disc in the actual image, near-white pixels | 38 / 107 | 107 / 107 |
| Average linear Natural Y in the disc | 7.07 | 25.58 |
| Near-white pixels over the four submerged masks | 106 | 106 |
| Near-white pixels in 36,530-pixel water aperture | 1,225 | 1,230 |
| Direct light on 9.84 m² of stone, first calculation | 0.093783 | 0.093823 |
| Direct light on the stone, repeat | 0.094007 | 0.094052 |
| Equivalent fully lit fibres, 21° | 25.61 | 25.61 |
| Equivalent fully lit fibres, 22.5° | 30.92 | 21.65 |

The two dock exposures hold the 21° dawn, lens, colours, shutter, fibre locations, lamps and sea fixed. Both use a 1,024 × 576 CUDA frame at seed 1827 and 40 samples with five volume bounces. The [solar mask](bench/eyepiece.cjs) projects each pixel centre through the 32 mm camera. Exactly 107 centres lie inside the geometric disc, centred at (860.78, 158.67). White means weighted display level at least 248 out of 255. The raw Natural mean comes from the original EXR. The displayed view of the sun comes from the analytic world. Its brightness is an artistic choice.

The [gate geometry test](bench/aperture.py) also checks 20.9° and 21.1° bearings and 8.09° and 8.31° elevations separately. Each preserves all 2,049 direct directions with the new sight. For each of these four offsets, the ideal reflected count is identical between arms. The absolute number of reflected directions varies substantially with angle. This calculation uses a mirror plane. The bright path in the render comes from the actual moving water and can vary pixel by pixel.

The [whole-scene test](bench/sunclock.py) includes opaque objects and checks possible cloud envelopes. No tested sightline for the eye, the ideal reflection or the fibres meets a cloud envelope at the chosen angle. The [direct calculation](SUNLIGHT.md) then uses the actual solids, a moving surface, refraction, Fresnel loss, shadowing between crests and the measured path through the water. In its denser repeat, the 1,726,286 rays left no unresolved crest tests. Correlation with the coarser estimates exceeds 0.981 for all eight tread comparisons. The small change in average incident light between the arms is below the change between sampling grids. No claim of a brightness gain at the stone rests on the bore.

At the new bearing, 2,484 directions across 234 fibres were clear in each case. Each fibre contributes its visible fraction of 97 solar samples to the total of 25.61. Fourteen saw the entire sun. This is a geometric measure. It is not a count of bright flecks in an image. With the earlier bearing, the housing shadows part of the ventilator. For the original [matched shutter experiment](index.html#detail=locker&marks=203) keep its solid arm, fixed 22.5° key and corresponding locker survey.

## Replay

The frozen assembly is `joint/eyepiece-1/code`. Use the settings in `dawn.json` with and without `--craft sight` in the option list. Keep `--focus chord --spectrum quiet --sub 4 --dawn-key 21 8.2` for the printed pair. Inspections use the original `dawn` and `dawn-plain` files.

1. Run [aperture.py](bench/aperture.py) with 2,049 directions to create `radii.json`.
2. Run [sunclock.py](bench/sunclock.py) for the corresponding two arms with 97 directions and a 31 × 13 test grid.
3. For each arm, run [sunbed.py](bench/sunbed.py) at 21° and 8.2° with the quiet surface, offset 0.013 m and the pairs (subdivisions, seed) of (2, 609) and (4, 907). Place the arrays under `solid` and `bore` respectively.
4. From Studio run `node scenes/tide_gate/bench/eyepiece.cjs <joint>/eyepiece-1`. It rechecks source hashes, sample masks, raw files, every map and both prints before writing `aperture.json`.

NOAA's [Glittering light on water](https://www.psl.noaa.gov/outreach/education/science/glitter/) explains which local slopes can reflect the sun into the observer's eye. The [underwater study](SUNLIGHT.md) tracks the separate route to the stone.
