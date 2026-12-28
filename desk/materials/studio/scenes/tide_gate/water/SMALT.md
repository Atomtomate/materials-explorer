# Do darker risers separate the flight?

[Turned control](TURNED.md) · [Passive facing](smalt.py) · [Matched fixture](smalt_run.py) · [Measurement](smalt_meter.cjs)

## What survives at the dock?

| Turned stone | Passive indigo return |
| --- | --- |
| ![Dock view, original front faces](assembly/aligned/day-turned.webp) | ![Same reflection, deeper blue edge](assembly/smalt/day-smalt.webp) |
| ![Shelf view, original front faces](assembly/aligned/shelf-turned.webp) | ![Four segmented dark strips with warm inlay](assembly/smalt/shelf-smalt.webp) |

| Depth | Stone, display | Glazed, display | Change | Gloss share of the glazed face |
| ---: | ---: | ---: | ---: | ---: |
| 0.14 m | .077 | .112 | +.035 | 78% |
| 0.35 m | .105 | .144 | +.040 | 83% |
| 0.61 m | .150 | .204 | +.054 | 67% |
| 0.93 m | .077 | .123 | +.046 | 72% |

These are whole-span face contrasts in the 1,024 px inlet at seed 1827. All four increase. The face at 0.61 m shows the largest gain. But the pale strips between faces still disappear in the broken reflection. For each of the three intermediate treads, the number of blocks scoring above .05 against **both** neighbours changes from 8, 4, 6 to 8, 5, 8. Only **3 of 10** blocks separate all four levels in each image. The raw comparison also gives 3 and 3. Raising the cutoff from zero to .05 removes a marginal fourth block in the glazed treatment. The apparent separation from the patch below the lowest wall decreases in magnitude, from −.088 to −.048. There the bed is darker than the face, so darkening the face further can erase its outline.

At native scale I can trace two long blue edges and a third in pieces. A second visual review agrees. The strongest change is in the shelf view. There the interruption at each joint and the fine star rule survive. The warm inlay turns greenish toward the bottom. Whole-span display contrasts rise from **.232, .308, .285, .174** to **.435, .497, .460, .354**. Blocks separating all four courses increase from 9 to 12 of 14 on display and from 10 to 12 in linear light. A direct glint crosses the last face and dominates its raw mean, 1.975 before and 1.925 after. I kept it in both images. That mean is a poor proxy for the pigment.

## What changes?

**Decision.** I would use this optional facing for the stronger blue edge and clear shelf detail. The surface reflection still obscures the flight from the dock. The retained prototype is the stone control, and both archived comparisons use the [registered fixture](REGISTRATION.md). There is no separate focus map.

| Independent stone control | Same seed, indigo |
| --- | --- |
| ![Small daylight control](assembly/smalt/repeat-stone.webp) | ![Indigo return through the same waves](assembly/smalt/repeat-smalt.webp) |

Seed 2899 changes the display count from 2 to 3 of 10 and the linear count from 3 to 4. Moving the glazed mask by one pixel gives 3 and 3 on display, but 3 and 7 in linear light. This sensitivity rules out a firm one-block improvement. The physical change beneath the reflection is clear. Average linear transmitted light at the four predicted face rows goes from **.115, .094, .114, .093** to **.054, .045, .059, .053**. The reflected terms remain **.311, .259, .100, .125** to three decimals. On the first two glazed faces they account for about 85% of these readings. The new pigment can darken the transmitted part of a ray. It cannot remove the reflected sky.

[Archive meter, including both seeds](assembly/smalt/meter.json) · [Archive checks](test_smalt.cjs)

## Physical design

The [day painting](../art/day.png) carries a strong blue edge onto a shaded vertical return, with small warm interruptions. I tested a glazed indigo band over the upper **74%** of each return from its lip. The lower 26% retains shell stone. Real slab joints break the design into 18 individual panels. A 12 mm ochre rule stops 24 mm short of each panel end. One four-point inlay, 134 × 96 mm, sits over the rule on each panel. The rule is 31% of the drop below the lip. I left the existing mosaic and stars on the horizontal surfaces in place.

The glaze uses the darkest existing blue pigment (0.003, 0.009, 0.054) and a warm inlay (0.72, 0.414, 0.095) in linear RGB. Roughness is 0.46 and relative IOR 1.14, as on the [submerged ceramic proxy](ASSEMBLY.md#interventions). These are art choices. The existing stone bump remains connected. There is no emission. The shared seabed material remains unchanged. One private material copy and two corner attributes describe the coloured panels. The test hashes geometry, vertex normals, mesh material indices and the moving tide, and checks that removing the variant restores the original material and attributes.

After the [turned build](TURNED.md#coordinates-for-the-parent-assembly), before applying any external maps, the exact reversible call is

```python
from scenes.tide_gate.water import smalt

token = smalt.apply(scene)
# Inspect the passive option here.
smalt.restore(scene, token)
```

## Held dock comparison

The same [hatch-3 camera and exposure](ASSEMBLY.md#measurements-and-revision) frame the corrected geometry. All local emitters stay off. The moving surface, water coefficients, sky, sun, glass, aerated plume, lights, staff, garden and normals are unchanged. Each comparison uses Blender 5.2.6 LTS on the NVIDIA GeForce GTX 980 Ti via CUDA at 24 samples. The main day and shelf frames use seed 1827. A second seed, 2899, checks only a 208 × 148 px inner border of the daylight inlet, x = 744…951 and y = 428…575. It keeps the original 1,024 × 576 pixel grid. The small crop is paired independently to avoid attributing border-dependent denoising to the material.

The raw linear EXR is unfiltered by the compositor. The display proxy uses 8-bit values after denoising and AgX, before WebP encoding. Both use the same signed contrast C(a,b) = (a−b)/(a+b) and weights (0.2126, 0.7152, 0.0722). The projection is fixed to Snell refraction through the mean plane with n = 1.333. The waves in the actual render displace the sampled surfaces. A reading at a predicted face can include sky, plants or a different part of a step.

**Whole returns.** At each screen column centre solve the projection separately for the midpoint of the vertical face and the adjacent tread at v = 0.52 m. Include every column where both three-pixel strips are inside the frame and their intended course. Their spans are 267, 341, 375 and 340 px at the dock. Joints, leaves, staff and bright glints remain included. The lower neighbour of the last face is sampled 4 px below its predicted bottom wherever the crop permits. This is a separate edge check.

**Between faces.** From x = 758…937 at the dock, divide the common interval into ten blocks 18 px across. Use 14 blocks at x = 170…421 in the shelf view. For each adjacent pair of faces F and G, average each strip inside the block. The intermediate tread T must be lighter than both sides. Score the smaller of C(T,F) and C(T,G). Record the weakest of all three such separators in that block. This penalises dark faces that merge. Count positive scores and scores above .05, and repeat the latter with the strips shifted up and down one pixel. A block passing all comparisons is evidence of tonal separation at the expected positions. It does not certify that a viewer can count four courses. The .05 cutoff has no perceptual calibration.

**Glare.** For the smaller independent pair, reconstruct the glossy and transmitted components from colour × (direct + indirect) in linear RGB, retaining the residual. Gloss includes reflected sky, shore and glints. Reflected light in these day tests is natural. A large glossy share limits the efficacy of any pigment behind the interface. Ratios use the mean lobe and mean total, so bright glints retain their full weight.

## Replay

Use the [same Studio environment](README.md#replay). The first two commands verify the preserved evidence. For an independent raw comparison use a fresh D: work root and the same frozen source. The raw comparison requires a matching `aligned` folder, and the ledger inputs must match the archived host revision.

```powershell
$d = "scenes/tide_gate/water"
node "$d/test_smalt.cjs"
node "$d/smalt_meter.cjs" "D:/Constellate-render-cache/TideGate/water"
& $python -B -u -m cycles_device "$d/turn_run.py" day shelf --dest "$work/aligned"
& $python -B -u -m cycles_device "$d/smalt_run.py" day-smalt shelf-smalt repeat-stone repeat-smalt --dest "$work/smalt"
node "$d/smalt_meter.cjs" "$work"
```

The archive guard verifies the new inputs against the preserved raw file hashes. If hardware or driver changes alter the new control, the guard rejects the comparison to avoid mixing sources.
