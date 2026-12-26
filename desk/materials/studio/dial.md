# The Nocturne dial

The dial has a stationary sky and a gilded pointer with a crescent counterweight. A ruby sits in a solar setting at the pivot. The stars are invented for this music cabinet. Their positions carry no astronomical or listening-history data.

## What survives at desk size

The historical starting point was the [Oxford Epact account of an astrolabe](https://www.mhs.ox.ac.uk/epact/article.php?ArticleID=2). It separates the heavy rim and plates from the openwork star disc, pointer and pin. The construction here uses a dark well in the turned brass, a raised hand and a separate jewel setting. Look through the counterweight to see the enamel behind it.

On the [Lyon instrument at Royal Museums Greenwich](https://www.rmg.co.uk/collections/objects/rmgc-object-10696), points grow out of the curved metal strapping like flames. [Mahmud ibn Shawka al-Baghdadi’s instrument](https://www.rmg.co.uk/collections/objects/rmgc-object-10708) uses more angular sickles and blades. I used the flowing silhouette for the openwork fingers of the hand, then gave the tip a long sharp ridge so it still points clearly across the chart at small sizes.

## Three passes

1. **First turning.** The smooth brass collar held the scale and the slotted screws. A strong square reflection from the front fill crossed the pointer. The crescent just touched the top rule of the inscription.
2. **Lift and separation.** I raised the grip ten scene units and formed a second lip with an undercut. The revised hand sits at 24°, which leaves a gap beside the top rule. The glass is a curved open shell with a glossy reflection and transparent transmission. The shader attenuates the front reflection towards the apex. It preserves a window towards the rim. It omits refraction and caustics to keep the live inscription aligned.
3. **Used metal.** The shared alloy shader darkens the turning and breaks up the bright rim. The enamel remains protected by the crystal. The luminous flecks and wire work have separate strengths so a dark part of the room can still show the drawing.

The [source](dial.py) builds 192 diagonal flutes, eight slotted heads, eight spans of interlaced wire and 180 divisions as mesh geometry. The cap rises from 42 units at its outer edge to 79 at its centre. Separate alloy batches keep the object count down. Compact strokes use simplified open ends, and this is a display model intended for frontal and moderate oblique angles.

Offline Chrome checks used dial diameters of approximately 230, 345 and 488 CSS pixels. The star shapes, pierced hand and diamond-shaped divisions are easier to distinguish at the larger sizes. The artist remains legible at the smallest size. A two-line trial in EB Garamond with an italic subtitle gave that subtitle less than 10 CSS pixels at the smallest size. Use the artist alone there and move the second line to a caption. For a frontal view the centre of the text area is at (600, 346) in the model's bottom-left coordinate system.
