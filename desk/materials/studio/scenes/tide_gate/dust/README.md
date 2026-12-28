# T7 · Lint in the signal locker

A service opening in the front of the oak support reveals the signal's cotton hoist, felt brake and small compass spindle. The loose end passes the brake just below the beam. A louvre behind and to the right admits the low sun. The lacquered backboard gives the lint a dark surround. The service opening and hoist extend the painted drum.

[Inspect the five matched views and four enlargements](inspect.html) · [Drum overview](plates/drum.webp) · [Study handoff](report.json)

[Phone strip](phone.png) · [Resolution and fibre trials](TRANSITION.md) · [Blind comparison](blind/index.html) · [Integrated light groups and reduction](FIT.md) · [Fixed angular aperture](APERTURE.md)

**Harbour decision.** Keep the original irregular sizes at every display width. The narrower fibres are a separate demonstration of what survives reduction. In the frozen 22.5° locker, the Natural group supplies 99.992% of the signed closed signal over the 31 direct locations. The 25° results below use the isolated rig.

## Follow one fleck

Watch the point just left of the knurled screw at pixel (545, 235). Changing the seed preserves it. Closing the shutter cuts its measured contribution by 95% while allowing cool skylight through the front. Removing the loose lint leaves a continuous shaft. Clearing the fine dust as well leaves just the sunlit turns of cotton.

| Dawn at 720 × 405 | Clear | Fine dust | Fine dust and lint |
| --- | --- | --- | --- |
| Open, seed 173 | [Control](plates/control.webp) | [Shaft](plates/air.webp) | [Field](plates/field.webp) |
| Shut, seed 173 | [Control](plates/closed-clear.webp) | [Fine dust](plates/closed-air.webp) | [Same lint](plates/closed.webp) |
| Open, seed 881 | — | [Shaft](plates/repeat-air.webp) | [Repeat](plates/repeat.webp) |

Of 26 centres with a direct path to the sun, 21 pass the two-seed test. Of these, 18 fall below threshold when shaded. All 12 larger flecks repeat. Four smaller ones pass in one seed only. At the shared camera the median length spans just 0.35 pixel at 1920 × 1080. Keep the dust local and use the close view for inspection.

[Measurement method, sources, limits and replay](NOTES.md) · [Raw-pass summary](meter.json) · [Fleck measurements](witnesses.csv)

## Fit and integration

Call `scenes.tide_gate.dust.module.build(scene, state="field")` once. `control` hides the dust volume and loose lint. Both states retain the wood, brass, enamel, cotton, brake and open louvre. There are no lights or luminous materials in this component. Day and night inherit only what the parent rig supplies. [Camera settings](camera.json) use absolute world Z with local U and V as defined in the [brief](../BRIEF.md).

The 27 objects fit inside radius 477 mm including the brass louvre. The 460 mm stave body and two caps span Z = 0.805–1.197 m. The 40° service opening faces −V. In the 100–120° rear sector, measured from −V toward +U, openings begin at 1.058 m and end at 1.114 m. A 10 mm brass fin separates the gaps. For the closed test a solid shutter rises 64 mm across both gaps. No light switch or material changes with shutter position.

The [geometry audit](survey.py) traced from all 234 clump centres through the evaluated solid meshes. At dawn 26 have a direct ray to the centre of the sun. Closing the shutter also blocks every sampled rim ray. At the higher day elevation no centre ray reaches the sun even with the shutter open. These checks cover only this component. External scenery can still block the dawn slot.
