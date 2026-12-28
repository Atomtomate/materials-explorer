# The lamp, its shaft and the water

[Switch the prints](look.html#beam) · [Solar and spot directions](PATHS.md) · [Test windows](windows.json) · [Lighting ledger](metrics.json)

**The gate lamp reaches the water.** Look below the interval between the middle marker and the nearest lantern. At night, toggling Beam restores a blue thread below the amber lighthouse throw, a brighter low patch near the right pier and a silver reflection beside the boat. Some blue light remains aloft when Beam is off. That part of the shaft receives the far lighthouse.

![Wall D at night with only the gate circuit switched off](plates/night-wall-inlet-off-1827.webp)

![Wall D at night with all eight circuits on](plates/night-wall-inlet-on-1827.webp)

## What the switch changes

Use the real hatch-3 gate fixture. Its 64,000 W spot and mantle strength 42 switch together. The eight daylight circuits are all off. At dawn and night the other seven circuits remain on in **both** frames. Keep one seed, 1827, and 24 samples per pixel on the same GPU. The [witness rays](rays.json) check the surface reached by the camera as well as whether the sightline enters the 6.4° half-cone.

These are raw, scene-linear Y values. Δ is on minus off. The on-frame Beam light group includes paths involving reflections, indirect lighting and particles in front of the receiver. It separates source contributions even if the two shots sample the rest of the light differently.

### Change of air at fixed lamp

| Mood and air | Shaft Δ | Shaft Beam mean | Water Δ | Water Beam mean | Water Beam median |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dawn, original | +.04794 | .03811 | +.01628 | .01672 | .01296 |
| Dawn, Wind B | +.14769 | .15655 | +.01713 | .01782 | .01096 |
| Dawn, D | +.14832 | .15655 | +.01690 | .01784 | .01055 |
| Night, original | +.04042 | .03645 | +.01431 | .01453 | .01247 |
| Night, Wind B | +.14897 | .15724 | +.01630 | .01677 | .00920 |
| Night, D | +.14897 | .15724 | +.01613 | .01678 | .00930 |

The shaft receives about four times as much light from the lamp in either wind treatment as in the original air. The 57 water pixels show a smaller mean increase and a **lower median** contribution with D. The 222-pixel core below gives a check against dependence on that particular sample. The more convincing gain is the visible shaft. Its response is shared between B and D because the sparse gate patch is the same. D moves the surrounding low banks.

### A receiver, a dark surface and a clear path

| Dawn at 22.5° | Pixels | Off | On | Δ | Mean absolute change | Beam mean | Beam median | Brightest share of Beam |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shaft | 189 | .69810 | .84643 | +.14832 | .19815 | .15655 | .15832 | 1.7% |
| Water just right of axis | 57 | .14960 | .16650 | +.01690 | .01782 | .01784 | .01055 | 19.1% |
| Water in inner cone | 222 | .20559 | .22855 | +.02296 | .02470 | .02261 | .01055 | 28.1% |
| Water outside cone | 205 | .47922 | .49271 | +.01349 | .01815 | .00716 | .00020 | 23.5% |
| Dark cobalt on tower | 110 | .10967 | .11047 | +.00080 | .00160 | .00008 | .00004 | 7.3% |
| Clear air above shaft | 189 | 1.27116 | 1.26817 | −.00298 | .01122 | .00001 | .00000 | 31.5% |

| Night | Pixels | Off | On | Δ | Mean absolute change | Beam mean | Beam median | Brightest share of Beam |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Shaft | 189 | .16488 | .31386 | +.14897 | .16637 | .15724 | .13682 | 1.8% |
| Water just right of axis | 57 | .02100 | .03713 | +.01613 | .01713 | .01678 | .00931 | 14.7% |
| Water in inner cone | 222 | .02760 | .04957 | +.02198 | .02270 | .02233 | .01040 | 28.3% |
| Water outside cone | 205 | .09291 | .09943 | +.00651 | .00794 | .00659 | .00021 | 20.2% |
| Dark cobalt on tower | 110 | .01458 | .01486 | +.00028 | .00063 | .00006 | .00004 | 4.2% |
| Clear air above shaft | 189 | .10648 | .10712 | +.00064 | .00386 | .00001 | .00001 | 28.0% |

**How strong is the water result?** All 57 receiver centres hit inlet water in the beam. The wider check keeps only water within 70% of the half-angle. The outer check uses the same rows and rejects even sightlines that graze the nominal cone. Reflections can still contribute. The inner median is about 50 times the outer at either hour. One pixel carries over a quarter of the inner sum. Avoid treating the mean as the brightness of a uniform spot.

The separate 30-pixel window straddling the axis gives +.02437 at dawn and +.02295 at night. It includes a brass pixel. The 75-pixel dark water patch to the left misses the cone entirely and gives −.00327 and +.00267. Its on-frame Beam means are .00047 and .00081. To the right, all 57 rays in the extra outer window pass through the cone but hit water beyond it. The on-frame Beam means there are .00089 and .00068.

**Clear air can be bright.** Every sampled path in the upper clear window misses the cone and all solid surfaces. The night mean of .10712 includes .06494 from Natural, .04112 from Near and .00105 from Far. The higher through-gate window also misses the cone. Nine of its 90 sampled rays meet brass. The actual mantle changes by about 25.27 at both hours. That source reading is deliberately separate from the water reading.

## Where the light comes from

At night, the visible warm streak contributes .19693 from Near and .00004 from Beam. Both tower pupils stay lit when the gate goes dark. On the shaft's 189 pixels, .15724 of the .31386 comes from Beam, .07963 from Far and .07661 from Natural. At dawn those terms become .15655, .10701 and .58188. The gate's average contribution scarcely changes. Its fraction of the shaft signal falls from 50% to 18.5%. The pier casts a shadow over the right crest at dawn.

![Wall D at dawn with the gate circuit off](plates/dawn-wall-inlet-off-1827.webp)

![Wall D at dawn with the gate circuit on](plates/dawn-wall-inlet-on-1827.webp)

The lower right window gains .05529 at dawn and .05669 at night. The equally sized window above it gains .02061 and .02037. This concentration is consistent with the spot crossing the low sea smoke. A bright line crossing the third buoy is also possible even though the paint is outside the cone. [The larger-scale marker switch](STRIPES.md) tests that distinction.

## A reflection can raise the hull score

The starboard reference water receives mean Beam contributions of .08362 at dawn and .08397 at night. Its view rays miss the nominal cone. The medians of this group are only .00012 and .00018. The port reference contains spillway foam and churned water, with Beam contribution under .000004. This explains why the starboard-only contrast is sensitive to the gate reflection.

| Wall D hull contrast | Dawn off | Dawn on | Night off | Night on |
| --- | ---: | ---: | ---: | ---: |
| Port only | .946 | .946 | .929 | .928 |
| Starboard only | .858 | .907 | .772 | .931 |
| Both, means | .922 | .932 | .891 | .930 |
| Both, medians | .936 | .938 | .919 | .923 |

The last row repeats 1 − 2Yhull / (Yport + Ystarboard) using each mask's median. This extra sensitivity check followed inspection of the switch. With every lamp on, the original field's median scores are .643 and .881. With Beam off, its mean scores are .641 and .805. D retains the hull advantage with the switch in either position. At night the mean score depends more on where the water reflects the lamp. The enamel itself changes by less than .00004 on the D switch in both moods.
