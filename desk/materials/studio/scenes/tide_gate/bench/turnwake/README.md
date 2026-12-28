# A wake with a breaking lip

The [dawn](../../art/dawn.png) and [day](../../art/day.png) paintings show a near white tongue peeling away from the bowed track, a thinner second line and short crests below. At the same inlet gate the `model-6b` and `model-7c` dawn views lose most of those marks beside the spring. The accepted observation car and the four local contact crests in `model-7c` stay in place.

## Install and reverse

Inside the ferry branch immediately after [launch.replace](../../launch.py), add the following.

```python
from . import turnwake
result[tag]["turnwake"] = turnwake.build(s, result.get("water"))
```

Omit this call on a fresh assembly for the previous [spindrift](../../spindrift.py). In an existing scene, `turnwake.restore(s)` removes the optional mesh and restores both visibility flags on the original wake. The treatment adds no lights. Its materials are passive in all three moods.

[The new mesh](../../turnwake.py) uses 14,818 faces in place of the previous 29,400 visible faces. The hidden mesh remains available for reversal. Four swept foil intersections feed curved trails with shorter oblique forks. A thin diffuse and translucent sheet turns over a lower, wetter roller. Its feet and the ends of each tongue pierce the [T3 water](../../water/module.py). The surface height comes from the same [local grid sampler](../../spring.py) as the nearby cascade. Small lobes sit on the crests and the separated spray follows short backward flights. The geometry depicts one instant of a turn. It does not infer a boat speed from a simulated wave field.

## Visibility check

Run [check.py](check.py) from Studio with Blender on the path. Pass the archived assembly directory containing `code` and `dawn.json`.

```powershell
python -B -u scenes/tide_gate/bench/turnwake/check.py D:/Constellate-render-cache/TideGate/joint/model-7c
```

This CPU geometry check loads the archived modules, constructs a local patch of the archived moving sea and uses the new wake from the working tree. At the 1024 × 576 inlet camera, four samples per pixel count first hits on foam in front of the water and launch. The window spans x = 355…709 and y = 354…468 px. Below y = 410 is the lower band. The two upper regions divide at x = 565. The spring and step checks take priority.

| Region | Original px² | Revised px² | Original sun index | Revised sun index |
| --- | ---: | ---: | ---: | ---: |
| Aft trail | 1,539.75 | 1,913.75 | 7.33 | 99.65 |
| Forward runners | 429.25 | 625.00 | 1.10 | 19.24 |
| Lower wavelets | 228.25 | 247.50 | 9.35 | 16.25 |

The directional index sums the projected sample area times the absolute cosine to the dawn sun, weighted by the diffuse or translucent share on the illuminated side. A shadow hit on the ferry or foam excludes the sample. This checks which exposed faces can catch the low source. It omits the rest of the harbour, atmosphere, sky light, glossy paths, tint and postprocessing. Use the harbour proof to judge actual brightness. A change in the index cannot predict the same ratio in visible luminance.

* A first trial with a high closed back covered 2,126.25 px² aft yet scored just 5.38. The upper surface shadowed its own advancing edge. Opening the thin lip lets sunlight pass through while the lower shoulder remains in the water.
* Add `--straight` to remove only the 116 mm crossing swell from the lower wavelets. The unturned lower segments ran nearly parallel to the sun and scored 2.78 over 229 px². Allowing them to turn changes their exposure while retaining open water between the crests.
* All four trails overlap their matching contact lips. Intersections fitted to the mesh and the analytic contact roots differ by at most 0.355 mm. The grid sampler bounds the diagonal interpolation difference at 0.682 mm. A fixed 7 mm immersion hid one of the smallest lower rollers. The revised skirt enters the sea by 18% of the nominal crest height, capped at 7 mm. All 56 lips and all 56 lower rollers intersected the water mesh.
* No revised hits fell in the spring check (x < 506, y < 374) or the step check (x ≥ 554, y ≥ 454). At spring longitudes the highest new point reached y = 377.0. Over the stair longitudes the lowest reached y = 424.8. These checks use the fixed inlet, with the foreground pier omitted.
* Reversal recovered the original mesh, object and material counts and the original wake flags.
