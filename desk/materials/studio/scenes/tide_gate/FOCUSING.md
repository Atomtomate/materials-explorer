# Where does the web of sunlight on the steps come from?

[Harbour ledger](LEDGER.md) · [Light in water](../../concepts/transport/index.html#study=water) · [Water experiment](water/README.md) · [Original shell and water](art/water-and-glass.png)

In the daylight painting the blue bands separate four levels. A fine, irregular ladder of light crosses the stone between them. There are three possible contributions. A moving normal redirects the view of a joint below the surface. The same normal can turn the sky towards the eye. A patch of water can also gather sunlight from a large area and send it to a small area below. Only the third mechanism lights the stone in a new place. Hold the first two fixed to see it.

## References and decisions

| Reference | What to look for | Decision for this bay |
| --- | --- | --- |
| [Hieronymi and Macke, Ocean Science 8 (2012)](https://os.copernicus.org/articles/8/455/2012/os-8-455-2012.html) | Wave slopes and focusing near the surface. Their favourable conditions give an upper estimate of fluctuations. | Track individual depths, the distribution of irradiance and sensitivity to the short waves. Do not prescribe their reported extremes as an artistic gain. |
| [Pharr, Jakob and Humphreys, Specular Reflection and Transmission](https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) | The normal, index ratio and incidence angle set the transmitted direction and power. | Use Snell refraction and average the two Fresnel power terms at each footprint. |
| [Ouyang and Yang, water caustics, figures 3–6](https://developer.nvidia.com/blog/generating-ray-traced-caustic-effects-in-unreal-engine-4-part-2/) | Compare individual projected footprints with a refracted mesh. Look for holes or seams where the ray separation changes. | Accumulate energy onto receiving planes with bilinear weights. Check the flat control and an independent sampling pattern. |
| [Blender 5.2, shadow caustics](https://docs.blender.org/manual/en/5.2/render/cycles/object_settings/object_data.html#caustics) | The manifold next event estimator skips bump maps and volumetric effects in the caustic calculation. | Keep the native [water tests](water/METHOD.md). Use a separate diagnostic for small ripples visible in the normals. |

## Tracing sunlight

[photons.py](bench/photons.py) samples a horizontal grid above the four steps. The first experiment uses the five waves of the water mesh plus eight short waves from 43 to 238 mm. Wavelengths, amplitudes, directions and phases are in the exposure record. One direction is sampled uniformly in solid angle over the finite distant light for each ray. At the sampled position evaluate height and the two partial derivatives. Use their upward unit normal **n**, the direction towards the light **s** and relative index η = 1/1.333.

```text
ci    = max(0, n · s)
ct    = sqrt(1 − η² (1 − ci²))
t     = η s + (ct − η ci) n
hit   = surface.xy − (height + depth) t.xy / t.z
power = (1 − Fresnel) ci / (s.z n.z)
```

Here **t** points up. For a flat surface at normal incidence the ray falls vertically and the transmitted fraction is 1 − ((1.333 − 1)/(1.333 + 1))². The final factor in the power is the projected area of the sloping patch relative to the incident power on the horizontal grid. Negative incidence contributes no power. Extremely oblique solutions beyond the map's working range are dropped.

Each plane receives the same rays at a different distance. The grid pitch is 8.75 mm. Each sample distributes its power among four cells. A short separable tent smooths the estimate. Divide by the average density within each tread, **before** filtering it through the scene. The map then has a mean of one on each measured footprint. Occlusion, absorption, interpolation at seams, the camera and the display transform can all change the observed average. The solved map is a relative redistribution. No artificial lamp enters the day scene.

[focusing.py](focusing.py) uses a transparent shadow ray's world position, direction and distance to recover the receiver. The mask selects directions in the solar disc and a shallow box around the steps. Inside that box the original shadow coefficient of 0.81 is multiplied by the corresponding map value. The camera looks through a refracting surface. Both halves of the comparison have the same surface normals. The beam and the shadow from a boat still come from the scene.

### Limits

* This method assumes horizontal receiving planes. Grass or an upright face inside the box can inherit the nearest horizontal pattern. The shader does not identify a particular stone by object name.
* The broad wave is analytical. The camera sees an interpolated mesh plus a normal perturbation. The fit is approximate. No model of wind speed or a measured sea state is implied. Local waves are evaluated in a single phase.
* The renderer still evaluates visibility and loss on the original straight shadow segment. The map redirects energy without rerouting that segment. This matters at dawn. For a flat 0.93 m depth, the path at 8.2° above the horizon is about 6.52 m when straight and 1.39 m after refraction. At 37° those lengths are about 1.55 m and 1.16 m. A colour or exposure difference here cannot establish the true path in a real harbour.
* Wave self-shadowing, several refractive paths within a pixel, crossings of the step faces and spectral dispersion are not solved. Do not use the gain as a water absorption coefficient or a source of calibration for the sky.

## First evidence

The 512 × 640 map uses 16,629,860 samples including the margin, with four samples along each cell edge. On the first flight the daylight correlations between maps sampled with seeds 609 and 907 were 0.9998, 0.9997, 0.9990 and 0.9967 from near to far. At dawn they were 0.9997, 0.9974, 0.9859 and 0.9575. The far dawn estimate is less stable. The four daylight 99th percentiles were 3.25, 3.99, 3.42 and 2.71 times each plane's own mean. The brightest value in the saved texture was 8.133. Reopening the packed Blender file and recomputing every RGB value gave a maximum difference of zero.

A separate [shadow probe](bench/receiver.py) encodes the reconstructed position on a flat diffuse plane viewed straight down. In an 82,944 pixel CUDA exposure, the largest absolute differences from the centre of a pixel were 1.70, 1.58 and 0.006 mm in X, Y and Z. One pixel spans 5.21 mm in X and Y. Subpixel jitter remains. The test catches a wrong sign, an offset and the loss of values above one.

The first view through the moving water was printed at 896 × 504, 48 samples, with the original steps, the same daylight and the same Cycles seed. [The measuring script](bench/mosaic.cjs) traces through a flat interface to select the interior of each tread, excluding a margin round the staff. Actual waves can move a joint or a leaf into these masks. The open-water rectangle provides a control. The table gives absolute changes in weighted display codes on a scale of 0 to 255. The raw linear differences and signed measurements stay with the data.

| Region | Pixels | Mean absolute change | 95th percentile |
| --- | ---: | ---: | ---: |
| 0.14 m | 47,930 | 4.28 | 10.14 |
| 0.35 m | 12,801 | 6.70 | 16.21 |
| 0.61 m | 5,726 | 5.40 | 12.99 |
| 0.93 m | 4,678 | 3.27 | 8.50 |
| Open water | 7,938 | 0.09 | 0.72 |

The strongest change came at the second step. In the first picture the stone still looks too pale and the far blue bands disappear in reflected sky. The next comparison changes the wave distribution and the stone separately. Check a second rendering seed before judging the fine pattern in an image. Map correlation alone cannot establish that the camera resolves it.

## A second flight, two independent sample sets

[Compare the focusing switch](index.html#detail=patterns&marks=treads) · [Read the second step](index.html#detail=patterns&marks=step2) · [Another sample set](index.html#detail=patterns&a=2&b=3&marks=step4)

The next fitting combines the sheltered shelf with darker pigments, revised spacing and a broader spread of wave directions. In this series the host generates the tally by course from the step coordinates. The [misregistered boxes on a separate trial](water/REGISTRATION.md) never entered this geometry.

Keep the five longer waves and add 21 sinusoids with fixed phases and wavelengths between 78 and 247 mm. Normalise their nominal combined RMS slope to 0.155 using the sum of the individual variances. The finite area need not have that variance. Run both arms at 1,152 × 648, 80 samples, five volume bounces. The scene uses the same daylight and has no powered lamps. Use Cycles seed 1827 with light map seed 609. Repeat with seeds 948 and 907. The water and camera stay in exactly the same place.

| Surface | Pixels | Mean absolute change, first | Repeat | Mean signed change, first | Correlation in raw light | In the print |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.14 m | 46,523 | 5.20 | 5.19 | −0.99 | .998 | .987 |
| 0.35 m | 34,490 | 9.87 | 9.93 | −4.25 | .996 | .972 |
| 0.61 m | 15,417 | 9.60 | 9.60 | −3.53 | .989 | .958 |
| 0.93 m | 18,879 | 7.03 | 7.23 | −1.84 | .981 | .931 |
| Open water | 13,041 | 0.03 | 0.03 | 0.00 | .001 | −.001 |

In each pair subtract the unmodulated exposure from the focused one, pixel by pixel. The brightness differences are weighted display codes out of 255 measured before WebP encoding. Calculate Pearson correlations on the two signed difference fields, once using unfiltered linear light and again using denoised display codes. A small negative signed mean can coexist with bright white streaks. Normalising a map before shading cannot preserve a mean after visibility, absorption, specular reflections, denoising and the display transform.

In open water, two raw photographs of the unmodulated surface taken with independent seeds differ on average by 5.64 display codes. Within each matched pair the focusing switch produces only about 0.03 there. The near-zero repeat correlation of this tiny remainder is expected. On the second tread the repeated differences themselves disagree by 2.04 codes on average. These comparisons establish that the camera resolves a repeatable pattern at this size. They do not measure reality or identify individual incident photons.

The [packed scene test](bench/reopen.py) reopens the 249-object file, recomputes the 512 × 640 map and checks all three stored channels in every cell. It found a peak gain of 11.2274 and zero maximum absolute error. The test verifies the map contents independently of Cycles and the display transform.

### What the camera gives up

In the second fitting the last band becomes hard to follow, even from the high camera. The [registration test](bench/refraction.py) casts a ray through each pixel centre and brackets the intersection with the broad waves. It perturbs the local normal with each short-wave set, solves for the transmitted direction and repeats a stripe classification through the longer waves alone. A hit is retained if the same blue strip or backing at the same level still projects there. It is an overlap measure. Reflections, unresolved crests, dark material, the gauge and leaves can all make a retained pixel hard to recognise.

| Twenty-one short waves | Nominal RMS slope | Deepest band retained from the dock | Retained from above |
| --- | ---: | ---: | ---: |
| 78–247 mm | .155 | 35% | 46% |
| 53–172 mm | .081 | 48% | 68% |
| 43–144 mm | .064 | 52% | 71% |

On the [turned geometry](water/TURNED.md), trace the upright return too. If the ray hits its front before the next top, the deeper stripe is occluded. Side flanks, bevel corners and openings are still approximations. The quieter waves retain 89%, 76%, 62% and 52% of the four broad-wave stripe footprints from the quay at width 1,024. The corresponding figures above the water are 93%, 85%, 79% and 74%. The numerical intersection residual was under four nanometres for the ideal wave equation. Interpolation of the actual mesh matters much more.

The turned flight changes the receiving polygons. Recompute the means over each tread's own X limits and local front and back edges. With 16,629,860 samples per solve, the worst repeat correlation of any map at the four depths is 0.9988 by day, 0.9942 at dawn and 0.9939 under the moon. A crest can shade a trough under a low sun. The current solve neglects that. At dawn its unnormalised average in the fine estimate ranges from 0.626 to 0.650 against 0.582 in the flat calculation. Use the **relative** pattern for comparison. An absolute radiometric prediction at low angles needs a self-shadow test.

## A separate test of the length of the water path

A bright network on the stone and a change of colour with depth are different questions. [Slab](bench/slab.py) uses a black sky and a near-point sun. A camera looks vertically down on four grey targets. There is no bend on the camera side of the water in this test. Each target has two halves. Both use a factor of 0.81 at the interface, the same RGB absorption in the volume and a diffuse reflector normalised to return one unit in clear air. The path lengths for the incident light differ.

If the depth is *d* and the sun is at elevation *a*, the straight segment has length *d* / sin(*a*). In flat water with index 1.333 the refracted length is *d* / √(1 − (cos(*a*) / 1.333)²). The expected return in channel *c* is 0.81 exp(−*k*₍c₎ (*d* + length)). Here *k* is (0.76, 0.145, 0.081) per metre. The 3,472 pixels on each half exclude the dividing line and the outer rim.

| 0.93 m target | Straight RGB | Refracted length RGB |
| --- | --- | --- |
| Dawn, 8.2° | 0.00281 · 0.27499 · 0.44299 | 0.13908 · 0.57875 · 0.67132 |
| Day, 37° | 0.12344 · 0.56573 · 0.66284 | 0.16525 · 0.59810 · 0.68377 |

**A failed control was informative.** The first CUDA exposure exceeded the 0.0005 tolerance by a wide margin. The largest error was +0.007195 in blue on the fourth step. The first step agreed. A CPU check with the same bounce allowance reproduced the excess. Higher targets present illuminated sides to the lower ones. Repeating the test with diffuse bounces set to zero preserved the directly lit top surface and removed the bounce from the sides. The peak direct error on CPU was under 0.000002 at both elevations. The [meter](bench/slab.cjs) tests both hypotheses. Only the isolated calibration disables diffuse bounces.

### What the optional treatment does

[Shortening the incident path](chord.py) compensates for excess loss on an existing homogeneous shadow segment by multiplying its transmission by exp(*k*₍c₎ × saved distance). The integrated experiment uses total extinction, absorption plus scattering, to approximate the unscattered incident beam. The renderer still samples the straight shadow. This changes neither the actual ray direction nor which object blocks it. Scattered paths, moving waves, multiple surfaces and the relationship between the new entrance point and shadowing need further tests.

The [shader](focusing.py) uses a separate angular test for the key light. It restricts the ratio to the inner stair region and depths that agree with the decorated tread to within 14 mm, tapering to zero by 21 mm. A maximum reduction of six metres limits extrapolation. Values at the shadow interface can exceed one because the renderer has already charged for the longer water column. This is a local compensation experiment. It does not describe a passive material with gain. **Do not copy the node group into a general glass or water material.**

| Flag | Camera normals | Redistribution | Shorter loss path |
| --- | --- | --- | --- |
| `ripple` | Short and broad waves | Off | Off |
| `focus` | Same | Yes | Off |
| `short` | Same | Off | Yes |
| `chord` | Same | Yes | Yes |

For the length-only comparison choose `ripple` and `short`. For the gain comparison with the shorter path held, use `short` and `chord`. The two latter flags narrow the receiving region. Compare changes on the tops of the steps, away from exposed risers.

## Which rays reach the sun?

[Compare the two paths](index.html#detail=routes) · [Day](index.html#detail=routes&a=2&b=3) · [Moonlight](index.html#detail=routes&a=4&b=5) · [Independent dawn sample](index.html#detail=routes&a=1&b=7)

Turning the stair toward the observer makes its vertical faces visible. It also puts a higher slab between the low sun and each lower tread. A camera can see stone even when it receives little direct light.

The [geometry survey](bench/occult.py) asks how many **identical site and source pairs** have a clear path by each of two routes. Follow the first path straight from site to disc. On the second path, trace up through water towards the same point on the disc. Multiply the horizontal components of the unit direction by 1/1.333 under water. Choose the positive vertical component which restores unit length. At Z = 0, continue in the original air direction. Each segment can meet a solid. For both, ignore the sea surface mesh, volume boundaries and hidden objects. Count a thin glass enclosure as a geometric obstruction. Neither test estimates optical transmission through it.

Each footprint is gridded in X and the local stair coordinate. Pick one jittered point in each cell. A probe identifies nearly horizontal, upward-facing limestone, tessera, rule, tally or backing within 16 mm of the nominal plane. Skip open joints, steep bevels and cells where the first surface does not qualify. The cell marks the sampled location to within one grid interval. Cream means all source directions clear, blue means none, and the empty dark cells carry no measurements. Percentages use only valid sites and equally weighted directions on the finite disc. The [map builder](bench/traces.cjs) verifies every cell against its declared state counts, the obstruction totals, the outer geometry, the paired site count and the original source files.

| Depth | Dawn, straight → bent | Dawn repeat | Day | Moon |
| --- | ---: | ---: | ---: | ---: |
| 0.14 m | 13.51 → 18.91% | 13.38 → 18.80% | 86.93 → 90.82% | 90.89 → 93.72% |
| 0.35 m | 2.72 → 12.20% | 2.50 → 12.22% | 60.77 → 74.68% | 76.32 → 83.86% |
| 0.61 m | 0.41 → 11.46% | 0.45 → 11.07% | 42.94 → 62.06% | 69.74 → 81.17% |
| 0.93 m | 1.20 → 13.87% | 1.19 → 13.41% | 32.31 → 54.78% | 64.92 → 79.78% |

At 35 cm the first dawn has 60,086 ray pairs. Of these, 598 clear the harbour in both tests, 1,039 only when traced straight, 6,732 only with refraction and 51,717 in neither. Limestone accounts for 33,784 of the straight paths' first solid obstructions. At 93 cm even the higher day sun gives a 22.47 percentage point difference. The straight and bent paths still have more in common there than at dawn. The night survey concerns the moon alone.

**Decision.** A shorter optical path can restore colour on an existing shadow ray. It cannot deliver sunlight to a place that the straight ray misses. We retain the length comparison as an isolated sensitivity test. Never use these percentages as brightness multipliers. The survey does not predict light through moving crests, partial transmission, cloudy air, scattering in the inlet or indirect reflection. The next test must vary visibility and loss independently and carry irradiance to the receiver as a separate quantity.

The first dawn and day use a 121 × 47 grid on each level, seed 814 and 13 directions per site. The night uses 89 × 41 and seven directions. The second dawn uses 133 × 59, seed 2767 and 17 directions. Disc samples are a deterministic spiral, so the repeat changes grid jitter and direction count, with neither independent noise claims nor a statistical confidence interval. The machine-readable data and eight diagrams live in `joint/steps-1`. Reproduce the geometry from the corresponding code snapshot. Use the same `--fit`, `--craft` and `--fittings` settings as `model-7c`. Lighting of the receiver and wave normals do not enter this survey.

```powershell
$fixture = @('--fit','wall','ledge','turned','clear','kite','cartridge',
  '--fittings','pivots','meridians','valve','staff','buoys','stand','cleat','reader',
  '--craft','transit','sockets','high','spillway','wake','slivers','azure','wick','rain','hill','spring','launch','bracket')
.\run.ps1 -m scenes.tide_gate.bench.occult "$out/steps-1" dawn --grid 121 47 --samples 13 @fixture
.\run.ps1 -m scenes.tide_gate.bench.occult "$out/steps-1" day --grid 121 47 --samples 13 @fixture
.\run.ps1 -m scenes.tide_gate.bench.occult "$out/steps-1" night --grid 89 41 --samples 7 @fixture
.\run.ps1 -m scenes.tide_gate.bench.occult "$out/steps-1" dawn --grid 133 59 --samples 17 --seed 2767 @fixture
node scenes/tide_gate/bench/traces.cjs "$out"
```

The [direct light experiment](SUNLIGHT.md) now measures those separate losses over the moving surface. [At the camera](GLARE.md), turning an analyser tests the reflected image of the sky on the return path.

## Can a shorter path rescue the dawn?

The [four exposures](index.html#detail=length) look surprisingly alike. A nearly horizontal straight ray through 93 cm of water travels about 6.52 m. With refraction at a flat boundary, that underwater leg measures about 1.39 m. In an isolated slab the difference in red transmission is large. In the actual stairwell, the light may never get there.

The first frame uses a uniform straight shadow factor of 0.81. The second applies the shorter loss only within a thin slab at each stone. The third adds concentration in the same slab. The fourth keeps the straight attenuation and tests concentration over a wider range of heights. It is included to show why the depth guard matters.

| Area | Pixels | Straight Y | Shorter Y | Shorter and focused Y | Shorter Δ print | Add focus Δ print |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 14 cm | 4,722 | 0.16561 | 0.16681 | 0.16546 | 0.450 | 1.031 |
| 35 cm | 15,620 | 0.14403 | 0.14416 | 0.14396 | 0.068 | 0.111 |
| 61 cm | 18,137 | 0.11599 | 0.11599 | 0.11599 | 0.003 | 0.005 |
| 93 cm | 18,493 | 0.09259 | 0.09259 | 0.09259 | 0.002 | 0.003 |
| Water beyond | 7,938 | 11.18750 | 11.18750 | 11.18750 | 0.006 | 0.010 |

Y is the average linear luminance before the display transform. The open patch includes a glint of the actual sun. The last two columns give the mean **absolute** change in display brightness out of 255, first from the original to the shorter path and then from shorter to shorter plus focusing. Fixed masks are estimated through flat refraction. Grain and the denoiser contribute to tiny changes at the edge of a pattern. This is one seed.

The treatment has the strongest effect at the shallow end. Neither change reaches even 0.005 display levels before rounding at 61 or 93 cm. The [ray survey](index.html#detail=routes) gives a reason. Shortening a path in the attenuation calculation cannot redirect a blocked path through a gap. Increasing the map contrast would leave this geometric problem intact. Keep this experiment as a measure of sensitivity. The combined treatment remains provisional.

The archive `joint/tidal-3` uses the quiet waves, the turned flight, seed 1827, five volume bounces and 56 samples. Both focused scenes reopened with an exact copy of the packed map in all channels. Run the following after defining the same `$fixture` as in the survey.

```powershell
.\run.ps1 -m scenes.tide_gate.bench.shallows "$out/loss" dawn --width 896 --samples 56 --sub 4 --spectrum quiet --save @fixture --cases ripple short chord focus
node scenes/tide_gate/bench/mosaic.cjs "$out/loss" dawn-ripple dawn-short
node scenes/tide_gate/bench/mosaic.cjs "$out/loss" dawn-short dawn-chord
node scenes/tide_gate/bench/mosaic.cjs "$out/loss" dawn-chord dawn-focus
.\run.ps1 -m scenes.tide_gate.bench.reopen "$out/loss/dawn-chord.blend" "$out/loss/dawn-focus.blend" --check-source
```

## Replay

Run from the Studio folder. Set `$out` to a new directory. These commands produce measurements, scene-linear EXRs, denoised viewing copies and a portable packed scene. The paired rendering checks that the two views have identical light, camera, receiver and normal inputs. Hardware, version, seed and all light groups are recorded per exposure where requested.

```powershell
.\run.ps1 -m scenes.tide_gate.bench.flux "$out/maps" --sub 4
.\run.ps1 -m scenes.tide_gate.bench.receiver "$out/probe"
node scenes/tide_gate/bench/receiver.cjs "$out/probe"
.\run.ps1 -m scenes.tide_gate.bench.slab "$out/slab" --angles 8.2 37
.\run.ps1 -m scenes.tide_gate.bench.slab "$out/slab" --angles 8.2 --bounce
node scenes/tide_gate/bench/slab.cjs "$out/slab" slab-8p2 slab-37p0 slab-8p2-indirect
.\run.ps1 -m scenes.tide_gate.bench.shallows "$out/shelf" day --save --cases ripple focus base
node scenes/tide_gate/bench/mosaic.cjs "$out/shelf" day-ripple day-focus
.\run.ps1 -m scenes.tide_gate.bench.reopen "$out/shelf/day-focus.blend" --check-source

$hostFit = @('--fit','wind','crown','shoal','rim55','prism','cartridge',
             '--fittings','pivots','meridians','valve','staff','buoys','stand')
.\run.ps1 -m scenes.tide_gate.bench.shallows "$out/repeat" day --width 1152 --samples 80 --sub 4 --spectrum inlet --save @hostFit --cases ripple focus repeat-ripple repeat base
node scenes/tide_gate/bench/mosaic.cjs "$out/repeat" day-ripple day-focus day-repeat-ripple day-repeat
.\run.ps1 -m scenes.tide_gate.bench.reopen "$out/repeat/day-focus.blend" --check-source
.\run.ps1 -m scenes.tide_gate.bench.refraction "$out/sight" --width 1152 --profiles inlet quiet lee
.\run.ps1 -m scenes.tide_gate.bench.refraction "$out/turned" --width 1024 --turned --profiles quiet lee inlet
.\run.ps1 -m scenes.tide_gate.bench.flux "$out/turned-maps" --sub 4 --turned --spectrum quiet --modes day dawn night
```
