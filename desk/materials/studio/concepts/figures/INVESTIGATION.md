# Investigation: people and animals

[Guide](README.md) · [Agent guide](AGENT-GUIDE.md) · [Study page](index.html) · [Findings as data](research/findings.json)

This is the record of what was tried, what it showed and what was dropped. For the steps to follow, use the [agent guide](AGENT-GUIDE.md).

Each entry carries one label for its evidence.

| Label | Meaning |
| --- | --- |
| **Picture** | A render in [`plates/`](plates/settings.json) shows it |
| **Number** | A measurement is recorded in [`checks.json`](checks.json) or [`findings.json`](research/findings.json) |
| **Noted** | Someone in this project saw it and wrote it down. No picture was kept, so check it before you rely on it |
| **Read** | It comes from a source and was not tried in this bench |

Unless an entry says otherwise, renders used Cycles in Blender 5.2.6 on a processor, 64 samples and seed 173. [The settings file](plates/settings.json) has the details of each plate. The project owner judged the people on 31 December 2026. Nobody outside the project was asked.

## 1 · Do the MPFB people pass for real people?

No. **Picture.**

The table uses a head height of 0.23 m and the lens and camera distance in [`run.py`](bench/run.py).

| Plate | Head, share of picture height | What gives it away |
| --- | --- | --- |
| [Five people](plates/people.webp) | 8% | Everyone stands square and faces forward. The clothes have painted creases. The hair of the second person from the left looks like a smooth cap. |
| [Two travellers](plates/passengers.webp) | 8% | Arms hang away from the body, the man’s fingers curl around nothing, and the jackets do not fold at the elbow. |
| [One figure](plates/figure.webp) | 9% | The same clothes problem. The feet are pressed together. |
| [Portrait](plates/hair-strands.webp) | 43% | Smooth skin, an even face, a hard hairline and hair in thick locks. |

**Decision.** Treat MPFB figures as stand-ins. An earlier version of the guide allowed a head of up to a third of the picture height. No picture supported that, so it was withdrawn.

**A second round did not solve it.** It added individual faces, hair grown from the scalp, better stances, corrected skin colour, pores and two tailored garments. [The research notes](research/README.md#what-was-wrong-and-what-improved-it) record what each step improved. The project owner then judged the figures on 31 December 2026: unrealistic skin, cloth like plastic, questionable poses and no skin folds. MPFB was **rejected** as a base for realistic people. It holds no folds or worn cloth, and finishing could not add them.

**Lesson.** Test the bare base in a close view first, and ask someone else to judge early. Both sessions that worked on these figures praised the second round before the owner saw it.

**Still open.** No size between 9% and 43% has been rendered, and the faults have not been tested one at a time.

## 2 · Is it the skin?

Partly, and mostly up close.

- **The map is too coarse. Number.** One picture 2,048 pixels wide covers the whole body. The face gets about 1.5 pixels per millimetre, and a pore is 0.25 to 0.5 mm wide. No shader setting can bring back detail that the map does not hold.
- **The depth of light was wrong by 200 times. Number.** MPFB’s material group leaves Subsurface Scale at 0.005, so depths given in metres shrank to almost nothing. [`skin.py`](bench/skin.py) sets it to 1, and the check now reads 3.67, 1.37 and 0.68 mm.
- **Correcting it hardly showed. Noted.** Two portrait tests changed by less than 1 level out of 255 on average. The correct value stays, but it does not cure the waxy look.
- **A second layer of pores is being tested.** [`face.py`](bench/face.py) lays real skin stamps over the map in millimetres. The research notes report a clear gain in a close view and little at portrait size. The pictures are not in the repository yet.

## 3 · Is it the light?

Only a little, so far. The first set lit both cheeks almost equally, at [1.5 to 1](research/findings.json). **Number.** A large light from one side gives the face more shape. The research notes call the gain on this figure small, because hair, clothes and face still give it away. The matched pair of pictures is not in the repository yet.

## 4 · Why does skin come through the clothes?

**Picture and number.** The body and pose stayed the same in [this pair](index.html#garment). Two patches of skin broke through the skirt, at 64 of 6,770 test rays. After the repair the count was 0 of 5,556. Across [the eight figures of the first round](checks.json), four showed skin before the repair and none did after it. Of the eight newer recipes, three keep 1 to 3 rays that find skin.

| Attempt | Result |
| --- | --- |
| Check the cloth as shown in the viewport | Missed holes, because Blender smoothed the cloth only at render time. **Noted.** |
| Hide all covered skin | Cut a jagged hole at the collar and left notches at the hem. **Noted.** |
| Hide covered skin, keep two rings near each opening and draw them in by 9 mm | Kept. **Picture.** |
| Treat a shoe top like skin | Kept. A sock in some shoes had pushed through the trouser leg. **Noted.** |

**Limit.** The count covers only the middle of the main garment. It says nothing about collars, hems, most sleeves or hands resting on cloth.

## 5 · Can a hair mesh become real hair?

It becomes strands, but it still does not look like natural hair. **Picture.** [The pair](index.html#hair) keeps the style, body and light. The strands let low sun through and separate at the edge. Their colour also changes, because it comes from pigment and not from the painted map. The two sides therefore differ in more than shape.

- The roots still follow the pack’s flat strips. This leaves thick locks and a hard hairline.
- Strands come through the crown and brim of [the hat](plates/hair-strands.webp), on the right. `tuck` in [`groom.py`](bench/groom.py) was meant to stop this and does not fully do so.
- Curves without a `radius` value rendered 1 cm thick. **Noted.**
- The Huang hair shader came out about 45% darker in red than the Chiang one. Chiang was kept. **Noted.**
- In a pale test lock, 4 light bounces lost 40% of the brightness and 12 lost 11%. **Noted.**
- The hair pack’s `hair_to_shoulder` showed the scalp at the parting. The pack was kept for beards and short cuts, as worn by [the man in the bowler](plates/passengers.webp). **Noted** for the parting, **picture** for the beard.

## 6 · Why do the eyes look dead?

**Picture.** The outer shell of MPFB’s eye is invisible, so no lamp shows in it. [A clear film](index.html#gaze) brings back the highlight. The person still does not look alive.

| Attempt | Result |
| --- | --- |
| Film that reflects on both sides | Trapped the light and darkened the iris. The inner side is now blocked. **Noted.** |
| Shadow caustics, which bend light through a glass cornea | The iris turned black at life size in metres. **Noted.** |
| Glass cornea that lets shadow rays through | The iris was 1.6 times too bright until refractive caustics were turned off too. **Noted.** |
| Smaller eye opening | Rejected. The opening is already narrow beside [published sizes](https://doi.org/10.1007/s10792-023-02669-3). **Noted.** |

The painted iris is also too large, about 13.5 mm against [a measured average of 11.7 mm](https://doi.org/10.1371/journal.pone.0207710). **Number.** `iris` in [`face.py`](bench/face.py) corrects the size.

## 7 · Would a finished person work better?

Yes. **Picture.** [This pair](index.html#base) puts the MakeHuman base, with every finishing step, beside Einar. Camera, light, seed and renderer are the same. They are two different men, so it compares two starting points and not a single change. In a portrait with the head at about 44% of the picture height, Einar shows furrows, eye bags, blotched skin and scuffed leather. The other face is even and his jacket smooth. [At full figure](plates/einar-platform.webp), with the head at 9%, Einar’s clothes still look worn and layered.

**Limit.** He is one old man, and a lined, bearded face hides more than a young one. The project owner has not judged these pictures.

| Source | Result | Limits |
| --- | --- | --- |
| [Einar](https://studio.blender.org/characters/einar/) by Blender Studio, CC BY 4.0 | Kept for that one role. **Picture.** | His skin turns too red in Cycles and needs [a correction](bench/cast.py). Credit: Einar Rig (CC-BY) Blender Foundation, studio.blender.org. |
| [HSRD-100](https://huggingface.co/datasets/digitalrealitylab/HSRD-100), scans of 10 people in 10 poses each, CC BY 4.0 | Looks like a photograph at full figure and in a portrait. **Noted.** Pictures will not be added. | Private reference only. Fixed pose, modern clothes, torn long hair. Some files lack part of their colour. |

The scans show real people. Their page mentions informed consent for data collection and does not mention model releases. See [the research notes](research/README.md#people-in-scans) before using one.

**Decision.** Use scans of real people only as a private reference while working, for example to compare skin, cloth or stance. Do not put a scan, or a render of one at any size, in this repository or in a published scene. A free licence covers the file, but publishing pictures of real people may need more than that. This replaces an earlier decision that allowed them as background figures. The findings about scans therefore stay without a picture.

## 8 · What works for animals?

| Trial | Result | Decision |
| --- | --- | --- |
| [Street Rat](plates/rat.webp), 148 mm long | Fur, whiskers and claws hold up with the camera about 20 cm away. **Picture.** | Use it. Take the Blender file, because the glTF one arrives without fur. |
| [Barramundi](index.html#animal), dry and wet | Works as imported. The water film adds sharper highlights. **Picture.** | Use it for a still fish. |
| [Fox with a coat](index.html#fur) | 384,000 strands soften the outline. The 290-point head, ears and legs still look like a toy. **Picture.** | Test body only. Start from a detailed animal. |
| Fox before its points were merged | Smoothing tore the 1,728 separate points into flakes. **Noted.** | Always merge first. |
| Sea bream from ffish.asia, reduced copy | Convincing at whole-fish size, black specks up close. **Noted.** | Try the original file. |
| Infinigen’s fish, bird and big cat | All three looked like toys. **Noted.** | Rejected. |

**Still open.** No free, furred mammal that can be posed has been shown to work. [Two candidates](ANIMALS.md#the-gap) have not been opened.

## 9 · Rejected

| What | Why | Evidence |
| --- | --- | --- |
| SMPL and similar body models, SMAL, VAREN, BITE | Non-commercial terms, and only a bare shape | Read |
| Random MakeHuman face sliders | Faces look distorted, because real features vary together | Noted |
| The ZOZO cloth solver | Its makers call it not production ready, and slow on a processor | Read |
| Digital Emily 2, free Ten24 and 3D Scan Store heads, Hair20K | Reported as non-commercial or research only. The pages were not opened. | Read |
| Four clothing items in the installed packs | Marked AGPL3 inside the file. [Their names](AGENT-GUIDE.md#4--write-the-recipe) are in the agent guide. | Number |
| Image-to-3D tools | No good animal result was found | Read |

MetaHuman is not on this list. It is the next base to test. [Its licence](PEOPLE.md#read-the-licence-first) needs reading first.

## Reproduce the pictures

The published people, their hair and their eyes came from the bench at commit `d36f6d2`. The bench has changed since then. To repeat those pictures, check out that commit in a separate working copy. The clothing pair and the animals use steps that are still in the current bench.

## Add an entry

State the question, what stayed fixed, the result, the decision and what would change it. Give it a label from the table at the top. Add a failed trial too, with its picture when there is one.
