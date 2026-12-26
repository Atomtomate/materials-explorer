# A cut of figured walnut

Look at a small split near the lower left of the drawer. It follows the grain around a knot. A second, paler cut crosses the same fibres at an angle. They tell different stories. The timber opened along its length, while an object scraped through its finish. The upper lip of each cut can catch light independently of the colour beneath.

## What to look for in walnut

[The Wood Database’s black walnut samples](https://www.wood-database.com/black-walnut/) are useful for comparing the colour of the heartwood, its dark streaks and the changing size of the pores across a growth ring. In the model the visible pores become longer and more frequent in the early part of a ring. They sit in narrow groups aligned to the local fibre direction.

[WOOD Magazine’s grain comparison](https://www.woodmagazine.com/materials-guide/lumber/walnut-grains) shows the arch of a flat cut and the quieter line of a quarter cut. An oblique slice here brings both effects into the same specimen. Near the upper edge the grain runs in long lines. The lower edge approaches a tangent to the growth rings, opening them out into a series of arches. [The USDA Forest Products Laboratory’s walnut illustrations, page 5](https://www.fpl.fs.usda.gov/documnts/usda/amwood/270bwaln.pdf#page=5) show the local disturbance around knots. That gave the design a reason to interrupt the longer strokes with a few clusters of eyes.

[Liu, Dong, Hašan and Marschner, *Simulating the Structure and Texture of Solid Wood*](https://www.cs.cornell.edu/projects/wood/) treat rings, rays, pores, distortion and fibre direction as related features. This study uses that principle in one flat veneer. No source pixels, reference photos or downloaded textures enter the generator.

## Making the leaf

1. Place an uneven trunk axis behind the plane of the cut. For each point, measure distance to that axis and vary the ring spacing. A narrow, dark late-season edge breaks up where the grain turns. A second, lengthwise field carries the fibres across those arcs.
2. Place branch eyes at different angles and scales. Let the fibres part around an elliptical core and meet again beyond it. Add irregular growth bands inside the eye. Several groups of smaller eyes produce pockets of burl figure.
3. Draw pores as individual tapered cuts. Their direction comes from local differences in the fibre field. Flecks, fine fibres and deeper streaks use distinct scales. The ray flecks are a visual approximation. The model omits the changing subsurface glint of real fibres.
4. Vary the coverage of the polish in broad, uneven patches. Draw fine scratches, wider chips and a few splits. At a cut, lower the surface, roughen the exposed material, reduce the coat and add a narrow raised lip. Leave the lighting to the scene.

The first sample had short, restless waves and the larger scars disappeared from a distance. In the second, the long fibres run more quietly across the frame. The deeper cuts have torn edges and a few much paler splinters. In a full-resolution crop, the change in pore direction near each branch is easiest to see. At drawer size, the longer dark streaks and larger cuts survive.

## Map contract

Run `node veneer.cjs` in the studio directory to regenerate the two 3600 × 2160 maps under `.work/veneer/`. The only dependency is Sharp, resolved through the project’s local browser helper. [Source](veneer.cjs)

| File and channel | Sampling | Meaning |
| --- | --- | --- |
| `color.png` RGB | sRGB | Unlit colour. Mean 106, 54, 33 in the generated image. |
| `response.png` R | Linear data | Bump height. 128 is neutral, lower values cut into the wood. |
| `response.png` G | Linear data | Roughness signal. Mean 84 out of 255. |
| `response.png` B | Linear data | Coverage of the polished coat. Mean 168 out of 255. |

The full leaf spans 1200 × 720 drawing units. The long grain runs along U. The lower quarter of the image suits a drawer. For uprights rotate both maps together and select different lengths of the leaf. The maps are finite and have no seamless repeat. Exposed end grain and deep cuts across a mitre would need separate treatment.

A simple direction check on the generated image compares absolute differences between adjacent red-channel samples every other pixel in both axes. Across the grain the mean difference is 10.30 levels out of 255, along it 4.37. The same check on height gives 3.81 and 1.48. This verifies that both layers preserve the directional structure at pore scale. It does not measure optical realism.
