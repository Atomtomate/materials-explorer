# Two lights on the landing

[The boat](index.html#detail=launch) · [The flowers](index.html#detail=petals) · [The original locker study](LOCKER.md) · [Decisions](LEDGER.md)

The first failed light was hidden from the camera. Its reflection was not. The second lit hundreds of points in the garden and missed nearly every flower. Both needed a second measurement after the visibility check.

## Under the cabin

![The accepted three recessed ovals under the launch](plates/launch-1.webp)

The [window test](bench/cabin/README.md) holds a 2.4-fold increase relative to the original weak passenger lighting. The first case puts the entire increase and the old output in the windows. The next two keep two thirds of the combined amount behind the seats. The remaining third travels through four rectangular openings or three recessed ellipses. All three have an area times source radiance of 1.09624 in linear Y. The navigation lights stay fixed. The shapes, openings and surfaces that the light has to pass change between versions. The initial budget does not guarantee equal power escaping the hull.

| Mean Y from Cabin alone | Windows | Four slats | Three ovals |
| --- | ---: | ---: | ---: |
| View of seats | 0.89042 | 0.59387 | 0.59388 |
| Blue hull | 0.0000014 | 0.06913 | 0.00125 |
| Lower edge of hull | 0.0000036 | 0.30315 | 0.00035 |
| Central channel patch | 0.03002 | 0.11579 | 0.04947 |
| Wider water patch | 0.02176 | 0.05567 | 0.02824 |
| Longest run above 0.20 along the lower edge | 0 px | 13 px | 0 px |

**Keep the ovals.** At the lower edge of the hull 266 of the 1,078 samples exceeded 0.20 with the four slats. With the new fitting, none did. This threshold is a diagnostic choice. The decision also depends on the appearance of the actual [rejected frame](plates/launch-2.webp). Under the slats, four orange marks look like a second row of passenger windows hanging below the keel.

The original fixture hid every one of 2,700 direct tests. An ideal mirror probe off its metal found a route back to a source at 2,985 of 7,120 housing samples. The [replacement](bench/boarding/README.md) leaves 1 of 3,219. The mirror probe was good at exposing the problem. It predicted a 22% gain in reflected light over windows alone using the wave mesh. The field comparison gives **65% in the small patch, 30% in the larger one**. Surface normals, roughness, filtering and the width of the window all matter. The exact ratio belongs to this one wave phase.

### How to check it

The originals are `joint/compass-1/night-windows`, `joint/compass-1/night-ports` and `joint/compass-2/night-boarding`. The two assemblies differ in the added boarding fixture and the switches that call it. Full width 1,536, crop [660, 388, 1088, 778), 80 samples, five bounces, seed 1827. [Field reader](bench/boarding/field.py) and [second reader](bench/lanterns.cjs) use the raw unfiltered Cabin and Natural passes. Each checks all five rectangles on the same pixel grid.

## Under the work lamp

![The lamp on the post lights the white flowers and foreground rope](plates/petals-2.webp)

A narrow lamp hangs from a [hinged bracket](swing.py) on the gauge. Its [three lower outlets](iris.py) meet the rope and lower leaves. A second [angular test](bench/visor.py) separates leaves from white petals and pollen. **One of 72** visible flower points had a path through these slots. The remedy is six small opal faces under the rolled shoulder of the reader. A first choice exposed the source to the observer. The retained faces at sectors 26, 27, 29, 30, 32 and 33 miss the eye and eight nearby positions.

The [test of the openings](bench/petals.py) samples 16 sites per facet. At a three-pixel stride, 92 of 143 visible bloom positions and 267 of 791 leaf positions have a direct ray to a facet. None of the 22,464 rays to the dry fibre centres clears the metal. This is a geometric test. It leaves out diffuse returns and light between sample points.

The 0.50023 source budget here is area times **strength** at the fixed lamp colour. The value in the boat table includes the colour. Never use their ratio to compare the two lamps. The lower slots receive 24% of the original budget and the six side faces 8.5%. The ceramic core retains the remaining 67.5%. All of these outlets follow Pilot. All disappear as sources by day.

| Receiver | Pixels | Shaded | Down | Down and side |
| --- | ---: | ---: | ---: | ---: |
| White flowers and pollen | 2,622 | 0.008309 | 0.008172 | **0.041653** |
| Leaves | 15,962 | 0.000481 | 0.004026 | 0.006715 |
| Rope | 13,938 | 0.000698 | 0.008048 | 0.008167 |
| Planks | 15,201 | 0.000123 | 0.000142 | 0.000476 |
| Inside the locker | 5,720 | 0.000004 | 0.000031 | 0.000033 |

These are mean scene-linear Y from **Pilot**, which also includes the gas and liquid gauges. At the flowers, Natural contributes about 0.1113 throughout. The final change in the full printed image is smaller than the fivefold change of Pilot alone might suggest. Mean brightness rises from 87.3 to 97.5 display levels. The rope remains at 56. This improves the left edge. The floor still needs light.

### How to check it

The originals are `joint/model-9/night-solid`, `night-slits` and `night-side`. Full width 1,536, crop [0, 479, 689, 864), 72 samples, seed 1827. A [local ray test](bench/landing_mask.py) assigns the first visible surface under each pixel centre. It ignores droplets on the wood, keeps the globe and lamp and stops at 6 m. The [measurement](bench/landing.cjs) uses the same mask on the unfiltered light groups and assembled prints. Pixel coverage at a curved edge can be mixed. The interior is an independent 110 × 52 rectangle starting at (282, 255) in the crop. It can include indirect light even with all sampled paths blocked.

## A board opposite the signal

A [survey of 624 positions](bench/landing.py) behind the viewer compared the paths to the stem, planks, rope, leaves, flowers and dry fibres. An opal [departure board and clock](clockwork.py) now face back across the landing. Both use Pilot. The first has 0.790 m² of glass, the other 0.259 m². This is a **new source budget**, so compare the same unlit case and clock against the lit ones before deciding. The [surface test](bench/board.py) samples 384 points on each face by area. It admits 68 of 72 flowers, 346 of 436 rope samples and 862 of 1,058 plank samples. None of 179,712 tested direct paths to fibre centres was clear. This says where the light can go. The actual change on damp wood depends on material response.

[Turn the board on and off](index.html#detail=departure). It gives the timber a warm edge, restores the brass reflection behind the flowers and picks up the lip of the barrel. It leaves space for a sharper glint on the planks.

| Measured area | Pixels | Pilot Y off | Pilot Y on | Display off | Display on |
|---|---:|---:|---:|---:|---:|
| Flowers | 2,622 | .04167 | .06810 | 96.30 | 106.20 |
| Leaves | 15,962 | .006716 | .009448 | 22.86 | 25.13 |
| Rope | 13,938 | .008169 | .01316 | 55.53 | 58.72 |
| Planks | 15,201 | .000477 | .001922 | 22.09 | 23.38 |
| Blue enamel | 27,008 | .005067 | .01113 | 25.94 | 29.85 |
| Interior rectangle | 5,720 | .000033 | .000079 | 14.50 | 14.53 |

These are separate Cycles renders of the same housing at night. Both use the lamp with the six small side openings and the revised ferry. The off and on labels refer only to the two faces of the board. The Pilot column isolates linear light from this circuit. The display columns include every group after denoising and AgX. Use the paired difference within this table. The other test above used the previous ferry lighting. The 63% rise on the flowers and 61% on the rope are enough to keep the board for now. Even with a fourfold increase in the Pilot contribution, the planks gain only 1.29 display levels. The extra source covers just over one square metre. Real fittings could consume much less power to give a local glint.

## A mooring light at your feet

[Switch the light](index.html#detail=cleat&zoom=lip) · [Check the sightlines](bench/fairlead.py) · [Read the receiving surfaces](bench/pier.cjs)

The mooring cleat has two short openings on its underside. I let the existing amber Pilot circuit illuminate these faces after finding that the lamp and clock behind the observer could brighten the flowers without giving the deck a convincing reflection.

A first version with 20 faces failed. A small shift of the eye exposed the source directly. On the surviving 14 faces, 11 × 11 samples per face give 1,694 source positions. I checked each against nine eye positions and the 234 lint sites. None has a direct route. A mirror construction predicts 1,283 paths to nearly level boards, between x 398.68 and 433.23, y 526.45 and 532.86 in a 1,024 pixel view. The whole predicted reflection lies inside the measured 45 × 14 pixel strip. The area of the two openings totals 10.26 cm². Their radiance times area is 0.077 in the model, about 15.4% of the work lamp value. This addition consumes power.

| Tenth harbour at night | Dark underside | Two outlets |
| --- | ---: | ---: |
| Brass and base | 25.53 | 33.20 |
| Boards under cleat | 25.90 | 58.26 |
| Same boards, 95th percentile | 42.29 | 121.18 |
| Same boards, Pilot alone, linear Y | 0.00020 | 0.04972 |
| Inside locker | 9.83733 | 9.83689 |
| Nearby rope | 45.58 | 45.65 |

The two bright streaks and a warm bounce up the brass legs justify keeping the fitting. A frame average would miss both. The dark locker reading and the ray survey support keeping this lamp separate from the dust study.

## The clock on the cliff

[Light the dial](index.html#detail=clock&zoom=clock) · [Follow the reflection](index.html#detail=clock&a=1&b=2&zoom=gold) · [Survey](bench/dial.py) · [Surface treatment](pools.py)

The observatory's clock face already looks towards the pier. The front of face 409 now emits at strength 2.12 with a warm colour on the Watch circuit. The hands, frame and back keep their materials. The powered and unpowered cases use precisely the same geometry. The joint daylight and unlit controls turn off the whole source. This is the clock visible above the fall. The landing departure board behind the observer belongs to Pilot.

A 31 × 31 grid over each of 40 triangles samples 38,440 source positions. From the camera, 25,069 clear the hands and frame. On the mirror path 33,864 reach nearly level oak. Droplets intercept 1,196 paths and the edges another 3,380. After testing return visibility, 7,105 reach the eye by reflection. The nominal x span is 439.56–464.02, y 518.60–531.63. This lies just to the right of the cleat glints. The 13 × 13 and 31 × 31 tests agree on the direct and reflected fractions within 0.4 percentage points.

| Twelfth harbour at night | Dark clock | Lit clock | Lit, cupped boards |
| --- | ---: | ---: | ---: |
| Dial | 49.66 | 133.60 | 133.60 |
| Clock reflection, 620 pixels | 31.62 | 46.18 | 41.69 |
| Watch alone there, linear Y | 0.00025 | 0.02111 | 0.01485 |
| Cleat reflection, 630 pixels | 58.37 | 57.35 | 62.96 |
| Cleat reflection, 95th percentile | 120.33 | 117.19 | 166.12 |
| Pilot alone there, linear Y | 0.04997 | 0.04885 | 0.08134 |
| Inside locker | 9.84 | 9.84 | 9.77 |

Both tables use seed 1827 at 40 samples per pixel and 1,024 × 576. Unless identified as linear, entries measure display lightness after denoising and AgX on the 0–255 scale. Compare changes **within** a table. New fittings separate the two scenes. Slight differences in unchanged sources can reflect sampling noise, indirect light or denoising.

The [wet material study by Jensen, Legakis and Dorsey](https://graphics.ucsd.edu/~henrik/papers/rendering_wet_materials/) and [Lagarde’s working examples](https://seblagarde.wordpress.com/2013/04/14/water-drop-3b-physically-based-wet-surfaces/) suggest treating moisture in the wood separately from a smooth surface film. Our third column changes the normal of a thin coat, the dark wet area, roughness and coverage on all four oak materials. It approximates 1.28 mm of cupping and a 0.234 mm edge bead on 181 mm boards with 188 mm spacing. The water coating uses index 1.335, matching the isolated droplets. Only shader normals change the relief. The silhouette stays fixed.

I prefer the interrupted reflection and brighter tips that this produces. The clock loses some light on the wood, and the two small glints become easier to separate. To isolate the coating from the darkening, keep the same cupping and wet colour in a future control and remove just the coat. The available bare-oak switch changes several quantities together.

## Repeat the measurements

Use Studio as the working directory. Supply the joint evidence directory as `$out`. Keep the original geometry versions from their `code` directories.

```powershell
.\run.ps1 -m scenes.tide_gate.bench.board "$out/berth-1/proof-384-1827.json" --n 384
.\run.ps1 -m scenes.tide_gate.bench.landing_mask "$out/model-9/night-solid.json"
node scenes/tide_gate/bench/landing.cjs "$out" model-9
node scenes/tide_gate/bench/landing.cjs "$out" berth-2
.\run.ps1 -m scenes.tide_gate.bench.fairlead "$out/berth-1/cleat-11.json" --samples 11 --chosen
.\run.ps1 -m scenes.tide_gate.bench.dial "$out/model-12/day-test.json" "$out/watch-1/reference-13.json" --n 13
.\run.ps1 -m scenes.tide_gate.bench.dial "$out/model-12/day-test.json" "$out/watch-1/reference-31.json" --n 31
node scenes/tide_gate/bench/pier.cjs "$out" cleat
node scenes/tide_gate/bench/pier.cjs "$out" clock
.\run.ps1 -m scenes.tide_gate.bench.boarding.field "$out/compass-1/night-windows" "$out/compass-1/night-ports" "$out/compass-2/night-boarding"
```

The last command prints one JSON record per line. The paired archive uses these three records together as an array in `compass-2/paired.json`. The archive checks both readings against the raw floating-point images before packaging.
