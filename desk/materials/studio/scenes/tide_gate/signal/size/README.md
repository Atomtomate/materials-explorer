# A larger compass for the working harbour

[Opt-in builder](../kite.py) · [Measured windows](readings.json) · [Two seeds](repeat.json) · [Physical paths](routes.json) · [Full harbour checks](harbour.json) · [Replay](REPLAY.md) · [First fitting](../globe/GLOBE.md)

**Use Kite with the uniform back.** It fills out the diagonals through the actual glass and keeps the cut between facets legible. The extra size costs four plain ivory samples under the pearl and one ornament sample under the stone. The two measuring regions stay clear. Keep the existing 135 mm [Prism](../prism.py) if more space under the front hoop matters.

From the Studio root, call exactly one builder in a fresh scene. Leave the existing Star group assignment in the assembly.

```python
from scenes.tide_gate.signal import kite
result = kite.build(scene, "field")
```

The same `tideMood`, `tideStar` and `"control"` guards apply as in the [original](../module.py). Add the keyword `balance=True` only for the separate split-back comparison below. No new object, lamp, medium or screen effect is required.

The [dawn](../../art/dawn.png) and [night](../../art/night.png) paintings give the diagonals enough weight to connect the narrow blue rays to a faceted centre. The crescent stays readable behind the western point. In the fitted 135 mm Prism, the outer diagonals are fine enough to merge with the background when the entire harbour is small. I lengthened the diagonals more than the axial points. This preserves the clearance above and leaves the original lamp surface behind the stone.

![The two cuts at the native pixel pitch and a reduced view](native.png)

The 497 newly covered positions are especially useful by day. Their mean **blue minus red** rises from 31.4 to 56.9 on an 8-bit print. All eight sectors become bluer. At dawn the same measure rises from 20.0 to 55.2. At night the new points are much brighter than the old background, with median luma rising from 91.5 to 204.8. The colour difference there actually drops from 70.2 to 67.9. The added shape matters more than adding blue in that part of the view.

| Reading on the print | Day, Prism → Kite | Dawn, Prism → Kite | Night, Prism → Kite |
| --- | ---: | ---: | ---: |
| Shared interior mean B − R | 107.1 → 113.7 | 92.9 → 102.7 | 105.1 → 114.4 |
| Core mean B − R | 173.1 → 172.8 | 118.2 → 135.1 | 122.7 → 138.6 |
| Ice vs Deep median luma difference | 35.4 → 44.9 | 35.0 → 41.2 | 39.4 → 47.0 |
| New outline area at half size, mean B − R | 34.0 → 59.3 | 17.9 → 60.4 | 63.3 → 80.7 |
| Median contrast at scale divisions | 10.86 → 10.92 | 14.93 → 15.00 | 20.79 → 21.15 |

The shared interior contains 1,269 samples one pixel inside both silhouettes. The core is the central 85. Ice and Deep are the two main facet materials, sampled one pixel in from each stone’s own edge. Luma uses weights (.2126, .7152, .0722) on display codes. The 512 px estimates average each aligned block of four print samples. I used the 173 blocks containing at least two of the 497 additions. The scale reading uses the absolute luma difference on 2,723 shared ornament-to-plain neighbour pairs. At most one of 3,477 interior ivory pixels in the six main prints has all three codes at least 210.

The three full-size comparison sheets have the same ordering. Read day and dawn across the top, then the physically disabled star and the lit night across the bottom. [Prism](../plates/size-prism.webp) · [Kite](../plates/size-kite.webp) · [Kite with split back](../plates/size-balance.webp)

## Where the point can go

| Geometry | Prism | Kite |
| --- | ---: | ---: |
| Horizontal / vertical radius | 135 / 135 mm | 149 / 146 mm |
| Diagonal / valley radius | 100 / 50 mm | 124 / 57 mm |
| Stone span in the 1024 px view | 79 × 75 px | 88 × 80 px |
| First hits on the stone | 1,571 | 2,068 |
| Uninterrupted paths to the back wall | 71.64% | 70.46% |
| Closest stone centre to front hoop centre | 7 px | 4 px |
| Closest stone centre to inner measuring mask | 9.22 px | 5.39 px |

A centre here means an actual pixel centre. The fitted aperture contains 40,817 samples. A transmitted ray that reaches the back wall before hitting any other surface counts as open. This conservative measure counts the translucent jewel as solid. All 1,571 original stone samples stay within the new silhouette, which gains **497 pixels, or 31.6%**. The wider stone covers one previously visible ornament pixel and **zero** previously visible plain ivory pixels. The shifted attachments cover four of the 5,341 plain ivory pixels. Both native measuring regions remain fully visible, 32 inner and 38 outer.

![First-hit masks and a sweep of the horizontal radius](fit.png)

**Do not scale the whole jewel uniformly.** In a separate sightline probe a 174 mm proportional outline sends eight of its stone rays behind the front hoop and hides 18 plain ivory pixels plus four more under the attachment. Both measuring areas themselves remain clear at that size. The low camera sees the tip and the scale at different heights, so comparing the radius with the mark’s distance from the axis is insufficient.

The [width sweep](fit.py) holds the new vertical, diagonal and valley radii fixed. Only the horizontal radius changes, in 1 mm steps from 135 to 200 mm. The cut starts to cover plain ivory at 151 mm. In the original inner mask at 2048 px, the moving end pearl covers between one and four of 153 points at radii 162–173 mm, then clears them. The **stone** covers its first point at 180 mm. At 1024 px the first lost centre is at 195 mm. Those thresholds depend on pixel pitch and the particular view. The proposed 149 mm keeps both regions clear even in the check at eight lateral eye positions from −300 to +300 mm.

### Mounting

The four diagonal clevises, their wire starts and the two lateral end pearls follow the new tips. The upper and lower sockets in the jewel, high wire anchors and the original 373 mm axial ends remain fixed. The largest vertex radius is 149.013 mm. The mesh checks find a closed stone, contact at all eight tips, no crossing into the ivory or ornament, and no non-adjacent self-intersections. The contacts are intentional intersections for this digital assembly. Manufacturing a real tensioner would require pocket dimensions, tolerances and loads.

The original gap in model-4 remained in both comparison images. I reassembled the later model-7c from all 58 frozen sources, including the coordinating assembly’s [retainers](../../retainers.py). The [inspection](installed.json) finds axial crossings at 373.05, 382, 398, 399.96 and 400 mm above and below the origin. Both seats leave the 16 mm wall intact. There are zero triangle intersections between the sockets and wires, glass or mounts. With these sockets installed and the later clear coating, the same 153 + 150 pixel indices still reach the two bare ivory regions. All 70 native samples pass, too.

## Same light budget

For each material separately, multiply its previous scalar emission strength by its old triangle area divided by its new area. The RGB emission colour stays fixed. All faces emit outward only. The table shows actual triangulated areas and the resulting strengths, before attenuation or self-shadowing.

| Material | Prism area, mm² | Kite area, mm² | Prism strength | Kite strength |
| --- | ---: | ---: | ---: | ---: |
| Girdle | 7,745.7 | 9,148.4 | 3.70 | 3.1327 |
| Deep | 20,940.3 | 26,897.0 | .51 | .3971 |
| Heart | 2,109.3 | 2,531.5 | 2.45 | 2.0414 |
| Frost | 3,280.6 | 3,958.9 | 5.40 | 4.4747 |
| Ice | 11,490.3 | 13,938.6 | 1.65 | 1.3602 |
| Rear table | 14,388.9 | 14,388.9 | 10 | 10 |

For an ideal diffuse source, π times the sum of area times outgoing radiance gives (0.042210, 0.334132, 0.695669) in scene RGB for **both** stones. The maximum relative difference is below 0.000003%. Those are authored units before interception. They cannot establish radiant watts or photometric output. Keeping the old strengths on the larger cut would raise the total red by 10.1%, green by 7.0% and blue by 7.2%.

**A separate way to increase light on the scale.** The 16 triangles at V = 5 mm remain untouched. Two equal halves each have area 7,194.45 mm². The optional balance moves one eighth of the eastern half’s output to the western half. Its active strengths are 11.25 west and 8.75 east. The integrated input and the whole front stay fixed. On disabling the jewel the split is skipped, so the off control is shared.

The [solid angle of the two halves](direct.cjs) predicts that a unit emitted on the west is worth 2.89 times as much at the inner mark and 2.60 times at the outer as a unit from the east. Weight each half by its individual projected solid angle. The directly reflected blue from the back alone would rise from .18888 to .20036 at the inner point, .08802 to .09291 at the outer.

[An independent integration](routes.py) subdivides every real cut face into 6,400 small triangles and checks visibility from each mark. It sums straight, unobstructed paths to a diffuse point on the ivory. The result is **before** the protective glass.

| Direct blue at the ivory, including all visible faces | Inner | Outer |
| --- | ---: | ---: |
| Prism | .20030 | .09686 |
| Kite | .20043 | .09727 |
| Kite with balanced rear | .21191 | .10216 |

Going from 1,600 to 6,400 samples per face changes these direct means by less than .000002. Even at identical input, individual directions need not agree. The camera readings below include angular variation over a disc, the globe, secondary light and sampling error. Their difference from this point calculation cannot measure indirect light by itself.

## What reached the marks?

All eight artificial groups read exactly zero, at every RGB sample, in both day prints and the opaque control. With the night lamps on, only the star switch changes between each lit and unlit pair.

| Model-4, seed 1827 | Inner Star B | Outer Star B | Inner increase in Combined B | Outer increase in Combined B |
| --- | ---: | ---: | ---: | ---: |
| Prism, dawn | .19458 | .10339 | — | — |
| Kite, dawn | .19308 | .09901 | — | — |
| Kite with balanced rear, dawn | .19733 | .10248 | — | — |
| Prism, night | .18705 | .09829 | .18650 | .09825 |
| Kite, night | .18817 | .09601 | .18776 | .09563 |
| Kite with balanced rear, night | .20156 | .10007 | .20115 | .09970 |
| Kite at the old uncorrected strengths, night | .19031 | .09869 | .19002 | .09857 |

Dawn has a source pass only in this comparison. All four night pairs have physically disabled controls. The 32 inner and 38 outer samples each gain blue in all four. An exterior disc of 48 pixels gains at most .0000034 on average. In the equal-output Kite, the inner and outer marks gain **18.72 and 10.26 blue display levels**. Changing to the split back raises those gains to 19.50 and 11.03. This modest return is a reason to keep the uniform rear. The uncorrected larger stone spends extra light on already bright facets and its pale fraction rises from 9.1% to 13.3% in the common interior.

### Repeating the night comparison

I repeated the uniform Kite at seed 1827 in a **54 × 36** window around the two marks. Its maximum difference from the 288 × 288 exposure was below .00000018 in Combined blue and .00000003 in Star blue. I then changed to seed 7643, keeping the complete physical scene. The [repeat record](repeat.json) contains the sample arrays. The additional exposures use the same smaller border.

| Model-4, night | Inner Star B, seed 7643 | Outer Star B, seed 7643 | Inner on minus off, two-seed mean | Outer on minus off, two-seed mean |
| --- | ---: | ---: | ---: | ---: |
| Prism | .19096 | .09689 | .18862 | .09726 |
| Kite | .19153 | .09763 | **.18965** | **.09640** |
| Kite with balanced rear | .20519 | .10244 | .20318 | .10084 |

All **70 of 70** samples gain blue again in each of the three repeated pairs. Simply widening the stone changes inner Star blue by +.00113 and +.00057 across the two seeds. At the outer mark the sign reverses, −.00229 and +.00074. That is weak evidence for any systematic change there. The split back increases Star blue over the uniform Kite by .01339 and .01366 at the inner mark, .00406 and .00481 at the outer. Both signs agree with the direct calculation.

At the inner mark the first and second Prism exposures have total blue .60495 and .66733, respectively. Their Star values differ by only .00392. The paired switch and separate source readings matter where the natural term varies this much.

The [independent 1024 px full previews](reference.json) check the same two marks on the original model-4 Prism, including the complete light-group decomposition. The camera, assembly, device and seed are matched. The actual raw means can still change with framing. The full view minus the fitted 288 px window in Star blue was +.00071 and −.00294 at dawn, +.00848 and −.00135 at night. Treat small whole-view differences on this order cautiously.

## Does the cliff show through the middle?

The [centre-ray test](routes.json) removes only the stone from the optical path. All 85 native pixels within 5.25 px of centre then reach the Headlands mesh. With **either** cut in place, every one of those rays enters a blue facet and would leave through the rear table in the smooth limit. None of those particular refracted paths goes on to the Headlands. In Kite, 53 reach no further surface within the test range, 13 reach the water, 11 reach the pine or branch tips, five reach deck boards, two reach a distant tower and one reaches a meridian.

**Keep partial transmission.** In a separate [opaque control](plates/day-kite-day-1-opaque.webp) I turned the transmission weight of all six materials to zero, leaving their other inputs alone. Compared with [daylight Kite](plates/day-kite-day-1.webp), the middle changes by 13.73 levels per channel on average and gains 17.58 in blue. The Ice and Deep separation rises from 44.9 to 49.2, but the added area loses blue relative to red, 56.9 to 52.2. Rough transmission, illumination of neighbouring faces, internal bounces and surface reflection also change in that comparison. These images cannot assign each blue or grey patch to an object behind the jewel. The smooth centre rays rule out the simplest straight-through explanation for a cliff-like pattern.

## In later full views

The [full-frame readings](harbour.json) come from the coordinator’s own 1024 px models **7c** and **8**. Both use Kite with a uniform rear, a 55° shoulder, the two-face clear film and fitted sockets. The light-group means below are scene-linear blue on the same two masks. The nine source groups reproduce Combined to within .00001. In all full day views every channel of every artificial group is zero.

| View | Inner Combined | Natural | Star | Pilot | Outer Combined | Natural | Star | Pilot |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7c dawn | .6298 | .4170 | .2119 | .0009 | .5181 | .4122 | .1031 | .0028 |
| 8 dawn | .5314 | .3223 | .2084 | .0007 | .4342 | .3276 | .1046 | .0020 |
| 7c night | .6238 | .4204 | .2025 | .0009 | .5660 | .4633 | .0999 | .0028 |
| 8 night | .6113 | .4094 | .2012 | .0007 | .5542 | .4540 | .0981 | .0021 |

The inner dawn value falls by .0984 between the two views. The natural term alone falls by .0947. The printed surface also gets warmer. In the day views its inner B − R goes from −6.9 to −16.9 with no artificial light at all. The star’s contribution remains substantial when most of the ivory’s apparent colour comes from elsewhere.

In 824 fixed screen pixels between the points on the right, the standard deviation of weighted print codes falls from 30.8 to 14.1 in daylight, 28.9 to 9.8 at dawn and 23.4 to 9.9 at night. In the 85-pixel core the daylight change is much smaller, 13.6 to 12.7. The newer harbour has a quieter surround. The difference in mean print luma between core and gaps widens from 30 to 63 codes by day, but narrows from 73 to 46 at dawn. The [new abutment](../../bench/abutment/README.md), lamp fittings, shade and other details changed together. These views cannot attribute the improvement to one of them.

## What the larger outline changes for excitation

The [365 nm study](../globe/ULTRAVIOLET.md) uses SCHOTT N-BK7 as a proxy for the unspecified crown. I repeated its level and raised parallel beams on Kite in model-4. At 288 × 288 rays the level blade still blocks **all** sampled lower-half paths. With the source up 6° the fixed blade admits 69.1% of the lower half’s open exposure, or 67.6% at 144 × 144. Moving its edge up 54.65 mm again cuts that to zero while retaining 92.6% on top. These numbers describe first arrivals on the stone. No part of this test feeds the daylight shader or measures fluorescence.

The [coating comparison](installed.cjs) is a separate calculation at normal incidence. Keeping the same N-BK7 bulk proxy and 16 mm wall gives direct 365 nm transmission of .91055 for the model-4 design (one nominal film at index 1.38 and 99.64 nm) and .93601 for model-7c (two at index 1.23 and 111.79 nm). The latter spans .93261–.93939 if only the 25 mm internal transmittance varies by ±.0055. It assumes both films are lossless and have those indices at 365 nm. The actual film’s UV extinction and dispersion remain unmeasured. These are sensitivity estimates, independent of the visible RGB shading.

## Conditions and limits

The [model-4 lock](lock.json) has SHA-256 `49f815209cbaa100baa95fdc8b7aa929f745f9051099511ffe7bbdfb4293d744`. Its 33 source files plus the device helper reproduce the 55° glass, gimbal, original 249 objects and 796,120 recorded mesh faces. The [first fitting](../globe/GLOBE.md) used the earlier hatch-3 scene. All controlled size tests use the same full model-4 assembly, observed through a 288 × 288 window at (84, 44) in the 1024 × 576 parent frame. The original camera uses 32 mm on a 36 mm horizontal gate. The [window](fixture.py) uses 113.77778 mm and shifts (−.986111, .347222) to reproduce its pixel directions with 288 pixels across. Both use 0 EV and AgX Medium High Contrast. Blender 5.2.6 LTS, Cycles CUDA on the NVIDIA GeForce GTX 980 Ti (Display), 36 fixed samples per pixel, 5 volume bounces and indirect clamp 36. No camera effect is added to the jewel.

All silhouette and clearance numbers use the inlet view and a centre ray through the evaluated front shell. The optical path test uses a smooth interface. A rendered pixel also mixes neighbouring rays, film, roughness and partial coverage. The off control measures the change in all light paths with a real switch. The Star group measures light attributed to that source in a single active exposure. Their difference includes sampling variability. Two seeds test repeatability here, without estimating a population error bar.
