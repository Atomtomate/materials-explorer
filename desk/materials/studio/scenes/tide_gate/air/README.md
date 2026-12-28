# Sea smoke in the lantern channel

[Tide Gate brief](../BRIEF.md) · [Component](module.py) · [Handoff](report.json)

## Fitted harbour at 22.5° / 8.2°

**For the fitted view use [Drift F](drift.py) unchanged at each hour.** [Compare the day](reach/look.html#shore), [dawn](reach/look.html#drift-dawn) and [night](reach/look.html#drift-night) pairs. In a clean T1 slot call `from scenes.tide_gate.air import drift` followed by `drift.build(scene, "field")`. Keep [wall.py](wall.py) and [wind.py](wind.py) beside it. In another clean scene `drift.build(scene, "control")` restores wall D.

On the frozen **hatch-3** harbour, D restores the dark hull and the triangular gap under the near tower. At dawn its hull contrast is .932 against .658 in the original air. On the [resolved far paint](reach/STRIPES.md), D helps by day and at dawn, but the blue shaft costs distant contrast at night. Turning off only the gate spot and mantle recovers .608 from .291. F changes just the outer curl of D. Its [low drift](reach/SHORE.md) loses 28% of the daylight peak. Its [lit transfer](reach/TRANSFER.md) costs .052 stops against the nearest amber buoy's right flank at night. The measured gate shaft stays at .15724 scene-linear Y from Beam.

[Field study](reach/README.md) · [Measurements](reach/metrics.json) · [Field handoff](reach/report.json) · [Replay](reach/REPLAY.md) · [Angle-only comparison](reach/PHASE.md)

The public [module](module.py) and the original seven plates below are the isolated **25°** study. The host fixtures, ferry, bearing and measurement windows differ in the fitted study.

## What survives the bank

**Narrow the forward lobe to recover the hull. Lower the drift to recover the cabin.** The angular change increased signed hull contrast by about 0.10 at either height, despite identical direct attenuation. Lowering the drift increased window contrast by 0.135–0.169 at either angle. Both changes together left a ribbon 90% brighter than the control. The panels below link to the original Cycles strips.

| Dawn strip | Drift centre | g | Hull contrast | Cabin contrast | Ribbon Y | Stripe contrast, near / middle / far |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| [No marine air](plates/clear.webp) | — | — | .899 | .859 | .019 | .825 / .817 / .816 |
| [Control](plates/control.webp) | 1.156 m | .68 | .417 | .644 | .550 | .825 / .734 / .251 |
| [Angle only](plates/angle.webp) | 1.156 m | .87 | .517 | .677 | 1.125 | .825 / .753 / .119 |
| [Height only](plates/height.webp) | 0.796 m | .68 | .419 | .813 | .546 | .825 / .747 / .241 |
| [Field](plates/field.webp) | 0.796 m | .87 | .525 | .812 | 1.046 | .825 / .757 / .173 |

![Control with a higher drift and broader forward scattering](plates/control.webp)

![Field with a lower drift and narrower forward scattering](plates/field.webp)

Start at the gold pin on the first buoy. Follow the other two lamps into the illuminated strand to its left. Read the dark blue hydrofoil against that air, then check the copper fin above the cabin. The open part of the gate should stay clear. The isolated strips use proxy landmarks on the common camera. The two paintings supply art direction only.

The hull ray holds τ = 0.07659 and direct T = 92.63% through all four mist states. This equality holds everywhere for the angle pairs. Changing height protects the cabin but puts more mist over the keel. Even the field keeps less hull contrast than clear air. In exchange, the copper wing reads dark against a bright opening where the dry ridge previously blended with it.

The spring reads cool beside the warm channel. Their mean field RGB values are (.226, .309, .388) and (1.360, 1.000, .664) in linear light. The last striped body becomes faint against the light. Only 18 pixels fit inside each far stripe sample. Its control-to-field contrast shifts from .251 to .173 by the block statistic, but from .182 to .190 by the full means. The exact change needs more pixels and another seed.

The table uses scene-linear Y before display processing. Hull contrast is relative to the average of both flanks. Cabin and stripes use Michelson contrast. See the [optical conventions, calibration and sampling protocol](OPTICS.md) and [full measurements](measurements.json).

## Can the patch catch a beam?

Compare [test spot off](plates/unlit.webp) and [test spot on](plates/beam.webp) at night. Look above the last lantern, inside the gate. The change is subtle. The shaft patch rises from .00756 to .01172, with the same window above it staying at .00560. Ordinary means give .00763 to .01111. This establishes local response to a temporary lamp. The assembled harbour has a different lamp bearing and output.

## Original drop-in

From Studio, import `scenes.tide_gate.air.module` and call `module.build(scene, "field")` once. `"control"` raises the near drift and broadens the forward lobe. Seven closed boxes contain only volume shaders. Each bank fades as `max(0, 1 − |q|²)²` in its own normalized ellipsoid. Six add world-space 3D noise stretched along the wind. The smooth seventh bank makes the height comparison solvable. The coefficient on a textured bank scales the shape and can be exceeded in a dense knot.

- The nearest box begins at Y = 4.15 m. The outermost one ends at Y = 102.5 m. No air reaches the jetty or touches the water.
- The cool pocket follows the lateral freshwater plume at (−3.9, 19, 0) m. The later brief puts impact at X = −1.17 m. The impact spray, water, sky, lights and short valve plume belong to the host.
- `Lantern reach` centres on (18.6, 56.9, 3.36) m with radii (9.5, 11.6, 3.2) m. The [gate light](../port.py) from (14.86, 62.76, 7.77) toward (20.3, 49, 1.02) crosses 12.70 m of its support. Both tower pupil rays cross this patch. The gate centre ray misses it. This is a geometric check, independent of brightness.
- The same droplets stay in place at dawn, day and night. No material emits and no light is added, even with every switch enabled in daytime.

[WMO describes sea smoke](https://cloudatlas.wmo.int/en/evaporation-fog.html) as droplets forming as cold air moves over warmer water. The wind-broken edges in [Margaret Webster’s South Portland sunrise](https://cloudappreciationsociety.org/january-2018/) guided the gaps. A valve plume has a localized origin and short rising jet. Here the marine layer has a broad source, and the spring bank has a separate cool tint. This is a designed instant. There is no temperature, droplet-size or fluid simulation.

## Replay

From `desk/materials/studio`, run the [shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence) to define `$python` and check the Blender wheel. See the [Studio setup](../../../composer/RENDERER.md) for a fresh checkout. Each exposure enters the shared queue separately.

```powershell
$scratch = if (Test-Path 'D:/Constellate-render-cache') { 'D:/Constellate-render-cache' } else { $env:TEMP }
$cache = Join-Path $scratch ("TideGate/air/replay-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force $cache | Out-Null
$env:TEMP = $env:TMP = $cache
$topic = 'scenes.tide_gate.air'
& $python -B -u -m "$topic.paths"
& $python -B -u -m cycles_device -m "$topic.study" $cache field control angle height clear unlit beam
node scenes/tide_gate/air/meter.cjs $cache
& $python -B -u -m cycles_device -m "$topic.test_air"
```

The meter prints without writing by default. Insert `--save` after the cache path to regenerate the checked-in plates and ledger. The last command checks the project copy, including the two daytime builds with all switches enabled.

The [next comparison](../synthesis/AGENT-GUIDE.md#t1--the-ferry-disappears-in-front-of-a-bright-ribbon) led to the [fitted stripe study](reach/STRIPES.md). It keeps scale fixed for each seed pair and tests a larger footprint separately.
