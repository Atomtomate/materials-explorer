# Looking through the tide

[Study](README.md) · [Component](module.py) · [Source of the measurements](measure.cjs) · [Optical model](optics.py)

## What is in the common scene?

A single outward-facing watertight mesh occupies X ±220 m and Y −4…280 m, with its bottom at Z = −13 m. An opaque seabed rises from 11.6 m depth into an apron of shell sand. The submerged flight occupies X 0.9…5 m, Y 2.45…7.5 m. Its seaward edges follow `Y = q + 0.34(X − 0.9)`, with q = 3.23, 4.27, 5.25, 6.10 m. Stars interrupt the pale rule across the blue ceramic. Samples must avoid those stars. Drop the depth rod onto the second limestone slab at **(2.12, 3.98, −0.35) m**.

Objects can straddle the free surface. Leave the external air and the submerged water on opposite sides of the actual mesh. The integrated material uses a white dielectric at index 1.333, a nominal water value near 589 nm consistent with [IAPWS](https://iapws.org/public/documents/cMTlA/rindex.pdf#page=3). One index keeps the bulk comparison independent of salinity, dispersion and temperature. No camera plane, emissive water or scene lights are used.

Five travelling sine components share a dominant heading. Wavelengths run from 0.63 to 3.27 m and phase speed follows the deep-water approximation. This does not model shoaling. The sum of absolute amplitudes is 40 mm. An extra decaying 16 mm disturbance begins at the spring impact. Together they bound the surface by ±56 mm. Mesh waves fade before the offshore grid stops resolving them. A second moving, stretched noise field breaks up the reflected paths at smaller scales without moving the contact line. `scene["tideWaterTime"]` selects seconds at build time. Rebuild the scene for another snapshot.

The [updated brief](../BRIEF.md) places the impact at (−1.17, 19, 0) m. Six overlapping irregular volumes pass through (−3.9, 19, 0) m and spread toward the viewer. Their tops are 66 mm below mean water level. **Aeration** adds scattering (2.25, 2.53, 2.45) m⁻¹ per lobe with phase asymmetry g = 0.32. This is a staged tracer of entrained air at a freshwater inflow. It neither simulates salinity transport nor assigns freshwater an intrinsic white colour. No second water surface lies inside the sea. The plume comparison hides only those volumes, leaving even the impact waves in place. The segmented witness in that crop belongs to the test rig.

## Which numbers have physical sources?

All triples below use the channel order **650, 550, 450 nm**. The first three rows use one spectral sample per linear red, green and blue channel. This makes the loss calculations independently testable. It cannot predict a display colour under an arbitrary spectrum. The last two rows are deliberately chosen linear RGB coefficients.

| Property | Red | Green | Blue | Origin |
| --- | ---: | ---: | ---: | --- |
| Pure water absorption a, m⁻¹ | 0.340 | 0.0565 | 0.00922 | [Pope & Fry (1997), Table 3](https://indico.nikhef.nl/event/5120/contributions/20059/attachments/7839/10911/PopeFry_AppOpt_1997.pdf#page=9), 22 °C |
| Molecular scattering b, m⁻¹ | 0.00071 | 0.0015 | 0.0035 | [Morel & Prieur (1977), Table 1](https://www.ldeo.columbia.edu/~ajit/Papers/Morel%26Prieur1977LO.pdf#page=5), isotropic phase here |
| Dissolved matter plus pure water a, m⁻¹ | 0.37085 | 0.16969 | 0.42456 | Computed from [Ambarwulan §3.2.1, Table 3.1 and following paragraph](https://ris.utwente.nl/ws/portalfiles/portal/313350827/wiwin.pdf#page=54) |
| Harbour a, m⁻¹ | 0.54 | 0.12 | 0.079 | Art direction for the warm-to-cool descent |
| Harbour b, m⁻¹ | 0.032 | 0.105 | 0.125 | Art direction with g = 0.52, favouring forward propagation |

At the Berau river mouth, the January 2009 survey gives coloured dissolved organic matter absorption 0.473 m⁻¹ at 440 nm and signed slope −0.013 nm⁻¹. Use the [exponential approximation](https://www.frontiersin.org/journals/marine-science/articles/10.3389/fmars.2023.1196352/full) with that signed slope. The added term in inverse metres is `0.473 exp(−0.013 (λ − 440))` for λ in nm. This extrapolates the slope to three samples and excludes suspended sediments and living matter. It is a test of dissolved colour based on a real estuary. The spring and the fictional harbour have no measured composition.

## Three different ways to measure light

**Direct paths.** For a homogeneous medium, [beam transmittance](https://pbr-book.org/4ed/Volume_Scattering/Transmittance) is `exp(−(a+b)L)`. In the paths frame, b = 0, the world is black, an orthographic camera looks straight down and there is no reflective or refractive interface. Uniform white targets are just beyond the far volume faces. Subtract the black guard on the right of each target and normalise by the corresponding open target. Read the central 8% of frame width and 10% of frame height for each target. Only this fixture uses luminous test targets. They never enter the harbour.

**Sloping paths.** The plate geometry uses [Snell and Fresnel laws](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission). Solve for the horizontal distance t from the camera to the crossing by bisection. With horizontal target distance r, vertical depth d, camera height h and water index n, `r = t + d t / sqrt(n² h² + (n² − 1)t²)`. This gives the return path. The ideal sunlight leg is `d / sqrt(1 − (cos(8.2°)/n)²)`. For the limestone probes at X = 2.5015625 m, 0.39 m inshore of each lip, the model gives the following values before reflection or light redirected into the view.

| Vertical depth | Refracted return | Ideal two legs | Air-side Fresnel | Direct red | Direct green | Direct blue |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.14 m | 0.205 m | 0.414 m | 25.7% | 78.9% | 91.1% | 91.9% |
| 0.35 m | 0.516 m | 1.038 m | 29.0% | 55.2% | 79.2% | 80.9% |
| 0.61 m | 0.902 m | 1.813 m | 31.7% | 35.5% | 66.5% | 69.1% |
| 0.93 m | 1.378 m | 2.766 m | 33.5% | 20.5% | 53.7% | 56.9% |

**Harbour pixels.** The camera can also receive sky reflection, scattered light and bottom return. The integrated shader lets a straight shadow ray pass with weight 0.81. This keeps submerged objects lit with ordinary scene lights and no caustics solver. For a flat dawn surface that direct shadow path in water is about 7.01d instead of the ideal refracted 1.49d. It can exaggerate warm-light loss and displace shadows. Do not fit the measured pixel values to the ideal two-leg table. Compare the loss-only inlet (a replaced by a + b, b set to zero) and the scattering inlet at fixed beam attenuation. Both retain the separate spring tracer. 

**Focusing check.** The [Cycles manual](https://docs.blender.org/manual/en/5.2/render/cycles/object_settings/object_data.html#caustics) describes shadow caustics with smooth geometric normals and omission of volumes. [Hanika et al.](https://jo.dreggn.org/home/2015_mnee.pdf#page=7) show the technique, and [Zeltner et al., Fig. 14](https://blogs.autodesk.com/media-and-entertainment/wp-content/uploads/sites/162/SpecularManifolds_Sig2020.pdf#page=11) compare a pool with missed paths. The local fixture has a vertical 0.65° sun, an uncoloured single refractive interface, a matte floor at 0.70 m and a submerged orthographic camera looking down. Its three strips are straight, sinusoidal, and sinusoidal shifted right 0.0875 m. The wavelength is 0.35 m and the amplitude 0.012 m. At a 1.4 m gate the expected shift is 1/16 of image width. Average the inner 18% of frame height per strip into a column trace, then minimise squared error over shifts up to half a period. A shift tests position only. The main scene has no painted or projected caustics.

## Audit

The wider contrast check uses the same offsets as the individual probe at tile indices 2…18 inclusive, skipping the four star inlays. Indices begin at zero. This samples 13 centres per band, all left of the principal sun image. Compute the contrast from the two mean luminances. The finite pixel boxes can include mortar or small stones. Comparing with the same samples in clear water helps distinguish this variation from path loss.

The runner uses [Studio’s optical bench](../../../concepts/transport/bench/run.py) for the factory reset and the separate Combined and display outputs. Every reset is followed by `cycles_device.configure`. The uncompressed float32 EXR supplies all photometry before denoising or grading. The visible plates use CPU Open Image Denoise, AgX Medium High Contrast and zero exposure. Controls share a device, seed, samples, path limits, crop and lights within each comparison. The raw hashes, cropped sizes and measured regions are recorded locally. WebP is for inspection only.

For the flat water compare the stone samples against the cobalt edge at X = 2.5015625 m, 0.165 m inshore and 8 mm above its slab. Contrast is (stone − rim)/(stone + rim) using linear luminance 0.2126R + 0.7152G + 0.0722B. Fixed probes do not follow a refracted moving edge. The moving pair uses differences over an area of the shelf, away from the core of the solar reflection. For the plume use a rectangular region near the projected current anchor and a second patch farther in front. Raw differences can contain path-tracing variance, especially near glints. Small differences require additional seeds.
