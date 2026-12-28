# How much of the paint survives?

[Compare the buoy](look.html#stripe) · [Test windows](windows.json) · [Geometry](rays.json) · [Scene-linear readings](metrics.json) · [Gate switch](BEAM.md)

## Follow the same painted bands

Measure the white porcelain ring and the blue glaze above it on the three real mooring lights. Keep their pose and the 32 mm camera fixed. The following distances run to the painted surfaces at the white-band reference bearing. Each transmission is the mean of exp(−τ) on the individual pixel centre rays for the named **T1** bank set. It excludes the air beyond the gate and all light added on the way.

| Marker | Range | Pixels, white / blue | Original white / blue | D white / blue |
| --- | ---: | ---: | ---: | ---: |
| Near | 17.16 m | 48 / 60 | 1.000 / 1.000 | 1.000 / 1.000 |
| Middle | 38.31 m | 10 / 10 | .912 / .902 | .924 / .946 |
| Far | 63.68 m | 3 / 3 | .802 / .788 | .833 / .793 |
| Middle, 4× | 38.31 m | 160 / 160 | .913 / .904 | .923 / .952 |
| Far, 4× | 63.68 m | 60 / 60 | .801 / .787 | .824 / .797 |

Wind B and both wall shapes have the same T1 transmission on these paths. The original, B and D share the same clear path to the first marker. The third is about 3.7 times as far away as the first. Its 13 cm strip occupies only three columns at the native scale. More image resolution changes which samples represent the window. It does not move the marker.

Every sampled pixel centre reaches the intended paint first. At the far marker a 4 × 4 subpixel grid per pixel gives the intended paint at all 48 samples per band at native size, and at all 960 at 4×. The complete scene and the isolated buoy mesh agree. A one-pixel ring around each native window reaches cobalt at 40 of 192 positions around the white window and brass at 7 of 192 positions around the blue. At 4× **all 608** ring positions around each window reach the intended paint. The ring is a sensitivity probe. The Cycles Blackman–Harris filter width is 1.5 px, and these counts are unweighted.

For stripe contrast use (Ywhite − Yblue)/(Ywhite + Yblue). Unless labelled otherwise, Y is the mean in scene-linear light. For the block estimate, substitute the median of up to nine block means in each band. For *display* use the weighted 8-bit RGB codes after the AgX look. See the [protocol](PROTOCOL.md) for all coordinates and the separate before-denoising print.

## What survives at harbour scale?

Use the wide 1,536 px gate, seed 1827 and the host's denoised AgX print. Each entry is **display contrast**, in order from near to far. Open removes T1. It retains all other geometry and air.

| Light | Open | Original | Wall D |
| --- | --- | --- | --- |
| Day | .479 / .454 / .513 | .479 / .242 / .161 | .479 / .264 / .142 |
| Dawn | .575 / .539 / .591 | .574 / .129 / .015 | .575 / .436 / .073 |
| Night | .362 / .505 / .457 | .358 / .498 / .272 | .362 / .496 / .070 |

By day and at dawn, D gives three steps of decreasing contrast. At dawn the dark and light bands of the last marker separate better than with the original field. That improvement costs a little in daylight and much more at night. The far window covers one row. Give the [larger prints](look.html#stripe) precedence when judging the paint itself.

### Why the middle wins at night

The nearest marker is still brighter than the middle one. The **difference relative to the sum** of its two bands is smaller. With D, the near bands give .23109 / .07951 linear Y and the middle bands .16295 / .03293. The nearly identical near reading in the open control and the T1 transmission of one rule out direct marine attenuation there. The Natural group alone gives .23106 / .07950 at the near marker and .16274 / .03283 at the middle. Neither the gate lamp nor the buoy mantles explain the reversal.

The rightmost two columns of the 12-column near cobalt window supply **57.6%** of its signal at night, compared with 10.6% at dawn. The night mean in those columns is .275 versus .040 in the other ten. As a sensitivity check, removing the rightmost two columns from both bands raises the linear contrast from .488 to .615. The registered full-window value remains .488. Even the block estimate, .698, is a little below the middle marker's .717.

The [surface check](glint.cjs) approximates each smooth 32-sided drum by a circular frustum through the heights and radii in frozen `port.float_lantern`. It intersects each pixel centre with that profile. Compare the surface normal with the unit half vector between the view toward the eye and the direction toward the key. From left to right on the blue band the column-average difference falls from 24.1° to 3.0° for the moon. At dawn it rises from 66.7° to 73.5°. This is consistent with the grazing edge of a moon glint on the right. Natural also includes the environment. The calculation omits the coat, the small bump pattern on the blue material, the actual tessellation and occlusion. It cannot assign an exact fraction of the highlight to direct moonlight.

## What survives at fourfold scale?

**The original field veils paint that the camera can resolve.** Keep the same bodies, physical distances and perspective. Increase the gate width to 6,144 px and render only the same angular crop. Give each band 60 pixels. With the original T1 field removed the far stripe is nearly as distinct as the middle stripe. The visibility loss returns with the original field at both seeds. No daylight circuit is active.

| Day, original air | 1827 | 3929 |
| --- | ---: | ---: |
| Middle contrast without T1 | .807 | .804 |
| Far contrast without T1 | .781 | .786 |
| Far contrast if only direct survival changes | .784 | .789 |
| Far contrast with original T1 | .435 | .432 |
| Far contrast with original T1, blocks | .444 | .429 |
| Far display contrast with original T1 | .121 | .115 |
| Far contrast with D | .468 | .465 |
| Far contrast with D, blocks | .456 | .446 |
| Far display contrast with D | .134 | .134 |
| Middle contrast with D | .652 | .656 |

Mean camera transmission to the far white and blue paint is .8007 and .7874. Multiply each open pixel by its own centre-ray transmission first, then average the two windows. For seed 1827 the attenuated white and blue means are .5624 and .0682 Y. The measured values are .8090 and .3186, leaving **+.2466 and +.2504**. At 3929 the remainders are **+.2004 and +.2397**. The blue paint picks up several times its attenuated signal. The change in contrast comes mainly from added light along those sightlines. This test includes changes to illumination at the surface, multiple scattering, reflections, reconstruction and sampling. It does not isolate a pure single-scattering contribution.

**D gains about .033 in both large daylight pairs.** Its white band receives .8831 and .8860 Y. The blue receives .3197 and .3235. The blue stays close to the original values, .3186 and .3075. Most of the gain comes from the white band. The two block estimates favour D as well. A 4 × 4 arithmetic reduction of each linear image to native size gives .474 and .485 with D against .464 and .473 with the original field. That box filter is a sensitivity check. Its kernel and number of rays differ from a fresh native render.

![Fourfold daylight control, original field, seed 3929](plates/day-original-scope-off-3929.webp)
![Matched fourfold daylight treatment, D, seed 3929](plates/day-wall-scope-off-3929.webp)

### Could a few pixels explain the gap?

The second dawn control prompted an additional [pixel sensitivity check](influence.cjs). At full-gate position (5112, 1889), a single pixel on the far blue paint reaches 9.941 Y with the original field. Natural contributes 9.939 and Beam .00045. That pixel carries 12.7% of the blue-band sum. Omitting it moves seed 3929 from .051 to .110 contrast. Omitting the brightest white pixel instead gives .040. Keep the full estimate as the primary reading.

For each print, omit one pixel at a time from either band and recompute contrast. Keep the entire range across all 120 omissions and both seeds. Separately drop the three highest and three lowest values in each band and report the two trimmed estimates. Pool the original untrimmed luminances by band across the two seeds before calculating a two-seed contrast. These checks show sensitivity to influential pixels. Neither the 120 cases nor the overlapping spatial samples are independent experimental runs.

In daylight the original air spans .428 to .441 over all single omissions. D spans .459 to .473. Even the single-pixel extremes preserve the ranking. The trimmed ranges are .435–.438 and .462–.469. At dawn the original air alone spans .040 to .170 on the same omission test. Its pooled contrast is .101. It is unsafe to treat a dawn reading of .051 as the exact contrast of the paint.

### The dawn gain survives both seeds

![Fourfold at the locked dawn, original air, seed 3929](plates/dawn-original-scope-on-3929.webp)
![Matched fourfold at the locked dawn, D, seed 3929](plates/dawn-wall-scope-on-3929.webp)

The top fitting and base of the far buoy separate from the water again. A warm, shallow wisp still crosses the blue and white paint. The display difference between the two patches in the large print grows from 5–6 code levels to 19–20. The distant body remains substantially fainter than the middle one.

| Dawn, 22.5° / 8.2°, gate on | 1827 | 3929 |
| --- | ---: | ---: |
| Far contrast without T1 | .799 | .802 |
| Far contrast with original T1 | .147 | .051 |
| Far contrast with original T1, blocks | .196 | .078 |
| Far contrast with D | .260 | .279 |
| Far contrast with D, blocks | .275 | .252 |
| Far display contrast with original T1 | .013 | .012 |
| Far display contrast with D | .053 | .051 |
| Middle contrast with original T1 | .338 | .389 |
| Middle contrast with D | .719 | .737 |

Pool the bands across both seeds. D gives **.270** against the original **.101**. Under single omissions D spans .253–.297, above the original upper end of .170. The trimmed estimates for D are .277 and .296. The two trimmed estimates with the original air are .161 and .126. The gain survives the estimator choice at this key.

In the first seed the white and blue means differ by .432 Y without T1 and by .440 in the original air. It is the large increase in their sum, from .540 to 2.995, that erases contrast here. In the second seed both effects matter. The difference shrinks from .440 to .142 and the sum increases from .549 to 2.756. Original T1 leaves mean Natural-group Y of 1.26 and 1.30 on the blue paint directions. D brings these values down to .39 and .38. This is the main source of the gain.

In D, Beam adds .0373 and .0412 to the far white window and .0601 and .0692 to the far blue window. Subtracting these group contributions in the on frames gives .303 and .331 contrast. The sightline intersects the spot in front of the paint. This is a calculation on the saved light groups. The separate night comparison actually switches the lamp.

### The blue shaft costs distant contrast at night

![Night at fourfold scale with D and only Beam off, seed 1827](plates/night-wall-scope-off-1827.webp)
![Matched night crop with D and Beam on, seed 1827](plates/night-wall-scope-on-1827.webp)

The upper body of the far buoy sits in the visible blue shaft. Its amber core stays legible. The brass rail and lower black float retain their dark edges. The white band just below the shaft still reads, but the darker cobalt band above it fills with blue light.

| Same night and D, real gate switch | 1827 | 3929 |
| --- | ---: | ---: |
| Far contrast without T1, Beam on | .702 | .705 |
| Far contrast in original T1, Beam on | .539 | .568 |
| Far contrast in D, Beam off | .608 | .609 |
| Far contrast in D, Beam on | .285 | .298 |
| Far contrast, Beam subtracted from on frame | .624 | .602 |
| Far display contrast in D, Beam off → on | .469 → .149 | .469 → .142 |
| Middle contrast in D, Beam off → on | .610 → .603 | .610 → .614 |

Pool both seeds. The far stripe changes from **.608 off to .291 on**, a 52% relative loss. The original air with Beam on gives .553. Across all single omissions the off readings span .600 to .620 and the on readings span .274 to .320. Even trimming both ends of each band gives only .321 to .331 with Beam on. The reduced contrast persists at fourfold scale. The full view amplifies the appearance of the loss.

| Raw Y on D's 60-pixel windows | White 1827 | Blue 1827 | White 3929 | Blue 3929 |
| --- | ---: | ---: | ---: | ---: |
| Actual off | .15598 | .03806 | .15605 | .03796 |
| Actual on | .19365 | .10786 | .19245 | .10410 |
| On minus off | +.03767 | +.06980 | +.03640 | +.06614 |
| Beam group, on frame | .03732 | .07165 | .03937 | .06605 |
| Group share of total on | 19.3% | 66.4% | 20.5% | 63.4% |

After subtracting the Beam contribution the discrepancy with the actual off contrast is +.016 and −.007. The other sources resample between the two states. On the paint itself the angle from the spot axis is about 27°, well beyond its 6.4° half-angle. On the way to that paint all 60 rays per band pass through the cone. The optical depth of T1 within that section is .0335 toward white and .0747 toward cobalt. The group is consistent with strong foreground scattering. It also includes reflections and indirect paths.

**Choice for this view.** Keep the readable blue shaft, accept the lower far stripe contrast at night and retain D's [actual switch](BEAM.md) as the cost check. D is the controlled treatment in these marker crops. F leaves the measured transmission paths alone. The [D/F night transfer](TRANSFER.md) compares their amber cores and blue shaft at the ordinary camera scale. The fitted higher-resolution switch has only been measured on D.
