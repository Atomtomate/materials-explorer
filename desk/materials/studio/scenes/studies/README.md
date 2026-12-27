# Building by object type

[Inspect the three objects](../inventory/index.html) · [Try a lookup](../inventory/AGENTS-API.md) · [Choose a design method](../../concepts/README.md)

An object can look convincing across a room and fail at the first close-up. Start with one visible problem and one physical explanation you can test. Use the smallest amount of documentation that answers the question.

| If you need… | Where to start | What to expect |
| --- | --- | --- |
| 1 · A quick visual check | Select the object and open **Design methods** | One short instruction, paired pictures and a few checks in the app. |
| 2 · A way to build or repair an object | Open an agent guide below | Part order, parameters, comparisons to run and signs of failure. |
| 3 · Evidence for a specific choice | List investigation topics, then read one section | Earlier attempts, controlled changes, intermediate images, measurements, decisions and limits. |

## Choose by construction

| Object type | Try this first | Build | Investigate on demand |
| --- | --- | --- | --- |
| [Open book](../inventory/index.html#item=atlas) | Look along the spine. Compare the raised page against the stack with the print removed. | [Binding, leaves and cloth](atlas/AGENT-GUIDE.md) | [Atlas experiments](atlas/INVESTIGATION.md) |
| [Optical instrument](../inventory/index.html#item=star-glass) | Follow the window reflection across the glass. Can you still locate the two stars and the index? | [Shell, scale and bearings](star_glass/AGENT-GUIDE.md) | [Glass experiments](star_glass/INVESTIGATION.md) |
| [Articulated lamp](../inventory/index.html#item=reading-lamp) | Start with the lamp off. Separate the bulb from the reflector, then trace the highlight around the bend and lip. | [Joints, metal and light](reading_lamp/AGENT-GUIDE.md) | [Lamp experiments](reading_lamp/INVESTIGATION.md) |

Use the [component studies](../../library/components/README.md) for a moving indicator, dial or mount. The [Concepts library](../../concepts/README.md) covers techniques that travel between subjects. Specific study controls belong to the builder. The room exposes its authored times and lamp states.

## Find the first distance that fails

Keep the design, lens, eye position, light and exposure fixed. Render more pixels on the subject at each step. An enlarged copy of the room image cannot reveal the missing construction.

| Scale | Question | First experiment |
| --- | --- | --- |
| Room | Do the two stars, lamp and open book read clearly together? | Check the silhouettes and contrast at the intended display size. |
| 2× · Object | Does it look as if it could work? | Trace where the weight sits and how the parts move. Check the outline in a plain material. |
| 6× · Parts | Do the pieces actually meet? | Look for a contact shadow that narrows at a joint. Check clearance in the model from a second angle. |
| 18× · Surface | What made that mark? | Compare two finishes on the same shape. Follow a cut, fold or polish line across a moving highlight. |

Change one thing at a time. If the smooth outline has corners, refine the relevant curve. If two sheets look glued together, give each its own free edge and check the shadow. If brass reads like plastic, hold the shape fixed while testing roughness and reflection. If a speck vanishes with more samples, check the [rendering comparison](../edition/REALISM.md) before treating it as material detail.

Repeat the check under a second light and return to the room. When testing the lamp switch, hold the time fixed. Dawn with the lamp off and midnight with it on are two viewing conditions, with several differences between them.

## Worked example · The blue looks flat

Start at the [lamp’s star band](../inventory/index.html#item=reading-lamp&method=roughness) or the [numbered dial](../inventory/index.html#item=star-glass&method=roughness). Look at what happens to the metal bordering the enamel as roughness increases. The reflected window loses its edges on the lamp. The blue beside 40 on the dial barely changes.

Next, keep the rolled edge fixed and [compare two finishes on the dial](../inventory/index.html#item=star-glass&method=glaze). The new coat reveals fine turning below a broad sweep of reflected light. Shrink the picture to phone size. Can you still see the curve when the fine lines disappear?

If the face still looks painted, separate the parts. [Switch between clear and cobalt glass](../inventory/index.html#item=star-glass&method=absorption) over the same cut silver. Follow one groove through the opening of the zero in 40. Its position stays fixed while the numeral becomes easier to read. On the [lamp](../inventory/index.html#item=reading-lamp&method=profile), a slight curve in the enamel moves the reflected window across several stars. That change survives at a smaller size than the individual cuts.

For a second check, try [silver under the star band](../inventory/index.html#item=reading-lamp&method=silver). At **1:1**, hold the second round stud in place and switch between A and B. Look for its shadow on the wavy silver behind the blue. Then open [Tint](../inventory/index.html#item=reading-lamp&method=tint) and choose **Fit**. A blue surface also tints the window reflection. With a clear surface and blue absorption inside the glass, the reflected window stays pale and the shadowed end reads as navy.

To see why the originals behaved differently, compare the [12, 28 and 112 sample renders](../edition/qa/SAMPLING.md) and the [paths of the reflected rays](../edition/qa/REFLECTIONS.md). Compare the [two designs at 28 samples each](../edition/qa/MATCHED.md) to check which differences survive equal sampling. Use the investigation for each object to retrieve the individual trials.

## Worked example · A hard line across a brass grip

These three [winding head trials](star_glass/INVESTIGATION.md) use the same 7.8 mm field, light, camera, seed and 40 samples per pixel.

| A · [Coarse shape](star_glass/plates/physics-knurl-checkpoint.webp) | B · [Finer shape](star_glass/plates/physics-knurl-density.webp) | C · [Turned finish](star_glass/plates/physics-knurl-metal.webp) |
| --- | --- | --- |
| ![A hard horizontal edge cuts the reflection](star_glass/plates/physics-knurl-checkpoint.webp) | ![A continuous highlight on the smoother curve](star_glass/plates/physics-knurl-density.webp) | ![Fine grooves cross the same highlight](star_glass/plates/physics-knurl-metal.webp) |
| The highlight breaks partway up the grip. | With the same gilding, a denser profile rounds out the reflection. The surface still looks hammered. | Keep B’s geometry. Fine turning marks make the tool direction visible. |

In the [wider instrument view](star_glass/plates/physics-detail-density.webp), the denser mesh did little for glare across the glass. That problem needed a separate [optics comparison](star_glass/PHYSICS.md).

## Look up just enough

Send one request at a time to `catalog` through the [agent interfaces](../inventory/AGENTS-API.md). Start with a study ID or one of its parts.

~~~json
{"model":"nocturne.room@1","objects":{"id":"atlas","guide":"recipe"}}
~~~

For a specific question such as why one opening at the spine was rejected, ask for the index.

~~~json
{"model":"nocturne.room@1","objects":{"id":"atlas","guide":"index"}}
~~~

Choose the relevant entry in `sections`. Pass its exact `id` as `section` with `guide` set to `section`. Open linked comparisons only when their evidence is useful. Normal object lists and the app skip the long notes.

## Leave a trail for the next study

Keep the practical check in the [review record](../inventory/reviews.json). Write the reusable steps in `AGENT-GUIDE.md`. In `INVESTIGATION.md`, add a separate `##` heading for each question. Record the first disappointing version while it is still available. Keep the decisive images and settings beside the study, including those for a rejected approach.

| Field | What the next builder needs |
| --- | --- |
| Question | Object, part, scale and the specific defect you saw. |
| Reference | What a source or a real object shows, its angle and any detail it cannot resolve. |
| A and B | The changed dimension, shape or material parameter with units. List what stayed fixed. Name any confound. |
| Result | A pair of local images or a reproducible command, the observation, and any measurement with its limits. |
| Decision | Keep, reject or revisit. Give the reason, the remaining defect and the next check. |

Link to the owning source for settings, research and full logs. A recipe can change after a better trial. Keep the earlier result accessible, with a pointer to the replacement. Follow the [review process](../../workstreams/OBSERVATORY.md#review-process) for independent decisions and the [inventory](../inventory/README.md) for scores.
