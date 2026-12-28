# The star and its stored light

[Drop-in component](module.py) · [Results](report.json) · [Numbers](measurements.json) · [Replay and tests](REPLAY.md) · [Studio light brief](../../../concepts/transport/EMISSION.md)

**At the model-9 camera** · [The two passive edges](edge/README.md) · [Measured prints](edge/edges.png)

For 1024 px I recommend the [Cobalt bevel](edge/option.py) on Kite. Across two seeds the weak daylight crossings fall from 86 and 92 to 41 and 46 out of 490. It also improves the active silhouette at the same emission. The [Pale bevel](edge/pale.py) is the brighter alternate when the priority is a 512 px daylight preview. Keep the finish fixed across moods.

**For the fitted harbour** · [The larger compass](size/README.md) · [Measured prints](size/native.png) · [Check the wires](size/installed.json)

I recommend [Kite](kite.py) with its uniform emitting back. In a clean scene call `kite.build(scene, "field")` in place of the first builder. At the same integrated outward RGB output, it adds 31.6% to Prism’s projected area. No plain ivory sample is covered by the stone itself. Its shifted end fitting covers four. At night, switching on Kite adds .18965 and .09640 blue at the two marks in the model-4 housing, averaged over two seeds. The separate split back changes the printed marks by less than one blue code in the first seed. Both options leave every artificial source in the component at zero by day.

**Through the globe** · [The 135 mm Prism option](globe/GLOBE.md) · [Where the UV reaches](globe/ULTRAVIOLET.md) · [First report](globe/stage1.json)

The fitted original lights both ivory marks through the glass. The deeper blue [Prism cut](prism.py) keeps about 95% of the night spill and clears the pale centre in the active stone. Use `prism.build(scene, "field")` **in place of** the original builder to try it. The measured night differences average .1905 and .0949 in linear blue. All 303 samples gain light in both seeds. The marks remain visible when the jewel is off.

![Daylight facet controls and night spill](globe/cuts.png)

The sections below preserve the original isolated study. It uses a different dawn direction and has no shell or other lamps.

## Original interior bench

A gilt tensioner carries a faceted 270 mm compass rose. Two tide traces and a gold constellation run along a matte ivory crescent. At dawn and night the carved faces shine towards the harbour and the flat back lights the scale. Both belong to one closed gem. There are no lamp objects or compositor changes in the component.

Call `build(scene, "field")` once per clean scene. `tideStar` defaults to enabled. A disabled switch, `"control"` or a mood other than `dawn` or `night` sets every emission strength to zero at construction. The transmitting blue stone stays in place. The outer glass and collars belong to their respective assemblies.

At 1920 × 1080 the star spans 153 × 143 pixels from the shared camera. Of 143,498 centre rays through the nominal 382 mm inner sphere, **78.6%** miss the entire interior. This geometric clearance counts even a transparent hit as occupied and excludes the shell and frame. The only geometry beyond 360 mm is the pair of poles ending at local Z = ±373 mm.

## Does the ivory receive light?

| [Dawn · control](plates/control.webp) | [Dawn · field](plates/field.webp) | [Day · source inhibited](plates/day.webp) |
| --- | --- | --- |
| ![Unlit rose](plates/control.webp) | ![Blue rose lighting the scale](plates/field.webp) | ![Daylight on the same facets](plates/day.webp) |

Follow the long left point across the gold rim to the plain band between the waves. The readings are means in the **scene-linear Combined pass**, before denoising and bloom. Each disc has radius 8.64 px. The difference is field minus control. Day uses another sun and serves only as a switch check.

| Location on ivory | Blue off | Blue on | Increase | Middle 80% of pixel increases | Flat rear alone, predicted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 174 mm left | .2700 | .4779 | **.2079** | .1731–.2475 | .1889 |
| 224 mm left | .2707 | .3725 | **.1018** | .0851–.1170 | .0880 |

All 469 sampled ivory pixels gained blue. The ratio between the two increases is **2.04**. Two empty sky discs retained identical means. The middle ranges describe spatial variation in one seed. The shell may change these readings by refraction and reflected light.

### Why leave a gap?

For a flat emitter parallel to matte ivory, multiply the rear radiance by the ivory reflectance and the projected solid angle divided by π. [Kuge et al., Eq. 1](https://www.jcgt.org/published/0011/01/01/paper-lowres.pdf#page=3) gives the signed sum around the 16-sided outline. A second calculation integrates h²/(πr⁴) over the fan triangles. Here h is the perpendicular separation and r is distance to each patch. Both calculations agree to within 0.000002 in geometric factor.

At the inner mark the ideal added blue climbs from 0.112 at 58 mm separation to 0.189 at 116 mm, then 0.198 at 150 mm. Moving a laterally offset receiver too close makes incidence grazing. I kept 116 mm for a stronger gradient across the scale. These point estimates omit the bevels, fittings, transmission, shadows and indirect paths measured by the camera.

## What survives switch-off?

![Separate time axes for the prompt response and persistent afterglow](curves.svg)

[Wu et al., Figs. 6 and 8](https://www.mdpi.com/2079-4991/13/17/2457) report a 492 nm band under 365 nm excitation of BaYAl₃O₇ doped with Eu²⁺ and Nd³⁺. Their [prompt fit](https://pmc.ncbi.nlm.nih.gov/articles/PMC10490405/pdf/#page=8) uses amplitudes 2269 and 1495 with decay times 341 and 1440 ns. Equation 3 gives a mean lifetime of 1149 ns. The reported [afterglow](https://cie.co.at/eilvterm/17-24-024) has time constants 5.4 and 51.3 **seconds**.

The [timing test](timing.py) gives the upper left facets the prompt fit and the upper right a stored response of 0.8 exp(−t/5.4) + 0.2 exp(−t/51.3), t in seconds. The bottom half receives no excitation. Each response starts at its own unit value. The material, RGB palette, binary pump mask and 80% weight are illustrative. Figure 8b specifies two minutes of UV and the text says five. Neither the absolute charging dose nor the afterglow amplitudes can be recovered from those constants alone. The field switch has no lingering output.

| [Pump on](plates/pump.webp) | [+1 ms](plates/cut.webp) | [+5 s](plates/five.webp) | [+60 s](plates/minute.webp) |
| --- | --- | --- | --- |
| ![Excited halves](plates/pump.webp) | ![Persistent quadrant alone](plates/cut.webp) | ![Five seconds](plates/five.webp) | ![One minute](plates/minute.webp) |

The rendered upper-left Emit pass fell to zero by 1 ms. The right quadrant retained **99.70%, 49.71% and 6.18%** of its pumped blue at the three delays. The lower half emitted zero in every cell. The inner ivory disc fell from .1210 to .0413, .0292 and .0185 in Combined blue, including the steady viewing light. The right quadrant is farther from the ivory, so the scale loses most of its added light as soon as the left goes dark. This checks how a chosen response lights the assembly. It cannot identify a luminescence mechanism.

## How much halo?

| [Field without bloom](plates/field.webp) | [Strength 0.19](plates/bloom-fine.webp) | [Strength 0.94](plates/bloom-wide.webp) |
| --- | --- | --- |
| ![No glare](plates/field.webp) | ![Restrained bloom](plates/bloom-fine.webp) | ![Bright bloom](plates/bloom-wide.webp) |

At fixed [Bloom](https://docs.blender.org/manual/en/5.0/compositing/types/filter/glare.html) size 0.56 and threshold 1.65, the weaker and stronger settings lifted 977 and 14,847 sky pixels by at least five display codes. The blue of the nearby ivory remained **0.4779 before compositing** in all three views. For close-ups I prefer 0.19 because the dark cuts beside the white ridges stay crisp. The drop-in part adds no halo.

**Follow-up.** The [fitted experiment](globe/GLOBE.md) traces the same marks through the actual shell and compares a physically blackened receiver with the lit one. A [blade test](globe/ULTRAVIOLET.md) estimates which facets could receive 365 nm light. Actual wall transmission, absorbed dose and temperature-dependent decay remain to be measured.
