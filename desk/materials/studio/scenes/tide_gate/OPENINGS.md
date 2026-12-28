# Moving the light

Two tests change a source. The first changes the directions from which skylight arrives. The second changes the strength of the small maintenance light under water. Both use the thirteenth assembled harbour, a fixed eye on the dock, 1024 × 576 pixels, 40 samples, five volume bounces and seed 1827. The lamps are dark in daylight. Both tests retain the refracting water used in [the shadow comparison](MANIFOLD.md).

## A sky behind the observer

Compare [day](index.html#detail=sky-light&zoom=east), [dawn](index.html#detail=sky-light-dawn&zoom=west) and [night](index.html#detail=sky-light-night&zoom=west). Try the upper shoulders of the globe. Check the ivory at the left of the jewel and the water below the boat afterwards.

The original broad opening in the west has bearing −134°, elevation 32° and a width parameter of 0.75. Split it among ten spherical Gaussians with a narrower range of widths towards the bright centres. One broad component retains 24.5% of each colour. The sky is a real directional environment. Specular, diffuse and volume paths all see it. No lamp was added and the physical cumulus clouds keep their density. The [high cloud function](high_air.py) and [ten directions](cloudlight.py) give the full RGB specification.

With a unit axis **u** and a unit direction **d**, the angular function is exp(−k ‖d−u‖²) where k = 1.583 / width². Put z = d·u. Its integral over the sphere is the integral of 2π exp(−2k(1−z)) from −1 to 1, equal to π(1−exp(−4k))/k. For each of the three colours multiply each new amplitude by the original integral times the assigned fraction divided by the new integral. The fractions for each colour sum to one.

Preserving the directional integral of radiance leaves plenty of scope for change. For irradiance on a plane, weight each direction by the positive part of the cosine to the plane normal. See [Pharr, Jakob and Humphreys, Working with radiometric integrals](https://pbr-book.org/4ed/Radiometry%2C_Spectra%2C_and_Color/Working_with_Radiometric_Integrals) on integration over directions and [Accurate diffuse lighting from spherical Gaussian lights](https://gpuopen.com/download/Accurate_Diffuse_Lighting_from_Spherical_Gaussian_Lights.pdf) on the hemispherical problem. The [independent calculation](bench/cloudlight.py) uses a direct sum over a Fibonacci sphere.

| Receiver in open space | Red ratio | Green ratio | Blue ratio |
| --- | ---: | ---: | ---: |
| Entire sphere | 1 | 1 | 1 |
| Up | 1.121 | 1.137 | 1.174 |
| Facing the pilot, −Y | 0.938 | 0.844 | 0.754 |
| East, +X | 10.889 | 11.244 | 11.234 |

These are incident ratios for the one redistributed component, without any scene geometry or other sources. Initially the east face saw very little of it. With 1,048,576 directions the numerical integral differed from the analytic value of 1.11631272 by less than 2 × 10⁻¹⁰ in each channel. Across all plane readings and the three strengths, the maximum absolute difference from a second calculation with 262,144 directions was below 1.5 × 10⁻⁸. The middle strength of 45% is an angular calculation only.

| Mean printed lightness | Left shoulder | Right shoulder | Jewel window | Water below the boat |
| --- | ---: | ---: | ---: | ---: |
| Day | 152.58 → 155.62 | 144.02 → 147.14 | 132.24 → 132.24 | 107.94 → 108.89 |
| Dawn | 126.55 → 130.34 | 107.92 → 111.66 | 130.33 → 130.33 | 77.82 → 79.07 |
| Night | 46.76 → 50.49 | 64.94 → 66.08 | 91.69 → 91.74 | 39.33 → 39.64 |

**Keep the separated openings in the next fitting.** I like the cooler rim above the ivory at night. The dawn change is just visible on the two upper curves. The new openings still leave much of the globe smooth. The reflected directions used to place them come from a simple smooth sphere. The rail, actual curved glass, solid surroundings and surface finish are present in the print. A fine point of direct sunlight on the right makes its linear mean a poor proxy for the brightness of the whole patch. The three crops cannot establish a preference between tiny differences in pixel values.

## The submerged inspection light

Compare [off, standby and full on the new landing](index.html#detail=lamp-return&zoom=slot) with [the first grille at dawn](index.html#detail=inspection-dawn) and [the open hood at night](index.html#detail=inspection). Read the [lamp study](water/lantern/README.md) for the fitting. The latest bearing is 21° and the elevation is 8.2°. The [sight](SIGHT.md) admits the sun through the brass arm. None of the three buoy lights change. The opal remains ten centimetres below the water, behind the same vanes, with one control for its emitted radiance. Its area times strength is 0, 8.5 or 68 in the fixture’s relative units. These are not watts.

| Projected area | Off | One eighth | Full |
| --- | ---: | ---: | ---: |
| Upper step, 14 cm | 151.59 | 151.66 | 151.67 |
| 35 cm | 152.95 | 153.13 | 154.45 |
| 61 cm | 134.24 | 135.34 | 141.89 |
| Deep step, 93 cm | 115.58 | 117.57 | 129.26 |
| Stair, 9,214 pixels | 134.25 | 135.33 | 141.67 |
| Buoys pass on stair, raw Y | .00671 | .00991 | .03256 |
| Wet oak | 112.40 | 112.41 | 112.44 |
| Near-white on stair | 109 | 109 | 111 |
| At least one channel at ceiling, stair | 99 | 99 | 97 |
| At least one channel at ceiling, whole view | 4,888 | 4,890 | 4,888 |

The means use a weighted sum of 8-bit RGB display codes except where marked raw. Near-white means 248 or higher in that sum. The separate ceiling check reads all three 16-bit channels of the original PNG and counts a pixel once if any reaches 65,535. From dark to full, 12 new pixels reach the ceiling and 12 others leave it. Equality of totals does not imply equality of locations. Small changes outside the lamp’s reach include sampling and denoising variation. The stair masks are predictions through the mean surface. Individual ripples move the image.

**Keep full power at dawn and night.** I prefer the turquoise between the two warm reflections. The 93 cm strip gains 5 red, 16 green and 14 blue levels. The upper step hardly benefits and the two deepest means grow closer. The [short wave comparison](index.html#detail=lee) shows why raising the mean cannot guarantee a legible edge. The daylight circuit remains off. The separate viewing angle should carry the task of counting the four courses.

## Replay

The evidence root is `D:/Constellate-render-cache/TideGate/joint`. Use the frozen `code` in each named directory for new renders to an unused location. Keep existing measurements intact. The model-13 records are `dawn-inspectionoff`, `dawn-inspectionlow`, and `dawn`. Substitute only the inspection flag in the craft list. For the sky, compare each base hour in `model-13` with that hour in `lobe-1`, which adds `cloudlight`. The latter snapshot adds the selection and shader code. The comparison checks the other construction records, lights, samples, camera and geometry counts. The source change is limited to five reviewed files.

From Studio, `python -B -m scenes.tide_gate.bench.cloudlight NEW-FILE.json` performs the angular test. On a working copy of the records, `node scenes/tide_gate/bench/watches.cjs ROOT lamp day dawn night` rebuilds the meters. The [meter](bench/watches.cjs) verifies each image, source pass and exposure receipt at collection. It repeats the checks and reprojects the area masks when the reader is built.
