# Why the hull and ribbon respond differently

[Return to the study](README.md)

[Cycles evaluates the angular cosine](https://github.com/blender/blender/blob/v5.2.0/intern/cycles/kernel/closure/volume_henyey_greenstein.h#L28-L39) as `μ = (−wi)·wo`. Let **r** point from the eye to a drop and **s** from the drop toward the sun. Incident photons travel along −**s** and outgoing photons along −**r**, so μ = **r**·**s**. Positive g favours continued travel. [PBRT’s two outgoing vectors](https://www.pbr-book.org/4ed/Volume_Scattering/Phase_Functions) explain the opposite sign in its formula. With our μ the Henyey–Greenstein density is `(1−g²) / [4π (1+g²−2gμ)^(3/2)]` per steradian.

At the 25° azimuth, 8.2° elevation sun, the hull ray subtends 22.31°. Changing g from 0.68 to 0.87 cuts the phase density there from 5.83 to 4.31 times isotropic. The far lantern ray subtends 9.76°, so its weight rises from 12.60 to 28.15. These weights apply to the near drift and the two channel strands. The other four banks keep their own g. A weight alone cannot predict a pixel.

[Cycles uses complementary coefficients](https://github.com/blender/blender/blob/v5.2.0/intern/cycles/kernel/svm/closure.h#L1126-L1144) for Volume Scatter and Volume Absorption. Both receive the same density D in m⁻¹ and RGB albedo A. Their sum `AD + (1−A)D` gives neutral extinction D. [Direct transmittance](https://www.pbr-book.org/4ed/Volume_Scattering/Transmittance) is `exp(−∫D ds)`. Changing only g preserves it on **every** straight path, including the noisy strands.

For height, the drift centre lies 0.18 m above or below the ray to (1.8, 14.5, 0.65) m at Y = 8.6 m. The two density profiles reverse along that ray. Both traversals include the complete support before hitting the hull face. Only this named hull ray is used to claim equal optical depth across heights. [The independent calculation](paths.py) integrates the quartic exactly and checks against 1,024 and 2,048 midpoint samples. It also integrates green single scattering from a collimated sun through just this forebank with attenuation on both legs, following [the equation of transfer](https://www.pbr-book.org/4ed/Light_Transport_II_Volume_Rendering/The_Equation_of_Transfer). No sky, remote air, occluders or interreflection enter that diagnostic.

| Ray through the ferry at Y = 14.5 m | Direct T high | Direct T low | Green airlight high, g = 0.68 | High, 0.87 | Low, 0.68 | Low, 0.87 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Keel, Z = 0.49 | 94.60% | 91.58% | .02301 | .01679 | .03665 | .02673 |
| Hull, Z = 0.65 | 92.63% | 92.63% | .03212 | .02374 | .03288 | .02431 |
| Cabin, Z = 1.12 | 91.70% | 99.09% | .03870 | .02972 | .00432 | .00332 |
| Sail height, Z = 1.53 | 97.66% | 100% | .01149 | .00912 | .00000 | .00000 |

Airlight is green radiance per unit green incident irradiance in sr⁻¹. Mid-hull τ is 0.07658936. Settling moves some veil onto the keel. Even at equal τ, the two heights see slightly different self-shadow toward the sun.

## Meter

[The isolated scene](stage.py) keeps a 32 mm camera at (0, −3.4, 1.64) m with a 36 mm horizontal sensor. The lamp centres are 17.45, 38.63 and 64.01 m from the eye. A hydrofoil cutout, gold arcs, enamel markers, a rippled reflector and a layered horizon give the air edges to cross. No common-room geometry or painting is used. At dawn the lamps and cabin use fixed emissive surfaces. The sun has energy 4.8, angular diameter 0.65°, RGB (1, .68, .385). The uniform background is linear (.17, .30, .56).

The crop is 1,152 × 378 px starting at (384, 270) in a 1,536 × 864 render. Blender 5.2.6 Cycles uses the shared CUDA device, 24 samples, seed 173, null scattering, two volume bounces, no clamp and no adaptive sampling. [The runner](study.py) reuses the [controlled bench](../../../concepts/transport/bench/run.py) and saves full-float EXRs before OpenImageDenoise, AgX Medium High Contrast at zero exposure and WebP encoding. No glow is added.

[The meter](meter.cjs) reads Combined before display processing. Y = .2126R + .7152G + .0722B in scene-linear units. The [ledger](measurements.json) gives each rectangle as [left, top, right, bottom) in crop pixels. Divide each window into a 3 × 3 grid, using fewer rows if necessary. Use the median of the cell means for each patch. The ordinary full-window means are also recorded. This limits the influence of rare bright paths. It does not estimate repeat-render uncertainty.

- **Hull contrast** is 1 − Yhull / Yflanks. The two open flanks use the same row. The copper wing uses a separate opening on its left. A larger positive value reads as a darker silhouette.
- **Cabin contrast** is a follow-up check after seeing the hull results. Sample every window and every divider at Z = 1.062 m, then compare the mean of the seven glass readings with the mean of the six bar readings by (glass − bars) / (glass + bars).
- **Ribbon** samples sunlit mist just left of the far lamp. The adjacent gate shadow is recorded separately. Both contain background light. The no-air control reveals that contribution. Differences can also include changes in reflections or shadows.
- **Striped markers** use (Yivory − Yblue) / (Yivory + Yblue) at Z = 0.446 and 0.225 m. The lower blue band avoids the upper gold star. The last marker has only a few rows of samples. A lit lamp pixel includes surface and scattered radiance and cannot be read as direct T.

Two eight-sample previews were rejected. Changing only the world colour property left the active background shader at 0.05 gray. The runner now sets the node, and the meter checks an empty sky patch. One preview ribbon pixel exceeded 1,800 in green. This prompted the block check before the final series. The channel strands were also thinned to let the far lamp appear through the backlight.

## What lights the gate patch

The night comparison holds the field banks, camera, fixed amber windows and three lamps. The cool directional key has energy 0.34 and RGB (.44, .62, 1) at the same angles as the dawn sun. The world is (.014, .029, .081). The isolated spotlight shines from (30.9, 61.6, 6.3) to (13.1, 52.1, 1.6) m with 3,400 W, RGB (.95, .68, .356), 10° full angle and 0.55 blend. This temporary source deliberately crosses the bank from the other side of the proxy arch. The host supplies its own blue-white beam. Only geometric overlap with that host beam is tested here.

The measurement follows the central shaft with a 33 × 9 px window around (882, 126) and an equal window above it around (882, 97.5). In the case called `unlit` only the spot is off. The difference between `beam` and `unlit` tests whether a real incident light can raise radiance in the bounded medium.
