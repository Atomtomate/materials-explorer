# People and animals

[Open the study](index.html) · [Agent guide](AGENT-GUIDE.md) · [Investigation](INVESTIGATION.md) · [People](PEOPLE.md) · [Animals](ANIMALS.md) · [Skin, hair, fur and eyes](FINISH.md) · [Concepts library](../index.html#collection=figures)

Other projects already provide most of what a scene needs for people and animals, so this study draws on their work. It names what to use, shows how to finish it in Blender 5.2 and records what was tried. The bench adds a few short scripts around existing tools.

**The people do not look convincing yet.** Stiff poses, cloth without folds and smooth, even faces give them away. Use them as stand-ins while [the next round of tests](OUTLINE.md) looks for something better.

## What to use

| In the frame | People | Animals |
| --- | --- | --- |
| **Part of the scene.** A full figure, with the head at up to about 9% of the picture height | [MPFB 2](PEOPLE.md#mpfb) with its CC0 packs, as a stand-in. Rendered here. | [A CC0 scan or model](ANIMALS.md#where-to-look). Rendered here with a rat and a fish. |
| **Small, or in a group** | [Rocketbox](PEOPLE.md#rocketbox). One figure was imported as a trial. | One light model, repeated as instances. Not tested here. |
| **Fills the frame** | [MetaHuman](PEOPLE.md#metahuman). Not tested here. | The [CC0 rat](ANIMALS.md#where-to-look), rendered here. For other mammals and birds, [a bought, groomed model](ANIMALS.md#bought-models), not tested here. |

The head sizes between 9% and 43% have not been rendered. At 43% the free figure looks artificial. [The agent guide](AGENT-GUIDE.md#1--work-out-the-size-in-the-picture) shows how to work out the size.

The first row covers most scenes. A MetaHuman or a bought animal needs an account or a payment, and its files can never enter this repository.

## Quick start

Run these from the [Studio directory](../../README.md) with Python 3.13 and [the project’s Blender modules](../../composer/RENDERER.md) in `.work/blender`. First tell Python where those modules are.

```bash
export PYTHONPATH="$PWD/.work/blender:$PWD"
```

On Windows, skip that line and start the commands below with `.\run.ps1 -m` in place of `python3.13 -B -m`. Only Linux was tried.

```bash
python3.13 -B -m concepts.figures.bench.setup
```

This downloads about 820 MB into `.work/figures`, which Git ignores. It fetches the add-on at a fixed commit, nine asset packs and three sample animals, and checks each file against [the recorded hashes](bench/sources.json). A clean copy took 96 seconds on a fast connection.

```bash
python3.13 -B -m concepts.figures.bench.run hair --quick
```

This renders one comparison at low quality in about a minute. Leave out `--quick` for the published size and `hair` for every plate. All of them together took about 40 minutes on four processor cores, and the two eye pictures took half of that. Use `--list` to see the names.

```bash
python3.13 -B -m concepts.figures.bench.check keeper
```

This measures a dressed figure before you render it. It counts test rays that find skin just in front of the main garment, and reports height, sole level and the depth of light in the skin. It does not cover the collar, the hem, the sleeves or a second garment, so look at those.

## Put a figure in your own scene

1. Choose the model by the size of the figure in the final image.
2. Copy a recipe from [`person.py`](bench/person.py) and change the age, build, clothes and pose. `KEEPER` and `PEOPLE` are examples.
3. Build and finish it. `build` dresses, checks and poses the figure and rests its lowest point at zero.

   ```python
   from concepts.figures.bench import run
   bpy = run.clear()  # starts MPFB and empties the scene, so do this first
   from concepts.figures.bench import person, skin

   recipe = {**person.KEEPER, 'pose': 'standing01'}
   parts = person.build(recipe)
   skin.tune(parts['body'])
   skin.wet_eyes(parts['eyes'])
   strands = run.locks(parts, recipe, 75000, 3.6e-5)  # count, then radius in metres
   strands.parent = parts['rig']  # or the hair stays behind when you move the figure
   strands.matrix_parent_inverse = parts['rig'].matrix_world.inverted()
   bpy.ops.wm.save_as_mainfile(filepath='.work/figures/person.blend')
   ```

4. For several people, build everyone before you create any material. MPFB removes unused materials whenever it dresses someone. Call `run.clear()` before you start a new scene in the same session, or [the next person can get the last one’s skin](PEOPLE.md#use-it-well).
5. The recipe works in metres. In a scene where one unit is a millimetre, multiply every length by 1000.
6. Render at the final size and [check the picture part by part](AGENT-GUIDE.md#8--look-at-the-picture), starting with the feet.

## Results

| Comparison | Held fixed | What happened | Use it for |
| --- | --- | --- | --- |
| [Two framings](index.html#figure) | Figure and light | The free figure can stand in for a person when it is small, though its pose and clothes look computer made. A portrait also shows the smooth skin and even face. | Choosing the model |
| [Clothes](index.html#garment) | Body, pose, camera and light | Rays that met skin through the skirt fell from 64 of 6,770 to 0. A second figure fell from 9 of 6,496 to 0. | Every dressed figure |
| [Hair](index.html#hair) | Hairstyle, body and light | 75,000 strands separate at the edge and let the low sun through. Their pigment also changes the colour from brown to copper. | Hair near the camera or lit from behind |
| [Eyes](index.html#gaze) | Iris, gaze and light | A clear film restores the small highlights that the shipped eyes lack. | Any visible face |
| [Fur](index.html#fur) | Body, camera and light | A coat softens the outline and hides the plastic look, but cannot hide a 290-point body. | Mammals with a detailed body |
| [Fish](index.html#animal) | Model, texture and light | The model works as imported. A film of water sharpens the highlights. | Wet animals |

The [investigation](INVESTIGATION.md) has the failed attempts and the reasons for each choice.

Two more pictures show what the free libraries give without extra work. [Two travellers](index.html#figure) wear formal suits, hats and boots from MPFB’s packs. [Street Rat](index.html#animal) is a Poly Haven model as downloaded, with its own fur.

All eight figures were [measured](checks.json) before and after the clothing check, and all end at 0. [Skin depth](FINISH.md#skin) made almost no visible difference in a portrait and is reported as such.

## What is still open

- **Convincing people.** The people here still look computer made. The next round tests better skin detail, faces, poses, cloth and scanned models.
- **Hands holding things.** No plate shows a hand gripping a tool, rail or strap. MPFB has finger bones, but each grip needs its own pose.
- **Special costume.** MPFB’s packs cover [suits, long skirts, hats and boots](PEOPLE.md#more-clothes-and-hair). No corset, flying goggles or railway uniform was found in them. Model those, as the project already does for hardware.
- **A furred animal that moves.** The rat holds up close but has one pose and no skeleton. A rigged CC0 horse with hair is [listed](ANIMALS.md#the-gap) and has not been opened.
- **Close faces.** The advice to use a MetaHuman rests on its reputation. Nobody here has rendered one, and [its licence](PEOPLE.md#read-the-licence-first) needs reading first.
- **Viewers.** Nobody was asked which pictures look real.

## Files

[`guide.js`](guide.js) feeds the page and the agent catalogue. [`../library.js`](../library.js) holds the six library entries and names the plates. Each plate has [its settings](plates/settings.json). The research was done in December 2026. Where a point rests on a search extract or a shop page, the notes say so.
