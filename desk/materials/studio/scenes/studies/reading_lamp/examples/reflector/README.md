# The turned shade

[Open the offline comparison](index.html) · [Recipe](AGENT-GUIDE.md) · [Experiment record](INVESTIGATION.md) · [Second fitting](../../fitting.html) · [Room objects](../../../../inventory/index.html#item=reading-lamp&card=1)

A repeated window made the brass look stretched. Follow one reflection around a ring before changing the shader. On this lamp, the surface normal reversed repeatedly even on a dense mesh. A continuous draw and shorter strokes restored a broad sweep of light. The original drawing and [second fitting](../fitting/REVIEW.md) remain available as separate examples.

| Inspection | Start here | Look for |
| --- | --- | --- |
| Full room | [Dawn](index.html#test=result&time=dawn&view=reading&cut=88) · [Midnight](index.html#test=result&time=night&view=reading&cut=88) | Outline, brightness and the strip of blue |
| 2× desk | [Dawn](index.html#test=result&time=dawn&view=whole&cut=50) · [Midnight](index.html#test=result&time=night&view=whole&cut=50) | Difference at 240 px, including the loss of halo |
| 6× head | [Path depth](index.html#test=depth&time=dawn&view=part&cut=50) · [Density](index.html#test=mesh&time=dawn&view=part&cut=50) · [Trade one die for another](index.html#test=die&time=dawn&view=part&cut=50) | Same eye, light and finish for the two dies |
| 18× brass | [Dawn](index.html#test=result&time=dawn&view=flare&cut=50) · [Midnight](index.html#test=result&time=night&view=flare&cut=50) | Silhouette, circular cutting and diagonal finishing |
| 18× glass | [Off](index.html#test=result&time=dawn&view=bulb&cut=78) · [On](index.html#test=result&time=night&view=bulb&cut=78) | The keeper, guard and the lit gradient |
| Below | [Unlit head](index.html#test=result&time=dawn&view=under&cut=50) | Shadow between rolls and the ring bearing on the glass |
| Overhead | [Brass comparison](index.html#test=above&time=night&view=beam&cut=50) · [Midnight off](evidence/atlas-dark-beam-dressed.webp) · [Midnight on](evidence/atlas-night-beam-dressed.webp) | The same broad reflection and different illumination on the book |

For the exact default, controls, loaded modules and checksums read the [assembly note](REVIEW.md).

## Setup

Run from `desk/materials/studio` in the standalone checkout. Use a Python environment with Blender as `bpy`, NumPy and Pillow. Use the existing Studio Node dependencies for the WebP and browser checks. The archived runs used Blender 5.2.6 LTS, the shared device launcher and a single CUDA device. No machine preference changes are needed.

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:PYTHONPATH = "$((Get-Location).Path);$env:PYTHONPATH"
$dir = 'scenes/studies/reading_lamp/examples/reflector'
$module = 'scenes.studies.reading_lamp.examples.reflector'
```

## Inspect without rendering

The following read checked-in evidence or evaluate a new lamp entirely in memory. `--saved` reads compressed WebPs, so these numbers need not equal measurements on the original PNGs.

```powershell
node "$dir/brass.cjs" --saved --sizes dawn-part-opal deep-dawn-part-opal
node "$dir/brass.cjs" --saved --sizes night-part-opal deep-night-part-opal
python -B -m "$module.parts.mapping"
python -B -m "$module.parts.outercheck" metric plain sateen
python -B -m "$module.parts.check"
```

## Make fresh native exposures

These commands create new material under `.work/study-reading_lamp/reflector/`. Use a different alphanumeric tag on each repetition. The study refuses to overwrite a PNG or its JSON record. Run each matched series on one backend. The shared launcher queues GPU exposures. Inspect the `CYCLES_DEVICE` entry and require the same backend throughout the series. Use the regular Studio device selection, or choose CUDA in this shell if the workstation supports it.

```powershell
python -B -u -m cycles_device -m "$module.parts.exposure" --threads 3 --samples 28 --tag audit dawn:part:opal night:part:opal
python -B -u -m cycles_device -m "$module.parts.exposure" --threads 3 --samples 28 --tag auditdeep --deep dawn:part:opal night:part:opal
python -B -u -m cycles_device -m "$module.parts.render" --threads 3 --samples 28 --tag audit dawn:part:dense dawn:part:metric
node "$dir/brass.cjs" --sizes audit-dawn-part-opal auditdeep-dawn-part-opal audit-dawn-part-dense audit-dawn-part-metric
python -B -m "$module.parts.meter" audit-night-part-opal auditdeep-night-part-opal --series source,profile
```

The ray meter reads ordinary display luma from the native PNGs. The optional linear meter records separate full-float passes and must be requested before rendering. Neither path changes camera exposure.

## Recalculate numerical traces

These commands write to scratch only. They are separate from any release packaging.

```powershell
python -B -m "$module.parts.azimuth"
python -B -m "$module.parts.section" fitting cutdisk
```

## Repeat a material isolation

Read the saved dawn comparisons at native and phone sizes. These commands do not call Blender. The brightness numbers from the compressed images may move slightly. The exterior comparison that isolates geometry most directly is `dense` versus `plain`. The pair `plain` versus `cut` isolates the entire finish at that same density.

```powershell
node "$dir/source.cjs"
node "$dir/brass.cjs" --saved --sizes dawn-part-dense dawn-part-plain dawn-part-cut
node "$dir/grain.cjs" --saved dawn-part-opal dawn-part-plain dawn-part-cut
node "$dir/readings.cjs" --all night-part-revised night-part-opal night-part-cutdisk
node "$dir/limb.cjs" --sizes --saved dawn-part-cutdisk dawn-part-faircovehand
node "$dir/bend.cjs"
```

`parts.check` tests the first two-sheet optical prototype. The independent wrapper `verify --trial` builds a named later trial, including the optical axis and contact checks. None of the following commands starts a render. The last two write fresh numerical data into scratch.

```powershell
python -B -m "$module.verify" --trial arcgold
python -B -m "$module.verify" --trial arcgold --census
python -B -m "$module.parts.aperture"
python -B -m "$module.parts.sheet" arc roll draw
python -B -m "$module.parts.guard" arcguard arcgold arcgoldtaps
python -B -m "$module.parts.spots" fitting opal arcguard
python -B -m "$module.parts.bend" cut faircovehand arcguard
```

Fresh exposures of the successive dies use different frozen source groups. The following example makes new PNGs and metadata in scratch. Use the same backend throughout and check `CYCLES_DEVICE`. Substitute a fresh tag for `surface` on a second run. `--linear` retains the noisy, denoised and post-glare EXRs as well as display readings.

```powershell
python -B -u -m cycles_device -m "$module.parts.render" --samples 28 --threads 3 --tag surface dawn:part:dense dawn:part:plain dawn:part:sateen dawn:part:cut dawn:part:lapped dawn:part:flute
python -B -u -m cycles_device -m "$module.parts.proof" --samples 28 --threads 3 --tag surface dawn:part:faircovehand night:part:faircovehand
python -B -u -m cycles_device -m "$module.parts.plate" --samples 28 --threads 3 --tag surface --linear dawn:part:arcguard dawn:part:arcgold
node "$dir/readings.cjs" --png --all surface-dawn-part-arcguard surface-dawn-part-arcgold
node "$dir/grain.cjs" surface-dawn-part-arcguard surface-dawn-part-arcgold
```

## Evaluate the continuous shoulder

The following three checks rebuild the lamp in memory. The fourth one saves fresh intermediate points in scratch. The last reads those points. It does not publish them.

```powershell
python -B -m "$module.verify" --trial broadgold
python -B -m "$module.parts.gauge_press" broad
python -B -m "$module.parts.closeup" broadgold roundrubopal
python -B -m "$module.parts.bow" arcgold broadgold roundgold
node "$dir/track.cjs" --inspect arcgold broadgold roundgold
```

For fresh native images of exactly these two geometries, including their separate optical passes, use the following. Both lamps use the same material graph and projecting guard. Use a new value for `$tag` every time.

```powershell
$tag = 'convex'
python -B -u -m cycles_device -m "$module.parts.cast" --samples 28 --threads 3 --tag $tag --linear dawn:part:arcgold dawn:part:broadgold
python -B -m "$module.parts.sensor" --images "$tag-dawn-part-arcgold" "$tag-dawn-part-broadgold"
node "$dir/signal.cjs" --inspect "$tag-dawn-part-arcgold" "$tag-dawn-part-broadgold"
```

`sensor` uses Studio's existing EXR preview code. It transforms sidecar passes into sRGB under the original AgX view with no second bloom. Its PNGs remain in scratch. `node "$dir/signal.cjs"` without arguments reads only the saved crop records.

## Test the finishing passes

Read the two earlier saved images without calling the renderer. The last line uses Blender to evaluate the convex blank in memory and reads the saved WebPs. The optional size proof writes temporary montages to scratch only.

```powershell
node "$dir/score.cjs" --saved dawn-part-broadgold dawn-part-pearlwipe
node "$dir/limb.cjs" --sizes --saved dawn-part-broadgold dawn-part-pearlwipe
node "$dir/sizes.cjs" --write dawn-part-revised dawn-part-pearlwipe
python -B -m "$module.parts.grainfield"
python -B -m "$module.lay" --saved dawn-part-broadgold dawn-part-pearlwipe
```

Make a fresh controlled series under a new tag. The first pair changes only the diffuser. The next comparison changes a single handling mark, then four polishing fields. Both render modules use the same camera and material controls on their common variants. Check all the device lines. The last three commands use the original PNGs in scratch, including the angular and contrast tests.

```powershell
$tag = 'pad'
python -B -u -m cycles_device -m "$module.parts.record" --threads 3 --samples 28 --tag $tag dawn:part:broadgold dawn:part:pearl dawn:part:pearlwipe
python -B -u -m cycles_device -m "$module.parts.inspect_pass" --threads 3 --samples 28 --tag $tag dawn:part:dressed
node "$dir/limb.cjs" --sizes "$tag-dawn-part-broadgold" "$tag-dawn-part-pearl"
node "$dir/score.cjs" "$tag-dawn-part-pearl" "$tag-dawn-part-pearlwipe"
python -B -m "$module.lay" "$tag-dawn-part-pearlwipe" "$tag-dawn-part-dressed"
```

## Rebuild the selected lamp in memory

Import `scenes.studies.reading_lamp.examples.reflector.study`. Use `study.build(m)` before the ordinary room lighting call. Pass just the overrides needed. Details of the controls and a list of the loaded modules are in the [assembly note](REVIEW.md).

These checks need the full Studio checkout. Each invocation starts a new process. They create no exposures. The census includes both converted curves. The room comparison assembles the lamp before lighting, separately repeats the experimental build order and checks the evaluated parts, slot inputs, optical controls, camera and centre ray. It uses real room data, so it takes longer than the small in-memory tests.

```powershell
python -B -m "$module.verify"
python -B -m "$module.verify" --census
python -B -m "$module.verify" --matrix
python -B -m "$module.verify" --shape dome
python -B -m "$module.verify" --shape cone
python -B -m "$module.hostcheck" dawn night
python -B -m "$module.hostcheck" raised atlas lowered dark
```

Read the saved default source record with `node "$dir/assembly.cjs"`. To compare it to a fresh import, capture the JSON in scratch. Use a new name for each log. The render input groups from `source.cjs` list the files present during the individual trials. The import record adds the final entry module, as well as both earlier lamp builders.

```powershell
$work = '.work/study-reading_lamp/reflector'
New-Item -ItemType Directory -Force -Path $work | Out-Null
$receipt = "$work/import-$([guid]::NewGuid().ToString('N')).json"
python -B -m "$module.verify" --sources > $receipt
node "$dir/assembly.cjs" --compare $receipt
```

## Reproduce the selected camera comparisons

Dressed is the crossed polish on the convex brass with the flashed cover. Use only one of these jobs at a time through the standard queued launcher. The first command checks the fixture in memory. All following commands in this group render fresh frames under a unique tag. A pre-existing PNG or JSON with the same name stops that job. The original 6×, 2× and 18× bulb controls come from the [previous fitting](../fitting/REVIEW.md). Their saved stems end in `revised`. The shoulder macro, room, under-view and power controls use `fitting` in this example. The extra EXR outputs enable quantitative checks and require space in scratch.

```powershell
$tag = 'eye' + [guid]::NewGuid().ToString('N').Substring(0,8)
$final = "$module.parts.inspect_pass"
python -B -u -m "$final" --check dawn:part:dressed night:part:dressed
python -B -u -m cycles_device -m scenes.studies.reading_lamp.examples.fitting.render --threads 3 --tag $tag --samples 28 dawn:part:revised night:part:revised dawn:whole:revised night:whole:revised dawn:bulb:revised night:bulb:revised
python -B -u -m cycles_device -m "$final" --threads 3 --tag $tag --samples 28 dawn:part:dressed night:part:dressed
python -B -u -m cycles_device -m "$module.parts.cast" --threads 3 --tag $tag --samples 56 --linear dawn:flare:fitting night:flare:fitting
python -B -u -m cycles_device -m "$final" --threads 3 --tag $tag --samples 56 --linear dawn:flare:dressed night:flare:dressed
python -B -u -m cycles_device -m "$final" --threads 3 --tag $tag --samples 28 --linear dawn:whole:dressed night:whole:dressed dawn:bulb:dressed night:bulb:dressed
python -B -u -m cycles_device -m "$final" --threads 3 --tag $tag --samples 28 dawn:reading:fitting dawn:reading:dressed night:reading:fitting night:reading:dressed
python -B -u -m cycles_device -m "$final" --threads 3 --tag $tag --width 1120 --samples 28 dawn:under:fitting dawn:under:dressed
```

The following read the two newly rendered head exposures and write only temporary size comparisons and view-transformed sidecars in scratch. Use `--png` to select native PNGs for `sizes.cjs` or `readings.cjs`. The `signal.cjs --inspect` command reports its measurements without writing WebPs.

```powershell
node "$dir/sizes.cjs" --png --write "$tag-dawn-part-revised" "$tag-dawn-part-dressed"
node "$dir/readings.cjs" --png --all "$tag-night-part-revised" "$tag-night-part-dressed"
python -B -m "$module.parts.sensor" --images "$tag-dawn-flare-fitting" "$tag-dawn-flare-dressed"
node "$dir/signal.cjs" --inspect "$tag-dawn-flare-fitting" "$tag-dawn-flare-dressed"
```

## Rerender the atlas test

Use the same `$tag` from the fresh run or create a new one. The scope of the switch here is the reading light alone. Lamp angle and comparison camera are independent of its power. The three samples are centred on the printed page where a ray from the panel lands at each stop and in the neutral position. The panel and the visible lamp are recorded as separate light groups in these exposures. The [saved page comparison](index.html#beam) has all three angles and both power states. At 0° it also offers the earlier fitting. These are linear camera readings, with no lux calibration.

```powershell
python -B -u -m cycles_device -m "$final" --threads 3 --tag "$tag-atlas" --angle 0 --samples 32 night:beam:dressed dark:beam:dressed night:beam:fitting dark:beam:fitting
python -B -u -m cycles_device -m "$final" --threads 3 --tag "$tag-raised" --angle -12 --samples 32 night:beam:dressed dark:beam:dressed
python -B -u -m cycles_device -m "$final" --threads 3 --tag "$tag-lowered" --angle 12 --samples 32 night:beam:dressed dark:beam:dressed
python -B -m "$module.parts.meter" --linear --series paper1,paper2,paper3 "$tag-atlas-night-beam-dressed" "$tag-atlas-dark-beam-dressed"
```

## Check the archived series without replacing anything

Run the setup once in the current shell. The commands in this section work without scratch master renders. The first group reads the compact records under `evidence` and, for the reused controls, the earlier WebPs in `../../evidence/fitting`. The source checks recompute hashes. The measurements of the original PNGs are retained separately from values recomputed on the compressed copy.

```powershell
$checks = 'source','assembly','pack','geometry','traces','bend','track','signal','passes','paper','scales'
foreach ($name in $checks) {
    node "$dir/$name.cjs"
    if ($LASTEXITCODE) { throw "Failed $name" }
}
node "$dir/sizes.cjs"
node "$dir/flecks.cjs" --saved
node "$dir/check.cjs"
```

`scales.cjs` compares the saved native measurements with fresh readings on the WebPs after the same resizing. `sizes.cjs` by itself measures just the WebPs. For the actual registered image pairs open [the viewer](index.html), select the desired camera, choose **Full frame**, set a width and use **V** outside the size menu to switch plates. The zoom select sets the image width in CSS pixels. A high-density screen may use several physical pixels for each. The browser check uses an offline context. Its optional `--screenshots` flag writes page captures into scratch. A successful check alone cannot certify the appearance of a changed renderer.

## Compare a fresh set without publishing it

Use the tag from [the camera series](#reproduce-the-selected-camera-comparisons) immediately after those renders. These commands read the newly rendered PNGs using each native camera. Each pair shares the same light and camera. At 2×, 6× and 18×, the size check counts each channel at 255 and luma at 254 or above in native glass patches before scaling. The last command reports linear reflected radiance in the new lamp's 2× view only. Its earlier control has no retained EXR.

```powershell
node "$dir/sizes.cjs" --png "$tag-dawn-whole-revised" "$tag-dawn-whole-dressed"
node "$dir/sizes.cjs" --png "$tag-night-bulb-revised" "$tag-night-bulb-dressed"
python -B -m "$module.parts.meter" --series source,centre,oldliner "$tag-night-bulb-revised" "$tag-night-bulb-dressed"
python -B -m "$module.parts.meter" --linear --series paper1,paper2,paper3,paper4,halo6,halo42 "$tag-night-whole-dressed"
```

## Create release files only when packaging a separate study

**These commands can write new files in the study.** Skip this section for measurement, review or a fresh render. The packaging tools expect the curated, untagged historical stems in `data.js`, original camera JSON records, the earlier fitting controls, the scratch records of the traces and a compatible encoder. They refuse a different result under an existing name. New tagged experiments stay in scratch. The commands are included for a maintainer assembling a separate copy from those original records.

The section and ray scripts use numerical data from `parts.section fitting dressed`, `parts.azimuth`, `parts.window opal dense smooth plain reed`, `parts.bend cut faircovehand arcguard` and `parts.bow arcgold broadgold` in scratch. The pass scripts need the original EXRs processed with `parts.sensor --images` for all five named poses. The receipt is the output of `verify --sources` in [the assembly check](#rebuild-the-selected-lamp-in-memory).

```powershell
node "$dir/assembly.cjs" --publish $receipt
node "$dir/geometry.cjs" --rays
node "$dir/geometry.cjs" --sections dressed
node "$dir/traces.cjs" --publish
node "$dir/bend.cjs" --publish
node "$dir/track.cjs" --publish arcgold broadgold
node "$dir/signal.cjs" --publish dawn-part-arcgold dawn-flare-fitting night-flare-fitting dawn-flare-dressed night-flare-dressed
node "$dir/passes.cjs" --publish
```

The following create missing WebPs, the atlas result, registered exposure records and the scale table. Use the exact curated input names. With no names, `--draft` would include every raw JSON in scratch, including unrelated test tags. The first two commands below read only the named set into the new publication. The actual encoding is in the second command. `--audit` compares those images against the original PNGs and requires an existing WebP for every entry.

```powershell
$names = node -e "const p=require('./'+process.argv[1]+'/data.js').pairs; console.log([...new Set(p.flatMap(([a,b])=>[a,b]))].join('\n'))" $dir
node "$dir/pack.cjs" --draft $names
node "$dir/pack.cjs" --audit
node "$dir/paper.cjs" --publish dressed
node "$dir/pack.cjs" --publish
node "$dir/scales.cjs" --publish
```

Finish with [the read-only checks](#check-the-archived-series-without-replacing-anything). The public viewer loads only local files. The EXRs, native PNGs, regenerated width comparisons, browser captures and working logs remain outside the distributable study.

## Compare the two independent fitting captures

These checks use the six overhead images from the second fitting as an independent control. The first requires both archived studies, including the second fitting's full measurement record. The second requires the original PNGs and JSON records in scratch. Neither command changes files. Both verify the physical hits, projection, sampler, fixture and lamp pose before measuring. Only the original PNG comparison is suitable for the single-code rendering differences reported in [the transfer test](INVESTIGATION.md#does-the-measuring-apparatus-change-the-image).

```powershell
node "$dir/transfer.cjs"
node "$dir/transfer.cjs" --png
```
