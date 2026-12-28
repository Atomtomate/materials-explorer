# The Tide Gate · Fitted harbour

[Inspect all eight fittings](../index.html#item=reader&edition=fitted&mood=dawn) · [Compare the full harbour](../index.html#item=reader&edition=fitted&mood=dawn&view=builds) · [Follow the lamp through three builds](../index.html#item=reader&mood=dawn&view=later) · [Object table](objects.csv) · [Blender names](parts.csv) · [Assembly record](manifest.json)

The lighting session’s `model-6b` is the first of these views with **all eight workshop meshes**. A ceramic mantle sits behind the work lamp’s transmitting opal shell. The [workshop copy](../README.md#first-studies) uses the same eight shapes with its original emitting opal. [Compare those sources](../index.html#item=reader&view=compare&plate=2) with the guard held fixed.

| Dawn | Day | Night |
| --- | --- | --- |
| [![Fitted harbour at dawn](../plates/fitted-dawn.webp)](../plates/fitted-dawn.webp) | [![Fitted harbour by day](../plates/fitted-day.webp)](../plates/fitted-day.webp) | [![Fitted harbour at night](../plates/fitted-night.webp)](../plates/fitted-night.webp) |

## What survives the wider view

At [dawn](../index.html#item=reader&edition=fitted&mood=dawn&view=crops), follow the lifting ring above the bright globe. It separates from the blue housing. The vertical rods break the warm disc, and the lighter ribs under the globe pick out the blue foot. The tall valve keeps its outline against the dark rock. The inlet view leaves very little room to judge the lower seam. Use the [close view](../index.html#item=reader&view=compare&plate=1) for the brass seat.

In [daylight](../index.html#item=valve&edition=fitted&mood=day&view=builds), the upper wheel has open spaces between the spokes. Below it the dark slot cuts across the circular plug. The lamp stands out against the blue housing with its light off. At [the landing](../index.html#item=cleat&edition=fitted&mood=day&view=crops), the waist of the cleat is narrower than either horn, and its shoe casts a dark line onto the boards.

At [night](../index.html#item=buoys&edition=fitted&mood=night&view=crops), the lit chimney is still framed by a dark cap and sill. The slender braces are legible at the nearest buoy. Farther away, the glow carries more of the silhouette. At the [work lamp](../index.html#item=reader&edition=fitted&mood=night&view=crops), two rods cross the bright opal and the small loop above it is almost lost against the rock. The dial bands on the [staff](../index.html#item=staff&edition=fitted&mood=night&view=crops) are easier to distinguish than their numbers.

For each hour the original and fitted images use the same camera, resolution, device, sample count, seed, exposure and lamp switches. The air, sky, optical shell, ferry wake, cascade, gate and planting also changed. The [paired studies](../INVESTIGATION.md) isolate individual fittings. The work lamp and the strips inside the paired level gauges share the Pilot circuit. Isolating Pilot shows contributions from both. The light reaching the gauges from the lamp alone remains an open question.

## Which build to use

| Assembly | Named objects | Workshop meshes | Use |
| --- | ---: | ---: | --- |
| [Original](../index.html#item=valve&mood=day) | 230 | 0 | Reference for construction and scoring |
| [Joint study](../index.html#item=valve&edition=joint&mood=day) | 249 | 6 | Early valve terminal, frame, staff, stand and three buoy cages |
| [Landing](../index.html#item=cleat&mood=dawn&view=later) | 258 | 7 | Visual check of the swept cleat and fenders |
| [Fitted harbour](../index.html#item=reader&edition=fitted&mood=dawn) | 255 | 8 | Includes the final pipe terminal, lamp and enclosed source |

Each of the three selectable assemblies supplies its own set of names, masks, photographs and CSVs. The landing view is an intermediate photograph. The same 106 design entries and their review history are shared. [Construction checks](../measurements.json) refer to the workshop meshes. The [263-object test](../mantle.json) recorded the enclosed lamp geometry in an earlier combination of lighting options.

## Verification

The [daylight map](pick.json) covers **255 names** and **217 distinct meshes**, with 862,984 active base faces. Counting the shared data once per instance would give 922,250. The eight workshop meshes account for 69,675 added faces on the original stage. The remaining changes in the combined build include work by the other scene builders. All ten camera targets are clear. The locker has zero direct sun paths in this high daylight configuration, matching the earlier daylight check. The 31 clear paths measured at dawn in the [workshop](../measurements.json) refer to a different sun angle.

The number of ray hits below is a guide to scale. The surface map samples 480 × 270 positions through the four clear covers. Counts cover each entire mesh, including all three buoys together. They can change with occlusion or a thinner profile. A larger count does not establish a better fit.

| Mesh | Original hits | Fitted hits | Added faces | What to use for judgement |
| --- | ---: | ---: | ---: | --- |
| [Polar mounts](../index.html#item=pivots&view=compare) | 1,877 | 1,874 | 4,640 | Look for a slot and a blue barrel at the bearing. |
| [Meridians](../index.html#item=meridians&edition=fitted&mood=dawn&view=crops) | 2,026 | 1,899 | 2,168 | Check the gaps around the bows. Use the section for the marks. |
| [Valve and pipes](../index.html#item=valve&edition=fitted&mood=dawn&view=crops) | 1,215 | 1,317 | 12,634 | Check the wheel outline, then use the close view for the plug. |
| [Tide staff](../index.html#item=staff&edition=fitted&mood=night&view=crops) | 763 | 828 | 13,319 | Read the band spacing against the moonlit water. |
| [Buoys](../index.html#item=buoys&edition=fitted&mood=night&view=crops) | 1,348 | 1,396 | 15,910 | Compare the three cage silhouettes by distance. |
| [Bell and chart](../index.html#item=stand&view=compare) | 2,803 | 2,805 | 3,028 | The silhouette barely changes. Check whether each stud touches the glaze. |
| [Cleat and fenders](../index.html#item=cleat&mood=dawn&view=later) | 1,829 | 1,717 | 11,152 | Check both openings under the horns and the rivets at the post. |
| [Lamp and foot](../index.html#item=reader&edition=fitted&mood=dawn&view=crops) | 581 | 608 | 6,824 | Follow the brass guard across the glow and the ring above it. |

The mantle is a separate 1,232-face object behind the opal. It has no direct surface hits. Find it under [Every part](../index.html#item=reader&edition=fitted&mood=dawn&part=T0+%C2%B7+Fired+mantle&mode=parts&query=Fired+mantle&view=table).

The daylight survey ran on the files frozen by the lighting session. It checked the source digests, camera, object and mesh counts, circuit states and eight fitted mesh records. Each photograph also supplies a check of the enclosure. The [collector](../collect.cjs) verifies the seat, glass identity and active source state for the hour. The enclosed mantle and its support have 1,348 vertices inside the opal, with zero crossings against the glass or the guard. The control file retained for the [initial placement error](../INVESTIGATION.md#enclosed-mantle) is excluded.

Use [the guide](../AGENT-GUIDE.md) to check or rebuild these files. All full photographs came from the lighting study. Inspect construction and lighting separately before assigning any independent rating.
