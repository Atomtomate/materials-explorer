# People

[Study](index.html#choose) · [Guide](README.md) · [Skin, hair and eyes](FINISH.md)

## MPFB

[MPFB 2](https://github.com/makehumancommunity/mpfb2) is the MakeHuman body as a Blender add-on. It gives a body with sliders for age, sex, build and ancestry, a skeleton, skins, eyes, hair, clothes and poses. The code is GPL. Most packs are CC0, so figures made with them can be sold, changed and passed on. Some clothes are CC BY and need the maker’s name.

It is the default because it is free, can be shared, runs without a window and lets you shape the person. It was rendered here in Blender 5.2.6. A dressed and posed adult takes about 3 seconds to build. With strand hair, eyes and a set, allow 10 to 25 seconds.

### Use it well

- **Use the recorded version.** The bench pins 2.0.19 by commit. The latest tagged release, 2.0.18, cannot read the newer packs.
- **Keep the downloads.** MakeHuman’s community services closed in October 2026. The packs can still be downloaded from a GitHub release and from [the project’s file server](https://static.makehumancommunity.org/assets/assetpacks.html), which sometimes drops a connection.
- **Turn it on as an extension**, before `bpy` is imported elsewhere. Importing its services directly fails. [`mpfb.py`](bench/mpfb.py) does this and keeps its data inside `.work`.
- **Shape first.** Set the sliders, then the face, skeleton, skin and clothes, and pose last. Brows and lashes are fitted to the face you have shaped.
- **Read the age slider with care.** In MPFB, 0.5 means 25 years and 1 means 90.
- **Check the height.** The sliders do not state it. The eight figures here came out between 1.55 m and 1.88 m.
- **Add a slight expression.** A completely neutral face looks like a mannequin.
- **Build everyone first, then make materials.** Dressing the next person deletes materials that nothing uses yet.
- **Clear old shader groups between scenes.** MPFB names a skin’s shader group after the figure and reuses any group with that name. Delete a person and build another in the same session, and the new one can wear the old skin. Blender’s “Purge Unused Data” fixes it, and `clear` in [`run.py`](bench/run.py) does the same.

### Clothes

Skin comes through clothes when a joint bends, and also when Blender smooths the cloth only at render time. That second case hid from the first version of the check. The bench does the following.

1. Match the garment’s viewport smoothing to its render level.
2. In the rest pose, cast five rays out of each skin point. Hide the point when all five meet cloth.
3. Keep two rings of skin near every opening and draw them in by 9 mm.
4. Do the same for a shoe under a trouser leg. Some shoes in the pack include a sock that pushes through.
5. Pose the figure and rest its lowest point on the ground. Then look at both feet, because some poses lift one.

Earlier versions cut a jagged hole at the collar or left notches along the hem. Keeping two rings of skin removed both, judged by eye in the renders.

A separate test casts rays at the main garment from 16 sides. [checks.json](checks.json) has its counts. It covers the middle 36 cm and leaves out the lowest 6 cm and the top 22 cm, so it says nothing about collars, hems or most sleeves. A hand resting on the cloth is not counted.

### More clothes and hair

[MPFB’s asset packs](https://static.makehumancommunity.org/assets/assetpacks.html) add about 40 downloads to the basic wardrobe. Something from each of these is worn in [the picture of two travellers](index.html#figure).

| Pack | What it has | Licence |
| --- | --- | --- |
| [suits01](https://static.makehumancommunity.org/assets/assetpacks/suits01.html) | Eight formal suits for men and women, by Margaret Toigo | CC0 |
| [hats03](https://static.makehumancommunity.org/assets/assetpacks/hats03.html) | Top hat, bowler, trilby, flat cap and others | CC BY |
| [shoes03](https://static.makehumancommunity.org/assets/assetpacks/shoes03.html) | Riding, knee and work boots | CC BY |
| [Hair editor](https://static.makehumancommunity.org/assets/assetpacks/haireditor.html) | Strand cuts, ponytails, beards, brows, lashes and body fur, by Tomáš Klecer | CC0 |

Two more were downloaded but not worn: [skirts01](https://static.makehumancommunity.org/assets/assetpacks/skirts01.html) has a long full skirt, and [gloves01](https://static.makehumancommunity.org/assets/assetpacks/gloves01.html) has short, medium and long gloves. The goggles in [glasses02](https://static.makehumancommunity.org/assets/assetpacks/glasses02.html) are for swimming.

**Read the licence inside each item.** Every `.mhclo` file names its own. In eight clothing packs, 10 of 82 items said AGPL3 while the page said CC0 or CC BY. Leave those out unless the maker confirms the terms. Everything used in this study says CC0 or CC BY in both places.

The hair styles are separate parts to combine. The bearded man in [the study](index.html#figure) wears `short_crown`, `wild_thick_beard` and `wild_thick_moustache`, all added by `ready` in [`groom.py`](bench/groom.py). Here `short_crown` is the hair around the sides and `short_cap` is the top of the head.

## Rocketbox

[Microsoft Rocketbox](https://github.com/microsoft/Microsoft-Rocketbox) has 115 rigged and dressed people under the MIT licence. Keep the notice with any file you copy. Use them at full-body distance and in groups. Microsoft archived the project on 2 October 2026, so record the commit and keep a copy.

One FBX figure was imported and rendered in Blender 5.2.6 during the research. It has 4,025 points, 80 bones and 2K textures. The import did not bring usable materials, so connect the colour, normal and opacity maps by script. The hair is made of flat cards and gives the figure away in a close view. The clothes are modern.

## Einar

[Einar](https://studio.blender.org/characters/einar/) is an old man made for film by Blender Studio, under CC BY 4.0. His skin folds, knitted cap and worn leather are part of the file. [A portrait beside the MakeHuman base](index.html#base) shows the difference in the same light.

- **Get him** with `--add einar` in the bench setup, 580 MB. Load him with `cast.einar()` from [`cast.py`](bench/cast.py), which also poses him.
- **Colour.** He was made for the preview renderer and turns too red in Cycles. The bench corrects it.
- **Eyes.** One eye points about 5 degrees outward in the file. `cast.gaze` aims both at a point.
- **Credit** him beside every picture: Einar Rig (CC-BY) Blender Foundation | studio.blender.org.

He is one old man with a mechanical arm, so he fits few scenes.

## MetaHuman

A MetaHuman is the usual choice for a realistic face that fills the frame. This is a common opinion and was not tested here.

1. Create the person in MetaHuman Creator in Unreal Engine 5.6 or newer.
2. Export a DCC package with the head, body and texture maps. It leaves out hair and clothes.
3. Import it with [MetaHuman for Blender](https://github.com/Mesh-Wrights/MetaHumanForBlender), or with [Character DNA](https://github.com/poly-hammer/character-dna-addon) when the exact face rig matters. Both add-ons are GPL. Character DNA lists Blender 5.2 and needs a free account for part of its files.
4. Grow the hair with [the strand method](FINISH.md#hair) and add clothes.

### Read the licence first

Nobody here has read Epic’s full current terms. The points below come from search extracts and are not legal advice.

- **Keep every MetaHuman file out of this repository.** Epic lists the GPL as a licence its content cannot be combined with.
- **Two Epic texts disagree about Blender.** [The MetaHuman licence page](https://www.metahuman.com/license) allows any engine or creative software. [The content licence](https://www.unrealengine.com/eula/content) limits content that you acquire to use with Unreal.
- **Stay on the safer side.** Design your own character. Avoid items from the Fab shop and Epic’s ready-made hair and outfits until that conflict is settled.
- **Check the fee.** The Unreal licence was revised on 10 December 2026. The revision asks for paid seats above $10 million in yearly revenue. The MetaHuman page still says $1 million.

## Other tools

- **Human Generator** is a paid Blender add-on and an alternative when Unreal is not available. Its support for Blender 5.2 was not confirmed.
- **Character Creator** has a GPL importer for Blender. Check the export licence of each item.
- **Anny** and **MHR** are open body models. They give a bare body, so they add nothing here. Avoid Anny’s SMPL options, which have non-commercial terms.
- **SMPL, SMPL-X, STAR, SUPR and GHUM** are left out for their licences.
- **Motion files** from AMASS, LAFAN1 and Bandai Namco are non-commercial. CMU’s motion library has unclear terms for resale. The CC0 pose pack has still poses for standing, walking, running and sitting.
