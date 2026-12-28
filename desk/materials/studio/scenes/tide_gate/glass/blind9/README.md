# T4 · Model 9 inlet comparison

The review folder is **D:/Constellate-render-cache/TideGate/glass/blind**. The three folders are day, night and dawn. Inspect their A, B, C and D prints at native size, preferably on the same display. Record a choice or a tie for each hour before opening the key. Each hour has its own independent shuffle. A letter carries no identity from one hour to another.

Check the eight points, the view between them, the colour beyond the far tips, the edge of the glass, the crest of the reflections and the legibility of the ivory. Note whether one treatment looks preferable across all lighting conditions only after the separate choices have been recorded.

Keep **blind/key.json** and **lock9/AFTER.md** closed until then. Named renders, optical measurements and trial notes live outside the blind folder. This round leaves the public build, both earlier series and the shared model files intact.

## Physical controls

The lab is **D:/Constellate-render-cache/TideGate/glass/lock9**. The host is the private code copy in that lab. Every assembly checks the 164 Python files against the frozen model-9 tree and its own snapshot, then compares the camera, natural key, circuits, signal, sockets, physical counts and all other component reports against the published receipt for the hour. The normal host options below are preserved.

~~~text
--fit wall ledge smalt octant kite cartridge
--fittings pivots meridians valve staff buoys stand cleat reader
--craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses ports race ridge petals
--focus chord --spectrum quiet --sub 4
~~~

One runtime selection replaces only the glass fitting call in the private namespace. The original resolver is restored after each assembly. Each recipe is used once per scene. The three requested fits and an additional interaction control form a complete two-by-two comparison. All four use a 16 mm hollow crown with a nominal index of 1.52, a 1.23 film on both interfaces of the front window, a 55° shoulder and 15 bonded droplets. The rear treatment is a surface change. There are no added emitters or new volume treatments.

All twelve exposures are fresh renders with identical projection and border. The published 1024 prints serve only as context. The 1280 × 720 inlet view at 32 mm on a 36 mm sensor is cropped to the half-open rectangle [60, 508) × [0, 432) in upper-left coordinates. All prints are 448 × 432, RGB16. The camera, foreground, denoising process with normal and albedo inputs, frame, seed 1827, 64 samples per pixel and zero EV are held across treatments within each hour. The frozen renderer uses AgX Medium High Contrast and a CPU OpenImageDenoise compositor. Raw uncompressed float Combined and nine light groups bypass that print denoiser. The stored receipts identify Blender, device and backend. The dawn sun is 22.5° in azimuth, 8.2° high. All eight local groups are switched off in daylight.

## Registration and checks

* **registration.py** follows smooth Snell paths through both front boundaries to the 149 / 146 / 124 mm kite, its 57 mm valleys and the scale. The reference marks at U = −174 and −224 mm on the V = 121 mm plane use the original T5 bare projected aperture. Its radius scales with the full camera gate. A 1024 test reproduces the 32 and 38 reference pixel centres.
* **sites.py** reassembles the frozen host without rendering. It uses the project’s read-only T5 triangle tracer with the actual enlarged jewel, sockets, mounts, meridians, wires, dew and shell. It registers visible first-interface samples and accepts receiver pixels at the actual ivory. The fourth arm repeats the component checks through its own runner. Field sample positions come from geometry before image values are read. Continuations to the background assume four smooth ideal refractions. They identify geometry along a reference ray and cannot isolate a single contribution in a rough or reflective image.
* **fourth.py** uses the first nine verified receipts and the positions saved by sites.py. It applies the last combination once through the same fitting call. The branch verifies that its geometry matches the corresponding existing shape and rechecks the scale sites, jewel silhouette and return positions. No other host input or source changes. The lightweight call for this combination is in the parent folder.
* **validate.py** compares source, settings and component records, checks the file digests and verifies the mesh and transform fingerprints across cases within an hour. Surface slot assignments on the glass can change. The witness, jewel, water and housing must remain registered.
* **measure.py** reads the 16-bit print and all float RGB passes, checks that the eight local outputs are exactly zero in daylight, and compares summed group means against Combined on both ivory patches. Star blue is a camera measurement along those sightlines, including indirect and reflected paths. The camera receives indirect and reflected contributions, so this number alone cannot establish surface irradiance at the ivory. The print measurements use 0–255 display codes with the original 16-bit precision. The difference between 3 × 3 and 9 × 9 box means describes background texture. The flank test compares strips 3–8 mm inside and outside the arm contours. A single shared seed allows paired checks, without an estimate of variation across seeds.
* **portable.py** verifies the optional call in isolation against the frozen host recipe, including face assignments, node inputs, contacts and the original dry control. The interaction in metrics.json is (combined minus rear) minus (return minus clear) at identical pixels. It describes the image changes on this camera.
* **reflection.py** is an additional check selected after viewing the night prints. It traces two ideal mirror paths through the actual shell triangles, checks the local hardware along the paths and compares outgoing directions with the nominal moon disc. The group measurement includes both the sky and moon. The main masks and the eight-point observations use separate tests.
* **seal.py** shuffles the four verified images using a separate system-random permutation per hour. It preserves the native PNG header, profile and exact decompressed filtered scanlines. It strips identifying chunks, equalises byte length and modification time, validates the files and writes the answer key once. The validator never opens the key.

## Reproduction

Use an unused private lab and delivery location for a repeat. The renderer and blind packager protect existing prints from replacement. A repeat of the measurements regenerates the JSON evidence. For a fresh host copy, set LAB and HOST in the rendering harness or pass the corresponding --lab and --host flags. The default checks, registration, analysis and packaging use the paths at the top of run.py and seal.py. The optional prepare step copies only the frozen sources and refuses an existing copy. Change those paths together in a private script copy if relocating the experiment. Keep the same sibling directory layout for the frozen reference.

Run in PowerShell from the nested Studio root. Use a single render process with the shared FIFO. The host handles reset and calls cycles_device.configure before each assembly.

~~~powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$wheels = @('.work/blender', '../../../../desk/materials/studio/.work/blender')
$wheel = $wheels | Where-Object { Test-Path -LiteralPath $_ -PathType Container } | Select-Object -First 1
if ($wheel) { $wheel = (Resolve-Path -LiteralPath $wheel).Path }
$env:PYTHONPATH = (@($PWD.Path, $wheel, $env:PYTHONPATH) | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONUTF8 = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:NOCTURNE_DEVICE = 'CUDA'
$env:NOCTURNE_PYTHON = $python
$env:TEMP = $env:TMP = 'D:/Constellate-render-cache/TideGate/glass/lock9'

& $python -B -u -m scenes.tide_gate.glass.blind9.prepare --create
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.blind9.run
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.blind9.sites
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.blind9.fourth
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.blind9.portable
& $python -B -u -m scenes.tide_gate.glass.blind9.measure
& $python -B -u -m scenes.tide_gate.glass.blind9.seal --seal
~~~

To verify only the public RGB16 files, run the last command without --seal. The existing blind set must never be shuffled a second time for the same judgement.
