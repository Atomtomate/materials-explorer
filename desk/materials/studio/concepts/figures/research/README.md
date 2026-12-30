# Research: what makes a rendered person convincing

[Agent guide](../AGENT-GUIDE.md) · [Study page](../index.html) · [All findings as data](findings.json)

This record keeps every finding that changed the figures, and the ones that did not hold up. Each entry in [findings.json](findings.json) says whether it was **tested** in this project's Blender 5.2.6, only **read** at its source, or **rejected**.

## The short answer

1. **Start from a finished film character when one fits the role.** Blender Studio's Einar holds up in a portrait and can be posed. He is CC BY 4.0. He is also one old man, so he fills one role.
2. **Build with MPFB for everyone else.** It gives any age, build and pose. Its hair, clothes and averaged faces are what give it away, so spend the effort there.
3. **Judge the result against a scan of a real person, in private.** The scans in HSRD-100 look like photographs. They show what skin, cloth and stance should look like. No picture of them goes into this repository or a published scene.

## Why the first people looked like wax

| Fault | Measured cause | What changed it |
| --- | --- | --- |
| Smooth skin | One 2048 pixel picture covers the whole body, so the face gets about 1.5 pixels per millimetre. A pore is 0.25 to 0.5 mm wide. | A second layer laid out in millimetres, made from real skin stamps |
| Glowing eyes | The painted iris is about 13.5 mm wide. A real one is [11.7 mm](https://doi.org/10.1371/journal.pone.0207710). It is also bright yellow. | Iris reduced to 11.7 mm, darkened, with less colour |
| Even shine | One roughness value for the whole face | Forehead and nose glossier than the cheeks, broken up at the pores |
| Flat face | A large sky light and a lamp beside the camera gave only 1.5 : 1 between the cheeks | One large window-like light to the side, a weak fill, a small rim |
| Wig-like hair | Strands follow flat strips and stop at a hard line | Still open |

None of these fixes makes the MPFB figure pass for a real person in a portrait. New skin and better light help a little at that size. The gain from the skin is clear only in a close view. Hair, clothes and face shape are what still give it away.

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
