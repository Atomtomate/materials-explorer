# Materials Explorer roadmap

**Goal** — Let a designer or agent reuse a visual decision across interfaces, objects and scenes, then reproduce it from saved settings. A native render can be the finished result.

## Where we are

- **One gauge works in four places.** A control, a wrist cuff, a cabinet and a signal panel share the gauge. [Find a part](library/browse.html), change its [construction](library/comparison.html), [finish](library/index.html?study=shared-alloy) or [light](library/index.html?study=station-light), then reopen it through the editor or [agent tools](library/AGENTS-API.md). [Reuse a part or preset](workstreams/README.md#what-a-design-session-adds) before adding another.
- **Phase 2 passed for Station 3A.** The [placement study](../../../output/nocturne/scene-trial/index.html) used the same panel on a bench and a railing. The [native renderer](library/trial/README.md) checks the contact points on each support. AI refinement is optional and can alter fine details.
- **Two different assemblies can use the same oak bench.** The [wrist cuff study](../../../output/nocturne/bench-study/index.html) holds the design fixed while changing the light or the camera. All four strap ends touch the wood. Choose a high view for the pointer and a low view to inspect the gap under the leather. At 240 px, reflected light can obscure the reading in the low view. Use the saved value for precision.

## Delivered · reusable scene placement

Choose **Place in scene** on a saved signal panel or wrist cuff, or open a fitted example.

| Combination | What to try |
| --- | --- |
| [Station 3A on oak](library/index.html?place=station&support=bench) | Slide the panel up to 8 mm either way, then raise the camera. |
| [Station 3A on the railing](library/index.html?place=station&support=rail&light=platform) | Keep the centred brackets fixed and switch from warm backlight to daylight. |
| [Wrist cuff on oak](library/index.html?place=cuff&support=bench) | Keep the dial setting fixed while changing the camera or the side of the light. |

**Verified in [I12](workstreams/INTEGRATION.md#checkpoints).** The [editor](library/README.md#place-an-instrument) and [agent tools](library/AGENTS-API.md#reusable-scene-placement) reopen the same JSON with the original instrument, locks and camera intact. Only fitted combinations are offered. Matching renders work offline. New renders use local Cycles.

## Delivered · Mood in one observatory

[The Star Glass](scenes/index.html) lets you set the hour and reading lamp independently. [Compare the sunrise painting](scenes/index.html#time=06:15&ref=06:15,auto&match=paintings) with the new room, then choose **First model** to compare both 3D interpretations at the same hour. Each has 18 observations with the lamp on and off. [Follow the reflection](scenes/index.html#time=19:15&lamp=off&ref=18:30,off&view=glass&cut=33) to see how a change in sun angle can leave a glint inside the glass.

## In progress · object studies

[Track the objects](scenes/inventory/index.html) by importance and level of detail. The [first three studies](workstreams/OBSERVATORY.md) address the armillary instrument, reading lamp and open atlas. Each must work in the room and withstand close inspection. The first model remains available as their control. The [refinement checkpoint](workstreams/OBSERVATORY.md#refinement-checkpoint--28-december-2026) records the three selected designs and remaining release checks. The [first pass on the rest of the room](scenes/studies/room_pass/index.html) covers 130 reworked entries and 20 fixed controls. Its provisional scores leave 27 entries below target. Keep the press drive first in the queue for a future close study. The painted [Observatory](scenes/inventory/observatory/TABLE.md) and [Atelier](scenes/inventory/staged/TABLE.md) each have a separate parts list and provisional scores.

Each study should leave a [reusable guide](scenes/studies/README.md). Keep a quick check in the app, a construction recipe for agents and a record of experiments to consult for specific questions. Keep failed attempts with their measurements and images so the next study can test a different explanation.

## In progress · people and animals

[The figure study](concepts/figures/index.html) names the ready-made people and animals to use, how to finish them and what may be shared. Free people from MPFB work as part of a scene. Still open are [hands that hold something, special costume such as goggles, a furred animal that can be posed and a tested MetaHuman](concepts/figures/README.md#what-is-still-open).

## Next decision

The next proposed placement test is a side-by-side comparison of two saved scenes at the intended display size. Can someone spot a reflection covering the pointer at 240 px, identify the single setting that changed and reopen either view? Use the existing cuff and bench before adding another support.

[Purpose](README.md) · [Workstreams](workstreams/README.md) · [Acceptance record](workstreams/INTEGRATION.md)
