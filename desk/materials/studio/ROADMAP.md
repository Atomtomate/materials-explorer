# Materials Explorer roadmap

**Goal** — Let a designer or agent reuse a visual decision across interfaces, objects and scenes, then reproduce it from saved settings. A native render can be the finished result.

## Where we are

- **One gauge works in four places.** A control, a wrist cuff, a cabinet and a signal panel share the gauge. [Find a part](library/browse.html), change its [construction](library/comparison.html), [finish](library/index.html?study=shared-alloy) or [light](library/index.html?study=station-light), then reopen it through the editor or [agent tools](library/AGENTS-API.md). [Reuse a part or preset](workstreams/README.md#what-a-design-session-adds) before adding another.
- **Phase 2 passed for Station 3A.** The [placement trial](../../../output/nocturne/scene-trial/index.html) used the same panel on a bench and a railing. The [runner](library/trial/README.md) handles physical placement. The editor controls the assembly, light and air. AI refinement is optional and can alter fine details.
- **Two different assemblies can use the same oak bench.** The [wrist cuff study](../../../output/nocturne/bench-study/index.html) holds the design fixed while changing the light or the camera. All four strap ends touch the wood. Choose a high view for the pointer and a low view to inspect the gap under the leather. At 240 px, reflected light can obscure the reading in the low view. Use the saved value for precision.

## Next decision — should placement become an editor and agent control?

**Recommendation.** Offer named placements for the three tested combinations. Station 3A fits the bench or the railing. The cuff fits the bench. Keep a separate record of the support, transform, scene camera and light so the original instrument still opens on its own. Today these placements live in the [trial runners](library/trial/README.md).

**First acceptance test.** A person chooses a compatible support in the editor and saves the result. An agent lists the same choices, replays that record and gets the same fit, view and lighting. Both reject an unsupported pairing such as a cuff on the railing. Keep arbitrary scene generation outside this step.

[Purpose](README.md) · [Workstreams](workstreams/README.md) · [Acceptance record](workstreams/INTEGRATION.md)
