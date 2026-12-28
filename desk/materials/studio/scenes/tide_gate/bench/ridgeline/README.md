# Outer sound

Use the [optional passive shore](../../ridgeline.py) in a fresh Tide Gate assembly once the port, city and garden passes have run. It is independent of the lighting and the marine volume.

```python
from . import ridgeline
parts['ridgeline'] = ridgeline.build(scene)
```

Omit that call or pass `state='control'` on a fresh build to obtain the stock horizon. The fitted build hides `City • Outer caldera` and `T0 · Cauldron and distant shore` from the viewport and render. They remain intact for comparison. If either stock mesh is absent or hidden from renders the fitting does nothing. To reverse it in an assembled scene, disable the new collection and unhide both stock meshes in viewport and render.

## Design

The comparison uses the original Tide Gate paintings in `../../art/` and the saved **model-7c day** and **model-8 night** frames. In those frames the broad stone planes opposite the dome and the light patch at the far lantern risk reading as more tower masonry. In the paintings, much smaller forms interrupt the skyline and the channel stays open above the passing lights.

Four closed rocky landforms have asymmetrical slopes, folded seams and submerged feet. The pilot station and uneven stands of short pines are rooted on selected crest vertices. The far pass dips behind both lighthouse pupils. Two low outcrops extend the existing footings without moving the lamps or their towers. The new material set uses passive rough surfaces with closely spaced mineral colours. All native geometry is generated in metres. No texture, backdrop, emitter or atmospheric asset is added.

## Before and after · 28 December 2026

On the frozen model-8 inlet camera at 1024 × 576, these are geometric measurements on the two mountain sets in isolation. Each arrow runs from stock to fitted.

| Region | Crest turns | Largest face in samples | Area-weighted 90th percentile | Facets open to dawn | Facets open to day | Facets open to night |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| West | 13 → 20 | 368 → 83 | 368 → 17 | 5 → 19 | 8 → 61 | 70 → 383 |
| Channel | 3 → 9 | 22 → 11 | 9 → 7 | 2 → 0 | 1512 → 692 | 1794 → 1577 |
| East | 7 → 12 | 116 → 21 | 116 → 16 | 1 → 0 | 2 → 16 | 18 → 230 |

Crest turns require a 1.1 px excursion on the projected upper edge. Face counts come from first intersections at pixel centres above rows 199, 294 and 201 for the three regions. The percentile weights each face by its visible area in the region. A facet is open if at least one sampled point faces the corresponding directional source and has no terrain in that direction. This measures the opportunity for a highlight on the geometric surface. The channel and east are backlit at dawn and have no such samples. The main opportunity for a warm edge is the west ridge.

The nearest crest in an 11 px strip around each lantern centre now falls **18.34 px** below the near pupil and **14.64 px** below the far pupil. Stock gaps were 9.74 px and −0.94 px. The highest point in the new fitting reaches row 128.90. All six meshes passed validation and paired-edge checks, totalling 54,052 triangles with 37 pines and 36 shore rocks.

The first reef trial crowded the inner channel. Shortening the inner banks left nine columns between the added rocks when measured against both stock tower meshes above calm water. This is a separation between the additions only. The original island feet, waves and mist still occupy the channel. The new stones did not block any of the 14 stair tread centres on either tower or either reflected pupil ray.

| Full dawn host | Stock clear | Fitted clear | Rays with changed status |
| --- | ---: | ---: | ---: |
| Eye | 490 / 497 | 490 / 497 | 0 |
| Ideal glint at Z = 0 | 176 / 497 | 176 / 497 | 0 |
| Locker exits | 15,372 / 15,372 | 15,372 / 15,372 | 0 |

The [check](check.py) uses the original finite-disc sampler and locker layout. Intersections with unchanged meshes are reused for both cases. In a separate bound, the entire dawn disc viewed from the eye, reflected eye and 234 locker samples has Z/Y above 0.1391 over the new terrain. Even the highest face vertex in the corresponding X/Y corridor reaches only 0.08583. This bound includes unsampled directions between the test rays.

All three beam axes retain the open-tide first hit. The near throw measures 59.215 m, the far throw 118.2221 m and the gate throw 18.2981 m. No added object blocks any of 497 cone samples per lamp, traced to the calm sea or a 245 m cap.

## Repeat the check

Run from the Studio directory with the Studio Python and its Blender modules on the path. The default script imports the frozen **model-8/code** host, its `night.json` fitting list and its `sun.json` dawn reference. It loads only this new module from the working tree. It assembles the dawn host on the CPU and never calls a render. Use `--quick` for the terrain and beam tests alone.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:TEMP='D:/Constellate-render-cache/TideGate/city/ridgeline'
$env:TMP=$env:TEMP
New-Item -ItemType Directory -Force $env:TEMP | Out-Null
& $python -B -u scenes/tide_gate/bench/ridgeline/check.py
```

The check writes `verified.json` and `verified.csv` in the scratch directory. The CSV records each projected crest row in the central and right part of the view. Quick runs use separate `preview` files.

## Review on the full harbour

Keep the same camera, air, lens, seed and exposure for the two states. Check the western station beneath the planet, the folded shore under the small lights and the eastern ridge beyond the right arcade. At 1024 px wide these areas span columns 554–645, 718–878 and 960–1023 respectively. Look for thin grazing highlights at dawn, a broken silhouette in daylight and enough separation of rock and lantern in the night shafts. Inspect the water below the lamps and the reflected sun as well as the direct view. The checks measure geometry, openings and potential light exposure. The atmospheric colour, glare and actual reflected image still require the beauty pass.

