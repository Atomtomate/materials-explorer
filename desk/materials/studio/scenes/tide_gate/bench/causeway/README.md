# Two blue courses at the inlet

The broad dry edge in the [day](../../art/day.png) and [dawn](../../art/dawn.png) paintings has a cut ivory shoulder, a very dark blue strip and a fine gold line that carries across the stair. At the fixed eye the real sun return, the nearest float and the staff share that space. The design keeps the water open to the left of the stair, steps the upper corner back, and turns the walk behind the staff around the near mooring.

## Installation

The fitting replaces Strand. In a working copy of the inlet assembly, omit the `strand` switch and add this branch **after** the call to `stepfit.staff(...)` under the turned or smalt water choice. Do this before the focus pass.

```python
from . import causeway
result['causeway'] = causeway.build(s, result['water'])
```

The default is `profile='arc'`. To protect the visible direct-light paths at 8.2°, use `causeway.build(s, result['water'], profile='shell')`. Omit the call for bare water. Use the original Strand switch alone to reproduce the archived view. If either assembly is already present, the builder returns without making a duplicate. The independent collection `T0 · Causeway · Sea stair` can also be disabled. Nothing adjusts a camera, key, water shader, submerged stair, staff, existing material or survey mark.

The joint follows `q = y + 1.02 (x − 0.9)`. The original top landing ends at q 9.28 m. At q 9.291 m a low apron continues it under water. The two faces of Arc stand at q 10.43 and 12.33 m with their top surfaces 12.2 and 27.8 cm above mean water. Shell extends the apron to q 11.653, puts the second face at q 13.221 and sets the two heights at 9.9 and 25.1 cm. A continuous footing reaches the same sounding as the existing four steps. The curved return is part of the upper course and provides clear water around the nearest floating marker.

One mesh holds 37 separately cut blue tesserae with projecting gilt lozenges, brass rails and small star and glass inserts. The 130 paving pieces include the two upper surfaces and the continuing quay. Local grain, shell inclusions, pores, small variations in bevel and a damp edge follow the stone in world space. There are nine non-emitting materials, 4,310 polygons and 10,128 triangles.

All data below use the original mooring positions. A [separate study](MOORING.md) puts more open water between the nearest buoy and the rear coping.

## Reproduce the geometry checks

Use the nested studio directory. The test reopens the archived `joint/eyepiece-1/code` host through a fresh CPU assembly. It matches the dawn manifest's fit, fittings, craft, seed, 303 objects, 1,109,309 base faces and the chord solution with quiet harmonics, four subsamples and the 21° / 8.2° key. Only the new component and T3’s [smooth wave and capillary differential](../../water/shelter/paths.py) are read from this worktree. The positions, normals, triangles, short waves and filter width for that differential come from the rebuilt harbour. The test compares the final installed vertex and face lists with the candidate used for the casts.

In PowerShell, with more than 3.5 GiB of free virtual memory, run one command at a time after the following setup. The check scripts create fresh in-memory scenes.

```powershell
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:TEMP = Join-Path ([IO.Path]::GetTempPath()) ('causeway-' + [Guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $env:TEMP -ErrorAction Stop | Out-Null
$env:TMP=$env:TEMP
$env:NOCTURNE_DEVICE='CPU'
$env:OMP_NUM_THREADS='1'
$env:OPENBLAS_NUM_THREADS='1'
$py = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$lab = 'scenes/tide_gate/bench/causeway'
$survey = 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv.pop(1)); import check; check.OUT=Path(sys.argv.pop(1)); check.main()'
& $py -B -u scenes/tide_gate/bench/causeway/local.py
& $py -B -u -c $survey $lab $env:TEMP --screen
& $py -B -u -c $survey $lab $env:TEMP --trial
& $py -B -u -c $survey $lab $env:TEMP
& $py -B -u -c $survey $lab $env:TEMP --open
& $py -B -u -c 'from pathlib import Path; import sys; sys.path.insert(0,sys.argv.pop(1)); import check; check.OUT=Path(sys.argv.pop(1)); import register; register.main()' $lab $env:TEMP
```

Run these commands in the same new shell. Each survey normally writes to the original cache. The commands set `check.OUT` to the new folder before running the calculations. Keep both dense results for `register.py` and use the same setup for [the mooring](MOORING.md).

`local.py` inspects the isolated mesh. The four surveys write `screen.json`, `trial.json`, `verified.json` and `open.json` in the scratch directory. The broad screening uses a three-pixel stride. The trial uses two. Both dense checks use pixel centres. The last command checks both public configurations in the same harbour and writes `register.json`, `arc.txt` and `shell.txt`. The two text grids show the first visible surface by material, with a legend in each profile’s `material.legend`. Vertical bars mark the existing staff. No Cycles render is involved. Both public profiles were checked against the code with SHA-256 prefix `27acbcd27bfc`. The initial Arc-only trial predated the optional profile. The same geometry is rerun in `--open` as `original`.

## Why this size

At 1,024 × 576 the band between the clear sun path, the float and the upper step is only about 1.4% of the view before subtracting the staff. Thirteen plain solid trials tested width, stagger, apron length and elevation. The widest occupied about 1.89%. It blocked all 67 clear flat-water glints at 21° / 8.2°. A 1.30% version saved that glint but lost all 179 at 22.5° / 8.2°. The 1.04% stagger saved both. A longer submerged approach then reduced the shadow on the four plates.

The direct inventory below counts first surfaces, with closer solids and the tide in place. The material columns count the two exposed lips and the walk beyond. The small glass drops and mortar are omitted from the breakdown. Light gold, darker brass and the blue glazes have separate materials.

| Inlet | Direct pixels | Frame | Blue glaze | Gold and brass | Limestone |
| --- | ---: | ---: | ---: | ---: | ---: |
| Strand | 986 | 0.167% | — | — | — |
| Arc | 6,107 | 1.035% | 1,331 | 1,027 | 3,717 |
| Shell | 4,954 | 0.840% | 1,144 | 846 | 2,933 |

Arc extends from x 892 to the right edge, y 378–456. Shell starts at x 895 and reaches y 446. Arc contributes 6,104 dry pixels at the top of the 576 × 324 shelf crop. No dry Shell surface appears in that crop. Neither enters the signal, hatch, channel, departure or levels cameras. The component adds no camera-dependent geometry or shading.

## Direct views and returns

The flight remains in sight in both fits. A planar Snell survey over 101 sites on each mid-riser retains 75 / 69 / 73 / 77 stations from the inlet and 95 / 95 / 91 / 98 from the shelf. With the moving tide the inlet sample retains 34,203 paths to stair surfaces, 2,070 to the staff and 2,439 to the floats. The shelf retains 85,277 to stair surfaces and 867 to the staff. The inlet region is x 605–1023, y 350–575. The shelf check covers the whole image.

This second test only follows rays on the front side of the original wave normals. Its area field therefore counts 971, 6,069 and 4,918 pixel centres, slightly fewer than the direct inventory. The inlet uses interpolated normals with quiet capillary perturbations. The shelf uses triangle normals.

| Reflected route | Bare water | Strand | Arc | Shell |
| --- | ---: | ---: | ---: | ---: |
| Flat mirror at 21° / 8.2° | 67 | 67 | 67 | 67 |
| Flat mirror at 22.5° / 8.2° | 179 | 179 | 179 | 179 |
| Wave reflection at 21° / 8.2° | 29 | 29 | 29 | 29 |
| Wave reflection at 22.5° / 8.2° | 41 | 41 | 40 | 39 |
| Flat mirror to the nearest buoy core | 297 | 297 | 172 | 297 |
| Potential mantle hits through chimney glass | 246 | 246 | 166 | 187 |
| First reflected directions replaced over visible inlet steps | 0 | 10 | 409 | 235 |

The flat test uses 497 samples per solar disc and 297 per buoy core. It ends the buoy ray before the core housing. The wave test checks the first specular leg, rejects intervening wave hits on the path to the lamp and uses a straight continuation through the chimney to the bounding ellipsoid of its mantle. Both larger treatments also replace about two thirds of the sampled first reflections of the float bodies and hardware near this part of the picture. Actual reflected brightness depends on roughness and transport through glass.

## Shadow cost on the four submerged treads

We checked 36 × 18 jittered sites per plate, projecting each onto a real receiver, with nine disc directions. The table counts formerly clear paths blocked after installation. “Visible” means the point had a clear refracted view through the flat interface.

| Sun | Arc straight visible | Shell straight visible | Arc flat Snell visible | Shell flat Snell visible |
| --- | ---: | ---: | ---: | ---: |
| 21° / 6.8° | 139 | 80 | 67 | 0 |
| 21° / 8.2° | 191 | 0 | 59 | 0 |
| 22.5° / 8.2° | 17 | 0 | 3 | 0 |
| 38° / 37° | 0 | 0 | 0 | 0 |

All losses in this table occur on the first step. At 21° / 8.2° Arc blocks 191 of its 644 visible straight paths, including 61 of 433 in columns 758–937. Of the 1,015 visible flat Snell paths it blocks 59. Shell keeps every one of those visible paths but blocks 17 straight paths to hidden points of step two. Its maximum rise from the upper back edge is 0.10151 in Δz / Δq. The conservative lower bounds over the complete 8.2° solar discs are 0.10557 and 0.10437. Since each triangle satisfies the linear bounds at all vertices, the whole Shell clears these discs for every origin on or above z −0.14 m with q ≤ 9.28.

A separate 27 mm grid of refracted launches checks the quiet harmonics, self-shadow between crests, both solid segments and attenuation. It stops 13 mm above each receiver and omits the outer 52 mm. The integrated loss for Arc is 1.451%, 0.299%, 0.307% and 0% in table order. At 21° / 8.2° this is a 1.432% change on the first step. Shell loses no sampled launch in any case. The archived chord shader still uses straight shadow rays. Its result need not follow the wave estimate.

## Physical fit and judgement

Each assembly has 295 closed pieces with paired edges, positive volumes and a single connected support through their intersections. Of the existing stair, staff, floating marks, plants and water meshes only the bed and tide intersect it. The footings penetrate the bed by at least 29.6 cm at surveyed positions. Projecting nosings have bearing within 6 cm in plan. The staff clearance exceeds 74 cm and the sampled gap to the nearest mooring envelope exceeds 49 cm.

The [west inspection lamp](../../water/lantern/METHOD.md) is absent from eyepiece-1. The test casts 8,400 direct segments from six points on its prescribed opal face to sites spanning all four plates. All clear both profiles. In plan the entire opal and all four receivers have q ≤ 9.28. Every point on a segment joining them satisfies the same bound, before the new joint at 9.291.

**Use Arc for the strongest dry reference. Use Shell for a more conservative comparison of the submerged marks at the selected dawn sun.** Check the two lips around the staff, the interruption of the nearest amber reflection, and the cream shoulder in matched prints. These are geometry measurements. They do not include final material response, scatter, multiple bounces, denoising or a second wave phase.
