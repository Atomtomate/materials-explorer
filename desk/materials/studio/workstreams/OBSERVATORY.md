# The Star Glass · Object studies

[Room and light](../scenes/index.html) · [Object register](../scenes/inventory/index.html) · [Table](../scenes/inventory/README.md) · [Roadmap](../ROADMAP.md)

The observatory is a test of whether a designed object survives a change of light, distance and context. Keep the same frame and distinguish the quality of the original set from the evidence for a new design. The register gives the two independent judgements for each item. Importance concerns its role in the composition. Detail concerns how far the work has been verified.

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

### Atelier inventory

All 1,682 names in the packed scene resolve to an owner. There are 222 owners, 12 entries for shared surfaces, 19 procedural details and 7 missing roles. A missing role has no score. The picker samples the scene behind the painting. Of 389,376 rays, 32 pass through a narrow gap in the west vault. Keep these misses empty so nearby objects do not gain false hits.

## Resume

Read the [scene card](SCENES.md), see the [register](../scenes/inventory/index.html) and inspect the latest review for the item. Work only on its own files. Reproduce the last accepted example and name one deficiency before starting another iteration. Keep work-in-progress images under the Studio work directory. Save compact demonstrations, settings and tests alongside their owning module.
