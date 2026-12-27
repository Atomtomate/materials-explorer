# Atlas · Investigation trail

[Follow the illustrated progress](progress.html) · [Build guide](AGENT-GUIDE.md) · [Interactive comparisons](index.html) · [Chronology and commands](README.md)

The open folio went through several unsuccessful repairs before we settled on R. Follow the [paper tests](progress.html#tests), [leather attachment](progress.html#leather) or [silk route](progress.html#marker) in pictures. The notes below record what changed and why. Only tests explicitly identified as controlled pairs hold the other inputs fixed.

## Why did the original read as a diagram?

**Observed.** The [original spread](original.webp) used separate meshes for rules and stars. They cast little shadows on the paper. Short bars occupied the spaces for notes. In the [first room pass](first-pass.webp) the light links almost vanished and the two plates lost their hierarchy.

**Decision.** Project the copper, blue and black engraving onto the actual curved sheet by measured row lengths. Keep a clear inner margin for the marker. Give the twelve-star chart a lantern and the projected spiral an observing dome. Keep the two lettered observations registered to the stars. [Plate generation](plates.py) and [the two editions](README.md#settings-and-saved-examples) explain the fictional measurements.

## Can one distinguish the leaves at room distance?

| [One lifted tip](block.webp) | [Too much air](sprung.webp) | [Two distinct overlaps](desk-r.webp) |
| --- | --- | --- |
| ![Engraved atlas with a flush front edge](block.webp) | ![Upper leaves separated by long black gaps](sprung.webp) | ![The right page catches light above a second, smaller overlap](desk-r.webp) |

**Observed.** The [first guard](guard.webp) obscured most of the blue strip, but repeated mottling and horizontal bands made the lower stack look solid. Smoothing those bands and turning a single [right tip](block.webp) made the surface quieter without revealing much paper. The [first separated sheets](sprung.webp) created visible overlaps at both ends. Uniform dark gaps made the top few sheets appear suspended.

**Inference and change.** The outline needed several independent end positions. Each side now has 114 individually closed leaves and six more relaxed ones. Vary pressure along the cut. Lift one short span on the left and share some of the right-hand turn with the sheet beneath. Keep a thin physical cut on the two-sided printed sheet. Compare the [current crop](room.webp) with the historical images above. These successive changes include lighting transport through paper and cannot isolate a single parameter.

## Does additional geometry help?

The early [sparse](sparse-l.webp) and [dense](grid-l.webp) renders share a 128 mm field, 816 px width, 16 samples, 06:15 lighting, seed 23, AgX, +1 EV and a single unprinted matte finish. The dense test samples the free edge every 1 mm, the sparse test every 4 mm. Both omit the separate fibre and selvage ends. Both retain every leaf and the dense region at the fold. This pair used covering L before the joint study. Its count goes from 999,676 to 2,811,880 triangles. The M, N and P designs with the small ends and fitted cover evaluate to 2,906,664 triangles. The additional right-hand corner sampling in R brings that total to 3,078,120. The [current sparse](coarse.webp) and [current dense](lift.webp) pair and the current numerical checks use R.

In the L trial I compared the two projected mesh profiles with 2,049 samples of the analytical 64 mm rim. The RMS vertical error fell from 0.608 to 0.135 px and the peak from 1.848 to 0.423 px. The closer grid preserves the small nicks in the edge. Both images still show the same overlapping tips, even under a single matte finish. The larger effect came from separating sheets. See the [reported values and decision](README.md#controlled-comparisons).

## What did the paper treatment change?

On the N binding, the [earlier stock](previous.webp) and [revised stock](stock.webp) keep ink, geometry and lighting fixed. The second version reduces the broad margin stain and modulates relief and diffuse transmission with the formation of the sheet. The [opaque control](opaque.webp) disables only thin-wall scattering on the two printed leaves. All three are native 864 px views across 151 mm at 16 samples, seed 23 and +1 EV.

The strongest change is a reduction in the brown spotting below the blue margin rule. Turning scattering on changed the mean level under the lifted edge from 190.62 to 192.30 and the clear margin above from 211.07 to 208.15. The effect is small compared with the change in outline between the early solid block and the lifted sheets. Keep the subtle response and judge separation with the matte pair.

Use the [measured comparison](README.md#controlled-comparisons) and the [research notes](README.md#what-makes-the-sheet-look-like-paper) together. The tonal differences measure rendered display values. They cannot establish a real paper’s scattering coefficient. Only the exposed plates carry ink. The reverse side can show the same impression mirrored.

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

**Look again.** Compare [the old attachment](shoulder.webp), [the fitted attachment with the old finish](hide.webp) and [the final calf](hinge.webp) at a fixed 78 mm gate. Then inspect [the left return](joint.webp) obliquely. The endband and ribbon remain useful landmarks. The intermediate comparison keeps the previous leather. Minor changes to the paper are present in this generation.

## How can the leather fit and still show through the lining?

At the 33 mm field width, [M’s oblique view](lining-before.webp) showed a small red line just under the last blue thread. A ray at X = −17.60 mm, Z = 143.10 mm found the leather at Y = 8.479 mm and the lining at 8.431 mm. The substrate came through by about 0.048 mm. The five-panel leather test had passed because it checks the covering alone.

The [revised N shoulder](squared.webp) matches the bevel on the inner board edge, ends the lining at |X| = 17.55 mm, and adds a woven surface in the hollow. Camera, light, exposure, seed 23, output size and 14 samples are held constant. The red line is gone. The new clearance check samples the actual lining above both shoulders at seven depths and 88 X positions per side. The underside is intentionally seated against the cover. The visible face stayed at least 0.78013 mm above the cover in [1,232 samples](measurements.json).

## How much grain belongs in book leather?

Studio’s [museum checks](../../../other-checks.md) separate local pale wear from broad dye variation. The [first leather](scale-grain.webp) and [smoother surface](joint-before.webp) hold the J geometry fixed. The dark polygonal boundaries in the first were too regular. The second lost much of the grain between individual pores and long creases.

For M, [bookcalf](finishes.py) uses the [saddle and oxblood recipes](../../../library/materials/manifest.json) for the 0.67 mm scale and dye. The existing surface map contains tooling for another panel. I built the compression, wax and local nap separately, keeping all five pieces in book coordinates. The skin on [the N shoulder](squared.webp) still looked quite crackled even at a point where the hide would stretch. An independent review found that the turned shoulder reads even in the smoother control. I reduced the strength of the compressed grain from 0.30 across the whole cover to 0.245 on the board and 0.095 across the thin return. An 11 mm transition preserves the fine pores on both. The rubbed strip now follows the asymmetric grip on the cap. The surface does not reproduce measured leather reflectance.

Compare [smooth leather](hide.webp) and [book calf](hinge.webp) on the same P construction. Only the shader changes. Look at how the broad highlight breaks into finer ridges and at the softer reflection over the stretched lip.

## Why did a closed shoulder look patched?

| [N · Visible patch](squared.webp) | [O · Rejected repair](trial-return.webp) | [P · Fitted return](joint.webp) |
| --- | --- | --- |
| ![A squared patch in the leather reflection past the gilt lines](squared.webp) | ![Smoother highlight on an otherwise defective turn](trial-return.webp) | ![A continuous highlight on the worn leather curving from board to spine](joint.webp) |

**Observed.** A nearly rectangular change in reflection began at the ends of both gold lines in [N](squared.webp). The board and the cap shared positions. Their corner normals differed by 26.566° at the two groove endpoints on the left. The colour mask also depended on depth into the radius. A 0.16 mm recess there could move it laterally by about 1.38 mm.

**Trial O.** I eased out the pressed recess, continued the board’s surface directions into the cap, and moved the dark wear off the groove onto the actual hinge. The [first return](trial-return.webp) looked smoother but pulling its horizontal edges inwards produced 217 overlap candidates. The three-dimensional test found no penetration. Some triangles lying flat at heights 2 and 7 mm had reversed their direction and overlapped other faces in their plane. I rejected this version. To repeat O on a disposable working copy, replace the one line beginning `z += .14` in `cover.back` with `z -= .34*a*(2*f-1)**4*4*fade*(1-fade)`, then run `python -B -m scenes.studies.atlas.check_joint`. The current test will reject the flat foldover.

**Final P.** Keep the two flat landings concentric and let only the face swell by up to 0.14 mm. The [final return](joint.webp) has a continuous reflection past the ends of the gold lines. The three versions share the 33 mm gate at 832 px, 14 samples, seed 23, 06:15 lighting and +1 EV. The comparison combines changes to the profile, normals and hide. The nearby lining is unchanged. The [audit](check_joint.py) now checks 1,791 flat triangles for orientation and compares the two sets of shading normals along the turn. All eight groove endpoints agree within 0.1°. At the outer edges of the turn, the largest remaining difference is 2.242°. No overlap candidates remain. See [measurements](measurements.json).

## Which exposed fibres to keep?

The [first thin cut](cut-before.webp) had a few tooth-like ends. The later [13.6 mm field in N](splinters.webp) shows narrow but bright, angular white spikes along the left edge and centre. In the [final cut](fibre.webp), I varied how much the longer ends broke off, reduced the lift and brightness of their tips and narrowed the largest bundles. Both 832 px renders use 18 samples at 06:15 with seed 23 and +1 EV. The paper shape and the 1,282 left and 1,279 right roots remain fixed. The fine feathering survives best near the right of this field. Leather also changed elsewhere in the scene. The cut still approximates a torn edge with short, tapered bundles. Its silhouette follows the mesh between nicks.

## Where does the marker attach?

| [A strip on the chart](early-binding.webp) | [A weave that buckled](hinge-before.webp) | [Attachment at the head](head.webp) |
| --- | --- | --- |
| ![Broad blue strip ending halfway down an early chart](early-binding.webp) | ![Herringbone silk dissolves into wavy stripes beside the fold](hinge-before.webp) | ![Ribbon folded behind the striped thread at the far end](head.webp) |

The baseline marker crossed 32 polygon pairs, including 11 against a sheet and two against a gathering. The [early binding](early-binding.webp) still gave a weak sense of where the ribbon began. The first full route wound over the leather cap. That would fasten the ribbon to the part moving away from the paper.

The [rear view](head.webp) shows the marker coming from the underside of the raised lining and bending behind the endband. The first version of that bend doubled through itself. Moving the lateral turn beyond the back of the cord eliminated the intersection. The free length passes over the paper, into a guard on the [tucked route](room.webp), over the board, onto the desk and down to a [notched tip](whole.webp). The [exposed route](exposed.webp) is wider and has no guard. These are two complete routes.

The whole marker goes through the intersection tests. Only its free length should sit above the printed leaf. A downward ray from the glued section would falsely report that it was below the page. The attachment gets a separate proximity check. See [measurements](README.md#measured-evidence).

## Which leaves should touch at 18×?

| [P · Too many lifted tips](corner-p.webp) | [Q · Better weight](corner-q.webp) | [R · Selected](corner-r.webp) |
| --- | --- | --- |
| ![Several equally raised page tips separated by deep gaps](corner-p.webp) | ![Rounded page tips resting closer together, with a pinched printed rule](corner-q.webp) | ![A separate raised tip above a second curled leaf on the stack](corner-r.webp) |

**Method.** Read [the assembled room trial](index.html#turn) at two scales. The three printed desk views cover the same 790 × 352 px at the original 1,664 px room width. The 18× views are a fresh 1,656 × 1,152 px exposure through the [registered gate](../../edition/inspection/targets.json). They show the right-hand corner against the lamp base. Each set uses the same full three-object scene, 06:15 lighting, seed 23, AgX Medium High Contrast, +1 EV and denoising. The printed trials used the shared Cycles launcher on a GTX 980 Ti with CUDA, 192 px tiles, 12 samples at the desk and 28 at 18×. The separate matte pair used 28 samples on CPU, with one constant rough, unprinted material for the leaves and cuts. Compare within each pair.

The [eight camera and mesh records](evidence/corner-trials.json) include output checksums and triangle counts for the named right-hand meshes alone. Each trial loaded its own atlas into the shared job. The source fingerprint identifies that job before the substitution. It varied while work on the shared room continued. These assembled views support a visual comparison of the corner. Use the separate grid and material pairs for measurements of one change in isolation.

1. **P · [desk](desk-p.webp) and [18×](corner-p.webp).** At normal size several tips stood out. Magnification revealed straight cuts meeting on one vertical line and long black gaps between several layers. In the [matte control](matte-p.webp) the same gaps persist. The repeated shape came from independent heights with almost identical end positions.
2. **Q · [desk](desk-q.webp) and [18×](corner-q.webp).** I sampled more closely near the two outer cuts, softened the corner radii and projected the offset cuts along their own curved normals. The right compressed group grew from 702,240 to 873,696 evaluated triangles. The upper sheets retained the 175 × 144 grid, moving stations towards the corner. A lower supporting curve gathered four leaves over the stack. The first low placement crossed the compressed group in 22 polygon pairs. Redistributing up to 0.087 mm of air under that group resolved the crossings. In the [settled matte version](matte-q.webp) two gaps remained. The printed version exposed two weaknesses. The second opening almost disappeared at desk distance, and the blue and gold rules narrowed sharply as the sampled rows converged.
3. **R · [desk](desk-r.webp) and [18×](corner-r.webp).** Keep the four lower contacts and let the next page follow a little of the top leaf. Raise the last corner by 3.153 mm relative to Q, and vary the cut by fractions of a millimetre. Confine the longitudinal concentration of sample positions to the final 10 mm. The small gilt mark and blue rule become easier to distinguish at the bend. The upper lip catches the light separately from its neighbour. R is the selected design in [profile.py](profile.py) and [leaves.py](leaves.py).

**Results.** Peak sampled opening under the second loose leaf increased from 1.592 mm in Q to 2.847 mm in R. Under the top leaf the maximum is 7.498 mm. The minimum positive clearance between the five lower free layers is about 0.0026 mm. These numerical clearances model paper in near contact. They do not predict friction or sheet stiffness. The [three fit reports](measurements.json) retained the same seats, marker, neighbouring clearances, hinge and lining. Only right-hand cut and wrap measurements changed from P. No penetrating leaf pairs remained. The P, Q and R exposures change multiple shape parameters together. The separate grid trial isolates the effect of geometry density.

## Which details survive a change of viewing distance?

Use the [matched left-chart control](control.webp) and [final](room.webp). The early 55 / 113 comparison used different resolutions and sample counts. Discard that comparison. The replacement uses identical camera, rig, sampling and Lanczos reduction at 560, 360 and 240 px. [Values and limits](README.md#controlled-comparisons) distinguish a visible figure from legible text.

Compare the [smoother leather](hide.webp) and [revised leather](hinge.webp) at a fixed joint. Separate pore and crease fields break the broad highlight beside the gilt. Look for actual shape at whole-book scale, a change of finish at the foot and isolated detail at macro scale. The [twenty-section](fine.webp) and [twelve-section](sewn.webp) tests change section count alone. The [indigo edition](indigo.webp) deliberately combines three finishes.

## What was checked in the saved study?

I checked all 29 pictures and 14 links into the interactive viewer on the [illustrated progress page](progress.html). It loaded offline at 320, 390, 820 and 1,440 px.

[Paper](../../../concepts/index.html#q=paper), [leather](../../../concepts/index.html#q=leather) and [attachments](../../../concepts/index.html#q=attachments) now lead back here without naming the atlas. Before adding the links, the first and last searches returned nothing. Leather returned general texture advice. The [catalog checks](catalog-check.cjs) follow the returned evidence request to one topic and check the paired images on disk. Run `node --test scenes/studies/atlas/catalog-check.cjs` from Studio. Short searches and design briefs both use [the same matcher](../../../concepts/matcher.js).

I opened the interactive study offline at widths 1,440 and 390. The [browser checks](browser.cjs) exercised 16 comparisons, eight native views and 36 distinct images, with five examples, eight settings, divider keys, view restoration, JSON download and navigation to the object table. The viewer shows saved trials. Editing settings alone does not produce a new rendering.

During the P run, some Windows Cycles processes returned errors. I repeated incomplete views, including the night spread. The fine-line control and the complete ribbon view returned errors after their files had been written. I reopened the PNGs and re-encoded all 17 P views with the same Pillow WebP settings. The bytes matched each corresponding WebP in this folder. This establishes file integrity. It does not explain the process exits.

The first printed corner comparison on CUDA had intermittent launch timeouts. I used the shared [queued launcher](../../../cycles_device.py) and 192 px tiles, then repeated all three printed corner views and all three desk views with those settings. Each successful log named the same CUDA card. These tests leave the device preference unchanged outside each process.

I repeated the file check after installing R. The ten refreshed proofs and all eight assembled desk, corner and matte trials matched the bytes of their fresh WebP encodings. The installed Python sources also matched the R trial byte for byte.
