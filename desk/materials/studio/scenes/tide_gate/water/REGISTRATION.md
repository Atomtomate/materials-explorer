# Correcting the tally marks

[First investigation](ASSEMBLY.md) · [Turned flight](TURNED.md) · [Placement audit](alignment.py) · [All projected bounds](assembly/aligned/sightlines.json)

The frozen `gardens.soundings` loop adds eight extra white boxes per course. I originally grouped the mesh in equal quarters. This assigned **40 of 240 boxes** to the preceding course's XY transform. The error affected the earlier layout and combined fixtures. The base, clear and finish tests do not reposition either garden mesh. The isolated plates do not include the garden.

[Original meter](assembly/meter.json) and images stay byte-for-byte unchanged. SHA-256 of that meter is `ae3bc6ad3a3f1588f87f4a9868145d15351a16b6ea07bd038ba44bb1c974663a`. [The old code](legacy/) is retained. The invalid turned worker stopped in the queue, before it rendered. Its projected error is calculable from the actual mesh without creating a spurious reference image.

## Which vertices moved?

| j | Boxes | Vertices | Old misassigned boxes | Correction on original shoal Y | Error magnitude on the turned XY |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 48 | 384 | 0 | 0 | 0 |
| 1 | 56 | 448 | 12 | +0.13 m | 0.847–1.152 m |
| 2 | 64 | 512 | 16 | +0.15 m | 0.614–0.636 m |
| 3 | 72 | 576 | 12 | +0.42 m | 0.559–0.687 m |

The misplaced vertices are the first 96, 128 and 96 on the three deeper courses. Every affected box stayed at the correct Z. The corrected frozen fixture selects the nearest original depth for **each** tally vertex and requires all eight corners to agree. The garden has 24 stones of 30 vertices and 27 ribbons of 26 vertices per course, exactly 1,422 vertices on each. Stone pole midpoints and paired frond roots independently verify assignment. A leaf tip can be closer to a shallower course than to its own root. The direct host implementation can carry j from its loop.

After writing the meshes, [the fixture](alignment.py) retrieves all 7,608 vertices. It checks transformed X, relative height and signed inboard Y distance to the correct lip. Maximum absolute coordinate residuals are 0.24 µm on the shoal and 0.38 µm on the turn, within the 2 µm tolerance. Relative height error is zero. Tally distances span 0.218–0.334 m on all eight tested courses across the two layouts. The transformed faces reverse winding once on the turn.

## What could the old error influence?

Project the actual affected vertices through the mean plane at n = 1.333, once with each assignment. Take an image-space bounding box for each affected group and assignment. The signed contrasts on the shoal sample the same pixels as before, independent of the tally mesh. From the nearest sample centre to any such box, the gap is **83.58 px** for inlet and **52.91 px** for shelf. Direct overlap is absent in this model. In the hypothetical uncorrected turn, the second-course marks extend to x = 860 on the inlet, inside the x = 830…910 strip. Correct placement ends at x = 774. The geometry error was consequential even before considering surface distortion.

The [paired meter](register.cjs) compares the original and corrected images before WebP encoding. It checks raw file and source identities, camera, sample count, seed, device, materials, lights and exposure. A changed pixel can include ripple displacement, shadows, indirect light, sampling differences or denoising. The boxes describe geometric support under a flat surface. They cannot isolate these effects.

## What actually changed?

The [paired readings](assembly/aligned/registration.json) give mean absolute brightness change in 8-bit codes inside and outside the union of affected boxes. The two right columns give the largest absolute shift of any of the four signed stone-to-mosaic contrasts for that view. No value is inferred from a WebP.

| Pair | Inside | Outside | Max change, linear | Max change, display |
| --- | ---: | ---: | ---: | ---: |
| Day layout | 12.22 | 0.170 | .000531 | .000038 |
| Day both | 10.78 | 0.141 | .000476 | .000026 |
| Shelf both | 8.27 | 0.084 | .000331 | .000194 |
| Dawn both | 5.93 | 0.117 | .000649 | .000273 |

The error was visible locally. All four corrected comparisons retain their conclusions at the reported precision. For future comparisons use only the replacement IDs below with the five unaffected originals. All files listed here are relative to [assembly/aligned](assembly/aligned/). The ID column uses the first 12 hexadecimal digits of SHA-256. Full image and raw input hashes are in the two meters.

| File | ID |
| --- | --- |
| [meter.json](assembly/aligned/meter.json) | `f90488202f40` |
| [day-layout.webp](assembly/aligned/day-layout.webp) | `a21d9a7c9f6b` |
| [day-both.webp](assembly/aligned/day-both.webp) | `41d9c6ac7d7f` |
| [shelf-both.webp](assembly/aligned/shelf-both.webp) | `1afe5a4f4154` |
| [dawn-both.webp](assembly/aligned/dawn-both.webp) | `90afac77b4ce` |
| [turned.json](assembly/aligned/turned.json) | `c53ac401bc95` |
| [day-turned.webp](assembly/aligned/day-turned.webp) | `a6d4269da45d` |
| [shelf-turned.webp](assembly/aligned/shelf-turned.webp) | `8acb25655025` |
| [dawn-turned.webp](assembly/aligned/dawn-turned.webp) | `b307a8d57847` |

## Replay

Use the [Studio setup](README.md#replay) and a fresh `$work` on D:. The scripts depend on the exact frozen hatch-3 tree and model-3 manifest. Run CLI jobs in order. The fixtures configure Cycles immediately after each reset through the coordinator's frozen builder. They make no persistent changes to the host. The first three commands test the geometry and archived evidence with no renders.

```powershell
$d = "scenes/tide_gate/water"
& $python -B -u -m cycles_device -m scenes.tide_gate.water.test --report
& $python -B -u -m cycles_device -m scenes.tide_gate.water.test_shoal --archive
& $python -B -u -m cycles_device -m scenes.tide_gate.water.test_turned --archive
& $python -B -u -m cycles_device "$d/turn_run.py" day shelf dawn --dest "$work/aligned"
& $python -B -u -m cycles_device "$d/assembly.py" day-both shelf-both dawn-both day-layout --dest "$work/aligned"
node "$d/turn_meter.cjs" "$work/aligned"
node "$d/assembly.cjs" "$work/aligned" day-layout day-both shelf-both dawn-both
node "$d/continuity.cjs" "$work/aligned"
node "$d/register.cjs" "D:/Constellate-render-cache/TideGate/water"
```

The last command needs the preserved `assembly` and `aligned` raw folders. [visibility.py](visibility.py) regenerates the projection and registration proof in place via the same launcher. Each meter above runs read-only unless explicitly given `--save`.
