# Which part of the ray lost red?

[Turn the sun on the cards](index.html#detail=manifold) · [Move the lamp away](index.html#detail=manifold-lamp) · [Return to the inlet](index.html#view=harbour&mood=day) · [Experiment ledger](LEDGER.md)

**Decision.** Leave Cycles shadow caustics off for the absorbing sea. The following test returned black in a situation where we expect to see bright cards under water. The same test with a small white lamp suggests a reason. The measured absorption tracked the distance between the surface and lamp in air. The measured water depth barely mattered to this part of the attenuation.

This is a calibration of one configuration of Cycles 5.2.6. It is not a statement about manifold sampling in general. Our test uses a smooth refracting surface, a uniform volume and a particular location of the viewer, light and receiver. The [Blender documentation](https://docs.blender.org/manual/en/5.2/render/cycles/object_settings/object_data.html#caustics) specifically warns that the shadow caustic calculation leaves out volume effects and normal maps.

## A grey reference

The [scene generator](bench/manifold.py) puts four diffuse grey cards under a horizontal boundary with index 1.333. The depths are those of the four treads at the Tide Gate. In each image a 24 × 32 rectangle on each card supplies 768 RGB triplets. The eye is orthographic and looks down from air. The roof has geometric normals and no bump. The water contains no scattering. Its three absorption coefficients, in inverse metres, are 0.760, 0.145 and 0.081. The world is black. One allowed diffuse bounce keeps the manifold solver active without feeding reflections between the cards back into this measurement. These direct controls were rendered on the CPU.

The ordinary flat control uses an ideal transparent roof. Ignoring reflection and refraction in this control, light spends a distance `depth / sin(elevation)` on its way down and travels the depth again on its way up. The analytic value and red, green and blue channels in the raw floating-point image agree within 0.00012 in all eight apertures. The open case at each elevation is normalised to a horizontal return of one.

| Raw red, first card at left | 14 cm | 35 cm | 61 cm | 93 cm |
| --- | ---: | ---: | ---: | ---: |
| 8.2°, straight through the absorbing medium | 0.42639 | 0.11872 | 0.02438 | 0.00347 |
| 8.2°, clear refractive surface | 0.31975 | 0.31975 | 0.31975 | 0.31982 |
| 8.2°, same surface with absorption | 0 | 0 | 0 | 0 |
| 8.2°, flat physical prediction with absorption | 0.43727 | 0.29374 | 0.17948 | 0.09789 |
| 37°, straight through the absorbing medium | 0.75337 | 0.49263 | 0.29114 | 0.15240 |
| 37°, clear refractive surface | 0.53057 | 0.53057 | 0.53057 | 0.53069 |
| 37°, same surface with absorption | 0 | 0 | 0 | 0 |

For a clear flat boundary the incident power passes the surface with the unpolarised Fresnel transmission and the returning light has its own near-normal transmission factor. The physical power reference gives 0.57009 and 0.94153 before absorption. Even the measured clear case is lower, numerically close to division by the squared index. Use the clear case as a matched control when assessing colour loss. Keep the absolute calibration failure visible.

The zeros hold through the full RGB arrays within each aperture, including after dilution by 10,000. Moving just the absorption boundary **1 mm inside** the refractive roof still returns black. Moving it **1 mm outside** the roof restores the printed image. Its inward loss at the shallow card implies about 7.00 mm at 8.2° and 1.66 mm at 37°. Those are the distances across the added millimetre of material at the solar angle. They cannot account for the original 14 cm of water. Do not repair a render by moving the boundary.

## A lamp whose distance we know

A directional source is effectively at infinity. We substituted a small white lamp 6, 12 and 24 m from the origin, at 75° elevation. Its radius and radiant power change with distance to preserve angular diameter and nominal irradiance at the origin. Absorption, albedo and card depth stay fixed. For a finite source the useful test is the colour ratio. Geometric spreading and grey factors then cancel.

For unscattered light in a homogeneous medium, [transmittance](https://www.pbr-book.org/4ed/Volume_Scattering/Transmittance) decays exponentially with distance. On a white source and grey target the length inferred in metres is

```text
L_in = −log(red / blue) / (0.760 − 0.081) − L_eye
```

The [independent calculation](bench/manifold.cjs) evaluates the ratio **per pixel** using scene-linear data. It subtracts the known vertical return to the eye. A bisection solve of Snell’s law, with 45 steps, gives the two geometric lengths to the lamp centre from the same pixel centre. Predictions below are aperture means.

| Distance to origin | Shallow card · water | Shallow · air | Shallow · inferred | Deep card · water | Deep · air | Deep · inferred |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 m | 0.1450 | 6.1760 | 6.1760 | 0.9576 | 6.1127 | 6.1127 |
| 12 m | 0.1433 | 12.0870 | 12.0870 | 0.9498 | 12.0419 | 12.0419 |
| 24 m | 0.1428 | 24.0404 | 24.0404 | 0.9480 | 23.9997 | 23.9997 |

With 24 samples and seed 1827, then 37 samples and seed 917, all four measured lengths in the undiluted case repeat within 0.016 mm on the mean. Across both seeds and both full and 4% concentrations, the largest per-card mean absolute difference from the **air** leg is 0.138 mm. This comparison uses the central ray as a reference for a 0.035° source. It measures agreement in a synthetic experiment. It makes no claim to submillimetre accuracy for ocean optics.

The [caustic solve](https://github.com/blender/blender/blob/main/intern/cycles/kernel/integrator/mnee.h), [surface shading](https://github.com/blender/blender/blob/main/intern/cycles/kernel/integrator/shade_surface.h) and [shadow attenuation](https://github.com/blender/blender/blob/main/intern/cycles/kernel/integrator/shade_shadow.h) are separate places to investigate. The observations support the hypothesis that the final shadow segment is attenuated as if it were still in water. We did not instrument the renderer to prove its internal cause.

## Graphics check

I repeated the absorbing 8.2° sun and the undiluted 6 and 24 m lamps on the GTX 980 Ti with CUDA, using the same 24 samples and seed 1827. The sun still returned zero in all four sampled areas. The largest CPU to CUDA difference between the inferred lengths on individual cards was 0.00000053 m. The [check](bench/manifold.cjs) verifies the RGB file hashes and records both sets of results. This is a repeat in two backends of one renderer.

## Which treatment reaches the harbour?

[Day](index.html#detail=crossing&zoom=flight) · [Dawn](index.html#detail=crossing-dawn&zoom=flight) · [Night](index.html#detail=crossing-night&zoom=berth)

The two alternatives in the full scene both leave manifold caustics off. In the first the actual refractive interface handles all paths. The second keeps the same visible surface and adds the [straight shadow approximation, shorter absorption distance and redistribution pattern](FOCUSING.md) together. The [matched check](bench/crossing.cjs) verifies camera, waves, parts, local circuits, samples and exposure as well as the two different material graphs. Each of six images uses 40 samples, seed 1827, a 1,024 pixel camera and five volume bounces in model 13.

| Change in display mean when applying all three approximations | 14 cm | 35 cm | 61 cm | 93 cm | Water beyond |
| --- | ---: | ---: | ---: | ---: | ---: |
| Day | +17.61 | +15.05 | +9.95 | +12.06 | +11.44 |
| Dawn | +5.64 | +5.32 | +5.69 | +6.54 | +4.85 |
| Night | +8.50 | +7.55 | +5.51 | +5.07 | +2.26 |

The wide views make a misleading test of focused sunlight by itself. At noon even the open patch beyond the steps gains eleven display levels. The 9,214 sampled centres over the flight contain 111 near-white pixels at dawn in either image. Different geometry makes this count different from the earlier isolated [sight test](SIGHT.md). The closest buoy has a visible amber reflection between the hull and the dry steps. At night the mean raw Buoys signal in this 44 × 22 water patch is 0.05836 in both prints.

I prefer the first treatment. It restores the darker channel and retains the amber reflection. It still uses a finite path budget, glossy filtering and an indirect clamp. It does not resolve every caustic. The projected test regions refer to a flat mean surface. The actual waves bend rays across their edges.

## Repeat the CPU experiment

Use the Studio working directory. Supply a new directory for the evidence. The routine stops before replacing a camera exposure. The JSON summary can be recomputed against the saved RGB channels and recorded hashes.

```powershell
$script = 'scenes.tide_gate.bench.manifold'
$base = @('--cpu','--air','--vol','5','--diffuse','1','--subdivide','39')
.\run.ps1 -m $script $out @base --angles 8.2 37 --samples 24 --mode open straight clear absorbing openroof split outside thin
foreach ($d in 6,12,24) {
    $lamp = @('--angles','75','--mode','clear','thin','absorbing','split','outside','--dilution','.04','--distance',"$d")
    .\run.ps1 -m $script "$out/r$d" @base @lamp --samples 24 --seed 1827
    .\run.ps1 -m $script "$out/r$d" @base @lamp --samples 37 --seed 917
}
node scenes/tide_gate/bench/manifold.cjs $out
$gpu = @('--air','--vol','5','--diffuse','1','--subdivide','39','--samples','24','--mode','absorbing')
.\run.ps1 -m $script "$out/cuda0" @gpu --angles 8.2
foreach ($d in 6,24) {
    .\run.ps1 -m $script "$out/cuda$d" @gpu --angles 75 --dilution .04 --distance $d
}
node scenes/tide_gate/bench/manifold.cjs $out --gpu
```

The measurement uses 16 solar controls and 30 lamp controls. The direct-only test above is separate from the [forward calculation of sunlight on the steps](SUNLIGHT.md), the [shortcut for shadow rays](FOCUSING.md) and the [rejected baked return](RETURN.md).
