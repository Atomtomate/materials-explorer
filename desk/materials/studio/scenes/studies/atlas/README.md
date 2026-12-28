# The open atlas

[Open the offline comparison](index.html) · [Object table](../../inventory/index.html) · [First light](spread.webp) · [Night watch](lamp.webp) · [Full ribbon](whole.webp) · [Foot of the book](sewn.webp) · [Original camera](room.webp) · [Edges](index.html?view=edges) · [42× fibre check](index.html?view=ends)

This is the stand-alone replacement for **04 · Atlas** in the Star Glass observatory. Nothing here registers a new object, changes another component or replaces a room frame. Open `index.html` directly from disk. Select a comparison, drag the divider or use the arrow keys, and open either image at full size. The lower editor saves the exact eight fields for a local build. Its address retains custom values and the selected comparison and detail. Try the [shoulder](index.html?view=shoulder) and [fibres](index.html?view=fibres). The comparisons use native proofs of saved designs. A new combination needs a render.

**Practical clue** · Look along the spine. The folded paper should rise away from the leather, with the opening closing at two separate joints. In the room, look for a thin leaf crossing another and a tapered shadow.

[Illustrated progress](progress.html) · [Agent guide](AGENT-GUIDE.md) · [Investigation and failed passes](INVESTIGATION.md) · [Reference comparison](REFERENCES.md)

## Fit into the room

Run from `desk/materials/studio` in the standalone checkout. In the host's **existing** Atlas section call the following in place of `reading.atlas(m)`. The section and camera stay with the host.

~~~python
from scenes.studies.atlas import study
root = study.build(m)
# Alternatively, in a fresh scene:
# root = study.build(m, {"plate": "transit", "gatherings": 20})
~~~

`m` is the output of `scenes.trial.workshop.materials()`. The builder uses shared gold and the muted thread accent without altering either. All leather, silk and paper surfaces are local. It never writes to host shaders. Its local paper images are generated and packed in memory. The returned empty has `componentId = nocturne.atlas@1` and a JSON `settings` property. Each direct child has a stable `partId` and `slotId`. Use these properties for replay. The desk audit also relies on the literal names **Left board** and **Right board**.

The empty sits at `reading.BOOK`, (240, 0, 14) mm, rotated 10° about +Y. Local +X is right, +Y up, +Z towards the reader. Each board measures 167 × 9 × 302 mm along XYZ, with its centre at (±100.5, 4.5, 0) mm. I shortened the boards at the inside edges to make room for a flexible 34 mm spine. The board footprints and desk contacts retain their outer positions. The turned leather projects about 0.117 mm past each end of the boards. The open sheets span ±174 mm in X and ±143 mm in Z. Widths for UV registration are measured independently along each curved row. The open sheets share the fold, while the fore edges and lifted corners have their own trim. The tip hangs about 137 mm below the desk. It drops closer to the frieze because the tabletop turns at 9°, one degree less than the book.

## Settings and saved examples

`study.DEFAULTS` is a flat JSON-compatible dict. `study.resolve(patch)` makes a complete copy. Unknown fields, unsupported values, floats in place of integers, booleans and non-object patches fail before any geometry is created. Calling with no patch or with Python `None` selects defaults.

| Field | Default | Other value | What moves or changes |
| --- | --- | --- | --- |
| plate | meridian | transit | Contents of the two ink maps, including captions |
| detail | engraved | survey | Graticule, small ticks, hatching, stipple and inside corner rules |
| gatherings | 12 | 20 | Two edge meshes, retaining the sheet and board dimensions |
| tooling | gilt | single | Two foil meshes, reduced to one pressed rule per board, keeping the narrow crest of the leather turn-in |
| paper | ivory | oat | The rag stock under the ink and on the cut |
| cover | oxblood | indigo | Cover leather including spine and caps |
| ribbon | corded | plain | Gold binding threads and woven compass motif on the same silk mesh |
| route | tucked | exposed | 11.6 mm deep cobalt silk beneath a folded guard, or 16 mm brighter silk on top of the gutter. Only the tucked design has a paper guard |

| Saved design | Exact override to apply to defaults | Native proof |
| --- | --- | --- |
| Lantern | `{}` | [Plates XII–XIII](spread.webp) |
| Transit | `{"plate":"transit"}` | [Plates XIV–XV](transit.webp) |
| Fine sections | `{"gatherings":20}` | [Compare twenty](fine.webp) with [twelve](sewn.webp) |
| Indigo | `{"paper":"oat","cover":"indigo","ribbon":"plain"}` | [Combined finishes](indigo.webp) |
| Open marker | `{"route":"exposed"}` | [Full blue band](exposed.webp) against [tucked marker](room.webp) |

The northern projection uses a 60 mm radius from the pole to +30°. The two A/B positions are computed from the same polar coordinates that draw the stars. Right ascension increases to the left from the top. The Lantern redraws the original twelve-star figure. Twin Transit borrows the observatory mechanism's 26 intervals and accent on every fifth minute. The facing plates project an original pair of spiral arms into inclinations of 44° and 68°. This is a fictional catalogue for the room. No real-world observations are implied. The only type used on the paper is the repository's [Cinzel](../../../../../../assets/games/wow/fonts/Cinzel.ttf), under its [SIL Open Font License](../../../../../../assets/games/wow/fonts/OFL-Cinzel.txt).

## Process and reference standard

1. **Baseline.** I inspected the [06:15 frame](../../frames/0615-off.webp) and rendered the [original spread](original.webp) from above. Its diagram is clear across the room. At close range the rule and star meshes cast separate shadows, the notes are short strokes, and the marker disappears under a leaf. The first geometry audit counted 32 overlapping bookmark polygon pairs.
2. **Print and binding.** The first engraving put both plates in the paper shader. Each row follows the measured length of the sheet. No text, grid, spiral or star stands above the leaf. The new block has one continuous stepped cut from head to fore edge to foot. A curved leather cap cradles a two-colour wound cord. The first paper and ribbon fit passed, but the [initial room proof](first-pass.webp) lost the horizontal links, and the pale stack read as evenly spaced stripes.
3. **Engraving pass.** The spiral changed from an open sweep into nested logarithmic arms with broken cuts, hatching and an unprinted centre star. The compass numerals moved clear of the rings. Dedicated random streams let the survey edition omit detail while retaining the main strokes. The margin test reserves 18 mm at the fold and at least 8 mm at the other three edges.
4. **First room correction.** I widened the links from 1.25 to 1.98 mm, broadened the star cores and set the headings in a heavier Cinzel. The 960 px combined pilot still showed pale, slab-like page edges and a marker starting midway down a leaf. [This earlier binding](early-binding.webp) shows why. A quarter of every section height was a dark seam, the paper texture disappeared at desk distance, and the strip had no attachment at the head. I archived this checkpoint locally before rebuilding it.
5. **Material and construction study.** The next cut divided both halves into 120 leaves. In a first close test several air gaps appeared as flat patches. I redistributed the lift across the upper leaves and cut a tapered recess under the section edges. The stack now combines a thin cut, an uneven return and a larger opening at each section. The shoulders differ, exposed corners rise slightly and the paper bends across the free edge. A continuous 16 mm ribbon curls around the headcap and follows the right-hand inner margin. Woven herringbone, directional reflection, raised cords and a bar tack replace the smooth strip. The blue strip now crosses the book from head to foot.
6. **Illustrated edition.** The Lantern gains a shaded copper lantern beneath its star figure. The Transit plate uses an armillary and a divided meridian. A comet, ringed world, Moon and Sun flank the engravings, with rolled captions beneath. The red A and B marks still refer to positions on the grid. The small copper vignettes are secondary at room scale. A larger spiral and a second engraved figure, the observing dome, keep the other half of the spread legible from the room.
7. **Guard and spine.** I took the full-width blue line out of the fold. A folded and stepped paper guard covers the new narrower marker for most of its length. The lower edge of the opening eases away from each selvage. The leather turns back into a recessed shoulder under the headband. The [first guard](guard.webp) exposed an awkwardly sharp valley over the cord. I rounded the hinge on the last 25 mm and added a [turned corner](block.webp). It still read as a solid object when seen from the desk.
8. **Separate sheets.** The next [room proof](sprung.webp) replaced the continuous wall. I gave each side 114 individually trimmed, compressed sheets and six more relaxed leaves. Each has an independent outline and a physical cut. A bent left edge and a curling right tip expose paler paper beneath. This made loose leaves visible, but the long dark bands also made them look suspended.
9. **Contact and transmitted light.** I narrowed the open spans and let a second tip turn beneath the first. I matched the top and bottom face diagonals after the fit check caught one inverted pair at the foot of the fold. The printed leaf now has a thin visible rim and one optically two-sided face. A second opaque underlay would have stopped the transmitted light. Compare the [current room proof](room.webp) with the earlier ones above.
10. **The hinge at 78 mm.** In the [earlier macro](hinge-before.webp) the cap terminated in square ledges and plain clipped thread ends. The same dark polygon repeated across the leather like scales. The marker also showed a wave of pink lines where the warp compressed at a glancing angle. I tapered the inset, turned both leather ends back, wound the cord along its own tangent and fitted separate twisted filaments and loose ends to the marker. At the tightest angles I attenuated the regular shader detail and softened its highlights. The more even drape and closer spacing of the loose sheets lessen dark gaps above the cord.
11. **The cut at 65 mm.** I looked at [the lifted chart against the stack](lip-before.webp). It explained the page structure but the exposed edge formed an almost continuous, smooth line. A broken fore edge, small local changes in the trim and short torn ends in the actual paper lip carry detail below the width of the plate line. These are visible in a close view and deliberately quiet in the whole room.
12. **The centre joint.** At the next pass, [the cap](turned.webp) looked like it had two suspended hooks. I rolled the leather in under the shoulders. The two sides of the lower block also formed matching rows of pointed Vs. Each now has its own radius and the folds step back by different amounts. A monotone deformation keeps their order through the joint. The [resulting central post](joint-before.webp) still failed to describe a book joint.
13. **Reference photographs.** I compared the opened volume with [West Dean’s restoration, figures 4, 6 and 20](https://www.westdean.ac.uk/blog/balancing-the-book-conservation-decisions-for-a-17th-century-binding-1). The sewn text block lifts away from the covering. In [the first hollow](deep.webp) the opening looked too tall and the blue lining competed with the ribbon. The [wider joint](shoulder.webp) sets the curved endband on the raised folds. I moved the marker from the leather cap to the underside of the spine lining, at the end opposite the reader. A short bend initially doubled back into itself. I delayed the lateral turn until the silk had cleared the winding.
14. **Attachment and grain.** The [wider opening](shoulder.webp) exposed an abrupt end on the applied leather roll and an estimated 0.98 mm gap in the turn behind it. I rebuilt the joint from the same contour as the board, fitted the turn-in and tapered the gilt into the shoulder. After two failed folds, all eight panel boundaries match. See the [joint record](INVESTIGATION.md#how-does-leather-attach-to-a-board-at-a-flexible-joint) and [oblique shoulder](joint.webp).
15. **Separate lining check.** The [first oblique shoulder view](lining-before.webp) revealed a streak of leather showing through the lining by 0.048 mm. I shaped the lining to the bevel and checked its exposed face above both shoulders. See the [corrected turn-in](squared.webp).
16. **The ends of the gilt lines.** The covering had no holes, yet [N](squared.webp) still showed a rectangular dark patch. The normals at the groove endpoints differed by 26.566° at the left shoulder. The [first repair](trial-return.webp) looked smoother but its flat landings folded over. The [accepted return](joint.webp) keeps those landings in order, eases out the pressed groove and stretches the grain as the leather thins. The [new orientation check](check_joint.py) covers 1,791 flat triangles and all eight ends of the two rules. The maximum measured angle between normals at those eight points is below 0.1°.
17. **The smallest torn ends.** The [first thin edge](cut-before.webp) and [N edge](splinters.webp) still had conspicuous bright spikes at high magnification. Shortening just the longer bundles, tapering their tips and varying the break left a few fine clusters on [the P edge](fibre.webp). The roots stayed fixed.
18. **Settle the stack.** At the [registered 18× gate](corner-p.webp) the lifted tips in P all ended together. I rounded and staggered the right corners, then lowered the supporting leaves. The first low position gave 22 crossings. Redistributing air under the lowest sheet resolved them. [Q](corner-q.webp) showed the two openings, but its outer rule narrowed sharply and the second overlap almost vanished at desk distance. [R](corner-r.webp) limits the change in longitudinal sampling to the outer 10 mm. The final corner rises about 3.15 mm above Q. Compare all three in the [room trial](index.html#turn) and see [the detailed test](INVESTIGATION.md#which-leaves-should-touch-at-18).
19. **The lower block.** In [R](evidence/edge-r-18-0615-off.webp) two groups of sheets projected like broad shelves. [S](evidence/edge-s-18-0615-off.webp) over-smoothed the stack. [T](evidence/edge-t-18-0615-off.webp) reduced the offset shared across a whole gathering before blending adjacent cuts. The median shift from one lower corner to the next fell from 0.499 to 0.218 mm while each leaf kept a distinct outline.
20. **Short paper fibres.** At [42× in first light](evidence/edge-t-cut-0615-off.webp) the T fringe showed several white teeth. The selected [U cut](evidence/edge-u-cut-0615-off.webp) narrows and bends those ends back into the paper. The sheet geometry remains identical to T. See the [failure and correction](INVESTIGATION.md#what-survives-a-closer-look-at-a-fibre) and [full 19-image record](evidence/edge-measures.json).
21. **Instrument comparison.** The [wrist instrument](../../../../../../output/nocturne/Wrist-instrument.webp) carries its hand and stops across a large change in scale. In the atlas the linked stars, coil and cobalt marker play that role. The [station lens](../../../../../../output/nocturne/Station-lens.webp) rewards a close look at knurling, fastener slots and seated glass. Here the corresponding details are the thread changes in the headband, narrow pressed rolls, small stamped stars at the foot and keyed margins around the chart. The low room view foreshortens the type much more strongly than the instrument views. Use the higher view to read positions.

## What makes the sheet look like paper

The [Folger Shakespeare Library](https://www.folger.edu/blogs/collation/the-mystery-of-gridded-paper/) and [National Gallery of Victoria](https://www.ngv.vic.gov.au/essay/the-paper-trail-a-study-of-watermarks-in-the-national-gallery-of-victorias-collection-of-albrecht-durer-prints/) describe how the mould leaves thin areas and felt leaves a fine texture. These marks show most clearly in transmitted light, so I kept the wire pattern faint. [rag.py](rag.py) combines broad variations in pulp density, smaller fibre clumps, scattered inclusions and a little colour at exposed edges. It uses approximately 1 mm [laid lines](https://www.ioba.org/laid-paper) and 25 mm [chain spacing](https://cool.culturalheritage.org/don/dt/dt1985.html). The browner margin is widest where a reader turns the page. A shallow uninked shoulder outside the rules suggests the [intaglio plate mark](https://www.metmuseum.org/perspectives/materials-and-techniques-printmaking-etching).

The four channels of the generated non-colour map control the stock, ageing, relief and scattering weight. The last channel is data. It does not make the sheet transparent. A separate packed sRGB impression multiplies the stock on the same UV grid. I used [thin-wall shading](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/principled.html) with small scattering weight in the bare sheet, a rough diffuse response and restrained grazing sheen. These are artistic choices informed by [measurements of paper appearance](https://graphics.ucsd.edu/~henrik/papers/paper_appearance.pdf). They are not measurements of a historical volume. The distinction between wire lines and the neighbouring areas of denser pulp follows [Yale’s paper examination guide, figure 7](https://stitah.yale.edu/sites/default/files/tyne-examination_and_imaging-works-on-paper-2014-text-1.pdf#page=4). The model uses [Cycles Thin Wall](https://developer.blender.org/docs/release_notes/5.2/rendering/#thin-wall). Local scattering falls towards zero in dense ink. The air above a sheet and the amount that passes through it are separate effects.

For the layers, I consulted [Wolf and colleagues at ETH Zürich](https://igl.ethz.ch/projects/book-simulation/) and [Sergius Leichenko’s antique volume](https://80.lv/articles/how-to-model-texture-antique-leather-bound-book). Their work informed the split between packed pages and lifted sheets, the fan of flatter lower leaves and the small changes in trim and stock between sections. Here every page has geometry. Only the two exposed sheets carry ink. There is no interactive page simulation or claim of exact inextensibility.

I checked the upper rim against [seventeenth-century sheet measurements](https://www.nature.com/articles/s40494-021-00507-2). Most blank-edge measurements in that collection lie between 0.1 and 0.2 mm. At the exposed right tip the U cut measures 0.104 mm vertically and about 0.101 mm normal to the surface. Some neighbouring samples are thinner. This compares a modelled edge with historical papers. It cannot determine the physical stock of the fictional volume.

The silk is procedural, with UVs following the full path and a constant repeat across each width. Its two alternating thread directions, crown highlights and mirrored turns of the selvage draw on [Sadeghi and colleagues’ measured cloth model](https://sadeghi.com/A-Practical-Microcylinder-Appearance-Model-for-Cloth-Rendering/). The shader is a procedural approximation. The folded head represents a glued turn with a woven tack. No adhesive layer is simulated.

### Native camera targets

The measures below are in millimetres. Transform each target and the eye offset by `workshop.tilt(10)`, add `reading.BOOK` to the target, then add the rotated offset to get the camera position. [render.py](render.py) builds the upright film gate from that direction and the local right vector. The field width is measured at the target plane.

| View | Local target | Eye offset | Field width | Purpose |
| --- | --- | --- | ---: | --- |
| [Whole](whole.webp) | 0, −21, 64 | −143, 412, 799 | 510 | Both boards, marker and notch |
| [Spread](spread.webp) | 0, 25, 4 | −58, 796, 422 | 452 | Read lettering and coordinates |
| [Foot](sewn.webp) | −53, 17, 137 | −72, 81, 264 | 213 | Section spacing and contact |
| [Hinge](hinge.webp) | 10, 14, 151 | −22, 23, 142 | 78 | Winding, grain, silk and tooling |
| [Lip](lip.webp) | −125, 23, 141 | −18, 30, 129 | 65 | Thin sheet against the stack |
| [Tips](tips.webp) | 155, 28, 138 | 68, 34, 128 | 56.5 | Independent turn of the second leaf |
| [Shoulder](joint.webp) | −18, 6, 148 | 34, 24, 75 | 33 | Continuity at left board and leather attachment |
| [Head](head.webp) | 1, 16, −142 | −28, 12, −136 | 65 | Ribbon turning over the headband |
| [Fibres](fibre.webp) | −121, 35.28, 142.8 | 7.6, 22, 32 | 13.6 | Exposed torn ends on the star chart |

For a second camera using the unmodified room axes, the corresponding targets for the **hinge**, **lip** and **tips** are approximately (276.07, 14, 160.97), (141.38, 23, 174.56) and (416.61, 28, 122.99) mm respectively.

## Measured evidence

The [saved fit measurements](measurements.json) cover the U default, twenty gatherings, the wider exposed marker and both changes together. The [R results](evidence/fit-r.json) remain available for comparison. The following numbers describe the default unless stated otherwise.

- The arch spans 36 mm. From the centre of the inner lining to the underside of the raised back there is 14.36 mm of clear height. Twenty-five longitudinal rays through the hollow pass end to end. The [cover audit](check_joint.py) joins the five evaluated leather pieces at identical coordinates in a temporary copy. Its 928 boundary edges pair exactly with no split seams or detected intersections. Foil, thread, adhesive and paper are outside this five-piece test. A second check across both shoulders found a minimum of 0.78013 mm from the leather to the visible surface of the lining at 1,232 positions.
- The default envelope including the marker extends from (−184, −136.9863, −151.1169) to (184, 46.027, 203.9847) mm. The volume without the marker, guard and foil relief measures 368 × 46.027 × 302.2338 mm. The open marker reaches Z = 204.8933 mm. The gold impression rises 0.1 mm above the front of the board.
- The original ribbon intersected `Sheet.001` 11 times, `Gathering.023` twice, `Deckle.002` five times and `Rules.001` 14 times, counted by evaluated polygon pair. The revised 37,882-vertex ribbon has zero open edges, zero self-intersections and zero overlaps against the binding, both sheets and the desk. Of its first 940 vertices, 450 are within 0.1 mm of the underside of the spine lining. Minimum sampled distances are 0.027731 mm to that lining, 0.019946 mm to the paper and 0.019983 mm to the walnut. These tiny offsets keep contact shadows without coplanar faces. On the tucked route, the nearest measured gap from the marker to the guard is 0.0531 mm. Its 515 raised thread turns and loose ends all have roots within 0.009 mm of the strip. Only the marker itself continues down over the edge of the desk.
- The two printed leaves have 1,282 and 1,279 exposed fibre bundles respectively. The tests verify that each one meets its cut, clears the printed surface and misses the underlying sheets. The tests check each packet against itself, its neighbour and the exposed plate. The uppermost rim shares 634 vertices per side with the sheet. All 175 positions across the near edge are measured independently, retaining the actual closed and lifted sections. Along the foot, the sampled gap under the top sheet varies from 0.003 to 4.298 mm on the left and from 0.037 to 7.544 mm on the right. The rim of the top leaf is counted as part of the sheet, separate from the opposing paper surfaces underneath it.
- All 52 lowest vertices per board ray-hit the walnut within 0.0000002 mm. No rigid book part extends below the walnut plane. Conservative separation from the loupe, cup and lamp is at least 15.1397, 25.5114 and 57.4755 mm respectively, using evaluated bounding intervals in book coordinates. The host's pre-existing **Rubbed wax** decoration protrudes above its wood and intersects the flat underside in 94 left and 90 right polygon pairs. It is measured separately and left untouched.
- The two printed leaves meet exactly at all 144 fold vertices. Across the two leaves, the bent print rows span 180.52–186.40 mm of paper. All 199,056 UV corners agree with the independently accumulated arclength parameter within 0.000000417 in normalized units. The visible base colour and shallow impression read the same packed image through these UVs.
- All 256 settings combinations resolve. The tests reject 14 bad inputs, compare eight independent image outputs across repetitions and rebuild the eight one-control edits plus the default replay. Geometry, connectivity, per-face slots, paper tints and UVs change only for section spacing, tooling or the route of the marker. The tests compare host shader inputs and links before and after the build.

## Controlled comparisons

I used Studio’s `catalog` task search, then checked specific Concepts by ID. The relevant records were `textures`, `shadows`, `hierarchy`, `noise`, `height`, `wear`, `contact`, `occlusion` and `roughness`. The [initial image](first-pass.webp), [first binding](early-binding.webp), [original spread](original.webp) and the earlier 960 px pilot are historical context only. Source sizes, samples or designs differ. In particular, the preliminary 55 / 113 figure came from different render profiles and is superseded by this matched check.

**Star shapes and stroke width · `hierarchy`.** The [control](control.webp) and [final](room.webp) use the identical fixed camera, 06:15 lamp off, seed 23, +1 EV, Cycles CUDA, 12 samples, AgX Medium High Contrast, optical bloom and 832 × 335 px output. Both use the U binding. Only the left principal star shapes and their links change. Both use the same copper lantern, rubrication, other markings, paper and mesh. [readings.py](readings.py) projects all twelve stars, downsamples the whole crop using Lanczos and compares the darkest local sample against the 85th percentile of the surrounding patch. The untouched right-hand test patch differed by 0.687 eight-bit levels on average after rendering and WebP encoding.

| Crop width | Earlier weight, median | Final weight, median | Final weight, minimum | Positions with more separation |
| --- | ---: | ---: | ---: | ---: |
| 560 px | 100.0 | 130.6 | 91.4 | 12 / 12 |
| 360 px | 85.9 | 113.9 | 82.2 | 12 / 12 |
| 240 px | 64.4 | 88.9 | 54.7 | 12 / 12 |

These are local differences in display brightness on a 0–255 scale. At 240 px the stronger links form a small angular figure, the spiral is a dark curved mark and the ribbon remains distinct. I cannot resolve all twelve points individually, the lantern engraving, headings or coordinates there. The larger room crops show more of the points, but the high-angle view is still needed for reading. The offline page shows actual CSS widths. Browser scaling can differ from the scripted reductions.

**Reading under two lights.** At [06:15](spread.webp) the linked stars and blue lettering stand out against pale paper. The high-angle view resolves the lantern hatching, the A and B coordinates and the notes beside the dome. In the [22:30 view](lamp.webp) the right-hand plate stays bright and the left title is darker. I could read both sets of notes in the native 1,504 px renders. In the title windows, the difference between the second and ninetieth percentiles measured 169.8 and 155.4 by day, 136.7 and 160.0 by night. The right-hand notes window measured 170.0 and 146.6. These are descriptive display levels, with the windows defined by [readings.py](readings.py). They do not measure text comprehension.

**Tessellation · `height`, `shadows`.** The [sparse](coarse.webp) and [fine](lift.webp) corner studies use the same unprinted matte finish, 16 samples, 06:15 window light, 816 px gate, 128 mm span and seed 23. All 240 leaves stay in both. The sparse grid retains the dense seam at the marker. It skips three of every four intermediate samples on the upper free edge and uses a coarser inner grid on the 114 compressed pages. Tints and cut offsets are seeded on the same lattice. Both omit the separate fibre and selvage ends. Both use the U corner. The nominal grid pitches of 4 and 1 mm get closer near the terminal radius. The whole book went from 1,091,768 to 2,995,172 triangles in this pair. The denser cut reduces projected RMS error on the lifted rim from 0.7107 to 0.0799 px and peak error from 2.1754 to 0.3008 px. Mean absolute change within 2.5 px of that curve is 14.29 display levels. The denser edge turns more gently at the small hollow to the left of the tip. Both tests clearly show the tapered shadows. The visible separation came from the individual sheets. The U default with the short ends counts 3,078,120 triangles. The [earlier grid trial](INVESTIGATION.md#does-additional-geometry-help) used a different corner.

**Contact and fibres · `contact`, `shadows`, `textures`.** See [R through U](INVESTIGATION.md#how-should-neighbouring-sheet-edges-meet) in both lights. The plate grid, ink and evaluated triangle counts remain fixed. Reducing the whole-section offset before blending the cuts gave a less regular lower profile. At the final tip, the cut projects to about 2.07 px at 18× and 0.12 px at the desk. In the closer T/U pair only the shape and tone of the short fibres change. In a 4,500-pixel strip below the lip, bright outliers above the local shadow fell from 55 to one. See the [measurement definition](INVESTIGATION.md#what-survives-a-closer-look-at-a-fibre), [original R/T records](evidence/edge-trials.json) and [19-image manifest](evidence/edge-measures.json). The selected U construction is in [leaves.py](leaves.py) and [fringe.py](fringe.py).

**Sheet response · `textures`, `wear`, `roughness`.** On the N binding, the [prior stock](previous.webp) and [revised stock](stock.webp) keep the printed image, registration, geometry, camera and light fixed. The new response halves the broad colour clouds, reduces the dark margin, adds a broken 7 × 17 mm surface ripple and uses the mould pattern to modulate light scattering. [Opaque control](opaque.webp) sets only the exposed sheet’s Thin Wall subsurface weight to zero. This last pair isolates a single change. All three use a 151 mm gate, 864 px and 16 samples.

The deeper spots at the bottom of the earlier sheet become less conspicuous. The mean absolute change across the full image was 2.68 display levels for the stock revision and 2.35 for scattering alone. For the latter, the lit margin gets a little darker and the shadow under the lip gets a little lighter. This effect is subtle. The gaps were already visible under matte light.

| Region in the 864 × 593 px gate | Earlier stock | Current stock, scattering off | Current stock |
| --- | ---: | ---: | ---: |
| Clear margin, X 410–489, Y 400–409 | 204.92 | 211.07 | 208.15 |
| Paper in shadow, X 410–489, Y 433–442 | 190.55 | 190.62 | 192.30 |
| Loupe, X 0–39, Y 125–203 | 104.72 | 104.77 | 104.79 |

These are mean display levels, with coordinates starting at zero at upper left. To repeat, use the saved WebPs and `gray` from [readings.py](readings.py). For example, `gray(Image.open(HERE/'stock.webp'))[433:443,410:490].mean()` gives the shadow reading. The 16-sample denoised images do not estimate small physical changes in reflectance.

**Binding leather · `roughness`, `wear`.** An [early attempt](scale-grain.webp) put regular dark cells across the entire cover. A [smoother surface](joint-before.webp) suppressed those shapes but lost intermediate grain. The current [smooth control](hide.webp) and [revised calf](hinge.webp) use the 78 mm gate, 960 px width, 14 samples and the same fitted construction. Only the leather changes. The procedural skin borrows the 0.67 mm scale and oxblood dye from [Studio stock](../../../library/materials/manifest.json), with pressure-sensitive grain, transverse folds, pores and narrow rubbed areas around the shoulders. See the local [Met binding comparison](../../../other-checks.md), [a binder’s smooth calf](https://www.hewit.com/products/bookcalf) and [microscopy of leather](https://journals.uc.edu/index.php/JALCA/article/view/3699). These are art-directed approximations. The same turn reads in the smooth control. The [earlier oblique view](squared.webp) showed the flat patch at the ends of the gilt. In the [final version](joint.webp), fine cracks remain on the broad board while the reflection flows over a more polished bend.

**Fold spacing · `noise`, `height` and `occlusion`.** Compare [twelve sections](sewn.webp) and [twenty sections](fine.webp). The only changed field is `gatherings`. Both sides have 120 thin edges. Recesses occur after ten or six leaves. The shadows are produced by the profile itself. The old continuous dark seam has been removed. See the 175-point section checks above.

**Attachment · `contact`.** The ribbon starts under the spine lining, turns behind the far endband, clears the raised inlay and touches down on the flat wood at the roll. Evaluate the contact measurements together with the [uncropped image](whole.webp). The [indigo example](indigo.webp) deliberately combines three finish changes and does not isolate a single finish.

## Local reproduction

The measured environment uses the installed Python with Pillow, NumPy and Blender 5.2.6 LTS, the Studio stock maps already in `.work`, and Node for the trial's own mood resolver. The following PowerShell runs from standalone Studio. Use a Python environment with the installed Blender module on its search path. Scratch stays local.

~~~powershell
$python = (Get-Command python).Source
$env:PYTHONPATH = "$((Get-Location).Path);$env:PYTHONPATH"
$env:PYTHONIOENCODING = 'utf-8'
$env:OPENBLAS_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '2'
New-Item -ItemType Directory -Force .work/study-atlas | Out-Null
$env:TEMP = $env:TMP = (Resolve-Path .work/study-atlas).Path
$env:BLENDER_USER_RESOURCES = Join-Path $env:TEMP 'user'
& $python -B -m scenes.studies.atlas.check
& $python -B -m scenes.studies.atlas.check_joint
& $python -B -m scenes.studies.atlas.fit
& $python -B -m scenes.studies.atlas.fit --settings '{"gatherings":20}'
& $python -B -m scenes.studies.atlas.fit --settings '{"route":"exposed"}'
& $python -B -m scenes.studies.atlas.fit --settings '{"gatherings":20,"route":"exposed"}'
& $python -B -m scenes.studies.atlas.readings
node --test scenes/studies/atlas/catalog-check.cjs scenes/studies/atlas/evidence-check.cjs
node scenes/studies/atlas/browser.cjs
~~~

[render.py](render.py) writes PNG and WebP to `.work/study-atlas/`. Supply a saved file with `--file path/to/atlas.json` or pass a partial object with `--settings`. The study proofs use seed 23, the room’s AgX look, +1 EV and its optical bloom. A fresh process builds the full room and exchanges only its in-memory Atlas collection. The `--desk` detail views isolate the original writing table, optics, cup, lamp and room rig, omitting distant furnishings. They can differ in bounced light. Controlled pairs use matched cameras and render conditions. Historical checkpoints illustrate earlier ideas.

The current U room, fine-line control, exposed marker, uncropped book, daylight and lamp spreads, Transit, right tip and geometry pair use queued CUDA with 192 px tiles and three host threads. The [ten refreshed views](evidence/u-views.json) record their settings, render arguments and image hashes. The [evidence check](evidence-check.cjs) verifies those files and both earlier sets of comparisons, including camera and exposure equality within each R–U group. U retains R’s lifted printed face. It adjusts the near right stack, rim and fibre ends. The left lip, binding views, endband, leather and fibre studies retain their P CPU trials, which show the unchanged regions. The three paper comparisons retain the N cover and cut. Repeating those commands now includes the newer corner, stretched leather and shorter exposed fibre ends. The variation controls remain the same. See [process and export checks](INVESTIGATION.md#what-was-checked-in-the-saved-study).

Use the [shared device selector](../../../cycles_device.py). The launcher chooses an available backend and queues GPU work. Keep the same backend throughout a pair. The following PowerShell also reproduces the small tiles used on the 6 GB display card. It writes one temporary helper to the study’s scratch folder.

~~~powershell
@(
    'import bpy, runpy'
    '@bpy.app.handlers.persistent'
    'def budget(scene, *args):'
    '    scene.cycles.use_auto_tile = True'
    '    scene.cycles.tile_size = 192'
    'bpy.app.handlers.render_init.append(budget)'
    'runpy.run_module("scenes.studies.atlas.render", run_name="__main__")'
) | Set-Content -Encoding utf8 .work/study-atlas/tiler.py
~~~

~~~powershell
& $python -B -m cycles_device -m scenes.studies.atlas.render original --original --width 1152 --samples 8
& $python -B -m cycles_device .work/study-atlas/tiler.py room --view room --width 832 --samples 12 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render hinge --desk --view hinge --width 960 --samples 14 --threads 4
& $python -B -m cycles_device -m scenes.studies.atlas.render hide --desk --view hinge --width 960 --samples 14 --threads 3 --previous-hide
& $python -B -m cycles_device -m scenes.studies.atlas.render joint --desk --view joint --width 832 --samples 14 --threads 4
& $python -B -m cycles_device -m scenes.studies.atlas.render head --desk --view head --width 832 --samples 14 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render lip --desk --view lip --width 960 --samples 14 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render fibre --desk --view fibre --width 832 --samples 18 --threads 4
& $python -B -m cycles_device .work/study-atlas/tiler.py tips --desk --view tips --width 1656 --samples 16 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py lift --desk --view lift --matte --width 816 --samples 16 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py coarse --desk --view lift --matte --coarse --width 816 --samples 16 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render stock --desk --view paperlight --width 864 --samples 16 --threads 4
& $python -B -m cycles_device -m scenes.studies.atlas.render opaque --desk --view paperlight --width 864 --samples 16 --opaque --threads 4
& $python -B -m cycles_device -m scenes.studies.atlas.render previous --desk --view paperlight --width 864 --samples 16 --previous-stock --threads 4
& $python -B -m cycles_device .work/study-atlas/tiler.py control --view room --control --width 832 --samples 12 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py exposed --view room --settings '{"route":"exposed"}' --width 832 --samples 12 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py whole --view whole --width 1200 --samples 14 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py spread --width 1504 --samples 14 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py lamp --time 22:30 --width 1504 --samples 14 --threads 3
& $python -B -m cycles_device .work/study-atlas/tiler.py transit --settings '{"plate":"transit"}' --width 1504 --samples 14 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render sewn --desk --view binding --width 1024 --samples 16 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render fine --desk --view binding --settings '{"gatherings":20}' --width 1024 --samples 16 --threads 3
& $python -B -m cycles_device -m scenes.studies.atlas.render indigo --desk --view binding --settings '{"paper":"oat","cover":"indigo","ribbon":"plain"}' --width 1024 --samples 16 --threads 3
~~~

### Revisit the cut in a later room

The [edge record](evidence/edge-measures.json) holds the two desk gates, two 18× gates and the one tighter 42× gate at 06:15. Use the existing web viewer for the archived comparison. To test a future edit against the same composition, use the steps below with the current room and [inspection camera](../../edition/inspection/render.py). A later room can change the reflections and light. Compare the printed room identifiers and render a fresh baseline with the same surrounding objects before attributing a difference to the paper.

<details>
<summary>Prepare or render a current-edition crop without writing to the shared inspection folder</summary>

Save this example as `.work/study-atlas/replay-edge.py` in the same Studio environment as above. The 1× desk view uses a render border. The two closer gates narrow the film on the original camera and discard a compositor margin after the render. The 18× gate discards 32 px per side. The 42× gate discards 1,018 px on the left and right and 32 px above and below to respect Blender’s minimum sensor width. There is no resampling.

~~~python
"""Run from Studio, one current-edition exposure at a time."""
from pathlib import Path
from types import SimpleNamespace
import json
import sys
import bpy
import cycles_device
from scenes.edition.inspection import render as r
from scenes.trial import build

frame, scale = sys.argv[1:3]
factor = int(scale)
assert factor in (1, 18, 42) and frame in ('0615-off', '0000-on')
args = SimpleNamespace(threads=3, samples=12 if factor==1 else 28,
                       subject='atlas', frame=frame, factor=18)
job, _, _ = r.inputs(args)
data = Path('scenes/studies/atlas/evidence/edge-measures.json')
archive = json.loads(data.read_text(encoding='utf-8'))
ref = next(row for row in archive['images'] if row['variant']=='u'
           and row['frame']==frame and row['view']['factor']==factor)
print('Room in use',job['sourceSHA256'],'Archived room',ref['sharedJobSourceSHA256'])
with r.replacements(job['only'], build):
    sc, mat = build.prepare(job)
sc.render.threads = args.threads
sc.cycles.use_auto_tile = True
sc.cycles.tile_size = ref['tile']
build.lighting.build(mat, job)
bpy.context.view_layer.update()
rect = ref['view']['rect']
if factor==1:
    x,y,w,h = rect
    reg = sc.render
    reg.use_border = reg.use_crop_to_border = True
    reg.border_min_x,reg.border_max_x = (x+.1)/1664,(x+w+.1)/1664
    reg.border_min_y,reg.border_max_y = (936-y-h+.1)/936,(936-y+.1)/936
    fit = {'paddingLTRB':[0,0,0,0]}
else:
    fit = r.register(sc, ref['view'])
    assert fit['maxErrorPx'] < .004
bpy.context.view_layer.update()
assert sc.cycles.seed==ref['seed'] and sc.cycles.samples==ref['samples']
assert sc.view_settings.exposure==ref['exposure']
print('Gate',rect,'width',ref['width'],'height',ref['height'],'padding',fit['paddingLTRB'])
if '--check' not in sys.argv:
    out = Path('.work/study-atlas') / ('replay-'+frame+'-'+scale)
    raw = out.with_suffix('.raw.png')
    sc.render.filepath = str(raw.resolve())
    print('Device',cycles_device.configure(sc))
    assert 'FINISHED' in bpy.ops.render.render(write_still=True)
    report = dict(width=ref['width'],height=ref['height'],registration=fit)
    r.save_pixels(raw,out.with_suffix('.png'),report)
    print(out.with_suffix('.png'),report['pngSHA256'])
~~~

Check the 42× camera first, then render the desired views one at a time. Use the same backend throughout the set. Files named `replay-<frame>-<factor>.png` under `.work/study-atlas` are the unpadded results. Repeating a command replaces the local replay of that view. Preserve any baseline separately.

~~~powershell
& $python -B -u -m cycles_device .work/study-atlas/replay-edge.py 0615-off 42 --check
& $python -B -u -m cycles_device .work/study-atlas/replay-edge.py 0615-off 42
& $python -B -u -m cycles_device .work/study-atlas/replay-edge.py 0615-off 18
& $python -B -u -m cycles_device .work/study-atlas/replay-edge.py 0000-on 18
& $python -B -u -m cycles_device .work/study-atlas/replay-edge.py 0615-off 1
& $python -B -u -m cycles_device .work/study-atlas/replay-edge.py 0000-on 1
~~~

</details>

### Scope

The model represents one stationary opening. Some paper creases and dark seams remain pronounced in the raking view along the endband. The P, Q and R comparison shows how clearance was redistributed at the right corner alone. The following R, S, T and U trials check the lower overlaps and the exposed rim. The smallest strands cannot be distinguished at the desk. The leaves are individually shaped but cannot be turned. The cloth is a fitted static strip, with a designed free span and twist. The binding is not a flex or tension simulation. Board seating, neighbouring solids and ribbon clearance are checked explicitly. Intentional construction joins such as thread around cord and foil sunk into the cover are not a full mechanical interference audit. The higher spread uses 06:15 and 22:30. The separate assembled edge trials use 06:15 with the lamp off and midnight with it on. The fixed camera crops the free tail, so the complete marker has its own view. The shared register, renderer, other props and the 36-frame sequence remain outside this folder.
