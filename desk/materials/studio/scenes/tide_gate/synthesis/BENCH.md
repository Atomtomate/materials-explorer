# Fourteen light tests and where they apply

[Interactive bench](../../../concepts/transport/index.html#view=table) · [Harbour findings](README.md) · [Study instructions](AGENT-GUIDE.md) · [Bench settings](../../../concepts/transport/guide.js) · [Readings](../../../concepts/transport/evidence.js) · [Meter](../../../concepts/transport/bench/measure.cjs)

**A small experiment can tell us what to change in the harbour. It rarely tells us how much to change it.** Start by matching the quantity in the middle column. For example, a dimmer target and a brighter dark surround call for separate measurements even when the target appears equally faint in both pictures.

This review covers 25 distinct exposures and four second-seed repeats at 1440 × 810. The extra bloom image shares its source exposure. Several questions reuse the same control. The files record Blender 5.2.6, CUDA, primary seed 173 and repeat seed 681. The [bench runner](../../../concepts/transport/bench/run.py) holds sampling fixed within each fixture. Read Y and individual colour channels before denoising and display conversion unless the row says otherwise. A signed contrast near zero means the sampled light and dark marks have nearly the same value.

## Air and suspended particles

[Physical sources and open questions](../../../concepts/transport/AIR.md) · [Slotted light and markers](../../../concepts/transport/bench/air.py) · [Cup and cloud](../../../concepts/transport/bench/weather.py)

| Matched views | What changed | Application and limit |
| --- | --- | --- |
| 1 · [Absorber](../../../concepts/transport/plates/sink.webp) / [scatterer](../../../concepts/transport/plates/veil.webp) | At 0.85 m⁻¹ through 1.2 m, direct survival is 36.06% by calculation in both. Green on the dark ring rises from 0.0018 to 0.2098 with scattering. | T1 and T3 need a blank as well as a target. The ring includes redirected light. |
| 2 · [Dry air](../../../concepts/transport/plates/dry.webp) / [mist](../../../concepts/transport/plates/mist.webp) | At the far marker the dark reading rises from Y 0.004 to 0.376 and contrast falls from 0.992 to 0.411. | T1 should meter the dark band independently of lamp output. These short distances do not calibrate sea visibility. |
| 3 · [Isotropic mist](../../../concepts/transport/plates/mist.webp) / [forward scattering](../../../concepts/transport/plates/forward.webp) | At fixed scattering of 0.78 m⁻¹, changing g from 0 to 0.66 raises far contrast from 0.411 to 0.540 under these slots. | T1 should test the actual source angle. One phase parameter cannot identify a droplet population. |
| 4 · [Haze alone](../../../concepts/transport/plates/forward.webp) / [fixed flecks](../../../concepts/transport/plates/motes.webp) | Six separated bright increases picked on the first seed remained positive at the same sites on the second. Repeat 3 × 3 means gained Y 0.482–0.721. | T7 starts from projected centres instead. Six selected examples cannot estimate a detection rate for the population. |
| 5 · [Still cup](../../../concepts/transport/plates/still.webp) / [condensed plume](../../../concepts/transport/plates/steam.webp) | Y behind the curl rises from 0.028 to 0.286 while the mouth stays at 0.086. | The valve needs a local plume and a stationary control. The visible substance here is suspended liquid. The fixture has no thermal simulation. |
| 6 · [One volume bounce](../../../concepts/transport/plates/single.webp) / [eight](../../../concepts/transport/plates/bank.webp) | The same cloud’s core rises from Y 0.140 to 0.872. The edge rises from 0.456 to 0.786. | T2 also finds stronger filling of the core. Its own limits are zero and four. Neither test establishes convergence. |

## Glass and water

[References and units](../../../concepts/transport/TRANSMISSION.md) · [Chart construction](../../../concepts/transport/bench/dial.py)

| Matched views | What changed | Application and limit |
| --- | --- | --- |
| 7 · [Window glass](../../../concepts/transport/plates/window.webp) / [low iron](../../../concepts/transport/plates/lowiron.webp) | Over 60 mm, the 650 nm proxy retains 37.87% and 81.25% respectively. The chart excludes boundary reflection. | In T4 a clear central window can still carry glare. Treat a bulk tint and a surface film separately. |
| 8 · [Crown](../../../concepts/transport/plates/crown.webp) / [flint](../../../concepts/transport/plates/flint.webp) | For 24 mm plates at 39°, the centre shifts by 6.68 and 8.12 mm. At normal incidence the white ratios are 0.923 and 0.861. | T6 needs a refracted path and a reference for each index. A planar offset cannot describe a cylindrical tube. |
| 9 · [Polished](../../../concepts/transport/plates/crown.webp) / [frosted](../../../concepts/transport/plates/frost.webp) | Raising roughness on both faces to 0.33 takes mean fine-rule contrast from 0.964 to −0.010, effectively unresolved at those samples. | T6 uses a different bar width and rear-face treatment. Compare edge contrast at the intended scale. The tiny negative value is insufficient evidence of inversion. |
| 10 · [Open](../../../concepts/transport/plates/open.webp) / [pure water](../../../concepts/transport/plates/water.webp) | At 10 m the 650, 550 and 450 nm proxies retain 3.34%, 56.84% and 91.19%. | T3’s dissolved colour can remove blue strongly as well. This straight absorption path has no return leg or reflected sky. |

## Light created in the scene and in the image

[Sources and mechanisms](../../../concepts/transport/EMISSION.md) · [Signal fixtures](../../../concepts/transport/bench/star.py)

| Matched views | What changed | Application and limit |
| --- | --- | --- |
| 11 · [Passive bead](../../../concepts/transport/plates/unlit.webp) / [emitting bead](../../../concepts/transport/plates/beacon.webp) | The paper gains Y 0.381 and 0.401 on the two seeds. The shadow gains only 0.019 and 0.016. | T5’s matte ivory is a receiver. A bright source alone says little about light delivered to another object. |
| 12 · [Original](../../../concepts/transport/plates/beacon.webp) / [bloom](../../../concepts/transport/plates/beacon-halo.webp) | Mean weighted display codes in an annulus rise from 142.6 to 171.1 on the same exposure. | T5 can tune halo separately. These are display values, with no added illumination on the paper. |
| 13 · [Blue light](../../../concepts/transport/plates/blue.webp) / [prompt response enabled](../../../concepts/transport/plates/excited.webp) | Green at the prompt tip rises from 0.205 to 2.606. Its masked base remains about 0.159. | The mask drives an authored response. A spectrum and a quantum yield would be needed for a predictive fluorescence model. |
| 14 · [Switch-off](../../../concepts/transport/plates/release.webp) / [12 seconds later](../../../concepts/transport/plates/later.webp) | Subtract the [resting](../../../concepts/transport/plates/rest.webp) tip in each view. Remaining excess Y is (0.39376 − 0.16286) / (2.01051 − 0.16286) ≈ 12.50%. | This is the prescribed four-second half-life after three intervals. T5 uses a distinct two-term decay. The two clocks must stay separate. |

## Check the archive

From Studio, run the following to exercise the bench’s numerical assertions using its saved record. This check uses the installed Composer dependencies and does not render.

```powershell
node -e "const b=require('./concepts/transport/evidence.js'), m=require('./concepts/transport/bench/measure.cjs'); console.log(m.verify(b), Object.keys(b.readings).length, Object.keys(b.again).length)"
```

The expected result is `true 25 4`. For this review the meter also reread the 29 original EXRs, checked the matching file and source digests, and recomputed the repeat samples. The saved record provides an audit trail if the external cache is unavailable. Reusing the same meter verifies the data path. It does not independently validate the physics of the model.
