# Research: what makes a rendered person convincing

[Agent guide](../AGENT-GUIDE.md) · [Study page](../index.html) · [All findings as data](findings.json)

This record keeps every finding that changed the figures, and the ones that did not hold up. Each entry in [findings.json](findings.json) says whether it was **tested** in this project's Blender 5.2.6, only **read** at its source, or **rejected**.

## The short answer

**The people built here are not realistic enough.** The project owner judged them on 31 December 2026: unrealistic skin, cloth like plastic, questionable poses and no skin folds. Beside Einar, in the same renderer and light, that is plain to see.

| MakeHuman base with every finishing step | Einar |
| --- | --- |
| ![An old man with grey hair in a green jacket. His skin is even and his cloth is smooth.](../plates/base-standin.webp) | ![An old man in a knitted cap and leather coat. His face has deep furrows, eye bags and blotched skin.](../plates/einar-portrait.webp) |

The light, the camera, the seed and the renderer are the same. Einar Rig (CC-BY) Blender Foundation, studio.blender.org.

1. **The base decides.** MakeHuman's body and its 2048 pixel skin hold no folds, no blotches and no worn cloth. Two rounds of finishing made the figures better, and none of it could add what the base lacks. Use them only as stand-ins or small in the background.
2. **For one old man, use Einar.** Blender Studio made him for film. His furrows, knitted wool and scuffed leather are in the file. He is CC BY 4.0.
3. **For everyone else, the next base to test is MetaHuman.** It is built from scan data, and the sources we read single it out for skin and wrinkles. It needs Unreal Engine and a graphics card, so it could not run in this environment. [What is known about it](../PEOPLE.md#metahuman).
4. **Judge against a scan of a real person, in private.** No picture of a scan goes into this repository or a published scene.

## The method, for any kind of figure

None of this depends on a period, a costume or a setting. It is what two rounds of research and testing taught us, mistakes included.

1. **Choose the base by its worst close view.** Render it bare at the size you need, beside the best reference you have. If folds, colour variation or cloth wear are missing, change the base. We finished a weak one for a day first.
2. **Name what gives the figure away.** Put it beside a reference in the same light and at the same size. Write down the first thing that looks false, not everything.
3. **Fix the large shapes first.** Stance, then clothes, then hair, then the shape of the face, then skin, then eyes. Pores cannot rescue a doll's face and a wig.
4. **Reuse finished work and fit it.** A tailored garment, a learned head shape and a film character each beat what we could generate. The effort goes into fitting them to your body, once, in a script.
5. **Use what differs between people.** Averages look artificial. Draw one individual, let the two halves of the face differ by 0.8 mm, put the weight on one leg and let the hairline wander.
6. **Take numbers from measurements.** Iris width, hair density, light paths in skin and skin colour all have published values. Guesses were wrong each time we checked one.
7. **Draw several and choose by eye.** Eight small portraits take about four minutes on four processor cores. No number told us which face worked.
8. **Change one thing per picture.** Keep the camera, light and seed. Otherwise you cannot tell which step helped.
9. **Put everything together early, and let someone else judge.** Each part passed on its own while the whole person still failed. We grew used to our own pictures and called them convincing too soon.

The rest of the library covers the setting: [light and shadow on form](../../index.html#concept=lighting), [roughness](../../index.html#concept=roughness), [light passing through thin parts](../../index.html#concept=scattering) and [the final grade](../../index.html#concept=grade).

## What was wrong and what improved it

Each step helped. Together they did not make a realistic person.

| Fault | Cause | What improved it |
| --- | --- | --- |
| Doll's face | MakeHuman averages its faces, and both halves match | A face drawn from Google's GNM model, 0.8 mm uneven |
| Wig-like hair | Strands followed flat strips and stopped at a hard line. The crown was bald. | Hair grown from the scalp with a drawn hairline |
| Shop-dummy stance | Weight on both legs, arms held away from the body | Weight on one leg, turned chest, uneven arms |
| Clothes like tubes | Pack garments follow the body and have no folds | Tailored CC BY garments, refitted by script |
| Brick-red dark skin | The pack's maps hold 2.5 to 5.3 times as much red as green | Colour scaled to a reference chart |
| Blond instead of grey hair | One low pigment value for every strand | White strands mixed with dark ones |
| Smooth skin | One 2048 pixel picture covers the whole body, so the face gets about 1.5 pixels per millimetre. A pore is 0.25 to 0.5 mm wide. | A second layer laid out in millimetres, made from real skin stamps |
| Glowing eyes | The painted iris is about 13.5 mm wide. A real one is [11.7 mm](https://doi.org/10.1371/journal.pone.0207710). It is also bright yellow. | Iris reduced to 11.7 mm, darkened, with less colour |
| Even shine | One roughness value for the whole face | Forehead and nose glossier than the cheeks, broken up at the pores |
| Flat face | A large sky light and a lamp beside the camera gave only 1.5 : 1 between the cheeks | One large window-like light to the side, a weak fill, a small rim |

**Still wrong.** There are no folds at the eyes, mouth, forehead or neck. Skin has pores but no blotches or veins, so it looks like tinted plaster up close. Cloth shows little weave or wear. Expressions are stern. The parting is slightly wide. Hands are empty and cannot hold anything yet. There are no curls, plaits or beards grown from the scalp, and only two period garments. A leg comes through the working dress in poses other than the three in `stance.py`.

## Traps found while testing

- **Some scans lack a colour picture.** The OBJ gives each face a material ending in `_u0_v0` or `_u1_v0`, but the archive holds only the first picture. The other faces show pale patches. Count them for the exact file you use. Pose `HSR0161-Body-002` looked complete at the smallest size and lacks colour on 56,743 of 1,000,003 faces at full size. `cast.scan` reports the number.
- **Scans arrive with Z up.** Blender's default for OBJ lays the person on their back.
- **Scraps of studio floor** stay around the shoes. A floor raised by 1 cm hides them.
- **Long hair tears into sheets.** Prefer short hair, tied hair or a hat.
- **The archives name a price.** `pose_metadata.json` holds “Price Commercial” and “Price Personal”. They most likely describe the maker's full library, which is sold. The [dataset page](https://huggingface.co/datasets/digitalrealitylab/HSRD-100) says that HSRD-100 itself is CC BY 4.0 and allows commercial use. Read on 30 December 2026 at commit `30afa4d7`.
- **Einar turns too red in Cycles.** His colours were balanced for the preview renderer. The fix is in `cast.einar`.

## People in scans

The scans show real people. The project owner decided on 30 December 2026 that they serve as private reference only. Never commit, publish or share a scan or a render of one, at any size and from any side. Report what you learn from them in words or numbers.

The licence would allow more. The [dataset page](https://huggingface.co/datasets/digitalrealitylab/HSRD-100) says CC BY 4.0 and that everyone gave informed consent for data collection. It does not mention signed model releases, and a free licence for a file does not settle the rights of the person it shows. The archives also hold a file with an alias, age and body data. Do not copy it.
