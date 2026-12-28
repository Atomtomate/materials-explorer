# Where does the extra light go?

**Midnight, lamp on, 2×. Dressed stays unchanged.** Where the light came from mattered to the shape of the opal. Spreading the emitter onto the guard flattened the shoulder shadow. Raising the strength of the forward disk alone left the shoulder nearly intact. Every paper reading stayed within 0.16 display levels of Dressed. These comparisons use the reflector study’s own desk and atlas. The coordinates apply only to this view.

| [Dressed · control](../reflector/evidence/night-whole-dressed.webp) | [Opal84 · inner mix](evidence/night-whole-opal84.webp) | [Side · lateral source](evidence/night-whole-side.webp) | [Axial · stronger disk](evidence/night-whole-axial.webp) |
| --- | --- | --- | --- |
| ![Dressed under the midnight sky](../reflector/evidence/night-whole-dressed.webp) | ![Raised inner transmission share at the same aim](evidence/night-whole-opal84.webp) | ![Original opal with a luminous guard wall](evidence/night-whole-side.webp) | ![Stronger forward source inside the original guard](evidence/night-whole-axial.webp) |

The trials start independently from Dressed. The 75 parts, 17 lights, camera and room glare stay fixed. The panel stays at 515000 with the same page hit on `Sheet.001`. Liner strength stays at 2.124.

**[Opal84](trials/opal84.py) was rejected.** The source gained 5.12 Y′, with more red clipping. Only slot 1 of `globe.envelope` changed. The shader weights diffuse transmission against reflection with `0.106 × noise + (t − 0.053)`. Raising *t* from 0.56 to 0.84 keeps the bulb strength at 18. The setting does not specify measured transmittance.

**[Side](trials/side.py) was rejected.** The shoulder shadow flattened while the warm reflections and glow barely changed. The source gained 8.24 Y′. The right edge of the glass gained 26.81 against a centre gain of 5.59. The centre-to-right difference fell from 28.35 to 7.13. The small right patch covers just 4 × 2 pixels at (418, 384). Inspect the curve in the full-size plates.

Side keeps the original 0.56 opal. Only the 288 outside faces of the recessed guard switch from white ceramic to the existing emitter. The [mesh audit](trials/guard.py) records the same vertices and 138 shader slots. At strength 18 the emitting surface grows from 211.232 to 398.365 mm², **up 88.59%**. The comparison with Dressed changes both the source area and its direction. It does not establish equal flux.

**[Axial](trials/axial.py) is a diagnostic control.** The original disk and bevel stay in place. Multiplying their strength by 1.8859 gives 33.9464, matching Side’s emitting area × strength within rounding. This proxy cannot tell us how much light escapes the glass. In Axial the source rose only 0.54 Y′ and the near halo rose 0.08. The centre-to-right difference remained **27.52 Y′**, compared with **7.13** for Side. The result supports a distribution effect in this setup. Side also changes the guard’s reflective surface.

## Native readings

Mean display Y′ uses 0.2126 R + 0.7152 G + 0.0722 B on 8-bit PNG codes. Red counts include pixels with R = 255 in the named patch. The small centre overlaps the source. Never add those counts.

| Patch | Dressed | Opal84 | Side | Axial |
| --- | ---: | ---: | ---: | ---: |
| Source, 12 × 11 at (382, 377) | 226.02 | 231.14 | 234.26 | 226.55 |
| Source red at 255 | 2/132 | 23/132 | 63/132 | 6/132 |
| Centre, 9 × 2 at (386, 384) | 228.83 | 233.74 | 234.43 | 229.28 |
| Centre red at 255 | 0/18 | 5/18 | 9/18 | 0/18 |
| Liner, 12 × 11 at (317, 369) | 108.12 | 111.41 | 110.65 | 108.64 |
| Halo, 6 px below rim | 8.35 | 9.17 | 9.25 | 8.43 |
| Halo, 42 px below rim | 6.68 | 6.85 | 6.90 | 6.70 |
| Paper 1 | 185.12 | 185.10 | 185.11 | 185.16 |
| Paper 2 | 199.19 | 199.34 | 199.20 | 199.20 |
| Paper 3 | 207.06 | 207.12 | 207.12 | 207.07 |
| Paper 4 | 178.60 | 178.63 | 178.60 | 178.60 |

The [reflector meter](../reflector/parts/meter.py) reads top-left coordinates in the 860 × 1140 crop, twice the rectangle (1234, 222, 430, 570) on the 1664 × 936 camera. Each halo follows the tilted rim for four rows over x = 385…420. Before glare the near halo’s scene-linear Y was 0.0036614 for Dressed, 0.0036546 for Opal84, 0.0036567 for Side and 0.0036612 for Axial. After glare it was 0.0040085, 0.0043010, 0.0043303 and 0.0040334 respectively. The brighter halo alone tells us little about light reaching the book.

### Why is the axial response so small?

The small gain was already present before denoising. Centre Y in the original noisy passes rose from 0.9770547 to 0.9970272 (+2.04%). After denoising and before glare it rose from 1.1283606 to 1.1478592 (+1.73%). These are scene-linear camera readings of the assembled lamp.

The Axial preflight verifies a dedicated material at the requested strength after lighting and evaluation. Only bulb slot 0 changes. The [exposure worker](../reflector/parts/inspect_pass.py) receives the same scene. The emitter retains `emission_sampling = NONE` and the [study setup](../../render.py) holds the Cycles indirect clamp at **7** throughout. The per-pixel passes do not identify which light paths reached that limit. These plates alone cannot explain the weak response or establish an unclamped gain. One fixed seed gives no estimate of uncertainty.

## Verify the archived pairs

From Studio, use a Python environment with Pillow and NumPy. The first command needs only checked-in files. For the optional native checks, set each variable to an original archive root containing `plates/` and `linear/`. Side and Axial also require their original `check-1.log` preflights.

```powershell
$study = 'scenes.studies.reading_lamp.examples.distribution'
python -B -m "$study.check"
python -B -m "$study.check" --native $dressedRoot $opal84Root
python -B -m "$study.check" --pilot side --native $dressedRoot $sideRoot
python -B -m "$study.check" --pilot axial --native $dressedRoot $axialRoot
```

The [Opal84](evidence/night-whole-opal84.json), [Side](evidence/night-whole-side.json) and [Axial](evidence/night-whole-axial.json) receipts each preserve the native records’ hashes, PNG and decoded RGB hashes, three EXR hashes per plate, measured samples, source signatures and the registered setup. The first check verifies the source files and remeasures every WebP. The native check also hashes the original files, remeasures both PNGs in each pair and compares the recorded Clean and Glow samples plus the Noisy readings for the Axial comparison. It verifies EXR bytes without recomputing linear samples.

The WebPs use the [reflector encoder](../reflector/pack.cjs) settings, sharp 0.35.6 with quality 95, effort 6 and smart subsampling at native size. The same encoding reproduced the existing control byte for byte. WebP gives 12, 35, 40 and 18 red-clipped source pixels in table order. Use the PNG values above for clipping. Give each later pilot a fresh stem and its own receipt. Keep the existing control and earlier records in place.

## Replay only when a new native exposure is requested

Run from Studio in a fresh PowerShell session with the prepared interpreter selected by `NOCTURNE_PYTHON` and bpy on its import path. The [worker](trials/replay.py) checks the original GTX 980 Ti CUDA device, Blender 5.2.6 LTS with Cycles, 28 fixed samples, seed 23, three threads, geometry, material change and registration. This preflight builds and checks the pair without rendering.

```powershell
$env:NOCTURNE_DEVICE = 'CUDA'
$env:PYTHONHASHSEED = '0'
$env:OMP_NUM_THREADS = '3'
$worker = 'scenes.studies.reading_lamp.examples.distribution.trials.replay'
.\run.ps1 -m $worker --check side
```

Choose `--check axial` for the disk control or simply `--check` for Opal84. For one exposure use `.\run.ps1 -m $worker --expose side`. Other choices are `opal84`, `axial` and `dressed`. Studio’s launcher uses the shared Cycles queue. Confirm the CUDA device in the log. Each exposure writes to a new scratch directory and prints fresh samples beside the archive.

