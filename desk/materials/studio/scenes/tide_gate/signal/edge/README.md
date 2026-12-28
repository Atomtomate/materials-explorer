# Blue or pale at the edge?

[The native prints](edges.png) · [Cobalt](option.py) · [Pale](pale.py) · [Numbers](readings.json) · [Replay](REPLAY.md) · [The larger stone](../size/README.md)

**Use Cobalt at the 1024 px harbour size.** It reduces the weakest crossings in both daylight seeds and in the active images. Its blue rim helps separate the west and southwest points from the abutment. The active centre still looks evenly lit. Choose Pale instead for the clearest half-size daylight glint. Keep that physical finish consistent through the three moods.

![The three bevels in daylight, at dawn and at night](edges.png)

## What changes?

Keep [Kite](../kite.py) and its **uniform back**. Change only the base colour of the outer material called Girdle. This material occupies 296 of the 2,068 native stone samples. It meets 423 of the 490 horizontal or vertical crossings of the silhouette. Roughness, transmission, refractive index and the entire emission distribution are held fixed. No highlight is drawn on the edge.

The frozen model-9 is the first fixture in this study with the octagonal return cuts in the outer glass. The two ivory masks on the 55° model-4 shoulder still register exactly. All 153 + 150 original centres and all 32 + 38 native centres hit the plain scale. The full stone and bevel masks match. See the [earlier size test](../size/README.md) for what would actually occlude the scale.

## The daytime tradeoff

In the coordinator’s original 1024 px day print the median difference between adjacent inside and outside colours is 31.6 on 8-bit RGB. There are 86 weak crossings with distance below 15. The matching local window gives a median of 30.9 and 86 weak crossings. Its mean absolute difference from the original over the stone is 1.27 codes per channel. A crop can affect the denoiser and the render samples.

| 1024 px daylight | Median RGB | Below 15 of 490 | Weak tip edges of 246 | Median absolute luma | Mean signed luma |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kite | 30.9 / 32.0 | 86 / 92 | 39 / 46 | 17.5 / 18.4 | +17.9 / +18.7 |
| Pale | 36.6 / 39.6 | 70 / 72 | 33 / 37 | 20.4 / 22.4 | +22.0 / +22.9 |
| Cobalt | **40.9 / 40.7** | **41 / 46** | **25 / 24** | 17.9 / 17.7 | −15.2 / −14.8 |

Each pair shows seeds **1827 / 7643**. The polarity is inside minus outside. Cobalt leaves a **darker, bluer** outline. Compared with Kite it raises the signed B − R difference across the edge from +4.5 / +3.4 to +29.1 / +28.2. Pale gives a lighter, more silvery rim, −6.1 / −6.7. On the first seed, changing the weak threshold to 10 or 20 still favours Cobalt at the native size. The counts at these two thresholds are 13 and 75 for Cobalt, 30 and 105 for Pale, 40 and 128 for Kite.

The effect varies by direction. At the west point the median RGB difference for Cobalt is 40.0 / 49.5 compared with 27.5 / 32.0 for Kite. But at the north point Cobalt gives 32.2 / 31.6, below the original’s 34.6 / 46.3 and Pale’s 39.6 / 49.6. A single overall score misses the bright north-facing cut.

## Do smaller views agree?

The table uses the [CSS Color 4 ΔEOK metric](https://www.w3.org/TR/css-color-4/) as a check on Euclidean RGB, with [Ottosson’s linear-sRGB to Oklab transform](https://bottosson.github.io/posts/oklab/). All ΔEOK entries are multiplied by 1,000 for readability. Each smaller view averages display codes in aligned 2 × 2 or 4 × 4 blocks before conversion. These estimates test downsampling, without predicting a fresh low-resolution render or human visual acuity.

| Daylight | 1024 px median ΔEOK | 1024 px 10th percentile | 512 px median ΔEOK | 512 px median RGB | 256 px median ΔEOK |
| --- | ---: | ---: | ---: | ---: | ---: |
| Kite | 58.9 / 61.8 | 19.4 / 19.4 | 69.9 / 73.3 | 39.2 / 38.1 | 55.8 / 57.2 |
| Pale | 68.1 / 73.9 | 20.5 / 21.4 | **84.7 / 86.7** | **46.3 / 46.9** | 59.9 / 62.1 |
| Cobalt | 70.2 / 68.7 | **28.1 / 28.5** | 68.0 / 63.7 | 40.8 / 38.7 | 62.3 / 58.5 |

**Counterexample.** The darker bevel wins on weak native edges but ranks last for median ΔEOK at 512 px on both seeds. The result holds when averaging the medians across the four possible alignment origins. Pale scores 82.7 / 86.0 across those origins, Kite 68.7 / 71.0, Cobalt 66.6 / 65.0. Across both seeds and all four origins the **lowest** Pale median, 80.9, is higher than the **highest** Cobalt or Kite median, 73.7. The corresponding weak fractions average 6.2% / 5.9% for Pale and 6.7% / 8.4% for Cobalt. At 256 px even the direction of their difference can depend on alignment.

## With Star active

| View, seed 1827 | Median RGB | Below 15 of 490 | Median absolute luma | Inner Star blue | Outer Star blue |
| --- | ---: | ---: | ---: | ---: | ---: |
| Dawn, Kite | 44.8 | 105 | 27.7 | .20397 | .10295 |
| Dawn, Pale | 44.8 | 104 | 27.3 | .20387 | .10295 |
| Dawn, Cobalt | **49.1** | **67** | 30.8 | .20193 | .10295 |
| Night, Kite | 73.0 | 46 | 42.4 | .20659 | .09790 |
| Night, Pale | 72.9 | 49 | 42.2 | .20649 | .09790 |
| Night, Cobalt | **81.1** | **29** | 47.5 | .20454 | .09790 |

The last two columns give raw, undenoised scene-linear blue from the Star circuit. Cobalt keeps 99.0% at the inner position in both moods. The outer values within each mood agree to five decimals. The six daytime crops have every channel of every artificial group at zero. At night, the 85-pixel core’s mean print luma stays between 153.93 and 154.03 across all three finishes. A darker bevel strengthens the silhouette but leaves the even centre in place.

The [individual readings](readings.json) show how concentrated this difference is. At night only four of 32 native inner samples change by over .0001 in Star blue between Kite and Cobalt. The largest change, at (178, 189), accounts for 58% of the total change. Omitting that one point reduces the mean difference from .00205 to .00089. I retained it in the reported measurement. The outer samples all change by less than .00000002. This sensitivity to a few light paths is a reason to check the original 303 positions at double resolution.

The original full model-9 Star pass and each matching base window agree within .00000005 blue at every native ivory sample. The mean per-channel print differences on the stone are .53 levels at dawn and .67 at night. The two active rows have one seed. They do not establish that the small difference in light on the scale is systematic. An independent silhouette measure cannot establish how a person will rank the whole harbour.

## Using a bevel without the centre experiment

Use one import in place of Kite, then build once in a clean scene. Each choice keeps the same passive finish for all moods. A false `tideStar`, `state="control"` or daylight disables emission on every face.

```python
from scenes.tide_gate.signal.edge import pale
result = pale.build(scene, "field")
```

For Cobalt use `from scenes.tide_gate.signal.edge import option as cobalt` and `cobalt.build(scene, "field")`. The two sides of the rear table remain at 10 when active. The earlier `balance=True` trial is separate.

The [fixture](lock.json) is model-9 with 287 objects and 1,050,277 recorded faces. It includes the fitted poles, socket, octant glass, meridians, new abutment and reading lamp. The native crop covers 192 × 162 pixels in the 1024 × 576 parent gate, with a 32 mm camera on a horizontal 36 mm sensor. Blender 5.2.6 LTS, Cycles CUDA on the NVIDIA GeForce GTX 980 Ti (Display), 40 fixed samples, 5 volume bounces, 0 EV, AgX Medium High Contrast. The source checks include the locked 70 files, [15 clean builds](check.py), six additional switch checks, and decoded display statistics on all 12 windows. The [replay](REPLAY.md) gives the measurement definitions and commands.
