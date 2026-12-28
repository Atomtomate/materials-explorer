# The shut locker through a fixed angular aperture

[Shutter experiment](FIT.md) · [Per-location readings](aperture.csv) · [Aggregate checks](aperture.json) · [Meter](fixed_aperture.py) · [Tests](test_aperture.py)

**The same 26 of 31 locations pass at both resolutions.** This holds for two angular radii and all four alignments of 2 × 2 averaging. The five misses are 5, 60, 61, 132 and 216. The Natural group accounts for at least 99.94% of the signed excess in all ten measurements. The earlier **27 → 8** used a different aperture and different units at each resolution. It does not show 19 flecks disappearing.

## The paired measurement

I used only the existing 22.5° [hatch-3 shut and shut-air crops](FIT.md#separate-render-contract), seed 1827. Each reading is linear Y with lint minus linear Y without lint. Both frames retain the fine medium. The sample comprises all 31 visible centres that see the solar centre **when open**. The shutter blocks their direct solar rays. I keep signed differences, including misses, in the totals. Natural share divides the signed Natural total by the signed Combined total over those same 31 centres.

| Radius at 1440 | Radius at 720 | Gate measured | Combined ΔY | Natural ΔY | Eight powered ΔY | Natural share | Above 0.025 |
| ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: |
| 2.25 | 1.125 | Native | 2.640212 | 2.639991 | +0.000221 | 99.9916% | 26/31 |
| 2.25 | 1.125 | Reduced | 2.450070 | 2.449897 | +0.000174 | 99.9929% | 26/31 |
| 4.5 | 2.25 | Native | 2.859273 | 2.857675 | +0.001598 | 99.9441% | 26/31 |
| 4.5 | 2.25 | Reduced | 2.847584 | 2.846034 | +0.001550 | 99.9456% | 26/31 |

The table uses the original grid alignment. Each matched pair covers the same patch of the camera sensor, with on-axis angular radii of about 0.70 and 1.41 mrad respectively. Off axis, the angular footprint varies with position but agrees across scales for each centre. The units are scene-linear ΔY times native pixel area. They provide a relative measure of image signal, without an absolute radiometric calibration.

## Why the old count falls

1. **Repeat the original calculation.** Include a whole pixel if its centre lies within 2.25 output pixels. Sum the values directly. That gives 27/31 on the 1440 gate and 8/31 after reducing to 720. The reduced disk is twice as wide in angle and each averaged value represents four times as much sensor area.
2. **Restore units alone.** Keep that same binary reduced mask and multiply its sum by four. The reduced count becomes **26/31**. The old 0.025 floor on unscaled block averages was equivalent to 0.100 in native area units. The area multiplier cancels in the Natural fraction. It changes which locations clear an absolute floor.
3. **Match the angle and weight fractional pixels.** A native disk of radius 2.25 has area 15.9043 native pixels². A reduced disk of radius 1.125 has the same area after scaling. Both give 26/31. At native size the binary mask put fleck 216 just above the floor at 0.025184. Fractional coverage gives 0.022948. The aligned reduced result is 0.020596. Using the second, wider matched aperture gives 0.024128 and 0.023699 for this fleck.

This sequence isolates how the calculation changes. The counts also depend on the chosen floor. Over both radii and all alignments, a 0.020 floor gives 26–28 hits and 0.030 gives 24–25. The smallest absolute margin at 0.025 is 0.000872. This is a paired subtraction test at known positions. The [single-image contrast and blind judgement](FIT.md#does-the-narrower-range-help-in-the-open-locker) answer a different question.

## What averaging still changes

**Redistribution at the boundary.** Averaging conserves the sum over whole 2 × 2 blocks after area correction. A disk that cuts a block receives the block mean over its intersection, losing information about where light fell inside that block. The aligned sum drops **7.20%** in the narrow aperture and **0.41%** in the wide aperture. With all four possible integer origins, reduced sums range from 2.43684 to 2.45007 and from 2.84368 to 2.85996. A shift changes what falls on either side of the edge. These are four regroupings of one sample, so they cannot estimate variation across independent render seeds.

**Neighbours.** The wide disk at 93 includes another centre 3.45 native pixels away. Its native signal rises from 0.08275 to 0.22914 as the radius doubles. The [table](aperture.csv) therefore reports location measurements, which can include other lint. Restricting the sample to the 19 locations more than 16 native pixels from any other clump gives **16/19** in every case. The aligned sums there change from 1.97529 to 1.82480 and from 2.04734 to 2.04380. This subset is selected by spacing, independently of the 19 locations common to the earlier two sun angles.

**Source sensitivity.** At the larger radius, location 162 alone contributes about 87% of the small signed powered sum at native size and 83% after aligned reduction. Tiny terms in the group passes can change sign. Natural dominance is clear, while precise circuit rankings and sky versus bounce attribution remain unresolved. The nine groups reconstruct the matched signed Combined readings within 4.17 × 10⁻⁹ across the tested apertures.

## Guard, method and replay

* I selected 31 nearby blanks by translating each direct centre by multiples of 18 native pixels, preserving its subpixel and block phase. Each blank lies more than 16 native pixels from every clump and every other local blank. The separate 283-location backboard grid keeps over 14 pixels of centre clearance. Even the widest disk with a full 2 × 2 cell diagonal extends only 7.33 pixels. The largest absolute Combined differences were 0.00739 in the local blanks and 0.01239 on the grid. **Zero** exceeded 0.025 in either set. The sets are spatial checks on the same pair and are not pooled.
* The meter integrates each pixel as a constant over its intersection with the disk. In the first quadrant the area to a rectangle corner (a,b) is the integral of the lesser of b and √(r² − x²) from zero to a, clipping the limits at r. Signed reflections and four corner differences give each square's area. Multiply by 1 at native size or 4 after averaging. Translate the projected centres with the block origin before dividing by two. The crop starts at (496,64), so phase 00 respects the full raster.
* A uniform input of 0.125 should give 0.125πr². Across four synthetic centres, five grids and two radii the maximum absolute error is 1.78 × 10⁻¹⁵. A separate unit impulse and numerical integration of vertical chords test nonuniform fields. Float64 luminance averaging reproduces the [earlier binary group totals](fit_light.json) within 2.35 × 10⁻⁹. No denoising, tone curve or new rendering enters this test.

Use the [Studio Python setup](FIT.md#replay-on-the-same-workstation). The first command checks the saved evidence, including the original EXRs. Without `--cache` it runs offline. The second regenerates the new CSV and JSON under `D:/Constellate-render-cache/TideGate/dust/fit/`. Only adding `--collect` writes those tables to the topic folder.

```powershell
& $python -B -u -m scenes.tide_gate.dust.test_aperture --cache
& $python -B -u -m scenes.tide_gate.dust.fixed_aperture
```

In the CSV, `grid` is native or the two digits for the x and y shifts in native pixels. Each local blank carries the ID of its paired location. `nearest` uses all 234 clump centres. The JSON also includes every circuit sum, the separate backboard controls and the legacy binary measurements.
