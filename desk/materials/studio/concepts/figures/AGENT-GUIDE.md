# Agent guide: people and animals

[People](PEOPLE.md) · [Animals](ANIMALS.md) · [Skin, hair, fur and eyes](FINISH.md) · [Investigation](INVESTIGATION.md) · [Study page](index.html)

Follow this in order to put a person or an animal in a Blender scene. Open the other notes only where a step links to them.

**Where this stands.** The people made here do not look convincing yet at any size. Use them as stand-ins and say so when you hand over the picture. The rat and the fish hold up at the distances rendered here.

**The rules**

- Figures are clothed adults.
- Commit pictures and scripts. Never commit a model file, a texture or a `.blend` that contains one.
- Prefer assets with a free licence, and keep the credit it asks for.
- Never publish a scan or photograph of a real person, or a render of one. [Scans are for private reference only](INVESTIGATION.md#7--would-a-finished-person-work-better).
- Say “tested” only for something that has a picture in [`plates/`](plates/settings.json) or a number in [`checks.json`](checks.json).

## 1 · Work out the size in the picture

Use the head for a person and the longest side for an animal. An adult head is about 0.23 m from chin to crown. The formula below assumes Blender’s default 36 mm sensor.

```text
share = size_m × lens_mm ÷ (36 × distance_m) × longer picture side ÷ picture height
```

For a head seen from 3.75 m through a 52 mm lens in an upright picture, the share is 0.23 × 52 ÷ (36 × 3.75) = 0.09. The head takes up 9% of the picture height.

## 2 · Choose the model

| Head, share of picture height | Use | What the pictures show |
| --- | --- | --- |
| Up to about 9% | MPFB 2 with the recipes below | [Full figure](plates/figure.webp), [two travellers](plates/passengers.webp) and [five people](plates/people.webp). Pose and clothes read clearly. All three look computer made. |
| About 10% to 40% | MPFB 2, as a trial | No picture here covers this range. Render it and look before you promise anything. |
| Above about 40% | No tested answer | The [portrait](plates/hair-strands.webp), at 43%, looks artificial. MetaHuman is the usual suggestion and [has not been tested here](PEOPLE.md#metahuman). |

If the share is too high, first ask whether the shot can change. A figure that is further away, turned from the camera or in silhouette shows less of the face.

| Animal | Use | Limit |
| --- | --- | --- |
| Rat | Street Rat, CC0 | [Holds up with the camera about 20 cm away](plates/rat.webp). One fixed pose. |
| Fish | Barramundi, CC0 | [Works as imported](plates/scan-imported.webp). Stiff, with no skeleton. |
| Any other | [Search the listed sources](ANIMALS.md#where-to-look) | No other animal has been shown to work here. The [fox](plates/fur-coat.webp) is a test body and looks like a toy. |

## 3 · Set up once

Run everything from Studio, `desk/materials/studio`. You need Python 3.13, Git and [Blender’s Python module](../../composer/RENDERER.md) in `.work/blender`. Setup downloads about 820 MB into `.work/figures`, which Git ignores, and checks each file.

```bash
export PYTHONPATH="$PWD/.work/blender:$PWD"
python3.13 -B -m concepts.figures.bench.setup
```

On Windows, skip the first line and use `.\run.ps1 -m` in place of `python3.13 -B -m`. Only Linux was tried.

## 4 · Pick assets by exact name

A recipe is plain data. Start from `KEEPER`, `PEOPLE[0]` to `PEOPLE[4]` or `PASSENGERS[0]` and `PASSENGERS[1]` in [`person.py`](bench/person.py), then change one entry at a time. These names have been rendered.

| Entry | Names |
| --- | --- |
| `skin` | `young_caucasian_female`, `middleage_asian_male`, `old_african_female`, `young_african_male`, `young_asian_female`, `old_caucasian_male`, `middleage_caucasian_male` |
| `clothes`, main garment **first** | `female_elegantsuit01`, `female_casualsuit01`, `male_worksuit01`, `male_elegantsuit01`, `male_casualsuit05`, `toigo_female_suit`, `toigo_male_suit_3` |
| `clothes`, shoes | `shoes01` to `shoes05`, `male_boots`, `punkduck_riding_boots` (CC BY) |
| `clothes`, hats | `fedora01`, `elvs_tophat1` (CC BY), `culturalibre_cl_bowler_hat` (CC BY) |
| `pose` | `standing01`, `standing02`, `standing04`, `idle1`, `idle2` |
| `hair`, turned into strands | `long01`. `short03` looks like [a smooth cap](plates/people.webp). |
| `hair`, kept as a mesh | `short01`, `short04`, `afro01`, `ponytail01` |
| `ready`, strands from the hair pack | `short_crown`, `wild_thick_beard`, `wild_thick_moustache` |
| `iris` | `brown`, `brownlight`, `blue` |

- Everything in the table without a mark is CC0. For CC BY, print the maker’s name beside the picture: hats by Elvaerwyn and culturalibre, boots by punkduck.
- `age` is not in years. 0.5 means 25 years and 1 means 90. Stay at 0.5 or above.
- No setting gives the height. Read it from the build and adjust the `height` entry.

This lists the other clothes, each with the licence named inside its file.

```bash
grep -riE "^# *licen[sc]e|^licen[sc]e|text for CC0| - CC0" .work/figures/user --include='*.mhclo' | sed 's#.*/##' | sort -u
```

Leave out anything marked AGPL3. In the installed packs these are `maciekg_leather_boots`, `maciekg_wizard_hat`, `elvs_witchy_hallows_hat1` and `scailman_low-heeled_boots`.

## 5 · Build, finish and check a person

Save this as `.work/figures/my_figure.py` and run `python3.13 -B .work/figures/my_figure.py`. Keep the order, for the reasons given in the comments. One unit is one metre and the figure faces −Y.

```python
from concepts.figures.bench import run
bpy = run.clear()  # starts MPFB and empties the scene, so call it before anything imports bpy
import cycles_device
from concepts.figures.bench import check, person, skin, stage

QUICK = True  # False for the picture you keep
out = run.HOME / 'mine'

# Shape, dress, hide covered skin, pose, then rest the lowest point at Z = 0.
# For several people, build all of them before making any material.
recipe = {**person.KEEPER, 'pose': 'standing01'}
parts = person.build(recipe)

# Measure at the origin. The test rays are aimed there.
hits, rays = check.poke(parts, person)
low = min(float(person.points(o)[:, 2].min()) for o in [parts['body'], *parts['clothes']])
top = person.height(parts)
print(f'FIGURE height {top:.3f} m, sole {low * 1000:.1f} mm, skin through cloth {hits} of {rays}')
assert hits == 0 and abs(low) < .001 and 1.4 < top < 2.1

skin.tune(parts['body'])
skin.wet_eyes(parts['eyes'])
# Number of strands, then their radius in metres.
run.locks(parts, recipe, 12000 if QUICK else 75000, 1.1e-4 if QUICK else 3.6e-5)

stage.daylight()  # replace with your own set and light
scene = stage.exposure(*((360, 450, 16) if QUICK else (720, 900, 64)))
cycles_device.configure(scene)
views = {  # camera position, target, lens in mm, f-number
    'full': ((-1, -4.6, 1.3), (0, 0, top / 2), 65, 8),
    'head': ((-.4, -1.6, top - .1), (0, -.05, top - .12), 85, 5.6),
    'feet': ((-.8, -1.6, .5), (0, 0, .1), 85, 8)}
for name, view in views.items():
    stage.camera(*view)
    scene.render.filepath = str(out / (name + '.png'))
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'person.blend'))
```

**Changing the hair.** `locks` replaces a hair mesh whose strips run from root to tip. Leave it out for a style in the “kept as a mesh” row. For a `ready` style, make one pigment and add each part with `groom.ready`.

```python
from concepts.figures.bench import groom
pigment = groom.hair_material('Beard', melanin=.8, redness=.6)
for style in recipe['ready']:
    groom.ready(parts['body'], style, pigment)
```

**Placing the figure.** Move and turn `parts['rig']`. The hair from `locks` follows it. Strands you make yourself with `groom.curves` stay behind unless you parent them. In another file, append every object whose name starts with `Human`. Each further person gets a number, such as `Human.001`, so save one person per file. The textures stay in `.work`, so the saved file works only on this machine.

**Scenes in millimetres.** Multiply every length by 1000, including the strand radius and the skin depth.

## 6 · Or place an animal

This continues the setup from step 5. Leave out the person.

```python
from concepts.figures.bench import animal
rat = animal.append(run.sample('street_rat'), 'street_rat')
# Length in metres. The turn is in radians.
fish = animal.load(run.sample('BarramundiFish'), .62, turn=1.2)
animal.wet(fish['body'])
```

Move `rat` or `fish['root']`. The fish arrives upright. `fish` in [`run.py`](bench/run.py) shows how to lay it on its side. Judge a new model bare before adding [fur](FINISH.md#fur) or water.

## 7 · Settings

`build`, `tune`, `wet_eyes` and `locks` already apply these.

| Setting | Value |
| --- | --- |
| Skin depth, red, green and blue | 3.67, 1.37 and 0.68 mm |
| Skin roughness, index | 0.44, 1.4 |
| Eye film index, roughness | 1.376, 0.03 |
| Hair strands per head, radius | 75,000 at 0.036 mm for a portrait. 30,000 at 0.06 mm in a group. |
| Hair colour | `melanin` 0.36 and `redness` 1.0 give copper. 0.8 and 0.6 give dark brown. |
| Light bounces | 16. Use 24 for fur and pale hair. |
| Samples | 16 to look, 64 to keep |

Do not spend time on skin depth first. In a portrait it changed the picture by [less than 1 level out of 255](FINISH.md#skin).

## 8 · Look at the picture

The numbers above do not cover the collar, the hem, the sleeves, the hands or the hat. Open the three pictures and check them in this order. Crop to the part instead of judging the whole frame. If a row cannot be fixed, report it.

| Look at | It is wrong when | Seen here in | What to do |
| --- | --- | --- | --- |
| Feet | A heel or toe floats, or the shadow starts away from the sole | – | Try another pose. `ground` only seats the lowest point. |
| Stance | Weight is even on both legs and the arms hang away from the body | [Travellers](plates/passengers.webp) | No tested fix. Try another pose. |
| Hands | Fingers curl around nothing | [Travellers](plates/passengers.webp) | No tested fix. Hide the hands or crop. |
| Clothes | Skin comes through, or a jacket has no folds at the elbow and waist | [Skirt](plates/pose-dressed.webp), [travellers](plates/passengers.webp) | The bench hides covered skin. Folds have no tested fix. |
| Hat and hair | Strands come through the crown or the brim | [Portrait](plates/hair-strands.webp), right side of the hat | Change the hat or leave it out. |
| Hair outline | The hair looks like one smooth cap | [Second person from the left](plates/people.webp) | Use another style. |
| Eyes | There is no small highlight, or the eyes look past the subject | [Before and after](index.html#gaze) | Use `wet_eyes` and place a light in front. |
| Face | Skin is even and smooth, both halves match and the expression is empty | [Portrait](plates/hair-strands.webp) | No tested fix. Make the face smaller in the frame. |
| Scale | A door, step or rail looks wrong beside the figure | – | Compare with the height printed by the build. |

Then look at the whole picture at its final size. If the figure is the first thing that looks false, change the shot before adding detail to the figure.

## 9 · Report

State these five things with the picture.

1. The model, its licence and any names to credit.
2. The head’s share of the picture height.
3. The height, sole level and skin count printed by the build.
4. Each row of step 8 that still fails.
5. The samples, seed, device and Blender version.
