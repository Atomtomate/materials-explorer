# Constellate examples

Open the [gallery](index.html) from a local copy of Materials Explorer. Each pair changes one field. **Open in editor** carries the selected values and locks into the corresponding editor. **Save JSON** downloads that same design.

The links below each example open related techniques in the [Concepts library](../../desk/materials/studio/concepts/index.html). Try nickel on the cuff, then open **Roughness** to compare two finishes on brass. Use Back to return to your nickel selection.

| Design | First version | Second version | What to compare |
| --- | --- | --- | --- |
| Music cabinet | [Window](cabinet-window.json) | [Lamp](cabinet-lamp.json) | `scene.lighting` moves the highlights on the glass. The pulls keep their shared brass finish. |
| Wrist cuff | [Brass](cuff-brass.json) | [Nickel](cuff-nickel.json) | `gauge.alloy` changes from `null` (inherit the cuff’s brass) to `"nickel"`. The buckles remain brass. |
| Volume dial | [Print](dial-print.json) | [Physical](dial-physical.json) | `view.style` changes how the copper trim and exposed gears are shaded. |

To reopen a file, choose **Import** in the [cabinet](../../desk/materials/studio/index.html) or **Open** in the [instrument](../../desk/materials/studio/library/index.html). In the [volume dial](../../desk/materials/studio/patterns/index.html), choose **JSON → Load file → Apply**. Release a field’s lock in the editor to change it.

The gallery uses the bundled previews and local fonts. Keep the project folders together to browse offline. New cabinet or cuff settings may need the [local renderer](../../desk/materials/studio/composer/RENDERER.md) for a finished image.
