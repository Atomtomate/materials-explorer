# Two crests above the Tide Gate

**Use the staggered bank, `ledge`, at five volume bounces.** The higher cloud curls over a blue gap above the eastern mechanism. Its daylight rim is 2.26 times as bright as its shaded underside. The ring tip remains clear. The central break protects the dry shaft and the bright streak across the water. The pale shelf beneath the crest still reads too evenly against the [day](../../art/day.png) and [dawn](../../art/dawn.png) paintings.

[Compare all 36 pairs](compare.html) · [Light paths and tradeoffs](OPTICS.md) · [Method](METHOD.md) · [Replay](REPLAY.md) · [Report](report.json) · [Readings](measurements.json)

## Same inlet, one change

All six views use the assembled seven-component harbour. Each row keeps the 32 mm camera, 1,024 × 576 frame, 640 × 252 border, world, mechanism, waves, mist, light switches, 36 samples, seed 1827, five volume bounces and 0 EV. Day switches off all local emitters. Daylight enters from the upper right. The warm low sun at dawn and moonlight at night reveal the same cloud field.

| Original 23 billows | Staggered bank, 42 billows |
| --- | --- |
| [![Original in daylight](plates/harbour-base-day-5-1827.webp)](plates/harbour-base-day-5-1827.webp) | [![Ledge in daylight](plates/harbour-ledge-day-5-1827.webp)](plates/harbour-ledge-day-5-1827.webp) |
| [![Original at dawn](plates/harbour-base-dawn-5-1827.webp)](plates/harbour-base-dawn-5-1827.webp) | [![Ledge at dawn](plates/harbour-ledge-dawn-5-1827.webp)](plates/harbour-ledge-dawn-5-1827.webp) |
| [![Original at night](plates/harbour-base-night-5-1827.webp)](plates/harbour-base-night-5-1827.webp) | [![Ledge at night](plates/harbour-ledge-night-5-1827.webp)](plates/harbour-ledge-night-5-1827.webp) |

The blue opening replaces a white backdrop. That costs some separation along the fine brass. At night, 642 neighbouring pairs on the original gate give a median printed difference of 18.8 out of 255, down from 33.4. The later nested arm clears 10% cloud by 3 px and 50% cloud by 7 px. Its upper needle still touches a thin fringe.

## Install on a private copy

Use the [original](../module.py), [layout](../cumulus.py), [two crests](../spire.py) and [trimmed hull](../tight.py) files together. Replace the sky call once in a clean scene. The public component and [first series](../README.md) remain available at their original paths.

```python
from scenes.tide_gate.sky import tight

record["parts"]["sky"] = tight.build(scene, "field", treatment="ledge")
bpy.context.view_layer.update()
```

[Replay](REPLAY.md) also gives the in-place conversion for a model-5 scene containing the original spire. The call adds zero lights and leaves exposure, camera and the host's night switches alone.

## What changed

| Daylight comparison | Billows | Seconds |
| --- | ---: | ---: |
| [Original bank](compare.html#harbour-base-day-5-1827|harbour-ledge-day-5-1827) | 23 | 37.78 |
| [Break the bar into shorter groups](compare.html#harbour-base-day-5-1827|harbour-layout-day-5-1827) | 34 | 56.63 |
| [Tighten the falloff](compare.html#harbour-layout-day-5-1827|harbour-crown-day-5-1827) | 34 | 68.17 |
| [Lift the two crests](compare.html#harbour-crown-day-5-1827|harbour-towers-day-5-1827) | 42 | 95.73 |
| [Add cellular erosion](compare.html#harbour-towers-day-5-1827|harbour-spire-day-5-1827) | 42 | 128.46 |
| [Trim the empty envelope](compare.html#harbour-spire-day-5-1827|harbour-tight-day-5-1827) | 42 | 48.76 |
| [Stagger the rear lobes](compare.html#harbour-tight-day-5-1827|harbour-ledge-day-5-1827) | 42 | 49.15 |

A single run on a shared GTX 980 Ti with CUDA in Blender 5.2.6 LTS, excluding queue delay. Dawn took 33.67 → 45.48 s and night 61.95 → 40.25 s. Repeat the timings locally before budgeting a larger view. The [Nubis visual breakdown](https://www.advances.realtimerendering.com/s2017/Nubis%20-%20Authoring%20Realtime%20Volumetric%20Cloudscapes%20with%20the%20Decima%20Engine%20-%20Final%20.pdf#page=56) motivated the cellular trial. All pictures and numbers here come from this study.

- **Self-shadow.** Staggering the rear lobes moves two into the midday sun path above the shoulder. The underside loses 43.3% of its linear luminance. The bright rim loses only 2.4%.
- **Light leakage.** Trimming the mesh removes 28 coincident face pairs. In a white-background transmission test the old boxes passed 53.9% across the seam against 21.1% predicted. The replacement passed 20.9%. In a separate [model-5 night check](compare.html#watch-spire-night-5-1827|watch-ledge-night-5-1827), the longest dark run along row 39 shrinks from eleven to three pixels after masking stars. The shorter line at (951, 58) follows a real cavity in billow 36.
- **Scattering depth.** Two dawn seeds give 0.6% more linear light in the upper core and 3.2% more in the lower fold when raising the limit from five to eight. That buys 0.18 and 1.09 printed levels. The aperture stays fixed.
- **Delivered light.** One extra billow across the original opening cuts direct light by 84.5% on a water-level meter and 73.0% at slot height. The real wave streak loses 86–87% of its glossy light across both seeds. The unobstructed cloud cone leaves the hardware in control of which directions get through. The nested arm brings the two water masks into strong overlap. They were disjoint in the original sample.

## What each test can establish

The [optical record](OPTICS.md) separates the full harbour renders, the sky-only depth tests, the black-world meter and the geometric visibility calculations. Where a mesh appears dark, a clear path through the cloud can still be blocked at the gate. The original 25° bench omitted the visible sun image. The later harbour uses a physical 0.65° source and a separate visible disc at 22.5° bearing.

The frozen harbour lives at `D:/Constellate-render-cache/TideGate/joint/hatch-3`. Its `survey.json` SHA-256 is `91b87fd463d956eeea1a0d82162417179e11dfdda375803793dc5efebc7665e0`. The original border readings are cross-checked against the three corresponding full-frame EXRs from `joint/model-3`. Only the later seam, arm clearance and geometry transfer use `joint/model-5`. The [readings](measurements.json) include source hashes, sample counts, all 49 render intervals, queue waits, compared pass names and 36 pair definitions. The large raw images stay under `D:/Constellate-render-cache/TideGate/sky/spire`.
