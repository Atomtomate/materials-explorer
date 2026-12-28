# Replaying the fitted glass

[Findings](REVIEW.md) · [Blind comparison](review.html?blind) · [Glass data](GLASSES.md) · [Original bench](NOTES.md#reproduce)

Run from the nested Materials Explorer checkout at `desk/materials/studio`. The [series](review/series.json) lists only exposures made by this study. The [receipts](review/receipts.json) identify the exact inputs, file digests, camera, sample count, seed, passes and device for each. The readings use undenoised linear EXRs unless labelled print. Prints are lossless WebP copies of the 8-bit RGB samples read from the AgX PNG.

## Inspect without rendering

From Studio use the interpreter with the matching Blender wheel. Set `NOCTURNE_PYTHON` to its path if it is outside your shell’s Python environment. If the wheel is in a separate checkout, include just its `.work/blender` directory in `PYTHONPATH` as in the [shared setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence). For inspection, the CPU tools need Pillow and NumPy. The browser test uses Studio’s Playwright and local Chrome.

~~~powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:PYTHONUTF8 = 1
$env:OPENBLAS_NUM_THREADS = 1
$cache = 'D:/Constellate-render-cache/TideGate/glass'
$rev = "$cache/r2"
$env:TEMP = $env:TMP = $rev
& $python -B -u -m scenes.tide_gate.glass.probes.check
node scenes/tide_gate/glass/probes/viewer.cjs
& $python -B -u -m scenes.tide_gate.glass.probes.archive --commands
~~~

If the original raw cache is available, check a single pair, then the entire archive. The first call meters the reduced view without the optional frame masks. The second verifies source digests, day groups, stored measurements and every RGB sample in each review plate. Use the original cache and the matching libraries for that exact comparison. Omit `--match` for fresh runs whose pixels and metadata can differ.

~~~powershell
& $python -B -u -m scenes.tide_gate.glass.probes.measure "$rev/shift/day.original.json" "$rev/light/day.finish-ar.json"
& $python -B -u -m scenes.tide_gate.glass.probes.archive $rev --match
~~~

## Fresh comparisons

Use the 5.2.6 LTS wheel. The default frozen host is `D:/Constellate-render-cache/TideGate/joint/hatch-3/code`. The archive compares against `joint/model-3`. The socket test alone loads the original `joint/model-5/code/scenes/tide_gate` parts. Do not mix in a new jewel or sky within the pair. Every CUDA exposure gets a separate turn in the shared GPU queue. The independent catalogue glass and transmission checks form a separate CPU series. Use one worker at a time.

~~~powershell
$rev = Join-Path $cache ('repeat-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force -Path $rev | Out-Null
$env:TEMP = $env:TMP = $rev
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.probes.contact "$rev/contact.json" original plus5 plus10 pick-ar finish-cut trim-clear
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.probes.sockets "$rev/sockets.json" quiet-soft quiet-blue quiet-fine trim-clear
~~~

For just the 35° sightline test and the corresponding daylight comparison, these commands suffice. The daylight records are separate 288 × 288 borders of the frozen camera. `finish-ar` is the trial formulation. `pick-ar` invokes the actual opt-in module. The socket check compares the shell coordinates, face indices, smoothing, shader inputs and graph links between them.

~~~powershell
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.probes.run "$rev/chart" angle.original angle.pick-ar
& $python -B -u -m scenes.tide_gate.glass.probes.measure "$rev/chart/angle.original.json" "$rev/chart/angle.pick-ar.json"
& $python -B -u -m cycles_device -m scenes.tide_gate.glass.probes.run "$rev/day" day.original day.pick-ar
~~~

For a full replay use the commands printed by `probes.archive --commands` in place of the shorter example. The output directories must be fresh. The runner declines to replace any exposure.

### Reading the CPU checks

- In `meter4`, `meterb`, `meterf` and `meterl` replace reflection with straight transmission. The `splitf` control intentionally puts a copy of the medium on the outer window. Compare it with `meterf` before using any glass-grade result. The failed control should show a yellow disc. The three valid media should agree with calculated mean transmission to within 0.00002 in linear units in each window.
- In `grades`, compare `b0 → f0` for the index alone, then `b0 → b` and `f0 → f` for absorption alone. Compare `f → l` for two grades with exactly the same assigned index. `grades2` repeats the small N-BK7 effect on seed 317. The [series](review/series.json) uses the full case names. Rows marked `numbersOnly` keep their measurements and raw file hashes without an additional WebP.
- Earlier scratch folders named `meter` and `calibration` document the slot error and early path termination. Only `meter4` uses the final settings. The failed rear-volume trial in `bench.log` has no image. All three archived rear finishes come from `gentle` and use the surface implementation.

### Numerical spectrum

The three CIE CSVs live in the scratch cache. The [script](probes/spectrum.py) checks their published MD5 values before integration. Copy that directory to `$rev/cie` or obtain the tables directly.

~~~powershell
New-Item -ItemType Directory -Force -Path "$rev/cie" | Out-Null
foreach ($file in 'CIE_xyz_1931_2deg.csv','CIE_std_illum_D65.csv','CIE_std_illum_A_1nm.csv') {
  Invoke-WebRequest -Uri "https://files.cie.co.at/Publications-datasets/$file" -OutFile "$rev/cie/$file"
}
& $python -B -u -m scenes.tide_gate.glass.probes.spectrum "$rev/cie" "$rev/spectra.json"
~~~

**Archive only after review.** Adding `--save` to `probes.archive $rev` replaces the second series in `glass/review/`. Then run `probes.pairs --save` to regenerate the comparison data from the new readings. Neither command replaces the first eight plates. The captions, reports and interpretation require a separate check if results change.
