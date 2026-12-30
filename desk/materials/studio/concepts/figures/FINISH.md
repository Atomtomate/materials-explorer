# Skin, hair, fur and eyes

[Study](index.html#hair) · [Guide](README.md) · [People](PEOPLE.md) · [Animals](ANIMALS.md)

These settings are for Cycles in Blender 5.2, with one unit equal to one metre. Every length follows the scene’s units. Where one unit is a millimetre, multiply lengths by 1000. Changing the scene’s unit scale setting does not do it for you.

## Skin

| Setting | Value | Reason |
| --- | --- | --- |
| Method | Random Walk (Skin) | Made for skin. The plain method changed in 5.2, so set this after any import. |
| Depth | 3.67, 1.37 and 0.68 mm for red, green and blue | Worked out from the measurements of Jensen and others, 2001 |
| Amount | `SSS strength` 1 | The pack ships with 0.2 |
| Units | `SSS radius scale` 0.001, and Subsurface Scale 1 inside the group | Turns those millimetres into metres |
| Direction | Anisotropy 0 | Matches how those values were measured |
| Index | 1.4, for both the surface and the light inside | Usual value for skin |
| Roughness | 0.44 | Chosen by eye |
| Oil | Clearcoat 0.12, roughness 0.28 | Chosen by eye |
| Pores | Scale 1500, strength 0.18 | Chosen by eye |
| Tint | `colorMixInStrength` 0 | Leaves the skin picture as its maker painted it |

MPFB’s “Enhanced SSS” skin has a trap. Its material group feeds the radius but leaves the shader’s own **Subsurface Scale** at 0.005, so depths entered in metres shrink 200 times. [`skin.py`](bench/skin.py) sets that scale to 1. An earlier version of the bench missed this and showed almost no depth.

With the correct depth, a portrait changed by less than 1 level out of 255 on average, in two separate tests. Expect the effect mostly in ears and other thin parts lit from behind. Spend time on clothes, hair, eyes and light first.

MPFB also has a “Layered” skin. In one test it added a slight natural mottling and took about half as long again to render. Try it for a portrait. It does not make a close face look real.

One depth for everyone is a simplification. In a slit test the same numbers spread red light 0.73 mm in pale skin and 1.66 mm in very dark skin. For very dark skin, try about 0.6 of the depth. That factor is an estimate.

## Hair

1. Take the hair mesh from the pack and follow each strip from root to tip.
2. Move each root onto the scalp and blend the first third of the strand towards it.
3. Under a hat, push the strands inside the crown, then look closely. A few still come through in [the portrait](plates/hair-strands.webp).
4. Add Blender’s own clump, curl and frizz nodes. They ship with Blender as CC0.
5. Write a `radius` of about 0.036 mm on every curve, thinner towards the tip. **Curves without that attribute render 1 cm thick.** Use thicker strands only when there are few of them and they are far away. The group picture uses 30,000 a head at 0.06 mm.
6. Tie the strands to the figure’s skeleton before you move it. [`locks`](bench/run.py) does this. Strands made directly with `groom.curves` otherwise stay behind.
7. Use the Principled Hair shader with the Chiang model and set melanin and redness. The Huang model was about 45% darker in red in a test.

The method needs strips that run from root to tip. It suits `long01`, `bob01` and `bob02`, and mostly `short03` and `ponytail01`. Keep the mesh for `afro01`, `braid01`, `short01` and `short04`. `short02` was not judged.

Pale hair needs many light bounces. In a test lock, 4 bounces lost 40% of its brightness and 12 lost 11%. Use 24 to 32 for blond, white or cream hair and fur. The bench uses 24 for the fur and the group, and 16 for the copper hair. The project’s room renderer stops at 5, so give a scene with pale hair its own setting.

MPFB’s [hair editor pack](PEOPLE.md#more-clothes-and-hair) has ready-made strand styles. Use it for beards, moustaches and short cuts, which have no suitable mesh. For long hair the mesh method gave a fuller result. In a trial, the pack’s `hair_to_shoulder` drew 23,430 strands and showed the scalp at the parting. A typical strand there is 0.18 mm thick, more than twice a real hair, which suits a full figure better than a portrait.

## Eyes

The high-poly eyes in the pack have an outer shell, but its texture is fully transparent. No lamp or window shows in the eye. `wet_eyes` in [`skin.py`](bench/skin.py) gives that shell a clear reflecting film with an index of 1.376.

- Block the reflection on the inner side of the film. Otherwise light leaving the eye is trapped and the iris darkens.
- **Do not turn on shadow caustics for a life-size eye in metres.** The iris rendered black in a test.
- For a full glass cornea, let shadow rays pass through it and turn refractive caustics off together. Used alone, the first setting made the iris 1.6 times too bright.
- Aim both eyes at one point in the scene.

## Fur

1. Merge the points of the body.
2. Measure the walking distance over the surface from the nose. Fur lies along the direction in which that distance grows.
3. Grow a dense short undercoat and fewer, longer guard hairs.
4. Shorten both on the face, ears and legs.
5. Read the colour from the body’s own texture at the root of each strand.

Lengths, density and roughness were set by eye. No published fur measurement was found for them.

## Wet surfaces

For a fish or a wet nose, add a thin coat with an index of 1.33 and low roughness over the existing material. Change nothing else, so the maker’s colour survives.

## Sources

- [Principled Hair](https://docs.blender.org/manual/en/latest/render/shader_nodes/shader/hair_principled.html) and [hair nodes](https://docs.blender.org/manual/en/latest/modeling/geometry_nodes/hair/index.html) in the Blender manual.
- Jensen, Marschner, Levoy and Hanrahan, *A practical model for subsurface light transport*, 2001. The values were read from the table in [pbrt-v4](https://github.com/mmp/pbrt-v4), where they are named Skin1.
- [The refractive index of the human cornea, a review](https://doi.org/10.1016/j.clae.2019.04.018), Patel and Tutchenko, 2019, found through PubMed. The usual figure is 1.376. Measurements that include the tear film run from 1.423 to 1.436.
- [Cycles report on failed shadow caustics](https://projects.blender.org/blender/blender/issues/96991).
