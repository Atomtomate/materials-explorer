# Reproducing the signal study

[Next experiment for T5](../synthesis/AGENT-GUIDE.md#t5--the-star-shines-but-the-scale-appears-unlit) · [Shared replay setup](../synthesis/AGENT-GUIDE.md#inspect-without-replacing-evidence)

Use the four checks from the nested Studio root. They read the original nine plates and the independently fitted studies without starting Blender.

```powershell
node scenes/tide_gate/signal/verify.cjs
node scenes/tide_gate/signal/globe/verify.cjs
node scenes/tide_gate/signal/size/verify.cjs
node scenes/tide_gate/signal/edge/verify.cjs
```

See [the locked housing replay](globe/REPLAY.md) ∙ [larger crown](size/REPLAY.md) ∙ [passive edge](edge/REPLAY.md) for the later studies. The following recipe reproduces the original bench only. For a new exposure, use the configured Python 3.13 environment. If the Blender wheel lives outside this checkout, include its directory in `PYTHONPATH` first.

Run the commands below from `desk/materials/studio` in the nested Materials Explorer checkout with the [renderer dependencies](../../../composer/RENDERER.md#set-up-a-fresh-working-copy) installed. This uses one queued worker. The example uses the shared scratch drive when present and the system temporary directory otherwise. Each run gets a new destination because the runner can overwrite existing tagged exposures.

```powershell
$python = if ($env:NOCTURNE_PYTHON) { $env:NOCTURNE_PYTHON } else { (Get-Command python).Source }
$paths = @($PWD.Path, (Join-Path $PWD.Path '.work/blender'), $env:PYTHONPATH)
$env:PYTHONPATH = ($paths | Where-Object { $_ }) -join [IO.Path]::PathSeparator
$env:NOCTURNE_PYTHON = $python
$scratch = if (Test-Path -LiteralPath 'D:/Constellate-render-cache') { 'D:/Constellate-render-cache' } else { [IO.Path]::GetTempPath() }
$root = Join-Path $scratch 'TideGate/signal'
$dest = Join-Path $root ('replay-' + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Force "$root/tmp" | Out-Null
$env:TEMP = "$root/tmp"
$env:TMP = $env:TEMP
$env:CUDA_CACHE_PATH = "$root/cuda"
$env:OPTIX_CACHE_PATH = "$root/optix"
$env:BLENDER_USER_RESOURCES = "$root/user"
node workstreams/status.cjs
'{"concepts":{"task":"Translucent star illuminating a gilt and ivory scale, camera bloom"}}' | node composer/cli.cjs catalog -
node composer/cycles.cjs
& $python -B -u -m cycles_device -m scenes.tide_gate.signal.check_build
& $python -B -u -m cycles_device -m scenes.tide_gate.signal.study field control day --width 576 --samples 48 --dest $dest
& $python -B -u -m cycles_device -m scenes.tide_gate.signal.timing --width 576 --samples 24 --dest $dest
node scenes/tide_gate/signal/measure.cjs $dest
# The command below always checks the archived study, even after a scratch replay.
node scenes/tide_gate/signal/verify.cjs
```

[measure.cjs](measure.cjs) reads the scratch EXRs with Studio’s [uncompressed 32-bit reader](../../trial/surfaces.cjs). It checks SHA-256 receipts before computing any mean. Add `--archive` only to replace the study’s WebPs and [measurement ledger](measurements.json). [verify.cjs](verify.cjs) checks the existing report, local source digests, evidence and image dimensions without re-rendering. Regenerate the time plot with `& $python -B -u -m scenes.tide_gate.signal.curves`.

The optional tags `night` and `profile` request a moonlit exposure and an alternative viewpoint. For a second seed, repeat the same study command with tags `control2 field2`, unchanged size and sample count and the same output folder. Standalone `rest pump cut five minute` tags are a separate single-stone view with a moon key. Use a fresh folder for those tests so they stay distinct from the four-cell array.

## Reading the evidence

- The camera keeps the jetty position and direction. A shifted 140 mm sensor window crops the common 32 mm view. Pixel centres start at (0.5, 0.5) from the top left. The upright scale faces −V. Every camera ray through either measuring disc and its one-pixel margin must first strike the ivory face at V = 121 mm. Two other discs must miss the entire assembly. AgX Medium High Contrast at 0 EV, seed 171, fixed samples, no adaptive sampling, no clamping. The photos use CPU denoising. Linear means come from noisy Combined before the denoiser.
- At dawn the key points toward azimuth 25°, elevation 8.2°, energy 4.8, full angle 0.65°, RGB (1, .68, .385). The uniform fill is (.17, .30, .56). A first trial showed .05 grey on the raw sky because the default World shader ignored a viewport property. It also exposed light leaking from inward-facing facets. That trial was excluded. The current bench sets the Background socket and tests it in two regions. The jewel uses the face orientation to gate emission independently of Cycles’ sampling choice.
- Day is a separate appearance check with the switch deliberately enabled, key at 132° and 52°, energy 5.2, RGB (1, .95, .855), sky (.36, .51, .84). Use only the dawn pair for subtraction. The protective glass, brass collars, sky texture, sea, mist, other lamps and lens effects are absent in the source-light comparison.
- For timing, four copies occupy 780 mm cells separated by black absorbing partitions. One orthographic exposure holds viewing sky, scale, camera direction and optics fixed. The dark lower facets never emit. The upper quadrants receive an external binary excitation pattern. The cells represent the same history at different times. The user-facing field component never stores charge. [clock_measure.cjs](clock_measure.cjs) sums scene-linear blue in the Emit pass within 140 mm of each centre, excluding two pixels either side of the axes. Divide each sum by its own pumped value. The separately recorded Combined reading uses a 12 mm radius disc at U = −174 mm. Only the printed crops are denoised.
- Camera bloom is generated by two branches of the same clean field image. Both use Blender’s Bloom at High quality, size .56 and threshold 1.65. The two filenames refer to the **apparent** extent. Only strength changes. Count clean-sky pixels within 0.0001 of all three raw sky values whose weighted display code increases by at least 5 on a 0–255 scale. Weights are (.2126, .7152, .0722). This is a visibility convention for the print. It is not a physical photometer or a calibrated eye response.
