# Star glass · Inside the crystal

**Use the linked stars for the signed comparison. I prefer the independent −15° end fitting as a refinement at both times.** The `almanac` option in [the main module](study.py) and all 36 mounted Python inputs have been held since 05:34 UTC. The selected digest is `33b566cb57ef81a0377c8de013d556d5def66ef4e7560f8f2f3694eeb7bb2666`. The selection is local to this example. The underlying [vitreous assembly](../vitreous/study.py), dial, press and room files are untouched.

| Scene | Whole room | 2× globe | 6× pair |
| --- | --- | --- | --- |
| First light | [Full](plates/almanac-0615-off-room.webp) | [Glass](plates/almanac-0615-off-desk.webp) | [Return](plates/almanac-0615-off-pair.webp) |
| Midnight | [Full](plates/almanac-0000-on-room.webp) | [Glass](plates/almanac-0000-on-desk.webp) | [Return](plates/almanac-0000-on-pair.webp) |
| First light, inclined | [Full](plates/terminal-0615-off-room.webp) | [Glass](plates/terminal-0615-off-desk.webp) | [Return](plates/terminal-0615-off-pair.webp) |
| Midnight, inclined | [Full](plates/terminal-0000-on-room.webp) | [Glass](plates/terminal-0000-on-desk.webp) | [Return](plates/terminal-0000-on-pair.webp) |

[Compare at 390 px](index.html#phone) · [First light at 2× beside the original](index.html#model=almanac&light=0615-off&view=desk&compare=1&base=held) · [Measured depth](index.html#move) · [Star settings](README.md) · [Guide](AGENT-GUIDE.md)

## The lower fan at 08:06 UTC

**Keep the blue reflector and the existing room light.** [The signed 18× exposure](plates/almanac-0615-off-fan.webp) and [the same view without the overhead panel](plates/no-vault-0615-off-fan.webp) show the returns from a five-fold mirror and broader daylight in the lower two gaps. [Switch between the two and follow a ray](index.html#fan). At (623,524) the native 5 × 5 median fell from 218.56 to 141.16 out of 255. The upper ray at (533,387) stayed at 243.04. A second panel lies in the same reflected directions. The control still shows a dimmer blue return.

The [change with one light](index.html#edge) has a 20–80% transition 3.79 px wide. The midpoint is 0.59 px ahead of the ideal edge. A metal finger takes about 2.36 px. The whole visible slope is softer, about 14 px with the longer reference interval. The geometrically predicted panel image alone already extends 40–58 px in these columns. In a [denser capture](index.html#density) 95.81% of the lower bright footprint overlaps the original, after bringing both to 6×. The width is largely an image of the room in the foil. The softness is measurable too. There is no evidence here of a failed cut or a need to alter the signed optics.

## End fitting confirmed at 08:19 UTC

**I prefer the −15° fitting for the lit room and the desk crop at both times.** It is a standalone candidate. Inspect [the end point](index.html#terminal), [its seats](index.html#inlet) and [its six changed parts](terminal/README.md). A shorter final link clears a reflection touching the last blue point. At full size the point moves from (492.68, 262.62) to (487.42, 262.62). The end span shortens from 15.50 to 11.07 px. At 2× and 390 px the new end point at x274.06 is separated from the reflected light. The dip between them increases from 0 to 126 levels at first light and from 3 to 72 at midnight. The shorter line still joins two visible points. At 240 px across the full room they merge. This is the main cost.

Use the native files from Studio for a direct check. The matched room control is `.work/study-star_glass/orrery/almanac-0615-off-room-28.png`. The fitted room is `.work/study-star_glass/orrery/terminal-0615-off-room-28.png`. Substitute `0000-on` for midnight, `desk` for 2× or `pair` for 6×. Room and desk each have a companion ending `-28-390.png`. The registered room mesh under the separate fitting is `10732f88ab19887c862f8082b1ee4231055775d131c2b0d31f029f1c61f13ba5`.

The first-light [room](plates/terminal-0615-off-room.webp), [desk](plates/terminal-0615-off-desk.webp) and [6×](plates/terminal-0615-off-pair.webp) are all clear. No new stem appears between the blue point and the rectangle. The two main lights keep their 23.51 and 27.75 px equivalent diameters at the desk. At 70° contrast is 53.4 against 53.7 at first light, 49.9 in both at midnight. At 6× first light the tiny revision has no effect on which pixels exceed 188 in either main glass aperture. The [midnight room](plates/terminal-0000-on-room.webp), [2× globe](plates/terminal-0000-on-desk.webp) and [6× detail](plates/terminal-0000-on-pair.webp) pass. At 6× the night gap rises from 8.43 to 83.13 levels, with no change in which pixels in either main aperture exceed 188. The blue bright diameter at threshold 164 shifts by 0.01 px. A tiny blue return at the right shoulder also moves. The angled fitting remains separate. It is ready to test as a drop-in for the original linked model.

The additional builder is `scenes.studies.star_glass.examples.orrery.terminal.study.build(m)`. Its [one extra source](terminal/study.py) has SHA-256 `b5e22170051b1c756cc044caf822708c4a1f181a98ccbfc7afe54335476849c8`. All 37 sources together have digest `464f2031e410708ca29c5f0a34aa2faa5f0114d8c3594e8dc9fec1e18ace3811`. Its settings add `terminalDeg` of −15. Pass zero to this module to recover the straight position. No changes were made to the 36 original builder inputs.

The [seat test](terminal/seat.py) puts all 29 end samples inside the original plug, with 0.034–0.112 mm material in front and 0.470 mm minimum clearance to the dish. The press fit and sweep checks pass in all three tested settings with at least 0.29861 mm throughout. No room or other object was edited.

## A second image in the cut

[Look at the high and low glints](index.html#shoulder) on the far right of the 6× pair. One facet reflects internally at about 81°. With the fitting angled, light from the blue mantle reaches the upper patch. The old metal link disappears in a lower patch. [The geometric test](terminal/return_path.py) identifies 43 glass pixels and 26 link pixels on the finest grid. Every predicted glass pixel brightens and every link pixel darkens at both times. These are tiny changes. The [residual check](INVESTIGATION.md#what-moves-at-the-edge-of-the-glass) includes the missed samples. Leave the crystal untouched.

## Room decision

At the desk I can trace both figures. They follow the [actual first two sets on the strip](index.html#paper). The two bright areas have 6.86 and 7.82 px equivalent diameters across the 390 px daylight globe. At midnight they are 5.29 and 7.65. The warm star reads closer. On reduction the metal on the eight linked spans sits a median 41.42 levels above the adjacent field at dawn, 35.14 at night. The four breaks sit only 5.15 and 3.02 higher. At the 70° engraving the new contrasts are 53.7 and 49.9 against the original 54.7 and 49.5.

At 390 px across the **entire room**, the large warm and small cool lights and the arc remain readable. Individual windows merge. At midnight the median along the markers and halfway between them is about 72 and 73 against a local field of 30. The route crosses a raised tip at 6×. The smaller figures require the globe view or a larger screen.

The [number seats](index.html#numerals) were checked in both fresh assemblies. All 19,355 floor triangles under the 36 numbers coincide with their blue pockets. This uses the inherited flinqué geometry, without substituting the precision recut.

## The cold star at 18×

[Original](plates/held-0615-off-fan.webp) · [Linked](plates/almanac-0615-off-fan.webp) · [Four local sections](index.html#fan) · [How to rerun](README.md)

The [signed worker](fan_render.py) has delivered both independent true-light views. The brighter lower fan spreads across the lobes but their ridges remain visible. In the matched frame the former pale upper patch measures 221 out of 255. In the linked one the same gap between the arms measures 21. **Keep the mirror and shade.** Each glass ball contains a luminous volume and the return from a shaped metal foil. These are reflected images. None of the bright spokes is a drawn face.

On the actual mesh the number of these lower rays clear of the core and brighter than 188 falls from 8,734 to 2,076 with the panel off. Only one room source was changed. [The direct test](INVESTIGATION.md#what-changes-when-the-overhead-panel-goes-dark) cannot identify the share of the remaining light from other sources.

The [full mesh check](facets.py) traced 45,577 paths against the 29,952 triangles of the reflector, 9,024 of the ball and 117,660 of the hollow glass. Before checking the rest of the room, overlap of the formula with the actual mesh is 85% by intersection over union for the panel and 84% for the hot centre. For the upper dark gap at (610,398), 21 of 25 rays could reach the panel through a cut face. The metal lip blocks all 21 **on the way out of the bead**. It catches the central ray just 0.350 mm beyond the surface.

After testing the hood and all other objects along those paths, **10,428 paths lead to Vault, all below the centre**. 8,821 miss the hot core. Of those, 8,734 exceed luma 188. The [smooth model](panel.py) and the [actual triangles](facets.py) put the edge of this reflection in the same row for 19 of 21 test columns. The other two differ by one row. At midnight, **187** of the 910 smooth lower paths which miss the source exceed 188, compared with **904** at first light. The brightness on predicted core paths changes far less, from 229 to 225 on average. The mirror now shows radiating lobes more clearly. The [separate single-panel control](vault_control.py) changes only the energy of the overhead panel in its own process.

## Actual depth

[−8°](plates/almanac-0615-off-left.webp) · [Front](plates/almanac-0615-off-centre.webp) · [+8°](plates/almanac-0615-off-right.webp)

At 3× the cool star moves −25.97 px, the warm star −49.30, the fifteenth marker −64.77 and the crossing behind it +60.78. That last point is above the lead on the left and below it on the right. The rear port moves +93.60. Measured from the inner wall along the respective frontal sightlines, the cool and warm depths recovered from the observed light centres are 75.773 and 44.775 mm, compared with 74.534 and 42.980 set. The largest prediction error in shift is 2.32 px. The greatest separation of paired reconstruction rays is 0.221 mm.

Both angles show the support coming out of the bowl. At the second angle four lower points disappear behind the front scale. Recomputing the reflector for that eye predicts different highlights. Those areas measure 87.17 and 70.86 luma levels higher than the regions predicted by simply translating the frontal pattern. These are observations through a real change of camera position, with the focal length fixed.

## Reproduce the selected build

The model and all construction imports are stable for the room test. The original shared assembly has not changed.

- [Module](study.py) `scenes.studies.star_glass.examples.orrery.study`. Calling `build(m)` uses `{"cut":"table","scale":"ink","readingDeg":34.6,"interior":"almanac"}`.
- Entry SHA-256 `d852607fcd31f7816e184315d4bf6fc9b865d05f98fba42c0ba6ade226518333`.
- [All 15 local builder imports](identity.py), including `rays.py`, SHA-256 `a3e68895272ff63d0042a092feb5dc2a0c1fafee771839d245030c7939e0f9a9`.
- [Exact mounted imports](mounted.json) include 36 Studio Python files with paths and individual SHA-256 values. Sorted JSON dictionary digest `33b566cb57ef81a0377c8de013d556d5def66ef4e7560f8f2f3694eeb7bb2666`. Use `python -B -m scenes.studies.star_glass.examples.orrery.identity --mount` in the prepared interpreter. The mounted check uses a clean Blender process and writes no files. The [inherited entry point](../vitreous/study.py) is unchanged at `2bf3f47b59aec2995f0f5f060456fe7eea3f9af21df2bfcaf1562ca3cea03bfb`.
- Exterior at 34.6° `7044fee29a183c0b4ad8e41980fca266f08f029aadc6936cdcabfc15cb004077`, identical to the held build. Total 605 children, 604 named pieces, 180 in the optics, 463,638 interior triangles. Continuous sweep clearance at least 0.29861 mm. The three contact beds touch the original inside wall at 33, 35 and 35 vertices.
- In the [cold return](INVESTIGATION.md#can-equal-glass-balls-look-different-in-size), a first attempt missed the lip. The revised orientation has 7.61 percent of predicted bright paths under the lip at the centre, 13.41 and 0.69 percent at the flanks.
- Eight links seat on **both** cups. Four paths have a real break. The [metal clears its glass](INVESTIGATION.md#would-a-real-link-read-better-than-two-clock-hands) by at least 0.09845 mm. The 24 short hands of the planning version were not rendered. The deeper seat is now dark around two fine polished lands. A clear droplet covers every first and third small window. Both primary emitting volumes and their source powers are carried over from the [shaded pair](plates/eclipse-0615-off-desk.webp). The five large markers now concentrate the amber light at their bores. [Inspect the bridge](index.html#span) and [one joint](index.html#join).
- The [depth test](depth.py) uses the left and right light centres to triangulate the depth through the shell, with an independent comparison against the designed positions. All six photographed targets pass the depth and relative shift checks in the [three poses](index.html#move).

## Check the evidence

Run `python -X utf8 -B -m scenes.studies.star_glass.examples.orrery.diagnostics` from Studio to check the delivered files. Add `--raw` only when all 41 original PNGs and their exposure receipts are present in scratch. Both checks are read-only. Use the separate [gallery audit](README.md) to replay the main optical measurements.

All 32 gallery plates and nine diagnostic plates passed the native comparison. Together the WebPs occupy 13,361,858 bytes. The SHA-256 of their relative paths and digests, encoded as a sorted JSON dictionary, is `2241a15308e9494fc2ab08bbd4b6ab6f42eef7ebef7238ed91623eb900c58f5a`. Across exposures, the largest mean absolute luma error was 0.8978 and the largest 99th percentile was 3.35 on a 0–255 scale. Maximum registration error was 0.00175 px.

The full history, including rejected studies and intermediate tests, is available in [the investigation](INVESTIGATION.md).
