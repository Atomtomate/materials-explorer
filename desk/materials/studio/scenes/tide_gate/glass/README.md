# A clear sight through the crown

[The Tide Gate](../BRIEF.md) · [Component](module.py) · [Report](report.json) · [Readings](measurements.json) · [Methods and replay](NOTES.md)

**Second study** · [Compare the fitted glass](review.html) · [Blind test](review.html?blind=1) · [Field notes and opt-in calls](REVIEW.md) · [Three documented glass grades](GLASSES.md) · [Fitted report](review/report.json) · [Replay](REPLAY.md). The first series below and its public build remain unchanged.

At 35° the **55° shoulder with clear AR** recovers all 15 right-hand marks, retains the two side reflections and reaches .850 contrast under the glare strip. For the [blue beside the tips](review.html?pair=clear-blue), the fine cool surface on the rear wall preserves about half the lower foliage detail and raises daylight edge contrast from .175 to .227. Of these two choices, only the clear version has been tested at both dawn and day.

**Keep the coating on the sight window and the cuts out at the shoulder.** Follow the upright reflection over the right arm of the star. The film trims its brightness on the dark blue backing by a third. The cuts break up the two long side highlights. The beads catch tiny highlights at the lower right. The eight points and the bars across the centre stay legible.

| Bare crown | Cut, coated and wet |
| --- | --- |
| ![Plain hollow crown over the removable chart](plates/control.webp) | ![Cut rim and sparse water at the lower edge](plates/field.webp) |

## What changes the reading?

| Dawn crop | Change from previous row | Chart contrast | Under the strip | Dark patch Y under strip |
| --- | --- | ---: | ---: | ---: |
| [Plain](plates/control.webp) | Smooth shell | 0.919 | 0.494 | 1.064 |
| [Cut](plates/cut.webp) | Add lozenges | 0.919 | 0.494 | 1.064 |
| [Film](plates/film.webp) | Coat the window | 0.941 | 0.602 | 0.710 |
| [Field](plates/field.webp) | Add beads and wet interfaces | 0.941 | 0.602 | 0.710 |

The strip remains visible. In the 741-pixel strip sample, mean luma on the bright point also dropped, from 3.141 to 2.854. The contrast gain came from a larger proportional drop on the dark backing. On the shoulder, 24.2% of 44,251 pixels at ray offsets of 310–380 mm changed by more than 0.1 in absolute linear luma when the cuts appeared. None of the 12,299 target pixels crossed that threshold with the cuts or the dew. The threshold is an inspection aid at this exposure.

### Turn 35° right

| Bare window, wet | Coated window, wet |
| --- | --- |
| ![Bright strip over left arm in the uncoated view](plates/angle-bare.webp) | ![Reduced reflection with film, broken ticks at right remain](plates/angle-field.webp) |

Only the film changes within this pair. Chart contrast rises from 0.871 to 0.909 and strip contrast from 0.498 to 0.607. The dark sample falls from 1.055 to 0.698. Only 37 bright and 621 dark pixels remain under the strip after masking, so the smaller bright sample warrants caution. The right edge of the graduated ring splits where a cut now crosses it. Both views keep the eight tips readable. If a viewer must read every tick from the side, try moving the cuts outward another 5° with this same target.

### Lower edge

| Dry | Wet |
| --- | --- |
| ![Dry shoulder against dawn mist](plates/edge-dry.webp) | ![Water beads picking up light against the same mist](plates/edge-wet.webp) |

In the close crop, 16.9% of pixels near the projected beads changed by more than 0.1 in linear luma, compared with 0.51% in the adjacent sample. The largest drop is a snapshot of runoff. Its estimated downslope weight exceeds what the contact line could support in the simple [retention check](NOTES.md#water-against-glass).

## Fit and reuse

From Studio, `from scenes.tide_gate.glass.module import build`, then `build(scene)` or `build(scene, "control")` once. The passive component owns only the hollow crown and wet caps. The camera, star, frame, scale and switches remain with the assembly. It emits nothing at dawn, day or night. Keep enough transmission bounces for a ray to cross four interfaces and still see the background.

The exterior radius is 398 mm, the cavity 382 mm. Twenty-four lozenges between 50° and 65° from the −V pole cut 2 mm into the shoulder, 3.2 mm every third cut. Only the exterior cap inside 50° receives the film. The interior and the cuts stay bare. Glass roughness stays at 0.018. A [Glass BSDF](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/glass.html) handles camera and indirect paths. Straight shadow rays use the bare normal-incidence transmission of each interface. This admits light to the jewel without resolving caustics or changes of shadow transmission with angle and film.
