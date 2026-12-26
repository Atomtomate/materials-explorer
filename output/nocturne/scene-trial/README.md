# Station 3A · Scene study

Open the [comparison](index.html) in a browser to review the bundled renders and editable Station designs offline. The [example gallery](../../../examples/constellate/index.html) shows the other Materials Explorer models.

**Use the native scene when the object must stay editable.** Use an AI edit when a plausible interpretation is useful and someone can review it. Neither the Explorer nor the native scene renderer needs an LLM.

## What to compare

| View | What changes | What stays fixed |
| --- | --- | --- |
| Workflow | A 3D render and an independent AI edit of the matching WebP | The original brief and source design |
| Placement | Oak bench or two brackets on a cast iron rail | Panel, camera and the selected light and air preset. Local lights stay with the set. |
| Lighting | Window daylight or warm backlight and steam | Placement, camera and panel settings |
| Design | Shared alloy, reading, lens colour and power | Placement, camera, light and both mounts |

Select either picture to enlarge it. Use the left and right arrow keys to switch. **Compare the exact settings** shows the values after inheritance. **Inspect details** displays the source and both results at similar scales. These close-ups are views of the original files.

## Reuse the work

- **Materials Explorer** opens the [window](window.json) and [platform](platform.json) designs in the [Instrument editor](../../../desk/materials/studio/library/index.html?host=station). Both keep 22 protected fields, including the 65% reading and 75% amber lamp power. The eight light and air controls remain editable. `ruby-window.json` and `ruby-platform.json` are separate, unlocked examples with a copper finish, 38% reading and 35% ruby lamp power.
- **Blender** scenes can be generated with `node composer/scene-trial.cjs --draft --blend` from `desk/materials/studio`. See the [placement guide](../../../desk/materials/studio/library/trial/README.md#generate-editable-scenes-and-archives) for setup and archive commands. The original test used Blender 5.2.6 and Cycles. Each generated scene includes editable geometry, materials, lights, two cameras and the original JSON as a text block. Use camera 02 for the setting. Camera 01 retains the original orthographic camera parameters. The original 2:1 plate was rendered separately from the 3:2 setting. The stock backdrop is hidden in these scenes.
- **Image editing** produced `ai-window.png` and `ai-platform.png` from the original WebPs and the [recorded prompts](prompts.md). The edits are unretouched. They are separate from the native builds. No image edit can update the JSON or enforce its locks.

In native filenames the first location identifies the physical set. A second location identifies the other lighting preset, so `native-window-platform.png` means the bench with the railway light. The design file records light and air. The surrounding geometry belongs to the Blender file and the separate placement test. Changes made directly in Blender do not write back to the Explorer.

## Evidence and limits

Both edits kept the main lettering and an almost identical pointer direction. Small numerals and fasteners changed. The bright amber ring on the platform changed from about 119 to 152 on a 0–255 brightness scale. This is an appearance measurement. Only the original document specifies the power.

The native tests use the same 147 × 70 mm assembly, 63 mm between instrument origins and a fixed wider camera. All four baseline renders retain the same 222 evaluated pieces and 453,224 vertices. The contact checks sample the bearing surfaces of the bench and brackets. The surroundings are two authored settings for this front view. They are examples of placement, with no free-form scene generation or requirement to finish the images elsewhere.

[Brief](BRIEF.md) · [Registered image measurements](fidelity.json) · [Native measurements and hashes](native.json) · [Input hashes](inputs.json)

The page uses EB Garamond and IBM Plex Sans. The packed instrument uses Cinzel. Font licences are included in [fonts](fonts/). The instrument uses the project's stock maps, including grain from Poly Haven by Dimitrios Savva, Rico Cilliers and Rob Tuytel and metal studies from the Cleveland Museum of Art collection.
