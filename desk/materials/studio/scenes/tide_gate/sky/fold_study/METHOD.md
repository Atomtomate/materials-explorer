# Is there more structure in the light?

> This experiment is in progress. The paired viewer and final measurements are pending. The steps below describe the intended replay.


Open the pairs · Results and limits · [Replay](REPLAY.md) · Measurements

## Shape before shading

The [day](../../art/day.png) and [dawn](../../art/dawn.png) paintings suggest smaller lit rolls inside the big masses and uneven breaks along the lower edge. The cellular comparison in [Schneider's Nubis breakdown, pp. 56–57](https://www.advances.realtimerendering.com/s2017/Nubis%20-%20Authoring%20Realtime%20Volumetric%20Cloudscapes%20with%20the%20Decima%20Engine%20-%20Final%20.pdf#page=56) informed the original [spire](../spire.py). The distinction between interior fill and integration cost comes from the test idea in [Burley et al., Hyperion, §4.5](https://media.disneyanimation.com/uploads/production/publication_asset/177/asset/a.pdf#page=12). Neither illustration supplies measured values here.

A CPU sketch used centre-ray opacity and a rough direct-scattering estimate. Distinct round cavities punctured the cloud too regularly. Very long rolls split the lower shelf into horizontal pieces. The selected shorter, tilted field creates an uneven recess along the base. The sketches guided an artistic choice. Only the chosen comparison below has a quantitative claim.

Every ellipsoid, its transform and its 50-face enclosing mesh are the same as in [ledge](../tight.py). The 42 volumes share a neutral Volume Scatter shader, with no emission or absorption. The per-lobe peak stays at 0.13 m⁻¹ and the Henyey–Greenstein mean cosine stays at 0.56. The host supplies the atmosphere, planet, sun and local lights. The one change is an additional multiplier on density, fixed in world coordinates through all three moods.

For world position **P** = (X, Y, Z) in metres, take **N** as the previous wind noise and **V** as the previous warped F1 distance. Let sat clamp to [0, 1]. The argument to one additional three-dimensional noise field is

```text
Q = ((X − .182 Y) / 7.75, Y / 23, (Z − .08 Y) / 4.7)
    + (.1, 2.1, 2.71) + N (.74, .51, .73)

F = normalized fBm(Q), detail 1.6, roughness .49, lacunarity 2
L = sat((89 − Z) / 16)
H = sat(.5 + 28 (F − .10 N + .047 V + .077 L − .5775))
W = sat((X − 78) / 20) sat((Z − 57) / 10) sat((103 − Z) / 5)
σ_fold = σ_ledge sat(1 − W H)
```

The tilt carries a larger roll east and slightly upwards. The weak existing detail frays its edges. The threshold opens more of the lower bank and the last factor tapers the erosion at the highest crest. No shader input reads a camera, image, mood, lamp or screen location.

The extra factor is everywhere in [0, 1]. Thus every clear support cone and bounding-plane separation from [the earlier proof](../followup/OPTICS.md) still holds. In particular, the physical half-angle of 0.325° and the wider 0.35° visual cone clear both the eye and the reflected eye, all origins in the locker prism, and the 4 × 4 m neighbourhood of the fixed receiver. The closest support plane remains 5.95 m away at 22.5° bearing and 6.30 m away at 25°. This is a cloud-only guarantee. See the [separate gate transfer](../followup/transfer.svg) for mechanical obstruction.

## Quantity removed

[Field checks](field.py) evaluate the scalar graph in Geometry Nodes. The verifier hashes active texture, vector and scalar dependencies using common identifiers for world and local position. It checks those hashes against the actual materials in each mood and tests the direct build and in-place conversion. CPU evaluation and CUDA shader arithmetic may differ slightly.

For each of 42 ellipsoids, sample 8,192 independent positions uniformly in its unit ball. Pair the original and new material at the same positions. Use uniform azimuth and uniform cosine of the polar angle, and take the cube root of the radial uniform variate. The extinction integral for half-extents a, b and c is estimated by (4πabc/3) times the mean coefficient. Overlapping coefficients add. Twelve batches use PCG64 seed 44113. The stored standard error is the sample standard deviation over the twelve paired differences divided by √12. The ratio error uses the twelve within-batch ratios. The reported ratio divides the two pooled means.

This optical quantity has units of m². Converting to droplet mass would require a separately established mass-extinction coefficient. The randomization estimates sampling variation for one deterministic field. It supplies no uncertainty interval for real weather or scene artistic choices.

## Would uniform thinning do the same thing?

[A separate density calculation](even.py) integrates each original ellipsoid individually at the same 192 samples. Summing its optical depths reproduces the original opacity. None of the first twenty lobes contributes on these rays. The first alternative multiplies each of the eastern coefficients by the pooled eastern integral ratio, 0.82582. The second scales each original lobe by its own estimated integral ratio. They match the sculpted bank's estimated total integral and, in the second case, each of its 42 lobe integrals. Multiplying a lobe's density by a constant multiplies its optical depth by that constant. The masks, overlap rule, camera, sample positions and hulls stay fixed.

Even without evaluating more rays, uniform eastern thinning cannot open any of the original interior beyond 50% transmission. For each interior ray with T ≤ 0.28 the new transmission is at most 0.28^0.82582, about 0.35. This is a geometric and direct-transmission counterfactual. Matching the integral cannot predict scattered colour, GPU time or a denoised print.

## Visibility, relief and fixed regions

[The numerical probe](probe.py) integrates each intersected ellipsoid at 192 midpoint samples per centre ray. For extinction optical depth τ the unscattered fraction is T = exp(−τ). Report opacity 1 − T. The plotted contour is the last row meeting 50% opacity on two consecutive samples in each column x = 785…824. Empty columns stop a run. A nearly horizontal run stays inside a single three-row band. The 90% span is the 95th minus the 5th percentile among populated columns.

The earlier 80-step check gives the same shelf run lengths and arm distances. At 192 steps x = 785 has a qualifying sample in both fields and x = 805 shifts by one pixel in the new one. The original 90% span changes from 6.10 to 7.15 px, while the new span moves from 22.10 to 22.05 px. The run lengths are more stable than the span.

The arm and needle tests use the [frozen geometry](../followup/spacing.py). They take the shortest centre-to-centre distance to cloud at two opacity thresholds. The separate lateral checks move the eye 12 m either way without changing its orientation. Each offset selects its own thick original interior, omitting the harbour. These checks address the persistence of reduced opacity under movement. They do not predict the colour of the new view.

The analysis border is x = 762…1001, y = 9…143 at 1,024 × 576. Subpixel tests use a 3 × 3 grid against the actual nested arcs and eastern tower. Fine and coarse estimates exclude any sample within 15 px of a hardware hit or crop boundary. This covers the full support of the largest Gaussian. The shelf has a 3 px metal margin and contributes raw, code and shape measurements only. The crest rectangle at x = 875…906, y = 34…57 tracks brightness independently.

| Area | Pixels | How chosen |
| --- | ---: | --- |
| Main interior | 4,776 | Original opacity ≥ 0.72, within x = 791…909, y = 33…117, every neighbour in a 9 × 9 window ≥ 0.48 |
| Retained dense portion | 3,379 | Same selection with new opacity also ≥ 0.72 and its 7 × 7 neighbourhood ≥ 0.48 |
| Full fine-filter support | 1,984 | Same retained centres with new opacity ≥ 0.48 throughout the 13 × 13 footprint |
| Full coarse-filter support | 140 | Same retained centres with new opacity ≥ 0.48 throughout the 31 × 31 footprint |
| Opened recesses | 301 | Same original interior with new opacity < 0.50 |
| Outer tuft | 1,706 | Original interior rule within x = 938…991, y = 50…118 |
| Outline | 1,645 | Original opacity between 0.08 and 0.70 with a neighbour below 0.04 within four pixels |
| Lower shelf | 794 | x = 785…824, y = 103…124 with the restricted metal margin |
| Clear reference | 911 | Original opacity < 0.01 throughout a 31 × 31 neighbourhood |

Only the retained groups and newly opened subgroup use the changed opacity. They describe subsets of the main mask. No mask uses a rendered brightness threshold to choose pixels for the frequency comparison. All masks are analysis-only. The support checks were tightened before the first daylight pair. A three-pixel guard can still allow a new edge to enter the fine filter. Use the 1,984-pixel subset for the stricter fine-band check. Only one 8 × 8 tile meets the coverage rule on the 140-pixel subset, so its coarse estimate has little spatial coverage.

## Daylight signal and noise

The [reader](read.cjs) recovers scene-linear RGB from the original uncompressed 32-bit EXRs and reads the native unsigned 16-bit RGB PNGs. The print has passed through the host's OIDN compositor with albedo and normal guides, then AgX Medium High Contrast at 0 EV. Decode the PNG's sRGB transfer before filtering. The AgX curve remains in the displayed result. Both luminance calculations use weights (0.2126, 0.7152, 0.0722). Weighted RGB codes on a 0–255 scale and the blue-minus-red code difference describe appearance only.

At each seed and in each representation, [filter](detail.cjs) with normalized, separable Gaussians truncated at ceil(3σ) pixels. The two bands are G₀.₈ − G₂ and G₂ − G₅. With h₁ and h₂ the corresponding coefficients at seeds 1827 and 7319, compute

```text
S = mean(h₁ h₂)
N = mean((h₁ − h₂)²) / 2
```

With independent zero-mean sampling errors, S estimates repeatable energy and N the average single-frame error energy. A positive S gives a repeatable RMS estimate √S. Retain nonpositive estimates as unresolved. Repeat the same calculation on the per-seed candidate-minus-control bands. Matching seeds within a pair helps cancel common errors. It cannot remove a persistent denoiser bias. For an extra check, correlate the filtered print at one seed with the filtered raw image at the other, swap the seeds, then average the two Pearson coefficients.

Tiles follow the full-frame 8 px grid and require at least 32 selected samples. The median signed tile change and count of positive tiles indicate how widely the change extends. Tiles share filtered samples. They cannot substitute for independent seeds. With only two seeds these are diagnostics, without a confidence interval. The paired measurements retain raw and print values separately.

For a supplementary appearance check, take the mean and population standard deviation in each 9 × 9 printed window. Count windows with mean ≥ 205 and variation below 3, 5 or 8 codes. These are explicit descriptive thresholds. Their perceptual significance is unknown.

The viewer shows the half-sum and half-difference of the two daylight print bands with a common display range ±0.04. A grey value of 0.5 represents zero. These diagrams help locate fine structure and variation. The full cross-seed estimates above use unclipped coefficients. No displayed diagram feeds a shader, a denoiser or the reported measurements.

The colour check compares each centre ray’s extra predicted transmission with the paired change in printed blue-minus-red and raw luminance, separately for each seed. Background hue, direct in-scattering, higher-order light transport and filtering also vary across the crop. A spatial correlation can locate an association. It cannot isolate any one of these causes.
