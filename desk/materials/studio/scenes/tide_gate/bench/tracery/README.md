# Thin trails for the Tide Gate launch

The [day](../../art/day.png), [dawn](../../art/dawn.png) and [night](../../art/night.png) paintings have two separated lines aft, small white flecks at the foils and a long broken crest across the lower water. In the archived `model-9` views, broad crests kept much of their height far behind the struts. The lower wavelets appeared as short, isolated clumps.

## Fit and reverse

Inside the ferry branch, immediately after `launch.replace` and `turnwake.build`, run the following.

```python
from . import tracery
result[tag]["tracery"] = tracery.build(s, result.get("water"))
```

Use `tracery.restore(s)` first if reverting, then `turnwake.restore(s)` only if returning to the earlier spindrift. No camera, mood, lamp or material changes are needed. The new mesh sits on the existing turn object. Its visible face count falls from 14,818 to 11,772. Keeping the original mesh for reversal adds 11,772 faces to the host count across all stored meshes. Object and material counts stay fixed.

[Tracery](../../tracery.py) retains the four [turnwake](../../turnwake.py) tracks at the swept runner crossings. The high lips lose most of their excess height in the first metre. Offset, narrow forks follow the longer curved trails. A separate pulse fans out from the forward inshore runner. Both feet of each breaking strip follow the [water grid](../../spring.py) with a 1.7 mm skirt. The thin open upper edge catches the low sun while a wet shoulder reflects the sky. All materials are the original passive foam, spindrift and wash. There are 439 beads on the breaking edges and 222 detached beads oriented along short ballistic flights. This is a fixed pose with a prescribed trajectory and spreading pulse.

## Checks

From Studio, with the Studio Python path and bpy installed, run the following with one worker. The geometry check uses the [existing turnwake bench](../turnwake/check.py) and the frozen model-9 surroundings. It verifies the local turnwake module matches that archive byte for byte. Supply an existing scratch directory to produce text coverage maps. Omit `--map` for just the simpler visibility and contact checks.

```powershell
$study = 'D:/Constellate-render-cache/TideGate/joint/model-9'
$maps = 'D:/Constellate-render-cache/TideGate/tracery'
python -B -u scenes/tide_gate/bench/tracery/check.py $study --map $maps --directions
python -B -u scenes/tide_gate/bench/tracery/field.py "$study/dawn" "$study/day" "$study/night"
```

The [geometry probe](check.py) traces 4 × 4 first-hit samples per pixel on the 1024 × 576 gate. The launch, contact lips and local wave patch can block the wake. A sloping boundary separates the outer crest from the stern trails. Thickness is the 95th percentile of continuous vertical hits. The projected column coverage counts horizontal positions with at least one visible sample. For the pulse, the average open gap to the upper trails rose from 17.84 to 21.23 px.

| Area | Old thickness | New thickness | Old coverage | New coverage |
| --- | ---: | ---: | ---: | ---: |
| Aft x 365–504 | 8.00 px | 3.50 px | 140.00 px | 140.00 px |
| Aft contacts x 505–564 | 8.25 px | 4.50 px | 56.00 px | 56.75 px |
| Bow x 565–659 | 5.00 px | 3.25 px | 87.75 px | 92.75 px |
| Outer pulse x 375–624 | 4.75 px | 2.75 px | 124.25 px | 225.50 px |

All 88 wet strips intersect the archived T3 mesh. The four contacts overlap the four launch lips. The largest difference from the accepted analytic root is 0.355 mm. The grid sampler bounds the diagonal interpolation error at 0.655 mm. At x 355–506 the topmost vertex reaches y 378.95, clear of the spring's y 374 limit. At x ≥ 554 the lowest vertex is y 410.57, clear of the stair limit of y 454. Reversing both substitutions recovers the original data and flags.

The earlier [directional check](../turnwake/README.md) uses coarser 2 × 2 samples and fixed rectangular bands. Its index weights the exposed facets by projected area, surface orientation and their diffuse or translucent share. Compare treatments within one row. Source strength, glossy reflection, sky, fog, denoising and the surrounding harbour are absent.

| Direction | Aft old → new | Bow old → new | Lower old → new |
| --- | ---: | ---: | ---: |
| Dawn | 99.65 → 93.39 | 19.24 → 29.12 | 16.25 → 10.16 |
| Day | 127.45 → 105.41 | 20.36 → 29.71 | 19.81 → 37.70 |
| Night | 421.93 → 289.22 | 100.41 → 87.21 | 68.65 → 99.39 |

I rejected a low, continuous back to the crest. It shaded the inside of its own edge and scored 5.71 aft and 0.93 at the bow in the dawn check. A few high flying particles crossed into the spring region. The open upper lip and shorter spray flights corrected both problems. The long lower wave still loses direct illumination at dawn. Test whether the thinner return survives the harbour tonality.

## Reading the paired frame

Add matching frame stems to [field.py](field.py) to compare raw Natural EXRs. The fixed inlet bands follow the two aft trails over x 379–494 and the outer pulse over x 379–568. A horizontal median of adjacent pixels reduces single-sample noise. The dark reference is the water between stern streaks, or on either side of the pulse. A diagnostic threshold of 1.8 times that local luminance marks bright pixels. The script reports the median peak-to-water ratio, percentage of columns reaching that threshold, and the 95th percentile longest continuous vertical run per column. It also reports crop, sample count and seed. Match those settings and keep the same framing when comparing.

In model-9 the near trail measured 9 px thick and the far one 8 px across all three moods. Outer bright-column coverage measured 46.3% at dawn, 44.7% by day and 43.7% at night. This check also sees glints on the water. Inspect the paired beauty images for white splash at the runners, a few silver edges and blue intervals. Do not equate the raw pass thresholds with the geometric hit widths above.
