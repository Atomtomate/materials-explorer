# Agent guide: people and animals

[People](PEOPLE.md) · [Animals](ANIMALS.md) · [Skin, hair, fur and eyes](FINISH.md) · [Investigation](INVESTIGATION.md) · [Study page](index.html)

This guide has two parts. **The method** fits any figure, in any period or costume. **The recipe** is the way this project carries it out in Blender 5.2. When the recipe has no part for your scene, keep the method and find another part.

**Where this stands.** The people this project can build are not realistic. The owner judged them on 31 December 2026: unrealistic skin, cloth like plastic, questionable poses and no skin folds. The newer recipe below makes better stand-ins, and no more than that. Einar, one old man from Blender Studio, is the exception. The rat and the fish hold up at the distances rendered here.

**The rules**

- Figures are clothed adults.
- Prefer assets with a free licence, and keep the credit it asks for.
- Never publish a scan or photograph of a real person, or a render of one. [Scans are for private reference only](INVESTIGATION.md#7--would-a-finished-person-work-better).
- Commit pictures and scripts. Never commit a model file, a texture or a `.blend` that contains one.
- Say “tested” only for something that has a picture in [`plates/`](plates/settings.json) or a number in [`checks.json`](checks.json).

# The method

Each rule names the ideas in the [Concepts library](../README.md) that explain it.

1. **Choose the base by its worst close view.** Render it bare, at the size you need, beside the best reference you have. If skin folds, uneven colour or wear in the cloth are missing, change the base. Finishing cannot add them. [This pair](index.html#base) shows why. [Base model](../index.html#concept=base). This project spent two rounds on a weak base before it learned that.
2. **Decide the size.** Work out how tall the head will be in the picture, in step 1 below. It tells you which details can be seen at all. [Camera](../index.html#concept=camera), [hierarchy](../index.html#concept=hierarchy).
3. **Fix the large shapes first.** Stance, clothes, hair, face, skin, then eyes. Good pores cannot rescue a stiff pose.
4. **Fit finished parts.** A tailored garment made by someone else beats one you generate. Spend your time on how the parts meet.
5. **Take sizes from measurements.** Height, iris, strand width and the depth of light in skin all have published values.
6. **Match detail to pixels.** Detail smaller than a pixel is lost, and a map with fewer pixels than the picture looks smooth. [Textures](../index.html#concept=textures).
7. **Make one individual with weight.** An average has no character. Give each person their own face, let the two sides differ slightly, and put the weight on one leg. Check that the feet touch the ground. [Contact shadows](../index.html#concept=contact).
8. **Let light show the form.** Choose one main direction and keep the far side darker. Skin, wool and leather must differ in shine and in how light enters them. [Lighting](../index.html#concept=lighting), [soft shadows](../index.html#concept=shadows), [roughness](../index.html#concept=roughness), [scattering](../index.html#concept=scattering), [grading](../index.html#concept=grade).
9. **Change one thing, then let someone else judge.** Keep camera, light and seed. Put the whole figure together early, because parts can pass alone and fail together. Your own eye gets used to the picture.

To carry the method to another subject, replace one part at a time.

| Part | A modern crowd | A medieval cook | What must stay |
| --- | --- | --- | --- |
| Body and face | Several ages and builds, a new face for each | One older, heavier build | A base that passes rule 1, true height, one individual |
| Clothes | Everyday clothes from the packs | A finished garment with real folds and a free licence. None has been tried here. | No skin through the cloth, real thickness at the edges |
| Hair | Different styles and colours | Covered or tied back | Roots on the scalp, true strand width |
| Stance | A different one for each person | Leaning over the work. It needs its own pose. | Weight on the ground |
| Light | The light of the place | A fire or a small window | One main direction |

# The recipe

## 1 · Work out the size in the picture

Use the head for a person and the longest side for an animal. An adult head is about 0.23 m from chin to crown. The formula assumes Blender’s default 36 mm sensor.

```text
share         = size_m × lens_mm ÷ (36 × distance_m) × longer picture side ÷ picture height
pixels per mm = share × picture height in pixels ÷ (size_m × 1000)
```

A head seen from 3.75 m through a 52 mm lens, in an upright picture 900 pixels high, has a share of 0.23 × 52 ÷ (36 × 3.75) = 0.09. That gives 0.35 pixels per millimetre.

| Pixels per mm on the face | What matters |
| --- | --- |
| Below 1 | Stance, outline, clothes and light. Pores and eye detail are lost. |
| 1 to 4 | Face shape, hairline, eyes and shine. MPFB’s own skin map holds [about 1.5 pixels per mm](research/README.md#why-the-first-people-looked-like-wax). |
| Above 4 | Pores as well. They are 0.25 to 0.5 mm wide, so they need a second layer of detail. |

If the figure is not good enough at its size, first ask whether the shot can change. Someone further away, turned from the camera or in silhouette shows less of the face.

## 2 · Choose the source

| You need | Use | Known limits |
| --- | --- | --- |
| A realistic person of your own choice | **Nothing here does this yet.** Tell the user before you build. MetaHuman is the next base to test. [What is known about it](PEOPLE.md#metahuman). | Not tested. It needs Unreal Engine and a graphics card, and its files stay out of the repository. |
| One old man, posable | [Einar](https://studio.blender.org/characters/einar/) by Blender Studio, CC BY 4.0. Load him with `cast.einar()`. | [Real skin folds and worn cloth](plates/einar-portrait.webp), and [a full figure](plates/einar-platform.webp). He fits few roles. Credit him beside every picture. |
| A stand-in of any age, build or pose, or someone small in the background | MPFB with a recipe from step 4 | Not realistic at any size. The faults are listed in step 9. |
| A rat or a fish | Step 7 | One fixed pose each |
| Any other animal | [Search the listed sources](ANIMALS.md#where-to-look) | None has been shown to work here |

## 3 · Set up once

Run everything from Studio, `desk/materials/studio`. You need Python 3.13, Git and [Blender’s Python module](../../composer/RENDERER.md) in `.work/blender`. Setup downloads about 900 MB into `.work/figures`, which Git ignores, and checks each file.

```bash
export PYTHONPATH="$PWD/.work/blender:$PWD"
python3.13 -B -m concepts.figures.bench.setup
```

Add `--add einar` for Einar, another 580 MB. On Windows, skip the first line and use `.\run.ps1 -m` in place of `python3.13 -B -m`. Only Linux was tried.

## 4 · Write the recipe

A recipe is plain data. Copy the nearest one from `CAST` in [`person.py`](bench/person.py) and change one entry at a time.

| In `CAST` | Who |
| --- | --- |
| `keeper`, `traveller` | Women in a long period working dress and riding boots |
| `gentleman` | Man in a suit, frock coat and top hat |
| `smith`, `clerk`, `captain` | Men in work clothes, a suit, and a jacket with jeans |
| `elder`, `student` | Women in a blouse and skirt, and in a T-shirt and jeans |

| Entry | Values |
| --- | --- |
| `macros` | `person.macros(age=.6, weight=.45)` and so on, from 0 to 1. `gender` 0 is female, 1 is male. `age` 0.5 means 25 years and 1 means 90. Stay at 0.5 or above. |
| `head` | `dict(sex=0, group=2, seed=5)`. `sex` is 0 for female and 1 for male. Copy `group`, 0 to 3, from the nearest recipe. Another `seed` draws another face, and the same seed always gives the same one. |
| `skin` | `young_`, `middleage_` or `old_`, then `caucasian_`, `asian_` or `african_`, then `female` or `male` |
| `style` | `knot`, `waves`, `loose` or `short`. No curls and no beard grow this way yet. |
| `melanin`, `redness`, `grey` | 0 to 1. Melanin 0.42 with redness 0.85 is copper, and 0.95 with 0.3 is near black. `grey` is the share of white strands. |
| `stance` | `easy`, `attentive` or `walking`, from [`stance.py`](bench/stance.py) |
| `wardrobe` | `working_dress` or `frock_coat`, both CC BY 4.0 |
| `clothes` | Names from the packs. Shoes, hats and everyday clothes. |
| `dye` | `{'suit': dict(saturation=.3, value=.55)}` recolours every garment with `suit` in its name |

No setting gives the height. Read it from the build and adjust `height` in `macros`.

This command lists the clothes in the packs, each with the licence named inside its file.

```bash
grep -riE "^# *licen[sc]e|^licen[sc]e|text for CC0| - CC0" .work/figures/user --include='*.mhclo' | sed 's#.*/##' | sort -u
```

Leave out anything marked AGPL3. In the installed packs these are `maciekg_leather_boots`, `maciekg_wizard_hat`, `elvs_witchy_hallows_hat1` and `scailman_low-heeled_boots`.

## 5 · Build, finish and check a person

Save this as `.work/figures/my_figure.py` and run `python3.13 -B .work/figures/my_figure.py`. Keep the order. One unit is one metre and the figure faces −Y.

```python
from concepts.figures.bench import run
bpy = run.clear()  # starts MPFB and empties the scene, so call it before anything imports bpy
import cycles_device
from concepts.figures.bench import check, person, stage

QUICK = True  # False for the picture you keep
out = run.HOME / 'mine'
recipe = {**person.CAST['smith'], 'stance': 'easy'}

# Shape, face, clothes, hidden skin, stance, then the lowest point at Z = 0.
parts = person.build(recipe)

# Measure at the origin, where the test rays are aimed.
hits, rays = check.poke(parts, person)
low = min(float(person.points(o)[:, 2].min()) for o in [parts['body'], *parts['clothes']])
top = person.height(parts)
print(f'FIGURE height {top:.3f} m, sole {low * 1000:.1f} mm, skin through cloth {hits} of {rays}')
print('CREDIT', parts.get('credits', []))

# Place the figure now, with parts['rig'].location and .rotation_euler. Then finish skin, eyes and hair.
person.finish(parts, recipe, .3 if QUICK else 1)  # 1 for a portrait, .3 for a preview or a small figure

eye = run.eye_level(parts)
stage.window(eye, full=True)  # replace with your own set and light
scene = stage.exposure(*((360, 450, 16) if QUICK else (720, 900, 64)))
cycles_device.configure(scene)
views = {
    'full': lambda: stage.camera((-1, -4.6, 1.3), (0, 0, top / 2), 65, 8),  # position, target, lens in mm, f-number
    'head': lambda: run.framed(eye, .4),  # the head fills 40% of the picture height
    'feet': lambda: stage.camera((-.8, -1.6, .5), (0, 0, .1), 85, 8)}
for name, view in views.items():
    view()
    scene.render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'person.blend'))
```

A few rays may still find skin. Among [the eight recipes](checks.json), `keeper` has 3 of 6,764, `elder` 1 of 5,786 and `student` 1 of 2,738. The other five have none. If your count is above 0, look for the spot in the final view.

**Several people.** Build all of them, place all of them, then finish each one. MPFB removes unused materials whenever it dresses someone, so finishing early loses work. Give everyone a different `seed`, stance and height.

**Another file.** Append every object whose name starts with `Human`. Each further person gets a number, such as `Human.001`, so save one person per file. The textures stay in `.work`, so the saved file works only on this machine.

**Scenes in millimetres.** Multiply every length by 1000, including the strand radius and the skin depth.

## 6 · Light

`stage.window(eye)` lights a portrait from one side, and `full=True` does the same for a standing figure. The main light stands about 40 degrees to one side, with a weak fill opposite and a small light behind. In your own scene keep that relation: one main direction, a darker far side and a thin bright edge against the background.

## 7 · Or place an animal

Start with the imports from step 5. Leave out the person.

```python
from concepts.figures.bench import animal
rat = animal.append(run.sample('street_rat'), 'street_rat')
# Length in metres. The turn is in radians.
fish = animal.load(run.sample('BarramundiFish'), .62, turn=1.2)
animal.wet(fish['body'])
```

Move `rat` or `fish['root']`. The fish arrives upright. `fish` in [`run.py`](bench/run.py) shows how to lay it on its side. Judge a new model bare before adding [fur](FINISH.md#fur) or water.

## 8 · Settings

`build` and `finish` already apply these. Use them when you work without the bench.

| Setting | Value | Basis |
| --- | --- | --- |
| Skin depth, red, green and blue | 4.82, 1.69 and 1.09 mm for light skin. 3.67, 1.37 and 0.68 mm for dark skin. The bench blends between them by the lightness of the skin. | [OpenPBR](research/findings.json) |
| Skin colour | Red about 1.8 to 2 times green | Skin patches of a colour chart |
| Visible iris | 11.7 mm wide | [Measured average](https://doi.org/10.1371/journal.pone.0207710) |
| Eye film | Index 1.376, roughness 0.03 | Index from literature, roughness by eye |
| Hair pigment, stance angles, light sizes | In the code | Set by eye |
| Light bounces | 16. Use 24 for fur and pale hair. | [Test lock](FINISH.md#hair) |
| Samples | 16 to look, 64 to keep | House rule |

## 9 · Look at the picture

The printed numbers do not cover collars, hems, sleeves, hands or hats. Open the pictures and check them in this order. Crop to the part instead of judging the whole frame. If a row cannot be fixed, report it.

| Look at | It is wrong when | What to do |
| --- | --- | --- |
| Feet | A heel or toe floats, or the shadow starts away from the sole | Change the `feet` entry of the stance, then ground the figure again |
| Stance | Weight is even on both legs, or the arms hang away from the body | Use another stance. In `attentive`, the hand can lie awkwardly across the front. The owner called the poses questionable, so check each one. |
| Hands | Fingers curl around nothing, or a hand should hold something | No tested grip. Hide the hands or crop. |
| Clothes | Skin comes through, the cloth hangs like a tube, or it looks like plastic with no weave or wear | Choose a finished garment. Only two period garments are ready, and they show little weave up close. |
| Cuffs and hems | Cloth is crumpled in a close view | Known fault of the refitted garments. Keep them small. |
| Hairline | The parting is wide, or the edge is a hard line | Known fault. Add a hat, change the style or move back. |
| Eyes | There is no small highlight, or they look past the subject | Move the main light in front of the face |
| Face | It is stern, or two people look alike | Draw another `seed`. Stern faces are a known fault. |
| Skin | It is brick red, or smooth at more than 4 pixels per mm | Check that `finish` ran, with share 1 for a close view |
| Folds and blotches | There are none at the eyes, mouth, forehead or neck, and the skin has one even colour | The MPFB base lacks them. Change the base or make the figure smaller. |
| Scale | A door, step or rail looks wrong beside the figure | Compare with the printed height |

Then look at the whole picture at its final size. If the figure is the first thing that looks false, change the shot before adding detail.

## 10 · Report

State these five things with the picture.

1. The model, its licence and the names from the `CREDIT` line. That line covers `wardrobe` only. For pack clothes marked CC BY, add the maker yourself. Einar’s line is `cast.EINAR_CREDIT`. In `CAST` these are boots by punkduck and the top hat by Elvaerwyn.
2. The head’s share of the picture height.
3. The height, sole level and skin count printed by the build.
4. Each row of step 9 that still fails.
5. The samples, seed, device and Blender version.
