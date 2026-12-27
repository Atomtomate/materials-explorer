# Open book · Agent guide

**Show the paper lifting away from the leather spine.** Look along the spine for a hollow that closes at both hinges. Follow the leather around the board corner into the hollow. Look for an attached turn-in at the shoulder and a tapered shadow beneath a thin overlapping page.

Use [the comparison](index.html) for a quick diagnosis, [the investigation](INVESTIGATION.md) for what failed, and [the handoff](README.md) for the interface and commands.

## Before modelling

1. Collect a real photograph looking along the spine, a section drawing and an oblique view under raking light. [Check the opening and support](REFERENCES.md). Compare actual images. Record the source, figure, angle and anything obscured. A caption cannot settle a silhouette question.
2. Identify the binding. A tight back follows the sewn spine. A hollow back separates as it opens. Match the hinge axes, page trajectory, turn-in and contact with the support before adding the endband. This study uses the second construction.
3. Set a real unit and fix the room camera and lights. Check the physical clearance of neighbouring props before improving any one piece. Keep the original and a matched reference render.

## Build and diagnose in this order

These are starting values for this 368 × 302 mm spread. Scale to the observed book. Continuous dimensions belong in the geometry or shader. Only the eight fields in [study.py](study.py) are runtime controls.

| Symptom | First change to test | Hold fixed |
| --- | --- | --- |
| Two blocks meet in a V | Fan the inner ends across two shoulders. Here the arch spans 36 mm. A centre gap near 40% of the span gave a shallower profile than the first 56% trial. Check the covering and lining separately. | Board footprints at the outer edges, gutter, camera |
| A solid wall under the page | Keep 4–6 independently bending upper leaves per side. Vary free ends by about 0.3–3 mm and allow local lift of 3–7.5 mm at the foot. Preserve thickness and taper back to contact. Alternate the lifted regions across the spread. | One matte paper finish, same geometry on the far side |
| Dense ruled lines | Distribute space by pressure along the cut. Pinch selected gaps closed and vary the cut length within each section. Compare 6 and 10 leaves per gathering. | Total page count, exposure |
| A sharp kink at every tip | Ease into the flat terminal section and stagger its wear. Test 1 and 4 mm grid steps, then concentrate the last stations around a radius. Check the printed rules again. | Analytic surface, trim seed, camera |
| Cardboard or plastic stock | A single two-sided printed face, a physical cut about 0.1–0.15 mm deep, diffuse transmission and restrained roughness variation. Switch scattering off in a matched test. A second opaque face can block all transmitted light. | Ink, normals, geometry and illumination |
| Floating engraving | Project the print by cumulative distance along each bent row. Use a single registration for colour, shallow relief and scatter masking. Reserve 8 mm at the outside and 18 mm at the fold here. | Contents, paper shape |
| A rigid strip | Begin under the lining at the **head**. Roll behind the endband and over the leaf. At the **tail** let the 11.6–16 mm marker clear the cover, rest on wood and fall over the edge. Run the weave along its own arc and soften periodic contrast at grazing angles. | Gutter and desk angle |
| A reptile pattern on calf | Replace outlined cells with fine pores, interrupted creases, smooth wear on returns and a variable wax sheen. Test a new normal response before adding colour contrast. | Geometry, pigment family, camera |

## Attachment · Flexible leather over board

Use the [fitted-seat study](../../../reflections/contact.md) with one change. The covering continues around the radius of a loaded edge. A separate cap can miss the corner even when its endpoints penetrate the support. Follow the [joint checklist](../../../reflections/joints.md) and [binding photographs](../../../other-checks.md).

1. Define the support, the return edge and any intentional gap. Sample the board curve at the same stations for the back and the cover. Here the inner radius is 6 mm with 12 arcs per quadrant. The 34 mm spine has no central post.
2. Run `check_joint`. On a temporary copy weld only exactly identical positions, test winding and closure, then check non-adjacent triangles. Shared vertices alone cannot rule out a doubled-back fold. Keep the two endbands, foil and endpapers separate.
3. Check the visible face of the lining against the actual bevel at several depths. One of our covers passed the exact seam check and still showed through the lining at a corner. The [oblique test](INVESTIGATION.md#how-can-the-leather-fit-and-still-show-through-the-lining) detected the missing clearance.
4. At the bend, compress the grain and interrupt the wax with narrow areas of exposed nap. Begin near the [saddle recipe](../../../library/materials/manifest.json) scale of 0.67 mm. Use the same coordinates on all pieces. Inspect the 33 mm [shoulder](joint.webp) and the [whole cover](whole.webp). A sharp full-width line at the end of the cap is a construction warning. Compare shading normals across each line of tooling as well as coordinates. Check flat ledges for reversed triangles. A smooth rendered corner can still contain a hidden foldover.

## Right tip · A single turning leaf

Use [P, Q and R](index.html#turn) as a diagnostic sequence. Follow the same corner at the desk and in the registered 18× view. Try one unprinted control before adding surface detail.

1. Give the lower four free sheets a common supporting shape and their own trimmed outlines. Measure their separation from the compressed block. We needed up to 0.087 mm of the air space reassigned under the lowest sheet.
2. Let the next sheet follow only part of the top leaf. On this book the two strongest openings near the foot measure about 2.85 and 7.50 mm. The three lower gaps visible in P disappeared when most of that lift moved into the top two leaves.
3. Round the tips at the silhouette. Make the physical rim, the ink and any fibres follow the same samples. Concentrate rows only in the blank margin here. In Q, shifting the rows through the printed area pinched the corner rules.
4. Compare the printed spread under both lights before accepting the change. Recheck all combinations that alter edge spacing or ribbon route. [Results and rejects](INVESTIGATION.md#which-leaves-should-touch-at-18).

## Inspect and decide

- **Whole** · Compare first light and lamp. At 560, 360 and 240 px inspect hierarchy and overlap. Include the entire tail in a separate shot. Avoid claiming text can be read from a contrast score.
- **Parts** · Use the 213 mm field for seating, irregular sections and the second tip. Run the native matte pair. If both look like a block, the first correction is to the free edge positions.
- **Macro** · Compare the 78 mm hinge, 65 mm lip, 56.5 mm corner and 13.6 mm cut. Inspect wear, threads, fibre roots, print registration and the shadowed underside. Check the right size against the source photo again.
- **Measure** · Run `check`, `fit`, `readings` and the offline browser test. Require a clear ray through the hollow, no penetrating marker or intersecting leaves, and tested support at both boards. Treat a sewn or glued join separately from an accidental crossing.
- **Record** · Save representative failures too. Keep paired camera, gate, light, exposure, seed, samples and reduction identical. Separate what the image shows, what the numbers establish and what remains a judgement.
