# The Star Glass · First pass beyond the three studies

[Compare the room and inspect all 150 entries](index.html) · [Table](objects.csv) · [Main inventory](../../inventory/index.html) · [Checkpoint](../../../workstreams/OBSERVATORY.md#refinement-checkpoint--28-december-2026)

This study starts with the 15° end fitting in the star glass, the Dressed lamp and the printed atlas in [assembly U](../../edition/qa/MEASUREMENTS.md#edition-u--angled-end-fitting). Their 52 inventory entries stay outside the pass. Use the same camera as the original Star Glass. The two painted rooms have independent inventories.

## What changed

| Work | Entries | Inspection |
| --- | ---: | --- |
| [Press and writing table](desk.py) | 52 | Follow the drive into the pinion, then the strip into the two feed rollers. Look for an edge on the curled paper, the tea meniscus, the rebate of the hand lens and the joint at the handle. |
| [Architecture, furnishings and shelf](interior.py) | 66 | Look for grazing light at rounded edges, seams and fitted hardware. Compare the books, brass tellurium, chair and window pilasters. Several additions are hidden from the reading position. |
| [Sky](sky.py) | 12 | Compare the distant roofline at dawn and the small stars around the lamp at midnight. All twelve details share the outer sky. |
| [Lighting controls](sky.json) | 20 | Keep the sky and lamp settings, world, panel rig, lens and bloom constant. The changed image on the sky plane can still alter reflections. |

The combined build has 2,285 pieces outside the sky and 5,447,299 vertices. The extra 78 pieces belong to the interior. All six supports still meet the desk within 0.000002 mm. The turned hand lens adds 96 samples to the same contact plane. The lamp clears the saucer foot by 22.81 mm.

## Review result

Of the 150 entries, 130 were reworked and 20 remained controls. I raised 28 provisional detail scores. Of those, 26 now reach their room target. The spindle and ridge improved but still fall short. There are 27 outstanding entries, each with a [specific next check](next.json).

At 2× the pair of rollers and the path of the strip are much clearer. The small dark pinion still needs a view from behind and a check through rotation. At midnight the small sky lights are rounder. In daylight the books by the chair have separate boards and leaves, while the shelf bindings still look repetitive. The tea and magnifier have improved profiles. Judge their optics and the handle joints in a closer inspection.

The [three 18× close-ups](evidence/selected.json) come from the separate U study controls. They record the selected objects before changes to the room. All six surrounding-room frames used the same CUDA device. At 2× the maximum projection error was 0.000381 px. All 1,331 existing names referenced by the pass map to their original roles or the shared sky surface through the U inventory. The other 78 names are additions to the interior.

## How to read the record

The draft score is a judgement of detail on a five-point scale. Keep the original score for a small change that cannot be checked in these views. A stronger close view can support level 4. A single room pass cannot establish the reusable study evidence for level 5. The main inventory keeps its existing verified scores.

Each row links back to the original object. In [the receipts](proofs.json), the changes field associates each affected row with its Blender names in this build. A name can represent several details on one surface. Part counts cannot be added across entries. A pair shows the combined effect of all the surroundings changes, including reflections. Use separate controlled trials before claiming a particular shader or profile caused a difference.

## Reproduce

From Studio, use the existing Blender 5.2 Python environment with Pillow and NumPy, Node and the installed Composer dependencies. The [worker](render.py) resolves the normal room presets and checks the full starting geometry before it applies the layers. Each invocation gets its own scene. Its device selection uses the shared queue. Keep one backend across the six images.

~~~powershell
$env:PYTHONHASHSEED = '0'
$env:NOCTURNE_DEVICE = 'CUDA'
$python = $env:NOCTURNE_PYTHON
& $python -B -u -m cycles_device -m scenes.studies.room_pass.render pass dawn --check
~~~

For a fresh reproduction use an empty Studio work directory for this study. Completed native exposures are protected against overwrite. The three views use the same seed 23, 28 samples, AgX transform and camera pose. The 2× view narrows the film gate around (48, 398, 648, 488) and checks projection before discarding the compositor margin.

~~~powershell
foreach ($stage in 'base','pass') {
  foreach ($view in 'dawn','night','press') {
    & $python -B -u -m cycles_device -m scenes.studies.room_pass.render $stage $view
    if ($LASTEXITCODE) { throw 'Exposure failed' }
  }
}
node scenes/studies/room_pass/build.cjs --native
~~~

The [builder](build.cjs) reads the [assessment](assessment.json) and the [desk](desk.json), [interior](interior.json) and [sky](sky.json) notes. Run `--check` to validate the distributed images and table without Blender. Use `--json` for the same records in an agent. The `--native` check additionally compares stored PNG, RGB and WebP hashes against the local exposures. Use `--pack` only to publish a reviewed, matched set and `--table` to regenerate the two table files after an editorial change.
