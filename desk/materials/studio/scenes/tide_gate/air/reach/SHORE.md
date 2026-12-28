# A low drift at the right cliff

[Compare the daylight crops](look.html#shore) · [Wall D](../wall.py) · [Local alternative](../drift.py) · [Column test](check_drift.py) · [Daylight driver](shore.py) · [Meter](shore.cjs)

The [day painting](../../art/day.png) carries a low bank against the right shore. Uneven crests rise out of it. Wall D avoided the two matching arches around the lantern but left a narrow white stroke running to the cliff. This test asks whether the outer end of that stroke can settle and break up without changing the amount of airborne material. The [wall series](WALL.md) keeps D as measured. No additional boundary, fog layer or light is present in this comparison.

**Keep F as the optional treatment at all three hours.** A low line runs through the dip beyond the lantern, with uneven lift above it. The cliff base is softer. This page compares daylight only. The [dawn and night comparison](TRANSFER.md) reuses the all-on D crops. It finds .052 stops less night contrast at the nearest amber buoy's right edge and practically unchanged blue shaft brightness.

For F use this one call in a clean T1 slot. Keep [drift.py](../drift.py), [wall.py](../wall.py) and [wind.py](../wind.py) together. The public module can stay untouched.

```python
from scenes.tide_gate.air import drift
receipt = drift.build(scene, "field")
```

In a separate clean scene, `drift.build(scene, "control")` installs D. The choice is a geometry and material option for a whole fit. The build never reads the clock to change the mist.

![D in daylight, one smooth ribbon across the wall](shore/F/D-1827.webp)
![F in the same daylight, low at the water and less regular above](shore/F/F-1827.webp)

| Same 252 × 198 px crop, seed 1827 | D | E | F |
| --- | ---: | ---: | ---: |
| Mean positive ΔY, full window | .09006 | .09023 | .09032 |
| Average peak ΔY | .401 | .336 | .288 |
| Low share, full window | 12.8% | 24.0% | 34.0% |
| Low share, last 40 px | 6.2% | 6.6% | 27.5% |
| Mean positive ΔY, bottom 16 px of last 40 | .01717 | .01871 | .07794 |
| Mean positive ΔY, top 36 px of last 40 | .02204 | .03343 | .02121 |
| Standard deviation of half-height widths | 3.7 px | 4.7 px | 7.6 px |
| Seconds after queue admission | 36.4 | 62.3 | 57.9 |

F keeps **63%** of E's upper response in the outer 40 pixels, close to D's absolute level. The mean crest across the full window loses 28% against D. A second visual read selected F at original size, with a similar reservation about the softening of the wall. The peak and material cost are the reasons to keep D available. These are one daylight crop per fit on a shared device. Subtracting the [open control](shore/F/open-1827.webp) changes the whole T1 effect, including illumination and reflections. A line of positive ΔY is neither a density measurement nor a fluid simulation.

The [F record](shore/F/metrics.json) also contains the other side of the cap. In the preserved inner wall window the median absolute pixel change from D to F is .00031 Y, against .01584 in the outer window. The day water window changes by +.00035 Y on average with every local lamp off. No modified droplet lies between the camera and the near lantern.

## Does F darken the brass?

The small cap window at [1400, 432, 1413, 448) lost .05372 Y on average. After seeing that change I [checked the first surfaces](eyelet.py) at pixel centres and traced a 4 × 4 subgrid against the actual mooring mesh. An unobstructed view through the eyelet reaches ivory limestone at Y = 62.94 to 63.07 m. The solid rim lies at Y = 12.37 to 12.39 m. The edited bank is between them.

| Daylight, seed 1827 | Pixels | D mean Y | F mean Y | Change | Share of total signed darkening |
| --- | ---: | ---: | ---: | ---: | ---: |
| Brass or burnished edge on every probe | 90 | .42995 | .42914 | −.00081 | 0.7% |
| Open on every probe | 77 | .57103 | .46018 | −.11085 | 76.4% |
| Mixed | 41 | .93550 | .87294 | −.06256 | 23.0% |

The [paired samples](shore/eyelet.json) put 99.3% of the net darkening in the opening and along mixed edges. The median absolute change on the fully covered rim is below .000001 Y. A subpixel coverage test does not model the entire reconstruction filter. Bright reflections, indirect lighting and mixed edges can shift the mean. [The lit transfer](TRANSFER.md) separately checks the actual amber body and its two flanks.

## What changes

Only the density graph of `Windward hook` changes. Its closed boundary, tint, Henyey–Greenstein phase, world-space noise, all other banks and all host parts stay fixed. The same geometry supports every light state. With X, Y and Z measured in metres and d = Y − 49.40, make two ramps.

- Ramp smoothly from 0 to 1 as X − .427d moves from 23.55 to 24.10. This follows the inner curl and keeps its pier-facing side.
- Ramp smoothly from 0 to 1 as X + .45d moves from 22.85 to 23.30. This keeps the edit out of the lamp's measured throw to the water.

Their product w selects the outer flank. Each factor is constant down a water column. Let u be the original droplet height above f = .15 m, with 0 ≤ u ≤ H = 1.70 m. Wall D lifts the column by h(X,Y) up to .925 m. Use a new height

```text
z = f + (1 − w) h + a u + b u²/H
a = 1 + w (.33 + 1.23 m − 1)
b = w (.34 − .43 m)
```

Here m ranges from zero to one and describes local lift. Two differently scaled 3D noise functions sample the horizontal plane with Z fixed. Their coordinates follow the wall's wind shear. The large pattern moves over about a metre. The smaller detail breaks the crests. This is a sculpted instant without a time or velocity simulation.

For the [first local trial E](shore/E/drift.py), let q = X − 23.55 − .427d. With N₁ and N₂ the two normalized noise factors on (q, .24d, 0) and (q, .46d, 0), use m = clamp(4.5 N₁ + 2.4 N₂ + .047 q − 3.061, 0, 1). The scales are .79 and 2.46 per metre. The outer edit fades to D through the same two ramps at all heights.

In the fully changed area the lower bound is .15 m above still water. The ellipsoid and the internal noise can leave an individual column dry higher up. Where w = 0 the original lift is exact. The highest possible top is at most .15 + 1.70 + .925 = 2.775 m in either fit. At full strength the largest possible vertical span is 1.70 × 1.47 = 2.499 m.

The derivative J = a + 2bu/H stays positive, with minimum .33. For v = z − f − (1 − w)h inside the new span, use u = 2v / (a + √(a² + 4bv/H)). Evaluate the old droplet field at f + u and divide its extinction by J. This preserves ∫σₜ dz at **each** X and Y. Horizontal gradients of the warp do not change the determinant because X and Y stay in place. Oblique paths through the changed area can gain or lose mist.

## How to decide

The [dry test](check_drift.py) evaluates the two Blender material graphs on a common 112 × 96 grid across the whole box. It uses 128 and 256 midpoint samples vertically. It checks all six faces and compares 1,029 camera and lamp segments. Of these, 540 overlap the box's Y interval. For each of those at least one of the two affine guard coordinates stays below the start of its ramp at both ends of the clipped segment. The protected set includes all 222 core pixels on each of the water sightline and lamp throw, both marker scales, tower pupils, gate pupil, shaft and three ferry probes. The hull is entirely in front of this bank.

For the daylight test use one 252 × 198 px crop from the frozen 1,536 × 864 camera. Frame edges are [1260, 396, 1512, 594) from upper left. Keep the 38° / 37° sun, camera, AgX look, five volume bounces, 24 samples and all eight local circuits off. Only T1 changes. The small open control removes T1 in the same border. The horizon haze and clouds remain in place.

Before examining the print, take the rightmost 64 × 72 px at [1440, 416, 1504, 488). This keeps the foreground cap out of the measurement. Use 4 × 4 px cells. Subtract the open cell's median of block means from the matched linear Y. For each column find the strongest positive peak, its contiguous half-height width and the vertical spread of the positive response. Compare the positive share in the bottom 16 px and top 36 px with the width variation across columns. At Y = 49.4 m, those two limits project to about .73 m and 1.50 m above water. The crop also contains other depths and receives indirect light. The screen test is separate from integrated extinction.

Prefer a visible low base with irregular rising tips. Check that the drift still reads as a single phenomenon. A larger variance alone could simply indicate noise or a distracting clump. Keep D if the shape becomes busier or the sea smoke disappears.

## What E revealed

![Cliff without T1, seed 1827](shore/E/open-1827.webp)
![Wall D, seed 1827](shore/E/D-1827.webp)
![Trial E, seed 1827](shore/E/E-1827.webp)

The [daylight record](shore/E/metrics.json) reproduces the wide D image in the cliff window to a mean absolute difference of .0000016 Y before denoising. E breaks the tube and has a more interesting upper contour. Its white trace drops sharply just beyond the cap, then lifts away from the water in one broad stroke. A second visual read also preferred E but found that outer curl detached.

| First seed, right-hand 64 × 72 px | D | E |
| --- | ---: | ---: |
| Positive mean ΔY | .09006 | .09023 |
| Average peak ΔY | .401 | .336 |
| Low share | 12.8% | 24.0% |
| Upper share | 11.3% | 16.8% |
| Median width at half peak | 16 px | 20 px |
| Standard deviation of widths | 3.7 px | 4.7 px |

E's [column check](shore/E/audit.json) at 256 heights gives 2.1505957 m² for the whole D hook and 2.1505955 m² for E. The mean absolute column difference relative to mean column depth is .00000521. The paired test uses a regular grid here. The earlier [wall study](WALL.md) uses random points and estimates the same bank at 2.166 m². The paired differences measure conservation more precisely than either absolute quadrature. Where both ramps reach full strength, 8.7% of the D extinction sits below .75 m and 23.2% of E's does. The corresponding 128-height readings are 8.1% and 22.2%. Thresholds between samples make these shares less precise than the full integral.

## Carry the base along the cliff

E's extra light low down is concentrated around X = 1450–1458 px. The next comparison, F, makes two changes together. It lets the near side settle and softens the deeper troughs on the far side. Use the same guards, noise, inverse map, extinction correction and closed mesh. Multiply .18 + .82m by a smoothstep in d + .275q from −1.80 m to −.15 m. Where the step reaches one this can raise the column top by as much as .245 m relative to E. The highest crests have m = 1 and stay unchanged there. The .275 coefficient approximates the horizontal centre of the ellipsoid at fixed q. It is the wind shear times the squared Y radius divided by the sum of the squared X radius and the squared product of shear and Y radius.

Keep the original screen score. After seeing E, add a second check confined to [1464, 416, 1504, 488), the last ten columns. Look for an increased low share **there**, retaining at least half the upper response of E in those columns. A [camera-ray audit](cliff.py) separately compares opacity of the hook alone up to the nearest host surface. Light scattered elsewhere and changes to shadows remain in ΔY. The painting and the unmarked daylight crops have the last word.

Before spending a render, the first numerical version put the step between −1.40 and .30 m. Its upper opacity in those ten columns fell to 42% of E's. I moved the step closer to the near side to leave room for the crests. The [retained camera check](shore/cliff.json) casts 4,608 rays to the actual day surfaces and samples the hook first at 2.5 cm, then at 1.25 cm intervals. The largest change in T on refinement was .000133. No ray hits the cap. A few cliff-edge reflections in the leftmost column affect the full-window result, so the two windows answer slightly different questions.

| Hook alone in last ten columns | D | E | F |
| --- | ---: | ---: | ---: |
| Low share of direct opacity | 5.5% | 5.7% | 27.0% |
| Mean opacity in bottom 16 px | .00799 | .00847 | .04074 |
| Mean opacity in top 36 px | .00991 | .01564 | .00959 |

This leaves 61% of E's upper opacity. The [F column test](shore/F/audit.json) estimates relative absolute column error .00000499 at 256 heights and no change on the protected rays. The whole hook's integrated extinction is 2.1505954 m². Its changed outer area has 25.2% below .75 m and 11.4% above 1.50 m. The outer centroid descends from 1.187 m in D to 1.078 m in E and 1.026 m in F. The two noise fields and shelf increase the hook material from 42 nodes in D to 88 in E and 95 in F. The number of volume boundaries remains eleven.

## What protects the light paths?

All 57 pixels in the original water receiver belong to the 222-pixel core. The 222 eye-to-water centre rays go below the box. Even the highest is at Z = .126 m by the near face. The **lamp-to-water** rays are the useful test. All 222 cross droplets in the original hook, with direct transmission ranging from .83749 to .99825 from this bank alone. The edited region misses all of them. The smallest clearance from the second guard is 1.284 in the ramp coordinate, or 1.171 m perpendicular to that plane. Checking all four pixel corners on the same flat surface still leaves at least .68 m, to two decimals.

The [daylight geometry check](cliff.py) also bounds the full nominal spot, independently of any selected water pixels. Any altered point P must satisfy n·P > 45.08 with n = (1, .45, 0). The lamp exit L is 1.998 coordinate units short of this plane. For every unit direction v within 6.4° of the axis, n·v is at most .07618 and −vᵧ is at least .78138. To reach any point in the hook, Y must stay above 44.57 m.

These are conservative extremes. For an exit ball of radius r, a ray can travel at most (Lᵧ + r − 44.57)/.78138 m before passing the box. Moving the origin can add at most r|n| to the guard coordinate. With r = .06775 m the bound leaves about **.16 m perpendicular clearance**. The centre direction could shift about .38° before this particular bound would become inconclusive. The [wider angular question](PHASE.md) concerns the sun and phase function.

This test models a cone of straight rays leaving the spot. It does not cover the separately glowing spherical mantle, reflections, indirect bounces, new lamp geometry or the direct paths to every off-axis water pixel. Preserving that first leg also leaves open how light returns to the camera. The complete [on and off exposures](BEAM.md) belong to D.
