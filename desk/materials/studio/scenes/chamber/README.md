# Lighting one observatory

[Open The Star Glass](../index.html) · [Clock and lamp](../README.md) · [Building by object type](../studies/README.md) · [Concepts](../../concepts/README.md)

The room has two controls. The hour sets the light in and beyond the window. The switch controls the reading lamp. The same saved design can be viewed in different interpretations of the room.

[Browse the lighting notebook](../lighting/index.html) to try the individual sun angles, bounce lights, occlusion, mist, glass and lamps. The [experiment log](INVESTIGATION.md) records the settings, results and rejected studies. The [research brief](LIGHTING-RESEARCH.md) ranks the next tests and links to the sources.

## What to try first

Start at the size of the whole room. Can you pick out the two stars, the writing on the left page and the opening into the bunk? At midnight, can you tell which lamp would let you read the atlas?

| Symptom | First check | Change one thing |
| --- | --- | --- |
| The desk looks flat | Follow a sunlit band from the front edge to the atlas. Does it stop at the binding? | Turn the source a little with the shutter and exposure fixed. Look at just its contribution. |
| Everything looks equally important | Look away, then look back. Which light do you see first? | Lower the camera-facing brightness of one background light. Hold the light falling on the objects steady for the first test. |
| The book floats | Trace the bottom of both boards against the desk. | Check contact in millimetres. Then compare the extra shading with its bypass. |
| The brass reads as grey plastic | Trace the window down the stem of the lamp. | Change the width of the reflected source before changing metal colour. Preserve a dark interval beside it. |
| Glass hides the star pair | Compare the centre of the crystal with its shoulders in both light states. | Keep the central sight clear. Test a new cut or reflection strength on the outer faces separately. |
| The entire room looks misty | Check the distant shelves, the frame of the window and the near edge of the atlas. | Restrict scatter to air the camera can actually see between the aperture and an object. |
| A convincing close-up disappears at desk distance | Compare the engraved scale, the two plotted routes and the page edges at the full-room size. | Separate the larger shapes first. Preserve fine lines where the projected footprint can carry them. |

## A recipe for a new experiment

1. **Ask one visual question.** A useful example is whether the window’s reflection or the blue pigment makes the enamel legible. Search the [Concepts library](../../concepts/README.md#design-briefs-over-mcp) with that question. Use the existing surface and pose locks.
2. **Choose the comparison.** Start with 06:15 off, 19:45 on and 00:00 on. Add 00:00 off whenever a reading-light effect might be involved. Test 19:15 off against its neighbours for the glass. If the change is local, crop the same image gate to save time.
3. **Record the baseline.** Keep one device, camera, fixed geometry, colour transform, exposure, seed and sample count. Include the relevant input digests. Match a new test with a control at the same resolution. Label older exploratory images as iterations when several inputs changed.
4. **Inspect light paths.** A light group answers where a source lands. A pair with one factor bypassed answers what that factor adds. Compare the direct Blender image before judging the brush treatment. A diagram of likely light paths cannot substitute for either measurement.
5. **Observe both benefit and harm.** For the enamel example, count a surviving bright edge and a continuous dark band as useful. Check for a second highlight inside the glass or a sun stripe crossing the paper. Keep a negative result if it rules out a tempting explanation.
6. **Return to the full room.** Run the remaining hours only when the change survives the intended viewing distance. Keep the original stage available. The result is a design study. No data service or live rendering is needed to explore its WebPs.

## Build and verification

Run from the [Studio directory](../../README.md) with its renderer and Node dependencies. Use a user-writable `STAR_GLASS_CACHE` with several GB free. The first command checks the real device. Read [Render device](../../composer/RENDERER.md#render-device) before comparing two studies or continuing an old series.

```sh
node composer/cycles.cjs
node scenes/chamber/stage.cjs freeze east north
node scenes/chamber/day.cjs bake east --masters --batch 1 --limit 3
node scenes/qa/packed.cjs --chamber east
node scenes/qa/plates.cjs --proof east
node scenes/qa/plates.cjs --process east
node scenes/qa/plates.cjs --shade east
node scenes/qa/shading.cjs east 3
```

Here `north` is a verified second-room stage from the [earlier study](../README.md). `east` is a new short name. The freeze reads the parent stage with its packed atlas and lamp, takes a private copy of the current armillary study and adapts the whole room. To continue a verified saved chamber, keep its `Room.blend` and `Room.json` together under `prints/east` in the cache. Use `node scenes/chamber/stage.cjs inspect east` in place of another freeze. Only open trusted local stages.

The first three frames are dawn, midnight and the midnight lamp control. The proof board uses the installed parent room to judge the change. The two other boards separate the paint and ambient shading. Physical images, the common guide and per-exposure records are in `prints/east/final`. No source art is projected onto the room.

```sh
node scenes/chamber/day.cjs bake east --masters --batch 1 --limit 19
node scenes/qa/sequence.cjs --proof east
node scenes/qa/details.cjs --proof east
node scenes/chamber/day.cjs bake east --masters --batch 1
node scenes/qa/shading.cjs east
node scenes/qa/packed.cjs --chamber east --render
```

The first 19 images cover the automatic day plus the other midnight state. All 36 are needed for manual lamp control. The last command renders the two independently reopened masters and reports pixel differences from their original Blender outputs. A changed brush pass can be rerun from verified physical images. A change to the room, lighting or device selection code needs a new stage. Each worker releases the shared GPU between frames.

```sh
node scenes/chamber/day.cjs pack east
node scenes/chamber/day.cjs check
node scenes/qa/viewer.cjs
node scenes/qa/viewer.cjs --server
node scenes/trial/portable.cjs
node scenes/qa/viewer.cjs --portable
```

**Pack** replaces the three installed sets after checking the matching records. **Check** reads the installed files independently of the cache. The portable HTML contains the room viewer. The [notebook](../lighting/index.html) also has a portable edition. It contains its own plates and runs without the room, Blender or a network connection. Keep the written investigation and sources in the checkout.

```sh
node scenes/qa/lighting.cjs
node scenes/trial/lighting-book.cjs
node scenes/qa/lighting.cjs --portable
```

| What changes | Where to inspect it |
| --- | --- |
| New geometry and crystal | [Assembly](render.py), [crystal](optic.py), [press](works.py), [atlas](atlas.py) |
| The room behind the desk | [Alcove](alcove.py), [library](library.py), [chair](reader.py), [window](bay.py), [desk](desk.py) |
| Sunlit bands, bounce, reflections and pilots | [Light rig](shine.py), [horizon](horizon.py), [finishes](finish.py) |
| Two ray distances and a matched bypass | [Occlusion fields](shelter.py), [control images](controls.cjs), [measurements](../qa/shading.cjs) |
| Surface direction, visible air, colour and brushwork | [Gouache](gouache.cjs), [original Blender exposures](unpainted.cjs) |
| Reproducing the complete day | [Stage](stage.cjs), [day](day.cjs), [batch checks](../trial/prints.cjs) |
