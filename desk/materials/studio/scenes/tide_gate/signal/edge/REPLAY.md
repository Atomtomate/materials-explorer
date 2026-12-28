# Passive edge on the ninth fitting

The [earlier size comparison](../size/README.md) fixes the stone, coordinates and outward budget. At harbour width a point can still merge with the surrounding glass. Both later assemblies put a quiet stone face between the tips. The ninth also uses an octagon of returning facets on the glass. This is a separate experiment using only that ninth fixture.

## Before the trial

In the coordinator’s original 1024 px day print, 423 of the 490 horizontal or vertical edges around the silhouette meet the material named Girdle. The 490 crossings involve 354 different inside pixel centres. The median distance across the edge in 8-bit RGB is 31.6. There are 86 crossings with distance below 15. The west and southwest sectors have medians of 26.3 and 24.7. That made the existing bevel a good place for a single change.

Compare three **passive** linear base colours on this same bevel. The other five materials, all cut geometry, transmission weights, roughness, emission colours, directional gating and radiance per area remain fixed.

| Trial | Red | Green | Blue |
| --- | ---: | ---: | ---: |
| Standard Kite | .420 | .840 | 1.000 |
| Cobalt | .001 | .014 | .210 |
| Pale | .950 | .988 | 1.000 |

The decision favours a stronger median RGB edge and fewer weak crossings, repeated in a second seed and at reduced size. Inspect the eight sectors, the outer portions, the light/dark polarity and the actual print. Keep any selected tint fixed across daylight, dawn and night. Confirm blue from the Star light group at the same two marks. A global colour boost, extra radiance or a screen outline would defeat the test.

## Reading the numbers

The camera is the original 1024 × 576 inlet, 32 mm on a 36 mm horizontal gate at 0 EV. The crop uses columns 128–319 and rows 108–269. It retains the full parent sensor. Trace the same visible cut and all four interfaces affecting the background with the original glass shader in Cycles. The separate first-hit geometry check refracts through the front two surfaces. The stone and bevel index lists must match the earlier version. Recheck the two physical masks, including 303 original indices at twice the frame width and 70 in the native print. Use centre rays for registration. The rendered pixel integrates a filtered neighbourhood.

[measure.cjs](measure.cjs) reads the actual AgX Medium High Contrast images as 8-bit sRGB. For each pixel centre on the stone, use the four axial neighbours that fall outside the silhouette. Record the Euclidean RGB distance, signed B − R difference and absolute luma difference using (.2126, .7152, .0722). Weak crossings have RGB distance under 15. Also test 10 and 20. These are display statistics. They carry no assertion about a universal threshold for human perception.

The tip subset starts at 30 px radius in the axial sectors and 25 px on the diagonals. Sectors are nearest compass bearings about (228.775, 187.93) in parent coordinates, from east counterclockwise. For the two smaller sizes average the display codes over 2 × 2 and 4 × 4 blocks aligned to the parent. A block counts as inside if at least half the geometric samples are inside. Recompute the crossing list after reduction. The counts at 1024, 512 and 256 px are 490, 236 and 104.

The separate light measurements use the nine undenoised full-float scene-linear groups. Their sum must agree with the Combined reading at each site. A second check reads every RGB value of every artificial light group in each daylight crop. [The runner](run.py) also tests the public builder with the star switch deliberately enabled during the day. The full-frame receipts and SHA-256 digests in [lock.json](lock.json) identify the exact 70-file code revision and device helper. The first draw in each mood is compared with the coordinator’s full exposure. A cropped denoiser can produce small print differences.

### Additional checks after the first prints

The first seed showed a stronger pale edge at half size. I added a Pale repeat at seed 7643 and retained all three finishes in the dawn and night rows. The model-9 assembly was reopened once for that last Pale daylight exposure. Its six switch checks produced the same file hash as the first day batch.

To see how strongly the choice of colour coordinates matters, I also computed **ΔEOK** on those same pairs. First average the display codes over a block, then decode sRGB using the transfer curve from [CSS Color 4](https://www.w3.org/TR/css-color-4/). [colour.cjs](colour.cjs) uses [Ottosson’s linear-sRGB matrices](https://bottosson.github.io/posts/oklab/) and cube roots to get Oklab. Take Euclidean distance as specified in CSS Color 4 §20.3. Also record |ΔL| and the distance in the a,b plane separately. Their medians need not combine to the median total distance. These are differences between neighbouring colours. They do not model spatial vision, viewing distance, display luminance or a human threshold.

To test sensitivity to the sampling grid, repeat the daylight edge test over four possible integer origins of the 2 × 2 blocks and sixteen origins of the 4 × 4 blocks. The geometric mask moves to the same grid as the colour averages. The crossing count can change. Dividing the weak count by that trial’s own total makes comparisons possible. These origins reuse one image each, so they are not independent renders.

## Replay

From the nested Studio root, follow the [size study environment setup](../size/REPLAY.md) through the device check. Use a fresh replay directory. The checks do not need a full harbour render.

```powershell
$fixture9 = Join-Path $joint 'model-9'
$dest9 = Join-Path $root 'edge'
$tools9 = 'scenes/tide_gate/signal/edge'
$cmd = @('-B','-u','-m','cycles_device','-m','scenes.tide_gate.signal.edge.run','--root',$fixture9,'--geom',"$root/geometry",'--dest',$dest9)
& $python @cmd day base cobalt pale base2 cobalt2 pale2
& $python @cmd dawn base cobalt pale
& $python @cmd night base cobalt pale
& $python -B -u -m cycles_device -m scenes.tide_gate.signal.edge.check --dest $dest9
node "$tools9/measure.cjs" $dest9 "$root/geometry" $fixture9
node "$tools9/verify.cjs" --work $dest9
& $python -B -u -m scenes.tide_gate.signal.edge.figures --root $dest9
node "$tools9/verify.cjs"
```

The archive is under `D:/Constellate-render-cache/TideGate/signal/globe-9`. The active variants share one assembly within each mood. The extra Pale daylight repeat reassembled the locked fixture. Each exposure uses the shared device queue. The original renders, EXRs and temporary data stay outside the project. Use `--archive` only for an intentional refresh of the compact evidence and review its manifest separately. The portable check decodes the plates and recomputes every display statistic.
