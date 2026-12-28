# Inspect or refine a harbour object

[Harbour inspector](index.html) · [Full table](TABLE.md) · [Study record](INVESTIGATION.md) · [Indoor method](../../studies/README.md) · [Lighting brief](../BRIEF.md)

## Find the right piece

Start from the [inlet](index.html#item=valve&mood=day). Pick a visible surface or use **Every part**. The glass, water and pilot jackets need a second check through the clear covers. The picking map follows straight rays. The view through a curved, refracting wall can move relative to those rays.

Run the following from the Studio directory. These read the same offline data as the app and do not load Blender.

```powershell
$inventory = 'scenes/tide_gate/inventory'
'{"minImportance":4,"underTarget":true,"limit":10}' | node "$inventory/objects.cjs" -
'{"id":"wheel"}' | node "$inventory/objects.cjs" -
'{"id":"cabin"}' | node "$inventory/objects.cjs" -
'{"edition":"joint","part":"Water · Long eelgrass"}' | node "$inventory/objects.cjs" -
'{"part":"T0 · Mooring lights"}' | node "$inventory/objects.cjs" -
'{"edition":"fitted","part":"T0 · Fired mantle"}' | node "$inventory/objects.cjs" -
'{"group":"Channel and shelf","study":true}' | node "$inventory/objects.cjs" -
```

Choose an `edition` of `original`, `joint` or `fitted`. The last two read the [249-object trial](joint/README.md) and [255-object fitted harbour](fitted/README.md). A list query accepts `q`, `group`, `minImportance`, `maxDetail`, `underTarget`, `study`, `offset` and `limit` (1–50). Advance by `nextOffset` until null. A detail query accepts an exact `id` or Blender `part`. Follow `sharedWith` for ownership. A `comparison` identifies a workshop pair. A `reference` identifies a separate source view, its original file or experiment, and the limits of that evidence. Draft scores are provisional. The gap filter uses verified detail. A hidden part may have zero samples. The CSV counts rays through the covers, while the inspector also reports outer hits. The harbour has its own local object command. The Star Glass room command continues to describe the observatory.

## Keep the reference fixed

1. Choose one construction defect. Check the original [day](plates/day.webp), [dawn](plates/dawn.webp) and [night](plates/night.webp), then open the corresponding joint in **Compare study**. Use the other sessions’ original optical plates whenever the question concerns light transmission or emission.
2. Keep the inlet camera, all circuits, material identities of the glass and light sources, and the waterline. The signal uses local U, V and absolute height in metres. The staff and buoys use world coordinates. The [brief](../BRIEF.md#common-coordinates) gives the transform.
3. Reuse an existing part name. The [fitting module](module.py) swaps only the mesh data of a selected object. Retain the original object, transform, collection, light group, material slots needed for emission and the original mesh for reversal. A shared row is a detail on a parent, never a request to add a second copy.
4. Test for real contact before changing gloss. Compare under the same key and at the same scale. The full view answers whether a feature deserves the work. The close view diagnoses how it was built.
5. Record a study and the failed alternatives. Keep original and verified scores unchanged until an independent reviewer sees the assembled result in the relevant light. See [the observatory review process](../../../workstreams/OBSERVATORY.md#review-process).

## Construction recipes

| Study | Order | Check |
| --- | --- | --- |
| [Frame](INVESTIGATION.md#pivots) | Locate globe and dew, fit liner and cups, turn both shoulder sections, then fit the fluted barrel and slotted keeper. | Seek an open dark interval beside the bright edge. Test every cup against the shell before polishing. |
| [Steam valve](INVESTIGATION.md#valve) | Pin the exhaust and feed, build the casting around the spindle, rake the wheel, then cut the slot and roll the horn lip. | Look through the spokes to the nut and compare a ray down the bore with one on the rim. |
| [Tide staff](INVESTIGATION.md#staff) | Start at the second tread, index the mean waterline, then lay out whole 150 mm intervals. Reserve the top for one cap. | Count four 30 mm subdivisions. Read the lower collar from the label. Test the highest band against the cap. |
| [Navigation buoy](buoy/README.md) | Fix the glass and mantle, choose the outside clearance, land the sockets on the deck, then route the cage. | Compare the exact vertex positions of the optical pieces. Check the most coarsely sampled hoop as well as the nearest. |
| [Enamel](INVESTIGATION.md#stand) | Build the bare shell first. Cast a ray from each proposed contact towards the apron. Seat the point on the resulting normal. | Test the transition between curved and flat surfaces, especially the first stud, and reject collapsed faces. |
| [Landing](INVESTIGATION.md#cleat) | Trace the planks first. Bed the shoe, narrow the waist, then sweep the horns in the direction of the boards. | Test the gasket at each fastener. Sample the full circumference of a proposed rope turn and keep the existing coil clear. |
| [Work lamp](INVESTIGATION.md#reader) | Keep the exact opal and its Pilot material. Fit a hollow cup to an existing latitude. Vary the rim, guard and cap together. | Check for crossings first. Measure how much opal remains visible from the camera, valve and gauge. Then inspect a matched pair with the source on. |

The earlier [glass instrument](../../studies/star_glass/AGENT-GUIDE.md) and [reading lamp](../../studies/reading_lamp/AGENT-GUIDE.md) explain the fit and finish checks. These are inspection models. A screw, wheel or pipe profile by itself establishes neither movement nor hydraulic operation.

## Use the native fitting

From a Blender Python session with Studio on its module path and a fresh, assembled Tide Gate scene `s`:

```python
from scenes.tide_gate.inventory import module
controls = module.build(s, "control")
valve = module.build(s, "field", only=["valve"])
complete = module.build(s, "field")
restored = module.build(s, "control")
```

The eight keys are `pivots`, `meridians`, `valve`, `staff`, `buoys`, `stand`, `cleat` and `reader`. Use `cleat` for the fenders and cleat together. Use `reader` for the guard and lamp foot. Use both frame keys for the bearing comparison. The first call to `field` keeps a reference to the original mesh. A later `field` reuses the fitted mesh in that scene. Start from a clean assembly after editing the builders. None of these calls saves a file or starts a render.

The [saved copy check](INVESTIGATION.md#assembled-check) switches between both sets after reopening. The 48-sided gauge union is the final workshop revision. The earlier assembled images have the 20-sided feed. The [section tests](sections.py) read the saved meshes and verify the joint profiles against the file digest. The object query returns `measurement` for those six details. In the inspection file, select a carrier and use the mesh selector in Object Data Properties. The original mesh begins with **T0 ·** and the replacement with **Tide •**. The lighting camera remains at the inlet. Layout starts near the valve in solid view. Use Numpad 0 for the inlet, Shift+Alt+Z for overlays and Alt+H for the hidden volume boxes.

For a new study, make a clean scratch directory outside the checkout. The survey is for a new stage. Reuse the installed map when working on this stage. Run the geometry checks before taking new images.

```powershell
$env:NOCTURNE_DEVICE = 'CPU'
$env:OMP_NUM_THREADS = '1'
$env:OPENBLAS_NUM_THREADS = '1'
$pkg = 'scenes.tide_gate.inventory'
python -X utf8 -B -m "$pkg.check" "$scratch/fit.json"
python -X utf8 -B -m "$pkg.survey" "$scratch/stage.json" --pick
```

Use the Studio interpreter with Blender 5.2 on its import path. For a low-priority isolated pair, follow the [replay instructions](INVESTIGATION.md#replay). The survey and geometry tests do not invoke Cycles rendering. Add `--blend "$scratch/fittings.blend"` to the check command to save and reopen a fresh inspection copy. The [low-priority launcher](INVESTIGATION.md#replay) also limits the process to one logical processor.

For clarity, the full `field` build here uses the scene’s own opal and its Pilot group. The optional [enclosed mantle](INVESTIGATION.md#enclosed-mantle) changes the optical question. Apply the holder before building the enclosed source, since the base fits the selected seat. Assemble a fresh case when changing that holder. Verify the centres and count exterior vertices before testing intersections. Disjoint solids can also have zero crossings. In the [lamp comparison](index.html#item=reader&view=compare), Day and Dawn vary the guard while the opal emits. [Mantle](index.html#item=reader&view=compare&plate=2) holds the new guard fixed and varies the source. It reuses the fitted Dawn image. Judge light reaching other objects with a wider matched view.

The [joint assembly record](joint/README.md) documents the lighting team’s frozen experiment. That build uses the six keys through `stand`. The [later trial](joint/README.md#later-trial) adopted `cleat`. The [fitted harbour](fitted/README.md) uses the same eight meshes as the workshop and also supplies the enclosed lamp. The workshop adds `reader` as its eighth key. Use `module.build(s, "field", only=["cleat", "reader"])` for those substitutions after the landing and lamp have been built.

## Maintain the register

The [object CSV](objects.csv) holds the design rows. [Native names](parts.csv) establish single ownership. [Study notes](reviews.json) link the comparisons. The [stage identity](manifest.json) and [plate records](plates/records.json) distinguish the original assembly from close studies. From this directory run `python -X utf8 -B register.py` followed by `python -X utf8 -B joint_register.py` to rebuild all three tables and the offline data. Add `--check` to each command to verify the tables without writing. Run `node qa.cjs` to check geometry records, sources and images. `node qa.cjs --browser` also exercises the offline inspector.

The [source map](sources.json) points directly to twelve of the other sessions’ views. Its three early PNGs come from the paths recorded under `origin`, relative to the Tide Gate render cache. Copy these files unchanged and keep the builders’ notes with each entry. Refresh a digest only after checking the new image and description. The browser test checks the notebooks, including the actual cabin isolation link.

The [fitted register](fitted/README.md) uses the frozen `model-6b/day-test.json` and its matching code. To reproduce it, pass that file, a new destination and `--pick` to [trial.py](trial.py) as a script from Studio. This is a geometry survey. In the inventory directory, use `python -X utf8 -B joint_register.py --edition fitted --survey SURVEY.json --spec DAY_TEST.json` with those paths. The original lighting images can be packaged by `node collect.cjs MODEL_DIR dawn fitted-dawn` and the corresponding commands for day and night. Compare the receipt digests and update the packaged hashes in [reviews](reviews.json) before rebuilding. The survey, lamps and all frame sources must match.

For a new stage, compare the new survey to the previous manifest first. After reviewing every changed identity, use `register.py --survey PATH` with an optional `--owners PATH` pointing to a JSON object of new exact Blender names and existing row IDs. The import rejects missing names and count mismatches. Recheck all scene plates against that stage. Keep the original table with its original images when adopting another version.
