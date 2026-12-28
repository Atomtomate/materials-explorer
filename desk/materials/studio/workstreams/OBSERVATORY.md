# The Star Glass · Object studies

[Room and light](../scenes/index.html) · [Object register](../scenes/inventory/index.html) · [Table](../scenes/inventory/README.md) · [Roadmap](../ROADMAP.md)

The observatory is a test of whether a designed object survives a change of light, distance and context. Keep the same frame and distinguish the quality of the original set from the evidence for a new design. The register gives the two independent judgements for each item. Importance concerns its role in the composition. Detail concerns how far the work has been verified.

## Refinement checkpoint · 28 December 2026

**The three designs are selected.** Stop iterating on them here. The table’s earlier visual scores still belong to Edition S. The judgements below are my assessment of the newer studies. Full room verification and installation are still open.

| Study | Latest judgement /10 | Keep | Visible limit |
| --- | ---: | --- | --- |
| [Star glass](#inside-the-glass) | 8 | Two different depths, stars in metal cups, the wire in front of a smaller light and the last fibre turned 15° inwards. | The fine links fade at phone width. Open the 2× view. |
| [Reading lamp](#lamp-head) | 8 | [Rounded, brushed brass](../scenes/studies/reading_lamp/examples/reflector/index.html#test=result&time=dawn&view=part&cut=50), a fitted lining and the guarded opal cover. The repeated bars came from the fluted profile. | The halo is weaker. The shelf lights still look brighter. Some red highlights clip at 18×. |
| [Atlas](../scenes/inventory/index.html#item=atlas) | 8 | Keep the two lifted sheets, the printed corner and the corded marker. | Several lines low in the stack are still very regular. |

[Assembly U](../scenes/edition/qa/MEASUREMENTS.md#edition-u--angled-end-fitting) passed two builds, contact, aim and picking checks. Keep this as the reference for the [single room pass](#next-objects). Its globe uses `orrery.terminal.study`, the lamp uses `reflector.study` with Dressed and the book uses the selected atlas study. Keep the lamp at 18, the inner opal at 0.56 and the light panel at 515000. The effect of disabling the indirect clamp is untested. No change to the rig is proposed.

The three registered 18× dawn controls for U passed on CUDA. Open the [silver scale](../scenes/studies/room_pass/evidence/star-glass-18.webp), [brass and opal](../scenes/studies/room_pass/evidence/reading-lamp-18.webp) and [corner of the atlas](../scenes/studies/room_pass/evidence/atlas-18.webp). The [records](../scenes/studies/room_pass/evidence/selected.json) include source, geometry, original pixels and delivery hashes. The maximum measured projection error was below 0.003 px. The earlier T run stopped after its eleven comparison images. For U, 36 standard room views and 15 other registered inspections remain to complete the release. Separate images in the surroundings pass do not count towards that cache.

To resume on the rendering workstation, open Studio’s `.work/observatory-supervision/terminal-edition/README.md`. Verify the existing seal and use the cache. Do not stage a second copy. Inspect the remaining combined room and close views before packing or changing any routes. Keep S and T as controls. The eight proposed routes are under `prepare-routing/` and the picker changes under `ownership/`. Complete S11 and I14 only after the selected room, inventory and guides agree.

## Current review

Read the [scored room](#room-review--28-december-2026) before the [latest decisions](../scenes/inventory/README.md#three-investigations). Each score belongs to the image it opens. The [current combined test](../scenes/edition/qa/MEASUREMENTS.md#edition-u--angled-end-fitting) uses the 15° fitting, the rounded brass lamp and the printed atlas. Its [control](../scenes/edition/qa/MEASUREMENTS.md#edition-t--combined-test) differs only at the end of the cool constellation. The six changed parts sit behind the glass. All 2,231 names carry over and the beam still reaches the pages at the three tested angles.

| Study | Candidate and reference | What remains to check |
| --- | --- | --- |
| [Star glass](#inside-the-glass) | [Two linked constellations](../scenes/inventory/index.html#item=star-glass&method=figures) with differently shaded stars and small points behind the curved path. | [Side views](../scenes/inventory/index.html#item=star-glass&method=depth) confirm that the lights sit at different depths. The [last point clears the reflection](../scenes/edition/qa/MEASUREMENTS.md#does-the-last-light-clear-the-window-reflection) at 390 px. At 2× and [6×](../scenes/inventory/index.html#item=star-glass&method=end-star) the end points remain distinct. The [midnight close-up](../scenes/studies/star_glass/examples/orrery/plates/terminal-0000-on-pair.webp) confirms the separation. |
| [Reading lamp](#lamp-head) | [Fuller brass shoulder](../scenes/inventory/index.html#item=reading-lamp&method=curve) and [guarded opal glass](../scenes/inventory/index.html#item=reading-lamp&method=glow). | The [polish](../scenes/inventory/index.html#item=reading-lamp&method=brass) passed [both 18× checks](../scenes/edition/qa/MEASUREMENTS.md#does-the-repeated-highlight-survive-before-denoising). [Both pages brighten](../scenes/edition/qa/MEASUREMENTS.md#is-the-reading-lamp-convincing-at-midnight). [More transmission](../scenes/studies/reading_lamp/examples/distribution/README.md) barely changes the halo. The [sideways source](../scenes/inventory/index.html#item=reading-lamp&method=distribution) flattens the glass. Retain the forward disk. |
| [Open atlas](../scenes/inventory/index.html#item=atlas) | Keep the [printed leaves and woven marker](../scenes/inventory/proofs/atlas-volume-2.webp) fixed. | Both charts are clear under power. At 18× the two shadows at the raised corner remain distinct. Keep the book fixed for the room pass. |

[Four viewing distances](#inspect-at-four-distances) · [Earlier room reviews](#combined-review--27-december-2026) · [Next objects](#next-objects)

## Work in parallel

| Work | Responsibility | Independence test |
| --- | --- | --- |
| [S9 · Mood](SCENES.md#work-queue) | The original single room and fixed camera. Resolve an authored time and a lamp control into the lighting. | Compare daylight, midnight and the same hour with just the lamp toggled. The camera, assembly digest, desk contact and framing stay fixed. |
| [S11 · Object register](../scenes/inventory/index.html) | Map the room to individual parts, assess importance and detail, document missing pieces and commission specific studies. | Each native object appears exactly once in the original parts list. Effects within a baked or procedural surface have their own clearly identified rows. |
| Star Glass | The armillary instrument and its interface with the cobalt press. Retain the luminous pair. | Test motion, rim separation, bearings, scales, finish and the visual route from the press to the glass. |
| Reading lamp | The complete lamp, its socket, articulation and light path. | Seat the bulb, verify the lining and neck, protect cup clearance and check light on the paper with the lamp on and off. |
| Atlas | The binding, open leaves, printed plate and ribbon. | Follow the page curvature with the ink, seat the boards, keep the ribbon clear of the printed leaves and check the artwork at reading scale. |
| Integration and review | Compare the three candidates with the original room and each other. Record revisions and decisions in the register. | Keep one source of truth for lighting. Run the combined design in the same camera. Reopen, compare and verify before accepting. |

The three object studies were chosen for their visual importance, the different construction problems they cover and the way they interact. The instrument is the focal mechanism. The lamp is both a prop and a source of light. The atlas is a useful surface on which to test that light. The [clock and gauge work](COMPONENTS.md) sets the quality reference for construction, material separation, repeatable controls and measurements.

## Which room is under review?

| Room | Question | Evidence |
| --- | --- | --- |
| Original | What did the 202 items look like before their individual studies? | [Reference inventory](../scenes/inventory/README.md) with 1,863 named objects and the original scores. |
| Revised | What happens when just the three assemblies change in that camera and light? | [Combined build](../scenes/edition/RENDERER.md), [physical checks](../scenes/edition/qa/MEASUREMENTS.md) and the [surface comparison](../scenes/edition/qa/SAMPLING.md). |
| Atelier | What appears in the separately arranged room and its painted prints? | [Pick a part](../scenes/inventory/index.html#item=star-glass&edition=atelier) or [read the 260 entries](../scenes/inventory/staged/TABLE.md). The [stage inventory](../scenes/inventory/staged/README.md) uses the packed model, including its own crystal, fitted props and versions of the lamp and book. |
| Observatory | Which surfaces are under the current painting in Mood? | [Pick a part](../scenes/inventory/index.html#item=star-glass&edition=observatory) or [read the 382 entries](../scenes/inventory/observatory/TABLE.md). The [capture notes](../scenes/inventory/observatory/README.md) identify the exact models and rig. |

Use the shared design IDs to follow a role from room to room. Take quantities, measurements, ownership and scores from the selected room. A new stage can add objects, remove a feature or combine several marks on a single carrier. The brush pass can move an apparent edge away from the underlying model. The same lighting command can be replayed across rooms, while a controlled lamp test compares two frames within one room at one hour.

## Review process

Follow [Building by object type](../scenes/studies/README.md). Leave one short visual check for the app, an agent guide for the construction order and an on-demand investigation with matched intermediate results. Save rejected trials alongside the decision while their settings and images are available. The [object query](../scenes/inventory/AGENTS-API.md) can return a single topic so a new session can resolve a particular question without reading the whole history.

1. **Establish the baseline.** Inspect the [original](../scenes/index.html), the [gauge build](../library/components/README.md), the [wrist instrument](../../../../output/nocturne/Wrist-instrument.webp) and the [station optic](../../../../output/nocturne/Station-lens.webp). Use measured contacts and real geometry. The amount of geometry alone cannot establish quality.
2. **Isolate one change.** Each study owns a module in `scenes/studies`, named controls with validated defaults, actual renders, a demonstration and tests. The original builders and all original mood frames remain available. Match the baseline anchors, orientation and units in millimetres.
3. **Prove the result.** Show an uncropped view, a useful close-up, the room under at least two lighting conditions and a small display comparison. Include dimensions, checks of the identified defects and evidence of refinement. Demonstrate that motion, content or light changes the intended part and leaves unrelated choices alone.
4. **Review independently.** Inspect the images, code and measurements. Send back unresolved visual, functional or repeatability issues with a specific comparison or failing check. Record the observed shortcoming, revision, retest and decision. The owner of a study cannot award their own final score.
5. **Integrate.** Verify that the approved versions work together, keep supports intact and respond correctly to the same light. Leave the starting score in the register, then update the verified score and link the accepted visual proof. A full grade for a study applies only to the reviewed scope.

## First inspection

The original desk supports passed their contact checks. The first mesh audit also identified matters to investigate. The blue meridian overlaps two armillary rings. The bulb has an apparent 16 mm gap to the socket, and the enamel lining and shade intersect. The bookmark cuts through the top sheet and a gathering. Intersecting polygon pairs flag a location for inspection. They do not measure penetration depth. Intentional surface contact should stay.

The camera and composition belong to the room. Individual studies can use a separate inspection camera to reveal the counterweight, narrow joints and ends of the ribbon outside that composition. **Mood** means exact authored time and lamp controls here. It can be replayed via JSON without any free-form interpretation.

## Visual review · 27 December 2026

The book and the globe received approximate visual ratings of 3/10. The particular render was unspecified. Record these ratings separately from geometry and verification. Evaluate new work against the room image at reading size and the instrument studies at full scale. Keep the whole-room crop fixed and compare both lights. A pass at macro scale cannot compensate for a washed-out chart or a globe that reads as a plain ball.

The [review table](../scenes/inventory/README.md#review-history) ties each investigation to five checks from the [Concepts library](../concepts/README.md). For the globe, look for a clear stellar hierarchy through the cut surfaces and rings. For the atlas, look for legible engraved figures, folded leaves, dimensional covers and a ribbon that rests on paper. For the lamp, judge the construction and the light it puts on that book. Follow the [agent example](../scenes/inventory/AGENTS-API.md#review-with-the-methods-library) to reproduce the method selection.

### Realism review

The three designs were reopened after feedback on mesh density and the physical appearance of the materials. Use the [controlled comparisons](../scenes/edition/REALISM.md) to separate profile accuracy, material response, path sampling and image resolution. Keep prior decisions visible. A fitted joint or a higher polygon count alone cannot promote a study.

### Paper and lighting checks

The book must read as paper at the size of the desk. In the first design passes the artwork and marker improved while the leaf block still resembled one solid object. The first 7/10 assessment of the fifth attempt was withdrawn. For the next pass, identify separate overlapping leaves and narrow, changing shadows at the fore-edge. Check that the top leaf lifts at the corner and folds toward the gutter. Change the light at the same camera. The shadows should track the shape. Inspect the sewing and guard from a second angle. A texture alone cannot establish this.

The fixed camera and measured light in the first Mood study give us a control. Check the same focal objects under any subsequent illustrative light treatment and retain the original measured comparison. The reading light, warm brass and glass should lead the eye. Check the shelves and chair for distracting brightness.

## Inspect at four distances

Start with the three items together in the full room. Can a viewer find both stars, follow the lamp to the atlas and read the book as open? Then use the same eye position and the same light at three closer distances. Keep the model unchanged between views. These views test a single asset at different sizes.

| Scale | What to judge | Star Glass | Lamp | Atlas |
| --- | --- | --- | --- | --- |
| 2× | Silhouette and proportions | Sweep of the nested rings | Reach of the arm above the paper | Weight of the open boards and curve at the spine |
| 6× | Construction and contact | Window reflection across the cut shoulders, rim and sliding index | Pivot, elbow and the junction with the shade | Overlap, thickness and cast shadows of free leaves |
| 18× | Surface and manufacturing traces | Inlaid scale, cut marks, recesses and polished lips | Rolled edge, fired enamel, gilding and turning direction | Broken fibres, contact shadows tapering into the stack, occasional lifted edges |

Use the [fixed film rectangles](../scenes/edition/inspection/targets.json) at 06:15 with the lamp off and midnight with it on. The second view checks whether the feature survives a different light. To isolate just the power switch, use the same time in Mood. Compare candidate shapes on the same finish and candidate finishes on the same shape. A second angle in the individual study is useful for concealed support, threading or a folded ribbon.

Record a concrete failure, a change to test and a matching new image. A closer view can expose a problem in a design whose wide image already looked good. Reopen that part, compare again and check the wide frame before accepting. A render with more triangles, texture levels or samples earns no points by itself.

## Combined review · 27 December 2026

The first combined build after the surface revisions has 2,197 named objects. The [picker](../scenes/inventory/picking.py) and [geometric census](../scenes/edition/qa/geometry.py) agreed on geometry `421ea996586e`. All 52 studied rows resolved. Ten describe details on a shared surface. The two stars are visible through glass, so their identities must remain available by name when a camera ray stops at the shell.

At 06:15 the two star seats remain distinct. The blue crown of the lamp reflects the window and the earlier flat central stars catch light on separate facets. The rounded dial catches a reflection over fine turning. Check the region near 70° separately for glare. At 18× the top page is thin and the folded stack is visible, but several tips still lift together. Compare a version with more local contact before treating those corners as finished.

At midnight the atlas patch rises from 12.2737 with the lamp off to 34.2302 with it on, measured as the mean linear brightness of the delivered 96 × 48 patch on a 0–100 scale. The window changes by 0.0077. These are measurements of one matched pair. Check all 18 pairs before approving the lighting.

### Equal sampling and a second light

The [matched test](../scenes/edition/qa/MATCHED.md) repeated the earlier three 18× first-light frames on CPU at 28 samples per pixel. In the first combined build, changing the design moved the RGB channels by an average of 13.49 levels on the globe and 12.35 on the lamp. Increasing samples on the earlier models moved them by 1.38 and 1.45. These are differences on a 0–255 display scale. Use the images to judge the result.

At midnight a narrow reflection remains under the marks of the small sliding scale. The stars on the lamp have warm and cool faces, and the brushed shade still reflects the window. The bright bulb loses surface detail when lit. Start with the lamp off to evaluate the frosted envelope.

### Second review at 18×

The [next assembly](../scenes/edition/qa/MEASUREMENTS.md) kept the first blue dial and lamp refinements and introduced the R corner of the atlas. The three dawn comparisons used a single CUDA device, 28 samples per pixel and the same camera as the archived models. All three views registered to within 0.003 pixels. The two full-room night views kept the same camera with the lamp on and off.

| What the inspection revealed | Next comparison | What to keep |
| --- | --- | --- |
| The cobalt around 40 looks more like a coating after the profile change, but the material below it still looks uniform. | [Clear and blue glass](../scenes/inventory/index.html#item=star-glass&method=absorption) over the same cut silver. Check that the grooves remain visible through the zero. | Separate the depth of the cut from the absorption in the glass. Check that neither obscures the scale. |
| The faceted stars catch the light, but the unlit bulb looks like a disc. | Follow the window reflection across the envelope and the [formed band](../scenes/inventory/index.html#item=reading-lamp&method=profile). Repeat at 390 px. | Keep the broad reflection while adding the smaller machining marks. Reject a dark deposit if it reads as a gap in the lining. |
| The raised corner settles into the stack more naturally, but the lower paper edges still form several similar ledges. | [Compare the printed corners](../scenes/inventory/index.html#item=atlas&method=corners). Look at the unprinted controls in the [paper investigation](../scenes/studies/atlas/INVESTIGATION.md). | Preserve the printed rule and the top shadow. Check the thinner sheets under both lights before accepting further edge treatment. |

### Choosing the three objects for the room

| Study | Evidence for the choice | Remaining check in the room |
| --- | --- | --- |
| Star Glass | [Inspect the dial](../scenes/studies/star_glass/examples/vitreous/index.html). The silver has shallow cuts underneath a separate cobalt glass shell. The upper face catches the reflection while the silver behind the zero remains visible. The same reading survives at 390 px. | Check the stars against the window, the clearance between pointer and zero and the side of the scale in glare. |
| Reading lamp | [Compare glass over silver](../scenes/inventory/index.html#item=reading-lamp&method=silver) and [where the tint belongs](../scenes/inventory/index.html#item=reading-lamp&method=tint). A clear surface keeps the window pale. The darker blue underneath gives the small stars a visible shadow. A pale, rough casting made the bend look frosted next to the turned collars. | Trace the highlight through the bend. Inspect the unlit bulb, then compare the illumination on both halves of the book. |
| Atlas | [Compare the sheet edges](../scenes/inventory/index.html#item=atlas&method=edges) and the [finer cut at 42×](../scenes/inventory/index.html#item=atlas&method=fibres). The chosen version U retains three offsets over 0.5 mm among 113 pairs, down from 56. One conspicuous bright pixel remains in the [shadow sample](../scenes/studies/atlas/evidence/edge-measures.json). | Keep two tapering shadows at the corner, a clear printed border and a visible hollow above the leather spine. |

Use the [building guide](../scenes/studies/README.md) to repeat the workflow for another object. Each recipe leads to its own experiments. The 42× view answers a question about the exposed ends of the paper. The regular inspection stays at the room, 2×, 6× and 18×.

## Room review · 28 December 2026

[First light](../scenes/inventory/proofs/desk-dawn.webp) · [Midnight, lamp off](../scenes/inventory/proofs/desk-dark.webp) · [Midnight, lamp on](../scenes/inventory/proofs/desk-light.webp) · [Frame records](../scenes/inventory/proofs/desk-review.json)

These are the combined drafts with the silver scale, the fitted lamp and the atlas with the finer cut. All three are in one room, with the original camera. The two midnight frames change only the reading light. The figures below are independent assessments of **whole objects** in this draft. The earlier ratings for a hinge or a scale describe only those features. The [live table](../scenes/inventory/README.md#three-investigations) carries the latest decisions.

| Object | Draft /10 | Keep | What needs a new comparison |
| --- | ---: | --- | --- |
| [Star glass at 2×](../scenes/inventory/proofs/globe-field-2.webp) | 6 | The engraved silver under the cobalt surface, the pointer and the two bright stars. | **Depth inside the glass.** The line work, points and blue haze read as one image. Give the eye a near layer, a visible path through the glass and a distant field. Check the effect at room and phone size. A second angle should show the foreground shifting relative to the background. |
| [Lamp head at 6×](../scenes/inventory/proofs/lamp-lining-6.webp) | 7 | The joint and the facets on the star band. | **Outside brass, lining and bulb.** Reflections stretch across the brass shoulder above the band. Daylight reveals a broad step on the inside of the shade and little sense of a seat. At [18× with power on](../scenes/inventory/proofs/lamp-bulb-18.webp), the bulb is a white disc. Inspect the socket from below. Compare the lip, recess and glass at fixed exposure, then check the beam on the atlas. |
| [Atlas at 2×](../scenes/inventory/proofs/atlas-volume-2.webp) | 8 | The two charts remain recognisable across the desk. A corner turns up on its own, a second shadow follows it and the marker bends over the edge. The lowest rows are still very regular. | **Keep this book fixed.** Compare both printed leaves and the two shadows when the new lamp is installed. No paper or binding changes are needed for that test. |

In the midnight pair the average linear brightness of the right page rises from 12.28 to 33.81 and the left page from 8.38 to 13.18. The window stays near 1.68. These are measurements of the delivered picture on a 0–100 scale. Each page patch is 96 × 48 pixels, starting at (1248, 680) on the right and (995, 684) on the left. The result gives a reference for the next lamp. Judge the legibility of the drawings alongside the measurements.

The [full day of 18 lamp pairs](../scenes/edition/qa/MEASUREMENTS.md#edition-s) passed. Even the smallest increase on the page was 4.12, while the largest measured change at the window was 0.03. Evening side by side makes the remaining problem clear. The pool of light travels right across the book, but the glass above it turns into a flat white shape. Keep this full set as a reference.

### Inside the glass

The first comparison keeps the two main centres, support, exterior glass, blue scale, camera and dawn light fixed. The held version puts the diagrams and most stars on a similar visual plane. Removing the bright outlines and varying the size and distance of the smaller points makes the sky recede. The new red and blue discs look like signal lamps, especially at 390 pixels. A second trial adds an inner brass ring. The ring overlaps the field while the stems still show below the discs. Keep the receding field and try a shaped reflector, finer mounting and a broken track. Check the effect at rest before using a change of viewing angle to confirm the depth.

The [smaller shared carrier](../scenes/studies/star_glass/examples/orrery/plates/orbit-0615-off-desk.webp) removes both dark posts. In the [full room](../scenes/studies/star_glass/examples/orrery/plates/orbit-0615-off-room.webp) the distant points remain visible. The oval and the row of light beads still draw the eye first. Compare a recessed support and a shaped reflector. The [study log](../scenes/studies/star_glass/examples/orrery/INVESTIGATION.md) records the first carrier collision and the revised seats.

The [fluted cups](../scenes/inventory/index.html#item=star-glass&method=spokes) hide the posts and the oval. The two stars have clear white points against a dark field. At 390 px they still look like matching badges on a string. Look for an overlap that reveals which star is closer. Look for the upper crown and the lower group independently of the paper. The [glass drawing](../scenes/studies/star_glass/celestial.py) joins six and seven points. The [printing mechanism](../scenes/trial/instrument.py) draws five open paths of seven points each. Both use a similar style, but the figures differ.

The [6× close view](../scenes/studies/star_glass/examples/orrery/plates/flute-0615-off-pair.webp) shows the dark patches at the edges of the old ports have cleared. Fine lights now sit behind the curved path and the blue and amber reflectors have bright spokes. Their rims still appear almost identical in size. Try changing the apparent sizes and checking a partial overlap from either side.

The [second reflector at 6×](../scenes/studies/star_glass/examples/orrery/plates/spark-0615-off-pair.webp) gives each centre a luminous core, a pale translucent surround and an outer ring of highlights. This shows more depth at close range. Reduce the [2× view](../scenes/studies/star_glass/examples/orrery/plates/spark-0615-off-desk.webp) to phone width and the points collapse into two small discs. Keep the layered edges and look for a more recognisable star shape.

The [shaded pair](../scenes/studies/star_glass/examples/orrery/plates/eclipse-0615-off-desk.webp) has softer, tapering points at 2× and the stars stay distinct at phone width. The overlap on the curved line is still subtle. Compare the same physical pair with unlit pointers under the smaller lights. The priority is depth in a still image at the desk.

The [short pointers](../scenes/studies/star_glass/examples/orrery/index.html#model=chart&light=0615-off&view=desk&compare=1&base=eclipse) give the smaller points a direction. At native size the lines look like separate Vs. At 390 px the upper and lower figures nearly vanish. Keep the two tapered stars, the dark background and the space between the layers. Try longer connections between the smaller points. Look for an interruption or an overlap that helps the eye judge distance in a still image.

In the [6× close view](../scenes/studies/star_glass/examples/orrery/plates/chart-0615-off-pair.webp) the nearer edge shades part of the blue star. Follow the curved line to the third large division from the left. A smaller warm light peeks from behind it. These are the first two overlaps I can read in one view. Keep the shading and the crossing. In the [2× view](../scenes/studies/star_glass/examples/orrery/plates/chart-0615-off-desk.webp) they are easy to miss. In the [full room](../scenes/studies/star_glass/examples/orrery/plates/chart-0615-off-room.webp) I can still see the two colours. The little Vs appear to float separately above and below them.

The [linked figures at 2×](../scenes/inventory/index.html#item=star-glass&method=figures) are the first version I would try in the room. They follow two groups from the [press](../scenes/trial/instrument.py). Even at 390 px the gold and blue figures can be traced separately. The darker rim gives the cool star less visual weight. I now read a bright star up front, a cool cut edge farther in, and many small lights behind the two. The last blue point sits against a bright rectangle. Check whether it stays visible at room size and whether the apparent order of the layers holds as the eye moves.

In the [whole room at first light](../scenes/studies/star_glass/examples/orrery/plates/almanac-0615-off-room.webp), the pale end of the lower figure meets a warm reflection at about (495, 261). The figure is still recognisable. At 390 px across the entire room I can see the main pair and the arc. Open the 2× view to trace the smaller constellations at that width.

In the [closer view](../scenes/studies/star_glass/examples/orrery/plates/almanac-0615-off-pair.webp) the support clips stay crisp and the blue star has a dark edge on the left. Its lower rays spread into a bright fan. Inspect the source through the glass at 18×. The [star investigation](../scenes/studies/star_glass/examples/orrery/REVIEW.md) also tests the position of the final light near the window.

Moving from the left to the right of the glass, I lose four lower points behind the numbered rim. The tiny amber point near the warm star moves from above the curved line to below it. The [two side views](../scenes/studies/star_glass/examples/orrery/REVIEW.md) put the cool star about 76 mm inside the front wall and the warm star about 45 mm inside. The supports and the curve now make those distances visible.

Compare the [old luminous bead and the fluted cup](../scenes/inventory/index.html#item=star-glass&method=blue-star) at 18×. The clips remain clear, and blue gaps appear between the upper spokes. In the lower half several bright spokes merge. I prefer this to the white disc. The lower patch is visible [at all five scales](../scenes/edition/qa/MEASUREMENTS.md#does-the-bright-fan-appear-only-when-magnified). In the [midnight room](../scenes/studies/star_glass/examples/orrery/plates/almanac-0000-on-room.webp) it still reads as a small cool light. At [2×](../scenes/studies/star_glass/examples/orrery/plates/almanac-0000-on-desk.webp) the two stars have distinct edges and the finer joins can be traced. The last blue point still touches a reflection.

The [turned end](../scenes/studies/star_glass/examples/orrery/terminal/README.md) clears the panel without disturbing the other lights. At 390 px across the room I can see a small dark interval on the right, especially at midnight. [At 240 px](../scenes/edition/qa/MEASUREMENTS.md#does-the-last-light-clear-the-window-reflection) it almost disappears. The two end points are closer together. At 2× I can follow the last link in daylight and at midnight. At [6×](../scenes/inventory/index.html#item=star-glass&method=end-star) both lights are still distinct at first light. Keep the 15° fitting.

### Lamp head

The [second fitting gallery](../scenes/studies/reading_lamp/fitting.html#band/dawn) is complete. Its 168 images, 108 matched pairs and three beam hits passed the local check. The [measured section](../scenes/studies/reading_lamp/fitting.html#section), [measurements](../scenes/studies/reading_lamp/evidence/fitting/measurements.json) and [source list](../scenes/studies/reading_lamp/evidence/fitting/sources.json) are available offline. Use this fitting as the earlier side of the [18× brass comparison](../scenes/studies/reading_lamp/examples/reflector/index.html#test=result&time=dawn&view=flare&cut=50). Keep Dressed for the room.

**Selected design verified · 28 December.** The [Dressed lamp study](../scenes/studies/reading_lamp/examples/reflector/REVIEW.md) has 57 saved images and 49 matched pairs across 25 topics. At [18× under power](../scenes/studies/reading_lamp/examples/reflector/index.html#test=result&time=night&view=bulb&cut=78), none of the 10,800 centre pixels reaches Y′ 254. The [red channel still reaches 255](../scenes/studies/reading_lamp/examples/reflector/INVESTIGATION.md#can-one-colour-saturate-while-the-glass-still-looks-round) in 282 pixels (2.6%). Keep the 8/10 rating. The [three beam settings](../scenes/studies/reading_lamp/examples/reflector/index.html#beam) give on/off brightness ratios of 2.09, 3.32 and 4.55 at −12°, 0° and +12°, measured at each aim point on the paper. These results cover the individual lamp study. The combined room still needs its separate release checks.

Follow the reflection over the **outside brass** from the top of the bell down to the enamel. Both [first light](../scenes/studies/reading_lamp/evidence/fitting/dawn-part-revised.webp) and [midnight](../scenes/studies/reading_lamp/evidence/fitting/night-part-revised.webp) show a wide, stretched reflection with a turn at the shoulder. The main lamp entry owns this surface. Keep the neck and blue band fixed. Compare profile resolution, the direction and scale of the brushing, and path depth one at a time.

[At 6×](../scenes/studies/reading_lamp/evidence/fitting/night-part-revised.webp) the bulb still has a clear silhouette at midnight, but the glass inside it is almost uniformly white. The [six-strip test](../scenes/edition/qa/MEASUREMENTS.md#check-the-shape-of-the-bulb) finds less than a tenth of a brightness level from one end to the other, even at full resolution. Compare the next head under the same light. Look for a soft roll from the bright centre to the shoulder and a visible change of curvature in the reflector. Check the socket from below and verify that the book receives the same useful light.

The [new retaining ring](../scenes/inventory/index.html#item=reading-lamp&method=seat) separates the lit bulb from the lining. Keep this joint for further tests. The first cover looks smoky in daylight and nearly uniform under power. [Raising ray depth](../scenes/edition/qa/MEASUREMENTS.md#does-a-longer-light-path-fix-the-stretched-brass) changed the lining but left the exterior streaks in place at both hours.

The [denser shade](../scenes/studies/reading_lamp/examples/reflector/index.html#test=mesh&time=dawn&view=part&cut=50) has 771,840 triangles. Both dark bars in the window reflection survive at nearly the [same strength](../scenes/edition/qa/MEASUREMENTS.md#what-changes-with-more-triangles). The [new grain mapping](../scenes/studies/reading_lamp/examples/reflector/index.html#test=maps&time=dawn&view=part&cut=50) on the original shape softens the bars by 6–8%. They still dominate at 390 px. At midnight, a [smooth satin bell with a downward disc](../scenes/edition/qa/MEASUREMENTS.md#what-happens-when-the-source-and-bell-change-together) clears the repeated reflections. The right glint bends sharply. The bulb still has too little falloff to read as a dome.

The [controlled comparison](../scenes/inventory/index.html#item=reading-lamp&method=dome) identifies the ribs as the main cause of the stretched appearance. Both shades have 771,840 triangles and the same brass. The smooth version wins on colour and continuity. Keep it as the reference for the next shoulder. Check whether the lower edge of the pale bulb remains visible against the lining when it is off.

The [fuller shoulder](../scenes/inventory/index.html#item=reading-lamp&method=curve) carries the bright reflection smoothly down to the enamel. Both trials use warm brass and the same etched glass. Follow the [reflection over the metal](../scenes/studies/reading_lamp/examples/reflector/index.html#test=curve&time=dawn&view=part&cut=50) and look for the small upright mark above the band. It is faint at 6× and disappears at 390 px. Keep the new curve.

A [guard around the light source](../scenes/edition/qa/MEASUREMENTS.md#excluding-the-new-metal-rim) improves the shape of the glowing glass under the socket. At midnight six strips across the glass span 18 brightness levels, up from 3.5. The [fuller shade at midnight](../scenes/studies/reading_lamp/examples/reflector/evidence/night-part-broadgold.webp) retains that change. In daylight the edge of the bulb nearly disappears against the lining. Compare the next cover in both conditions.

The [next glass at first light](../scenes/studies/reading_lamp/examples/reflector/evidence/dawn-part-pearlwipe.webp) is darker, but I can see the reflected window below centre, a small glint on the right and a clear bottom edge. [Under power](../scenes/studies/reading_lamp/examples/reflector/evidence/night-part-pearlwipe.webp) the glow rolls away from the socket. In the [comparison with the earlier fitting](../scenes/inventory/index.html#item=reading-lamp&method=glow) the six strips now span 19.5 levels. Keep this cover for a closer look. Check the brass grain at 18× and the complete shade at 2×.

The [glass by itself](../scenes/studies/reading_lamp/examples/reflector/evidence/dawn-part-pearl.webp) produces the same darkening at the centre. Compare the [first polish](../scenes/studies/reading_lamp/examples/reflector/evidence/dawn-part-pearlwipe.webp) and the [short crossing strokes](../scenes/studies/reading_lamp/examples/reflector/evidence/dawn-part-dressed.webp) along the steep right side. I prefer the second. It breaks up the line of the brush while the central window still follows the metal. At [18× in daylight](../scenes/studies/reading_lamp/examples/reflector/evidence/dawn-flare-dressed.webp) and [18× at night](../scenes/studies/reading_lamp/examples/reflector/evidence/night-flare-dressed.webp) I see small marks following the curve on the right. The three bars have become one broad reflection, even in the [raw light](../scenes/edition/qa/MEASUREMENTS.md#does-the-repeated-highlight-survive-before-denoising). Take this finish and the paler opal into the room.

In the [combined room](../scenes/edition/qa/MEASUREMENTS.md#is-the-reading-lamp-convincing-at-midnight) at midnight I would keep the brass and the area of light on the atlas. The [lit glass](../scenes/studies/reading_lamp/examples/reflector/evidence/night-bulb-dressed.webp) has a curved edge and is clearly separate from its seat. At [2×](../scenes/studies/reading_lamp/examples/reflector/evidence/night-whole-dressed.webp) a thin reflection on the rim looks brighter than the glass. At room width the little shelf lamps look stronger. Compare a more translucent white inner face while keeping the daylight outline, the brass reflection and the light over the book fixed.

The [0.84 trial](../scenes/studies/reading_lamp/examples/distribution/README.md) brightens the opal only slightly and drives more of the red channel to its limit. Keep the original inner face.

The [brighter disk](../scenes/edition/qa/MEASUREMENTS.md#can-more-light-recover-the-halo) preserves the rounded edge but produces only 0.08 levels of extra light below the rim. A sideways source flattens that edge. The [overhead comparison](../scenes/inventory/index.html#item=reading-lamp&method=beam) shows less spill. At the aiming point the page is 10.83% dimmer, yet still 3.32 times as bright as it is with the lamp off. Keep the existing beam and guarded source.

### Next objects

The [single pass](../scenes/studies/room_pass/index.html) covered the other 150 entries. The [downloadable table](../scenes/studies/room_pass/objects.csv) records the change, earlier detail, provisional detail and next check by object. The three study assemblies stayed fixed. Across the remaining entries, 53 started below target and 27 remain there, including three fixed light controls. The spindle and ridge advanced one level each and still have a gap.

| Group | Entries | Higher detail | Below target |
| --- | ---: | ---: | ---: |
| Cobalt press | 32 | 14 | 5 |
| Writing table | 20 | 2 | 4 |
| Observatory | 30 | 4 | 2 |
| Books and plants | 21 | 2 | 5 |
| Armchair | 15 | 2 | 2 |
| Sky | 12 | 4 | 6 |
| Lighting controls | 20 | 0 | 3 |
| **Total** | **150** | **28** | **27** |

At [2×](../scenes/studies/room_pass/evidence/press-pass.webp), the drive has a second gear and the strip emerges between two rollers. At [first light](../scenes/studies/room_pass/evidence/dawn-pass.webp) the pile beside the chair reads as bound books. At [midnight](../scenes/studies/room_pass/evidence/night-pass.webp) the square stars are rounder. The single pass stops here. Keep the original room and its scores available.

If another study is warranted, the press is first. Check the dim pinion, its rear support, rotation and the connection to the rollers. Next look at the cup handle and the start of the steam. The chair arm has an abrupt colour change and the clouds still show repeating lobes. See the [full record and reproduction steps](../scenes/studies/room_pass/README.md).

### Painted Observatory

All 3,710 names in the current painting resolve to one of 337 owners. The table also lists 13 shared features, 30 effects and two roles absent from this room. The selected surfaces come from 746,496 samples of its own camera. For example, the two diagrams on the atlas have their own ink meshes. Use the printed room to identify what you see and its preliminary score. Use the original camera and fixed light for the three revision decisions above.

### Atelier inventory

All 1,682 names in the packed scene resolve to an owner. There are 222 owners, 12 entries for shared surfaces, 19 procedural details and 7 missing roles. A missing role has no score. The picker samples the scene behind the painting. Of 389,376 rays, 32 pass through a narrow gap in the west vault. Keep these misses empty so nearby objects do not gain false hits.

### Related lighting experiments

The [lighting notebook](../scenes/lighting/index.html) studies the illumination of a separately arranged room. Follow its [recipe](../scenes/chamber/README.md) to isolate a lighting effect or [look up a trial](../scenes/chamber/INVESTIGATION.md). For scores in this register, keep the same reference models and the original room lights. Each edition has its own part identities and measurements.

## Resume

Read the [scene card](SCENES.md), see the [register](../scenes/inventory/index.html) and inspect the latest review for the item. Work only on its own files. Reproduce the last accepted example and name one deficiency before starting another iteration. Keep work-in-progress images under the Studio work directory. Save compact demonstrations, settings and tests alongside their owning module.
