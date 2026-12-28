# Atlas · Investigation trail

[Follow the illustrated progress](progress.html) · [Build guide](AGENT-GUIDE.md) · [Interactive comparisons](index.html) · [Chronology and commands](README.md)

The open folio went through several unsuccessful repairs before we chose the U cut. Compare the [short overlaps and fine fibres](progress.html#edges). Follow the [paper tests](progress.html#tests), [leather attachment](progress.html#leather) or [silk route](progress.html#marker) in pictures. The notes below record what changed and why. Only tests explicitly identified as controlled pairs hold the other inputs fixed.

## Why did the original read as a diagram?

**Observed.** The [original spread](original.webp) used separate meshes for rules and stars. They cast little shadows on the paper. Short bars occupied the spaces for notes. In the [first room pass](first-pass.webp) the light links almost vanished and the two plates lost their hierarchy.

**Decision.** Project the copper, blue and black engraving onto the actual curved sheet by measured row lengths. Keep a clear inner margin for the marker. Give the twelve-star chart a lantern and the projected spiral an observing dome. Keep the two lettered observations registered to the stars. [Plate generation](plates.py) and [the two editions](README.md#settings-and-saved-examples) explain the fictional measurements.

## Can one distinguish the leaves at room distance?

| [One lifted tip](block.webp) | [Too much air](sprung.webp) | [Two distinct overlaps](desk-r.webp) |
| --- | --- | --- |
| ![Engraved atlas with a flush front edge](block.webp) | ![Upper leaves separated by long black gaps](sprung.webp) | ![The right page catches light above a second, smaller overlap](desk-r.webp) |

**Observed.** The [first guard](guard.webp) obscured most of the blue strip, but repeated mottling and horizontal bands made the lower stack look solid. Smoothing those bands and turning a single [right tip](block.webp) made the surface quieter without revealing much paper. The [first separated sheets](sprung.webp) created visible overlaps at both ends. Uniform dark gaps made the top few sheets appear suspended.

**Inference and change.** The outline needed several independent end positions. Each side now has 114 individually closed leaves and six more relaxed ones. Vary pressure along the cut. Lift one short span on the left and share some of the right-hand turn with the sheet beneath. Keep a thin physical cut on the two-sided printed sheet. Compare the [current crop](room.webp) with the historical images above. These successive changes include lighting transport through paper and cannot isolate a single parameter.

If separate sheets look fused, compare [too much averaging](evidence/edge-s-18-0615-off.webp) with [short, distinct overlaps](evidence/edge-u-18-0615-off.webp). Reduce repeated offsets shared by entire sections before smoothing individual ends. Keep the two tapered shadows under the loose tips. [Measurements of neighbouring sheet edges](#how-should-neighbouring-sheet-edges-meet).

## Does additional geometry help?

The early [sparse](sparse-l.webp) and [dense](grid-l.webp) renders share a 128 mm field, 816 px width, 16 samples, 06:15 lighting, seed 23, AgX, +1 EV and a single unprinted matte finish. The dense test samples the free edge every 1 mm, the sparse test every 4 mm. Both omit the separate fibre and selvage ends. Both retain every leaf and the dense region at the fold. This pair used covering L before the joint study. Its count goes from 999,676 to 2,811,880 triangles. The M, N and P designs with the small ends and fitted cover evaluate to 2,906,664 triangles. The additional right-hand corner sampling in R brings that total to 3,078,120. T and U retain that count. The [current sparse](coarse.webp) and [current dense](lift.webp) pair use the same sampling scheme with U’s cut.

In the L trial I compared the two projected mesh profiles with 2,049 samples of the analytical 64 mm rim. The RMS vertical error fell from 0.608 to 0.135 px and the peak from 1.848 to 0.423 px. The closer grid preserves the small nicks in the edge. Both images still show the same overlapping tips, even under a single matte finish. The larger effect came from separating sheets. See the [reported values and decision](README.md#controlled-comparisons).

## What did the paper treatment change?

On the N binding, the [earlier stock](previous.webp) and [revised stock](stock.webp) keep ink, geometry and lighting fixed. The second version reduces the broad margin stain and modulates relief and diffuse transmission with the formation of the sheet. The [opaque control](opaque.webp) disables only thin-wall scattering on the two printed leaves. All three are native 864 px views across 151 mm at 16 samples, seed 23 and +1 EV.

The strongest change is a reduction in the brown spotting below the blue margin rule. Turning scattering on changed the mean level under the lifted edge from 190.62 to 192.30 and the clear margin above from 211.07 to 208.15. The effect is small compared with the change in outline between the early solid block and the lifted sheets. Keep the subtle response and judge separation with the matte pair.

Use the [measured comparison](README.md#controlled-comparisons) and the [research notes](README.md#what-makes-the-sheet-look-like-paper) together. The tonal differences measure rendered display values. They cannot establish a real paper’s scattering coefficient. Only the exposed plates carry ink. The reverse side can show the same impression mirrored.

For a stack of paper, test [contact between neighbouring sheets](#how-should-neighbouring-sheet-edges-meet) before altering the surface. Too much averaging made [several edges merge](evidence/edge-s-18-0615-off.webp). Look at [a thinner rim with fine ends](evidence/edge-u-cut-0615-off.webp) and check [the fibre test](#what-survives-a-closer-look-at-a-fibre) if the edge looks like card.

## What did the macro reveal about the edge?

In the [earlier lip](lip-before.webp) the smooth silhouette was continuous over long stretches. I introduced local nicks, small displacements and clusters of tapered fibre ends anchored inside the cut. Check the [65 mm lip](lip.webp), [56.5 mm corner](tips.webp) and [13.6 mm cut](fibre.webp) separately. At the right tip, a common hard stop in the old curvature produced a kink across the entire lower block. The final curve eases into a flat landing before the corners wear back. At a [closer scale](cut-before.webp) a few of the early clusters resembled sharp teeth and the pulp map looked blocky. I thinned those bundles, sampled the actual rim and softened the map interpolation, adding procedural detail below the sampling interval. This is a geometric approximation of a cut edge. It does not model individual fibres throughout the paper.

## Which binding failed the photographic comparison?

| [J · Central post](joint-before.webp) | [K · First hollow](deep.webp) | [P · Two shoulders](hinge.webp) |
| --- | --- | --- |
| ![Striped cord droops towards a block between two leather boards](joint-before.webp) | ![Steep arch with a conspicuous blue inner surface](deep.webp) | ![Warm lining under a broad arch joining two red leather shoulders](hinge.webp) |

Use [the reference procedure](REFERENCES.md) before judging the result. The eye-level trials J, K and L share the same 78 mm gate, 960 px width, 14 samples, seed 23, 06:15 light, +1 EV and desk. They compare three constructions. More than one dimension or finish changed.

| Pass | Visible result | Decision |
| --- | --- | --- |
| [H](hinge-before.webp) | Square block under the striped cord, outlined leather cells, wavy bands at the top of the marker | Taper the ends, revise material response and attenuate periodic detail at grazing angles |
| [I](turned.webp) | Softer hide, two suspended red hooks and mirrored page ends | Turn the hooks under, vary the page setbacks |
| [J](joint-before.webp) | The cord still dips to a tiny central post and the page halves still meet vertically | Reject this arrangement after inspecting real bindings. A hollow back has two joints. |
| [K](deep.webp) | The opening is now real. Blue lining is conspicuous in a high, dark arch. Centre height 16.66 mm over a 30 mm span | Widen the back, reduce the rise and warm the lining |
| [L](shoulder.webp) | The paper lifts above the case. Alternating thread turns follow the upper curve. Centre height 14.36 mm over 36 mm. | Keep the two hinged shoulders. The inside of the hollow remains smoother and more symmetrical than a heavily worn book. |

For L, [fit.py](fit.py) tests 25 longitudinal rays at 1 mm spacing from −12 to +12 mm, 11 mm above the desk. All pass through. The printed opening and outside edges of both boards retain their positions. The inner board edges moved apart from ±2 to ±17 mm. This movement replaces the central post with a flexible spine while keeping the envelope fixed.

## How does leather attach to a board at a flexible joint?

**Observed.** [The broad opening](wide-back.webp) read well from the room. At the [left shoulder](shoulder.webp) the little leather cylinder ended abruptly. Its mushroomed tip crossed the board edge while the web behind it fell short. At local Z = 149.70 mm, the radius of the segmented board starts near |X| = 19.28 mm and the web ended at 18.30 mm. The resulting 0.98 mm shortfall is an estimate on that section. At Z = 149.024 mm the cylinder centre ended at |X| = 19.00 mm against an edge near 18.57 mm. A wider roll would hide the mismatch.

**Construction.** I treated this as a new flexible attachment, following Studio’s [mechanical joint study](../../../reflections/joints.md) and [matched contour method](../../../reflections/contact.md). The [binder’s turn-ins](REFERENCES.md) wrap the same leather around both edges. In [cover.py](cover.py) the 6 mm inner radius, pressed lines and two cap returns take their stations from the board profile. The caps form the turned ends of the covering. Their underside pares down over the hollow. The gilt fillets stop before the flexing part.

**Failed trials.** An exact seam was insufficient. A crease driven by the expanding strip width doubled back beneath the cap. A first change left 38 triangle pairs penetrating one another, all between the last two rows. Driving the bend at fixed local X and spacing the final turn more evenly removed those crossings.

**Measured.** The [joint test](check_joint.py) evaluates the two boards, flexible back and two turned caps. Eight shared boundaries comprise 928 edges with an exact coordinate match. An isolated copy joined at coincident vertices has 14,112 vertices, 42,330 edges, 28,220 triangles and an Euler characteristic of 2. There were no open edges, reversed edges or detected penetrations. The bound object retains its separate part identities. This tests static continuity. It does not predict the stresses of opening or the adhesive strength.

**Look again.** Compare [the old attachment](shoulder.webp), [the fitted attachment with the old finish](hide.webp) and [the final calf](hinge.webp) at a fixed 78 mm gate. The endband and ribbon remain useful landmarks. The intermediate comparison keeps the previous leather. Minor changes to the paper are present in this generation.

At 33 mm across, follow the highlight past the ends of the gilt lines in [the squared return](squared.webp) and [the fitted one](joint.webp). Both finish and shape changed. A smoother highlight hid folded triangles in an intermediate repair. [Inspect the rejected fold](#why-did-a-closed-shoulder-look-patched) before accepting a seam. Check [the visible face over the joint](#how-can-the-leather-fit-and-still-show-through-the-lining) separately from the cover itself.

## How can the leather fit and still show through the lining?

At the 33 mm field width, [M’s oblique view](lining-before.webp) showed a small red line just under the last blue thread. A ray at X = −17.60 mm, Z = 143.10 mm found the leather at Y = 8.479 mm and the lining at 8.431 mm. The substrate came through by about 0.048 mm. The five-panel leather test had passed because it checks the covering alone.

The [revised N shoulder](squared.webp) matches the bevel on the inner board edge, ends the lining at |X| = 17.55 mm, and adds a woven surface in the hollow. Camera, light, exposure, seed 23, output size and 14 samples are held constant. The red line is gone. The new clearance check samples the actual lining above both shoulders at seven depths and 88 X positions per side. The underside is intentionally seated against the cover. The visible face stayed at least 0.78013 mm above the cover in [1,232 samples](measurements.json).

## How much grain belongs in book leather?

Studio’s [museum checks](../../../other-checks.md) separate local pale wear from broad dye variation. The [first leather](scale-grain.webp) and [smoother surface](joint-before.webp) hold the J geometry fixed. The dark polygonal boundaries in the first were too regular. The second lost much of the grain between individual pores and long creases.

For M, [bookcalf](finishes.py) uses the [saddle and oxblood recipes](../../../library/materials/manifest.json) for the 0.67 mm scale and dye. The existing surface map contains tooling for another panel. I built the compression, wax and local nap separately, keeping all five pieces in book coordinates. The skin on [the N shoulder](squared.webp) still looked quite crackled even at a point where the hide would stretch. An independent review found that the turned shoulder reads even in the smoother control. I reduced the strength of the compressed grain from 0.30 across the whole cover to 0.245 on the board and 0.095 across the thin return. An 11 mm transition preserves the fine pores on both. The rubbed strip now follows the asymmetric grip on the cap. The surface does not reproduce measured leather reflectance.

Compare [smooth leather](hide.webp) and [book calf](hinge.webp) on the same P construction. Only the shader changes. Look at how the broad highlight breaks into finer ridges and at the softer reflection over the stretched lip. If the highlight still ends in a straight line, check [how the leather meets the support](#how-does-leather-attach-to-a-board-at-a-flexible-joint) and [what happened at the end of the tooling](#why-did-a-closed-shoulder-look-patched).

## Why did a closed shoulder look patched?

| [N · Visible patch](squared.webp) | [O · Rejected repair](trial-return.webp) | [P · Fitted return](joint.webp) |
| --- | --- | --- |
| ![A squared patch in the leather reflection past the gilt lines](squared.webp) | ![Smoother highlight on an otherwise defective turn](trial-return.webp) | ![A continuous highlight on the worn leather curving from board to spine](joint.webp) |

**Observed.** A nearly rectangular change in reflection began at the ends of both gold lines in [N](squared.webp). The board and the cap shared positions. Their corner normals differed by 26.566° at the two groove endpoints on the left. The colour mask also depended on depth into the radius. A 0.16 mm recess there could move it laterally by about 1.38 mm.

**Trial O.** I eased out the pressed recess, continued the board’s surface directions into the cap, and moved the dark wear off the groove onto the actual hinge. The [first return](trial-return.webp) looked smoother but pulling its horizontal edges inwards produced 217 overlap candidates. The three-dimensional test found no penetration. Some triangles lying flat at heights 2 and 7 mm had reversed their direction and overlapped other faces in their plane. I rejected this version. To repeat O on a disposable working copy, replace the one line beginning `z += .14` in `cover.back` with `z -= .34*a*(2*f-1)**4*4*fade*(1-fade)`, then run `python -B -m scenes.studies.atlas.check_joint`. The current test will reject the flat foldover.

**Final P.** Keep the two flat landings concentric and let only the face swell by up to 0.14 mm. The [final return](joint.webp) has a continuous reflection past the ends of the gold lines. The three versions share the 33 mm gate at 832 px, 14 samples, seed 23, 06:15 lighting and +1 EV. The comparison combines changes to the profile, normals and hide. The nearby lining is unchanged. The [audit](check_joint.py) now checks 1,791 flat triangles for orientation and compares the two sets of shading normals along the turn. All eight groove endpoints agree within 0.1°. At the outer edges of the turn, the largest remaining difference is 2.242°. No overlap candidates remain. See [measurements](measurements.json).

## Which exposed fibres to keep?

The [first thin cut](cut-before.webp) had a few tooth-like ends. The later [13.6 mm field in N](splinters.webp) shows narrow but bright, angular white spikes along the left edge and centre. In the [final cut](fibre.webp), I varied how much the longer ends broke off, reduced the lift and brightness of their tips and narrowed the largest bundles. Both 832 px renders use 18 samples at 06:15 with seed 23 and +1 EV. The paper shape and the 1,282 left and 1,279 right roots remain fixed. The fine feathering survives best near the right of this field. Leather also changed elsewhere in the scene. The cut still approximates a torn edge with short, tapered bundles. Its silhouette follows the mesh between nicks.

On the opposite leaf the problem reappeared at 42×. Compare [wide tips](evidence/edge-t-cut-0615-off.webp) with [narrower ends](evidence/edge-u-cut-0615-off.webp). Thinning and dimming the last sections of the fibres reduced bright teeth without changing any page shape. [Read the 42× test](#what-survives-a-closer-look-at-a-fibre).

## Where does the marker attach?

| [A strip on the chart](early-binding.webp) | [A weave that buckled](hinge-before.webp) | [Attachment at the head](head.webp) |
| --- | --- | --- |
| ![Broad blue strip ending halfway down an early chart](early-binding.webp) | ![Herringbone silk dissolves into wavy stripes beside the fold](hinge-before.webp) | ![Ribbon folded behind the striped thread at the far end](head.webp) |

The baseline marker crossed 32 polygon pairs, including 11 against a sheet and two against a gathering. The [early binding](early-binding.webp) still gave a weak sense of where the ribbon began. The first full route wound over the leather cap. That would fasten the ribbon to the part moving away from the paper.

The [rear view](head.webp) shows the marker coming from the underside of the raised lining and bending behind the endband. The first version of that bend doubled through itself. Moving the lateral turn beyond the back of the cord eliminated the intersection. The free length passes over the paper, into a guard on the [tucked route](room.webp), over the board, onto the desk and down to a [notched tip](whole.webp). The [exposed route](exposed.webp) is wider and has no guard. These are two complete routes.

The whole marker goes through the intersection tests. Only its free length should sit above the printed leaf. A downward ray from the glued section would falsely report that it was below the page. The attachment gets a separate proximity check. See [measurements](README.md#measured-evidence).

## Which leaves should touch at 18×?

| [P · Too many lifted tips](corner-p.webp) | [Q · Better weight](corner-q.webp) | [R · Two overlaps](corner-r.webp) |
| --- | --- | --- |
| ![Several equally raised page tips separated by deep gaps](corner-p.webp) | ![Rounded page tips resting closer together, with a pinched printed rule](corner-q.webp) | ![A separate raised tip above a second curled leaf on the stack](corner-r.webp) |

**Method.** Read [the assembled room trial](index.html#turn) at two scales. The three printed desk views cover the same 790 × 352 px at the original 1,664 px room width. The 18× views are a fresh 1,656 × 1,152 px exposure through the [registered gate](../../edition/inspection/targets.json). They show the right-hand corner against the lamp base. Each set uses the same full three-object scene, 06:15 lighting, seed 23, AgX Medium High Contrast, +1 EV and denoising. The printed trials used the shared Cycles launcher on a GTX 980 Ti with CUDA, 192 px tiles, 12 samples at the desk and 28 at 18×. The separate matte pair used 28 samples on CPU, with one constant rough, unprinted material for the leaves and cuts. Compare within each pair.

The [eight camera and mesh records](evidence/corner-trials.json) include output checksums and triangle counts for the named right-hand meshes alone. Each trial loaded its own atlas into the shared job. The source fingerprint identifies that job before the substitution. It varied while work on the shared room continued. These assembled views support a visual comparison of the corner. Use the separate grid and material pairs for measurements of one change in isolation.

1. **P · [desk](desk-p.webp) and [18×](corner-p.webp).** At normal size several tips stood out. Magnification revealed straight cuts meeting on one vertical line and long black gaps between several layers. In the [matte control](matte-p.webp) the same gaps persist. The repeated shape came from independent heights with almost identical end positions.
2. **Q · [desk](desk-q.webp) and [18×](corner-q.webp).** I sampled more closely near the two outer cuts, softened the corner radii and projected the offset cuts along their own curved normals. The right compressed group grew from 702,240 to 873,696 evaluated triangles. The upper sheets retained the 175 × 144 grid, moving stations towards the corner. A lower supporting curve gathered four leaves over the stack. The first low placement crossed the compressed group in 22 polygon pairs. Redistributing up to 0.087 mm of air under that group resolved the crossings. In the [settled matte version](matte-q.webp) two gaps remained. The printed version exposed two weaknesses. The second opening almost disappeared at desk distance, and the blue and gold rules narrowed sharply as the sampled rows converged.
3. **R · [desk](desk-r.webp) and [18×](corner-r.webp).** Keep the four lower contacts and let the next page follow a little of the top leaf. Raise the last corner by 3.153 mm relative to Q, and vary the cut by fractions of a millimetre. Confine the longitudinal concentration of sample positions to the final 10 mm. The small gilt mark and blue rule become easier to distinguish at the bend. The upper lip catches the light separately from its neighbour. The [profile](profile.py) keeps R’s bend in the later trials. See [the lower block](#how-should-neighbouring-sheet-edges-meet) for the next correction.

**Results.** Peak sampled opening under the second loose leaf increased from 1.592 mm in Q to 2.847 mm in R. Under the top leaf the maximum is 7.498 mm. The minimum positive clearance between the five lower free layers is about 0.0026 mm. These numerical clearances model paper in near contact. They do not predict friction or sheet stiffness. The [three R fit reports](evidence/fit-r.json) retained the same seats, marker, neighbouring clearances, hinge and lining. Only right-hand cut and wrap measurements changed from P. No penetrating leaf pairs remained. The P, Q and R exposures change multiple shape parameters together. The separate grid trial isolates the effect of geometry density.

## How should neighbouring sheet edges meet?

**Observation.** The top leaves in R cast the two shadows we wanted. At 18× the lower stack still had two conspicuous shelves, lit across their entire width in first light. In the [illustrated comparison](progress.html#edges), follow the right silhouette downwards, starting just under the second loose sheet.

| [R · Projecting sections](evidence/edge-r-18-0615-off.webp) | [S · Too much smoothing](evidence/edge-s-18-0615-off.webp) | [U · Final cut](evidence/edge-u-18-0615-off.webp) |
| --- | --- | --- |
| ![Two broad illuminated steps in the lower block](evidence/edge-r-18-0615-off.webp) | ![Groups of sheets blending into two wavy bands](evidence/edge-s-18-0615-off.webp) | ![Short uneven layers under a pair of turned leaves](evidence/edge-u-18-0615-off.webp) |

**Trial.** Vary the ends of the sheets under one lifted corner. Keep T and U identical except for the exposed fibres. [The same geometry in both](leaves.py) distributes the total height between paper and small positive gaps. The lower block, loose group, printed face and fibre bundles keep 873,696, 515,088, 49,764 and 35,812 right-side triangles respectively. The 175 × 144 printed grid is identical across R, S, T and U. No ink or shader changed. The cuts also differ in per-vertex tone, so this is not a one-parameter geometry test.

| Design | Contact change | Median horizontal offset at the corner | Jumps over 0.5 mm | Total vertical air |
| --- | --- | ---: | ---: | ---: |
| R | Each gathering shares a trim offset | 0.499 mm | 56 | 0.759 mm |
| S | Average heavily across neighbours, reduce pulp contrast | 0.109 mm | 0 | 0.466 mm |
| T and U | Reduce the shared offset first, retain more local variation | 0.218 mm | 3 | 0.564 mm |

Compare all 113 adjacent pairs of the 114 lower sheets at corresponding corner vertices. Horizontal distance uses local X and Z. The gaps use Y. S gave the smallest measured offsets. It also made several leaves read as a single rounded mass. **Reject S.** In T the end of one section has less influence on its neighbours. Across the handled right corner the blend towards a triangular average of up to nine leaves on each side falls from roughly 79% in S to 54% in T. The air allocation also changes. Two short tapered shadows remain above these lower layers. In T and U the largest foot openings are 7.544 and 2.867 mm. The cut is still fairly regular through the long centre span. The allocation of space is a static modelling choice.

**Look under both lights.** Each row below uses the same three-object room job before the study substitution, gate, Cycles 5.2.6 LTS, AgX Medium High Contrast at +1 EV, seed 23, 192 px tiles and queued CUDA. The registered views use 28 samples, the native desk crops 12. The 18× gate at (1450, 724, 92, 64) projects to 1,656 × 1,152 pixels. Maximum reprojection error was 0.00185 px. The desk crops measure 790 × 352 px at (828, 584) of the original 1,664 × 936 camera. There is no enlargement.

| Light and camera | R | S | T | U |
| --- | --- | --- | --- | --- |
| 06:15 · 18× | [R](evidence/edge-r-18-0615-off.webp) | [S](evidence/edge-s-18-0615-off.webp) | [T](evidence/edge-t-18-0615-off.webp) | [U](evidence/edge-u-18-0615-off.webp) |
| 00:00 · 18× | [R](evidence/edge-r-18-0000-on.webp) | [S](evidence/edge-s-18-0000-on.webp) | [T](evidence/edge-t-18-0000-on.webp) | [U](evidence/edge-u-18-0000-on.webp) |
| 06:15 · desk | [R](evidence/edge-r-desk-0615-off.webp) | [S](evidence/edge-s-desk-0615-off.webp) | [T](evidence/edge-t-desk-0615-off.webp) | [U](evidence/edge-u-desk-0615-off.webp) |
| 00:00 · desk | [R](evidence/edge-r-desk-0000-on.webp) | [S](evidence/edge-s-desk-0000-on.webp) | [T](evidence/edge-t-desk-0000-on.webp) | [U](evidence/edge-u-desk-0000-on.webp) |

In a 106 × 208 pixel strip starting at (1510, 800) of the 18× PNG, count rows with a single contiguous highlight longer than 30 px. At first light use 8-bit G > 200 and B > 160. At midnight use G > 109, B > 110 and absolute red-blue difference below 30 to avoid counting the orange wood. The first-light counts for R, S, T and U were 44, 13, 0 and 0. Under the lamp they were 22, 2, 0 and 0. At first light, lowering the green threshold by seven gives 48, 22 and 7 for R, S and T. This checks broad ledges only. Fewer bright pixels cannot distinguish careful compression from an over-smoothed corner.

**Decision.** Use T’s paper geometry, with U’s finer ends. In the room the visual change is concentrated at the right corner. Under the lamp the smaller of the two openings is much less conspicuous. Use [the edge comparison](index.html?view=edges) to judge from native views. The [paired records](evidence/edge-trials.json) retain the first R and T proofs. [All 19 exposures](evidence/edge-measures.json) include the control, settings, per-variant source hashes, WebP checksums and readings from original PNGs. The four recorded statistics for each projected length or offset are the 5th, 50th, 95th and 100th percentiles.

## What survives a closer look at a fibre?

| [R · Earlier edge](evidence/edge-r-cut-0615-off.webp) | [T · Teeth](evidence/edge-t-cut-0615-off.webp) | [U · Narrow ends](evidence/edge-u-cut-0615-off.webp) |
| --- | --- | --- |
| ![Smooth grey band along the lifted edge](evidence/edge-r-cut-0615-off.webp) | ![A group of bright triangles below the red ornament](evidence/edge-t-cut-0615-off.webp) | ![Thin, interrupted feathering against the shadow](evidence/edge-u-cut-0615-off.webp) |

**Why look closer?** The last few ends below the red ornament were pale dots in the 18× proof. Re-exposing the same part of the room at 42× revealed a group of bright teeth in T. R had a nearly polished strip. The 924 × 420 px gate covers (1500, 751, 22, 10) of the room, under first light with the same exposure, seed, device and 28 samples. The maximum registered error was 0.00354 px.

**Construction.** Keep T’s leaf positions and the same 1,279 right-hand fibre roots. In [U](fringe.py) reduce the added width on the two middle sections of each strand from at most 0.022 and 0.017 mm to 0.005 and 0.003 mm. Thin the outer blade, darken it slightly towards the end and gently turn the longest strands back towards the plane of the cut. In the 18× projection, of 213 roots across the first 1,250 columns, 47 ends extended more than one pixel below the rim in T. There are 29 in U. Only four extend more than two pixels, down from 18. The maximum drops from 3.60 to 2.16 px. The median projected width of the second cross-section falls from 0.75 to 0.49 px. These are geometric projections. Denoising, occlusion and sampling determine which strands actually show.

**Measure the blade.** Across the same 213 roots, take the longer of the two opposite vertex distances at the second cross-section, 26% along each strand. The median root width stays at 16.615 µm. Here is how the wider part changed.

| Width at the second section, µm | Median | 95th percentile | Maximum |
| --- | ---: | ---: | ---: |
| R | 18.412 | 43.711 | 54.169 |
| T | 27.669 | 60.279 | 86.909 |
| U | 19.281 | 42.188 | 52.820 |

The [historical paper study](https://www.nature.com/articles/s40494-021-00507-2) illustrates surface fibres with examples from 11 to 54 µm wide. That is a useful scale check. The photographs show selected surface fibres, whereas this model approximates small groups torn from a cut. Neither the distribution of exposed ends nor their reflectance can be inferred from those photographs.

To repeat the U measurement from Studio with the Blender module available, project the centres of the root rings into the 18× gate. Select them by their horizontal position before measuring in object space.

~~~python
import numpy as np
from scenes.trial import workshop as w, reading
from scenes.studies.atlas import fringe, leaves

front = leaves.grid(1, 1)[[2, 4, 3], -1].T.astype('f')
v, _ = fringe._ends(front, 1, True, np.random.default_rng(12872))
xyz = v.reshape(-1, 4, 4, 3)
p = xyz[:, 0].mean(axis=1) @ np.array(w.tilt(10)).T + np.array(reading.BOOK)
x = ((w.WIDTH/2 + w.FOCAL*p[:, 0]/(w.EYE.z-p[:, 2]))/w.WIDTH*1664 - 1450)*18
mid = xyz[(x > 0) & (x < 1250), 1]
assert len(mid) == 213
width = np.linalg.norm(mid[:, :2] - mid[:, 2:], axis=-1).max(axis=1)*1000
print(np.round(np.percentile(width, [50, 95, 100]), 3))
~~~

**Check the image.** In the first 500 columns of the 42× PNG, draw a strip along each projected rim before the light changes on the second sheet. Start at the first pixel centre at least two rows below the bottom edge and take nine consecutive rows. Compare display luma (0.2126 R + 0.7152 G + 0.0722 B) to the median of five rows starting ten pixels below the start of that strip, in the same column. Among 4,500 samples, 0 in R, 55 in T and 1 in U exceeded that shadow by 30 levels. At 15 levels the counts were 0, 89 and 8. At 50 they were 0, 26 and 0. The strongest remaining spot in U is near column 276. Several individual ends are still visible but the small bright triangles just below the ornament recede. The last part of the outer curl stays smooth because the stems stop before the sharpest turn. A few nearly straight segments remain between nicks.

**Thickness.** At the very tip (1496.79, 438.56 in the 18× view) the vertical cut shrinks from 0.151 mm in R to 0.104 mm in T and U. Projecting it on the local surface normal gives approximately 0.147 and 0.101 mm. Across 14 samples within 4 mm either way along the edge the revised median normal depth is 0.100 mm and the 5th percentile is 0.088 mm. Dragojević and colleagues found most measurements of blank edges of historical papers fell between 0.1 and 0.2 mm, with occasional thinner and thicker samples. See [the thickness section of their study](https://www.nature.com/articles/s40494-021-00507-2). This supports the order of magnitude of the modelled lip. It cannot establish the caliper of the fictional volume.

The width across the sloping cut on screen decreases from about 3.00 to 2.07 px at 18×. At the desk that is just 0.12 px. Look for an overlap and its tapered shadow there. The broad dark shape above the shadow is the underside turning away. Individual strands need the [42× view](index.html?view=ends).

## Which details survive a change of viewing distance?

Use the [matched left-chart control](control.webp) and [final](room.webp). The early 55 / 113 comparison used different resolutions and sample counts. Discard that comparison. The replacement uses identical camera, rig, sampling and Lanczos reduction at 560, 360 and 240 px. [Values and limits](README.md#controlled-comparisons) distinguish a visible figure from legible text.

Compare the [smoother leather](hide.webp) and [revised leather](hinge.webp) at a fixed joint. Separate pore and crease fields break the broad highlight beside the gilt. Look for actual shape at whole-book scale, a change of finish at the foot and isolated detail at macro scale. The [twenty-section](fine.webp) and [twelve-section](sewn.webp) tests change section count alone. The [indigo edition](indigo.webp) deliberately combines three finishes.

## What was checked in the saved study?

I checked all 36 pictures and 17 links into the interactive viewer on the [illustrated progress page](progress.html). It loaded offline at 320, 390, 820 and 1,440 px.

[Paper](../../../concepts/index.html#q=paper), [leather](../../../concepts/index.html#q=leather) and [attachments](../../../concepts/index.html#q=attachments) now lead back here without naming the atlas. Before adding the links, the first and last searches returned nothing. Leather returned general texture advice. The [catalog checks](catalog-check.cjs) follow the returned evidence request to one topic and check the paired images on disk. Run `node --test scenes/studies/atlas/catalog-check.cjs` from Studio. Short searches and design briefs both use [the same matcher](../../../concepts/matcher.js).

Try `{"concepts":{"task":"How do I attach leather to a panel?"}}` in `catalog`. Submit the matching check’s `evidence` value as the next input. Each section link beginning with `#` names a further experiment. Replace `objects.section` in the same request with the text after the hash to retrieve that single experiment. Resolve image links relative to the returned document URL.

I opened the interactive study offline at widths 320, 390, 820 and 1,440 px. The [browser checks](browser.cjs) exercised 19 comparisons, eight native views and 44 distinct images, with five examples, eight settings, divider keys, view restoration, JSON download and navigation to the object table. A fixed image height could stretch the lower desk pair on narrow screens. The viewer now preserves the aspect ratio and the test checks it across all four widths. The viewer shows saved trials. Editing settings alone does not produce a new rendering.

During the P run, some Windows Cycles processes returned errors. I repeated incomplete views, including the night spread. The fine-line control and the complete ribbon view returned errors after their files had been written. I reopened the PNGs and re-encoded all 17 P views with the same Pillow WebP settings. The bytes matched each corresponding WebP in this folder. This establishes file integrity. It does not explain the process exits.

The first printed corner comparison on CUDA had intermittent launch timeouts. I used the shared [queued launcher](../../../cycles_device.py) and 192 px tiles, then repeated all three printed corner views and all three desk views with those settings. Each successful log named the same CUDA card. These tests leave the device preference unchanged outside each process.

I repeated the file check after installing R. The ten refreshed proofs and all eight assembled desk, corner and matte trials matched the bytes of their fresh WebP encodings. The installed Python sources also matched the R trial byte for byte.

For U I checked all 19 native room crops against their capture records. I checked contour, contact, ink and marker fit across four U configurations, then matched all installed Python files with the tested U trial. The [ten local views](evidence/u-views.json) use the installed version. I decoded the images, checked the dimensions and CUDA log for each, and verified that saving each PNG at WebP quality 93, method 6, produced exactly the bytes used by the viewer. The [offline check](evidence-check.cjs) also verifies the eight earlier corner images, the 19 cut comparisons and the two selected source files. For the latter, it tolerates changes between Windows and Unix line endings.

Compare the two 18× views at [first light](index.html?view=edges) and [midnight](index.html?view=midnight). The [separate oblique view](tips.webp) shows the underside of the raised leaf and the smaller opening below. Both shadows narrow, but some lower sheets still run almost parallel along the centre of the foot. The [camera recipe](README.md#revisit-the-cut-in-a-later-room) reuses the saved crops in the current room. Rejected construction variants remain documented by images and measurements. They are outside the eight user controls.

I ran that recipe on the installed U book at 42× under first light. In the 924 × 420 px native PNG, 69 of 388,080 pixels changed by one level in a single channel from the isolated U trial. All others matched. The bright counts in the strip below the tip were again 8, 1 and 0 at the three thresholds. The [replay record](evidence/u-replay.json) distinguishes the two room inputs and PNGs. The agreement is specific to this gate, renderer and run.
