# Which light gets through?

[Harbour study](README.md) · [Frozen source list](lock.json) · [Sightlines and integrals](rays.json) · [How they were measured](PROTOCOL.md)

## The sun at the gate

The original bench used 25°. In the assembled **hatch-3** harbour the dawn key is 22.5° from +Y toward +X and 8.2° up. The unit vector **toward** the source is (0.378771, 0.914434, 0.142629). Light travels the other way. The gate's blue spot lies on a different axis.

**The first low strand is in deep shade even when the dry chamber gets sunlight.** A single view from the camera cannot establish light access at either point. At the strand centre the metal ring blocks the central ray and 985 of the 997 disc samples. Just 1.23 m away, on the line to the far white band at the very same Y, 449 directions are clear.

| Probe | Directions clear of surfaces out of 997 | Mean cloud transmission when clear | Green fraction reaching the probe with wall curls |
| --- | ---: | ---: | ---: |
| Eye | 224 | 1.000 | .1986 |
| First strand (11.70, 24.70, .76) | 12 | 1.000 | .0096 |
| White band bearing at Y = 24.70 | 449 | 1.000 | .3705 |
| Same bearing at Y = 43.10 | 997 | 1.000 | .7407 |
| Second strand (17.80, 44.90, .84) | 997 | 1.000 | .7746 |
| Behind the ferry (1.66, 26.80, 1.49) | 997 | .831 | .5979 |
| Left wall base (11.27, 57.65, 1.73) | 0 | — | 0 |
| Left crest (12.29, 57.65, 2.48) | 997 | .363 | .2778 |
| Right crest (22.95, 49.40, 1.925) | 0 | — | 0 |
| Gate shaft (17.852, 55.192, 4.057) | 997 | .979 | .7746 |
| Water just above the gate spot's axis hit | 0 | — | 0 |

The last column counts **blocked rays as zero** and integrates the surviving direct solar term through the sky clouds, outer haze and T1. Green is shown for brevity. The [ledger](rays.json) retains RGB, blocked object names, all three media and world positions. Some probes are clear points in space. A nonzero fraction does not imply a luminous wisp at that point. Cloud contacts are especially misleading here. Every shaft and left-crest direction intersects a cloud envelope, but their conditional mean cloud transmission differs by a factor of 2.7. The largest change on the coarser 328-ray subsample was .00033 for clouds and .000082 for T1.

The [separate chamber survey](context.json) at 22.5° found 31 central directions through the shutter and all 31 clear of the rest of the harbour. The T1 calculation gives direct marine T = 1 on each of them with the original field, Wind B and wall curls. Using 197 disc directions at each fleck, the coordinating session found **52** that see some of the sun and **15** that see all of it. These are counts of flecks. At the prior 25° angle all 26 directions through the shutter met the water towers. All 997 eye samples meet those towers at 25° too.

**Fit limit.** The coordinating session's model-5 dawn and night previews use Wind B and a changed arch. The model-5 eye survey gives **984/997** clear instead of 224/997. Its gate spot still hits water. The previews informed the shape of the wall test. None of their pixels or path fractions entered an exposure pair. Recheck the new arc, clouds and water receiver together before using these figures in another fit.

## The gate lamp

The blue spot leaves (15.0014, 62.4023, 7.5945) m along (0.33450, −0.84608, −0.41505). It first hits the inlet at (21.1220, 46.9207, 0) m. With either wind treatment the lamp-to-water path has T1 transmission .93882. The eye-to-hit value is .90483. The lamp-to-shaft and eye-to-shaft values are .98397 and .98004. There is **no** direct sunlight at the sampled water point at dawn. The actual lamp switch lets us distinguish the blue spot from sun, sky and lighthouses.

A camera ray can cross the light without its target receiving the direct cone. All 60 white and 60 blue sample centres on the far marker at 4× are between 27.00° and 27.40° from the exit axis at their surfaces. The spot has a **6.4° half-angle**. En route each sightline passes through 4.18–4.39 m of the nominal cone. All 120 closest-angle points have a clear straight path to the lamp. The near and middle bands miss the cone entirely.

| Mean T1 optical depth inside the nominal spot on 4× rays | White | Blue |
| --- | ---: | ---: |
| Original field | .00983 | .02315 |
| Wind B and wall curls | .03346 | .07467 |
| From Windward hook alone in either wind treatment | .03113 | .07141 |

The blue band is higher. The extra droplets in the cone in front of this band can wash out its dark paint. This is a geometric prediction. The actual Beam contribution includes reflected and multiply scattered light. It cannot be inferred by multiplying the cone length by lamp power.

Wind B and wall D match on all metered stripe-centre transmissions, the lamp centreline and all 222 water-core eye paths. The raised right flank increases direct transmission by more than one percentage point on **7 of 222** lamp-to-water paths. The largest increase is .03082, the mean change +.00065. All other changes are smaller than .000083. This is why the on and off controls are repeated for each shape.

## Is equal depth at one point enough?

The high and low positions of the original near drift both give .92627 direct transmission on the same mid-hull bearing. In the fitted ferry that ray hits a **brass inlay**. Lowering the drift from 1.1563 to .7963 m raises direct transmission to the cabin rooflights from .91383 to .98644, but lowers the average over the **2,299 dark enamel pixels** from .95665 to .92103. The exact low-drift chord calculation agrees with the CPU material graph within 0.000000007. The high-drift numbers here are analytic. The [bench](../README.md) has the matched height exposures.

Both wind treatments leave all those enamel rays free of T1. For the near tower's foot the central T1 fraction rises from .48181 to .99811. The nearer rock-edge window contains 80 basalt centres, and the companion window immediately below it contains 80 water centres. All 160 eye rays miss the nominal gate cone. Their contrast is a useful check on the opening when the neighbouring lamps change.

The [phase test](PROTOCOL.md#fitted-angular-test) is stricter than the height test. The same density and extinction apply everywhere for both angular conditions. At the shaft probe the angle from the gate's spot is 43.31°, while the angle from the dawn sun is 8.12°. The HG response to the lamp there is 1.98 times isotropic for the original patch and 1.88 for the new one. A stronger lit shaft can therefore come from **where the droplets sit** even with the smaller angular weight.
