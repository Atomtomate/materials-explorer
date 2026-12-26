# Materials Explorer roadmap

**Goal** — Let a designer or agent reuse a visual decision across interfaces, objects and scenes, then reproduce it from saved settings. A native render can be the finished result.

## Where we are

- **One gauge works in four places.** A control, a wrist cuff, a cabinet and a signal panel share the gauge. [Find a part](library/browse.html), change its [construction](library/comparison.html), [finish](library/index.html?study=shared-alloy) or [light](library/index.html?study=station-light), then reopen it through the editor or [agent tools](library/AGENTS-API.md). [Reuse a part or preset](workstreams/README.md#what-a-design-session-adds) before adding another.
- **Phase 2 passed for Station 3A.** The [placement trial](../../../output/nocturne/scene-trial/index.html) used the same panel on a bench and a railing. The [runner](library/trial/README.md) handles physical placement. The editor controls the assembly, light and air. AI refinement is optional and can alter fine details.

## Next decision — can another assembly reuse the bench?

The [wrist cuff](library/scenes/examples/cuff.json) passes the first [geometric check](library/trial/check_cuff.py). All four strap ends meet the oak. The rendered comparison and replay are still open.

Use the [cabinet lighting](reflections/index.html) and [moving shadow](reflections/contact.html) studies to judge the result. Keep the fit and wear fixed. Change the light, then the camera, one at a time. Check that the shadow moves and the gauge stays readable.

[Pass this reuse test](workstreams/README.md#reusing-the-bench) before deciding whether placement belongs in the editor and agent tools. General scene generation stays outside the current scope.

[Purpose](README.md) · [Workstreams](workstreams/README.md) · [Acceptance record](workstreams/INTEGRATION.md)
