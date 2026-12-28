# Strand

A small return of the harbour stair reaches above the moving water on the right. Two cut limestone flags rise into a row of seven glazed bullnose tiles and a pair of dry capstones. Four brass points fold over their visible edges. The stone takes a darker colour and a smoother coat at the wet edge. Local variations follow the grain and elevation in metres.

## Fit

For the turned or smalt layout, add the following after `stepfit.staff(...)` in a disposable copy of the inlet assembly. The module is independent of the staff and emits no light.

```python
from . import strand
result['strand'] = strand.build(s, result['water'])
```

Omit the call for the control. In a built scene the single collection `T0 · Strand · Landing stone` can be disabled. There are no edits to an existing mesh, camera, light, water surface, shader or survey support. The extension adds one mesh, six materials, 405 polygons and 956 triangles.

Each of the four existing lips has a constant value of `q = y + 1.02 (x − 0.9)`. The new bearing starts at `q = 9.286`, beyond the upper back at `9.28`. Its 0.655 m front span occupies X from 4.328 to 4.983 near the end of that step. Every additional metre in q shifts it 0.343 m to the right. A low apron begins 142 mm below mean water and carries the coloured lip at 43 mm above it. The rear crest is 76 mm above mean water. This places the high edge out of the low sun path.

## Test host

The checker assembles the archived model-10 dawn inlet with 298 objects and 1,086,737 base faces from its own source, craft, settings and seed. It imports the candidate from this working copy by path. It runs only CPU geometry tests. The archive stays read-only.

From the nested studio directory in PowerShell, with at least 3 GiB of free virtual memory, run

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$lab = 'scenes/tide_gate/bench/strand'
$env:TEMP = Join-Path ([IO.Path]::GetTempPath()) ('strand-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $env:TEMP -ErrorAction Stop | Out-Null
$env:TMP = $env:TEMP
$env:NOCTURNE_DEVICE = 'CPU'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
& $python -B -u -c 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv.pop(1)); import check; check.OUT=Path(sys.argv.pop(1)); check.main()' $lab $env:TEMP
if ($LASTEXITCODE) { throw 'Strand geometry check failed' }
```

The final module’s SHA-256 begins `b6ddeb94eff1`. The report goes to `$env:TEMP/verified.json`. Append `--quick` for a coarse survey in `quick.json`. The table below uses the dense survey. Both scripts normally write into the shared `strand` cache. The launch commands here assign their output location before calling the unchanged checks. For an inspection without running the survey, read the saved reports in `D:/Constellate-render-cache/TideGate/strand`.

## Choice of grade

The same front span and finish were tested on four grades. The two right columns count newly obstructed straight shadow paths at the first tread. The baselines are 1,534 clear paths for 6.8° and 1,052 for 8.2°, both at 21° azimuth.

| Grade | X at front (m) | Run in q (m) | Crest (mm) | Dry inlet pixels | Lost at 6.8° | Lost at 8.2° |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| raked | 4.284 | 1.528 | 94 | 943 | 267 | 330 |
| wash | 4.315 | 1.977 | 76 | 833 | 164 | 126 |
| incline | 4.337 | 2.388 | 78 | 908 | 60 | 0 |
| slip | 4.328 | 2.992 | 76 | 986 | 0 | 0 |

The default is `slip`. The two shorter variants shade parts of the visible upper step. The shortest also blocked 16 of 2,356 clear bent paths to the upper step at 6.8°. The intermediate incline still costs a little light at the back. The long grade takes up only 0.1672% of the 1,024 × 576 inlet, from x 949–1023 and y 427–449 measured from the top left. It contributes 182 visible glazed pixel centres and 31 brass ones. The shelf crop sees 352 dry pixel centres at its top edge, all limestone.

The closed solids pass the Blender mesh check. All 23 connected pieces have positive signed volume and paired edges and are tied together by actual intersections. The continuous backing reaches at least 30 cm into the bed at the sampled positions. It intersects only the tide and the bed among the surveyed water and garden meshes. Clearance from a 17 cm radius around the staff is at least 74.4 cm. Of 4,067 footprint probes, 33.0% emerge above the waves at the reference instant. The mortar is recessed on all 2,928 probes over the low flags away from the seam.

## Camera and return paths

The 101-point survey on each mid-riser uses a planar Snell exit followed by casts against the host meshes. The counts before and after are identical. In order of increasing depth the inlet retains 75 / 69 / 73 / 77. The 576 × 324 shelf retains 95 / 95 / 91 / 98.

The second check uses the evaluated wave mesh in the projected area of the flight and landing. One centre ray per pixel tests the staff, the refracted view of any of the five surveyed stair meshes, and the first upward specular return. Quoted counts refer only to this region.

| View | Step samples before / after | Staff before / after | First reflections replaced above visible steps |
| --- | ---: | ---: | ---: |
| Inlet | 34,321 / 34,321 | 1,036 / 1,036 | 0 of 34,173 |
| Shelf | 81,493 / 81,493 | 867 / 867 | 0 of 81,493 |

In the inlet, the new stone replaces 277 first returns in the surrounding water, over x 949–1023 and y 443–454. In the shelf crop, it replaces 61 first returns in the surrounding water, over x 271–342 and y 0–7. These measurements exclude secondary wave bounces. The JSON gives previous solid names, with sky for open directions.

On a planar mirror, both legs remain clear for all 297 original samples on each of the three buoy cores. To isolate changes en route, these casts stop 643 mm short of the core to exclude the buoy housing. The clear solar returns also survive, namely 497 at 21° / 6.8°, 67 at 21° / 8.2°, and 176 at 22.5° / 8.2°, from 497 samples per disc. The day disc had no clear planar return in the control.

### Reflections on the wave mesh

Keep the same environment for `gleam.json`. The two commands below read the same frozen scene and put the new results in this run’s private folder.

```powershell
& $python -B -u -c 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv.pop(1)); import check; check.OUT=Path(sys.argv.pop(1)); import gleam; gleam.main()' $lab $env:TEMP
if ($LASTEXITCODE) { throw 'Strand reflection check failed' }
```

This extra check covers x 840–1023, y 354–536 and follows each first reflection back to a floating mark, rejecting paths that hit another wave on the way. It compares with the ellipsoid enclosing each 16-sided luminous mantle seen through the clear chimney. This approximates the silhouette without modelling refraction inside the glass.

- The landing’s reflection overlaps 83 former buoy directions. Of those, 69 meet the near buoy without another intervening wave. The landing itself covers another 119 near buoy directions.
- Together this replaces 188 of the 3,097 direct reflected paths (6.1%) to the nearest float, mainly on the dark blue body and its metal bands. One former ray meets the clear chimney away from the core. None of the 131 potential mantle glints across the three buoys in this area are lost.
- The same region retains all 43, 29 and 63 direct reflected disc rays at 21° / 6.8°, 21° / 8.2° and 22.5° / 8.2° respectively. No day disc ray appeared in the region before installation.

## Incident paths

A 36 × 18 jittered grid per tread projects onto the limestone, rims, rule and tally. Each receiver is tested against nine solar directions, both straight and with Snell bending at mean water. Separately, a 27 mm grid of refracted launches uses the archived wave harmonics, self-shadow tests on both sides of the crests, full solid casts and the model's attenuation. The moving-wave check ends 13 mm above each tread and excludes its outer 52 mm.

| Sun azimuth / elevation | Clear straight | Clear flat Snell | Clear wave launches | New obstructions with slip |
| --- | ---: | ---: | ---: | ---: |
| 21° / 6.8° | 2077 | 7969 | 5296 | 0 |
| 21° / 8.2° | 1468 | 5489 | 3859 | 0 |
| 22.5° / 8.2° | 724 | 2460 | 1778 | 0 |
| 38° / 37° | 10247 | 13022 | 9393 | 0 |

The maximum rise from the back edge of the upper step to a vertex, expressed as Δz / Δq, is 0.08303. The most conservative lower bound across the four finite discs is 0.08662. Since the inequalities are linear on triangles, every direct ray from q ≤ 9.28 at z ≥ −0.14 m in these discs clears the structure. For the other depths and wave paths the numbers are sampled evidence.

## What to inspect in the harbour

Compare with and without the call at the same seed. Check for a short cobalt line on the right, a narrow exposed cream upper edge and a glint or two that follow the hour. The tide staff, all four submerged marks and the nearest buoy's reflection should still read. The separate underwater light experiment is absent from model-10. A geometry test cannot predict highlight brightness, rough reflections, indirect lighting, volume scattering, or the wet edge at another wave phase.
