# Why the main oil pocket has a dark ring

The dark band is consistent with refraction and reflection at a gas cavity. A very thin bright outer rim is already present in the [unmodified front arc](plates/host/night-front-arc.webp). At harbour scale a viewer can easily lose that rim. The optical question is which parts of the lamp or room the pocket can show.

The [painting](../art/night.png) gives several bubbles bright outlines against darker amber. [Figure 5 in the darkfield illumination study](https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0116925#pone-0116925-g005) shows the same stationary microbubble under rear, combined and oblique illumination. The dark edge becomes bright with light entering from the sides. Those pictures motivate a test of reflected side light here. The geometry, specimen and microscope in the paper differ from this large, backlit oil sight.

## Independent check on an isolated sphere

At normal incidence the oil–air surface reflects only 3.61% of the power. The other branch can show a bright object **behind** the bubble. As incidence increases, refraction turns this branch away from the backlight. With the instrument's imposed oil index of 1.46945, total internal reflection begins at 42.885° on the oil side. For parallel rays this occurs at an impact parameter of 0.68053 radii, or 4.083 mm on this 6 mm radius cavity. The outer 53.69% of projected area can then show whatever lies in the reflected directions. In a dark housing much of it stays dark.

Three different luminous regions can occur.

- The centre can show the light transmitted through both sides of the bubble. A compact, rounded opening in a large light can produce a rounded **refracted** image here. Its shape and angular size matter.
- A ray can enter the gas, reflect once inside and then exit. For parallel axial illumination the forward solution of `π + 2i − 4r = 0` with `sin r = n sin i` is `b/R = (1 + √(1 + 8n²)) / (4n²)`. This gives 0.611 for the imposed oil index and 0.690 for the aqueous index. [Figure 3 of the diffuse illumination study](https://pmc.ncbi.nlm.nih.gov/articles/PMC8027904/) measured peaks near 0.61 in PEG and 0.69 in water with collimated light. The measurements belong to different liquids and illumination. A broad source changes the profile. This inner feature lies inside the onset of total reflection.
- A genuinely **specular** crescent near the outer edge needs a bright object along rays reflected from the liquid side. [Leifer and colleagues' backlit calibration experiment](https://doi.org/10.1016/j.ces.2003.08.016) traced a bright outer edge to off-axis light reflected toward the viewer. Filling an entire rear panel can brighten the centre while leaving a dark annulus.

## Camera rays in the actual cylinder

[pocket.py](pocket.py) back-projects the frozen hatch-3 camera in millimetres. It traces both cylindrical front contacts at radii 32 and 28 mm, the 6 mm radius void centred at (256, −293, 1341), both rear contacts and the finite opal arc. It follows the direct branch and the first surface reflection separately, excludes intervening cavities on exit and stops at the undisturbed free surface. The pinhole projection of the oil level’s centre matches the host camera to within 0.001 pixel. Doubling the grid from 8 to 16 samples per pixel axis changes the estimates of total reflection and direct lamp access by less than 0.04 percentage points.

| Ideal-ray prediction at the 5120 px gate | Inlet | 30° left |
| --- | ---: | ---: |
| Bubble centre, local crop px | 371.94, 372.31 | 360.94, 367.81 |
| Apparent width × height, px | 26.25 × 18.75 | 26.63 × 17.88 |
| Total reflection, fraction of bubble area | 53.59% | 53.61% |
| Direct branch reaches the opal arc | 33.85% | 27.42% |
| Reflected branch reaches it in the 0.681–0.90 band | 2.26% | 16.21% |
| Reflected branch reaches it in the 0.90–1.00 band | 79.49% | 58.20% |

Impact is the closest approach to the ideal sphere centre along the ray **in oil**, divided by the radius. The mask calculation checks geometric access. It ignores attenuation, roughness, finite polygons, multiple bounces, the raised edge of the free surface and the small metalwork at the panel ends. It does not estimate flux. A direct projected radius measured with a ruler on the print need not equal this impact parameter.

[pocket-meter.cjs](pocket-meter.cjs) uses those independently calculated bands to sample the real [inlet](plates/host/night-front-arc.webp) and [left](plates/host/night-left-arc.webp) renders. Entries are mean L* on the denoised AgX print and mean scene-linear Y on the raw EXR. Each pixel is weighted by fractional area on the 8× grid.

| Arc at night | Inlet L* / Y | Left L* / Y |
| --- | ---: | ---: |
| Centre, 0–0.35 | 67.7 / .488 | 53.8 / .277 |
| Shoulder, 0.35–0.681 | 46.6 / .223 | 37.1 / .178 |
| Inner part of total reflection, 0.681–0.90 | 17.5 / .043 | 21.1 / .068 |
| Thin outer edge, 0.90–1.00 | 55.2 / .295 | 42.8 / .204 |
| Nearby oil, 1.12–1.26 | 69.4 / .535 | 55.7 / .260 |

Within total reflection, pixels with predicted panel access average .320 versus .054 Y at the front and .268 versus .047 Y from the left. The dark band and brighter outer lip agree with the predicted directions. This is a correspondence check against one render per view. The extra paths in Cycles preclude attributing every bright pixel to a single ray.

## What survives a wide shot

At 1600 px across the original frame the largest void spans about 8.2 × 5.9 px. The outer tenth of the radius is only about 0.3 px tall on each side. The two smallest pockets are roughly 2.6 × 1.8 and 2.8 × 2.0 px. At 1024 px the large one shrinks to 5.3 × 3.8 px. These are geometric image supports before pixel filtering, sampling or denoising. The cylinder magnifies the horizontal direction more than the vertical. A round air pocket can look oval in the image.

Each cavity is an inward-facing 24-segment mesh with 15 latitude rings and two end polygons. The smooth normal interpolation and polygonal silhouette differ from the analytical sphere. Their prescribed positions and spherical shape cannot establish pressure, buoyancy, oscillation, coalescence or even whether a real 12 mm bubble would stay spherical. The imposed liquid losses and indices remain those of the [earlier fluid check](LIQUIDS.md).

## Two routes for a highlight

![Exact plan projection of a ray from the rear arc and one from the work lamp](ray-paths.svg)

[The drawing](path_figure.py) selects the sampled inlet ray nearest the admitted reflection's centroid and the transmitted ray nearest the centre of the positive-angle recess. It uses their actual intersection coordinates in plan. The amber ray meets the gas boundary at 57.8°, above the 42.9° critical angle. The blue ray crosses the gas. Mechanical supports and cage wires are omitted for clarity.

For the controlled close views the lens, optical centre and 32 mm camera stay fixed. A 304 × 224 border at a 40960 × 23040 gate gives **eight times the linear sampling** of a 38 × 28 area in the 5120 study. It is rendered at 64 samples with seed 1827. This can resolve a small reflection without sharpening the ordinary shot. It also exposes the limitations of the polygonal cavity.

### Refracted image of a recess

The insert has two shallow recesses at ±18°, a third of the way up the span. On the right recess let `d = ((θ−18)/7.5)² + ((q−1/3)/.047)²`, with θ in degrees and q the normalised height between the seats. This is the actual outline of the thinning on the formed glass. The optical mask selects rays that pass through the gas and reach the lamp. It evaluates d at the nominal cover radius before applying any extra filter refraction. The centre has d < .3. The neighbouring patch has 1.2 ≤ d ≤ 3.

The [filled control](unbored.py) restores both thin areas to the surrounding profile on the **oil insert only**. All other dimensions and material constants remain fixed. [The registered difference](pocket-difference.cjs) tests the centre on the matched EXRs and prints. It measures the second-moment ellipse of the positive change where d ≤ 1.5 and ΔL* ≥ 5, then checks the exact gate pixel containing its centroid after display-linear averaging. This measures a refracted image of a real thickness variation. A bright speck elsewhere in the bubble is excluded.

### A reflected image of the caged work lamp

The [small silvered cell](return_cell.py) fits between the oil and the scale. The 3.2 mm collector accepts light from the actual lamp at (−263, −333, 1383) mm. A second 6.6 mm mirror turns the path into the barrel. Each blank is 16 mm high. Its shallow curvature is a quadratic surface in physical coordinates. The two crescent brackets attach to the scale carrier. The lamp, both mirrors and both tubes stay in place as the eye moves.

[The independent trace](fold_trace.py) starts at the eye, reflects at the gas cavity, exits the oil and glass and intersects both quadratics. It tests a 54 mm radius lamp, the four cage rings as smooth tori, a lower rim, the neighbouring aqua cylinder, the oil barrel and clearance at the rule. The rings are tested every .25 mm over the last 48 mm of travel. This estimates geometric support. It omits surface roughness, actual triangulation of the wire and glass, small frame details, brackets and multiple bounces. The support without the cell lies at a different point on the bubble. An area ratio between those patches would not establish brightness gain.

| Predicted area or location at the 5120 gate | Inlet | 30° left |
| --- | ---: | ---: |
| Clear view of work lamp reflected by the bubble alone, px² | .27 | .22 |
| Same lamp via both mirrors, px² | .92 | .84 |
| Mean impact parameter via both mirrors, b/R | .846 | .710 |
| Predicted centroid via both mirrors, px | 360.73, 373.32 | 351.49, 368.60 |

Every admitted ray through the two mirrors is in total internal reflection at the gas boundary in this ideal geometry. The original reflected lamp paths are below the critical angle. The [meter](fold-meter.cjs) compares the **same predicted image region** with and without the hardware, weighting it by the 16× ray mask. A second check searches a fixed 4.5 × 5.5 pixel neighbourhood for ΔL* ≥ 10 and a raw Y increase ≥ .1. It reports the displacement of the positive lightness centroid from the prediction. This tests where a glint appears independently of the size of the ideal mask.

## Can a change at the seal reach the ring?

[The second ray check](heel_trace.py) follows rays from the dark part of the bubble toward the bottom. It counts a strike on the upper surface of the lower seal at 1278.6 mm, either directly through oil or after one total reflection from the exterior glass. It stops at another cavity. The second branch excludes the rolled foot and its smoothing loops. Other paths, including light transmitted sideways through the heel itself, stay outside the count.

| Predicted area at the 5120 gate | Inlet | 30° left |
| --- | ---: | ---: |
| Test band, 0.681–0.90 | 133.72 px² | 129.38 px² |
| Straight through oil to the seal | 13.64 px² | 12.19 px² |
| One wall reflection | 14.69 px² | 14.34 px² |
| Fraction of band reached | 21.18% | 20.51% |

Doubling the grid to 16× changes the combined fractions by less than .03 percentage points. These are geometric image areas. Long paths through oil can attenuate much of that light. The [surface control](heel.py) puts a warm white Lambertian finish on the upper face of each lower gasket. The cast side, contact width, seat elevation, emitters and fluids remain in place.

The [white-insert control](vessel-plates/night-front-frit.webp) and [porcelain-faced pair](vessel-plates/night-front-glaze.webp) differ only in this upper finish on the two seals. [The registered reading](rim-meter.cjs) uses fractional coverage of the predicted regions at the ordinary 5120 gate.

| Region in the main pocket | Original Y | Porcelain Y | Original L* | Porcelain L* | Change in L* |
| --- | ---: | ---: | ---: | ---: | ---: |
| Direct | .025 | .048 | 9.63 | 22.36 | +12.73 |
| After a wall reflection | .018 | .041 | 8.56 | 19.66 | +11.10 |
| Both paths together | .021 | .044 | 9.08 | 20.96 | +11.89 |
| Whole dark band | .056 | .062 | 17.75 | 21.06 | +3.30 |
| Nearby oil | .340 | .340 | 60.89 | 60.90 | +.01 |

This is a softer amber crescent along the lower arc. The whole bubble remains darker than the oil. The effect survives down to this inspection size, with a much smaller change in the rest of the fluid. The two masks identify regions of the photograph, so the results include any other rays reaching the same pixels.

## Returning light from the edges of the opal

[Two curved cheeks](wings.py) also fit behind the oil. These silvered brass blanks run between the end catches. They aim to return some of the real, extended opal panel to the sides of each bubble while keeping the front of the glass free. A common rake and opposite curvatures form the two sides. There is no input from a fill level, cavity centre or viewing angle.

[The side-path estimate](wing_trace.py) follows rays through total reflection at the gas, out through the two enclosing contacts and onto a cheek. It checks which can then reach a nominal diffuse surface at radius 34.55 mm without crossing the barrel or the arc's shield bead. The cutoff on the angle to the panel normal is a cosine of .05. It omits surface roughness, the small catches, variation of the moulded front radius and subsequent bounces. This measures geometric access, with no energy weighting.

| Region in the inner dark band | Inlet | 30° left |
| --- | ---: | ---: |
| To the diffuser via the scale side | 5.84 px² | 5.63 px² |
| To it via the stay side | 5.06 px² | 0 px² |
| Total share of the band | 8.16% | 4.35% |

The scale-side region overlaps the work-lamp glint. Measuring it against a lamp collector would conflate the two effects. The appropriate control is the same opal core and porcelain seals with no return hardware.

The [front control](vessel-plates/night-front-basin.webp) and [two rear reflectors](vessel-plates/night-front-cove.webp) have identical lamps and liquid. The [left control](vessel-plates/night-left-basin.webp) and [left return](vessel-plates/night-left-cove.webp) repeat the comparison. The instrument keeps the clear front of the oil barrel. Short brass reflections show in the gas space, without the wire from the front collector.

| Rear reflectors, change over the clear front | Inlet | 30° left |
| --- | ---: | ---: |
| Predicted patch Y, before → after | .045 → .097 | .043 → .066 |
| Predicted patch ΔL* | +11.64 | +8.10 |
| Whole dark band ΔL* | +3.00 | +1.52 |
| Nearby oil ΔL* | −.12 | −1.20 |
| Final band vs nearby oil, L* | 20.16 vs 57.13 | 20.45 vs 43.34 |

The cheeks return a little light to the sides. The dark annulus remains. Its lower contrast and the short wet reflections are most useful in a close view.

Replacing the 34.55 mm reference cylinder with [the triangular faces of the actual pressing](wing_mesh.py) tests the sensitivity of the result. The check keeps the same admission angles at the barrel. It tests both shield beads on both segments, rejects a prior strike on the insert, and uses the facing normal of the first triangle reached. It counts only rays present under both choices of quad diagonal at the same sample. Both the dense and the compact pressing give 10.09 px² in front and 5.30 px² on the left. With that smaller dense mask, the measured gains are +11.94 and +8.08 L*. The simplified cylinder slightly overstates the affected area. The conclusion about faint side light holds. The silvered cheek is still treated as a perfect, continuous quadratic and small fittings are still omitted.

### What the return can change in a small print

The [small-print test](rim-meter.cjs) groups the 5120 study into display-linear boxes. It counts a pixel as part of the bubble if the geometric projection covers at least half the pixel area, sampled on the original 8× grid. It then asks how many such pixels gain at least 5 L* in the paired prints. The box grid moves in fifths of a pixel along each axis for 25 alignments. The threshold is a diagnostic choice. None of these 25 alignments is a separate rendered observation.

| Isolated treatment | Gate width | Original alignment | Median count | Range |
| --- | ---: | ---: | ---: | ---: |
| Porcelain, inlet | 1024 | 0 of 15 | 0 | 0–0 |
| Porcelain, inlet | 1600 | 1 of 39 | 2 | 0–4 |
| Rear reflectors, inlet | 1024 | 1 of 15 | 0 | 0–2 |
| Rear reflectors, inlet | 1600 | 3 of 39 | 2 | 1–3 |
| Rear reflectors, left | 1024 | 1 of 14 | 1 | 0–3 |
| Rear reflectors, left | 1600 | 5 of 37 | 5 | 2–7 |

Reflections, light transmitted through the pocket and surrounding oil all enter a coarse pixel. Even the brightest count here cannot be assigned uniquely to a particular ray. In the 1024 inlet the median gain of the **brightest** eligible pixel is 4.45 L* for the cheeks. It would be misleading to promise a legible crescent in that view.

## Two further ways to light the pocket

### Could a silvered floor redirect the heel?

A row of tilted mirror facets might send the strong light behind the foot up the tube. [The floor check](groove.py) starts at the same direct and once-guided rays used for the porcelain control. It reflects them from an ideal face tilted toward the rear, traces the oil and glass and intersects the revolved profile at the foot. The model interpolates adjacent meridian tangents. It then asks whether the ray sees the exposed strip below the pressing. These projected areas refer to the 5120 study.

| Tilt toward the arc | Inlet, heel / with shadow | Left, heel / with shadow |
| --- | ---: | ---: |
| 24° | 5.45 / 2.41 px² | 5.53 / 2.35 px² |
| 28° | 8.31 / 2.66 px² | 8.84 / 2.64 px² |
| 32° | 10.55 / 2.55 px² | 9.86 / 2.15 px² |
| 36° | 9.14 / 1.70 px² | 6.61 / 1.06 px² |
| 40° | 6.02 / .99 px² | 4.08 / .57 px² |

The second number weights a path by the estimated open fraction of a fine groove. At fractional position u from a crest the drop is `u tan(tilt)` in units of pitch. A returning ray with upward slope m toward the arc gains `m (1−u)` before the next crest. With uniform position across the groove, the open fraction is therefore `m/(m+tan(tilt))`. The more promising 32° angle loses roughly 76% and 78% of the projected area. This screening estimate omits groove edges, another bounce, other voids on the return trip, Fresnel losses and roughness. It does not predict the illumination of the actual seal. I kept the tested porcelain facing and did not add mirror teeth.

### Direct light through an oval aperture

The light behind a small hole can be visible through the oil itself. The cylinder can magnify the opening into a broad band. [The angular check](louvre_trace.py) starts at fourteen eyes, the actual inlet and an orbit from −30° through +30° in steps of 5°. It samples 181 positions across 90% of the oil barrel at 253 heights from 12 to 138 mm above the foot. It counts unobstructed rays to the lamp through the paired openings. This examines angular access away from the three review eyes. It omits shading, the edges of the holder and unmodelled bounces.

The [louvred trial](louvre.py) has two oval bores cut through the oil pressing, at the same centres as its dimples. Each clear opening measures 8 × 16 mm within a porcelain ferrule. Twenty-one parallel opal blades span a radial depth of 2.5 mm. Their 1 in 4 slope directs light down into the lower part of the reservoir. At .75 mm pitch and .125 mm vertical thickness, a direct path parallel to the faces passes readily. Horizontal light is at the cutoff. The blades use the same two-flux approximation as the pressed opal at a normal thickness of .1213 mm.

With empty ferrules the model predicts that as much as 51.9% of a row at +25° could see the source through a port. With the blades no unobstructed path remains on this grid through the **ordinary liquid**. Within the bubble the emerging rays can travel at a different vertical angle and reach the opal. The blades themselves transmit and return light. Blocking a straight path alone cannot guarantee an invisible aperture.

| Direct transmission via the bubble | Inlet | 30° left |
| --- | ---: | ---: |
| Empty oval bores, predicted support | 8.47 px² | 5.40 px² |
| Both oval bores with blades | 3.69 px² | 2.32 px² |
| Positive-angle opening alone, with blades | 2.17 px² | 1.80 px² |
| Predicted aspect from a round 8 mm opening | 1.84 | 2.01 |
| Predicted aspect from the 8 × 16 mm oval | 1.30 | 1.48 |

The aspect is the square root of the ratio of the two second moments for the **positive-angle** opening. A round opening would make an elongated image. The taller opening follows the proportions of the relief in the pressing. It partly offsets the cylinder's magnification. The other opening is less favourable from the left, with just .52 px² and an aspect of 2.61. These are geometric image supports before blur. Sampling at 64 subdivisions per axis instead of 32 changes the combined support by .016 and .002 px². At a 1024 px gate the larger inlet patch occupies only .087 px² before filtering. The geometry predicts at most a change to the brightness of a few pixels there.
