# Studio checkpoint · 28 December 2026

**Priority for the remaining budget — the Tide Gate waterfall.** The [whole-scene coordinator](../scenes/tide_gate/BRIEF.md#t0--whole-view) owns the fall. T3 owns the water it lands in. Leave that water fixed for the next comparison. This is a work plan. The table records usable results, independent of which chats or render jobs are still running.

## One comparison to make next

Open the accepted [day](../scenes/tide_gate/index.html#detail=coast&zoom=fall), [dawn](../scenes/tide_gate/index.html#detail=coast-dawn&zoom=fall) and [night](../scenes/tide_gate/index.html#detail=coast-night&zoom=fall) views. Start from **Breaking spray** in [the coastal comparison](../scenes/tide_gate/BREAKWATER.md). The earlier change cut the longest daylight streak from 106 to 53 rows. A few nearly parallel lengths still join together below the bend.

**Work on the lower right of the falling sheet first.** Try staggering where the bright lengths separate. Keep the continuous turn under the grille, the dark openings and the lively impact. Leave the left spray, boat, weather, camera, wave phase and exposure alone. Compare one daylight crop with the control at the same scale before spending on dawn and night. Keep the control if the change cuts a horizontal slot, dims the lip, or makes the water look like isolated strings. Stop after the comparison and record the choice.

### Where the bright lengths actually are

Measured on the existing 1,024 × 576 linear renders in `joint/coast-11`. Coordinates include both endpoints and start at the upper left. Each box covers all tied longest paths. A path can cross between strands.

| Hour | Original window, rows 214–319 | Below the bend, rows 249–324 | Bounds below the bend |
| --- | --- | --- | --- |
| Day | 53 rows | 58 rows | x 461–487, y 267–324 |
| Dawn | 47 rows | 39 rows | x 462–477, y 272–310 |
| Night | 51 rows | 37 rows | x 458–480, y 276–312 |

The original dawn and night winners start at row 214, on the bend we want to keep. The second window omits the bend and ends just before the impact sample. It adds five lower rows, so the daytime length can rise. At 90% of the reference all three lower paths still last 25–31 rows near x 460–481. Use these coordinates only on the coastal camera. A shorter path alone cannot establish that the water looks more natural.

**First trial, still untested.** At row 294 the longest paths pass through x 465–468 by day, 465–469 at dawn and 465–470 at night. The second stream’s centre projects to about (468, 294) at ring 49, using the recorded trajectory and the displacement in [`_tumble`](../scenes/tide_gate/breakers.py). Its two neighbouring constrictions are at rings 42 and 54. Try shifting just the latter towards ring 49 in `_NECKS[1]`. Check that the gap does not line up with the third stream’s existing pinch at 49. The projection suggests a candidate, but only a paired view can show which overlapping water is responsible.

Replay from Studio with `node workstreams/fall-check.cjs D:/Constellate-render-cache/TideGate/joint/coast-11`. The [original measure](../scenes/tide_gate/bench/channel.cjs) uses 80% of each hour’s earlier foam reference. The check reads those same references and verifies the archived images. The table can be read without the local rendering cache.

## Hold these investigations

All seven [harbour component reports](../scenes/tide_gate/LEDGER.md) were marked verified at this checkpoint. That covers their recorded controls. Further trials and installation in the combined scene remain separate decisions.

| Owner and evidence | Keep | First question on return |
| --- | --- | --- |
| [T1 · Marine haze](../scenes/tide_gate/air/reach/README.md) | Lower bank F. Keep the distant elevated fog out. | Does the far stripe measurement repeat at larger scale and with a second seed at the chosen dawn angle? |
| [T2 · Cloud](../scenes/tide_gate/sky/followup/OPTICS.md) | Fixed bank and the measured comparison of the trimmed volume. | Does the cheaper boundary hold up in the reflected view across real ripples? |
| [T3 · Tidal shelf](../scenes/tide_gate/water/lantern/REPLAY.md) | Registered steps, staff and dark fitting as control. Keep the baked lighting shortcut off. | Does a weaker inspection lamp help at dawn without losing the blue edge in the sun streak? Check [visibility and illumination separately](../scenes/tide_gate/synthesis/STAIR-LIGHT.md). |
| [T4 · Glass](../scenes/tide_gate/glass/blind9/README.md) | Clear anti-reflection treatment as reference. Keep the rougher finish optional. | Can the ticks and foliage both be read through the same faces in glare? |
| [T5 · Star](../scenes/tide_gate/signal/REPLAY.md) | Passive daylight control with all six emission strengths at zero. | Compare colour at the same size before attributing any brightness to emission. |
| [T6 · Sight glasses](../scenes/tide_gate/fluids/VESSEL.md) | Keep the readable insert as a control and the new sleeve separate. | Check the two grey reflections in daylight and from the right while keeping the scale legible. |
| [T7 · Locker](../scenes/tide_gate/dust/FIT.md) | Original lint distribution and its 22.5° control. | If revisited, repeat at the adopted sun angle before changing the distribution. |
| [Harbour review and writing](../scenes/tide_gate/synthesis/README.md) | [Ledger](../scenes/tide_gate/LEDGER.md) and the existing matched comparisons. | Reconcile only the new accepted evidence. Separate the earlier dawn from the 21° sight view. |
| [Star Glass room and object studies](OBSERVATORY.md#refinement-checkpoint--28-december-2026) | Selected globe, reading lamp and atlas, each judged 8/10. Use assembly U as the reference. | Resume the [single room pass](OBSERVATORY.md#next-objects) from its recorded coverage. Verify the three together before updating the picker, scores or guides. |

Components, materials and independent dimensions are each complete at 9/9. [Scene composition](SCENES.md) remains at 10/11. S11 and [I14](INTEGRATION.md) stay open pending the combined observatory review. Check with `node workstreams/status.cjs`. No new release or installation is implied by this checkpoint.
