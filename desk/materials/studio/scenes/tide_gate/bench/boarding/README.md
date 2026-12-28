# Boarding lights on the Tide Gate launch

With the field ferry and `launch.replace(s, water)` installed, use the following in the host in place of its `cabin.build` call. Keep the existing wake and Cabin light group assignment.

```python
from . import boarding
result[tag]["cabin"] = boarding.build(s)
```

Call `boarding.restore(s)` to return to the original observation car. The two previous trials live unchanged in `cabin.py`.

## Why the first hoods lit up

I checked the inlet camera and pass data from `joint/compass-1`. Its lowered metal vanes screen all 2,700 sampled points on the lamps from the camera. The evaluated fixture has the same 212 faces as its source and no bevel or other modifier. Camera rays hit no reversed surface. Occlusion of the source therefore missed the important paths through the passive fittings.

Of 7,120 first hits on the old assembly, 1,076 reached an opal face after one ideal reflection, 1,731 after two, 155 after three and 23 after five. The black ribs have metallic weight 0.49 and a 0.28 coat with roughness 0.115. The adjacent bronze has metallic weight 0.69 and a 0.20 coat with the same coat roughness. Grazing reflections between those faces explain why the long slots appeared filled with amber. The old Cabin pass supports this reading. Where at least 8 of 16 camera samples first met one material, mean raw Cabin Y was 1.479 on black ribs (140 pixels), 0.569 on bronze (156) and 0.127 on blue (135). Pixels also include filtering, adjacent surfaces and indirect light.

The replacement has three small tilted oval opals. Each lens closes the inside of a cast shoe with an open, rounded lower rim and a rough, uncoated, oxidised throat. Navy enamel, narrow bronze edges and a pair of spun brass fasteners face the quay. All three fixtures intersect the keel. On the evaluated mesh each stem and both screws meet their shoe. No lens intersects the keel, stem or screws. The outward face normals point down and towards the quay. There are no separate light objects, ray switches or overlays.

The original window faces have area 0.379234 m². They retain 1.6 times their initial radiance. The three opals together cover 0.033656 m² and share the remaining 0.8 times the original area-weighted RGB. The combined budget is 1.096239 in area-weighted Y, equal to 2.4 times the unmodified windows. This counts each emitting face once. Escaping flux also depends on the surrounding metal. Navigation lamps are unchanged.

## Geometry checks

From the Studio root with its Python path and bpy installed, set `$study` to the absolute folder for the archived compass-1 renders. Use `-B` on all runs. The host code comes from `$study/code`. The current boarding module and the EXR reader in this bench tree are loaded separately.

```powershell
$study = 'D:/Constellate-render-cache/TideGate/joint/compass-1'
python -B scenes/tide_gate/bench/boarding/probe.py $study
python -B scenes/tide_gate/bench/boarding/probe.py $study --guards
python -B scenes/tide_gate/bench/boarding/field.py "$study/night-windows" "$study/night-ports"
```

The first probe rebuilds the archived boat and a bounded subset of the original wave mesh. It tests double-sided evaluated faces in world space with the two transparent pane finishes omitted. It follows at most six ideal specular reflections from a 4 × 4 sample grid in each crop pixel around the fittings. Sixteen additional cosine-weighted directions from each visible point test the direct diffuse path to an opal. The guard pass checks the dawn, daytime, switch-off and control cases along with geometry identity, validity, lamp group and reversal.

| Witness | Windows | Old ports | Boarding |
| --- | ---: | ---: | ---: |
| Evaluated fixture faces | 0 | 212 | 1,062 |
| Visible source samples from inlet camera | — | 0 / 2,700 | 0 / 3,072 |
| Visible source samples at 1.10 m eye height | — | 0 / 2,700 | 0 / 3,072 |
| Visible source samples from reflected eye | — | 2,394 | 3,072 |
| Reflections reaching a lamp from the housing | — | 2,985 / 7,120 | 1 / 3,219 |
| Cosine-weighted directions reaching a lamp | — | 818 / 113,920 | 0 / 51,504 |
| Flat mirror projected Y | 788.25 | 2,156.42 | 1,119.03 |
| Wave mesh projected Y | 553.69 | 934.23 | 675.54 |

The last two rows sum source Y times projected pixel area over the channel, at 3 × 3 samples per pixel. The wave test includes obstruction by the boat and other waves along both segments. The flat test uses a reflected eye without wave occlusion. These are geometric comparisons. Facet normals, ideal mirrors and straight transmission omit the wave shader, roughness, Fresnel losses, scattering and surrounding harbour. The predicted gain of 22% over windows on the wave mesh needs a field measurement.

## Field measurements

Add a new frame stem as a final argument to `field.py` when the matching JSON and raw Cabin and Natural EXRs exist. The script reuses the window, blue hull and water areas from `bench/cabin/compare.py`. The added chine rectangle spans [588,639) × [363,372) on the 1024 × 576 gate. This is a wider witness than the narrow strip used for the earlier model-9 review. All values below are mean linear Y from Cabin alone.

| compass-1 case | Windows | Blue hull | Chine | Channel | Wider channel |
| --- | ---: | ---: | ---: | ---: | ---: |
| Windows | 0.89042 | 0.0000014 | 0.0000036 | 0.03002 | 0.02176 |
| Old ports | 0.59387 | 0.06913 | 0.30315 | 0.11579 | 0.05567 |

To catch a bar hidden by a low average, `chineRuns` reports the longest horizontal run of pixels above Cabin Y 0.20. I chose this as a diagnostic threshold. In compass-1 the old ports exceeded it on 266 of 1,078 samples in the chine rectangle, with a longest run of 13 pixels, or 8.67 pixels at 1024. The old ports in the full model-9 frame gave 9 pixels at 1024. The window trial had zero above threshold. Check the new chine in the beauty image at delivery size as well. A bright isolated screw can be appropriate. A continuous amber return is a failure even if its average is low.
