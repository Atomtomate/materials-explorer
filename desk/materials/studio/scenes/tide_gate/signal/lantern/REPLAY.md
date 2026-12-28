# Replay the centre experiment

Use the same nested Studio root and the [size environment](../size/REPLAY.md) through the device check. The replay needs the earlier size geometry and [edge windows](../edge/REPLAY.md) on the same machine. The frozen fixtures under `$joint` are read only. The original measurements live outside this checkout under `D:/Constellate-render-cache/TideGate/signal/lantern-9`. Use a fresh replay directory.

## Before the first image

These are the fixed comparisons. The older assembly renders use the unmodified model-9 input and its actual device setup. Match the baseline against the coordinator’s own full print. Leave all nine groups in the files. Do not mix the later model-10 readings into a matched pair.

1. Reproduce the coordinator’s raw maximum and 99th percentile in both **original** full frames. Sample the Star group inside radius 47 around (229, 187). Use Pilot within radius 23 around (118, 400). The two groups overlap in space and are different optical sources.
2. Locate the front tip at V = −48 mm through both glass interfaces. Independently predict its position with [two smooth spheres](cone.cjs). Retain the five by five square centred on the pixel containing the tip for a two by two bright block test. A single bright sample is insufficient.
3. Keep the existing Kite as a reference. Compare the subdivided **plain** stone with that same emission, the **soft** 8 mm uniform centre and the **pin** 5 mm centre plus blue skirt. Soft and Pin put the same total emission in the cap and use the same four ribs. The set of faces stays fixed across those three controls. Use one fixed passive bevel colour in that series.
4. Use matched night seeds 1827 and 7643, one physical Star-off window at native size, and a separate two-seed set at the 303 marks. Check the centre contrast and cluster of high samples, the reduced prints, the outer edge, the printed scale and the glass windows. Check daylight explicitly.

## Commands

```powershell
$focus = Join-Path $root 'lantern'
$builder = 'scenes.tide_gate.signal.lantern.run'
$tools = 'scenes/tide_gate/signal/lantern'
$fixture9 = Join-Path $joint 'model-9'
$dest9 = Join-Path $root 'edge'
$series = @('-B','-u','-m','cycles_device','-m',$builder,'--root',$fixture9,'--geom',"$root/geometry",'--dest',$focus)
$series += @('--bevel','cobalt')
'{"concepts":{"task":"A white pin and cyan facets in a tiny night compass with legible marks"}}' | node composer/cli.cjs catalog -
node "$tools/cone.cjs"
& $python @series night --audit
& $python -B -u -m scenes.tide_gate.signal.lantern.direct --dest $focus
& $python @series night plain soft pin plain2 pin2
& $python -B -u -m cycles_device -m scenes.tide_gate.signal.lantern.trial night --root $fixture9 --geom "$root/geometry" --dest $focus
& $python @series night pin --off
& $python @series day pin
& $python @series dawn pin
& $python @series night plain pin plain2 pin2 --marks
& $python @series night pin pin2 --off --marks
& $python @series night soft2
& $python @series dawn soft
& $python @series night soft soft2 --marks
& $python -B -u -m cycles_device -m scenes.tide_gate.signal.lantern.section pin soft --root $fixture9 --geom "$root/geometry" --dest $focus
node "$tools/measure.cjs" $focus $dest9 $joint
node "$tools/section.cjs" $focus
node "$tools/verify.cjs" --work $focus
& $python -B -u -m scenes.tide_gate.signal.lantern.figures --root $focus --edge $dest9
node "$tools/verify.cjs"
```

The audit opens the frozen scene, checks the assembly hashes, verifies the topology and ray paths, then tests the builder in nine clean scenes. It never renders. The [direct calculation](direct.py) repeats the audited patterns using only the five interior objects. Reuse the [equal-area triangle integration](../size/routes.py) before the camera-facing glass. For each of the two matte centre points, test 1,600 and 6,400 small triangles per source triangle against the opaque first hit of the stone, clamps, poles and inlay. A blocked or back-facing patch contributes zero to this direct term. The transmitted, reflected and indirect contributions remain in the full render.

The actual exposures use the same device helper and queue as the other trials. Reordering the named cases within a single mood only changes how long they wait. Each case restores the original emission before making its own change. The independent physical switch is applied during assembly, before the faces are subdivided. An existing recorded exposure is protected from overwrite. The audit is independent of the later images.

The [extra night trial](trial.py) uses the [Facets alternative](facets.py) at seed 1827. It transfers half the output of the blue skirt, four short rays, four spines and remaining Frost surfaces to the wider Ice facets, separately in each channel. Its central pin and reverse table are unchanged. The direct calculation records this alternative’s budget and runs three independent off checks. That calculation must precede the extra trial. It uses no Blender renderer.

The second Soft night, Soft dawn and both Soft mark windows follow the first picture review. Pin and Soft share the same off exposures and daylight. Neither changes any passive input. The [small follow-up](section.py) uses two 84 × 84 night crops at 4096 × 2304. They register to the 21 × 21 native window from (219, 176) inclusive to (240, 197) exclusive. Each sensor axis is sampled four times more finely, at 40 samples per pixel and seed 1827. A separate 12 × 12 grid of geometric first hits per native pixel checks the positions of the dark planes and the luminous strip. The [reader](section.cjs) uses unfiltered Star EXRs before display for its 4 × 4 box means. A second calculation averages printed codes separately. The finer grid changes the footprint of filtering and denoising. Those values check continuity and cannot reproduce the native filter exactly.

The [reader](measure.cjs) verifies hashes and recomputes all raw statistics from uncompressed float EXRs. Use the same command with `--archive` only for an intentional refresh of local evidence. The [portable check](verify.cjs) needs neither that cache nor Blender. It checks hashes, geometry, switches, energy, source separation and samples. It decodes the plates and recomputes all reported display statistics. Run the figure command with `--archive` and `node "$tools/sheet.cjs" --archive` only when intentionally refreshing the packed figures and contact sheet. The [contact sheet](sheet.cjs) contains nine unscaled native windows verified byte for byte against the decoded plates. Raw extrema require the original EXRs to remeasure. The [figure script](figures.py) reads printed pixels and measured values only.

## Gates and interpretation

The native crop is (128, 108) to (320, 270), right and bottom exclusive, in the unshifted 1024 × 576 parent gate. The separate 2048 × 1152 receiver experiment uses (294, 342) to (402, 414). Both have the same camera and pixel aspect. The 108 × 72 meter window covers the original two physical masks. Register them using smooth geometric rays through the evaluated camera-facing shell. Keep 153 + 150 samples at that resolution and 32 + 38 at native resolution. Recheck every index. A filtered pixel receives overlapping paths even where the centre ray is unambiguous.

For light, use scene-linear RGB and Y = .2126 R + .7152 G + .0722 B. Read the nine undenoised light groups and check their sum against Combined for **every** pixel. Divide the absolute residual by max(1, |Combined|) per channel and require a maximum below .00001. Use the matched off exposure to measure the change in all paths. Measure the Star contribution independently within each on render. Residual differences include sampling noise.

The separate print statistics use the same weights on 8-bit sRGB display codes after the frozen scene’s ordinary denoiser and AgX Medium High Contrast. Use 2 × 2 and 4 × 4 box means of those codes on the parent grid for the reduced estimates. For each size, report the block containing the projected tip, the mean of the three by three neighbourhood there, and the 6–12 native pixel surround. Count near-neutral whites where every channel is at least 220 and the largest minus the smallest is at most 25. Count pale samples at minimum 210. The central counts use radius 6 in native pixels. These thresholds describe the prints only. Repeat the apex vs surround comparison over all four integer origins of the 2 × 2 averaging grid and all sixteen at 4 × 4. They are sampling sensitivity checks on the same print. No new camera is used.

For the native contrast test, subtract the mean in a 3–7 px annulus around the projected tip from the fixed 3 × 3 centre mean. Record the brightest contiguous 2 × 2 mean wholly within the fixed 5 × 5 neighbourhood. For the scale use the median absolute luma change across each axial ornament to plain ivory neighbour pair. Keep the [edge study’s silhouette](../edge/REPLAY.md) and its axial neighbours for the tip and full edge scores. Use the quantile at sorted index floor((n − 1) × p).

For each raw aperture, take the component at or above half its absolute maximum that contains the peak, with only horizontal and vertical neighbours connected. Measure the continuous width along the row and column through the peak. Interpolate the first crossing of that level between adjacent sample centres on each side. No background is subtracted. This describes the combined source, geometry, optics and sampling. It does not measure a point spread function.

To check separation of the luminous ribs, take all 10 centre rays on the short wedges and 33 on the long spines. For each, determine the nearer compass axis around the projected apex. Subtract the mean of the two immediate neighbours perpendicular to that axis. Both neighbours fall on the stone in all 43 cases. Also count sites brighter than both neighbours. Report the same test for raw Star Y and printed luma, for these masks on the controls as well as on Pin. This is a fixed-view sampling check. The north, east, south and west arms contribute 18, 16, 6 and 3 points respectively.

The [registration code](run.py) records separate first hits on the facets, frame, scale and clear cavity. To sample the neighbouring glass, start with rays through the front wall whose next hit is the rear glass. Remove every centre with any different hit in its 5 × 5 neighbourhood. Use the remaining openings between the points inside radius 46 around (229, 187) and the separate band at radii 50–75. Report mean, p99 and maximum Star Y for both. They contain reflected and transmitted paths seen through the shell, including the distant background. This screen-space measure cannot isolate a single interface’s reflectance or direct irradiance.
