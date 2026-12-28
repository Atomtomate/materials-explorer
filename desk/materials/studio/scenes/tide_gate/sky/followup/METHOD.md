# Which light reaches the inlet?

## Four paths through one cloud field

The locked survey (`joint/hatch-3/survey.json` in the Tide Gate render cache) defines a **22.5°** bearing, **8.2°** altitude and **0.65°** solar diameter. The [scene inventory](../../inventory/INVESTIGATION.md) lists the angles for all three lighting conditions. The physical source is a SUN with energy 6.35. Its separate camera and glossy image in `vault.py` fades from 0.85 to 1.07 times the nominal angular radius, measured as chord distance on the unit sphere. The bright aureole extends farther. This distinction matters at the narrow gate.

- The **eye** at (0, −3.4, 1.64) m looks through the gate.
- The **reflected eye** at (0, −3.4, −1.64) m gives the specular paths on a flat mirror. Each solar direction intersects the water at a slightly different position. The geometric test also checks the segment back to the real eye.
- A **fixed horizontal receiver** stays at the central intercept (4.35525, 7.11450, 0) m. The projected irradiance weights directions by their vertical component. This plane answers a different question from the reflected eye.
- The **louvre** uses the actual fleck origins and the same 197 solar samples as the host. [Replay](admitted.py) checks every fleck's admitted count against the locked survey before saving the exact pairs.

[Visibility](visibility.py) treats meshes with a surface as opaque, ignores volumes and the resolved lint, and removes only the moving water boundary for the two flat-water tests. This uses the host's own BVH procedure and includes no estimate of partial transmission by glass. The two 4,096-ray totals alone cannot identify which rays touch clouds.

The [joint grid](disc.py) tests solids and cloud extinction on **the same directions**. A square grid in chord radius has equal solid-angle cells because `c = 2 sin(θ/2)` gives `c dc = sin(θ) dθ`. It includes the centre and the full visible rim. Three reported fractions use different weights.

| Quantity | Weight within the selected support |
| --- | --- |
| Geometric coverage | Uniform over the physical disc |
| Camera or glossy disc | Host smoothstep in chord distance, without the broad halo |
| Horizontal illumination | Vertical direction cosine within the physical disc |

Each joint number divides by the weight of the entire unobstructed disc. A blocked ray contributes zero. These are geometric fractions and ballistic cloud transmissions. They exclude mist, star and pilot light, glass refraction, multiple scattering into the ray, Fresnel losses and wave slopes. The **ripple** comparison renders the actual water, with all of these host components present.

## Envelope, field and bound

For an ellipsoid centred at C with radii S, write `w = (p − C) / S`, `v = d / S` for origin p and unit direction d. Division is componentwise. The closest point occurs at `t = −(w·v)/(v·v)`. Set `r = |w + tv|` and `q = |v|`. The local radius at distance s along the chord from this point is `sqrt(r² + q²s²)`.

**Envelope bound.** Both shaders multiply a bounded body by `clamp(5(1 − radius), 0, 1)` and a peak of 0.13 m⁻¹ per volume. Setting the body to one gives an upper bound on optical depth. Integrating the falloff exactly gives

```text
h(a) = sqrt(max(a² − r², 0))
F(a) = a h(a) − r² asinh(h(a) / r)
τ ≤ (5 × 0.13 / q) × [F(1) − F(0.8)]
T ≥ exp(−Σ τ_upper)
```

At r = 0 take the continuous limit. [Code and quadrature test](contract.py) check central, grazing and missed rays. All relevant origins are outside the boxes. The [continuous-disc bound](cone.py) subdivides the angular cap into 256 × 1,024 cells. For each cell it bounds direction changes by half a meridional step plus half a step on the widest parallel. Dividing this by the smallest radius bounds changes in q. Multiplying that error by the maximum possible travel to the far Y face bounds changes in r. Use the resulting lower r and q in the integral above and weight each cell by its solid angle. The result is a conservative mean for unobstructed directions. It does not select the sliver admitted by the gate.

**Actual density samples.** [Optics](optics.py) transfers the Blender shader's scalar node dependencies to a CPU Geometry Nodes field. World position and normalized object coordinates replace the two shader coordinate sources. Noise settings, all arithmetic and the radial mask are copied. For each chord we integrate the sampled extinction by a midpoint rule at 32, 128 and 384 positions. A signed value below zero before the body clamp explains a transparent chord. Agreement at these resolutions cannot establish equality between samples or exact CUDA noise parity. The matte [receiver](receiver.py) provides an independent Cycles check, including dense and partial-shadow witnesses.

**Continuous clearance.** For the alternative layout, [cone.plane](cone.py) finds a separate supporting plane for each ellipsoid. For axis a, half-angle ρ and any unit b perpendicular to a, `n = sin(ρ)a + cos(ρ)b` has `n·d ≥ 0` for every direction in the cap. For each cloud, if `min n·(p − C) > |n S|` over the origin hull, all those rays miss its support. The minimum occurs at a hull vertex. Sampling 720 candidate normals can miss a good separating plane but cannot invalidate one found this way.

The protected hull includes the eye, reflected eye, corners of a four-metre square around the glint and all twelve corners of the dust prism. This protects the *entire* aperture and full disc, including paths the metal actually blocks. [Contract checks](contract.py) repeat at both 22.5° and 25°, and at radii 0.325° and 0.35°. The wider radius covers the host's visible disc. Neither cone covers the full aureole.

## What the images measure

- **Depth** uses the frozen inlet optics, sky, planet, visible disc and SUN. It omits harbour components. The same 224 × 192 crop and 96 samples hold across volume limits at each seed. The shared 17-bounce total and indirect clamp of 36 still apply.
- **Harbour**, **west** and **ripple** use the full assembled inlet. The only intervention is the cloud bank. The crop is a render border within the 1024 × 576 frame. The camera, solar bearing, lamps, waves, mist and other components stay fixed within each pair. The day guard requires every local lamp switch off.
- The original **west** window falls on the signal in the foreground. We keep it as a control. The added **westernWisp** window was chosen after viewing the staggered bank, beside the main dome at x = 281…306, y = 41…57. It describes that visible cloud only.
- **Meter** keeps just the host's finite SUN over a black world. A white, zero-roughness Lambertian plane at Z = 0 and a small raised tile at Z = 1.02 m receive direct light. All indirect bounces are disabled. The overhead view spans 32 × 16 m at 12 pixels per metre. Each reading averages 6 × 6 pixels. The tile is a proxy for the louvre altitude. Its raised surface cannot model the actual slot.
- **Opacity** is a centre-ray calculation of `1 − T` before scene solids or lights are considered. No colour correction, denoising or lighting enters that diagnostic.
- **Chord** removes the SUN and sets the world to white for primary camera misses and black for scattered or shadow rays. The original Volume Scatter material stays in place. At zero path continuation, a camera path through clear air has weight one. Its expected unfiltered result is the direct transmittance. This 96 × 64 diagnostic uses 384 samples per pixel and isolates a suspected crest seam. Window averages from Cycles include pixel filtering, whereas the density calculation evaluates the centre of each pixel.

The 32-bit uncompressed EXRs are unfiltered by the denoiser. Reported Y is the mean of linear `0.2126 R + 0.7152 G + 0.0722 B` in the indicated window. The separate glossy estimate multiplies the Glossy Color pass channel by channel by the sum of Glossy Direct and Glossy Indirect. It includes all glossy paths in the window. It cannot isolate photons from one cloud. Paired seed repeats and 8 × 8 tile differences expose local variation. The median tile gives boundary tiles the same vote as full tiles. Two seeds cannot support a convergence claim.

The [reflection check](reflect.cjs) distinguishes the patch around the flat specular centre (889.76, 441.18 px) from the prominent glint farther up the frame. The latter window, x = 862…890 and y = 355…388, was chosen from the coordinator's existing full dawn image before measuring the cropped ripple pairs. It is intentionally biased to a bright location. The `model-3` group's Natural contribution there is 44.827 of 44.906 mean linear Y. Natural includes the sky and directional light. The buoy group gives 0.075. None of those full-frame pixels replace a new control.

The arithmetic mean retains all hot values. The reported top fraction is the share from the brightest 1% of pixels, with sample count rounded up. The companion log mean is `exp(mean(log(1+max(Y,0))))−1`. The printed mean uses the same RGB weights on 8-bit codes. The near-white fraction counts pixels with all three printed channels at 240 or above. Both print diagnostics describe tone-mapped appearance only.

The displayed prints come from the host's OIDN compositor and AgX Medium High Contrast at 0 EV. Queue delay precedes the render clock. The elapsed time from render-pre to render-post includes synchronization and rendering work on the shared machine. Use times to judge the size of a tradeoff, especially when setup dominates a small crop.

## What changed at the cloud edge

The [source bank](../module.py) uses a shared three-dimensional noise field sampled in metres, stretched along the wind, and a local radius r. Let N be the same Blender Noise factor in all treatments. Let V be the distance to the nearest point of a 3D Voronoi field whose input is warped by N. Each density is `0.13 × clamp(5(1 − r)) × clamp(k(R − r))` per metre. Both clamps use [0,1]. Overlapping densities add.

| Bank | Envelopes | R | k |
| --- | ---: | --- | ---: |
| Original and layout | 23, 34 | 3.65 N − 1.32 | 3.6 |
| Firmer edge and smooth towers | 34, 42 | 2.25 N − 0.448 | 7.5 |
| Cellular crests, trimmed boundaries and staggered lobes | 42 | 1.30 N + 0.275 − 0.52 V | 24 |

The [Nubis visual breakdown, pp. 56–57](https://www.advances.realtimerendering.com/s2017/Nubis%20-%20Authoring%20Realtime%20Volumetric%20Cloudscapes%20with%20the%20Decima%20Engine%20-%20Final%20.pdf#page=56) compares continuous formations with clusters separated by cellular noise. It motivated an edge comparison on unchanged geometry. The formulas above are local design choices. Changing R and k changes integrated mass. Peak extinction, the radial support, the single HG lobe at g = 0.56 and the light rig remain fixed.

## Boundaries and actual self-shadow

The cloud density is zero outside a unit sphere in local coordinates. The [trimmed mesh](../tight.py) uses a small axis face and three groups of bevels. For absolute coordinates in descending order x ≥ y ≥ z, impose four limits.

```text
x ≤ 1
x + y ≤ 1449/1024
x + y + z ≤ 1777/1024
5x + y ≤ 5222/1024
```

By Cauchy–Schwarz the unit sphere satisfies all four. Each right-hand side is at least the length of its plane normal. The 50 planes have a shared 96-vertex mesh with unchanged axis extents. [Boundary checks](boundary.py) test winding, plane distance, manifold edges, overlapping coplanar faces and interval containment along camera rays. The world-space face equations use integer coordinates scaled by 4096, since all vertices are binary fractions and transforms are integers. Summed chord lengths count an overlap twice. Union length counts it once. These numbers include empty space and ignore foreground occluders. Only the paired Cycles times test wall-clock benefit.

The [first-scattering analysis](relay.py) samples 25 fixed pixel centres per region. Along each incoming ray, the drop in Beer transmittance over a segment gives its first-interaction weight w. From that segment's midpoint, integrate all full and partial cloud chords in the actual direction to the source. Solar visibility is `Σ(w T_sun) / Σw`. The extra diagnostic removes the shadow contributions of rear lobes 26 and 28 only on the light leg. It holds the primary weights unchanged. This isolates their screening effect inside the model. The real renders keep every shadow.

The recorded gain per steradian is `Σ(w T_sun p_g) / 25`, with phase cosine equal to the dot product of the camera sight direction and the direction to the source. The two propagation vectors at a scattering point are the negatives of these directions, preserving the cosine. This is a central-source, first-order estimate. It omits sky fill, the finite source diameter and all higher orders, so it cannot stand in for the raw Combined readings. The two quadratures use Y increments of 0.50 and 0.25 m and respectively 32 and 96 midpoints on each light chord.

### Exposure of the earlier controls

[The original-face check](faces.py) enumerates intersecting coplanar rectangles, including faces that only meet because of the one added control billow. For each of the positive-depth rectangles its four projected corners bound its extent on the camera. We expand those bounds by two pixels when checking the original core, central disc and adjacent sky. The supporting-plane test is repeated with the actual vertices of each rectangle, both dawn bearings and both 0.5 m receiver windows added to the protected hull. This excludes direct-ray ambiguities only. It cannot certify every path after scattering or reflection from a moving slope.

The original bank has five overlapping face pairs, all clear of the two direct cones and the three camera windows. Adding the control billow in a cube would create a sixth, shared with billow 13 at y = 377 m. Its projection crosses the side of the opening. The [actual shot](slot.py) therefore gives the extra volume a 50-face hull and checks the six axial faces against every existing box. It uses the original material and leaves all 23 earlier boxes untouched. The counterfactual cube overlap appears in the audit alone.

## Clearance around the brass

[The spacing test](spacing.py) evaluates the two frozen ports with their own ring and pier geometry. A 3 × 3 subpixel grid selects pixels where the metal covers at least five samples. The arm test takes the terminal five columns of the upper arm. Two further windows isolate the high needle and the orbital ornament of the east tower. Their exact coordinates live in the archived measurements.

The reported distances go from a selected metal pixel centre to the nearest pixel centre whose cloud opacity reaches 10% or 50%, capped at 40 pixels. A zero means the projected shapes meet or overlap. The cloud lies behind the metal, hundreds of metres away, so this is a test of visual separation. A one-pixel difference is sensitive to filtering. Thin frays, nearby stars, mist and reflections still need a visual check.

## Separate model-5 crest check

The host flagged a horizontal line near full-frame row 39 in the supplied model-5 dawn and night pictures. The [watch crop](watch.py) reconstructs that later freeze separately. It keeps all lighting groups, the high streaks, the nested eastern limb, the fittings and all other interventions in place. The original source and object counts are checked before changing the cloud group. Every image uses the same x = 748…1003, y = 0…151 render border. The output has its own denoising context.

The [strip test](accept.cjs) uses all 46 columns x = 872…917, inclusive. For each row it takes the median linear Y. The local baseline is the mean of the four row medians for y = 37, 38, 40 and 41. The deficit is `1 − median(Y at 39) / baseline`. Zero means no local trough. A negative value means row 39 is brighter. This is a diagnostic at the reported location. It is not a general image-quality score.

In the night control the cloud group is hidden to expose the stars. A second calculation excludes pixels exceeding five times the median clear-sky Y across that strip and rows 34…44. The threshold is chosen on the clear image alone. It uses the same exclusion mask for all other images. No stars are painted, replaced or moved. The test also tracks eight bright pixels above the highest crest. All numerical readings precede the denoiser.

An additional check asks how far a stripe extends. At each column it divides the centre pixel by the mean at offsets −2, −1, +1 and +2 rows. It reports the median fractional deficit and the longest unbroken run of deficits above 20%. For the masked version, any star pixel among the five breaks that run. Rows 36 through 42 are reported together. The 20% threshold describes continuity and has no special perceptual significance.

### Short feature at the outer edge

The second check uses x = 951…957 and y = 56…60. At each x divide row 58 by the darker of rows 56 and 60, then subtract from one. The coordinator's six-pixel linear and seven-pixel print means cover x = 951…956 and 951…957 respectively. The archive keeps both lengths and all seven values for each representation. The same RGB weights are applied to the printed code values only to reproduce the visible comparison. They have no photometric meaning.

[The independent density check](fringe.py) clips each ray against every original box, the trimmed hull and the analytic ellipsoid. It tests face coincidences, then evaluates the actual field directly across the ellipsoid at 80 and 512 steps per chord. A 5 × 5 subpixel grid checks sensitivity to sampling. The smooth version and the filled radial bound separate internal shape from overall curvature. A separate first-scatter check uses the moon centre and the same camera rays. It excludes the world, stars, multiple scattering and denoising.

The support test also covers directions between those samples. In each lobe's unit coordinates a plane excludes the whole perspective window if its unit normal has positive dot product with all four unnormalised corner directions and the projected eye lies beyond radius one. The directions inside the window are convex combinations of the four corners. All projected distances along those rays can therefore only increase.

## Separate transfer to the nested arm

[The transfer](transfer.py) rebuilds the exact `model-5` geometry in its private module namespace. It first verifies the coordinator’s `sun.json`, including all source files, then replays the 997 directions from its golden spiral at 22.5° bearing and 8.2° elevation. The original and nested arm tests contain the respective ring geometry alone. Only the complete assembly includes the other blockers. The coordinator's glint check starts at the moving point, after reflecting the eye below a level sea, and checks the incoming leg. The new comparison also tests the segment back to the eye independently on every sample. Every externally admitted louvre ray is replayed with the entire locker in place.

The fixed receiver stays at the central specular point. The moving point for direction **d** is the intersection of the ray from the virtual eye **v** with z = 0, or **v** − **d** v_z/d_z. Each incoming direction is classified as fixed only, moving only, both, or neither. Returning from the moving point must also be possible for a sample to count in the mirror mask. Water tests exclude the open sea surface. All other finite surfaces are retained, including the locker. The separate replay keeps the original host's exclusions. The two versions are checked against one another.

For the full assembly a conservative geometry filter bounds each leg by 16 planes tangent to the 0.35° cone plus z ≥ 0. The return cone originates at the eye and reflects the upward normals in the water plane. All half spaces are expanded by 0.1 mm. A triangle can be discarded only when all three vertices fall beyond a common plane. A single unresolved triangle keeps the whole object for the precise intersection test. The complete unfiltered 997-direction test checks every decision. An empty set of return candidates certifies the whole return fan on this evaluated mesh within that tolerance.

The 181 and 361 grids use the same equal-area coordinates as the earlier harbour test. Their denominators differ from the spiral. Horizontal irradiance fractions weight the physical disc by the positive vertical direction cosine. The painted-disc fractions instead weight camera or ideal mirror directions by the host's smooth radial profile through its feathered rim. The arm and water masks measure geometric access. They cannot establish radiance, real wave slopes or mist attenuation. The cloud clearance proof includes the virtual eye, all admitted fleck centres and the entire 4 × 4 m neighbourhood of the fixed point.
