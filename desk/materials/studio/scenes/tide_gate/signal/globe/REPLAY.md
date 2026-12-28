# Replaying the housing study

Use the **nested Studio** root. The scene must match the [locked file digests](lock.json). The original snapshot stays read-only. Substitute the corresponding `$source` value if relocating the *code* subdirectory. The nested copies of `cycles_device.py` and `signal/module.py` must match too. Use a fresh cache, since existing case names are protected.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { 'python' }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:NOCTURNE_PYTHON = $python
$env:PYTHONIOENCODING = 'utf-8'
$root = 'D:/Constellate-render-cache/TideGate/signal/replay-3'
$source = 'D:/Constellate-render-cache/TideGate/joint/hatch-3/code'
$preview = 'D:/Constellate-render-cache/TideGate/joint/model-3'
New-Item -ItemType Directory -Force "$root/tmp" | Out-Null
$env:TEMP = "$root/tmp"
$env:TMP = $env:TEMP
$env:CUDA_CACHE_PATH = "$root/cuda"
$env:OPTIX_CACHE_PATH = "$root/optix"
$env:BLENDER_USER_RESOURCES = "$root/user"
$env:MPLCONFIGDIR = "$root/mpl"
node workstreams/status.cjs
'{"concepts":{"task":"Blue facet contrast and reflected light through coated crown glass"}}' | node composer/cli.cjs catalog -
node composer/cycles.cjs
$study = 'scenes.tide_gate.signal.globe'
$tools = 'scenes/tide_gate/signal/globe'
& $python -B -u -m "$study.uv"
& $python -B -u -m cycles_device -m "$study.survey" --root $source --dest "$root/rays" --transfer
& $python -B -u -m cycles_device -m "$study.reflection" --root $source --dest "$root/rays"
$base = @('-B','-u','-m','cycles_device','-m',"$study.run",'--root',$source,'--dest',"$root/frames")
& $python @base night-old-on-1 night-old-off-1 day-old-day-1 dawn-old-on-1 dawn-old-off-1
& $python @base night-prism-on-1 day-prism-day-1 night-old-on-1-ink night-old-on-1-metal dawn-prism-on-1 night-prism-off-1 dawn-prism-off-1
& $python @base night-old-on-2 night-old-off-2 night-prism-on-2 night-prism-off-2 night-dim-on-1 day-paint-day-1
& $python -B -u -m cycles_device -m "$study.circuits" --root $source --dest "$root/circuits" night-old-off-1-dark night-old-on-1-alone dawn-old-off-1-dark night-old-on-1-slate
node "$tools/sphere.cjs"
node "$tools/measure.cjs" $root
node "$tools/provenance.cjs" $preview $root
node "$tools/reflection.cjs" $root $preview
& $python -B -u -m "$study.figures" --root $root
node "$tools/verify.cjs" --work $root
node "$tools/verify.cjs"
node "scenes/tide_gate/signal/verify.cjs"
```

[rig.py](rig.py) imports the locked project as its own namespace. [run.py](run.py) assembles the full scene in memory for each exposure, then narrows the camera sensor to a pixel rectangle. The lock is a SHA-256 list of the 18 participating scene files and the Studio device helper. The run receipt records the original 230 objects and 684,770 base faces before any jewel intervention. The new cut adds 32 faces, the two black spots add two objects and two faces. Neither the camera centre nor its orientation changes. Each Cycles exposure takes a turn through the Studio queue. The original measurements live under `D:/Constellate-render-cache/TideGate/signal/globe-3`. Generated trials, receipt files, ray masks, uncompressed EXRs and NumPy arrays stay in that scratch tree.

- The 2048 × 1152 parent uses the frozen 32 mm camera. A 576 × 576 crop at (168, 88) has pitch 32 × 2048 / 36 px per unit of tangent. This is equivalent to a shifted 113.7778 mm lens on a square sensor. Every pixel coordinate here is measured **from the top left of the parent**, at centres i + 0.5 and j + 0.5. Each intervention uses the same 576 px crop.
- Light groups record origins. Only the denominator of a source fraction uses the total Combined image. The matching off frame suppresses the star with its switch, holding every other circuit fixed. All daylight gains are checked twice, in the assembled view and with `tideStar` deliberately set true on the standalone part. [circuits.py](circuits.py) also selects no lamps, then just Star at night. It calls the same assembler with the other seven circuits disabled. A dark control also runs at dawn. The resulting raw passes are independent physical exposures. No difference images are used as replacement relights.
- [trace.py](trace.py) traces the actual triangles, interpolating corner normals only where smooth. [An independent ideal sphere](sphere.cjs) solves the same far-side positions via the radial invariant n r sin(i). Each ray refracts at index 1.52 through the entrance and hollow boundary. Back-project its hit into the original bare camera. Accept the pixel if the hit lies within the original radius 8.64 px at 576 px width and 140 mm lens.
- The registration test places two nonemissive 96-sided matte marks 50 µm in front of those regions. Each detected centre is the centroid of pixels losing over half of raw luminance within 12.5 px of its prediction. Overlap is intersection over union. The interior test shrinks the radius by 2.25 parent pixels to avoid filtering at the edge. Additional thresholds test 30% and 70% loss.
- [intervention.py](intervention.py) replaces the gilt, brass and copper in five named meshes with black diffuse material while leaving the witness bare. The list is recorded under the metal frame’s `change.absorbers`. The `slate` exposure restores all those metals and makes only the ivory diffuse albedo zero. Both keep every night circuit enabled.
- [measure.cjs](measure.cjs) verifies receipts and opens the three raw 32-bit files per window using Studio’s EXR reader. AgX Medium High Contrast at 0 EV, CPU denoising and 8-bit sRGB codes apply only to appearance tests. The blue score is mean B minus R on the common stone silhouette eroded one pixel. Pale pixels have all three channels at least 210. The central 10.5 px disc and the median code-luma difference between inner pixels of the Ice and Deep face families check the core and the cuts. The half-width measurement averages complete 2 × 2 common blocks of display codes. The eight outer sector means use these blocks beyond radius 35 px of (457.55, 375.86) in parent units, counterclockwise from east. These conventions compare printed images only.
- [provenance.cjs](provenance.cjs) checks the coordinator’s three **independent** 1024 × 576 previews. In that coordinate system the warm patch is (197.5, 254), radius 3 px and the hoop glint is (193.5, 141), radius 1.5 px. Its eight lamp groups plus Natural must reproduce the measured Combined RGB at each location. Daytime requires all lamp-group pixels to be zero. Neither the earlier model-2 night nor the paintings supply any measurements.
- [beam.py](beam.py) uses a separate 365 nm ray test described in [ULTRAVIOLET.md](ULTRAVIOLET.md). Its figures show direct optical transfer. No glow is added to a render. Inspect the 144² and 288² results and the exact coordinates in the cache.
- [The lamp comparison](lamps.png) uses native pixels from columns 85–372, rows 135–446 in each 576 px night window. The two circles and diamond only annotate the first panel. The recorded mean print RGB uses the unannotated images. A change of display code includes the denoiser and view transform and cannot be substituted for linear light.
- [reflection.py](reflection.py) follows two branches of each warm-patch ray through the original 230-object assembly. One reflects at the outer surface. The other refracts inward, reflects at the air cavity, then refracts back out. For each, the first opaque object along the returned ray within 1.5 m must be the actual reading-lamp mantle to count as a hit. [reflection.cjs](reflection.cjs) compares the resulting masks with raw black-ivory Combined red over 42 × 44 pixels, and with Pilot red at half that resolution from the independent full frame. It never uses the colour to locate the lamp.

For an intentional refresh, run `measure.cjs` once without `--archive` to supply plotting data. Append `--archive` to the analysis, provenance and figure commands to replace packed local evidence. The portable verification command without flags checks the packed copy and requires neither Blender nor the D: cache. The `--work` flag checks a locally measured set against the same locked scene. [manifest.json](manifest.json) records the verified analysis and publication files. Intentional changes to them require a separately reviewed digest update. Keep original baseline assets and receipts intact.
