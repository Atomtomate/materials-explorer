# Light in matter

[Start with the bead](index.html#study=emission) · [Study table](index.html#view=table) · [Open experiments](index.html#view=next) · [Concepts library](../index.html#collection=transport) · [Outdoor ledger](../../scenes/tide_gate/LEDGER.md)

The disc behind a luminous bead and the black surround of a white chart are useful witnesses. Both can tell us where light went. The first bench measures a shadow. The second separates a loss along a direct path from light arriving from other directions. Each experiment has a comparison, a reading, a limit and a next change to try. Keep those separate when transferring an idea to a scene.

Use **A** or **B** for a whole frame and **C** for the draggable comparison. **Meter** shows the positions to inspect. Select a numbered mark below the picture for a close view. **Inspect** returns to the full frame. Open the method under each experiment for the measurement and the source resolution. The optional path and decay controls calculate a model. They leave the source images fixed.

## Results worth taking to a scene

| Question and study | What was held | Observation | Implication |
| --- | --- | --- | --- |
| [Direct loss](index.html#study=extinction) | 0.85 m⁻¹ of total extinction | Both 1.2 m cells transmit 36.1% on the direct path. Only the scattering cell brightens the dark surround substantially. | Pair a beam test with a camera test. |
| [Mist and distance](index.html#study=airlight) | Three identical beacons | The clear contrast is 0.992. In mist it falls through 0.697, 0.519 and 0.411. | Read markers at several distances. |
| [Scattering angle](index.html#study=phase) | Same extinction and source geometry | Changing the mean cosine from 0 to 0.66 raises the far marker contrast from 0.411 to 0.540. | Test angular response before increasing the density. |
| [Motes](index.html#study=dust) | Same haze, fixed particle positions | All six selected positive patches stay positive on a new sampling seed. | Try the [hoist shutter](../../scenes/tide_gate/LEDGER.md) before attributing individual flecks to dust. |
| [Condensation](index.html#study=condensation) | Cup, lighting and camera | The patch behind the plume goes from 0.028 to 0.286 in relative Y. The lip stays at 0.086. | Keep the plume detached from the rim. |
| [Cloud](index.html#study=clouds) | Same density field, source and camera | Core Y rises from 0.140 to 0.872 with more available scatter events. | Check the event limit before changing the cloud's shape. |
| [Window samples](index.html#study=absorption) | Matched paths with no reflecting faces | A 60 mm path passes 37.9% of the 650 nm proxy through standard glass and 81.3% through low iron. | Vary the thickness before judging edge tint. |
| [Glass interfaces](index.html#study=transmission) | 24 mm plates at 39° | The measured lateral shift is 6.68 mm at the crown index and 8.12 mm at the flint index. | A change of index can move a mark independently of absorption. |
| [Frost](index.html#study=frost) | Same plate geometry and index | Signed stripe contrast falls from 0.964 to −0.010. The gaps are now slightly brighter than the lines. A broad white mark remains visible. | Inspect two spatial scales. |
| [Pure water](index.html#study=water) | Absorption alone, no wavy boundary | At 10 m the 650 nm channel retains 3.34% and the 450 nm channel retains 91.19%. | Keep the measured water recipe separate from suspended matter and reflections. |
| [Emission](index.html#study=emission) | Same fin and dial, emitting surface switched | The paper gains about 0.259 Y beside the shadow and 0.019 inside it. | Judge the neighbouring surface before adding a halo. |
| [Bloom](index.html#study=bloom) | One underlying exposure | A ring around the bead rises from 142.6 to 171.1 in weighted display codes. The paper receives identical light in both outputs. | Record the display treatment separately. |
| [Fluorescence model](index.html#study=fluorescence) | Blue excitation and a fixed mask | The middle tip rises from 0.248 to 2.096 Y under the programmed response. The control remains near 0.262. | Real fluorescence needs excitation and emission data. |
| [Afterglow model](index.html#study=afterglow) | Charging removed, fixed weak viewing light | The programmed strength falls from 2.4 to 0.3 in 12 s. Relative Y at the tip falls from 2.011 to 0.394. | Separate the baseline from the decay signal. |

## Research and limitations

- [Air, dust, steam and clouds](AIR.md) distinguishes extinction, airlight, phase, suspended matter and discrete particles.
- [Windows, filters and liquid paths](TRANSMISSION.md) separates bulk coefficients, roughness, refraction, reflection and focusing.
- [Emission, excitation and persistence](EMISSION.md) separates light reaching another surface from a visible halo and from a timed response.
- [The lighting notebook](../../scenes/lighting/index.html) records earlier room decisions. [The Tide Gate](../../scenes/tide_gate/LEDGER.md) tests the new concepts in one outdoor setting. The isolated bench is independent of both scenes.

Y uses the weighted sum of linear Rec.709 RGB with coefficients 0.2126, 0.7152 and 0.0722. It measures relative brightness within a controlled setup. Optical coefficients sampled at 650, 550 and 450 nm stand in for three channels. This cannot predict full spectral appearance. The two time-domain examples prescribe an RGB response. They do not identify a real pigment or simulate a wavelength-changing path. The dust selection favours visible positive differences in the first pair and cannot estimate concentration.

## Reproduce the evidence

From the [Studio directory](../../README.md), choose a new output directory outside the repository. The following PowerShell example uses the environment already configured for Blender's Python module. Scratch and EXR files stay outside the project. Set `NOCTURNE_PYTHON` to the Blender-enabled interpreter if using a different installation.

```powershell
$base = 'D:/Constellate-render-cache/Transport'
$run = 'concepts.transport.bench.run'
& $env:NOCTURNE_PYTHON -B -u -m $run "$base/prints" open window lowiron opal water sink veil crown flint frost --width 1440 --samples 112
& $env:NOCTURNE_PYTHON -B -u -m $run "$base/prints" dry mist forward motes single bank still steam --width 1440 --samples 160
& $env:NOCTURNE_PYTHON -B -u -m $run "$base/prints" unlit beacon rest blue excited release later --width 1440 --samples 128
& $env:NOCTURNE_PYTHON -B -u -m $run "$base/replicate" forward motes --width 1440 --samples 160 --seed 681
& $env:NOCTURNE_PYTHON -B -u -m $run "$base/replicate" unlit beacon --width 1440 --samples 128 --seed 681
node concepts/transport/bench/measure.cjs "$base/prints" "$base/replicate" concepts/transport
node concepts/transport/bench/portable.cjs "$base/portable"
node concepts/transport/bench/check.cjs "$base/portable"
node concepts/transport/bench/check.cjs "$base/portable" --portable
```

[The renderer](bench/run.py) calls the shared device selector after each reset. Cycles uses a GPU by default where available. Keep the same backend for both sides. Samples and seed are fixed within a pair. The renderer saves the unprocessed Combined pass, a denoised AgX print, exact parameters and file digests. Bloom produces an additional print from the same exposure. [The meter](bench/measure.cjs) checks the source, device, file hashes, controls and measurements before writing the 26 WebP plates and [evidence](evidence.js). The meter uses uncompressed scene-linear EXR data except for the explicitly labelled display-code ring. The four repeat exposures have a different random seed.

The [reader guide](guide.js) supplies the summaries, source annotations and open questions to both the page and the agent catalogue. The optional single-file edition embeds the plates, type and notices. Only research links need a connection. Use the source edition for local project links.
