# Which colours could a measured sample support?

Both the public instrument and the optional cartridge keep the same authored liquid colours. This independent calculation asks how those choices compare with two **measured reference samples**. No sample was measured in this instrument. The numbers at 36 and 56 mm are extrapolations along the central liquid chords. The outside diameters of 42 and 64 mm also include two glass walls.

## Oil and dyed water

[Lopez et al., Sensors 18 (2018), article 2015, Table 5](https://www.mdpi.com/1424-8220/18/7/2015) list transmission and reflection for a fresh Klüber oil. Section 3.2.1 describes the LAMBDA 850 spectrophotometer and 1 mm cuvette. This is a lubricant proxy. Its chemistry and temperature cannot be assumed to match an operating hydraulic circuit. [Scott Prahl's water measurement](https://omlc.org/spectra/mb/mb-water.html) used a 10 µM methylene blue solution and a 1 cm quartz cell. The three wavelengths below are samples of a spectrum. They are compared with RGB for orientation only.

| Wavelength | 1 mm oil T | Oil R | 10 µM aqueous dye ε, L mol⁻¹ cm⁻¹ |
| --- | ---: | ---: | ---: |
| 614 nm | .9126 | .0616 | 38626 |
| 530 nm | .9035 | .0614 | 3461 |
| 460 nm | .8836 | .0584 | 1500 |

Taking the red channel as reference removes a common multiplicative loss from the oil cell. With approximately neutral windows and negligible path-dependent scatter, the selective attenuation is `−ln(Tλ/T614)/0.001`, giving **0, 10.02, 32.29 m⁻¹** relative to red. This discards absolute absorption. Raising total cuvette transmittance to the 56th power would repeat the loss at the windows. As a sensitivity test, dividing each T by 1−R before normalisation shifts the blue estimate to 35.70 m⁻¹. The two estimates are conditional on different interface assumptions. Their spread is not a confidence interval.

For the aqueous dye, `a = 100 ln(10) ε c` in m⁻¹ with c in mol/L. At the published concentration this gives **88.94, 7.97, 3.45 m⁻¹**. A path L gives `exp(−a L)`. This estimates dye absorption in solution. There is no separate fit for solvent losses, impurities, scattering, aggregation or temperature.

| Model | 36 mm | 56 mm |
| --- | --- | --- |
| Klüber proxy, relative to red | 1, .697, .313 | 1, .571, .164 |
| Same proxy with reflection adjustment | 1, .692, .277 | 1, .564, .135 |
| Authored oil, relative to red | 1, .461, .051 | 1, .300, .0099 |
| Methylene blue proxy | .0407, .751, .883 | .0069, .640, .824 |
| Authored aqua | .0228, .542, .931 | .0028, .386, .894 |

At the 56 mm oil bore the authored blue-to-red ratio is only .0099. The proxy gives .135–.164 under the two assumptions. The strong amber is an intentional departure to keep the painting's palette. The 36 mm aqua column attenuates red and green more than this reference solution. A ray at 75% of each outer radius crosses 45.49 mm of oil or 27.16 mm of aqua in an ideal horizontal section. In these shorter chords the first proxy passes .230 blue relative to red and the second passes .089 red. [liquid_proxy.py](liquid_proxy.py) reproduces these calculations with standard Python.

## What makes these liquids different from the ruby?

Absorption alone does not identify a fluid. At a fixed index, shape and attenuation coefficient, the same transport equations apply to a solid glass. Here the jacket continues above an independent free surface. The two wet walls, two gas spaces and curved rims alter the sight line. The cavity surfaces remove absorbing path and refract or internally reflect passing rays. The ruby instead has a solid fluted profile with a fixed 5–8 mm thickness and no wet contact.

The six voids are stationary polygonal approximations to spheres with prescribed centres, radii and inward normals. The matched no-bubble control isolates their optical contribution at one pose. Their positions do not constrain buoyancy, fluid motion, pressure, foaming, wetting dynamics, air fraction over time or dissolved gas. The menisci are imposed surface profiles. A carved solid containing identical cavities and interfaces could produce the same still image. A physical discrimination test would tilt the fixture and observe motion and relaxation of each interface.
