# Sea smoke at the fitted Tide Gate

[Compare the prints](look.html) · [Replay](REPLAY.md) · [Light paths](PATHS.md) · [Lamp switch](BEAM.md) · [Wall test](WALL.md) · [Right cliff](SHORE.md) · [Dawn and night](TRANSFER.md) · [Marker bands](STRIPES.md) · [Scattering angles](PHASE.md) · [Original bench](../README.md)

**Use Drift F unchanged through the day.** It keeps wall D's dark hydrofoil, triangular opening at the lighthouse foot and two separated banks of sea smoke. Only the outer flank of the right roll changes. In [daylight](look.html#shore) a low drift carries the eye from the nearest cap to the cliff. In the [dawn shadow](look.html#drift-dawn) the difference is faint. At [night](look.html#drift-night) the amber cores and blue shaft stay distinct. The shorter curl on the left still gives up some of Wind B's bright white rim.

```python
from scenes.tide_gate.air import drift
receipt = drift.build(scene, "field")
```

Install once in the empty T1 slot. Keep [drift.py](../drift.py), [wall.py](../wall.py) and [wind.py](../wind.py) together. In a separate fresh scene, `drift.build(scene, "control")` or `wall.build(scene, "field")` gives D and `wall.build(scene, "control")` gives Wind B. The public [module](../module.py) and its original seven plates remain unchanged. The optional treatment needs no shutter, source or colour adjustment. It adds eleven closed mesh boundaries and volume shaders. Nothing emits. The model extends from Y = 15.95 to 98.25 m and Z = .15 to 6.25 m. It leaves the valve, its short steam jet, the waterfall spray, the wake and the atmosphere beyond the gate with their owners.

**Why keep both?** D provides the full three-hour comparison, the lamp switches and the two-seed marker controls. F retains the same column-integrated extinction on the edited bank. The [matched daylight crop](SHORE.md) shows a quieter white edge rising unevenly from the water. In the last 40 px at the cliff, the low share of the positive change from open rises from 6.2% to 27.5%. Across the wider window the mean peak drops 28%. The [lit transfer](TRANSFER.md) shows a .052-stop loss in separation from the nearest amber buoy's right flank at night. The blue shaft holds at .15724 Y from Beam. F adds 53 nodes to a single material and took about 15–16 s longer in the two lit crops. D is the cheaper control in this run.

The cooler bank starts beside the freshwater flow at (−3.9, 19, 0) m. As in the [WMO account of evaporation fog](https://cloudatlas.wmo.int/en/evaporation-fog.html), the intended source is broad water exposed to colder air. This is a sculpted, stationary density field. The different tints and droplet concentrations are artistic choices. [Margaret Webster's South Portland photograph](https://cloudappreciationsociety.org/january-2018/) informed the gaps. The controlled values come from the renders and path integrals.

## What changed in the picture

[First Light](../../art/first-light.png) leaves a quiet gap by the boat. [Water and Glass](../../art/water-and-glass.png) has more lift at the piers. The first fitted study left a pale, nearly horizontal band cutting through both towers. Wind B removed much of it but kept a straight bright streak running along the left wall. The two wall tests move the same droplet fields into shorter curls with [equal integrated extinction](WALL.md). The last trial changes just the spacing of the windward curl. The stronger bend clears the first lantern's brass finial.

| Matched hatch-3 inlet at 1,536 px gate width | Day | Dawn | Night |
| --- | ---: | ---: | ---: |
| Original hull contrast | .820 | .658 | .853 |
| Wind B hull contrast | .901 | .939 | .932 |
| Wall D hull contrast | .897 | .932 | .930 |
| Original rock-edge contrast | .309 | −.138 | .285 |
| Wind B rock-edge contrast | .682 | .688 | .397 |
| Wall D rock-edge contrast | .663 | .660 | .282 |

Hull contrast uses 2,299 dark paint pixels against spillway foam on the left and inlet water on the right. The basal rock and water windows each contain 80 pixels. Positive contrast means the target is darker. At night the rock is weak against the dark sea, and D loses the extra night contrast of B. The preserved dark daylight gap is the main reason for keeping this treatment. The [path check](PATHS.md) tests the enamel, brass, cabin and three pairs of stripe bearings separately.

![The original daylight field over the hull and tower footings](plates/day-original-inlet-off-1827.webp)

![Wall D in the same daylight, with a break above the cabin and under the left tower](plates/day-wall-inlet-off-1827.webp)

**Where the mist is still conspicuous.** By day the freshwater bank rises from .215 without T1 to .428 with D. At dawn the patch behind the copper sail rises from .097 to .210, while the central gap stays close to clear air at .222 versus .213. The nearest lamp stands free. The left bright streak shrinks from 128 to 32 px by day and at dawn, but its peak is also weaker. D's white trace on the right remains too smooth in daylight. The [local comparison](SHORE.md) treats that flank alone.

**What angle alone can do.** At identical direct transmission on every path in the original low banks, [narrowing the lobe](PHASE.md) from g = .68 to .87 raises the enamel contrast from .757 to .820 in daylight and from .608 to .658 at dawn. The far stripe follows a different pattern. Pooled contrast increases from .342 to .434 by day and falls from .201 to .101 at dawn. The bright belt remains across the tower base. D opens the channel by redistributing the mist as well.

**Where the lamp lands.** In D the gate switch adds .1483 at dawn and .1490 at night to the shaft, and .0169 and .0161 to the 57-pixel water patch. The nearby cobalt wall and clear path respond much less. The [source groups](BEAM.md) identify a second blue contribution from the far lighthouse and a warm one from the near tower. The ferry also stays dark with Beam off. All luminances in these comparisons are relative scene-linear Y.

**What happens to the distant paint.** The [fourfold, two-seed crops](STRIPES.md) resolve 60 pixels per band. Pooling luminance over both seeds gives the following far-stripe contrasts. The full view has only three pixels per band at that distance. It can reverse the small daylight ranking.

| Same host lamps within each column | Day | Dawn | Night |
| --- | ---: | ---: | ---: |
| Without T1 | .783 | .800 | .704 |
| Original air | .434 | .101 | .553 |
| Wall D | .467 | .270 | .291 |

D helps by day and at dawn, but the blue shaft crosses the distant marker at night. Turning off only the gate spot and mantle recovers .608 in D. The paint lies outside the cone. The viewing rays pass through it. The [night pair](STRIPES.md#the-blue-shaft-costs-distant-contrast-at-night) makes this price of a visible shaft particularly clear.

**Cost.** On the shared GTX 980 Ti the three 984 × 294 px D inlets took 57.9, 56.2 and 44.6 seconds after queue admission for day, dawn and night. The corresponding original-field times were 77.6, 67.0 and 55.6 seconds. These single runs include output handling with other work on the machine. They are unsuitable for forecasting a complete scene or a speedup.

**Revision boundary.** The measurements use [joint/hatch-3/code](lock.json). The [model-5 previews](context.json) contain Wind B and a different arch, with 984 of 997 solar samples clear at the eye compared with 224 here. All rendered dawn transfers use 22.5° azimuth and 8.2° elevation. [Unrendered checks](TRANSFER.md) on the frozen geometry suggest both proposed 21° directions would admit much more direct light on the first strand. The 6.8° elevation also raises the [forward weight](PHASE.md) toward the far band by about 35%. Recheck marker veiling, the chamber and the water hit with the chosen arch and key.

## Evidence still being completed

The [inlet ledger](metrics.json) contains 18 matched captures under the [measurement protocol](PROTOCOL.md). The [handoff](report.json) remains in testing until the two-seed far-marker and angular controls are complete. All inlet measurements use seed 1827 and 24 samples on CUDA, NVIDIA GeForce GTX 980 Ti (Display).
