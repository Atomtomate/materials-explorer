# How much detail survives at the desk?

[Inspect the room](../inventory/index.html) · [Review decisions](../inventory/README.md#review-history) · [Measurements and fit](qa/MEASUREMENTS.md) · [Run the comparisons](RENDERER.md#separate-film-resolution-from-sampling)

The first revisions solved several fit problems and still looked artificial. Keep the receiver of the light, the physical surface and the resolution of the image separate when testing a change. The review uses the [wrist instrument](../../../../../output/nocturne/Wrist-instrument.webp) and [station optic](../../../../../output/nocturne/Station-lens.webp) as the standard of craft.

## Where the triangles went

The [geometry census](qa/geometry.py) counts evaluated triangles including curve meshes and bevels. The camera rays count visible pixel centres at 1,664 × 936. A ray stops at the first surface, even on glass. The totals cover just the three replacement assemblies. The recording press beneath the globe is unchanged.

| Study | Original triangles | Checkpoint triangles | Revised triangles | Original pixels | Checkpoint pixels | Revised pixels |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Globe and mount | 58,680 | 567,524 | 1,819,324 | 140,493 | 135,556 | 135,658 |
| Reading lamp | 18,908 | 185,752 | 1,084,116 | 28,060 | 31,539 | 31,619 |
| Atlas | 80,010 | 780,800 | 3,078,120 | 91,570 | 91,939 | 91,867 |
| **Combined** | **157,598** | **1,534,076** | **5,981,560** | **260,123** | **259,034** | **259,144** |

The three geometry digests begin with `b93df1f1992d`, `f211ec583256` and `3fdaac149a69` respectively. The checkpoint uses builder digest `80ac8b796261`. The revised design uses `f6f0c36b37a8`. Its three objects together occupy 979 fewer pixel centres than the originals. The closer views show what the extra geometry contributes within those silhouettes.

The two edge blocks in the checkpoint book alone used 492,964 triangles, about 63% of the atlas total. The thin visible corner had begun to separate, but the surfaces beneath still behaved as a continuous mass. The lamp had 24,192 triangles in its shade while the bent arm was still eight-sided. The globe shell had gone from 288 to 10,428 triangles while most of the front surface still passed rays directly through.

The revised atlas allocates 1,030,176 triangles to the loose leaves alone. These two meshes cover 4,900 first-surface pixels across both sides of the spread. Compare the [unprinted lifted corner](../inventory/index.html#item=atlas&method=mesh) before choosing a denser grid. Page separation and the shape of the shadow matter more at room size than the last small change to a corner.

The [paper investigation](../studies/atlas/INVESTIGATION.md) separates two decisions. From P to R the right gathering gained 171,456 triangles along the cut. The loose leaves kept the same triangle count. Lowering most of their tips reduced the exposed area of that group from 2,286 to 1,707 camera samples. More of the printed sheet became visible, and the corner uncovered four pixels of the lamp. Count the parts and check their shapes at each distance. A change in the number of visible pixels can come from the neighbouring object.

On the [lamp](../inventory/index.html#item=reading-lamp&method=profile), a 0.255 mm crown alters a reflection across a much wider area than the change to the outline. On the [globe](../inventory/index.html#item=star-glass&method=glaze), the rolled dial catches the room across a tinted coat. The [surface experiment](qa/SAMPLING.md) separates the effect of tracing more rays, roughening the finish and changing the section of a part.

## What survives a larger render?

![Three rows show the same globe, lamp and book. Columns show the original sample count, four times the samples, and twice the film dimensions.](../inventory/proofs/sampling-study.webp)

The [sampling comparison](../inventory/proofs/sampling-study.webp) shows the same checkpoint at 06:15 with the lamp off. Each panel contains 280 × 190 pixels at the original display size. The camera, geometry, material inputs, sun, star map, 1,536 px sky, exposure and seed stay fixed. These crops predate the separate loose leaves and the inlaid numerals.

| From left to right | Film | Samples per pixel | Observed time |
| --- | ---: | ---: | ---: |
| Reference | 1,664 × 936 | 28 | 350 s |
| More rays at each pixel | 1,664 × 936 | 112 | 1,308 s |
| More pixels | 3,328 × 1,872 | 28 | 1,520 s |

The last two passes use the same nominal number of primary camera samples. Each ran on five CPU threads under a changing load. The times describe the runs and cannot predict a speedup on another machine. The last column averages 2 × 2 denoised pixels in scene-linear light before bloom, exposure and the AgX view transform.

The narrow scale divisions and the trim on the lamp survive most clearly on the right. Small sparkles behind the glass also change, so the brightest speck in a single frame is weak evidence of a designed feature. The horizontal lines on the book sharpen while the block stays solid. Extra rays cannot produce an underside or a cast shadow where no separate leaf exists. Retain the matched 28-sample room as the control. Use native close views to check the construction.

### Is noise reduction hiding the detail?

![The three surfaces before and after denoising at two film sizes](../inventory/proofs/denoising-study.webp)

The [noise comparison](../inventory/proofs/denoising-study.webp) pairs the raw and denoised image at each resolution. Columns one and two use the reference size. Columns three and four use the larger film reduced to the same size. Both passes come from the same rays at each size, with the same glow and view transform applied afterwards. The raw speckles inside the shade and on the glass can resemble texture. Turning off denoising alone leaves those speckles and does little for the shape of the page edge. The larger film lets the denoiser preserve narrower marks.

## Read from the room down to the surface

The [review sequence](../../workstreams/OBSERVATORY.md#inspect-at-four-distances) follows a particular piece of each object. At 2× look for mass and silhouette. At 6× check what carries the load and how the parts fit. At 18× look for work a craftsperson would have left on the surface. Both study lights reuse the original camera and lens. A narrower film gate adds samples on the actual subject at every step.

| Cue in a real object | What to inspect in the model |
| --- | --- |
| The [Dollond reflecting circle](https://collection.sciencemuseumgroup.org.uk/objects/co53079/brass-framed-reflecting-circle) combines lacquered brass, a polished limb and an inlaid silver scale. | Track three distinct reflections past the rim, the incised divisions and the shoulder of the index. A dark stripe painted across a single finish cannot establish the depth of a cut. |
| A [conservation study of lacquered brass](https://www.mdpi.com/2571-9408/7/6/148) describes localized corrosion where the coating breaks down. | Distinguish the protected channel from the hand-polished crown and the turned face. Make each small interruption in the finish traceable to manufacture or use. |
| [Oxford’s binding examples](https://libguides.bodleian.ox.ac.uk/lmh/bookbindings) show the smoothness of polished calf. The [KB examples](https://collecties.kb.nl/en/themes/nature/leather-book-bindings) include fine dyed goatskin and gold tooling. | Follow the skin as it turns around a board. Check that the grain stays fine, the gilt settles into the surface and deeper creases occur where the leather bends. |

### What did the first close views change?

The [six diagnostic files](../inventory/proofs/early.json) preserve the earlier assembly from one point in its development. All six share the same source, geometry, dawn light, camera, 12 samples per pixel and seed 23. The file records the exact rectangles and image digests. The largest disagreement between a projected point and its full-room position was under 0.003 source pixel. The images are lossless copies of the rendered pixels.

| Study | 6× · Fit and outline | 18× · Surface | Next test |
| --- | --- | --- | --- |
| Star Glass | [Carrier and scale](../inventory/proofs/glass-carriage-early.webp) separate clearly in front of one star. | [The pointer](../inventory/proofs/glass-scale-early.webp) throws a wedge of shadow over zero. The flat dial gives few clues to its material. | [Recess the marks](../studies/star_glass/INVESTIGATION.md) and check the pointer against the glazed surface. |
| Lamp | [The hinge](../inventory/proofs/lamp-joint-early.webp) almost touches the right edge. | [The unlit bulb](../inventory/proofs/lamp-hem-early.webp) picks up nearly the same orange as the reflector. | [Separate the two finishes](../studies/reading_lamp/INVESTIGATION.md). For the 6× view, move the field ten room pixels right to include the joint. |
| Atlas | [The stack](../inventory/proofs/atlas-pages-early.webp) has real gaps. The cover has a conspicuous cellular pattern. | [The top leaf](../inventory/proofs/atlas-tips-early.webp) has a continuous, sharply turning edge. | [Refine the cut](../studies/atlas/INVESTIGATION.md), check fibres at the tip and inspect the binding end-on. |

These are checkpoints for diagnosis. Later renders use 28 samples and include changes to both geometry and finish. Use the pairs in **Design methods** to separate the effects of shape and material. Use the old and new 18× views to decide whether the original defect is still visible.

### Why do the blue dial and lamp band still look flat?

The [18× sampling experiment](qa/SAMPLING.md) separates the number of rays from the finish. Raising the sample count from 12 to 112 revealed finer turning on the lamp, while the dark dial beside the number 40 changed by only 0.18 levels in an average RGB channel. Check what the surface faces, the profile of the glaze and the spread of reflected light before choosing the next intervention.

### When does a mark become visible?

At the page edge, a room pixel spans about 0.61 mm in a plane parallel to the camera. A mark 0.10 mm wide in that plane spans about 0.16 pixel in the full room, 0.33 pixel at 2×, one pixel at 6× and 2.9 pixels at 18×. Tilt and curvature can reduce its projected width further. The magnifications describe the source files. A viewer fitting the whole image to a small screen will show fewer pixels. Open **Full size** to judge the finest marks.

An isolated fibre this small may never be individually legible across the room. A lifted corner can change the silhouette and cast a much wider shadow there. Shape the corner first, then inspect the cut edge and the response of the fibres under a second light.

## What to compare

| Change | Keep fixed | Inspect |
| --- | --- | --- |
| Curve segments, bevels and actual thin surfaces | Finish, camera, sample count, light and exposure | Look for a faceted bend, an edge that vanishes or several sheets moving as one. Follow the shadow cast by each lifted edge. |
| Material model | Evaluated geometry, camera, illumination and sample count | Check whether reflections curve with the object, paper transmits light near a lifted margin, and the same metals remain distinct under a second light. |
| Path samples | Mesh, shaders, film size and light | Inspect noise, denoiser smoothing and thin highlights at 1:1. Record lost marks and recovered detail. |
| Film resolution | Geometry, optics, camera framing, sky texture and illumination | Compare the downscaled result with the high-sample frame. Check the larger image at 1:1 separately. |

Every room test keeps a fixed 36 mm camera gate, seed 23, AgX Medium High Contrast and +1 EV exposure. The first-light test uses 06:15 with the lamp off. Midnight provides the same hour with and without the lamp. The lower-resolution draft also changes the sky texture. Use equal production settings to attribute a difference to a design.

## Why these tests

### Atlas

A texture can describe fibres without showing where one sheet ends and another begins. Trace two free edges past the point where they stop touching. Their undersides should be visible in places. Their shadows should taper toward the stack. Repeat on a plain, unprinted surface. At the near edge a 0.107 mm sheet occupies roughly 0.18 pixel in the 1,664 px room. A local lift of several millimetres can span several pixels. Thickening every sheet would change the mass of the volume.

[Wolf, Cornillère and Sorkine-Hornung](https://igl.ethz.ch/projects/book-simulation/) describe how curved sheets and the remaining book block can be treated separately. [Papas, de Mesa and Jensen](https://escholarship.org/uc/item/2mw373wg) model the reflection and transmission of thin paper. These are references for the tests. This project uses its own procedural construction and shaders.

### Star Glass

The first clear-centred design suppressed duplicate images of the two stars. Its front surface at normal incidence mixed 0.9 percent glass into a transparent branch and then blended in 0.6 percent silver reflection. This assigns approximately 98.5 percent of the shader weight to straight-through transparency. Those weights describe the node graph. Measured light transmission is a separate quantity. The [earlier shoulder](../inventory/proofs/glass-shoulder.png) shows why the surface could look flat despite the cut rim.

Check the same chart through an actual wall with an air cavity. Follow the reflected light at grazing angles and the shift of the star positions through the shoulder. A readably clear centre must coexist with optical depth. [Physically Based Rendering, chapter 9](https://pbr-book.org/4ed/Reflection_Models/Specular_Reflection_and_Transmission) explains refraction at a material boundary.

### Reading lamp

The [recessed pivot](../inventory/proofs/lamp-pivot.png) solved one detail. It left the curved arm, the rolled shade and the broad highlight on the brass to assess. An eight-sided bend can have a rough silhouette even when a dial carries many thousands of triangles. Follow the highlight around the shade and neck with the blue trim, light and framing held fixed.

[Microfacet roughness](https://pbr-book.org/4ed/Reflection_Models/Roughness_Using_Microfacet_Theory) can vary by direction. A turned surface needs an orientation that follows the tooling. Distinguish a reflection that changes with orientation from a painted streak. Check the lit enamel and unlit brass at the same hour.
