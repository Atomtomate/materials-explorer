# In the lee of the landing

**Keep the registered quiet ripples.** From the dock I can follow two pale underwater courses and pieces of a third. The four clean separations in the [day painting](../../art/day.png) do not survive in this daylight view. Suppressing the small ripples makes the narrow blue bands easier to hit with a ray. It also lets much larger patches of reflected light run across the risers.

[Switch between the native crops](compare.html) · [See the whole dock](day-inlet.webp) · [Build or remove the taper](REPLAY.md) · [Check the measurements](METHOD.md)

| Original quiet field | Local maximum suppression |
| --- | --- |
| ![Original daylight dock border](day-quiet.webp) | ![Only the broad swells remain over the stair](day-bound.webp) |

## What changes the reading?

The [light paths](routes.png) are the strongest evidence. In ten sections of the stair there are seven adjacent stone–face differences per section. Transmitted light preserves the intended order in **70 of 70** differences in both images above. Adding the first-surface glossy paths reverses **3** in the original and **16** without local short ripples. Requiring a signed linear gap of at least .05 either side of zero still leaves 1 and 12 reversals. The reflected share of recorded luminance on the tracks rises from 69.4% to 72.3%. Its changing distribution matters more than this small change in mean. Those paths include the harbour as well as sky.

With just the swells, the mean reflected contribution between tread 2 and face 1 switches from +.042 to −.080. The first face blends into the stone below it. A few dark streaks gain contrast, while the broad reflections cut through them. This is visible in the original linear data before denoising.

## Both physical approximations

The dry face intercepts only 13.28% of the incoming short-wave slope variance at the central tracks. Even the whole curved return, counted generously with unlimited reach, intercepts 15.85%. [Directional shelter](day-directional.webp) softens the individual wave amplitudes behind each end of the straight wall. The smaller [wind taper](day-pocket.webp) assumes reduced local wind action behind the upper stone. It cuts short slopes by up to 20% within a feathered strip. Both use [world coordinates](plan.png) and leave every vertex and the outer fetch in place.

Across [twelve short-wave phases](phase.png), the wind taper shifts the deepest course’s 95th-percentile displacement from 188 to 154 mm in Q, the flight coordinate. The mean fractions of rays that hit the same material on the deepest course rise from 60% to 67% for the 183 mm lip, 30% to 35% for the 71 mm line and 81% to 85% for the riser. A good hit can still sit under a bright reflection.

| Registered daylight | Original | By direction | Wind taper | Local limit |
| --- | ---: | ---: | ---: | ---: |
| Short slope RMS across 37,741 flight rays | .0640 | .0581 | .0530 | .0000 |
| Seven gaps above 12 display codes, fixed masks / 13 | 5 | 4 | 5 | 3 |
| Same test, realigned masks / 13 | 6 | 6 | 5 | 3 |
| Median weakest fixed gap, codes | +5.62 | +6.27 | +3.31 | −13.52 |
| Six central gaps over .05 Michelson, display / 10 | 5 | 5 | 5 | 1 |
| Same test, raw / 10 | 5 | 7 | 7 | 2 |
| Sliding central groups, display / 163 | 71 | 88 | 58 | 5 |
| Sliding seven-gap groups, fixed / 217 | 73 | 58 | 89 | 52 |
| Sliding seven-gap groups, realigned / 217 | 98 | 97 | 95 | 52 |
| New material nodes | 0 | 229 | 16 | 11 |

[The weakest gap in every section](gaps.png) shows what the totals hide. The taper extends the longest fixed run from three to four 18-pixel sections but loses a section farther right. The directional treatment looks better in one narrow central test. A one-pixel track shift down puts it back at 44 of 163 sliding starts, level with the original. Neighbouring starts overlap, so the counts measure continuity.

## A second short-wave pattern

| Quiet | Wind taper |
| --- | --- |
| ![Second short-wave phase with original wind](later-quiet.webp) | ![Second short-wave phase in the lee](later-pocket.webp) |

Only the 21 short phases advance by 1.507 seconds, chosen ahead of rendering for low predicted correlation with the registered short slopes. The entire broad mesh stays fixed. The original passes five of thirteen fixed sections again. The taper now passes **three of thirteen**. Both pass five when the measurement follows the refracted edges. The sliding count falls from 75 to 62 on the fixed masks and from 91 to 88 on the realigned masks. The central six-gap count is six of ten in each image. The small first-phase gain fails to repeat.

## Blind reading

Two AI reviewers saw the untouched daylight crops at native size, in shuffled order and without labels or scores. One also saw the original full view. In the first set, the crop-only reader found two certain courses in the three rippled versions and weakly preferred the wind taper. That reader traced three in the smooth limit at the cost of glassy distortions. The other reader traced three in the rippled versions, tied the original and wind taper, and found one certain course in the limit. Neither confidently counted four. Both orders happened to place the directional field first and the taper last.

At the second phase the readers saw the new pair in opposite orders. The first saw two courses and called a tie. The other saw three in both and gave the original a slight edge. Both thought the water still looked natural. [Detailed readings](blind.json) are qualitative and come from the same two reviewers in both rounds.

## Use in the harbour

The wind taper is the least expensive plausible intervention. It gently joins a few middle sections. Its mean absolute change is 6.70 display codes on 37,649 flight pixels, .78 on the staff and .052 in the sampled channel. The channel normals remain unchanged to numerical precision and no new pixels clip. It costs 16 shader nodes, no geometry and no lights. The gain shifts with the wave phase and the measurement window, so I would leave the extension out. There was no repeatable daylight gain to justify an additional dawn pair. The frozen dawn settings and inspection lamp at 68 were checked against the original manifest only.

The frozen assembly is **model 13 with `--water-bend` enabled**, quiet ripple spectrum, ripple focus, linear print and the 21° / 8.2° dawn option. The daylight key is 38° / 37°. All eight local circuits are dark. Every crop uses the same 1024 × 576 eye, 40 samples, seed 1827, five volume bounces and CUDA on the NVIDIA GeForce GTX 980 Ti. The broad swells stay at the registered pose. The two short phases share one noise seed. The wind direction, strength and recovery are hypotheses. The test makes no claim about other broad-wave poses, straight shadow routing or human detection.

[Criteria](CRITERIA.md) · [Methods and research links](METHOD.md) · [Blind notes](blind.json) · [Evidence and file identities](evidence.json) · [Rebuild and verify](REPLAY.md) · [Report](report.json)
