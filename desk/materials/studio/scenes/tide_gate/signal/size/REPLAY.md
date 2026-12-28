# Replaying the size comparison

Use the nested Studio root. Preserve the [first fitting](../globe/REPLAY.md) and its original files. The size experiment uses **model-4**, with its own [34 file hashes](lock.json). The archived runs use a verified read-only copy of the required 33 scene files and device helper at `D:/Constellate-render-cache/TideGate/signal/globe-4/frozen`. The same files can be read directly from the original version as shown here. Use a fresh replay directory.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { 'python' }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:NOCTURNE_PYTHON = $python
$env:PYTHONIOENCODING = 'utf-8'
$root = 'D:/Constellate-render-cache/TideGate/signal/replay-4'
$source = 'D:/Constellate-render-cache/TideGate/joint/model-4/code'
$preview = 'D:/Constellate-render-cache/TideGate/joint/model-4'
$later = 'D:/Constellate-render-cache/TideGate/joint/model-7c'
$joint = Split-Path -Parent $later
New-Item -ItemType Directory -Force "$root/tmp" | Out-Null
$env:TEMP = "$root/tmp"
$env:TMP = $env:TEMP
$env:CUDA_CACHE_PATH = "$root/cuda"
$env:OPTIX_CACHE_PATH = "$root/optix"
$env:BLENDER_USER_RESOURCES = "$root/user"
$env:MPLCONFIGDIR = "$root/mpl"
node workstreams/status.cjs
'{"concepts":{"task":"Larger cut jewel silhouette, small blue facets beside ivory, matched surface emission"}}' | node composer/cli.cjs catalog -
node composer/cycles.cjs
$study = 'scenes.tide_gate.signal.size'
$tools = 'scenes/tide_gate/signal/size'
& $python -B -u -m cycles_device -m "$study.fit" --root $source --dest "$root/geometry"
& $python -B -u -m cycles_device -m "$study.routes" --root $source --later $later --dest "$root/geometry"
$base = @('-B','-u','-m','cycles_device','-m',"$study.run",'--root',$source,'--dest',"$root/frames")
& $python @base day-prism-day-1 day-kite-day-1 night-prism-on-1 night-kite-on-1 night-prism-off-1 night-kite-off-1
& $python @base dawn-prism-on-1 dawn-kite-on-1 day-kite-day-1-opaque night-unscaled-on-1 night-balance-on-1 dawn-balance-on-1
& $python -B -u -m cycles_device -m "$study.run" --root $source --marks --dest "$root/marks" night-kite-on-1 night-prism-on-2 night-kite-on-2 night-balance-on-2 night-prism-off-2 night-kite-off-2
node "$tools/direct.cjs"
node "$tools/measure.cjs" $root
node "$tools/narrow.cjs" $root
node "$tools/reference.cjs" $preview $root
node "$tools/installed.cjs" $later $root
node "$tools/harbour.cjs" $root $joint
& $python -B -u -m "$study.figures" --root $root
node "$tools/verify.cjs" --work $root
node "$tools/verify.cjs"
```

[fixture.py](fixture.py) imports the locked tools into a separate namespace. It requests `wind crown shoal rim55 prism cartridge` and the six inventory replacements for pivots, meridians, valve, staff, buoys and stand. Each exposure starts with that original assembly, including its 249 objects, 796,120 recorded mesh faces and all original circuit assignments. The test changes only the jewel and its short attachments. The exposure receipt keeps the starting prism under `parts.signal` and records any intervention separately under `treatment` and `opaque`.

[fit.py](fit.py) checks the source budget, contacts, visibility, sealed geometry and the public call under eleven switch combinations. The centre of each pixel refers to (i + 0.5, j + 0.5) from the upper left of the 1024 × 576 parent frame. The two ivory masks use both surfaces of the actual 55° glass. In the 2048 px check, the physical points reached by those 303 rays stay fixed as the viewing position moves left and right along local U. The same ray solver tracks them through the glass. This test is geometric. No extra harbour views are rendered.

The width sweep reuses the same two refracted intersections per ray. At fixed 146 mm height radius, 124 mm diagonal radius and 57 mm front valleys, vary horizontal reach from 135 to 200 mm in 1 mm steps. The solver checks the previously visible ivory, ornament and aperture rays at each width. For the upper hoop, trace the shell path concealed by that hoop to test whether it would mask the stone. The separate 174 mm proportional outline scales all four front radii and is a sightline test only.

[direct.cjs](direct.cjs) splits the projected solid-angle integral into halves of equal area. The standard wider stone keeps the entire table at 10. The `balance` trial changes the west half to 11.25 and the east half to 8.75. Its zero setting bypasses the split and is identical to the `kite` off control. The `unscaled` trial keeps the original radiances on the enlarged areas and also shares that off state. The `opaque` exposure changes just the six gem transmission weights in daylight. It probes the effect of replacing transmission by the remaining surface response.

[routes.py](routes.py) integrates the actual cut faces at the same two target centres before the glass. For each of the 16², 40² and 80² equal-area subtriangles per face, take the centroid and test visibility directly from the target. Weight blue radiance by the two facing cosines, area, inverse distance squared and the matte receiver's blue reflectance divided by π. Classify intervening jewellery, wire and rim hits separately. A crossing within 2 µm of an ambiguous endpoint enters a separate uncertainty term. The planar part can be checked against the exact edge integral. This is the unobstructed direct path to a point, excluding any ray needing another reflection or refraction.

The same script sends one smooth Snell ray through each native pixel centre of a 5.25 px central disc. Retain the actual geometry and nominal refractive indices, then remove just the jewel from the ray tree for a second route. Stop at a reflection requirement, an intervening object or the first geometrical surface beyond the back of the globe. Skip pure volume boxes. This diagnoses the available direct sightlines. No probability weight, material absorption, roughness or indirect path is inferred from hit counts. Use the actual opaque-control print separately. The [monochromatic probe](../globe/ULTRAVIOLET.md) also repeats at 0° and 6° on the larger cut in the model-4 glass.

[run.py](run.py) uses a native 288 × 288 window at (84, 44), equivalent to the original 32 mm camera over 1024 px. It keeps scene-linear RGB float passes before view transform and CPU denoising. In daylight it records all eight lamp groups to check every pixel. Other moods record Combined, Star and Natural. Output files include SHA-256 receipts and timings inclusive of the shared queue.

[measure.cjs](measure.cjs) reads the three raw passes, all daylight groups and the AgX prints. A common silhouette retains native pixels inside both cuts with all four axial neighbours inside both. The extra pixels are the wider silhouette minus the first one. The sector means start at east and proceed counterclockwise. For the 512 px estimate, average 2 × 2 blocks of display codes aligned to the full frame. Use a block if at least two of its four pixels belong to the extra silhouette. [reference.cjs](reference.cjs) checks the independently drawn model-4 inlet previews, verifying the receipt, source revision, mood, pixel scale, exposure and group sums.

[narrow.cjs](narrow.cjs) reads only the two sites in a 54 × 36 border at (147, 170) on the same parent sensor. The first shot repeats seed 1827 to check the effect of this border on raw values. The remaining five exposures use seed 7643, with separate physical off controls for the two cuts. The reverse split has no effect when disabled and shares the same larger off print. Compare the direction and spread of the changes across seeds. Denoised border pixels never enter the readings.

The Ice and Deep groups retain pixel centres with all four axial neighbours inside that cut. The split is the difference of the two median print lumas. For the common ivory area across both designs, require all four neighbours to be on plain ivory too. Measure the 90th minus 10th percentile and the share with all RGB codes at least 210. For the divisions, count each horizontal or vertical ivory-to-ornament edge with the same materials on either side in both designs. Compare the median absolute difference in weighted print codes across these edges. A larger value suggests stronger local contrast. It cannot certify that an observer can read a particular tick.

[installed.cjs](installed.cjs) reads three later full previews with finished sockets and a different front coating. It checks matching geometry sources, all daylight groups, the socket inspection, coatings and the recorded hashes of the images and Star passes. The later night assembly is also reopened in memory from its 58 verified sources by [routes.py](routes.py). The ray tree now includes the sockets. Check that the ray sets still agree with the original 303 positions and that each native receiver pixel still finds bare ivory. The two versions are separate observations. Many other details of the harbour also changed.

Each 576 px comparison sheet tiles four 288 px native prints at their original pitch. Read from left to right, day and dawn above, night with the jewel disabled and night with it enabled below. The verifier compares the decoded RGB of each quadrant byte for byte with the separate lossless print.

[harbour.cjs](harbour.cjs) reads the nine source groups and Combined from all six later previews. It requires identical local jewellery, gimbal, socket and glass source hashes in models 7c and 8. The 85 core pixels have radius below 5.25 px from (228.775, 187.93). The gap sample uses parent columns 236 and higher, from 20 to 40 px radius on the right, with a two-pixel buffer around the stone and local fittings. These are fixed pixel sets for appearance comparisons. The rest of the harbour, including the cliff and lighting, can vary.

The archive is under `D:/Constellate-render-cache/TideGate/signal/globe-4`. The three archived revisions are required to reproduce every check. The independent model-4 results go to `geometry/routes-model4.json` before the later assembly loads. Append `--archive` to the five analysis commands and the figure command only for an intentional replacement of the compact evidence. The portable verifier without flags needs only the packed results. [manifest.json](manifest.json) records the verified files.
