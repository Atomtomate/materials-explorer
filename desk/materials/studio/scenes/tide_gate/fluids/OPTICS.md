# What makes the liquid visible?

The main plate puts a wide oil column beside a narrow aqua one. Those widths give different path lengths. To separate colour from width I also made an optical table with two 50 mm samples. The table has no brass, sky, lamp or curved glass. A second camera direction tests the model at 45° with the same samples.

## Inputs

| Part | Reference | What the fitting uses |
| --- | --- | --- |
| Tube | [SCHOTT DURAN tubing, optical properties](https://www.schott.com/-/media/project/onex/products/d/duran-glass-tubing/downloads/datasheet/schott-tubing-datasheet-duran-english.pdf#page=1) | Nominal index 1.473 at 587.6 nm. Single index used for both jackets. |
| Oil | [NIST SRM 1922, Table 1](https://tsapps.nist.gov/srmext/certificates/archives/1922.pdf#page=2) | The certificate gives 1.46945 ± 0.00006 at 589.3 nm and 20 °C, fitted from measurements of a reference mineral oil. I borrowed this for hydraulic oil. Its additives and temperature here are unknown. |
| Aqua | [OIML R 142, Annex 4, Table 4](https://www.oiml.org/en/files/pdf_r/r142-e08.pdf/%40%40download/file/R142-e08.pdf) | The reference at zero sucrose is 1.332986 relative to air at 589 nm and 20 °C. I rounded this to 1.33299 and ignored any change in index from dye. |
| Ruby | [SCHOTT RG630](https://us.shop.schott.com/advanced-optics/en/Matt-Filter-Plates/RG630/c/glass-RG630) | Only the nominal index 1.520 at 587.6 nm is borrowed. The manufacturer's spectral transmission varies with wavelength. Its individual wavelengths would be a poor substitute for RGB channels. |
| Pilot | [Edmund Optics on glass diffusers](https://www.edmundoptics.com/knowledge-center/frequently-asked-questions/optics/windows-and-diffusers/what-is-the-difference-between-ground-glass-and-opal-glass-diffusers/) | A rough transmitting surface spreads incident directions. A white diffusing layer plays a separate role in opal glass. Here a hollow frosted shell covers a shaped, white diffusing button. The button stands in for the opal layer and source together. |
| Backlight | [WIKA transparent gauge, p. 4](https://www.wika.com/media/Brochures-and-flyers/Products_Services/br_level_measurement_en_us.pdf#page=4) and [LGI illuminator](https://www.wika.com/en-nl/lgi.WIKA) | Rear illumination helps locate a phase boundary. This motivates the two light strips, without calibrating their radiance or placement from a product photograph. |

These indices are near the sodium D line. The small wavelength difference and rounding matter especially for the almost matched oil and glass. There is no measured index or spectrum for the fictional instrument. Air is 1. No dispersion, fluorescence or scattering particles in the liquids.

### The colours are authored

| Medium | RGB absorption per metre | Predicted internal RGB at normal incidence |
| --- | --- | --- |
| Oil, 50 mm | 2.5, 24, 85 | .8825, .3012, .0143 |
| Aqua, 50 mm | 105, 17, 2 | .0052, .4274, .9048 |
| Ruby, 6 mm | 76, 1050, 690 | .6338, .0018, .0159 |

For coefficients `a` and distance `L` in metres, the prediction is `exp(−a L)` per channel. This is **internal** transmission, before the faces take their share. [SCHOTT TIE-35, p. 2](https://media.schott.com/api/public/content/110b56518128431b9f3134627d7f4c4e?download=true&v=7661a42a#page=2) explains the distinction. The Volume Absorption node uses density `max(a)` and colour `1 − a/max(a)`. White glass BSDFs keep the reflection of the sky untinted. The five flutes on the actual ruby window span 5–8 mm of absorbing material.

## One boundary per contact

In the gas space, the outer and inner jacket normals point into air. The inner jacket ends at the meniscus. Below that ring the outward face of the liquid is the **only** liquid–glass interface. Its relative index is `n_liquid / n_glass`. At the free surface and the air bubbles the index is `n_liquid`. The BSDF handles reversal on back faces. A face attribute supplies these ratios to a single material on a single closed liquid mesh. This keeps the [Cycles volume stack](https://github.com/blender/blender/blob/blender-v5.2-release/intern/cycles/kernel/integrator/volume_stack.h#L57-L101) consistent if a ray enters through the side and leaves through the top. Each bubble has inward normals pointing from oil into its own void, so the oil stops at the near side and resumes at the far side.

At normal incidence, [Fresnel reflection](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) is `((n₁ − n₂)/(n₁ + n₂))²`. It is about 3.66% at dry glass, 0.249% at the wet aqua wall and 0.000146% at the wet oil wall with these inputs. Even a narrow air gap would introduce a strong reflection. The estimate for oil is particularly sensitive to the assumed grade.

The menisci rise 4.0 mm and 3.2 mm from the oil and aqua centres. The plate shows static wetting profiles chosen to read at a distance. The rig does not solve surface tension or pressure. The six air pockets have radii of 1.8–6.0 mm. Their faceted boundaries remove about 1.55 mL of oil. The geometry test checks adjacency, winding and signed volumes. The dry glass surfaces terminate inside the opaque caps. Only the liquids, the opal shell and the ruby require closed volumes in this construction.

### Why the witness line changes sides

Use a horizontal incoming ray at distance `b` from the axis. The conserved quantity at concentric interfaces is `n r sin θ = b`. Let `R` be the outer radius, `r` the bore radius, `g` the glass index and `n` the interior index. The liquid chord is `2 sqrt(r² − (b/n)²)`. For `b < nr`, the net inward turn and the intercept on a rail at distance `D` behind the centre are

```
turn = 2 [asin(b/R) − asin(b/(gR)) + asin(b/(gr)) − asin(b/(nr))]
x_rail = b / cos(turn) − D tan(turn)
```

| Ray at half outer radius | Interior chord | Turn toward centre | Rail intercept relative to axis |
| --- | ---: | ---: | ---: |
| Wide, air | 45.96 mm | −3.73° | +19.15 mm |
| Wide, oil | 51.59 mm | +20.20° | −0.52 mm |
| Narrow, air | 29.24 mm | −4.40° | +13.97 mm |
| Narrow, aqua | 32.37 mm | +15.07° | −1.18 mm |

The empty bore sends that ray farther out. Either liquid sends it across the axis. At 90% radius the empty bore reflects internally at the inside glass wall, while the filled bore still transmits. The dark wire behind each tube makes this redistribution visible. These figures are analytic, for parallel rays normal to the backplate and an ideal round tube. The harbour camera is above the levels and offset from the columns. [test.py](test.py) prints the calculation.

## Reading the chart

Both views use a white emitting target on black, a 30 mm air gap behind the slab and orthographic rays. All lanes share the same target. From top to bottom they are **open, clear oil, amber oil, clear aqua, dyed aqua, polished glass, rear frost, ruby**. The first liquid pair uses the oil index in both lanes. The next pair uses the aqua index in both. The last three lanes share thickness 6 mm and index 1.52. Only the back face in the frost lane is roughened to .46. This tests the surface treatment in isolation. The assembled dome has both faces roughened.

The wide white field gives a linear RGB mean. The coloured lane divided by its own clear reference estimates internal transmission. Multiple reflected paths and Monte Carlo noise remain. With external angle `a`, [Snell's law](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) gives `b = asin(sin(a)/n)`. A slab of depth `d` has direct path `d/cos(b)` and a displacement in the target plane of `d (tan(a) − tan(b))`. The code locates the first descending half-height crossing near the main edge, then divides the image-plane displacement by `cos(a)` to undo foreshortening. The target-plane shifts predicted at 45° are 22.55 mm for oil and 18.71 mm for aqua. Their paths at this angle differ, so only the face-on result is an equal-path comparison.

Five pairs of 8 mm bars give Michelson contrast `(Y_light − Y_dark)/(Y_light + Y_dark)` with the sampling centres adjusted for the predicted shift. The adjacent broad white field measures directional brightness. A blurred pattern can still pass a great deal of light. This detector cannot establish total hemispherical transmission or assign a grit number.

### Rendered checks

| Normal | 45° |
| --- | --- |
| ![Front view of the eight lanes](plates/square.webp) | ![Oblique view showing displaced edges and reduced contrast](plates/slant.webp) |

The wide edge moves right by different amounts. Thin open seams between the lanes retain the bare target position. Read the line in a clear lane first, then in the coloured lane directly below.

| Slab | Normal, coloured / clear RGB | Oblique path | 45° edge predicted | 45° edge measured, clear | 45° edge measured, coloured |
| --- | --- | ---: | ---: | ---: | ---: |
| Oil | .8820, .3008, .0142 | 57.04 mm | 22.55 mm | 22.58 mm | 22.58 mm |
| Aqua | .0052, .4272, .9047 | 58.98 mm | 18.71 mm | 18.67 mm | 18.68 mm |
| Ruby | .6329, .0018, .0159 | 6.78 mm | 2.85 mm | 2.84 mm | 2.84 mm |

At normal incidence, all three clear edges were within 0.004 mm of the uncovered target. The largest absolute deviation from the single-pass transmission prediction across both angles was .00126, on ruby red at 45°. This is a consistency check on the model. The printed decimal places reflect subpixel interpolation of a straight edge across many rows. Each pixel covers 0.5 mm face-on and about 0.71 mm in the inclined target plane.

| 6 mm glass | White Y, 0° | Bar contrast, 0° | White Y, 45° | Bar contrast, 45° |
| --- | ---: | ---: | ---: | ---: |
| Polished | .919 | 1.000 | .900 | .994 |
| Rear frost | .909 | .556 | .816 | .024 |
| Ruby | .126 | 1.000 | .115 | .998 |

The frosted pane lost almost all bar contrast at 45° while the wide white field still read .816. Through ruby the field darkened but the stripes stayed sharp. The frost edge position in the raw ledger is only a brightness midpoint of the spread. It is unsuitable for inferring an index. The oblique chart also compresses the projected spacing of the bars.

## Pilot and scope

The lamp group has four real emitting surfaces. A white button sits under the frost, one narrow panel sits behind each tube and a slit illuminates the ruby. They share the switch, with authored warm RGB (1, .71, .43) and normalized brightness profiles across each surface. The two rear panels approximate a distributed practical backlight. No optical fibre or light guide carries power from the front button to the panels. The group isolation test measures their **combined** effect. There are no hidden light objects or emissive liquids. Day and a disabled switch remove all four emissions and keep the diffusers in place.

The brass, contacts, sizes, roughness, emission profiles and dyes are artistic choices. The render measures the response of this model. A useful next test would replace the three RGB losses with measured transmission of real fluid samples at two thicknesses, then repeat the oblique test without refitting. A separate light-guide trial could measure how well one remote source lights both levels.
