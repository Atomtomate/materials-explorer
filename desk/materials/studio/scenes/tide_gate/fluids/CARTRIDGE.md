# Curved backlight trial

| Night, 30° left, public fitting | Same night, opt-in cartridge |
| --- | --- |
| ![Flat strip visible beside the aqua tube](plates/host/night-left-stock.webp) | ![Curved panel behind both coloured levels](plates/host/night-left-arc.webp) |

This view shows why measuring a level by brightness alone can be misleading. The dark lower half of the stock aqua tube creates a strong edge against the gas space. Both versions separate the two patches by about 42 ΔE76. But the colour-plane separation goes from 18.6 to 39.0, and the aqua hue occupies the width of the liquid in the new fitting. The sampled dark enamel remains at Y ≈ .006. The six nearby strokes rise from an average 27.7 to 63.0 ΔL* at detail size.

The public [module](module.py), [report](report.json) and [13 original prints](README.md) stay in place. The candidate changes only the cartridge in a new assembly. The [subsequent depth test](DEPTH.md) explores the flatter appearance of the regenerated backlight without changing this candidate.

## Results on the frozen host

The colours below are fractions of the sampled width, in percent. Each tick count is out of six. The linked images in each row share framing and exposure. The [ledger](host-measurements.json) includes scene-linear readings, projected coordinates, hashes and settings.

| Light and eye | Public → arc | Oil colour | Aqua colour | Ticks at 1600 | Ticks at 1024 |
| --- | --- | ---: | ---: | ---: | ---: |
| Dawn, front | [Public](plates/host/dawn-front-stock.webp) · [Arc](plates/host/dawn-front-arc.webp) | 100 → 100% | 100 → 100% | 1 → 6 | 1 → 6 |
| Dawn, left | [Public](plates/host/dawn-left-stock.webp) · [Arc](plates/host/dawn-left-arc.webp) | 85 → 100% | 2 → 100% | 2 → 6 | 0 → 0 |
| Dawn, right | [Public](plates/host/dawn-right-stock.webp) · [Arc](plates/host/dawn-right-arc.webp) | 70 → 100% | 0 → 100% | 2 → 6 | 1 → 6 |
| Day, front | [Public](plates/host/day-front-stock.webp) · [Arc](plates/host/day-front-arc.webp) | 100 → 100% | 100 → 100% | 1 → 6 | 1 → 6 |
| Day, left | [Public](plates/host/day-left-stock.webp) · [Arc](plates/host/day-left-arc.webp) | 49 → 100% | 28 → 100% | 1 → 6 | 0 → 2 |
| Day, right | [Public](plates/host/day-right-stock.webp) · [Arc](plates/host/day-right-arc.webp) | 70 → 100% | 4 → 100% | 2 → 6 | 0 → 6 |
| Night, front | [Public](plates/host/night-front-stock.webp) · [Arc](plates/host/night-front-arc.webp) | 100 → 100% | 100 → 100% | 5 → 6 | 1 → 6 |
| Night, left | [Public](plates/host/night-left-stock.webp) · [Arc](plates/host/night-left-arc.webp) | 47 → 100% | 0 → 100% | 4 → 6 | 0 → 0 |
| Night, right | [Public](plates/host/night-right-stock.webp) · [Arc](plates/host/night-right-arc.webp) | 70 → 100% | 0 → 100% | 3 → 6 | 2 → 6 |

Both designs put the strongest liquid edge within 3 mm of the imposed level in every view. Both resolve all six marks in the detail crops. At the 1600 px estimate the arc resolves **54 of 54** compared with 21. At 1024 px the corresponding counts are **38 and 6**. On the left at that size, 10 mm projects to almost exactly three pixels and many tick centres fall at a pixel boundary. The daytime left crop resolves two, the other two left crops resolve none. Do not rely on that preview to read fine divisions.

The arc improves **identification** of the liquid from the sides. Even unpowered in daylight, the blue band is continuous at both oblique angles. The dark enamel control changes by less than .001 in linear Y across all nine pairs. The front-lit area pays a price. At dawn the original oil patch separates from gas by 63.1 ΔE76 against 53.0 for the arc. Compare the bright narrow side reflections and the dark line in the original headspace with the much broader lit panels in the trial. The trial is a better instrument for oblique reading, while the original has stronger cues to the round glass wall straight on.

## Try it without changing the public build

Use `from scenes.tide_gate.fluids import candidate` in a private assembly and call `candidate.build(scene, state="field")` **in place of** the public fluids call. It creates the standard parts first. If the instrument has already been built once, call only `candidate.retrofit(scene)` before rendering. It replaces the fresh fitting's own two rear light strips, reflectors, witness wires and scale treatment. It expects a clean scene with exactly one T6 instrument. Discard that test scene to revert. The day override and pilot switch work as before. No change to the frame's separate work lamp.

Each illuminated panel spans ±51° on a concentric radius 3.5 mm behind its tube. The ends have brass beads. The wide strip has a 35.5 mm inner radius, the narrow one 24.5 mm. A tapered emission profile varies continuously in height and across the panel. Its brighter foot and rounded highlights aim to recover the depth in the [revised painting](../art/water-and-glass.png). The profile contains no knowledge of the liquid levels or viewer. A faintly illuminated opal rule carries opaque 2.15 mm minor and 2.65 mm major lines, instead of the original 0.8 and 1.5 mm strokes. The dark housing, 10 mm spacing, pointers, tubes, liquids, air pockets, caps, opal button, ruby, lamp and pipe remain unchanged.

## Equal input to the optical assembly

The comparison holds **integrated source output** fixed, allowing radiance to change as emitting area changes. The stock and candidate panels are closed emissive meshes. For diffuse emission with fixed RGB ratios (1, .71, .43), integrating red radiance over all exterior surface area suffices to compare each channel. Multiplying the area integral by π gives the hemispherical output in scene units. This is a radiometric proxy in Cycles. Electrical input, cooling and source efficiency are unknown.

For the original panels [candidate.py](candidate.py) evaluates the bevels, clips triangles at each knot of the Generated X ramp and integrates the cubic EASE pieces by degree-three triangle quadrature. The new panel triangles interpolate their three point weights linearly. Their mean weight times area gives the integral. The illuminated rule uses its evaluated area and constant strength .22. All contributions include edges and rear faces, even when occluded. The central pilot and ruby remain unchanged, as does the work lamp in the host.

| Red radiance × area, before π | Stock | Trial |
| --- | ---: | ---: |
| Oil backing | .02202522 | .02085489 |
| Aqua backing | .01152572 | .01091329 |
| Rule | 0 | .00178276 |
| **Sum** | **.03355095** | **.03355095** |

The rule receives 5.31% of this combined budget. The runtime audit recomputes the trial integral from mesh attributes and shader nodes. The absolute difference in the active build was under 4 × 10⁻¹⁰ in these units. The display is rounded. This checks assigned power before obstruction. It does not imply equal incident power on the liquid. In day all outputs are zero.

## Which change keeps the panel behind the liquid?

[intercepts.py](intercepts.py) sends 20,000 horizontal rays uniformly across the projected diameter through the ideal concentric optical interfaces. The table gives the percentage reaching the illuminated width on a first pass. The central camera is the actual inlet eye in the horizontal plane. The other eyes match the controlled side crops.

| Tube, eye | Stock flat | Same flat moved nearer | Equal-length arc | Wider 102° arc |
| --- | ---: | ---: | ---: | ---: |
| Oil left | 43.2 | 91.8 | 99.5 | 99.8 |
| Oil front | 95.4 | 99.4 | 100 | 100 |
| Oil right | 69.1 | 93.3 | 99.6 | 99.9 |
| Aqua left | 11.1 | 89.3 | 81.8 | 100 |
| Aqua front | 93.5 | 100 | 100 | 100 |
| Aqua right | 10.4 | 82.1 | 79.7 | 100 |

Moving the flat backing closer already solves much of the side loss. Simply curling the same 35 mm length actually **loses** some aqua coverage against that closer flat. The wider arc recovers it. This is a geometric counterexample to attributing the result to curvature alone. The table excludes Fresnel weights, other objects, eye elevation, air pockets and the menisci. It predicts coverage only.

## Host protocol

The study uses the read-only `D:/Constellate-render-cache/TideGate/joint/hatch-3/code` revision. The public fluids SHA-256 begins `bb4fed47593c`, frame `7dbfe3214b58`, vault `2eb416b9f175`, expose `66c21da05e1a`. The real cobalt base, feed, lamp cage, mantle, glass, star, oak support, landing and analytic sky are present. The remote air and cloud banks, sea, city, ferry, cascade, port and gardens are omitted in both members. This limits cost and removes some harbour reflections. The original fixture has a 25° sun and uniform sky. This trial uses the frozen analytic sky and the following actual light settings.

| Mood | Azimuth | Elevation | Key energy | Work lamp and pilot |
| --- | ---: | ---: | ---: | --- |
| Dawn | 22.5° | 8.2° | 6.35 | on |
| Day | 38° | 37° | 10.4 | off |
| Night | 119° | 29° | 1.75 | on |

The frontal crop retains the inlet camera at (0, −3.4, 1.64), 32 mm on a 36 mm horizontal sensor. The side views rotate the sight line about local (178, −275, 1385) mm at a 3020 mm horizontal viewing distance. The work lamp is outside these tight borders and remains in the scene. Each print covers 480 × 608 pixels of a 5120 × 2880 gate. Seed 1827, 24 samples, 5 volume bounces, exposure 0 and AgX Medium High Contrast are held. One CUDA device is used through the shared FIFO. See [host.py](host.py) for the frozen import guard and day and power checks.

## Reading test

[host-meter.cjs](host-meter.cjs) samples the original unfiltered linear EXR and the denoised AgX print separately. For each tube it compares gas and liquid ten millimetres above and below the known centre height. It also searches ±12 mm for the strongest 6 mm vertical colour step. A level passes this design check if the two print samples differ by at least 12 ΔE76, the strongest edge by at least 10 and its position is within 5 mm of the level. The reported colour-plane distance excludes lightness. The signed linear Y contrast and the wet patch Y are recorded separately.

After seeing that dark-column counterexample I added a colour coverage check. It measures the central 75% of each projected outside diameter in vertical bands 2.2 mm either side of the sample heights. A column of pixels counts if the wet sample has L* ≥ 20, chroma ≥ 12, a colour-plane change of at least 10 from the gas and a hue angle in 15–100° for oil or 145–280° for aqua. This is a deliberately broad design classification of the AgX print. It is not a measurement of dye concentration.

For the scale the script tests divisions 7, 9 and 10 by the aqua pointer and 13, 15 and 16 by the oil pointer. The pointers themselves can overlap the nearest marks. Each test compares the projected ink to the adjacent porcelain 4 mm above and below it. A pass requires signed Michelson contrast of at least .25 **and** ΔL* of at least 10. These are engineering checks for this study, without a claim about a person's visual acuity.

The detail samples cover 2.96 × 1 px across each stroke. The 1600 and 1024 gate estimates instead average the exact display-linear footprint of the pixel containing the projected test point, aligned to the full gate. These estimates include subsampling and pixel phase. They do not repeat Cycles sampling or denoising at the lower resolution. The baseline's three original native-scale renders remain separate.

## Replay

From the same Studio PowerShell setup as the [baseline](README.md#reproduce), choose a new D: folder. Each individual crop waits its own turn.

```powershell
$dest = 'D:/Constellate-render-cache/TideGate/fluids/host-replay'
New-Item -ItemType Directory -Force -Path $dest | Out-Null
$env:TMP = $env:TEMP = $env:TMPDIR = $dest
& $py -B -u -m cycles_device scenes/tide_gate/fluids/host.py $dest night-left day-front --check
& $py -B -u -m cycles_device scenes/tide_gate/fluids/host.py $dest all
node scenes/tide_gate/fluids/host-meter.cjs $dest night-left-stock night-left-arc
& $py -B -u scenes/tide_gate/fluids/intercepts.py
& $py -B -u scenes/tide_gate/fluids/liquid_proxy.py
```

For a single pair replace `all` with `night-left`. For a fully matched batch, `node scenes/tide_gate/fluids/host-meter.cjs $dest --archive` checks source, device, samples, framing, power and raw hashes and writes the local host plates and measurements. The original plates are excluded from this operation.
