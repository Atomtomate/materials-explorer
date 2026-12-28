# Which light keeps us from seeing a step?

[The harbour](index.html) · [Light reaching the stone](FOCUSING.md) · [The new flight](water/TURNED.md) · [Ledger](LEDGER.md)

The lower the eye, the more of the view comes from the sky. The painting shows grain, a gold rule and the face of each submerged step. From the actual dock the eye looks nearly parallel to the water. Is changing the observer enough to reveal those details? We can turn a polarising filter while keeping the receiver and its illumination fixed.

## What we can test

The [analyser](analyser.py) resolves the **first camera crossing of the sea**. Both the reflected and refracted incident light are assumed to be unpolarised. Absorption, scattering, lighting of the steps, the sky and the shape of the waves are left in the original scene. The filter would lose a stop on an unpolarised reference, so the treatment includes a compensating stop. This leaves an unpolarised part of the picture at its original exposure.

| Source | Decision it informs |
| --- | --- |
| [RP Photonics, Fresnel equations](https://www.rp-photonics.com/fresnel_equations.html) | Evaluate the two power reflectances at each view angle. The complementary transmitted powers use the same local planes. |
| [RP Photonics, Brewster’s angle](https://www.rp-photonics.com/brewster_s_angle.html) | Use the vanishing p reflection as a unit test. The step angle as seen from the dock is much more oblique. |
| [Mitsuba, polarisation](https://mitsuba.readthedocs.io/en/stable/src/key_topics/polarization.html) | State the reference axes and keep the distinction between an analyser at one interface and full transport with a changing polarisation state. |

At a locally flat patch, let **d** point towards the eye and **n** be the chosen normal. Project the camera's up axis onto the plane perpendicular to **d** and normalise it to get **u**. The second setting turns this projected axis by 90° within the same plane. For refractive index ratio η = 1.333 from air into the inlet and weight w, the power split is

```text
ci  = clamp(n · d, 0, 1)
ct  = sqrt(1 − (1 − ci²) / η²)
Rs  = ((ci − η ct) / (ci + η ct))²
Rp  = ((η ci − ct) / (η ci + ct))²
s   = unit(d × n)
w   = (u · s)²
R   = w Rs + (1 − w) Rp
T   = 1 − R
```

At normal incidence Rs equals Rp, so the arbitrary orientation there is harmless. `up` uses w, `right` uses 1 − w, `neutral` uses ½, and `partial` averages the neutral and up settings. The arithmetic mean of the crossed settings should recover the neutral transfer **in linear light**. It need not agree after a display transform.

## Test of the interface

An [orthographic fixture](bench/axes.py) uses 30 faces. At each of six inclinations the first column retains the ordinary glass shader. The next four use the proposed split. A reflected ray returns red and a transmitted one blue. The [meter](bench/axes.cjs) reads the central 22 × 80 pixels of each face in the original EXR. Incidence is in the vertical plane. The up setting therefore selects p and the crossed setting selects s.

| Incidence | Native glass | Neutral | Up | Crossed | Half effect |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0° | 0.02038 | 0.02038 | 0.02039 | 0.02037 | 0.02034 |
| 36° | 0.02284 | 0.02284 | 0.00838 | 0.03734 | 0.01561 |
| 53.123° | 0.03912 | 0.03913 | 0.00000 | 0.07827 | 0.01956 |
| 68° | 0.11195 | 0.11195 | 0.03237 | 0.19156 | 0.07213 |
| 77° | 0.25795 | 0.25793 | 0.15167 | 0.36418 | 0.20484 |
| 83° | 0.47323 | 0.47325 | 0.37034 | 0.57620 | 0.42180 |

These are GPU measurements at zero roughness. The largest error against the formula is 0.000035. The greatest deviation of the crossed average from neutral is 0.000027. Red plus blue differs from one by at most 0.000000075. An independent CPU run has maximum errors of 0.000181, 0.000160 and 0.000000068 respectively. The CPU and GPU samples need not coincide. The archived reports live in `joint/axes-ref` and `joint/lenses-1`.

## What the camera actually sees

The mean flat-water incidence in the four stone apertures is 80.73°, 79.92°, 78.62° and 77.03°. Even a perfectly aligned linear analyser leaves substantial reflection. The crest angle, local plane of incidence and what is reflected there all change across the water. A bright reflection can survive, and a pale stone can brighten when transmission increases.

The [field meter](bench/angle.cjs) works in full camera coordinates before selecting pixels from the crop. Each ray bends at the mean waterline and meets the nearest top or vertical face of the stepped volumes. It excludes the staff and a margin at each boundary. These are area estimates through a moving surface. Open water, a narrow strip through the glint, an exposed patch of oak and the staff are independent checks. The measured areas are fixed across all settings.

## Does the analyser recover the flight?

[Neutral and up](index.html#detail=glare) · [Crossed settings](index.html#detail=glare&a=1&b=2) · [Direct light on the tiles](SUNLIGHT.md)

![Dawn water at the up setting](plates/glare-1.webp)
![The same inlet with the crossed setting](plates/glare-2.webp)

I see a slightly more coherent band below the staff at the up setting. The reflected sky still breaks up the second step. In the crossed print the reflection spreads over the joint again. The exposed oak and brass staff hold their value. **Keep the filter as an observation tool.** It does not rescue the full four-level reading.

| Fixed region | Pixels | Neutral | Up | Crossed |
| --- | ---: | ---: | ---: | ---: |
| Sun in water · linear Y | 2,700 | 100.94433 | 76.96497 | 126.35507 |
| Open channel · linear Y | 3,075 | 0.28613 | 0.24395 | 0.32992 |
| Oak · linear Y | 2,944 | 0.11357 | 0.11357 | 0.11357 |
| Staff · linear Y | 2,205 | 0.20624 | 0.20624 | 0.20624 |
| First face · print | 1,850 | 10.36 | 14.09 | 6.95 |
| Second face · print | 4,109 | 27.02 | 34.07 | 22.88 |
| Third face · print | 8,614 | 30.98 | 31.86 | 29.30 |
| Fourth face · print | 11,610 | 20.09 | 23.80 | 17.10 |

The print entries use the mean display value of the top minus that of the corresponding face in levels out of 255. Each face has a separate top aperture. Reflection from the small solar disc supplies very high values in some regions. The neutral mean in the glint is 100.94 but its median is only 0.91. The result on screen depends heavily on the display curve.

### A mean can hide failure

Across 345,492 pixels, the signed difference between the average of the two axes and the neutral linear sum is −0.01354%. Across the 75,186 pixels of the step apertures it is −1.376%. Inside the first upright face it is **−22.65%**. The clean agreement on the smooth orthographic targets does not survive in every part of this finite-sample photograph.

An exploratory split puts a pixel in the high group if *any* of the three raw Y readings exceeds 10. This selects the same coordinates on all three exposures. Fourteen such pixels out of 1,850 contain **87.78%** of the first face's neutral signal. They account for −1,160.84 of the total −1,162.61 difference there. The other 1,836 pixels give −0.28%. With thresholds of 5, 20, 50 and 100 that latter difference stays between −0.32% and −0.26%. In a separate spatial check, the 28,986 step pixels to the left of 79% of the camera width give −0.0021% collectively.

Keep the intact apertures for the results. The separate counts show how strongly the apparent agreement depends on a few extreme samples. A higher-sample repeat of the glint and the first face would be needed to separate noise in these rare paths from any bias. Do not interpret the ratios on those two patches as precision estimates of the Fresnel coefficients.

## Limits

Cycles receives the real water normals and the original volume. The direct camera crossing uses two GGX closures weighted by the Fresnel fractions at the shading normal. The original glass shader uses a different combined closure. At finite roughness the two formulations may differ even in neutral. Multiple reflections between facets, the polarisation of the sky, light scattered in the water and an already polarised incident field lie outside this comparison. The filter is a diagnostic camera. It cannot change which solar rays reach the stone.

## Replay

From the Studio folder, set `$out` to an empty destination and use the same `$fixture` array as in the [solar survey](FOCUSING.md#which-rays-reach-the-sun). The numerical fixture uses the default GPU when available. Run it in a second directory with the CPU backend for an independent check.

```powershell
.\run.ps1 -m scenes.tide_gate.bench.axes "$out" --samples 128 --roughness 0
node scenes/tide_gate/bench/axes.cjs "$out" axes-0
foreach ($axis in 'neutral','up','right') {
  .\run.ps1 -m scenes.tide_gate.expose "$out" dawn --width 1792 --samples 80 --bounces 5 --crop 878 630 1792 1008 --suffix $axis @fixture --focus chord --spectrum quiet --sub 4 --analyser $axis
}
node scenes/tide_gate/bench/angle.cjs "$out" dawn
```
