# How to place a real shelter outside the shot

This test belongs only to the 1024 × 576 model-9 inlet. All directions use metres in the harbour frame, X to the right, Y out to sea, Z up. The earlier trials and the registered stair have their own records [one directory up](../README.md).

## The view sets a strict limit

The eye is at (0, −3.4, 1.64) with a 32 mm lens and 36 mm horizontal film. Its focal length is 910.222 px. The look direction is proportional to (0, 1, .012). In world coordinates a point must satisfy one of these inequalities to lie beyond the right or upper edge of this camera.

```text
right     X > 0.56245950 × ((Y + 3.4) + .012 × (Z − 1.64))
above     Z > 1.64 + 0.32965792 × (Y + 3.4)
```

A visible water hit starts inside both half spaces of the picture. Along a straight reflected leg, signed distance to either boundary changes linearly. A direction that remains inside at infinity can never encounter a structure entirely beyond that edge. [paths.py](paths.py) solves for the actual crossing from the water hit. It does not substitute the eye for that point. This distinction matters for a low roof.

For orientation, the flat-water ray through pixel (850, 516) reaches (2.554, 3.497, 0). At Y = 10 m its reflection passes through X = 4.961, Z = 1.546 m. A panel there would occupy pixel (849.1, 305.3), over the distant channel. At the same height it takes X > 7.536 m to disappear on the right, or Z > 6.057 m to disappear above. The remaining tests use the moving water.

![Where reflected paths leave the picture](directions.png)

The diagram shows the distribution on the Y = 150 m plane and the cumulative share reaching an edge. A darker bin means more reflected weight. The diagram smooths a 0.5 m histogram for display. The numerical results use the individual directions. Negative heights are straight-line extrapolations that may have already re-entered the sea.

## From water mesh to sky

1. [harbour.py](harbour.py) exports the actual evaluated input vertices, vertex normals, loop triangles, surface parameters, camera and the 26 harmonic coefficients from a verified model-9 build. The first five waves are already in the mesh. The 21 short waves use the frozen quiet spectrum and its spatial rolloff. The glass distribution remains Multi-GGX at roughness .032 and IOR 1.333. The motion phase is the held frame at zero seconds.
2. [paths.py](paths.py) solves the camera intersection with the triangulation, interpolates the smooth normal and evaluates the capillary height differences over the camera footprint. The approximation follows the [Cycles differential](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/util/differential.h), [bump calculation](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/svm/displace.h) and [film filter](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/scene/film.cpp). Its accuracy is checked against the exact render. For a camera ray d towards the interface and a unit normal n, the reflected direction is d − 2(d·n)n. The geometric weight is [unpolarized dielectric Fresnel reflectance](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) at the local incident angle.
3. [support.py](support.py) compares central samples to the [Cycles Position and Normal passes](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/film/data_passes.h). Position comes from one sample. Normal averages the pixel. Comparing a centre ray and that first position gives a median distance of 0.026 mm. Comparing a 6 × 6 average to the returned normal gives 0.115° median error, 0.579° at the 95th percentile. Omitting the short waves raises the median error to 2.025°. This calibration concerns primary surface data only.
4. [screen.py](screen.py) follows 414,720 ideal reflected directions. The original [smalt registration](../SMALT.md) spans columns 758–937 and three rows per track. Each of four levels has a tread, mosaic and return track. The 6,480 pixel memberships retain overlaps. Each uses 8 × 8 equal-probability quadrature over the width-1.5 Blackman–Harris filter. The central 90% of directions run from 15.55° to 25.47° azimuth east of +Y and −0.60° to 25.61° elevation. The median direction angles are 20.26° and 13.37°. No ray travels backwards in Y.
5. [access.py](access.py) also bends the transmitted leg with Snell's law, testing which tread or front it reaches. The four return tracks have 91.9%, 94.6%, 83.4% and 94.9% matching paths. The test treats a mosaic as part of its tread. It omits tiny joints, end walls, bevels and weeds. For a broader test the code traces 16 paths per pixel over 56,954 water pixels. Of 604,035 trial paths reaching the flight, 1.32% of reflected weight escapes right by Y = 40 m, concentrated along the outer rim. On the deepest return the share is zero. The broad results use their own masks and denominators.

### How much light could a shelter reach?

| Camera zone on the central tracks | By Y = 20 m | By Y = 40 m | By Y = 150 m | At infinity |
|---|---:|---:|---:|---:|
| Beyond right edge, Fresnel weight | 0% | 0% | 0.0029% | 0.0050% |
| Above picture, path count | 2.72% | 11.57% | 25.48% | 31.59% |
| Above picture, Fresnel weight | 1.02% | 5.51% | 14.28% | 18.66% |

These are reach estimates. Sky brightness, tower shading, masking, multiple scattering and secondary bounces can change the transported energy. In particular 3.57% of path samples, carrying 8.38% of the weight, point below the geometric tangent after the nominal reflection. Cycles can resolve those grazing events differently. The geometric half-space exclusion is exact for each assumed straight leg.

For a sensitivity test [paths.py](paths.py) replaces the finite differences numerically with the analytic short-wave gradient. Another test perturbs each normal with a simple isotropic GGX slope draw at [roughness squared](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/svm/closure.h), seed 479. That draw does not reproduce the full visible-normal sampling used in Cycles. The two estimates of weight above the frame by Y = 150 m are 14.20% and 14.30%. The latter sends 0.00084% beyond the right edge by Y = 40 m. All renders use the unmodified normal shader.

A separate estimate multiplies each pixel's geometric share by its measured glossy luminance. It assumes equal incident radiance across that pixel's subpaths. For all paths able to leave either edge by Y = 20 m this gives 0.45% of central glossy light, by Y = 40 m 2.91%, and at infinity 12.92%. It is a proxy for leverage, with no energy ceiling implied. The measured field comparison is in the [decision record](README.md).

## Prop search and clearance

A 12 × 6 m sail normal to Y was tested at Y = 10, 20 and 40 m, allowing 6 px of clearance. To the right it starts just past the most restrictive X at heights 0.3 to 6.3 m. Above the shot it starts just past the upper edge and slides horizontally for maximum weighted contact at each distance. The right sails all miss the central tracks. Above the view the hits carry 0.021%, 0.899% and 4.330% respectively. The calculation grants the sails free support and ignores all sun and object interference.

A rigid airship can cover a larger part of the upper sky with a credible underside. The grid in [screen.py](screen.py) considers 24, 36, 48 and 60 m envelope lengths at Y = 90 to 190 m every 5 m. X/(Y + 3.4) runs from 0.27 to 0.465 every .015. Height is the lowest allowed for the reserved car and clearance. The conservative solar checks admit 146 placements. A 2 × 2 preliminary comparison ranks the least-covered course first, breaking ties on the total weighted share. The best member of each length class is reevaluated at 8 × 8.

| Envelope | Centre X, Y, Z in m | Paths intercepted | Fresnel weight | Weakest course |
|---|---|---:|---:|---:|
| 24 m | 53.976, 135, 53.802 | 4.83% | 2.93% | 2.11% |
| 36 m | 55.926, 140, 56.983 | 8.74% | 5.22% | 3.59% |
| 48 m | 62.127, 150, 61.846 | 11.23% | 6.68% | 4.60% |

No 60 m candidate cleared every conservative solar box. That excludes the tested family under these guards. Alternative sections or rotations were not exhaustively optimized.

The final [aerostat.py](aerostat.py) has a 48 × 11.28 × 12 m nominal envelope, nine ordinary opaque materials, a framed car, planes, hoops and brass insignia. [inspect_ship.py](inspect_ship.py) checks every vertex against a reserved prism and the top camera plane, validates nonzero face areas, all six ray visibility flags, opacity and lack of transmission or emission. [fly.py](fly.py) checks reflected directions against the actual meshes at 4 × 4 sampling, then the remaining scene up to the nearest prop intersection. It found 11,363 envelope hits and 1,433 car or plane hits. None of those straight legs crossed another above-water surface first. The traversal treats glass as opaque, excludes pure volumes and skips the starting sea. It does not simulate subsequent light transport.

### Sky and direct illumination

The entire prop projects 7.89 px or more above the picture. Since all vertices lie on the exterior side of the same plane, every face stays out as well. This preserves direct sightlines to the stars, gate, staff and pilot towers in the fixed camera. The two requested 0.65° sun disks project wholly inside the aperture, in conservative rectangles x 882.2–894.5, y 151.2–163.2 at 22.5°/8.2°, and x 854.9–866.9, y 177.0–188.7 at 21°/6.8°. Any direct segment from visible water to either disk stays inside the cone. The airship cannot cut those glint paths. This is a geometric result. Dawn glare and night radiance were not re-rendered.

Day's 38°/37° sun is outside the picture. For each emitting disk, [screen.py](screen.py) bounds projected slopes in X/Y and Z/Y, then tests disjointness of the entire prop prism from extruded receiver boxes. Smallest day separation for the gate is 2.06 m in Z. The protected near harbour clears by 2.51 m, the pilot by 2.68 m and the steps by 56.76 m. A broad region of distant water can still receive the day shadow. A second matched strip checks that risk in [README.md](README.md).

[aircheck.py](aircheck.py) repeats the solar separation test against the 275 individual exported mesh boxes. The very large distant air volume in the frozen `port.py` extends to Z = 60.06 m, but its scatter density falls from .0022 at Z = 13 m to zero at 42 m. With that support, both dawn disks clear every box. The remaining unresolved day boxes are the sea, bed, three marine mist cells and the outer air. Intersection of conservative boxes alone cannot show whether a measurable shadow exists.

To find a sensitive sample of the distant air, march the eye rays from Y = 104.5 to 156.14 m in 0.25 m increments, accumulate the frozen density over the portions geometrically shaded by the nominal ellipsoid and use the centre of the solar disk. The highest such density integral on the 2 px grid is .02546 around (798, 120). This ignores prior structures and measures potential shadowed optical path only. [air_run.py](air_run.py) therefore tests the actual scatter and foreground shading with a 304 × 120 crop straddling this point. It changes no atmospheric parameter.

## Interpreting the measurements

[measure.py](measure.py) reads the original scene-linear float channels. The [Blender pass definitions](https://docs.blender.org/manual/en/latest/render/layers/passes.html) give each glossy or transmission contribution as Color × (Direct + Indirect). Those passes include all corresponding paths. They cannot identify sky light alone. Any difference from the combined linear result is separately recorded. Before display the luminance weights are (.2126, .7152, .0722). Applying the same weights to the display RGB codes gives a separate luma metric. Blue fraction means the blue component divided by the sum of mean RGB. The evidence images are lossless WebP copies of the 8-bit RGB reads of the original 16-bit PNGs.

The four-course indicator uses ten consecutive groups of 18 columns. For each inner tread compare its luminance to each adjacent return with (tread − return)/(tread + return). A group clears the threshold only if the weakest of all six comparisons exceeds .05. The paired score, a ±1 row perturbation, and the longest consecutive run are reported together. It is an engineering criterion for separating bands. A viewer can still have trouble counting the courses.

A second calculation shifts the 18-column window one pixel at a time across the same tracks. The 163 positions overlap and are not independent trials. In the evidence the six failure indices correspond to tread 2 against returns 1 and 2, tread 3 against 2 and 3, then tread 4 against 3 and 4. A window fails if any of the six comparisons falls at or below .05. The scan records the weakest pair in each failed window. The .04 and .06 thresholds are sensitivity checks.

The broad flight uses two checks. [compare.py](compare.py) projects the measured Position and averaged Normal once per water pixel. [access.py](access.py) requires at least 12 of 16 independent refracted paths to enter the flight, or 12 to agree on a particular course for a single-face statistic. The glossy change map is computed in the original linear units. No image-space masks enter any render.

For spatial prediction [access.py](access.py) correlates mean Fresnel weight hitting the search ellipsoid with the original minus treated glossy passes in 120 feature groups, each 18 × 3 pixels. The Pearson correlations are .977 for direct light, −.743 for indirect light and −.087 for their sum. Within the 37,314 broad pixels the corresponding correlations with the local fraction of geometrically accessible weight are .770, −.195 and .072. Thus the loss of direct reflected illumination follows the predicted paths closely. The net response needs the real material, volume and secondary light transport. These are descriptive associations in a single paired frame. They cannot isolate light from an individual object.

The strongest 1,141 broad pixels have at least half the geometric weight on the envelope. Their direct glossy luminance falls by .02291 and indirect glossy luminance rises by .01338 on average. The indirect term offsets about 58% of that direct loss. The result is consistent with the hull returning light. It also includes all other indirect paths. Across the wider flight, changes outside the geometric mask and noisy indirect paths contribute to the mean. Positions where all 16 paths miss the search ellipsoid are a diagnostic group, not a null control.

To flag a new dark stripe [compare.py](compare.py) scans horizontal runs more than four display codes darker and all fully contained 3 × 60 windows with an average drop exceeding four codes. This stated cutoff complements the plates and is not a perceptual standard. The outer strip uses the matching crop of the archived full day as its control. Border denoising can differ from a full-frame render. The analysis retains linear results and places the shadow well inside that border.

## Why the low mist darkens

The water prism projected onto Z = 0 covers x 256.8–952.5, y 313.25–319.07. The inset 3 × 60 scan across that region finds a 4.18-code loss at x 747–806, y 315–317. Searching the whole inner strip reveals a much larger 16.64-code loss at x 754–813, y 304–306. This second location was found after examining the image. All 180 first-surface positions are beyond the low mist bank or are empty background. The raw mean falls from .61474 to .43481, so the loss is already present before denoising.

[banks.py](banks.py) uses the frozen T1 bank centres, ellipsoidal radii, scale and smooth radial taper as an independent geometric check. It ignores folds and fine noise, marches the eye at .10 m intervals in Y and tests rays to the sun centre against the nominal envelope. The fraction shaded in the worst window is zero in both side shelf models and 55.4% of the smooth taper integral for Last shoal. Its centre is (28.8, 93, .98) m, its radii are (9.1, 5.25, .83) m. Across rows 296–319 the predicted and observed linear loss profiles correlate at .922. This is strong spatial evidence for a shadow in the low mist. It is not a measurement of extinction or an attribution of every lost photon.

### Can another placement spare the mist?

Requiring the conservative solar boxes to clear all 11 T1 cells reduces the original 146 admitted positions to 11. The leading 24 m envelope at (47.520, 155, 60.528) m reaches 1.56% of the weighted directions, with only 0.67% on its weakest course. Extending Y to 270 m and length to 84 m admits 392 candidates under the same box checks. The best 60 m member at (100.776, 255, 98.658) m reaches 5.58% overall and 3.86% on its weakest course, below the tested 48 m envelope at 6.68% and 4.60%. These are geometric comparisons on the same tracks. This extended screen protects the 11 local cells, while the thin outer air and sea remain exposed. The larger variants have no rendered result. A negative margin can eliminate a harmless placement, so this is not a general impossibility proof.
