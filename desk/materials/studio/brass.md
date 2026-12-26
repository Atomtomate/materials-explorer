# Brass under a moving light

Follow a long scratch across a patch of tarnish. A fresh cut opens a narrow strip of lighter alloy. An older score can go dark as it crosses the same patch. The burr on either side is higher than the floor of the cut. When the light moves, the bright line can change sides.

## What suggested the finish

The [Joseph Giles brushed and waxed finish](https://www.josephgiles.com/finishes-textures/metal-finishes/mid-antique-brass-waxed/) and [Armac Martin’s range of brass finishes](https://www.armacmartin.com/collections/brass-finishes) make useful comparisons. Satin finishing leaves a directional texture. Frequent contact brings up a warmer, brighter band on a handle. I laid down long parallel strokes first, then swept bundles of shorter curved strokes across them. Some overlap. Their quieter centres have a lower roughness than the surrounding metal.

The Canadian Conservation Institute’s [brass samples](https://www.canada.ca/en/conservation-institute/services/conservation-preservation-publications/canadian-conservation-institute-notes/dezincification-brass.html) show local copper-pink areas after zinc loss. Its [metal conservation guide](https://www.canada.ca/en/conservation-institute/services/preventive-conservation/guidelines-collections/metal-objects.html) illustrates the difference between stable patinas and concentrated deposits. I kept a little copper in the brown transition to darker tarnish and reserved the blue-green for small broken patches. The colours, scale and coverage are artistic choices. They do not predict a chemical process or an age.

## Two trials

The first plate had a bright pink and olive cast. Almost every splash left a whole ring. Even at desk scale the eye could pick out the repeated circles. In the revised stock I reduced the number of large and small splash groups from 1,200 to 340, varied the diameter, broke each rim into arcs and planted fine branching threads near existing blemishes. The strongest turquoise now appears within a darker border. At small scale the mass of warm brass remains continuous around the marks.

The [generator](brass.cjs) builds this stock entirely from original drawing code. Each patch starts as a walk of overlapping deposits with small satellites. A second field bends their boundaries. Irregular ridges form where the simulated film ends. An independent pass cuts pits and adds rolled rims. A brush follows bent strokes of varying pressure, leaving distinct tracks for earlier cuts and fresh scratches. The result can be used on its own or mixed with a separate material in the renderer.

## Using the maps

Run `node brass.cjs` from the studio directory with Sharp available through the project’s local browser helper. The script writes two matching 3200 × 1920 PNGs under `.work/brass/`. One repeat covers 1280 × 768 cabinet units. Both maps use the same coordinates and wrap in both directions. The grain runs across the long dimension.

| File | Colour space | Use |
| --- | --- | --- |
| `color.png` | sRGB | Base colour with no reflections or directional shadows. Median RGB is 193, 147, 91. |
| `response.png` | Non-Color | Red holds bump height around 128. Green holds roughness with a median of 82. Blue holds metalness with a median of 238. Each channel spans 0–255. |

Use the red channel as a height field. Divide green and blue by 255 when working from bytes. For a raised part, map in the resting pose so a scratch follows the part as it turns. On the [grips](hardware.py), the middle of the barrel gets a further reduction in roughness. This local adjustment belongs to the object and leaves the reusable sheet unchanged.

I checked a full-resolution crop, a reduced overview, a synthetic grazing-light preview and an offline Chrome view centred where four repeats meet. On the colour map, the mean absolute red-channel step across the vertical join was 7.6 levels, compared with 7.9 one pixel inside it. Across the horizontal join it was 10.5, also 10.5 one pixel inside. This checks for an abrupt seam. On very large surfaces, the larger stains will still recur once per repeat.

The PNG pair occupies about 31 MiB on disk. These are build inputs. The offline viewer needs only the rendered plates.
