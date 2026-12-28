# Can an off-camera shelter reveal the steps?

**Keep model-9's registered stair and indigo tile. Leave the shelter out.** The most promising physical prop reduces reflected light locally. From the dock I still cannot trace four separate courses across the flight. The water above the stair loses a little blue, and the prop casts a visible dark streak across the mist below the gate.

This is a separate, reversible daylight experiment. The accepted [water component](../module.py), [turned stair](../turned.py), [indigo facing](../smalt.py) and shared assembly are unchanged.

| Frozen model-9 day | Same daylight with airship |
|---|---|
| ![Open sky over the steps](open.webp) | ![Airship just above the camera aperture](ship.webp) |

Both native crops are 480 × 180 pixels from the same 1024 × 576 inlet camera, x 544–1023 and y 396–575. The complete harbour participates in lighting. A second visual read using anonymous copies found three courses in each crop and slight preference for the original blue. This was an independent qualitative check by another agent.

## What changes in the picture

| Dock measurement | Held | Airship |
|---|---:|---:|
| Sections separating all four courses on display | 6/10 | 6/10 |
| Longest uninterrupted run, fixed sections | 4 | 4 |
| Sections separating all four in the raw image | 8/10 | 8/10 |
| Median of weakest display contrasts | .0567 | .0631 |
| Display contrast at returns 1, 2, 3, 4 | .148, .165, .200, .170 | .153, .172, .212, .181 |
| Mean blue code over the projected flight | 182.04 | 179.93 |
| Blue share there | 40.81% | 40.66% |
| Mean display luma there | 145.40 | 144.51 |

There is a real local gain. Shifting the 18-pixel test window one column at a time gives 82 → 99 passing positions out of 163 on display and 117 → 119 before denoising. These windows overlap. In the fixed groups the same weak pairs on steps 3 and 4 still break the reading. Moving the registration up or down one row gives 5/10 and 6/10 in the control, 6/10 and 6/10 with the airship. The shallowest two mosaics remain identifiable. The deepest mosaic still has effectively zero contrast against its tread.

The numerical test compares each intermediate tread to its two neighbouring faces and requires all six contrasts to exceed .05. It describes local separation, not a count by a person looking at the whole harbour. Blue share uses mean display RGB. The staff changes by −0.007 luma codes on average. In nearby water outside the projected flight the blue share moves from 42.88% to 42.95%, a negligible shift.

## Why the sky is hard to cover

The central stair paths run mainly towards the opening between the towers. The right edge is too far to the side. Among 414,720 ideal reflected paths reconstructed on the actual mesh with the quiet ripples, none passes the right edge by Y = 40 m. On the whole flight only 1.32% of reflected weight escapes that way and none on the deepest face. Raising a sail above the shot helps little nearby. A 12 × 6 m sail at Y = 20 m reaches 0.90% of the central weight.

The larger opening is overhead in the distance. A 48 m royal-blue survey airship centred at **(62.127, 150, 61.846) m** clears the top of the frame by 7.89 pixels. Its full meshes intercept 12.34% of sampled directions but 7.41% weighted by Fresnel reflectance. Both dawn disks, at 22.5°/8.2° and 21°/6.8°, remain clear to the eye and to glints on visible water. Those checks use geometry only. There are no new dawn or night renders.

![Independent inspection of the opaque survey airship in daylight](inspection.webp)

The real prop reduces direct glossy luminance by 8.54% across a second mask of 37,314 flight pixels. Total glossy luminance falls just 2.27% and displayed luma falls 0.61%. Where the hull occupies at least half the estimated reflected weight, indirect illumination offsets about 58% of the direct reduction. The predicted spatial pattern correlates well with the measured direct loss and poorly with the total. The [path plot](directions.png) and [full spatial measurements](footprints.png) show where the change lands.

## The cost below the gate

**Held daylight**

![Control band across the gate](shadow-open.webp)

**With airship**

![Field band across the gate](shadow.webp)

The nominal sea shadow averages a 4.18-code loss in its worst 60 × 3 patch. Just above it the low Last shoal mist bank loses **16.64 codes** in a matched patch, or 29.3% in linear luminance before denoising. A run of 111 pixels darkens by more than four display codes. The shadow coincides with the existing ribbon of mist, which makes the damage easier to see in the measured difference.

![Two measured bands and the geometric mist prediction](profile.png)

Protecting all 11 local mist cells leaves only 11 of the original 146 eligible placements. Extending the numerical search to Y = 270 m and envelopes up to 84 m still gives a weaker candidate, with 5.58% weighted reach against the tested envelope's 6.68% before adding fins or a gondola. These comparisons concern finite candidate families. They do not prove that every possible design must fail.

| Upper gate, control | Upper gate, airship |
|---|---|
| ![Held upper gate](air-open.webp) | ![Shadow in the outer air](air.webp) |

The upper check shows a subtler reduction. Across the 12,283 distant pixels most exposed to the predicted air shadow, display luma falls by 3.55 codes. Across the near structures it falls by 0.38. The silhouette stays clear.

## Physical and render cost

The prop adds two objects, 8,802 vertices, 8,572 faces and nine materials. Counting by installed object gives 992,893 → 1,001,465 faces, an increase of 0.86%. Counting all mesh datablocks gives 1,050,277 → 1,058,849. The frozen assembly includes ten inactive meshes and some instanced data. [The build audit](counts.py) confirms both tallies return exactly to their starting values after removal.

After subtracting the shared queue wait, the stair border took approximately 41.6 s open and 58.6 s with the prop. The horizon and upper-air checks took 47.5 s and 44.7 s. These are single timings on a shared machine and include composition and file output. The paired difference is a measured cost for this run, not a forecast of the full harbour.

## What was held

The test uses the private frozen `joint/model-9/code` copy, all 70 source hashes, the original day camera and sun at 38°/37°, 40 samples, seed 1827, Blender 5.2.6 LTS on CUDA GTX 980 Ti. Focus is chord with the quiet spectrum and sub 4. The water phase, roughness .032, IOR 1.333, normals, chemistry, geometry, mist, staff, lighting and exposure all stay fixed. All eight local light switches are off. Both added meshes retain every ray visibility flag. The paired Position passes agree exactly and the largest Normal component difference is 0.00000030. The open crop matches the original full-day linear RGB to a maximum of 0.00000191.

Only tight borders were rendered. The additional sightline checks use the corresponding pixels from the archived day as their controls. One daylight seed, the specified eye and this wave phase support the decision. Any new composition would need its own camera and solar checks.

[Measurements and sources](METHOD.md) · [Replay and undo](REPLAY.md) · [Decision](report.json) · [Evidence and hashes](evidence.json) · [Tests](test.py)
