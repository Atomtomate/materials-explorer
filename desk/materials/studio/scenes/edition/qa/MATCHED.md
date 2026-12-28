# Matched first-light comparisons

The [earlier proofs](../../inventory/proofs/early.json) retain the original 12 samples per pixel. The [matched set](../../inventory/proofs/matched.json) renders the same archived builders at 28 samples with six threads. The three 18× windows use the production first-light camera at 06:15 with the lamp off. No resampling or post-render sharpening is applied.

Each replay checks the original study files, settings, source digest, fixed geometry, rig and all 11 camera probes. The full target files differ because the 6× lamp window moved. The 18× gates must match exactly. The input guard checks the current runner, then reverses only its device calls in memory and verifies the last CPU runner hash. Omitting the three lines that exclude a generated atlas report must then reproduce the original archived hash.

The archived run explicitly asks for the three original `study` modules from the frozen source directory. It checks where Python loaded them and checks the resulting geometry. The [current edition](../RENDERER.md) uses the vitreous globe, the second lamp fitting and atlas U. A shared study ID identifies the subject. Use the source and geometry digests to identify which model was actually measured.

## Full-frame differences

These numbers compare the archived design `515c7fc04a8d` with production source `46e4f0e192ba2f23960ccccf6bfc266e9199e6a4ced71bb81422d60fdbdfa178`. They belong to these revisions. The check command prints the installed source hash with its measurements when the production images are available.

| 18× view | Earlier 12 vs earlier 28 | Earlier 28 vs production 28 |
| --- | ---: | ---: |
| Numbered dial | 1.377 | 13.489 |
| Lamp hem | 1.450 | 12.350 |
| Atlas tips | 3.039 | 17.408 |

Each value averages the absolute difference across every decoded RGB channel and pixel on the 0–255 display scale. The earlier 12-sample render used four threads. Both 28-sample renders used six. This measurement includes the background. Judge surface quality in the images themselves.

### Checkpoint with atlas R

The first CUDA comparison used the same archived design and a revised assembly with source `f6f0c36b37a8` and geometry `3fdaac149a69`. Both sides used 28 samples, six threads and the same GTX 980 Ti. The differences were **13.486** for the dial, **12.353** for the lamp and **27.967** for the paper. All eleven registration probes in each view agreed within 0.003 pixels. This is a separate series from the CPU measurements above.

The larger paper difference includes areas of desk revealed when several page tips settled lower. Inspect the [corner trials](../../studies/atlas/index.html#turn) to see the effect of profile and contact. A larger difference alone cannot establish that the paper looks more convincing.

### Glass, second lamp fitting and atlas U

The later room uses source `dceb9dad5c03` and geometry `295cc7510064`. Its three earlier CUDA controls have the same decoded pixels as their counterparts in the atlas R comparison. Each pair uses the same GTX 980 Ti, 28 samples, six threads, camera, light and seed 23. The revised images come from the combined room.

| View | Mean absolute channel difference from earlier CUDA | Maximum registration error |
| --- | ---: | ---: |
| [Scale](../../inventory/index.html#item=star-glass&method=macro) | 16.756 | 0.00177 px |
| [Lamp](../../inventory/index.html#item=reading-lamp&method=macro) | 22.264 | 0.00231 px |
| [Page tips](../../inventory/index.html#item=atlas&method=macro) | 34.966 | 0.00185 px |

The error column reports the largest discrepancy between the revised camera and its target rectangle at the eleven probes, rounded to five decimal places. Changing the height of the page tips uncovers more desk. This contributes to the large paper difference. Use the paired images to judge the result. The differences measure change across a window, including its background.

## Reproduce the checks

Use these checks from Studio. The Node check decodes each lossless WebP and verifies file and RGB hashes against its record. It also checks the production views when installed. The Python test covers the exact runner edit and exercises the earlier patch command’s input resolution when its private snapshot is available.

~~~powershell
node scenes/edition/qa/matched.cjs check
node --test scenes/edition/qa/matched.test.cjs
& $env:NOCTURNE_PYTHON -B -m unittest scenes.edition.qa.test_matched
~~~

Replaying the historical CPU series requires the Blender 5.2.6 Studio environment and the private `.work/observatory-supervision/snapshot-2`. Native results go to `matched-early` beside that archive. The CPU packer compares them to the three pinned production PNGs and reports in `matched-early/46e4f0e192ba`. Packing refuses to replace any different proof.

~~~powershell
$env:PYTHONHASHSEED = '0'
$env:NOCTURNE_DEVICE = 'CPU'
foreach ($id in 'star-glass','reading-lamp','atlas') {
  & $env:NOCTURNE_PYTHON -B -u -m scenes.edition.qa.matched $id
  if ($LASTEXITCODE) { throw "Replay failed for $id" }
}
node scenes/edition/qa/matched.cjs pack
~~~

Comparing the two 28-sample sets holds the sampling budget constant. The archived and current scenes each use all three builders from their own revision. Changes can include reflections or shadows from neighbouring objects. A difference does not identify a single shader parameter.

## Match a new production device

After the three new 18× dawn controls have been rendered in `zoom`, use the same device as the production series. The commands below select automatically and require an exact backend, card and launcher match. Use an explicit `NOCTURNE_DEVICE` when the production series did so.

~~~powershell
$env:NOCTURNE_DEVICE = 'AUTO'
node scenes/edition/qa/matched.cjs bake-device
node scenes/edition/qa/matched.cjs pack-device
node scenes/edition/qa/matched.cjs check
~~~

`bake-device` resumes verified raw images under `.work/observatory-supervision/matched-device/<subject>/0615-off-18`. Each render replays the archived builders through the same device launcher as the production series. `pack-device` writes `proofs/matched-device.json` and the three `*-matched-device.webp` images. The original CPU files remain intact. The verifier reports the 12-to-28 sample change only for historical CPU controls and compares new designs only within the same device at 28 samples.
