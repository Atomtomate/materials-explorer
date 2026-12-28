# Can an external pump reach the star?

The locked [glass module](../../glass/module.py) uses a crown index of 1.52. Its outward window has a 99.638 nm film with index 1.38. The inner face and the back of the globe are bare. The model names no glass grade, dopant or film compound. Its RGB colour is white and its direct shadow rays use a straight-through loss approximation. A blue pixel cannot say how much ultraviolet light gets in.

## One wall at 365 nm

Use **SCHOTT N-BK7 as a proxy**. Its visible d-line index, 1.51680, is close to the design choice. [SCHOTT’s optical glass data sheet](https://media.schott.com/api/public/content/41e799d0bf874807a0bb8e702fbb75b5?v=54856406#page=1) gives n = 1.53627 at 365.0 nm and internal transmittances of .988 and .971 at 10 and 25 mm. These internal numbers exclude the surfaces.

- In homogeneous material, a straight path of length L metres retains exp(−αL), with α = −ln(.971)/.025 = 1.17715 m⁻¹. A 16 mm chord retains 98.134%. Scaling the rounded 10 mm value instead gives 98.087%.
- [SCHOTT TIE-35, pp. 7–8](https://media.schott.com/api/public/content/110b56518128431b9f3134627d7f4c4e?v=f403887e#page=7) describes medians across melts, a general measurement accuracy around ±0.5%, and a more accurate measurement option. For a deliberately conservative sensitivity test I shifted .971 by ±.005 absolute plus ±.0005 for tabular rounding. The 16 mm result spans 97.78–98.49%. This conditional range omits melt variation, wavelength error, ageing, installation and the choice of glass. A product guarantee would require measurements on the actual material.
- **Counterexample.** [SCHOTT GG400](https://media.schott.com/api/public/content/4c6abc8e7d2b4c5fba6db4aab35949ed?v=1d8e9705#page=2) also lists a d-line index of 1.52. At just 3 mm it retains .9686 internally at 490 nm and .9861 at 550 nm but less than .00001 at **both** 360 and 370 nm. The sheet has no entry at 365 nm. Interpolation across a smooth monotonic stopband would put it below .00001 there too. No unconditional UV bound follows from a visible index.

| One dry 16 mm wall, normal ray | Front reflection | Film absorption | Reaches cavity | Range from bulk sensitivity alone |
| --- | ---: | ---: | ---: | ---: |
| Bare, no film | 4.47% | 0% | 89.56% | 89.23–89.88% |
| T4 window, n = 1.38 and k = 0 | 2.87% | 0% | 91.05% | 90.72–91.38% |
| Fitted film index with k forced to zero | 3.51% | 0% | 90.46% | 90.13–90.78% |
| Same fit including k | 3.50% | 0.32% | 90.17% | 89.84–90.50% |

The [Fresnel calculation](https://arxiv.org/abs/1603.02720) uses coherent s and p amplitudes for a single film and counts only the forward crossing of the thick glass. The bare exit loses another 4.47% **of the power reaching it** for a normal ray. Multiply transmissions. Adding those percentage losses directly would overstate the loss. [uv.py](uv.py) also checks the zero-thickness limit, reverse bare Fresnel coefficients, power closure and total internal reflection.

### What changes in a real film?

[Rodríguez-de Marcos et al., §4.1](https://doi.org/10.1364/OME.7.000989) studied evaporated magnesium fluoride. Their near-UV transmittance did not distinguish the film from its substrate. The small nonzero extinction coefficient here is part of an optical-constant **fit**. The [numerical table](https://raw.githubusercontent.com/polyanskiy/refractiveindex.info-database/main/database/data/main/MgF2/nk/Rodriguez-de%20Marcos.yml#L584-L585) describes a roughly 44 nm specimen made at 250 °C. Linear interpolation between 364.198 and 365.797 nm gives n + ik = 1.431388 + 0.000947i. I used that fit at the design thickness, 99.638 nm. The result tests sensitivity to deposition and absorption assumptions. It is not a measurement of this globe or a claim that the globe has magnesium fluoride on it.

### The later two-face window

The separate model-7c assembly uses a different coating. Each face of the central 50° front cap has index 1.23 and thickness 111.789 nm. The [normal-incidence check](../size/installed.cjs) evaluates the two lossless film reflectances independently of the Blender shader. For either face the single-film amplitude formula gives 2.337% power reflection at 365 nm. By reciprocity both crossings transmit the same fraction at normal incidence. The proxy’s first-pass value becomes (1 − .0233725)² × .981342 = **93.60%**, or 93.26–93.94% in the same bulk sensitivity test. This is a separate estimate. The MgF₂ fit above describes a different index and specimen. The real two-face film’s UV extinction and scatter remain unknown.

## Direct transfer test

[beam.py](beam.py) launches parallel rays over a 320 mm square at the original or revised jewel. It tests each path against the actual local mount, polar rods, scale, wire, shell and cut geometry. The entrance and exit normals come from the smooth corner normals or flat facets of the frozen triangles. Snell refraction uses the proxy index. Each ray carries its two incidence angles, measured glass chord and first-pass energy. The two polarization weights rotate between local incidence planes. The window film contributes only at triangles assigned to the window.

An opaque test blade occupies the plane V = −520 mm from U = −250 to +250 mm and Z = −270 to 0 mm in instrument coordinates. Ray–rectangle intersection tests the physical location before the shell. With the source raised 6°, rays travel **downward** toward +V. First the blade stays fixed. Then it moves up 520 tan(6°) = 54.65 mm to meet the ray aimed at the centre.

![Transmission to the wider crown with three blade positions and two beam directions](blade.png)

The drawing shows the incident beam plane, with one sample per cell. The horizontal interruption comes from the hoop. For the readings, classify each ray by its **hit point on the jewel**. Sum the transmitted fractions and multiply by the grid pitch squared. The resulting area in mm² gives the delivered energy divided by uniform incident fluence on the beam plane. Each percentage below uses the open value for that half and angle. For example, the wider stone’s lower half receives the equivalent of 5,860 mm² through the fixed edge out of 7,505 mm² with the blade absent.

| Crown · 288 × 288 rays | Level beam, fixed blade | Raised source, fixed blade | Raised source, blade up 54.65 mm |
| --- | ---: | ---: | ---: |
| Original, upper half | 100% | 100% | 90.9% |
| Original, lower half | 0% | 80.6% | 0% |
| Wider, upper half | 100% | 100% | 91.2% |
| Wider, lower half | 0% | 78.1% | 0% |

Zero means that no sampled lower ray got past the edge. For the wider crown under a level beam, the blade admits 3,998 mm² on each side of the upper half to rounding. These are the two regions assigned different time laws in the [original timing study](../README.md#what-survives-switch-off). The earlier binary mask is plausible under parallel, level illumination. At 6° the fixed blade would strongly excite both lower quadrants if they absorbed like the upper ones.

**Resolution and placement.** Halving the grid to 144 × 144 changes the wider crown’s fixed-edge lower fraction at 6° from 78.1% to 77.0% and the corrected upper fraction from 91.2% to 91.1%. An independent projection of the two edges onto the saved 288² bundles reproduced all eight binary aperture maps. Splitting each 1.111 mm boundary cell at its projected edge gives 78.0% at nominal height and 76.9–79.0% for ±1 mm of blade movement. This [placement test](placement.json) treats each cell as uniform and assumes that motion well below the equator affects only lower hits. It probes sensitivity to alignment. A finite source, scattering or retroreflection can light a deeper shadow.

## What actually crosses a wall

| Wider crown, blade absent | Front film on arriving rays | Mean forward fraction per hit | Relative to the same bare jewel | Hits on planar back |
| --- | ---: | ---: | ---: | ---: |
| Level front beam | All | 91.09% | 89.93% | 0 / 14,391 |
| Front source raised 6° | All | 91.09% | 85.52% | 0 / 13,659 |
| Dawn direction | None | 89.54% | 72.67% | 7,433 / 10,122 |
| Day direction | None | 89.55% | 86.27% | 5,193 / 10,305 |

The first percentage averages transmission over paths reaching the stone. The second divides the total delivered energy by the energy the stone would intercept alone at that angle. Refraction and hardware interception change which rays qualify. The dawn and day beams approach from behind. Their large difference in total delivery cannot be attributed to the front film. The [full results](transfer.json) include both designs, both resolutions, all four film hypotheses, incidence ranges and wall path lengths.

Dawn and day use the local directions of the frozen 22.5°/8.2° and 38°/37° keys. They are directional probes of the local hardware. The test assigns no UV content to a Cycles sky or sun and assumes no remote shade. It ignores microfacet broadening, diffuse scatter, multiple returns and routes through a water droplet. It stops at the stone. Actual uptake needs its absorption spectrum and depth, pump irradiance after atmospheric attenuation, charging history, temperature, efficiency and the emitted spectrum. No part of this test powers the daytime field or changes the earlier normalized [time illustration](../README.md#what-survives-switch-off).

**Next measurement.** Compare 365 nm irradiance at the two upper and two lower locations with the actual wall removed, then with matched bare and coated walls, first dry and then with droplets. Record beam angle, bandwidth, detector acceptance and dark current. Measure both reflected and transmitted energy to separate coating absorption from reflection and scatter. Only then measure the stone’s spectrum and decay under a recorded, fixed dose and temperature.
