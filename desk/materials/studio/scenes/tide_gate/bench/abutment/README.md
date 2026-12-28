# A quieter coast behind the tide rose

**Trial to print.** Use the [western return](../../abutment.py) with its standard crest. After the city, gardens, spillway terraces and hill are present, call `result['abutment'] = abutment.build(s)`. Omit the call or pass `'control'` to recover the original. This adds one mesh with 7,088 triangles and four new passive finishes. The host objects stay in place.

## Why this shape

A mass of blue-grey whinstone supports a runoff channel between two shoulders of the headland. The face slopes back and bends round both ends, with the longer western return tucked into rock. The stepped foot reaches Z = −11.9 m beside the 11.6 m rock apron. Two buttresses take the turns. The three copper-lined weep drains sit above the scour course. The grilles and drains model construction detail only.

Through the glass the projected edge of the jewel now falls on the gently varying face. The bedding and pits follow the stone in metre coordinates. The brightest joints, changing ground and shrubs remain at the upper and outer margins. A mid-value, low-chroma surface leaves room for the dark blue unlit facets of the day control and for the luminous dawn edges.

## Geometry check · 28 December 2026

Run `python -B -u scenes/tide_gate/bench/abutment/check.py` from Studio with bpy on the Python path. The [test](check.py) loads the relevant modules from `D:/Constellate-render-cache/TideGate/joint/model-7c/code` and imports the current fitting separately. It checks the original 521 shrubs, 240 vines, spillway plantings and hill triangle count against the archive. It writes the results to `D:/Constellate-render-cache/TideGate/city/abutment/check.json`. Use `--survey` to print the original depth grid or `--sweep` to compare crest heights. No render is started.

The main probe traces a 7 mm grid within 180 mm of the star’s centre in the instrument plane. Each ray crosses the four interfaces of the archived glass mesh with smooth radial normals and an index of 1.52. A real hit on the 7c kite removes that ray from the background sample. The 178 edge samples are the remaining neighbours of the kite silhouette. Of those, 27 originally reached foliage. All 178 now meet the blue stone.

| Dry structure | Edge samples on blue stone | Sharp changes in the surrounding patch | Upper green samples retained |
| --- | ---: | ---: | ---: |
| Original coast | 0 / 178 | 45.57% | 82 / 82 |
| 10% lower | 165 / 178 | 11.50% | — |
| Chosen crest | 178 / 178 | 1.08% | 82 / 82 |
| 1% higher | 178 / 178 | 0.44% | 67 / 82 |

A change counts when neighbouring face normals differ by more than 24° or their nominal linear base luminances differ by over 25% of the larger one. There are 2,956 neighbouring pairs among the 1,590 clear background samples. The lower variant puts the coping through the upper tip. Raising the crest by another 6 cm costs 15 of the 82 sampled sightlines to the upper foliage. All 85 sampled western foliage rays survive the chosen return.

The same wall covers all 180 sampled edge rays with the glass omitted and all 116 edge rays in each 35 mm lateral eye shift. Rays to the spillway face, spring and plume anchors, dome, dial, tower pupils and dawn and day key directions remain clear of the new geometry.

## Scope of the evidence

A matte estimate uses the nominal materials, an unoccluded unit upper hemisphere and each archived key direction with local geometric shadows. Across the clear patch its standard deviation divided by mean falls from 0.62 to 0.074 at dawn and from 0.67 to 0.074 by day. Those are diagnostic estimates. They omit the actual sky, noise and bump variation, glass reflections, leaf transmission, mist, other foreground obstructions and indirect light. The next check is the paired harbour print, particularly the daylight inner facets and the joint at the top.

The [dawn](../../art/dawn.png) and [day](../../art/day.png) paintings guided the value balance. The external references were `joint/model-7c/dawn.png` and `glass/r2/light/day.open-air.png` under the TideGate cache. The older open-air picture uses a smaller jewel. Both geometric controls here keep the 7c kite.

