# Which step gets the most sun?

[Day and dawn](index.html#detail=direct) · [The gate’s shadow](index.html#detail=direct&a=3&b=4) · [Underwater shadows](index.html#detail=direct&a=4&b=5) · [Water loss](index.html#detail=direct&a=5&b=0) · [Turn the analyser](index.html#detail=glare)

The first three steps get darker with depth at dawn. The fourth catches a little more direct light than the third. Compare the upper-right wedge before and after the rays meet the gate. The deeper stone has a wider view through the opening. It loses more light along the water path, yet finishes ahead.

![Direct dawn irradiance over the turned steps](plates/direct-0.webp)
![Same steps in daylight](plates/direct-1.webp)

These are calculated fields in plan view. The camera, bounced light and the colour of the stone play no part. The yellow streaks are places where a wave gathers more light onto a smaller area. The brightest colour starts at 2.5 times the unblocked horizontal irradiance at that hour. All higher values are still present in the readings.

## Follow one bundle at a time

The [earlier survey](FOCUSING.md#which-rays-reach-the-sun) measured clear directions under a flat interface. Here the quantity is power per unit area arriving on a sheet 13 mm above each tread. At this height the rule, joint and bevel do not cut through the sheet. A plant or the next higher step can cast a shadow. The plan includes the full slab. For the means, keep 52 mm away from each end in X and the local stair coordinate.

| At dawn | After the surface | After nearby crests | After the gate and buoys | After submerged obstacles | After extinction |
| --- | ---: | ---: | ---: | ---: | ---: |
| 14 cm | 66.67% | 66.46% | 18.88% | 15.69% | **14.65%** |
| 35 cm | 64.49% | 64.36% | 15.00% | 7.78% | **6.43%** |
| 61 cm | 62.82% | 62.77% | 12.59% | 6.84% | **4.96%** |
| 93 cm | 64.19% | 64.16% | 18.90% | 9.58% | **5.94%** |

The five columns share every ray. The largest loss at dawn is in the air path through solid architecture. For the second step, underwater obstacles then remove nearly half the remaining direct light. The next intervention worth testing is where the sun sits between the pillars. Increasing the strength of the caustic texture would leave those blocked paths dark.

### Absolute and relative brightness

Each colour key uses that hour's full, direct horizontal light in air as its denominator. The natural key in the [harbour](vault.py) is an artistic lighting choice. The Y units below belong to this model. They are unsuitable for predicting illuminance at a real site.

| Hour | Reference Y₀ | 14 cm | 35 cm | 61 cm | 93 cm |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dawn, 8.2° | 0.6582 | 0.0964 | 0.0424 | 0.0326 | 0.0391 |
| Day, 37° | 5.7667 | 4.4551 | 3.5888 | 2.7912 | 2.1912 |
| Moon, 29° | 0.3285 | 0.2514 | 0.2216 | 0.2032 | 0.1797 |

By day the deepest level receives 38.00% of the daylight reference. At night it retains 54.71% of a much weaker blue reference. The latter is about a twelfth of the former in absolute Y. The bright blue moon in this fiction also reaches the stone more directly than the warm sun at dawn. The lamp circuits are excluded from this calculation at all hours.

## How to read the calculation

1. [Launch](bench/sunbed.py) a uniform solid-angle sample from the finite disc for each jittered surface cell. The analytic surface uses the five long waves and 21 shorter waves from the quiet profile. Include the projected area of each tilted piece and the energy transmitted at the first Fresnel crossing. Hold the reference horizontal flux fixed. Do not divide each tread by its own mean.
2. Test the incident and transmitted legs against the other [crests](bench/crest.py). Bound the possible curvature from the amplitudes, wave vectors and ray direction. A quadratic bound certifies the next safe advance. The far limit lies above every crest or below every trough. Flag any unresolved ray separately. Of 1,718,224 forward bundles reaching a tread footprint at dawn, 22,231 meet a nearer wave on the way in. No water-side ray escapes back through a trough. No case remained ambiguous.
3. Intersect the actual [evaluated solids](bench/solids.py) above the entrance point and along the bent path below. The fast triangle list drops geometry outside a conservative swept volume. Each source direction has its own water length. Glass in an intervening solid counts as a stop. Clouds, sea smoke and other volume boundaries are excluded.
4. For the surviving direct path of length *s* in metres, multiply channel *c* by exp(−*s* × (*absorption* + *scattering*)₍c₎). The coefficients are (0.785, 0.209, 0.181) per metre for this inlet. Scattering out reduces this beam. Light arriving by any later scattering event lies outside this direct measurement.
5. [Deposit](bench/photons.py) the separate contributions on a 512 × 640 grid at 8.75 mm pitch. A small tent filter preserves total power. The first four planes record the cumulative factors. The last three store red, green and blue after extinction. Weight the latter by the key colour and the linear Y coefficients, then divide by the key colour's Y to obtain the relative map. The [reader](bench/direct.cjs) verifies the raw array hash, shape, geometry and equality of all measured totals before drawing any diagram.

| Reference | What it informed |
| --- | --- |
| [Hieronymi, Monte Carlo code for the study of the dynamic light field at the wavy atmosphere–ocean interface](https://doi.org/10.2971/jeos.2013.13039) | Include the possible shadow of a neighbouring wave, especially near the horizon. |
| [Hieronymi and Macke, Ocean Science](https://os.copernicus.org/articles/8/455/2012/os-8-455-2012.html) | Look for a distribution of local gains and shadowed patches at several depths. Their open sea and this harbour have different conditions. |
| [Pharr, Jakob and Humphreys, Specular reflection and transmission](https://www.pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) | Test direction, power and index conventions at the first intersection. |
| [Pharr, Jakob and Humphreys, Progressive photon mapping](https://pbr-book.org/3ed-2018/Light_Transport_III_Bidirectional_Methods/Stochastic_Progressive_Photon_Mapping) | Keep track of deposited power, area and estimator support. This study uses one forward crossing and a fixed grid. |

## Checks and boundaries

* With flat water and all solids removed, the largest difference between the average and the analytic Fresnel and exponential result is 0.000131. The third and fourth levels receive 42.68% and 36.81%. Putting the harbour back in front of this still surface gives 4.96% and 5.02%.
* The full acceleration check compares 2,048 rays in air and 2,048 in water at each hour to the native scene query. No disagreement in hit status. The largest distance difference in those checks is below 0.030 mm. A separate dense height check covers the wave test.
* The main dawn launches 20,148,480 samples. The main day launches 11,116,800. Both use a 4 × 4 subdivision. With a second seed and a 2 × 2 subdivision, every area mean changes by less than 0.11 percentage points. The weakest spatial correlation in the four footprints is 0.972 at dawn and 0.997 by day. Those repeats exercise sampling error only.
* Changing the clearance from 13 to 22 mm and the seed changes the first dawn result from 14.75% to 15.50% at 2 × 2. The corresponding first-plane correlation falls to 0.797. A displaced plane can change the caustic pattern much more than a new seed. The exact illumination at a curved tile, joint, leaf or riser remains an open problem.
* The analytic surface is independent of the renderer's triangle interpolation and shading perturbation. These maps do not replace the camera image. Compare the [actual rendered alternatives](index.html#detail=length), then check [the path back to the observer](GLARE.md). Never turn the yellow areas into extra lights.

## Which opening should the sun use?

A more open path can deliver **less** light. At 18.5° across and 5.6° up, almost 58% of paths in a flat-water survey miss every obstacle. At 21° across and 6.8° up, only 45% miss them. Yet the second opening delivers 4% more light on the stairs. In the first opening the sun grazes the surface. The projected area is smaller and the waves hide one another more often.

[Openings](bench/sunclock.py) first examined 184 directions, then 144 in a narrower sweep on the seventh harbour. Seven were checked on the ninth, with 53 directions on the finite solar disc and a stratified 31 × 13 grid on each level. The [energy calculation](bench/sunbed.py) follows six of them across the same submerged structure. Both later checks use the ninth fitting with the revised wall of mist. Scattering by the air and the cloud volumes are outside this calculation.

| Across, up | Disc seen by eye | Glint path clear | Fibres in sunlight | Flat routes | Hidden by crests | Share of Y₀ | Direct Y at steps |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 22.50°, 8.20° | 100% | 32% | 30.79 | 14.22% | 1.29% | 7.41% | 0.04880 |
| 21.00°, 8.20° | 30% | 15% | 25.58 | 31.20% | 1.33% | 14.25% | 0.09378 |
| 22.00°, 6.35° | 60% | 17% | 30.34 | 31.05% | 5.03% | 13.80% | 0.07044 |
| 21.75°, 6.35° | 87% | 55% | 39.30 | 33.40% | 5.04% | 15.04% | 0.07675 |
| **21.00°, 6.80°** | **94%** | **100%** | **35.45** | **44.53%** | **3.78%** | **20.68%** | **0.11297** |
| 18.50°, 5.60° | 100% | 100% | 43.66 | 57.79% | 8.37% | **24.09%** | 0.10848 |

* **Sightlines** use opaque boundaries. The glint starts at the specular point for a level mirror and checks the direction to the sun. The first two columns are fractions of 53, so one direction accounts for about two percentage points. For each of the 234 fibres, add the fraction of the disc visible from its centre. That gives the equivalent count. It cannot say how many points the camera resolves. The three sets of clear rays all missed the 42 cloud volumes’ bounding shapes.
* **Flat routes** weight each level equally. **Hidden by crests** counts tested air paths in the moving-water calculation. Those paths have different projected areas. Keep the two columns separate.
* **Power** is averaged by area over 9.839 m² on the interior measuring planes. The open reference Y₀ includes the sine of the elevation. It falls from 0.658 at 8.2° to 0.450 at 5.6°. The last column is on one common scale in scene units. The same source strength, colour, disc diameter, wave field and extinction coefficients apply throughout. At 21°, 6.8° the four values are 0.18775, 0.12490, 0.07776 and 0.07831. The camera may still pick up more of the reflected sky.
* **Repeats** use 4 × 4 subdivision and seed 907 against 2 × 2 and seed 609. The three strongest results repeat at 0.09401, 0.11286 and 0.10842. Minimum spatial correlation over all twelve footprints is 0.9817. Two initial fine grids each reached the crest iteration limit once. The repeated calculations in `sunbed-3` raise the cap from 128 to 2,048 and leave zero unresolved rays. The [independent reader](bench/passages.cjs) rejects an unresolved count. It reopens every float array, checks its source files and recomputes the means.

The best of these six for light reaching stone is **21°, 6.8°**. It also exposes the whole glint in the ideal mirror. The 21°, 8.2° opening is a useful counterexample. It screens most of the reflection while admitting nearly twice as much direct light onto the flight as the original direction. Keep the original hour for earlier comparisons and change only the bearing and height for this trial.

## Is the extra light visible from the dock?

[Compare the four openings](index.html#detail=passage&marks=stone). **Look for the right arm passing in front of the sun.** The most intense direct light on the stone coincides with the largest count of near-white pixels over the steps. Raising the sun by 1.4° at the same bearing screens much of the reflection. The cost is a partly hidden sun and a smaller illuminated patch inside the locker.

| Across, up | Direct Y at stone | Near-white in box | Longest vertical run | Near-white over steps | 14 cm | 35 cm | 61 cm | 93 cm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 22.50°, 8.20° | 0.04880 | 2,646 | 68 | 449 | 110 | 277 | 34 | 28 |
| **21.00°, 8.20°** | **0.09378** | **1,237** | **28** | **106** | 0 | 19 | 0 | 87 |
| 21.00°, 6.80° | 0.11297 | 3,352 | 59 | 894 | 142 | 276 | 137 | 339 |
| 18.50°, 5.60° | 0.10848 | 2,419 | 43 | 559 | 113 | 262 | 92 | 92 |

The [glitter meter](bench/glitter.cjs) uses a common exposure at 1,024 × 576, seed 1827 and 40 samples per pixel on the ninth harbour. These are four full renders with a moving sun and sky and the same directional spectrum, lamp settings, wave geometry and camera. Each uses the reference shadow branch. The power column comes from the independent calculation above. There is no painted streak or projected power map in these images.

* **Near-white** means 0.2126 R + 0.7152 G + 0.0722 B ≥ 248 in the 8-bit display PNG. Exposure and the AgX print transform affect this count. The raw Natural group retains values above one. The count says how much bright detail crowds into a narrow range on this display.
* **Box** covers 36,530 pixels between (688, 400) inclusive and (969, 530) exclusive. It spans open water and the reflected sun. Select [Glitter](index.html#detail=passage&marks=frame) to see its extent.
* **Steps** use four disjoint [refracted masks](bench/mosaic.cjs), covering 946, 2,428, 2,532 and 3,308 pixels. They omit edges and the gauge, assume a flat interface and cover only the interiors. Waves can displace an individual tile. The box and step masks overlap. Do not sum those two columns.
* **Decision**. Keep the 22.5° bearing for the original dust control. Try the more shaded 21° opening in the complete design before choosing a new dawn. An occluded disc, a narrow strip of glare and a well lit stair are three separate observations. The broad illumination in the locker and the handful of large tufts need their own checks. [NOAA’s account of glitter on water](https://www.psl.noaa.gov/outreach/education/science/glitter/) explains why a level mirror predicts a point, while differently inclined facets give a glitter path.

## Replay

The matched host is `joint/model-7c`. The inputs, scripts, hashes, raw arrays and diagrams live in `joint/sunbed-1`. Its early records use `water` for the crest counters. The physical inputs come from the matched host's `parts.water`, checked against each saved sum of coefficients. New runs additionally preserve `medium` in the same record.

Set `$out` to the evidence root with the original host and define `$fixture` as in the [solar survey](FOCUSING.md#which-rays-reach-the-sun). Run from Studio using an empty target folder for a new series. Use the paired source snapshot for an exact repeat.

```powershell
$dest = Join-Path $out 'sunbed-1'
.\run.ps1 -m scenes.tide_gate.bench.crest
.\run.ps1 -m scenes.tide_gate.bench.sunbed $dest dawn --profile flat --empty
.\run.ps1 -m scenes.tide_gate.bench.sunbed $dest dawn --profile flat @fixture
foreach ($hour in 'dawn','day') {
  .\run.ps1 -m scenes.tide_gate.bench.sunbed $dest $hour --sub 2 --seed 609 @fixture
  .\run.ps1 -m scenes.tide_gate.bench.sunbed $dest $hour --sub 4 --seed 907 @fixture
}
.\run.ps1 -m scenes.tide_gate.bench.sunbed $dest night --sub 3 --seed 609 @fixture
.\run.ps1 -m scenes.tide_gate.bench.sunbed $dest dawn --sub 2 --seed 845 --offset .022 @fixture
node scenes/tide_gate/bench/direct.cjs "$out"
```

### Replay the change in bearing

The later snapshots are `sundial-3/code` for the final flat survey, `sunbed-2/code` for the six maps and the 18.5° repeat, and `sunbed-3/code` for both 21° repeats. The difference in the two map programs is confined to the crest iteration limit. To repeat from a snapshot, put its `code` directory first on the Python path and run the matching module there. Leave the original data untouched.

```powershell
$fit = '--fit wall ledge smalt octant kite cartridge --fittings pivots meridians valve staff buoys stand cleat reader --craft transit sockets high spillway wake slivers azure wick rain hill spring launch bracket footlight whitewater turnwake abutment roses ports race ridge petals'.Split(' ')
$directions = @(@(22.5,8.2),@(21,8.2),@(22,6.35),@(21.75,6.35),@(21,6.8),@(18.5,5.6))
$survey = @('--pick',22.5,8.2,'--pick',25,8.2,'--pick',21,8.2,'--pick',21.75,6.35,
            '--pick',21,6.8,'--pick',18.5,5.6,'--pick',22,6.35)
.\run.ps1 -m scenes.tide_gate.bench.sunclock "$dest/picks.json" --samples 53 --grid 31 13 --seed 2376 @fit @survey
foreach ($pair in $directions) {
  $a,$e = $pair
  .\run.ps1 -m scenes.tide_gate.bench.sunbed $dest dawn --sub 2 --seed 609 --dawn-key $a $e @fit
  if ($a -in @(18.5,21)) {
    .\run.ps1 -m scenes.tide_gate.bench.sunbed $dest dawn --sub 4 --seed 907 --dawn-key $a $e @fit
  }
}
node scenes/tide_gate/bench/passages.cjs "$out"
```

The last command checks the recorded layout under `$out` and writes the combined measurements to `sunbed-3/passages.json`. The rendering controls use the ordinary shadow path with the same short ripples. The earlier bounded correction for a straight shadow is outside its tested range below 8.2°.

Use the archived `lightmap-1/code` with that same ninth fitting for the four uncropped prints. Run each with the flags above in `$fit`. For a new set, keep a separate destination. The readout expects `sunbed-3/passages.json` alongside the four-print folder in the same relative layout.

```powershell
foreach ($pair in @(@(22.5,8.2),@(21,8.2),@(21,6.8),@(18.5,5.6))) {
  $a,$e = $pair
  $suffix = 'inlet-{0}-{1}' -f [int]($a*100),[int]($e*100)
  .\run.ps1 -m scenes.tide_gate.expose $dest dawn --view inlet --width 1024 --samples 40 --bounces 5 --groups --suffix $suffix --dawn-key $a $e --focus ripple --spectrum quiet @fit
}
node scenes/tide_gate/bench/glitter.cjs "$out" lightmap-1
```

The `-highlights.png` overlays mark the box in gold, the near-white areas inside it in red, and the step interiors in turquoise. The interactive edition always starts with unmarked prints. The [archive check](bench/comparisons.cjs) matches every original PNG, raw Natural pass and record to its digest and cross-checks each angle against the receiver measurements.
