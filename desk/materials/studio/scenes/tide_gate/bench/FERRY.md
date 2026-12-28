# The dawn launch

The ferry is a [Tide Gate](../BRIEF.md) assembly at the mean waterline. The local bow points along positive X, rotated 20.5° out to sea. The hull is 3.95 m between tips before fittings. Its origin is at (1.80, 14.5, 0) m. Six native meshes hold the enamel hull, observation car, turbine, twin sails, four struts and two submerged blades, and the wake.

```python
from scenes.tide_gate import ferry

receipt = ferry.build(scene, state="field")
```

Build once in a clean scene. `field` reads `scene["tideCabin"]` with a default of true. The daylight guard always disables emission in `day`. The `control` state disables it at any hour. Cabin and running lights share the same switch. There are no helper lights. The three sources are emissive opal strips, amber edges and small running lamps. The strengths are artistic settings. The glazing mixes a Fresnel reflection with tinted straight-through transmission, and the sails use copper over a translucent backing. Neither models the thickness of the cloth or glazing.

## Check

Run the following command from Studio with Blender on the Python path.

```powershell
python -B -u -m cycles_device scenes/tide_gate/bench/ferry-check.py
```

Five cases exercise daytime, the disabled night group, enabled night, unlit dawn control and lit dawn. They check that the vertices stay identical, that all faces have positive area and that the number of active emissive materials is 0, 0, 3, 0 and 3. Add `--crop` for one 480 px dawn proof at the shared camera. It goes to `D:/Constellate-render-cache/TideGate/ferry/dawn.png`. The bench supplies a simple flat reflector. Check final mist contrast, water penetration and broken reflections in the assembled harbour.

At 1672 px wide, the brief's camera puts the rail ends near (832, 577) and (1128, 567) px, with the two upper sail corners near (858, 474) and (926, 476) px. The original painting places the launch slightly higher and farther right. The assembly keeps the brief's common placement. The wake is static aerated foam breaking through the nominal surface with scattered spray. Its ripples are independent of the tidal shelf's simulated surface. No emissive material is used for foam.

## Inspection on 28 December 2026

The five checks passed with six meshes, 29,259 vertices and 27,311 faces. In one 480 × 316 px proof on the shared CUDA device, the two copper sails separated clearly above the roof and all four struts could be seen at the waterline. The cabin was very bright. The foam and gilded inlay were subdued in backlight. I reduced the opal panel strength from 6.4 to 4.8, raised pearl centres on the chart and added translucent foam and broken crests along the shared turn of the wake. The numerical checks were repeated after these changes. The single proof predates them. Inspect their visual impact in the full harbour.
