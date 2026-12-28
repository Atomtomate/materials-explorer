# From the channel to the wall

[Compare the spacing](look.html#walls) · [Wind B](../wind.py) · [Wall curls](../wall.py) · [Paired material check](check_wall.py) · [Lighting protocol](PROTOCOL.md)

## Why try another shape?

The second [painting](../../art/water-and-glass.png) shows several distinct lifts of condensation by the masonry. The ferry travels through a quieter opening. In the first fired proof a white strip ran behind the first marker's finial. Wind B lowered it and increased the cool lift behind the sail. The [separate model-5 fit](context.json) already uses the exact Wind B source. Its dawn image still shows a long, pale, level streak at the left pier. The next test asks if that strand can be shortened without just lowering density everywhere.

## Start behind the sail

![Trial A, daylight](trials/A/day-wind-inlet-off-1827.webp)

![Wind B, daylight](plates/day-wind-inlet-off-1827.webp)

The [first wind proof](trials/A/receipt.json) put too much white mist at the height of the lantern cap. It also left the pale shaft hard to distinguish from the lighthouses. B made three changes together. It lowered the windward roll's centre from 1.62 m to 1 m and held its floor at .15 m. It raised and cooled the lift behind the sail and moved the sparse gate patch into a much smaller volume around the lamp's axis. The new patch uses a sloping sheet with a faint low part. This is a composition comparison. Each change might also alter the others' lighting.

| From A to B | A | B | Later D |
| --- | ---: | ---: | ---: |
| Day, Y behind the sail | .429 | .468 | .470 |
| Day, upper right Y | 1.375 | .604 | .865 |
| Dawn, Y behind the sail | .178 | .209 | .210 |
| Dawn, Y in opening | .250 | .223 | .222 |
| Dawn, shaft Y from Beam | .035 | .157 | .157 |
| Dawn, hull contrast | .936 | .939 | .932 |

The area behind the sail includes some rigging and rock. The upper right area sits on the pier, behind the middle and near markers in depth. All three rows of dawn luminance use the same local lamps. The last two columns preserve a dark hull. B's bright left streak above the boat's nose remains distracting.

## What stays the same

The [wall module](../wall.py) installs Wind B once and changes only the two banks `Pier wash` and `Windward hook` inside that T1 build. The other nine media are the same. Their masks, albedos, HG phases, camera, gate spot, water, sky, spray and all shutters stay fixed within each comparison. The transfer moves existing droplets and transforms their entire three-dimensional noise pattern along with them. Use [D](../wall.py) for the final spacing. [C](trials/C/wall.py) preserves the earlier, more regular spacing.

Let p be the point in the original density field centred on c. A diagonal stretch S maps p to b + S(p − c), giving (x, y, z). The base b keeps the source box floor fixed. Displace Z by a bounded lift h(x, y). The shader evaluates the original field by subtracting that lift before applying the inverse stretch. Both uses of the shader Position node receive the resulting coordinates.

- At the **left pier**, b has horizontal coordinates (11.27, 57.65) m. The horizontal stretch factors are 0.575 and 1.08. Their reciprocal product is the vertical stretch. A crest lifts the field by at most 0.75 m.
- At the **right pier**, the stretch is unity. Lift reaches at most 0.925 m. It vanishes through X = 21.92 m and increases smoothly to the full wave at X = 22.95 m. This leaves the sightlines to the first, second and third striped bodies on the unmodified side or entirely in front of the bank.

The last step is a shear. Its derivative has diagonal (1, 1, 1) and only the bottom-left pair of off-diagonal entries can be nonzero. Its determinant is one, as is det S. Thus the spatial integral ∫σₜ dV in m² is unchanged **for each bank**. The box can grow to enclose a curl with no new density. Individual sightlines, shadow paths and source illumination can change. In particular, off-axis rays from the gate can cross the altered right flank even if the beam axis misses it.

The [dry test](check_wall.py) transports 65,536 deterministic uniform samples from each old box through the forward map. It evaluates Blender's material graphs independently on the paired points, checks the determinant by finite differences, and probes the six new bounds. The estimated cross-sections use the original box volumes because the sample transform preserves volume. Their absolute accuracy depends on sampling. Their paired equality is the diagnostic.

The [paired results](map.json) give 1.137830 m² on the left and 2.166002 m² on the right, before and after the change. Mean absolute pointwise error divided by mean source density is .00000463 or less. All 3,000 face samples per warped box gave zero. The [first fit](trials/C/map.json) passed the same test.

## Test for a horizontal streak

The [window list](windows.json) and the score below were fixed before seeing the first wall-curl render. Left and right have distinct masks. Cover each with cells 8 px across and 6 px high. Within each, subtract the open-frame median of block means from the fitted value. Also sample the direct opacity 1 − exp(−τ) to the first host surface at each cell centre. The two quantities can disagree where the pier shadows a wisp.

1. Find each column's highest positive response. Record the 90th percentile across columns.
2. Count the longest horizontal run of adjacent cells in any one row reaching half that reference. Report its width in pixels with the reference value. A shorter run is useful if illuminated edges remain visible.
3. Add the positive column peaks whose maxima fall on the same pair of neighbouring rows. The largest such sum divided by all positive peaks measures how much of the response shares a narrow horizontal strip.

Retain the original upper and lower right windows and add a wall lip and a quiet opening immediately above the launch. Compare coastal wisps against those locations as well as against the marker probes. A brighter edge can come from sunlight, a lamp, fill or a change of background. Only an isolated source switch tests the lamp's contribution.

## The first lantern

The daytime C proof shortened the left streak, but two arcs rose to almost the same height on either side of the nearest brass cap. A second visual review identified the same distraction. The painting has a broader, uneven drift behind the lantern. Keep C's first crest and test a change of the right roll's spatial frequency alone, from 1.862 to .98 radians per metre. That increases the spacing from 3.37 m to 6.41 m and moves the next crest at centre Y just outside the supporting box. The maximum possible lift, start of the ramp, left curl, integrated extinction and all lamp settings remain fixed.

The aim for D is to lower the outer crest by about 15–20 pixels in the day crop. This goal was set after inspecting C and before rendering D. Use the existing right wall grid and take the six columns in [1336, 1384) and the six in [1432, 1480). For each side, average the observed peak row using its positive height above open as the weight. Larger row numbers mean a lower crest. Report the average peak response too, since a vanished edge would be a poor result. This additional test measures the immediate flanks of the lantern.

| Day on hatch-3 | Inner peak row | Outer peak row | Inner mean peak ΔY | Outer mean peak ΔY |
| --- | ---: | ---: | ---: | ---: |
| Wind B | 462.4 | 459.4 | 1.019 | .583 |
| Wall C | 447.5 | 446.9 | .722 | .672 |
| Wall D | 443.4 | 457.2 | .713 | .582 |

**D breaks the pair of arches.** It also leaves more of the right-hand drift at a similar height. The bright run in the full right window goes from 56 px in B to 40 in C, then back up to 48 in D. The 90th percentile of peak ΔY falls from 1.163 to .869 to .780. The lower outer crest costs about 13% of its mean peak response compared with C. It remains about as bright as B’s.

The planned brightness-weighted drop is **10.3 px**. It falls short of the target. For a sensitivity check, here are the six outer peak rows from left to right. In C they are 445, 445, 445, 445, 451 and 457. In D they are 439, 463, 469, 463, 463 and 463. The medians shift from 445 to 463, and the median of the six paired displacements is 15. The first column is the brightest and goes up, which explains much of the difference from the weighted result. These rows come from 6 px cells. Decimal places on the weighted averages express arithmetic only.

![C in daylight with two similar bright curves behind the nearest cap](trials/C/day-wall-inlet-off-1827.webp)

![D in daylight with the far side of the right bank lower](plates/day-wall-inlet-off-1827.webp)

Look under the left blue banner and immediately right of the copper sail. In daylight the original bright run spans the full 128 px test window. It shrinks to 80 in B and 32 in both wall fits. The two-row share of peak brightness goes from .840 to .690 to .514 for D. This change has a price. The 90th percentile of peak ΔY falls from .952 to .886 to .475. The ridge of **direct opacity** still runs 80 px in both B and D. The apparent break also depends on lighting and background. There is still a veil behind the copper sail, but the darker base of the left pier and the opening around the hydrofoil have returned.

The changes in direct transmission are small on the lamp's water paths. D increases the largest difference from Wind B to .03082, compared with .02693 in C. Changing only the spacing from C to D moves the largest of the 222 samples by .00389, with a mean shift of .000090. All 222 eye-to-water paths and all stripe-centre paths agree in both fits.

By dawn the original 128 px bright run at the left wall narrows to 88 px in B and 32 px in D. The 90th percentile of peak ΔY is .574, .743 and .344 respectively. D still lifts the window behind the sail. Its lower bank at the wall reads more clearly against dark stone. On the right, the bright run is only 24 px in both B and D at dawn, even as the opacity run changes from 64 to 48 px. The [solar path](PATHS.md) and [lamp switch](BEAM.md) explain why daytime shape is easier to distinguish here. After selecting D, we tested the remaining white stroke in a separate [right-wall comparison](SHORE.md).
