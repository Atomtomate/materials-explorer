# Spring spillway

[The Tide Gate](../BRIEF.md) places the 2.25 m spillway between the signal and the ferry. From the shared camera at 1672 pixels wide, its lip spans roughly x = 655–789 at y = 348. The previous centre at x = 560 lay behind the signal rim. The new trajectory lands at (758, 597) in the image. A broken sweep of foam runs left towards the plume and sea smoke.

```python
from scenes.tide_gate import cascade

receipt = cascade.build(scene, state="field")
```

The stone arch, recessed copper barrel, brass facing and dark footholds stay in place for both states. The water leaves (−1.92, 21.60, 4.00) m at (0.831, −2.879, 0) m/s. With downward acceleration 9.81 m/s², the centre reaches (−1.17, 19.00, 0) m in 0.903 s, moving at 9.35 m/s. These values define the pose. Small differences in lateral speed separate eight closed tongues. The cross sections thin as the water accelerates. Short ribbons break away along each tongue and secondary jets spray outwards from the impact.

The clear control keeps every vertex of the main fall, with a refracting boundary at index 1.333. The field state adds entrained air through graded transmission, a translucent lobe, separate foam and 816 velocity-aligned drops. The mixed surfaces stand in for scattering from many bubbles. This is a fixed pose with no fluid solver, calibrated turbidity, helper light or emission. The sea, receiving plume and mist remain separate components.

## Check

Run from Studio with Blender on the Python path.

```powershell
python -B -u -m cycles_device scenes/tide_gate/bench/cascade-check.py
```

In Blender 5.2.6 both states passed the positive area, manifold edge, signed volume, no emission and scene preservation checks. All 11,400 vertices of the main fall matched exactly. The field state used five objects and 33,305 faces before the masonry and metal bevels. The control used three objects and 14,357 faces.

Append `--crop D:/Constellate-render-cache/TideGate/cascade/check.png` for one 480 × 480 dawn crop. Two plain matte receivers replace the city and tidal water on that bench.

The initial 24-sample CUDA crop showed bright rims in the backlight, dark vertical bands where clear lanes looked onto the cliff and pointed jets at the base. The revised model gives the mouth a flared copper liner, adds air in the clearest lanes, shortens the rebound jets and sheds 112 extra droplets from the crests. Geometry checks passed again. Check the revised shading and spray against the actual shoreline, mist and ferry in the assembled view.

