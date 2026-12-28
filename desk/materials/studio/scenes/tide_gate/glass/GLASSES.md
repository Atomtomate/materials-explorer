# How much colour can a 16 mm wall carry?

[Compare the plates](review.html) · [The fitted glass](REVIEW.md) · [First study](README.md) · [Recalculate the beam](probes/spectrum.py)

A ray from the middle of the star crosses **one 16 mm wall**. A background ray through the pole crosses **two**, separated by 764 mm of air. At 460 nm N-BK7 loses only 0.45% to its bulk on the first path. N-SF11 loses 5.20%. For bare N-BK7 and N-SF11 under D65, most of the brightness difference comes from their surfaces. For the two high-index grades, nearly all the difference comes from absorption.

## Material records

The production crown has a single index of 1.52 and no volume tint. N-BK7 is the close catalogue reference for that choice. The grades below are separate tests. Each row links to the manufacturer's refractive indices and internal transmission table. The order in every triple is **620 / 546 / 460 nm**.

| SCHOTT glass | n at 587.6 nm | Abbe V<sub>d</sub> | n at 546.1 nm | Internal transmission through 25 mm | Calculated absorption in m⁻¹ |
| --- | ---: | ---: | ---: | --- | --- |
| [N-BK7](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/SCHOTT-N-BK7/c/glass-SCHOTT%20N-BK7%C2%AE) | 1.51680 | 64.17 | 1.51872 | .994 / .996 / .993 | .241 / .160 / .281 |
| [N-SF11](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/N-SF11/c/glass-N-SF11) | 1.78472 | 25.68 | 1.79192 | .981 / .978 / .920 | .767 / .890 / 3.335 |
| [N-LAF21](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/N-LAF21/c/glass-N-LAF21) | 1.78800 | 47.49 | 1.79195 | .992 / .993 / .976 | .321 / .281 / .972 |

Use [SCHOTT TIE-35, pp. 2 and 7](https://media.schott.com/api/public/content/110b56518128431b9f3134627d7f4c4e?download=true&v=7661a42a#page=2) for the thickness law and the limits of catalogue values across melts. With length L in metres, α = −ln(τ₂₅)/0.025 and Tᵢ = exp(−αL). Internal transmission excludes all surface reflections.

| Glass | One wall, % internal | Two walls, % internal | Green reflected at one bare face | Direct green through one bare wall |
| --- | --- | --- | ---: | ---: |
| N-BK7 | 99.62 / 99.74 / 99.55 | 99.23 / 99.49 / 99.10 | 4.24% | 91.46% |
| N-SF11 | 98.78 / 98.59 / 94.80 | 97.57 / 97.19 / 89.88 | 8.05% | 83.36% |
| N-LAF21 | 99.49 / 99.55 / 98.46 | 98.98 / 99.10 / 96.94 | 8.05% | 84.18% |

At the pole [Fresnel reflection](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) at each air interface is R = ((n − 1)/(n + 1))². The direct green column uses (1 − R)² Tᵢ and excludes later bounces. Off axis the [concentric path](NOTES.md#a-check-away-from-the-pole) is longer. Turning the camera around the centre by 35° leaves the centre ray normal to the surface.

## Separate what the eye receives

The [independent calculation](probes/spectrum.py) weights the direct beam with the CIE [2° colour matching functions](https://cie.co.at/datatable/cie-1931-colour-matching-functions-2-degree-observer) and either [D65](https://cie.co.at/datatable/cie-standard-illuminant-d65) or [illuminant A](https://cie.co.at/datatable/cie-standard-illuminant-1-nm). These are reference whites. Neither is the harbour sky or the spectrum of the jewel. The colour column compares a white transmitted through the bulk with the same unfiltered white, after matching luminance Y, using Euclidean distance in [CIE L*a*b*](https://cie.co.at/eilv/157).

| Glass | D65 Y, bulk only | D65 Y, both faces only | D65 Y, direct | D65 Y, two walls | Colour shift ΔE76, one wall, D65 / A |
| --- | ---: | ---: | ---: | ---: | ---: |
| N-BK7 | .9968 | .9170 | .9141 | .8355 | .108 / .091 |
| N-SF11 | .9827 | .8458 | .8312 | .6909 | 3.719 / 3.222 |
| N-LAF21 | .9944 | .8457 | .8409 | .7071 | .931 / .768 |

One N-BK7 wall has little colour leverage under either reference. The two high-index grades agree in green within 0.00003 but differ markedly in blue absorption and dispersion. A material switch based on index alone would miss this.

The [tabulated inputs](probes/spectrum.py) interpolate n and log transmission linearly over 380–780 nm in 1 nm steps, holding endpoint values outside the sampled range. Restricting the calculation to the common 405–700 nm interval shifts the one-wall D65 **direct beam including surfaces and dimming** by at most 0.12 ΔE76. That is a sensitivity check on the tails. It says nothing about surface wear or melt variability. ΔE76 here is a comparative measure, with no claimed universal visibility threshold.

## How the plate tests separate the effects

[The grade runner](probes/grades.py) keeps the 55° lozenges, wet seams, bare window, 16 mm wall, target and lighting fixed. It first varies only refractive index with zero absorption. The corresponding runs then enable the catalogue absorption. N-LAF21 borrows the exact N-SF11 green index for the rendered pair so only the bulk changes. Each uses one scalar IOR with three absorption samples. Wavelength-dependent bending is absent.

At unit object scale, [Cycles volume absorption](https://raw.githubusercontent.com/blender/blender/main/intern/cycles/kernel/svm/closure.h#L1338-L1356) uses density times one minus colour. The shell uses a single material with density 4 and colour 1 − α/4. The independent check replaces surface reflection with straight transmission, hides the chart and admits unit radiance from either the cavity or beyond the far wall. Two adjacent central windows test the actual one- and two-wall lengths. These removable bench screens never enter the harbour.

An [independent ray check](probes/beam.py) follows both refractions from the eye to the chart. The 2,710 ice-blue and 8,848 navy centres outside the glare strip remain on the same ink at each index, at least 3.99 mm from the star boundary. Their direct paths depend on the offset b from the centre of the shell. One wall contributes √(R² − b²/n²) − √(r² − b²/n²), with R = 398 mm and r = 382 mm. On the ice sample the mean length is 16.084 mm for N-BK7 and 16.060 mm at the higher index. The smooth check carries each polarisation separately through both faces. The chart images include secondary light and reflections as well.

## The centre and shoulder can use opposite treatments

For the clear 1.52 design, an [ideal single layer](https://www.rp-photonics.com/anti_reflection_coatings.html) wants index √1.52 ≈ 1.233 at normal incidence. The trial uses 1.23 at 111.79 nm, centred on 550 nm. The first study used 1.38 at 99.64 nm. Both thicknesses follow [the quarter-wave rule](https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings/). A [nanoporous organosilicate layer](https://pubs.acs.org/doi/10.1021/la070003q) on glass achieved an effective index near 1.23. The 2.40 trial at 57.29 nm on selected shoulder cuts draws on the measured index of [dense titania](https://pubs.acs.org/doi/10.1021/acsmaterialslett.6c00236) at 550 nm.

| Face treatment on the front wall | D65 Y reflected on entry | D65 Y through the wall | D65 Y with one extra round trip |
| --- | ---: | ---: | ---: |
| Bare 1.52 | 4.258% | 91.665% | .1662% |
| Original outer layer | 1.302% | 94.495% | .0524% |
| Original layer on both faces | 1.302% | 97.412% | .0166% |
| Low-index layer on both faces | .061% | 99.877% | .00012% |

These pole calculations preserve s and p polarization through the two encounters. The last column estimates power in the next internal path. It cannot locate a secondary image. The oblique chart tests a different mechanism, where facets send **multiple direct rays** from one gold band towards the eye.

At 135 and 164 mm ray offsets, [the low-index calculation](review/spectra.json) gives 99.84% and 99.79% direct D65 transmission **where both films are present**. These offsets approximate the longest star tip and the edge of the chart. The 35° camera orbit can move some rays outside the coated cap.

These are dry optical designs. All modelled drops sit beyond the 50° film on the bare shoulder. A [study of humidity and porous silica](https://www.nature.com/articles/srep06595) found the index could rise with adsorbed water. The calculation assumes fixed indices and thicknesses. It cannot establish the stability of a real marine coating under salt, wetting or abrasion.

## A cavity that turned amber

The first calibration failed. On a nominal 16 mm wall of dense flint the blue channel transmitted just 26.55%. A duplicate material on the window had the same optical parameters as the inner face, yet the air gap absorbed light.

| Identical values, different surface slots | Shared shader at entry and exit |
| --- | --- |
| ![False yellow circle where the paths meet different slots](review/plates/meter4-front.grades-splitf.webp) | ![A very pale shell over two unit-radiance screens](review/plates/meter4-front.grades-meterf.webp) |

In each calibration plate a screen left of centre sits **inside** the shell and a second screen on the right lies **beyond** it. The small blue wedge at the top is outside the test screens. The false colour covers the old window slot even with the coating disabled.

The [Cycles 5.2 volume stack](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/integrator/volume_stack.h#L54-L101) matches both object and shader when a ray leaves a medium. The corrected grade fixture uses one material on the entire shell. Face attributes carry the local glass-to-water ratio at 360 wet triangles and the straight shadow loss. Sharp edges keep the original 576 flat faces visually separate while every polygon uses the same smooth-shading flag. The [grade check](probes/grades.py) found zero change to the mesh corner normals. The amber failure above deliberately copies that shader to the outer window alone. The field treatments add no glass volume and need no such workaround.

| Straight ray test | One wall, measured blue | Two walls, measured blue | Worst RGB error in percentage points |
| --- | ---: | ---: | ---: |
| Duplicate slot, N-SF11 | 26.549% | 3.139% | 86.73 |
| N-BK7 | 99.551% | 99.104% | .00016 |
| N-SF11 | 94.798% | 89.867% | .00175 |
| N-LAF21 | 98.456% | 96.935% | .00055 |

The [two windows](probes/measure.py) use 135 and 130 central samples, mean smooth path lengths 16.018 and 32.040 mm. The error is the largest absolute difference of channel means between the render and the prediction on those same rays. At four samples per pixel, early stochastic termination had moved some two-wall means by up to .23 percentage points. The final CPU series retains at least six transparent bounces and four ordinary bounces before that termination test. This is a calibration with unit index and negligible shading variation. It checks the medium and its boundaries separately from the grade chart.

## What the actual chart shows

| N-BK7 | N-SF11 | N-LAF21, matched green index |
| --- | --- | --- |
| ![A dark blue disc with a narrow strip through the star](review/plates/grades-front.grades-b.webp) | ![A stronger reflected strip and a warmer lower sky](review/plates/grades-front.grades-f.webp) | ![The lower sky is cooler, with the same strong strip](review/plates/grades-front.grades-l.webp) |

This is the separate, removable, head-on chart in the real hollow mesh. All five plates use Blender 5.2.6 LTS, Cycles CPU with six render threads, 32 samples, 544 × 544, seed 173, the 25° bench dawn, AgX Medium High Contrast and 0 EV. Chart contrast uses the whole guarded mask, including the strip, with 3,134 bright and 9,165 navy samples. The glare column uses the 424 bright and 317 navy samples inside that strip. RGB means and matched-pixel comparisons use the remaining 2,710 bright and 8,848 navy samples. “Print” means channel averages on the final 0–255 RGB samples. [Try the pairs blind](review.html?pair=glass-grade&blind=1).

| Grade held at its assigned index | Chart contrast | Under glare | Bright star, linear B | Bright star, print B | Navy backing, print B |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Crown, zero absorption](review/plates/grades-front.grades-b0.webp) | .920 | .494 | 3.410 | 242.24 | 67.41 |
| N-BK7 | .920 | .494 | 3.395 | 242.16 | 67.18 |
| [Flint, zero absorption](review/plates/grades-front.grades-f0.webp) | .871 | .333 | 3.209 | 241.13 | 79.00 |
| N-SF11 | .871 | .332 | 3.040 | 239.68 | 76.47 |
| N-LAF21, index held at 1.79192 | .871 | .333 | 3.158 | 240.61 | 78.23 |

**Surface effect.** Holding absorption at zero and raising the index from 1.51872 to 1.79192 lowers contrast under glare from .494 to .333. The navy sample gains 11.6 display levels of blue and the two side reflections become conspicuous. This index change alters Fresnel reflection, refraction and any later bounces. The [smooth beam](probes/beam.py) alone predicts a change in mean interface transmission from 91.69% to 84.55% over the bright sample.

**Absorption effect.** With the index fixed, adding N-SF11 absorption lowers the star’s mean linear blue by 5.26%, close to 5.22% for the independent single pass on those rays. That becomes only 1.45 print levels on the bright sample and 2.54 on navy. At the same assigned index, changing from N-SF11 to N-LAF21 recovers 3.90% in linear blue. The warmer appearance of the lower ridge is easier to distinguish than the change in the bright star. A background path typically crosses two walls.

**Weak result for crown tint.** N-BK7 absorption lowers linear blue by .452% on the star. The bright mean drops by .079 print levels and the navy mean by .228. In the bright sample 2,104 of 2,710 pixels keep the exact same RGB triplet. All the remaining differences are one level per channel or smaller. I could not reliably see that change at normal presentation size.

A second matched pair at seed 317 gave the same .452% linear blue loss to three decimal places. Mean print blue fell .070 on ice and .238 on navy. Of 2,710 bright samples, 2,144 kept the same RGB triplet. Neither seed changed a single channel by more than **one level** on any of the 11,558 sampled centres outside the strip. This is a useful negative finding for the displayed chart. The paired changes are real in the linear data. A different target, path or exposure can make them more obvious.

**Decision.** Keep the existing 1.52 crown for the signal. The extra flint reflections work against the markings, while homogeneous N-BK7 absorption cannot supply the painted blue. The optional [fine rear finish](REVIEW.md#a-hint-of-foliage-beyond-the-tips) deliberately changes how the background reads. It has no claimed equivalence to these grades. The data cover visible light. The jewel's excitation and any ultraviolet transmission are separate questions.
