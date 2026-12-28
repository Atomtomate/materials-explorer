# Which wavelengths obscure the steps?

## What is held

The [day painting](../../art/day.png) supplies the visual target. I counted soft blue and warm edge detail as secondary to the larger sequence of pale stone, shadow and stone. The [full daylight photograph](day-inlet.webp) is the original model-13 host render. It contains two distinct **dry** blue courses behind the staff. Neither is one of the submerged faces.

[run.py](run.py) builds the unmodified model-13 snapshot from a private copy and then changes only the input to the existing short-wave bump. All daylight comparisons have the original 32 mm lens and 36 mm horizontal gate, eye at (0, −3.4, 1.64) m, aim (0, 15, 1.8608) m, exposure 0 and AgX Medium High Contrast. The source options include `--dawn-key 21 8.2`. Day therefore uses the frozen 38° / 37° sun while dawn uses 21° / 8.2°. The turn, star inlay, indigo returns, pale limestone, plants, tally marks, staff and pressure lamp stay in place. All eight local lighting circuits are off for day.

I chose **`--water-bend` enabled**. The glass remains connected directly to Surface for every light route. The straight .81 transparent shadow override is disconnected. There is no focusing map or analyser. Refractive caustics are enabled with the original sampling and glossy filter. This does not guarantee noise-free caustics. The comparison concerns the dock image under this renderer.

The index is 1.333, roughness .032 and distribution Multi-GGX. The held stylised RGB coefficients are absorption (.760, .145, .081) m⁻¹, scattering (.025, .064, .100) m⁻¹ and anisotropy .52. Both volume and moving mesh are the originals. The 21 exterior fetch terms and the ordinary distant chop are left connected. Everything is graph input in world metres. There is no ray type, eye position, screen-space mask, material tint, additional lamp or displacement in any intervention.

## Which surface is moving

The five broad components in `water/module.py` are 0.63 to 3.27 m long with amplitudes 3 to 16 mm. The independent random-phase RMS slope from these coefficients is .0541 before mesh interpolation. The rendered boundary is the actual triangulated surface. Its positions, vertex normals and loop triangles are exported to the D drive and checked by digest. No broad-wave phase or vertex changes between comparisons.

The camera looks through a different layer of detail in `focusing.fine`. There the 21 original quiet components each contribute

`a sin(kx X + ky Y + phase + t sqrt(9.81 k))`, with `k = 2π / wavelength`.

The shader multiplies the sum by 100 and applies a 0.01 m [bump distance](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/svm/displace.h). Its strength is one in the original. The short wavelengths span 44–143 mm. Their slope contribution in quadrature is `sqrt(Σ (a k)² / 2) = .064`. The two independent banks together would have an RMS slope of .0838. Any phase can differ locally. This is a slope budget, with no inference of wind speed.

The dry return uses the original arc profile. Its signed coordinate is `Q = Y + 1.02 (X − 0.9)`. The first dry edge runs from (4.330, 6.9314) to (7.270, 3.9326) m at Q = 10.430 m. Its dry top is at Z = .122 m. The second edge starts at Q = 12.330 m and reaches .278 m. The apron beginning at Q = 9.291 m stays below the water, with its exposed top no higher than −.117 m. I exclude that apron as a shelter for incoming surface waves.

## Three different interventions

![Two world-space supports with the same four treads and measurement tracks](plan.png)

**Local limiting case.** [bound.py](bound.py) drives only the Strength socket on `Local capillary ridges`. Let S be cubic smoothstep clamped between the endpoints. A band has the form `S(a,b,z) × S(d,c,z)`. With ramps in X of (−.43, .22, 5.25, 6.37) m and Q of (1.45, 2.85, 9.45, 10.43) m, strength equals one minus the product of those two bands. All 2,160 central checkpoints lie inside the full suppression region. At the submerged receivers the short slopes therefore disappear locally while the five swells, surface roughness and true glass remain. This is a maximum suppression test. It sets no bound on image contrast.

**Which directions meet a wall?** Because the host phase advances with a plus sign, propagation is along **−k**. [optical.py](optical.py) traces from the actual mesh intersection towards **+k** and intersects the plan of the lower course, the upper course and the eight straight segments approximating the curved return in `causeway.py`. Weight each observation by (a k)². With no distance cutoff, 15.85% of the incoming slope variance at the central checkpoints strikes some dry stone. The straight first face alone intercepts 13.28%. Even a complete veto of all intersecting waves leaves .0587 RMS slope. The portion within 10, 15 and 20 local crest heights is just 0.69%, 5.90% and 11.78%. Those distances test geometry, without claiming a particular recovery length.

**Directional test.** [directional.py](directional.py) acts on the 14 positive-Q components by linking their original amplitude sockets. Seven components travelling across or away from this face remain unchanged. The effect tapers to zero before the open channel. For unit upwave direction (s,c), rate b = c + 1.02 s, and distance r = (10.43 − Q) / b, the transverse distances inside the projected tips are

`L = b (X − 4.33) + s (10.43 − Q)` and `R = b (7.27 − 4.33) − L`.

Both tip factors are cubic ramps from −w to +w with w = √(λ max(r, λ) / 2). The shape uses the transition length of the [Sommerfeld and Penney–Price breakwater solution](https://ic-coast.com/tools/diffraction/) as a scale. Past a real tip, [diffraction spreads waves into a geometric shadow](https://coastalengineeringmanual.tpub.com/Part-II-Chap7/Part-II-Chap70009.htm). The shader is a smooth amplitude approximation. It does not solve the full complex diffracted and reflected wave system.

The depth of the shadow rises over the first .23 m, then relaxes from one to one and a half face lengths (4.20 to 6.30 m along a wave). The minimum amplitude factor is .15. These are deliberately generous design choices, retaining a direct half-shadow near the tip and allowing for unresolvable spreading. The experiment is tied to the first face. It does not extend an opaque screen along the entire curved walk. Across the 2,160 central samples the predicted slope is .05926, compared with .064 originally.

**Compact alternative.** [pocket.py](pocket.py) tests reduced local wind action across the upper landing. It drives a single bump Strength input with 16 nodes. This treats the local RMS reduction as a common slope factor for the 21 components. Their incoming directions retain their relative strengths. Its wind is assumed to blow perpendicular to the wall, inland. With A = √(1 + 1.02²), let d = (10.43 − Q) / A and u = A (X − 4.33) + 1.02 d. These coordinates are perpendicular and parallel to the stone in metres.

The projected upper edge covers u = −.3241 to 3.6326 m. The side feather extends two upper crest heights either side of each endpoint. The ramp in d starts at zero, reaches full strength by .834 m and recovers over d = 4.7859 to 7.0099 m. The envelope's maximum slope reduction is 20%. Its rectangular support is 35.53 m² before the ramps and existing material and quay masks. The integrated taper is equivalent to 21.69 m² at the full reduction. No camera data are required for installation or for the taper.

## Why test 20%?

[Markfort et al.](https://agupubs.onlinelibrary.wiley.com/doi/abs/10.1029/2009WR007759) studied wind shelter behind canopies and a bluff using models and field data. Their shear recovery extended of order tens of obstacle heights. A finite .278 m stone edge is a different scale and shape. I chose 22 to 30 heights from the upper edge as a sensitivity range. There is no measured wind or fetch here. [Uz et al.](https://agupubs.onlinelibrary.wiley.com/doi/full/10.1029/2000JC000643) found directional, frequency-dependent responses to changing wind. A reduction in incident wind cannot instantaneously remove waves already in the water.

[wind.py](wind.py) checks the order of magnitude using an ideal halt in local input. A wave can travel across the wind corridor from either side. Trace back along each direction to its first crossing of a corridor boundary. For clean unforced water [Deike et al., section II and equation 2](https://labo.msc.u-paris.fr/~falcon/PRE13c/PRE14.pdf) give the free-surface damping scale. If ℓ is the sheltered chord and cᵍ is the [deep-water gravity-capillary group velocity](https://uwaterloo.ca/applied-mathematics/current-undergraduates/continuum-and-fluid-mechanics-students/amath-463/surface-gravity-waves), the test factor is

`exp(−2 ν k² ℓ / cᵍ)`, with `cᵍ = (g + 3 γ k² / ρ) / (2 √(g k + γ k³ / ρ))`.

The illustrative values are ν = 10⁻⁶ m²/s, γ = .072 N/m, ρ = 1000 kg/m³. They enter only this estimate. The host's own phase rule is unchanged. The calculation omits wave growth under residual wind, losses at the walls, a curved wind field, surface films, currents, interactions between components and deviations from deep-water dispersion near a trough.

On a 25 mm grid in the wall frame, the nominal corridor has short-slope RMS .0551 for directional blocking alone, .0556 for viscous loss alone and .0478 when both are included. The compact treatment gives .0547 in the same footprint. These area averages differ from .05926 on the 2,160 central checkpoints and .05813 across the 37,741 reference rays in the directional treatment. Each figure describes a different sample of the water.

**Correction for the two oblique winds.** The original [wind.py](wind.py) trials measure the intersection of each wind corridor with the fixed taper rectangle. At ±15° that omits a triangular tip of 5.26 m² out of 27.74 m², or 18.96%. Sampling this intersection gives .04889 and .04439 at −15° and +15°. The initial sensitivity range of .0444 to .0490 therefore describes clipped corridors.

[corridor.py](corridor.py) repeats the test in coordinates that follow the wind. Shift u by `(d + setback) tan(angle)` at each row, keeping the original 44,520 points and the area scale intact. I also computed exact-width midpoint grids at maximum spacings of 25, 12.5 and 6.25 mm. On the finest grid the combined slopes are **.05137, .04784 and .04426** for −15°, 0° and +15° respectively. The last halving changes the four RMS estimates by less than 10⁻⁷ at each angle. Varying the cutoff (20 to 30 H), viscosity (0.8 to 1.4 × 10⁻⁶ m²/s) and full-width angle separately now gives **.0443 to .0514**. This is an ideal wind corridor before local quay and shader masks. High numerical precision gives no assurance of an exact physical loss rate. Neither estimate drives the rendered bump inputs. The support and 20% setting remain fixed in every photograph.

## Refraction and feature classification

[sweep.py](sweep.py) starts at 51,217 visible water pixels, accepting the position of the first sample on the mesh within .25 mm. It requires a consistent upward normal and an interior location where the quiet wave branch is fully active. [optical.py](optical.py) reuses the triangle, [camera differential](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/util/differential.h) and filter implementation from [the earlier direction study](../shelter/paths.py), reading the new model-13 mesh. It applies the local tapers before computing normal perturbations. For the directional case the finite difference includes spatial changes of each amplitude.

The independent calculation sends 4 × 4 filtered sub-rays through each pixel for 819,472 observations per state. It compares their mean normals with the [Cycles Normal pass](https://raw.githubusercontent.com/blender/blender/v5.2.0/intern/cycles/kernel/film/data_passes.h). [Snell refraction and unpolarised Fresnel transmission](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) use the local normal. The first ideal hit can be pale stone, a vertical return, the raised cobalt lip between offsets .032 and .215 m, or a second dark strip between .337 and .408 m. Riser onset is .003 m behind the plan edge. Raised top heights use 8 and 5 mm. Membership ignores small joints, bevels, grass, side faces, microfacet roughness, bulk light losses and further bounces. The photographed colours include all actual surfaces and lighting.

A stable reference pixel requires at least twelve of sixteen rays to agree on the same role and level. The broader flight mask requires twelve rays anywhere on the flight. Its 37,649 locations stay fixed. Open water, the staff, the dry causeway and the deck have independent masks. Mixed pixels at the silhouette and changes from denoising can show small differences in nominally dry masks.

![Twelve-phase geometric result](phase.png)

Twelve phases of the **short field only** use offsets 0 to 1.507 s at .137 s increments. Each trial follows the same 37,741 pixel-centre rays whose reference hits are on the flight. “Retained” means a hit returns to the same material region on the same course. It does not require the same texel. The 95th-percentile displacement in Q is measured on the tread plane at that depth, even for rays that would encounter the riser first. Q measures Y at constant X. Divide by 1.4284 for perpendicular plan distance. The 183 and 71 mm dimensions are measured in Q as well. This isolates short waves from motion of the larger swells.

## Reading the pictures

The [criteria](CRITERIA.md) distinguish registered measurements from the independent visual judgement. [readout.py](readout.py) recovers the raw linear RGB and final denoised AgX print. Dot products with (.2126, .7152, .0722) produce linear luminance before the display transform and a separate display luma in 8-bit codes after it. [The PNG decoder](../lantern/highlights.py) reads all sixteen bits for clipping and compares the high bytes to the archive. RGB acquired from the lossless WebPs must match those bytes exactly.

The existing tracks span X = 758…937 at the flat-water positions of stone, mosaic and return. Each is three pixels deep. Six tests compare each of treads 2–4 with both neighbouring faces using signed Michelson contrast (T − F) / (T + F). All six must exceed .05. Ten non-overlapping groups of 18 columns and 163 overlapping starts are reported. The overlapping starts measure continuity. They are strongly correlated.

The additional seven-gap check keeps the upper face pair. Thirteen 18-column groups from X = 758…991 contain at least six stable samples for all eight required roles. It uses medians of pure stone and riser pixels, excluding the two blue trim strips. I test fixed reference masks and separately the masks following each interface. For a strict reading every gap must exceed 12 display codes. The 8 and 16 code counts and actual gaps show how sensitive this is. These thresholds are design heuristics. Neither the geometric nor the colour checks prove that a pilot can read a course.

The original full daylight photograph and the unaltered border match in raw RGB within 9.54 × 10⁻⁷ per channel. Denoising the smaller crop changes the mean absolute display difference to .67 code across the crop and .55 along the tracks. Local differences reach 33 codes. The paired comparisons always use matching borders and have a separate raw check. The full view supplies context only.

## What crosses the dark faces?

[separate.py](separate.py) renders only X = 744…951 and Y = 432…575 at the original 40 samples and seed 1827. [route_meter.py](route_meter.py) uses the [Cycles pass definitions](https://docs.blender.org/manual/en/latest/render/layers/passes.html). For each family, multiply its colour by the sum of its direct and indirect passes **per RGB channel**. Then take luminance. These are measurements of raw paths at the first visible surface. They never enter the displayed image.

The sum of Glossy and Transmission accounts for the measured light on the central tracks to a mean absolute residual of 2.21 × 10⁻⁸ or less. Re-rendering this small border changes Combined by at most 7.16 × 10⁻⁷ per channel compared with the larger pair. The Position pass is identical. The peak difference in the Normal pass is below 3 × 10⁻⁷. The glossy route can contain sky, stone, equipment or further bounces. Its fraction of recorded light is not the Fresnel reflectance of a single interface. A modest reflectance of bright sky can contribute more light than a large transmission of a dark object.

![Mean light contributions and actual local reversals](routes.png)

For each fixed 18-column block, compute the average luminance of the stone track minus the neighbouring face track. There are ten blocks and seven adjacent comparisons, giving 70 signed values. Transmission alone keeps the expected order for all 70 in each version. The original glossy term opposes it in 22 places, enough to reverse three. With local short slopes gone, glossy opposes 32 and reverses sixteen. Even requiring a transmitted gap greater than +.05 **and** a combined gap below −.05 in linear luminance leaves one reversal in the original and twelve at maximum suppression. These absolute gaps are different from the .05 Michelson threshold.

Consider tread 2 against face 1. Its mean transmitted gap changes only from .169 to .155. The mean reflected component changes from +.042 to −.080. Their sum drops from +.211 to +.075 and four of ten locations reverse. Conversely, average contrast across the third tread and its own face rises from .213 to .233. A stronger deep edge can coexist with a weaker flight. The green bars are diagnostic data, never a proposal to turn off reflections.

## Phase and placement sensitivity

[phase.py](phase.py) advances only the 21 short phases by `Δt sqrt(9.81 k)` in a separate clean assembly. I selected the time **before seeing either second photograph** by minimising the magnitude of the theoretical slope correlation `Σ (ak)² cos(Δt sqrt(9.81 k)) / Σ (ak)²` on the twelve tested clocks. At 1.507 seconds its value is −.02561. This is a second short-wave realisation at the same broad swell. It does not simulate the harbour advancing in time and it is not an independent Cycles noise seed. The bumped normals are allowed to change. The original mesh, all geometry, glass, fetch, camera, receiver illumination settings and light switches stay fixed. [phase_meter.py](phase_meter.py) checks all 21 source offsets and the restored graph.

[continuity.py](continuity.py) is a supplementary check of the starting column. It slides the seven-gap statistic one column at a time through the same X = 758…991 interval. It uses 13, 18, 24 and 36 columns per window. Thirteen is the smallest width with at least six samples for all eight required roles at every start and registration. At width 12 the smallest population was five. Every eighteenth start of the width-18 series must reproduce the thirteen original disjoint blocks exactly. The rendered light and wave phases can still correlate them. All 217 sliding measurements at width 18 overlap their neighbours. A run of 50 successful starts covers 67 image columns. Both clocks use fixed broad-wave masks and fresh groups realigned to the short-wave phase by the same 4 × 4 ray model.

The original and shifted pictures were copied at native resolution to [anonymous decks](reader.py), with two orders per set. Readers saw the wet courses, dry causeway, deck and gauge at actual size, with no markings. They did not receive the key or the meter results. The reviewers are AI agents. They provide a qualitative reading with imperfect blinding, especially in the nearly smooth case. No human performance or pilot safety is inferred.
