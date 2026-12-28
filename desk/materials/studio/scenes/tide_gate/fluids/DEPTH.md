# Do the tubes read as round?

**Use the arc as the general fitting. Try the 45% sleeve for the night close-up.** The lighter screen brings back the bright foot and a clearer change in magnification across the liquid line. It preserves the colour and tick checks in the two night views tested. Its regular stripes remain more geometric than the painting's irregular reflected brass. The small bubbles still read as dark rings in places. The denser 16.5% screen loses too much off-axis colour to recommend.

The [night painting](../art/night.png) has a cool, transparent space above each liquid, bright rims, reflected brass and an illuminated lower edge. The [arc](CARTRIDGE.md) fixes the off-axis coverage, yet its large uniform backings can look like cream plugs in the empty glass. The tiny black rings in oil also carry little visible information about the environment. This separate experiment tests a **passive slotted sleeve**. Both existing builds remain unchanged.

| Night from 30° left | |
| --- | --- |
| [Arc, unobstructed](plates/host/night-left-arc.webp) | [Sleeve, 45%](plates/host/night-left-light.webp) |
| ![Wide opal backing](plates/host/night-left-arc.webp) | ![Lighter screen and rolled foot](plates/host/night-left-light.webp) |

## One construction, two filter settings

[depth.py](depth.py) keeps the actual T6 emitters, fluid profiles, material losses and six cavities. It wraps thin neutral filter leaves in front of the existing powered panels. Six narrow clear openings per panel, each bordered on one side by a gilt fold, run between the end collars. The slots tilt through 4° over their length. Their taper is defined by the two collars. The filter leaves end 9 mm above the foot. A 1.32 mm roll in the **outer** borosilicate surface and a small metal lip break the straight silhouette there. The inner gas–glass contact ring retains exactly the same vertices as the original. The nearby stay shifts 1.25 mm to clear the bead.

The openings reveal the existing light. Refraction bends their images differently through liquid, air and the trapped pockets. There are no added emitters, painted bright strips, camera coordinates or gradients following the fluid heights. A transparent BSDF approximates neutral transmission at all angles. The 16.5% and 45% values are design choices. Equal source output before the filter allows transmitted power to fall. The sleeve comparison bundles geometry, slots and attenuation. Comparing its two densities alone isolates the filter socket.

| Night, front | Arc | Dense sleeve, 16.5% | Lighter sleeve, 45% |
| --- | --- | --- | --- |
| | ![Original arc](plates/host/night-front-arc.webp) | ![Dark mask](plates/host/night-front-sleeve.webp) | ![Same mask, higher transmission](plates/host/night-front-light.webp) |

## What survives the lighter screen?

| Night feature | Front, arc → 45% | Left, arc → 45% |
| --- | ---: | ---: |
| Width showing amber | 100 → 98.6% | 100 → 98.6% |
| Width showing aqua | 100 → 100% | 100 → 100% |
| Oil foot above body, ΔL* | 1.2 → 17.2 | 0.3 → 19.4 |
| Aqua foot above body, ΔL* | 1.1 → 15.1 | 0.4 → 11.3 |
| Oil body lateral spread, ΔL* | 10.6 → 18.4 | 17.9 → 26.4 |
| Aqua body lateral spread, ΔL* | 5.8 → 18.3 | 16.4 → 19.7 |
| Large pocket interior spread, ΔL* | 13.7 → 18.7 | 55.4 → 45.1 |
| Ticks passing at 1600 px | 6 → 6 | 6 → 6 |
| Ticks passing at 1024 px | 6 → 6 | 0 → 0 |

The front gas space over the oil drops from a median L* of 71.7 to 52.1. Its lateral spread rises from 19.7 to 34.4. The blue tube shows a similar change from 74.6 to 57.3, with spread 14.1 to 27.6. In the front view the bright line through the oil meets the large pocket. From the left it passes well to the left of the pocket. The gas and liquid bend the same aperture differently. The bottom highlight stays at the rolled foot. Together these give the cylinders more shape. The pocket measurement improves only from the front. In the oblique crop the screen darkens it, with less detail inside the ring.

The lighter sleeve retains both tested edges within 2.5 mm of their centre levels. The remaining limitation is the thin line of light across the full oil column. It can look like a second pointer. Only the arc has a full nine-pair validation. A daytime and right-hand comparison of the lighter screen would be necessary before promoting it to an all-lighting fitting.

## Counterexample

| Dense sleeve at dawn | Dense sleeve at night, 30° left |
| --- | --- |
| ![Bright folds through amber, but distracting stripes](plates/host/dawn-front-sleeve.webp) | ![Dark oil with a narrow bright stripe](plates/host/night-left-sleeve.webp) |

The dense version produces stronger foot and side cues but leaves only 22.2% amber and 51.1% aqua coverage at night from the left. The remaining stripes resemble longitudinal bars. At dawn the front aqua coverage is 66.0%. The recovered colour coverage in the arc matters more than a brighter rim alone.

## How to read the evidence

[depth-meter.cjs](depth-meter.cjs) uses the same feature checks as the [host comparison](CARTRIDGE.md#reading-test). It verifies the hashes, camera, settings, emitter identities and exact lamp output against each arc control. Across the middle 80% of each projected outside diameter, it samples a horizontal line 22 mm above and 12 mm below the free surface. The lateral spread is the 95th minus 5th percentile L* in the denoised AgX print. For the foot, the highest median row lightness in the lowest 13 mm is compared with the median 18 mm up. A 12 × 6 pixel interior window is centred manually in the largest air pocket, at (372,372) front and (361,367) left. Registration is fixed within each pair. The refracted boundary can enter that window, particularly at the side. These are cues for inspection, not a reconstruction of shape. A long stripe can score highly.

The [dense-filter ledger](depth-measurements.json) and [lighter-filter ledger](light-measurements.json) refer to the same frozen host and the [arc originals](host-measurements.json). The inlet camera and the 30° left eye are unchanged. Each test uses the same seed 1827, 24 samples, CUDA adapter, 480 × 608 crop and zero exposure as its reference. The active integrated red radiance × area readback remains .0335509461 for the two panels and scale together. The work lamp is present. The pilot and ruby remain on. Both sleeve variants are passive and leave the day override in place.

## Reproduce or opt in

To try the lighter setting in a fresh private scene, use the following in place of the public fluids call. If the scene already uses `candidate.build`, call just `depth.fit(scene)` followed by `density.lighten()` on that clean candidate. Leaving out the final call gives the denser counterexample.

```python
from scenes.tide_gate.fluids import depth, density

record = depth.build(scene, state="field")
record["sleeve"]["transmittance"] = density.lighten()
```

With the [arc replay](CARTRIDGE.md#replay) in `$dest`, use fresh directories. The two trials have separate folders because their scratch filenames match. Each command runs one worker.

```powershell
$dense = 'D:/Constellate-render-cache/TideGate/fluids/dense-replay'
$light = 'D:/Constellate-render-cache/TideGate/fluids/light-replay'
& $py -B -u -m cycles_device scenes/tide_gate/fluids/depth_host.py $dense night-front night-left dawn-front
& $py -B -u -m cycles_device scenes/tide_gate/fluids/density.py $light night-left night-front
node scenes/tide_gate/fluids/depth-meter.cjs $dest $dense --archive
node scenes/tide_gate/fluids/depth-meter.cjs $dest $light --light --archive
& $py -B -u -m cycles_device -m scenes.tide_gate.fluids.test_opt_in
& $py -B -u scenes/tide_gate/fluids/check_evidence.py
```
