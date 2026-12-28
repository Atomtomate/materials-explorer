# How much light gets through glass and water?

[Concepts](../README.md) · [Glass on the bench](#glass-on-the-bench) · [Water in a tank](#water-in-a-tank) · [Checking a render](#checking-a-render)

Put a black rule on white paper behind a pane. Follow its edge, then look at the reflected window. A sharp line that moves, a white field that turns green and an edge that dissolves into a pale patch give us three different experiments.

| What changes | First comparison | What to watch |
| --- | --- | --- |
| The rule breaks at the edge of the pane. | Turn a polished plate from face-on to oblique. | Refraction moves the line. Compare its position with the uncovered part. |
| The white paper looks clear through the face but green through the end. | Increase the distance travelled inside the same glass. | Absorption changes the colour of the paper. A reflection off the first face can stay white. |
| A window hides the reading. | Hold the light and camera still. Compare bare and coated faces. | Look for a gap in the reflection over the mark. Check a second angle before choosing the coating. |
| The rule disappears but the pane still lights the desk. | Put the rule against the frosted face, then move it away. | A wider spread of directions can erase detail while plenty of light still passes through. |
| The dark bars in water look milky. | Illuminate the water from the side with the target fixed. | Suspended particles can send light into the view. A dye alone cannot explain a bright shaft. |

## What the Explorer already shows

- **Colour inside the glass.** In the [lamp comparison](../../scenes/inventory/index.html#item=reading-lamp&method=tint), follow the window over the middle star. Putting the blue in the absorbing layer leaves the window pale and deepens the left edge. The [recorded trial](../../scenes/studies/reading_lamp/INVESTIGATION.md#should-the-window-reflection-itself-be-blue) holds the foil and outer profile still. Its coefficients were chosen by eye.
- **A return through the enamel.** In the [optional silver dial](../../scenes/studies/star_glass/examples/vitreous/index.html#lightpath), trace one groove through the zero in 40. Switching absorption off leaves the silver in place. A straight trip down to a backing and back crosses twice the depth of colour. [The earlier dark dial](../../scenes/studies/star_glass/examples/vitreous/README.md#controlled-observations) also had a problem at the buried contact. Inspect that join before weakening the dye.
- **Glare on a hollow shell.** Compare the [bare](../../scenes/studies/star_glass/plates/physics-detail-refraction.webp) and [coated](../../scenes/studies/star_glass/plates/physics-detail-coating.webp) globe between the two upper gold lines. The [cover treatment](../../scenes/studies/star_glass/INVESTIGATION.md#did-a-thin-film-solve-the-glare) reopened that gap at one view. The [frosted lamp](../../scenes/studies/reading_lamp/INVESTIGATION.md#why-keep-the-window-on-the-frosted-glass) uses a diffusing lobe under a smooth coat to suggest a different effect.

These trials compare images. The [globe controls](../../scenes/studies/star_glass/README.md#independent-controls) change the reading, scale and cut. The [lamp controls](../../scenes/studies/reading_lamp/README.md#inspect-and-reuse) change the pose, reach, shade profile and outer finish. The following tests belong on a separate bench. The optical values in the builders are fixed.

## Count the surfaces and trace the path

**At a boundary**, name both materials. At normal incidence the reflected fraction at one smooth, bare dielectric boundary is `R = ((n₁ − n₂) / (n₁ + n₂))²`. A ray entering from air at an angle bends towards the normal in glass or water. Use `n₁ sin θ₁ = n₂ sin θ₂`, with both angles measured from the normal. On the way out into a lower index, a ray above the critical angle reflects entirely. [PBRT explains the angles and Fresnel terms](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission).

**Inside a uniform material**, follow the length `L` of the ray. In an absorbing glass the surviving fraction is `u = exp(−a L)`. At a slant, a single pass through a parallel plate of thickness `d` covers `d / cos θ₂`. When a supplier gives internal transmittance at a reference thickness, use `a = −ln(u) / L` at each wavelength. Doubling a path squares the surviving fraction. [SCHOTT TIE-35](https://media.schott.com/api/public/content/110b56518128431b9f3134627d7f4c4e?download=true&v=7661a42a#page=2) distinguishes internal and external transmittance.

**At the detector**, decide which light counts. For a smooth uncoated plate in air, face-on, the first transmitted beam carries `(1 − R)² u`. Collecting all forward exits, including repeated internal reflections with no coherent interference, gives `T = (1 − R)² u / (1 − R² u²)`. This follows [Rubin, equation 8](https://eta-publications.lbl.gov/sites/default/files/13572.pdf#page=9). Even a perfectly nonabsorbing plate at index 1.51680 passes about **91.9%** this way. The balance comes back out on the source side. Fitting absorption to that 91.9% and then adding glass faces would count reflection twice.

## Glass on the bench

### Can two clear plates bend the same line differently?

Compare two optical grades. The index is quoted at the helium d line, 587.6 nm. The Fresnel column is calculated for one air boundary with air approximated as 1. The last two columns are the maker’s **internal** values for 10 mm. The lower Abbe number indicates stronger visible dispersion.

| Grade | Index `n_d` | Abbe number `V_d` | Reflected | 400 nm through 10 mm | 546 nm through 10 mm |
| --- | ---: | ---: | ---: | ---: | ---: |
| [SCHOTT N-BK7 crown](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/SCHOTT-N-BK7/c/glass-SCHOTT%20N-BK7%C2%AE) | 1.51680 | 64.17 | 4.22% | 99.7% | 99.8% |
| [SCHOTT N-SF11 dense flint](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/N-SF11/c/glass-N-SF11) | 1.78472 | 25.68 | 7.94% | 81.5% | 99.1% |

**First test.** Place a 10 mm plate over half the rule. Use parallel viewing rays at 45° to the normal. Disable absorption, film and roughness. Set only the index to the two values above. In the plane of the back face, the sightline should move from the uncovered position by about **4.73 mm** for the crown and **5.68 mm** for the flint, using `d (tan θ₁ − tan θ₂)`. The emerging rays are parallel to their original direction. Repeat face-on. The shift should vanish even though glare remains. A single index cannot show a prism splitting colours.

### Why is the edge of a clear shelf green?

Ordinary clear and low-iron float can both be soda-lime glass. [Rubin’s window samples, Table 2](https://eta-publications.lbl.gov/sites/default/files/13572.pdf#page=14) use a shared real index of 1.525 at 550 nm and different absorption spectra. For the table below, convert the dimensionless imaginary index `k` to `a = 4πk / λ`, with vacuum wavelength in **mm**. For clear at 650 nm, `k = 8.371 × 10⁻⁷` gives `a ≈ 0.01618 mm⁻¹`. These are calculations for those samples, before reflection.

| Soda-lime sample | 450 nm, 6 mm | 550 nm, 6 mm | 650 nm, 6 mm | 650 nm, 60 mm |
| --- | ---: | ---: | ---: | ---: |
| [Clear](https://refractiveindex.info/database/data/glass/misc/soda-lime/nk/Rubin-clear.yml) | 96.8% | 97.0% | 90.7% | 37.9% |
| [Low iron](https://refractiveindex.info/database/data/glass/misc/soda-lime/nk/Rubin-lowiron.yml) | 99.3% | 99.4% | 97.9% | 81.3% |
| [Green](https://refractiveindex.info/database/data/glass/misc/soda-lime/nk/Rubin-green.yml) | 84.7% | 85.2% | 63.3% | 1.0% |

**First test.** Use two parallel-faced blocks, 6 and 60 mm deep, viewed square on. Keep their front faces level. Compare the same glass at both lengths, then compare clear and low iron at each length. Start with one wavelength at a time. At 650 nm the short paths differ by about seven percentage points and the long paths by 43. If the difference hardly grows, check for a tint applied once per face. Turning a real shelf edge-on is a useful follow-up because it also changes the reflections and reveals the edge polish.

For a stronger colour at a shorter distance, [SCHOTT BG39 filter glass](https://us.shop.schott.com/advanced-optics/en/Matt-Filter-Plates/BG39/c/glass-BG39) has nominal internal values of 93.8% at 450 nm and 13.9% at 650 nm for 1 mm. At 2 mm these become about 88.0% and 1.9%. Keep the first reflection pale. Reserve the colour for light that crossed the filter.

### What else could soften the view?

| Cause | Change one thing | Decision |
| --- | --- | --- |
| [Anti-reflection film](https://www.edmundoptics.com/knowledge-center/application-notes/lasers/anti-reflection-coatings/) | Toggle the [globe’s cover film](../../scenes/studies/star_glass/optics.py) from zero to 111.8 nm at film index 1.23. This is a quarter wave at 550 nm in the film. | Compare the reflected strip and the rule separately. Repeat at a slant. Interference depends on wavelength and angle. |
| [Ground surface](https://www.edmundoptics.com/knowledge-center/application-notes/optics/diffuser-selection-guide/) | Roughen just the rear face. Keep the outside polished. Repeat with the target touching the back and 30 mm away. | A sharp front glint can coexist with a blurred rule. Compare stripe contrast and the light reaching a broad screen separately. |
| [Bubbles or inclusions](https://media.schott.com/api/public/content/187d4f2f847c45a9859cd4e516c21e21?v=46fb26bf#page=3) | Add one air pocket at known depth, then move the eye. Try a distributed scattering medium separately. | Follow the local distortion against the rule. Keep geometry for resolvable bubbles. Use a volume trial for a veil that builds with distance. |

## Water in a tank

Begin with a still, wall-free water volume and a submerged target. At 589 nm, 22 °C and an assumed density of 998 kg/m³, [IAPWS equation 1](https://iapws.org/public/documents/cMTlA/rindex.pdf#page=3) gives an index close to **1.333**. This implies about 2.04% reflection at a normal air–water boundary and a critical angle of 48.6° from the water side. For a later vessel, glass at 1.5168 touching water gives about **0.42%** at the join. A thin air gap introduces two much brighter reflections. Draw the sequence of media before building the walls.

### How much red survives a metre of pure water?

[Pope and Fry, Table 3](https://indico.nikhef.nl/event/5120/contributions/20059/attachments/7839/10911/PopeFry_AppOpt_1997.pdf) measured absorption in pure water at 22 °C. These fractions use absorption alone. They exclude the surface, scattering and light returning from the bottom.

| Wavelength | Absorption a in m⁻¹ | 10 cm | 1 m | 5 m |
| --- | ---: | ---: | ---: | ---: |
| 450 nm | 0.00922 | 99.91% | 99.08% | 95.49% |
| 550 nm | 0.0565 | 99.44% | 94.51% | 75.39% |
| 650 nm | 0.340 | 96.66% | 71.18% | 18.27% |

**First test.** View a [uniformly luminous white strip](EMISSION.md) from directly above. Lower it from 10 cm to 1 m and then 5 m. Use parallel rays and hold the waterline still. Watch red fall away first. If a shallow sample looks intensely blue, check units, the sky reflection and the backing. Then replace the strip with a white floor lit from above. Light now crosses the water twice on a straight return. Keep those readings separate.

### Why can two equally dim beams look different?

In water, absorption `a` removes light and scattering `b` changes its direction. Their sum is the beam attenuation coefficient, also called extinction. The unscattered fraction of a narrow beam is `exp(−(a + b)L)`. A camera can also receive [light scattered into its view](AIR.md#follow-two-paths). The phase function describes the distribution of those directions. [PBRT on scattering](https://pbr-book.org/4ed/Volume_Scattering/Volume_Scattering_Processes) and [beam transmittance](https://pbr-book.org/4ed/Volume_Scattering/Transmittance) give the distinction.

In [Petzold’s tank experiment, pp. 25–27 and figure 14](https://misclab.umeoce.maine.edu/education/VisibilityLab/reports/SIO_72-78.pdf), a suspension raised scattering from 0.009 to 0.544 m⁻¹. Adding dye raised it only to 0.573 m⁻¹, yet total beam attenuation rose from 0.685 to 1.340 m⁻¹. The report labels the comparison 530 nm and describes finite instrument bands and drift. These filtered and treated samples are distinct from the pure water above.

**First test.** Make two deliberately simplified 1 m paths. Give one only absorption of 0.685 m⁻¹ and the other only isotropic scattering of 0.685 m⁻¹. Both leave 50.4% of the original beam unscattered and unabsorbed. Compare a narrow view down the beam and a side view against black. Only the scattering case should light the shaft from the side. Then bias the scattering forward with the same total coefficient. Record the viewing angle and aperture. [USGS explains why particle size, colour, sensor and illumination affect turbidity readings](https://www.usgs.gov/labs/national-water-quality-laboratory/science/science-topics/turbidity). A turbidity reading alone cannot supply either coefficient.

### Where do the bright lines on the bottom come from?

First watch a submerged grid shift through a flat surface from an oblique view. Then shine a narrow source through a single shallow ripple onto a matte floor. Move only the ripple and track the [bright and dim bands on the floor](https://www.pa.uky.edu/sciworks/courses/light/lensy.htm). These caustics redistribute light. Check their position before brightness. [Cycles shadow caustics](https://docs.blender.org/manual/en/5.2/render/cycles/object_settings/object_data.html) approximate the focusing and omit volumes in that calculation. Keep this study separate from the depth measurements. Add the meniscus and vessel walls one at a time afterwards.

### Can the submerged glass almost disappear?

Put a polished crown rod halfway into water. Follow one side of the rod through the waterline. For a second liquid, change only the liquid index to the [room-temperature glycerol value from Gupta and colleagues](https://refractiveindex.info/database/data/organic/C3H8O3%20-%20glycerol/nk/Gupta.yml), about 1.4713 at 589.3 nm. With [N-BK7 at 1.51673](https://us.shop.schott.com/advanced-optics/en/Optical-Glass/SCHOTT-N-BK7/c/glass-SCHOTT%20N-BK7%C2%AE), the normal reflection at the submerged join falls from about 0.42% to **0.023%**. The free surface reflects more strongly. Check both highlights before changing the transparency of the rod. Save the different flow and meniscus shapes for a separate experiment.

## Checking a render

1. **Check the scale.** In the [globe study](../../scenes/studies/star_glass/PHYSICS.md#optical-stack) one scene unit is one millimetre. Divide water coefficients in m⁻¹ by 1,000 for this scale. [Cycles Volume Coefficients](https://docs.blender.org/manual/en/5.2/render/shader_nodes/shader/volume_coefficients.html) accepts absorption and scattering separately. With Volume Absorption, `a = (1 − Color) × Density`. Keep the [Glass BSDF](https://docs.blender.org/manual/en/5.2/render/shader_nodes/shader/glass.html) white for a bulk colour test. Film thickness stays in nanometres.
2. **Check a known path.** The globe borrows N-BK7’s index and uses a designed blue absorption of (0.04224, 0.01512, 0.002496) mm⁻¹ in linear RGB. In isolation, a 5 mm path should pass (0.810, 0.927, 0.988) internally and a 20 mm path (0.430, 0.739, 0.951). Start with index 1 to isolate the volume. Restore the glass faces and compare the external result with the plate equation.
3. **Keep a reference.** Record an unobstructed white patch and an unlit black patch. Hold source, camera, exposure, seed, device and path limits fixed within a pair. Measure the central patch in scene-linear data before grading, denoising or clipping. Subtract the black level and divide by the corrected open-path reading. Repeat with higher path limits and a second seed if the gap is small. A display crop answers whether a reader can see the rule.
4. **Keep wavelengths separate from RGB.** For a numerical check use one wavelength per neutral test. For a colour prediction, combine the full transmission spectrum with the source spectrum and a named [CIE observer](https://www.cie.co.at/publications/colorimetry-4th-edition) before conversion to display colour. Assigning three wavelengths directly to RGB gives an illustration. Record the approximation and recheck the result under a second light.
