# A submerged lantern for the landing

**Use the louvred fitting at 68 at night, 8.5 at dawn and zero by day.** These are scene settings. The two deeper treads turn blue against the indigo faces at night. The top course stays faint, and the amber buoy reflection still breaks the right end. From the dock I cannot confidently count four.

[Switch the original pictures in place](compare.html) · [Measured data](evidence.json) · [Opt-in builder](visor.py)

| Night, power off | Same grille, power on |
|---|---|
| ![The lower steps before the lamp is lit](night-dark.webp) | ![The deeper treads lit by the baffled opal](night-lit.webp) |

These are native 520 × 176 borders from the full model-10 assembly, X = 504…1023, Y = 400…575. Both use the original 1024 × 576 dock eye. The fitting, shade, water and all existing lights stay in place. The only change within each pair is power at a single milk-glass face.

## What becomes visible

| Central test at night | Grille off | Grille on | Earlier open hood on |
|---|---:|---:|---:|
| Mean tread luma, shallow to deep | 52, 56, 51, 40 | **52, 60, 71, 72** | 55, 69, 92, 86 |
| Mean vertical face luma | 35, 29, 21, 19 | 37, 37, 32, 21 | 51, 63, 57, 22 |
| Groups passing six relative gaps on display | 8/10 | 9/10 | 4/10 |
| Groups passing the same test before denoising | 7/10 | 7/10 | 3/10 |
| Groups with all gaps above 12 codes | 7/10 | 9/10 | 4/10 |
| Also requiring all four treads above 55 codes | 0/10 | 2/10 | 0/10 |
| Median of the weakest absolute gaps | 15.0 | 20.0 | 1.3 |

The most robust gain is at the bottom. Fourth-tread contrast against its return rises from .364 to .555 on display and .299 to .606 in the raw image. Its mosaic contrast rises from .051 to .257 on display. The first three tread-to-face contrasts decrease on display. Across the 37,813 projected flight pixels, mean luma rises 39.1 → 48.2, compared with a 0.46-code increase on surrounding water and 0.06 on deck. The raw mean increase of .01323 agrees with .01326 in the Buoys group.

Treads 2, 3 and 4 brighten in all ten groups in both the raw image and the display. Across the deepest tread the gain falls from 78 codes at the left of the central test to 8 at its right. Mean RGB there shifts from (12, 45, 75) to (13, 86, 113). The gain follows the beam across the water.

![Measured night treads, faces and lowest adjacent gaps](reading.png)

The six-gap relative count is sensitive to registration. The median relative contrast of the weakest pair falls from .235 to .210 on display. Sliding the window by one column gives 157 → 156 passing windows out of 163. A one-row downward shift removes both passes of the stricter brightness test. A second reading follows the actual rippled interface. In 14 wider groups, the number with all seven gaps over 12 codes rises from one to four. None has all four median tread levels above 55. Those are design thresholds. They do not predict a human count.

An independent agent reviewed three anonymous native crops. It preferred the grille’s restraint, tracing two courses and fragments of a third. The open hood suggested three and a possible fourth but drew attention to a bright lime patch. With the lamp dark it traced one course and a faint second.

## Why this fitting

From a lamp on the staff, the intervening steps block direct light to both deeper treads. The wooden pier is too far away at the same output. After testing 12 sites, 1,440 initial profiles, 405 western refinements and 324 eastern checks, I chose a post on the west cheek of the fourth landing. The [plan and optical estimates](METHOD.md) separate direct path loss from water scatter and from blocked rays.

| Open hood, power off | Open hood, power on |
|---|---|
| ![Unpowered open pressure lamp](broad-night-dark.webp) | ![Broad beam lighting the upper returns too strongly](broad-night-lit.webp) |

The broad trial washes the second return almost as bright as its tread. Three solid steel strips and a cooler opal restrict the beam. A uniform reduction to the same mean flight lift would give an estimated .148 median weakest raw contrast. The real grille gives .233. A numerical doubling of the grille output adds no raw passing groups and reduces the estimated median, so I would retain the tested setting.

![Grille dimensions and measured ray clearances](grille.png)

The earlier preflight included one row in the raised dark trim. I repeated the test at 694 confirmed points on exposed surfaces. The grille preserves direct access to 73.5% of the sampled paths to the deepest tread, compared with 74.6% through the open hood. It cuts access to the first three vertical faces from 80%, 94%, 100% to 8%, 19%, 27%. The top tread remains in shadow with either hood.

No night pixels reach the 16-bit channel ceiling. The 8 × 8 patch containing the projected aperture rises by only 0.72 display codes. The brightest new 12 × 8 patch is on the lower flight near (754, 507), rising 23 → 109, still below the peak 157 of the amber reflection. The five lower staff markings retain their polarity. Their average signed contrast rises from 25.4 to 26.4 codes. The weakest, 15 cm, falls slightly from 14.1 to 13.6.

## Dawn and day

| Dawn, power off | Dawn, one-eighth power |
|---|---|
| ![Existing dawn glare and shadowed step](dawn-dark.webp) | ![Low illumination on the same step, clear of the staff](dawn-low.webp) |

At dawn the sun is at 22.5° bearing and 8.2° elevation. [Full output](dawn-lit.webp) makes a blue-green patch compete with the pink sky reflection. One eighth keeps the patch near (754, 507) subtle. With this setting the five lower label contrasts average 60.6 codes, compared with 60.5 when unpowered.

| Dawn check | Off | One eighth | Full |
|---|---:|---:|---:|
| Mean luma over the projected flight | 122.4 | 122.9 | 126.4 |
| Central fourth tread | 150.3 | 152.1 | 162.8 |
| Largest 12 × 8 increase | — | +10.7 | +58.9 |
| Pixels at the 16-bit ceiling in any channel | 2,572 | 2,573 | 2,585 |
| Ceiling pixels gained / lost | — | 2 / 1 | 16 / 3 |
| Clipping outside the original glint bounds | 0 | 0 | 0 |

These are paired counts. Monte Carlo sampling can move isolated bright pixels. The saturated area stays within X = 853…909 and Y = 400…537 in all three views. At the lower setting the new light raises mean scene-linear luminance over the flight by 12.4% of the full setting’s increase, close to the intended 12.5%.

![Independent underwater inspection of the louvred housing with all artificial lights off](inspection.webp)

In daylight the circuit is dark. Every channel of the 384 × 224 Buoys pass is zero. The test also forced the switch on in day mode and checked the opal shader remained at zero strength. This close inspection uses its own underwater camera. The [first open hood](broad-inspection.webp) was seen more frontally.

## Integration

```python
from scenes.tide_gate.water.lantern import visor as inspection

setting = 8.5 if scene.get("tideMood") == "dawn" else 68.0
record = inspection.build(scene, "field", budget=setting)
```

Call once after assembling the registered stair. Use `"control"` for the identical dark fitting. The module checks the Buoys switch and the allowed moods at each call. If the scene stays open, recalculate `setting` and call `inspection.set_state(scene, "field", budget=setting)` after changing mood or circuit. `inspection.restore(scene)` removes both meshes and their eight materials. The existing [water builder](../module.py) never imports this trial. The tested eye, ledger and host are unchanged.

The opal centre is **(0.490, 4.860, −0.100) m** and the plate centre is **(0.964, 5.520, −1.082) m**. The highest point is 8 mm below the prescribed lowest wave. The mounting corners touch the coincident stone and backing planes without penetrating them. The post stands more than 3 m clear of the staff in X. The fitting adds two objects, 2,796 vertices and 1,969 faces. It leaves all ray visibility enabled, adds zero helper lights and uses the existing Buoys circuit.

The private frozen model-10 source set begins `56b0b3f69691667d`. All 76 source files match the original. The paired crops use Blender 5.2.6 LTS on CUDA GTX 980 Ti with 40 samples, seed 1827, five volume bounces, exposure 0, chord focus, quiet ripples and sub 4. After removing queue waits the grille took 55.4 s dark and 45.4 s powered at night. Dawn took 40.4 s dark, 35.1 s at one eighth and 44.2 s at full power. The service inspection took 31.4 s at 36 samples. These timings include composition and file output on a shared machine. They do not establish a speed advantage.

[Methods and sources](METHOD.md) · [Exact host, replay and undo](REPLAY.md) · [Decision](report.json) · [Tests](test.py)
