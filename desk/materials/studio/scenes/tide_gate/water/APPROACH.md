# Moving the flight toward the dock

[Geometry search](assembly/aligned/approach.json) · [Held glazed landing](SMALT.md) · [Placement](approach.py) · [One-crop fixture](approach_run.py)

**Keep the registered turn at ΔX = ΔY = 0.** The short move makes the bottom face more distinct locally, but shortens its exposed outline. From the dock I still see two long edges and a broken third. The most useful improvement remains the turn itself. I would use the optional indigo facing for the darker blue and the closer view. Keep the original staff at (4.20, 4.614, −0.35) and the original grid origin (0.9, 0) for that version.

| Held indigo return | Flight 120 mm nearer, 55 mm left |
| --- | --- |
| ![Blue flight beside the staff](assembly/smalt/day-smalt.webp) | ![The lower wall cuts into the boards sooner](assembly/aligned/day-approach.webp) |

## What did the crop settle?

The [paired meter](assembly/aligned/approach-meter.json) uses the same fixed 480 × 180 daylight border as the held image. It checks every input file hash, the full hatch-3 source list, seed 1827, 24 samples, CUDA device, unlit lamp groups, camera, sky, water and material state. The [code](approach_meter.cjs) reprojects the probes after translation. The span includes columns with a visible tread, return midpoint and mosaic under the 3 px flat geometry guard. This narrower support explains the small difference from [the first indigo comparison](SMALT.md), which used only the return and tread with a one-pixel image guard.

| Depth | Columns, held → moved | Tread to return contrast, held → moved | Tread to mosaic contrast, held → moved |
| --- | ---: | ---: | ---: |
| 0.14 m | 264 → 266 | .112 → .091 | .051 → .047 |
| 0.35 m | 338 → 341 | .145 → .154 | .050 → .061 |
| 0.61 m | 372 → 375 | .204 → .197 | .026 → .039 |
| 0.93 m | 331 → 310 | .120 → .165 | −.026 → −.017 |

The original offers 187 shared pixel centres, x = 757…943. The trial offers 163, x = 755…917. The right end moves left 26 pixels while the left gains two. The comparison uses the same eight blocks of 18 columns from x = 758…901 in both images. On display, the three intermediate treads clear .05 against both neighbours in **6, 5, 7** blocks before and **5, 3, 8** after. Requiring all three at once gives **3/8 before and 1/8 after**. At a zero cutoff the count goes the other way, from 3 to 5. Those two extra separations are weak. With ±1 px changes of the probes the display counts above .05 are 3 and 2 before, 2 and 1 after. Before display processing, both score 3/8 at the original probe positions. The longest raw passing run falls from three blocks to two.

The predicted improvement in the longest strict *geometric* run did not carry over to a clear visual gain. Moving the first and fourth returns into different reflected patches helps one and hurts the other. The result is a single phase at the dock. The shelf numbers are geometry only. There was no second render of the shelf, new optical correction or focusing pass.

## What can fit?

The [day painting](../art/day.png) carries a wide flight down to the lower frame edge. In the actual camera the dock cuts diagonally across that edge. Moving an already submerged return downward in the frame eventually hides it. The original turn already reaches the lower limit on the right. The estimate below keeps the cameras separate.

| Offset (X, Y), m | Staff X on dock image | Shared centre span at dock | Shared full height at dock | Shared full height on shelf |
| --- | ---: | ---: | ---: | ---: |
| 0, 0 | 990 | 186 px | 149 px | 275 px |
| −0.74, −1.38 | 988 | 0 px | 0 px | 0 px |
| **−0.055, −0.120** | 991 | 162 px | 81 px | 280 px |

The first screen projects the actual lips, midpoint of each return, top, bottom and pale tread through a flat interface at n = 1.333. The inlet uses the fixed 32 mm camera, 1,024 × 576 pixels. The shelf uses the 38 mm camera, 576 × 324. The oak crest follows Y ≈ 0.244 − 0.765 X at Z ≈ 0.804 m. The [screen](approach.cjs) allows 3 px inside the frame and above the dock. The shared centre span is the continuous horizontal intersection of the midpoint, tile and tread ranges of all four levels. Full height additionally requires the entire projected vertical face. These are geometric spans. They do not predict how bright an edge looks. Integer sample centre counts can differ by one.

I tested 42,431 combinations on a 5 mm grid, X offsets from −0.75 to 0 and Y offsets from −1.40 to 0. To keep the staff at a similar bearing clear of the buoy I kept waterline x = 988…994, admitting 2,665 placements. The initial geometric screen used 101 positions per face. I refined promising positions at 1,601 samples. Keeping eight 18 px blocks of shared centre span and four of full-height span left 240 choices. Of those, 68 also moved at least 0.10 m toward the dock with some leftward shift. These are design criteria. There is no claim of an optimum outside this search.

## Does the held wave phase help?

The [probe](approach_probe.py) shoots pixel-centre rays through the actual posed triangle mesh and checks the evaluated boards and fasteners. It exports 75,523 unobstructed paths in the 480 × 180 border. After refraction by the interpolated mesh normal the [search](approach_search.cjs) intersects idealised horizontal and vertical receiving planes, excluding 14 mm at each vertical limit and ten pixels either side of the staff axis. A face contributes if at least two rows hit it and three rows hit clear tread beyond the backing. A stricter count asks for three and five rows respectively. These are counts per column. The probe omits the shader bump, roughness, sky brightness, tile joints, exact staff outline, side flanks and garden occlusion. It tests geometric visibility at one phase. Only the rendered crop includes the full materials.

| Placement | Returned face pixels | Columns supporting all four | Stricter columns | Longest uninterrupted strict run |
| --- | ---: | ---: | ---: | ---: |
| Held | 10,392 | 222 | 97 | 57 px |
| Suggested large shift | 5,762 | 0 | 0 | 0 px |
| Small test | 10,278 | 199 | 91 | 68 px |

None of the 68 inward shifts matched the original 222 supported columns. Their maximum was 206. The strongest reason to run a single crop was the longer strict run. Maximising this run, then retaining the larger full-height span in a tie, gives **ΔX = −0.055 m, ΔY = −0.120 m**. The first estimate at −0.065 m in X tied on run length and lost another five pixels of full-height overlap. The result is phase dependent.

## Placement

The test moves the eight stair objects, tally, garden and staff together. All heights, geometry, material assignments, sky, lights, sea, plume, shaders and bed stay fixed. World-space grain and incident rays can vary as an object moves through the fixed scene. Horizontal bounds are X = 0.905…4.945 m, Y = 2.3456…7.3444 m. The trial reaches 104.4 mm inland of the first design footprint, under the later translation brief. The level-two seat moves to **(4.145, 4.494, −0.350) m**. The closest of the tested upper leaf vertices clears the actual water by 14.48 mm. The minimum bed clearance below the nominal return bottom is 7.40 mm across 101 probes per face. The 24 mm foundation overlap is intentional. The flight remains physically separate from the dock.

For an already fitted host the exact opt-in call is `token = approach.apply(scene)`, undone by `approach.restore(token)`. The alternative for a native host is to translate every [turned coordinate](TURNED.md#coordinates-for-the-parent-assembly) by (−0.055, −0.120, 0) m once. For the inverse feed (X + 0.055, Y + 0.120) to the original grid. The new origin is (0.845, −0.120), so q = Y + 0.120 + 1.02 (X − 0.845). No focusing correction was applied.

## Replay

The original D: cache supplies the frozen host and the already validated `smalt/day-smalt` control. Use the [Studio setup](README.md#replay). The first two commands are read-only. The third exports a CPU ray table on D: and the search prints its candidates. The last command builds and tests the disposable scene only. Omit `--check` to print the one trial image in a fresh folder.

```powershell
$d = "scenes/tide_gate/water"
$raw = "D:/Constellate-render-cache/TideGate/water"
node "$d/test_approach.cjs"
node "$d/approach_meter.cjs" $raw
& $python -B -u -m cycles_device "$d/approach_probe.py"
node "$d/approach_search.cjs" "$raw/approach"
& $python -B -u -m cycles_device "$d/approach_run.py" --dest "$work/approach" --check
```
