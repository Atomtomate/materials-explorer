# A pair of stars behind crystal

[Compare the interiors](index.html) · [Build guide](AGENT-GUIDE.md) · [Investigation](INVESTIGATION.md) · [Integration review](REVIEW.md)

This independent example uses the existing flinqué model as its starting point. Only the upper assembly's optical artwork and its new internal mounts are in scope. The room, rig, press, scale, outer lens, yoke and all previous galleries stay in their original locations. The two stars are luminous fixed targets. The vernier is the adjustable reference, independent of the room clock.

## What to inspect

Open the [original and the selected interior](index.html#model=almanac&light=0615-off&view=desk&compare=1&base=held) at the desk. Look first at the two different seats and the uneven glints on the wire. Follow the [two runs of seven](index.html#paper) down to the strip. At 2× and 390 px the broad light measures about 7.8 px across, the deeper one 6.9 px. Both covers are exactly the same size. [The room at first light](plates/almanac-0615-off-room.webp) keeps the pair and whole arc when reduced. The smaller points need the [closer view](index.html#phone).

[Switch to midnight](index.html#model=almanac&light=0000-on&view=pair&compare=1&base=held) to see the lower blue reflection shrink. Inspect the [same bead at 18×](index.html#fan) at first light. Panel follows an off-centre ray to the pressed foil and back out to the room. Switch off the overhead panel to find its contribution. [Measure the edge](index.html#edge) by sliding between the darker and lighter sides in the two photographs. Gap grazes the shade. Choose Core to see a section through the small luminous volume. [Move the eye](index.html#move) and find the crossing behind the fifteenth marker.

[The last small point](index.html#terminal) has a second fitting in its own module. I prefer the inclined end for both times at 2× and for the native room. At 240 px across the full room its shorter link makes the two last points merge. Inspect the [alternate globe at midnight](plates/terminal-0000-on-desk.webp) and [the six changed parts](terminal/README.md). The straight version is still the default in this folder. To see the extra reflection of the tiny light in the glass, compare [two glints on the shoulder](index.html#shoulder) in the 6× photographs. The [ray check](terminal/return_path.py) uses the local archive by default. Add `--grid 19 --raw` for the detailed test on native pairs.

The [builder identity and assembly checks](REVIEW.md) identify these particular inputs. The selected assembly has 604 named pieces, including 180 in the interior. The existing engraved scale and the 0–50° sweep are preserved. Three fitted beds carry the new dish on the back of the crystal.

## Try it locally

Use Studio as the working directory. Supply the original material dictionary within the room's upper-instrument collection. The return value is the same assembly root with a flat settings record. Invalid input is rejected before creation.

```python
from scenes.studies.star_glass.examples.orrery import study
root = study.build(m)
```

The selected construction uses `almanac`, `table`, `ink` and `34.6`. The inherited controls are `readingDeg` in tenths from 0 to 50, `scale` as `ink` or `brass` and `cut` as `table` or `prism`. The `interior` choice is local to this module. The baseline uses [the held builder](../vitreous/study.py) directly. Load each build in a fresh process. None of the files selects a new edition.

| Choice | What changes inside the same shell |
| --- | --- |
| [held](../vitreous/study.py) | The existing flinqué assembly, invoked separately. Its settings omit `interior`. |
| `vault` | A concave drilled plate and two rear feeds. |
| `rete` | Inclined pointer rule in front of the same plate. |
| `orbit` | A single working support ring through both seats, with three shielded light returns. |
| `lapped` | Exactly the orbit model with separate spherical normals on the face between the flared openings. |
| `spark` | Cut inclusions, axial feeds, twelve raised smaller tips and short windows in the transit lead. |
| `flute` | The same mounts, tips and lead. The two main balls contain small hot cores with miniature pressed mirrors. |
| `eclipse` | A raised shade on the deeper seat, two tapering reflectors, luminous volumes and one point behind the lead. |
| `chart` | The shaded pair with short metallic hands mounted below the raised chart points. |
| `almanac` | Two unequal rolled mirrors, gilded margins and a darkened left seat. The glass tips follow two runs of seven on the paper. Eight links reach across, four spans have gaps. Ten markers are clear and five collars glow close to the bore. |

This module does not switch the full room to another assembly. Every option retains the exterior bracket geometry, flinqué register, contacts with the press and dial settings. [The section through the 40](index.html#numerals) uses the actual inherited dial. Switch among all four strokes and remove the white on the drawing. The [mounting check](numerals.py) remakes that section from both fresh globe variants. The separate [numeral inspection](../vitreous/qa/joint/index.html) uses a precision recut. It shows where the opaque white enamel meets the floor and walls of the blue pocket. The intended joint is fused during a second firing. The illustration cannot establish bond strength. The link beside each saved setting points to its builder. Load the settings for the original into the held builder and the others into `orrery.study`.

## Reproduce the test

These examples use the prepared interpreter with Blender 5.2, NumPy, Pillow and the Studio renderer dependencies. The first group of commands only reads the evidence or builds temporary objects in memory.

```powershell
$study = 'scenes.studies.star_glass.examples.orrery'
python -X utf8 -B -m "$study.archive"
python -X utf8 -B -m "$study.diagnostics"
python -X utf8 -B -m "$study.replay"
python -X utf8 -B -m "$study.rays"
python -X utf8 -B -m "$study.numerals"
python -X utf8 -B -m "$study.numerals" --terminal
python -X utf8 -B -m "$study.terminal.return_path"
python -X utf8 -B -m "$study.identity"
python -X utf8 -B -m "$study.identity" --mount --verify
python -X utf8 -B -m "$study.depth" --saved
python -X utf8 -B -m "$study.rim" --saved
python -X utf8 -B -m "$study.well" --saved
python -X utf8 -B -m "$study.hands" --saved desk
python -X utf8 -B -m "$study.hands" --saved pair
python -X utf8 -B -m "$study.density"
python -X utf8 -B -m "$study.spread" --saved
python -X utf8 -B -m "$study.clip_edge" almanac no-vault
python -X utf8 -B -m "$study.hands" --saved room
python -X utf8 -B -m "$study.strands" --saved desk
python -X utf8 -B -m "$study.extent" --saved room
python -X utf8 -B -m "$study.section"
python -X utf8 -B -m "$study.section" --linked
python -X utf8 -B -m "$study.raycut"
python -X utf8 -B -m "$study.speculum"
python -X utf8 -B -m "$study.ports" --mesh
python -X utf8 -B -m "$study.check"
python -X utf8 -B -m "$study.check" eclipse
python -X utf8 -B -m "$study.check" chart --reading 50 --scale brass
python -X utf8 -B -m "$study.check" chart --reading 0 --cut prism
python -X utf8 -B -m "$study.check" almanac --reading 50 --scale brass
python -X utf8 -B -m "$study.check" almanac --reading 0 --cut prism
```

The [source check](identity.py) reports the entry point, a SHA-256 over a sorted JSON dictionary of fifteen local builder files, and the separate held entry point. The [mounted list](mounted.json) records all 36 Python files under Studio imported by a fresh build of the upper instrument with the prepared material set. Pass `--mount` in a new interpreter for an actual build and comparison of that list. These hashes cover Python sources only. A matching installation of Blender, fonts, libraries and room inputs is still required. The hash of the shared renderer and the measured room mesh are separate fields in [the receipt](proofs.js). The [depth test](depth.py) checks ideal rays against the model and can reconstruct depths from the native light centres in the receipt. The [rim test](rim.py) compares a warm reflected panel and the last illuminated point. The [shade check](well.py) uses a fresh Blender assembly to sample actual shaded positions. The [pointer test](hands.py) reads a matched pair of WebPs at native resolution. At room and desk distances it also tests 390 px. Measurements in the [investigation](INVESTIGATION.md) use the original PNG files.

Use the shared queue on the same adapter throughout the series. A new render writes a native PNG and a JSON record to `.work/study-star_glass/orrery/`. The light and marks in the room are resolved by the original room model. A native 1× exposure is 1664 × 936. The 2× view is a 1336 × 1020 crop registered to the existing room. The 6× pair uses 1356 × 1230. All three are rendered at their recorded resolution, with 28 fixed samples, seed 23, AgX at +1, six bounces and a five-bounce transmission budget. The two states are `0615-off` and `0000-on`. Use a separate worker for each model and time.

```powershell
$env:NOCTURNE_DEVICE = 'CUDA'
python -X utf8 -B -u -m cycles_device -m "$study.render" held 0615-off desk room pair
python -X utf8 -B -u -m cycles_device -m "$study.render" held 0000-on desk room pair
python -X utf8 -B -u -m cycles_device -m "$study.render" vault 0615-off desk
python -X utf8 -B -u -m cycles_device -m "$study.render" rete 0615-off desk
python -X utf8 -B -u -m cycles_device -m "$study.render" orbit 0615-off desk room pair
python -X utf8 -B -u -m cycles_device -m "$study.render" lapped 0615-off pair
python -X utf8 -B -u -m cycles_device -m "$study.render" spark 0615-off desk pair
python -X utf8 -B -u -m cycles_device -m "$study.render" flute 0615-off desk pair room
python -X utf8 -B -u -m cycles_device -m "$study.render" eclipse 0615-off desk room pair
python -X utf8 -B -u -m cycles_device -m "$study.render" chart 0615-off desk pair room
python -X utf8 -B -u -m cycles_device -m "$study.render" almanac 0615-off desk room pair left right centre
python -X utf8 -B -u -m cycles_device -m "$study.render" almanac 0000-on desk room pair
```

The **Save settings** link downloads a flat JSON object. The first command below checks one such file without creating geometry. The second uses it to expose the selected model under a separate scratch name that includes a digest of those settings. Substitute the actual path of the saved JSON.

```powershell
python -X utf8 -B -m "$study.replay" star-glass-almanac.json
python -X utf8 -B -u -m cycles_device -m "$study.replay" star-glass-almanac.json --frame 0615-off --render desk
```

In the render worker use `--tag` with a different alphanumeric name when keeping an earlier scratch exposure. A repeated render to the same name replaces that scratch PNG and JSON. The shared launcher chooses and queues the adapter. Keep the chosen backend through a matched group. These are native renders, including the orbit around the globe at a new angle.

```powershell
$raw = '.work/study-star_glass/orrery'
python -X utf8 -B -m "$study.measure" "$raw/held-0615-off-desk-28.png" "$raw/orbit-0615-off-desk-28.png"
python -X utf8 -B -m "$study.returns" "$raw/held-0615-off-pair-28.png" "$raw/orbit-0615-off-pair-28.png"
python -X utf8 -B -m "$study.measure" --angles "$raw/almanac-0615-off-left-28.png" "$raw/almanac-0615-off-right-28.png"
python -X utf8 -B -m "$study.depth" --raw "$raw/almanac-0615-off-left-28.png" "$raw/almanac-0615-off-right-28.png"
python -X utf8 -B -m "$study.strands" --raw "$raw/chart-0615-off-desk-28.png" "$raw/almanac-0615-off-desk-28.png"
python -X utf8 -B -m "$study.well" --raw "$raw/almanac-0615-off-pair-28.png" "$raw/almanac-0000-on-pair-28.png"
python -X utf8 -B -m "$study.rim" --raw "$raw/almanac-0615-off-room-28.png" "$raw/almanac-0615-off-pair-28.png"
python -X utf8 -B -m "$study.hands" --raw "$raw/eclipse-0615-off-desk-28.png" "$raw/chart-0615-off-desk-28.png" --detail
python -X utf8 -B -m "$study.hands" --raw "$raw/eclipse-0615-off-pair-28.png" "$raw/chart-0615-off-pair-28.png"
python -X utf8 -B -m "$study.extent" --raw "$raw/held-0615-off-room-28.png" "$raw/chart-0615-off-room-28.png"
python -X utf8 -B -m "$study.reflection" "$raw/orbit-0615-off-pair-28.png"
python -X utf8 -B -m "$study.ports" "$raw/orbit-0615-off-pair-28.png" "$raw/lapped-0615-off-pair-28.png"
python -X utf8 -B -m "$study.points" --detail "$raw/orbit-0615-off-pair-28.png" "$raw/flute-0615-off-pair-28.png"
python -X utf8 -B -m "$study.glare" --trace
node scenes/studies/star_glass/examples/orrery/check-page.cjs
```

The [two-view test](index.html#move) uses the left and right captures to measure six targets. `depth --saved` recomputes fitted distances from their measured subpixel centres. The plate audit checks those centres against the delivered WebPs.

The optional page check uses Studio's browser helper offline. It verifies all 32 primary views and the controls for nine further diagnostics, including the 18× edge profile and the section through the 40. It writes its captures and a downloaded test setting under the scratch folder. It checks comparison controls, keyboard movement, links and layout at six widths. It opens no outside service.

`glare --trace` writes the scratch outlines of 40, 60, 70 and 80. The archive's [planned list](archive.py) specifies its required views. A plain `archive` validates the existing photographs and receipt without Blender. A plain `section` checks the existing outlines. `section --preview` evaluates the solids again and writes only the scratch file `sections-preview.js`. Add `--linked` for the alternative cutaways in `links-preview.js` under scratch.

The following commands write the main evidence beside the source. Use `archive --plates` only to publish a selected batch of native photographs to `plates/` and `proofs.js` here. It reuses existing protected photographs after checking their hashes. Use `section --drawings` only to replace the earlier measured outlines in `section-data.js`. With `--linked --drawings` the target is `link-data.js` for the revised assembly. The four [light path sections](ray-data.js) are checked by a plain `raycut`. Pass `--preview` for `path-preview.js` in scratch. Only `raycut --drawings` replaces its delivered sections. None of these commands touches the parent study or the shared room.

## Close diagnostics

These tests use the same mounted geometry as the selected pair. [The 18× worker](fan_render.py) reads the original 6× receipt first. The isolated [negative control](vault_control.py) sets only the large overhead area light to zero. It has a separate rig signature, uses a disposable process and never contributes to a room exposure. The [obstruction test](panel.py) builds the objects and writes two small arrays to scratch. It does not expose a frame. [Witnesses](witness.py) choose test points by geometry before sampling the three images.

```powershell
python -X utf8 -B -u -m cycles_device -m "$study.panel" --trace
python -X utf8 -B -m "$study.witness"
python -X utf8 -B -m "$study.spread" --check --regions
python -X utf8 -B -m "$study.clip_edge" --verify almanac held
python -X utf8 -B -u -m cycles_device -m "$study.facets" --room
python -X utf8 -B -u -m cycles_device -m "$study.fan_render" almanac --check
python -X utf8 -B -u -m cycles_device -m "$study.fan_render" almanac
python -X utf8 -B -u -m cycles_device -m "$study.fan_render" held
python -X utf8 -B -u -m cycles_device -m "$study.vault_control"
python -X utf8 -B -m "$study.panel" "$raw/almanac-0615-off-fan-28.png" "$raw/no-vault-0615-off-fan-28.png"
python -X utf8 -B -m "$study.witness"
python -X utf8 -B -m "$study.density" --raw --regions
python -X utf8 -B -m "$study.spread" --raw
python -X utf8 -B -m "$study.clip_edge" --raw almanac no-vault held
```

[The mesh check](facets.py) compares a continuous analytic profile with the actual triangles. Its `--room` mode loads the room to test the returning rays for obstructions and reads the native plates if already present. No exposure is made. The [edge test](spread.py) reads the same 21 columns in both exposures. Its `--check` option compares the prescribed positions with the ray data in scratch. Its `--raw` option requires the two completed exposures. Its `--saved` option reads the 18× pair directly from the archive. [See the measured responses](INVESTIGATION.md#what-changes-when-the-overhead-panel-goes-dark). The portable WebPs give a 3.82 px transition against 3.79 px on the native frames. The displayed curves are saved medians from the native photographs. `--regions` checks which rays could see the other panels or cross the diffuse mantle. [The clip comparison](clip_edge.py) measures four edges on the actual retaining fingers. With `--verify` a fresh assembly supplies the 3,360 silhouette checks. Without this option it reads the saved plates, or the scratch captures if `--raw` is present.

The [angular density comparison](index.html#density) sets the 6× crop beside the same area of the 18× render. `density` reads the four local WebPs. `--raw` reads the uncompressed original pixel values in scratch. `--regions` adds the masked checks over the mirror after `panel --trace`.

[Compare the terminal fitting](index.html#terminal) at three distances and [check its six parts](terminal/README.md). Inspect its [whole stem, inlet and cup](index.html#inlet). Run `terminal.profile` to check the measured contours. Only `--preview` writes them to scratch and `--drawings` overwrites `terminal/cuts.js`. Its baseline is the linked model, and the press remains as built. Load a terminal settings download in [its own builder](terminal/study.py). [The separate check](terminal/mount.py) takes the optional path to that settings file and verifies all 37 mounted sources. The regular replay command loads the original gallery only.

For these additional photographs, plain `diagnostics` checks the saved plates, the local [receipt](diagnostics.js), four reference positions, both 51-step curves and the end spacing. The values in the viewer come from the native images. The check repeats the measurements on the delivered WebPs. Only `diagnostics --plates GROUP` adds a new set of inspected photographs in this folder. Use `fan` for the two true-light 18× views, `control` for the light experiment and `tip` for the end fitting at first light. Use `late` for the same fitting at midnight. The audit refuses to silently replace a previously recorded image. The complete [gallery](index.html) works as local files with scripts enabled.

Plain `diagnostics` also checks all 41 image files against their recorded sizes and digests. With the original PNGs and exposure receipts present in scratch, run `python -X utf8 -B -m scenes.studies.star_glass.examples.orrery.diagnostics --raw` from Studio. This read-only audit rechecks camera registration, image contents and the brightness errors of each compressed plate. It needs no render and never rebuilds an image. See the [expected results](REVIEW.md#check-the-evidence).

## Boundaries

The optical images use the approved room camera. Changing the crop alone never changes the eye. The angle trial rotates the camera position and its axes about the centre in 3D. A 3× crop at −8° and +8° lets two rays estimate a position in the glass. The measurement uses the two spherical boundaries and can only be used in the clear patch. The aperture and first reflection checks ignore multiple and diffuse bounces. The actual photographs use Cycles.

The positions are in millimetres. New visible points are original constructions, with no downloaded image or model inputs. The dished receiver and the tilted rule are design studies. They have no astronomical calibration. The checks distinguish an enclosed inclusion from a touching metal seat. They do not prove manufacture, optical efficiency, strength or electrical operation. See the [experiment notes](INVESTIGATION.md) for what was measured, what was inferred and the limitations of the viewing-angle model.
