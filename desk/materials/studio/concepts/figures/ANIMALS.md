# Animals

[Study](index.html#animal) · [Guide](README.md) · [Fur and wet surfaces](FINISH.md#fur)

There is no free tool that builds a convincing animal the way MPFB builds a person. The best free results come from scans of real specimens. Fur, wet film and pose can be added in Blender.

## Where to look

| Source | Good for | Licence | Seen here |
| --- | --- | --- | --- |
| [Barramundi](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/BarramundiFish) from the Khronos samples | A fish close to the camera | CC0 | Rendered |
| [Street Rat](https://polyhaven.com/a/street_rat) from Poly Haven, by Sean Buckley | A furred mammal close to the camera. No skeleton | CC0 | Rendered |
| [ffish.asia and floraZia](https://sketchfab.com/ffishAsia-and-floraZia/collections/cc0-public-domain-68d21405825940b79ec393fe4e07f7bc) | Fish, [crabs](https://sketchfab.com/3d-models/cc0-asian-paddle-crab-c-japonica-4915ee5a2d9f46af9a24d3b8da505d00), [octopus](https://sketchfab.com/3d-models/cc0-long-arm-octopus-octopus-minor-acf183a0a0214b58b86b6ad2eeb2eefb) and other specimens | CC0 where the licence field says so | Two fish tried from a reduced copy |
| [Badger](https://sketchfab.com/3d-models/badger-taxidermy-dbd716aed8e24091a32c171fd7a17cf7) by axonite | A real taxidermy specimen, 410,286 faces | CC BY | Page only |
| [Seagull](https://sketchfab.com/3d-models/seagull-dc42ffc81c86480e9e7f7752fa134174) by Dayvable | A light bird for medium and long shots, 4,352 faces | CC BY, tagged against AI use | Page only |
| [Fox](https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox) from the Khronos samples | Testing fur only. It looks like a toy | CC0 model, CC BY rig | Rendered |
| [Horse Rigged All Gaits](https://blendswap.com/blend/28627) on BlendSwap | A mammal with a skeleton, four gaits and particle hair | Listed as CC0 | Not opened |

On Sketchfab, trust the **licence field** and not the words in the title or description. The licences of the crab, octopus, badger and gull were read from Sketchfab’s own records. Downloading there needs a free account, so none of them was opened. BlendSwap’s licences rest on search extracts.

**What the trials showed.** Street Rat is the best free mammal found. Its Blender file opens in 5.2 with fur and whiskers in place, and single hairs, claws and ears still look right with the camera 20 cm away. Take the Blender file and not the glTF one, which arrives without the fur. A black sea bream from ffish.asia was convincing at whole-fish size. Up close, the reduced copy had black specks over the head and scales, so use the original file.

Most scans have one fixed pose and no skeleton. Blender’s own Rigify add-on includes skeletons for a horse, cat, wolf, bird and shark. All five were generated here without a window. Turn the add-on on with `addon_utils.enable('rigify', default_set=True)` after any factory reset. A skeleton still has to be fitted and bound to the body.

## Use a model well

1. **Record where it came from.** Save the address, licence, maker, date and file hash.
2. **Merge the points.** A glTF file can store each triangle separately. The fox arrived with 1,728 points and needed 290. Smoothing the separate triangles tore the body into flakes.
3. **Set the true length.** The model’s units are rarely right. The bench scales the longest side to the length you give in metres. For a bird with open wings, that side is the wingspan.
4. **Make it respond to light.** The ffish.asia files import as glowing surfaces that ignore your lamps. Put the image into the Base Color of a Principled shader. Delete stray parts such as a colour-checker cube.
5. **Set it on something.** Rest the feet or the lowest side on the surface and check the shadow.
6. **Judge it bare**, before adding fur or water. Neither hides a poor head or leg.
7. **Give it a reason to be there.** A gull looks at food, a dog leans on a leash.

## Bought models

For a dog or gull that fills the frame, [VFX Grace](https://superhivemarket.com/products/photorealistic-golden-retriever) had the strongest listings found. Its golden retriever starts at $349 and lists Blender 5.2. Its seagull costs $359 and lists support only up to 4.3. This is a judgement of shop pages. Nothing was bought.

Its licence has a clause against AI use. Ask the seller in writing whether a scene arranged with an AI agent is allowed. The model file must stay out of the repository.

## Left out

- **Blender Studio’s animals.** Its [film characters](https://studio.blender.org/characters/) include a dog, a cat, a whale and forest animals under CC BY. They are drawn for animated films, and several are tied to an older Blender. None was opened.
- **MakeHuman’s “animal” packs.** They turn a person into a costume figure with ears or a snout.
- **Infinigen’s creatures.** The licence allows them. One default fish, bird and big cat were generated here, and all three looked like toys.
- **SMAL, VAREN and BITE.** Non-commercial. They give body shape without a finished surface.
- **SAM 3D Animal.** No licence file was found.
- **Digital Life 3D.** Mostly non-commercial. Two turtle models are listed as CC BY.
- **Blendkit animals.** Fine for pictures. Its terms do not let you pass on the files.
- **Image-to-3D tools.** No good animal result was found.

## The gap

**No free, furred mammal that can be posed has been proven here.** Street Rat stands in one position. Two others are listed with both a skeleton and hair, and neither has been opened. The [horse](https://blendswap.com/blend/28627) is listed as CC0 and was made for Blender 2.9, so its materials and old particle hair will need converting. A [red fox](https://www.blendswap.com/blend/24920) is listed as CC BY-SA without a version number. Open either file with scripts disabled.

The other route is a detailed CC0 body with a coat from [the bench](bench/animal.py).
